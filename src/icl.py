"""Classificador por in-context learning (Meta 3).

Um LLM classifica cada pergunta como HUM ou LLM a partir de um prompt, sem
treino de pesos. Para usar o mesmo protocolo da Meta 2, o classificador é um
estimador do scikit-learn:

- `fit(X, y)` guarda as perguntas e as etiquetas do treino da partição, que são
  a única fonte dos exemplos do prompt;
- `predict(X)` constrói o prompt de cada pergunta e pergunta ao LLM.

Uso típico num notebook:

    from src import avaliacao, dados, icl
    modelo = icl.ClassificadorICL("teex/amalia:q4_K_M", config="C3", k=8, cache="amalia")
    res = avaliacao.avaliar("AMALIA C3 (k = 8)", modelo, treino, teste)

Configurações:

    C1  zero-shot
    C2  zero-shot com Chain-of-Thought ("Vamos pensar passo a passo.")
    C3  few-shot com k exemplos aleatórios do treino, metade de cada classe,
        os mesmos para todas as perguntas
    C4  few-shot com os k exemplos do treino mais parecidos com a pergunta
        (semelhança do cosseno entre sentence embeddings)

As respostas ficam em `resultados/icl/<cache>.jsonl`, uma por linha. Antes de
chamar o LLM procura-se a resposta neste ficheiro: com ele completo, os
notebooks voltam a correr sem GPU nem Ollama e dão os mesmos números.
"""

import hashlib
import json
import re
import time
from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin

from . import avaliacao, dados

CONFIGURACOES = ["C1", "C2", "C3", "C4"]
PASTA_CACHE = avaliacao.RESULTADOS / "icl"
MODELO_EMBEDDINGS = "sentence-transformers/all-MiniLM-L6-v2"

# Temperatura 0: a mesma pergunta dá sempre a mesma resposta (descodificação gulosa).
OPCOES = {"temperature": 0, "seed": dados.SEED, "num_ctx": 4096}
# Limite de tokens da resposta: só a etiqueta, ou o raciocínio curto da C2.
MAX_TOKENS = {"C1": 10, "C2": 400, "C3": 10, "C4": 10}

# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

# A pergunta vai entre « », para o modelo saber exatamente que texto avaliar.
TAREFA = (
    "Vais receber uma pergunta em português sobre um tema, entre « e ». "
    "A pergunta foi escrita por uma pessoa ou gerada por um modelo de linguagem. "
    "Diz quem a escreveu: HUM se foi uma pessoa, LLM se foi um modelo de linguagem. "
    "Avalia só o texto entre « e »."
)
FORMATO_CURTO = "Responde só com HUM ou LLM, sem mais nada."
FORMATO_COT = (
    "Analisa o estilo, o vocabulário e a estrutura da pergunta em poucas frases. "
    "Termina com uma linha no formato 'Resposta: HUM' ou 'Resposta: LLM'."
)
GATILHO_COT = "Vamos pensar passo a passo."


def construir_mensagens(pergunta, config, exemplos=()):
    """Lista de turnos (papel, texto) do prompt de uma pergunta.

    As instruções vão no turno de sistema. Os exemplos vão como pares de turnos
    utilizador/assistente, para o modelo ver o formato exato da resposta.

    Na C2, o "Vamos pensar passo a passo." também vai no turno de sistema. No
    turno do utilizador, a seguir à pergunta, os dois LLM liam-no como parte da
    pergunta e usavam-no como indício de quem a escreveu, mesmo com a pergunta
    entre « ». O turno do utilizador é assim igual em todas as configurações.
    """
    if config == "C2":
        sistema = f"{TAREFA} {FORMATO_COT} {GATILHO_COT}"
    else:
        sistema = f"{TAREFA} {FORMATO_CURTO}"
    mensagens = [("system", sistema)]
    for texto, etiqueta in exemplos:
        mensagens += [("user", f"Pergunta: «{texto}»"), ("assistant", etiqueta)]
    mensagens.append(("user", f"Pergunta: «{pergunta}»"))
    return mensagens


# "Resposta" (ou "Resposta final") seguida logo da etiqueta, só com pontuação
# pelo meio: "Resposta: HUM", "**Resposta final:** LLM". Não aceita a palavra
# "resposta" a meio de uma frase ("para chegar à resposta, vejo se é HUM ou LLM").
_RESPOSTA_COT = re.compile(r"\bresposta(?:\s+final)?\W{0,5}(HUM|LLM)\b", re.IGNORECASE)
_ETIQUETA = re.compile(r"\b(HUM|LLM)\b", re.IGNORECASE)


def extrair(resposta, config):
    """Etiqueta HUM/LLM dada pelo LLM, ou None se a resposta for inválida.

    Na C2 o raciocínio pode falar das duas classes, por isso conta só a última
    ocorrência de "Resposta: HUM|LLM". Uma resposta cortada antes dessa linha é
    inválida. Nas outras configurações usa-se a primeira etiqueta da resposta.
    """
    if config == "C2":
        encontradas = _RESPOSTA_COT.findall(resposta)
        return encontradas[-1].upper() if encontradas else None
    m = _ETIQUETA.search(resposta)
    return m.group(1).upper() if m else None


# ---------------------------------------------------------------------------
# Sentence embeddings (C4)
# ---------------------------------------------------------------------------

_vetores = {}  # pergunta -> embedding normalizado, só em memória


@lru_cache(maxsize=None)
def _modelo_embeddings():
    from sentence_transformers import SentenceTransformer
    # Em CPU os vetores são iguais no Colab e no portátil: os vizinhos, os
    # prompts e as chaves da cache também, e as respostas guardadas servem.
    return SentenceTransformer(MODELO_EMBEDDINGS, device="cpu")


def _embeddings(textos):
    textos = list(textos)
    novos = [t for t in dict.fromkeys(textos) if t not in _vetores]
    if novos:
        for t, v in zip(novos, _modelo_embeddings().encode(novos, normalize_embeddings=True)):
            _vetores[t] = v
    return np.array([_vetores[t] for t in textos])


# Semelhanças que diferem menos do que isto contam como empate. Entre máquinas,
# os vetores diferem no arredondamento (até cerca de 4e-7 nas semelhanças), e
# isso bastava para trocar a ordem de dois vizinhos quase empatados: o prompt
# mudava. O valor fica entre o maior empate que tem de contar como tal (2,4e-7)
# e a menor diferença que não pode contar (0,95e-6).
TOLERANCIA_EMPATE = 5e-7


def _ordenar(semelhancas):
    """Índices por semelhança crescente; os empates ficam pela ordem do treino."""
    ordem = np.argsort(semelhancas, kind="stable")
    grupos, atual = [], [ordem[0]]
    for anterior, seguinte in zip(ordem[:-1], ordem[1:]):
        if semelhancas[seguinte] - semelhancas[anterior] < TOLERANCIA_EMPATE:
            atual.append(seguinte)
        else:
            grupos.append(sorted(atual))
            atual = [seguinte]
    grupos.append(sorted(atual))
    return np.concatenate(grupos)


# ---------------------------------------------------------------------------
# Chamadas ao LLM, com cache em disco
# ---------------------------------------------------------------------------

_caches = {}  # caminho do ficheiro -> {chave: resposta}


def _ler_cache(caminho):
    if caminho not in _caches:
        respostas = {}
        if caminho.exists():
            with caminho.open(encoding="utf-8") as f:
                for linha in f:
                    if linha.strip():
                        r = json.loads(linha)
                        respostas[r["chave"]] = r["resposta"]
        _caches[caminho] = respostas
    return _caches[caminho]


def chave(modelo, mensagens, opcoes):
    """Identifica um pedido ao LLM: muda se mudar o modelo, o prompt ou as opções."""
    conteudo = json.dumps([modelo, mensagens, opcoes], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(conteudo.encode("utf-8")).hexdigest()[:16]


def _llm(modelo, opcoes):
    # Importa-se só aqui: com a cache completa não é preciso o Ollama.
    from langchain_ollama import ChatOllama
    return ChatOllama(model=modelo, **opcoes)


def perguntar(modelo, lista_mensagens, opcoes, caminho, info, paralelo=1, verboso=True):
    """Respostas do LLM a uma lista de prompts, pela mesma ordem.

    Primeiro procura-as na cache. As que faltam são pedidas ao Ollama em blocos
    de `paralelo` pedidos e escritas no ficheiro logo a seguir, para não se
    perderem se a sessão cair. `info` traz o que se guarda com cada resposta.
    """
    cache = _ler_cache(caminho)
    chaves = [chave(modelo, m, opcoes) for m in lista_mensagens]
    pedido = {c: (m, i) for c, m, i in zip(chaves, lista_mensagens, info)}
    em_falta = [c for c in pedido if c not in cache]
    if em_falta:
        llm = _llm(modelo, opcoes)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        inicio = time.time()
        for i in range(0, len(em_falta), paralelo):
            bloco = em_falta[i:i + paralelo]
            saidas = llm.batch([pedido[c][0] for c in bloco], config={"max_concurrency": paralelo})
            with caminho.open("a", encoding="utf-8") as f:
                for c, saida in zip(bloco, saidas):
                    cache[c] = saida.content
                    linha = {"chave": c, "modelo": modelo, **pedido[c][1], "resposta": saida.content}
                    f.write(json.dumps(linha, ensure_ascii=False) + "\n")
            if verboso:
                feitas = i + len(bloco)
                media = (time.time() - inicio) / feitas
                print(f"\r{feitas}/{len(em_falta)} respostas novas ({media:.1f} s/resposta)",
                      end="", flush=True)
        if verboso:
            print()
    return [cache[c] for c in chaves]


def ler_respostas(nome):
    """Tabela com as respostas guardadas em resultados/icl/<nome>.jsonl.

    Junta a etiqueta extraída de cada resposta e se a resposta é inválida.
    """
    with (PASTA_CACHE / f"{nome}.jsonl").open(encoding="utf-8") as f:
        df = pd.DataFrame([json.loads(linha) for linha in f if linha.strip()])
    df["k"] = df["k"].astype("Int64")  # vazio na C1 e na C2
    df["etiqueta"] = [extrair(r, c) for r, c in zip(df["resposta"], df["config"])]
    df["invalida"] = df["etiqueta"].isna()
    return df


# ---------------------------------------------------------------------------
# Estimador
# ---------------------------------------------------------------------------

class ClassificadorICL(ClassifierMixin, BaseEstimator):
    """Classifica perguntas (HUM/LLM) com um LLM do Ollama, por in-context learning.

    Parâmetros:
        modelo    nome do modelo no Ollama (p. ex. "teex/amalia:q4_K_M")
        config    "C1", "C2", "C3" ou "C4"
        k         número de exemplos no prompt (só C3 e C4)
        cache     nome do ficheiro em resultados/icl/ (por omissão, derivado do modelo)
        paralelo  pedidos em simultâneo ao Ollama (o servidor tem de os aceitar:
                  OLLAMA_NUM_PARALLEL)
        verboso   mostra o progresso quando há respostas novas

    Uma resposta sem HUM nem LLM é inválida e passa a ser a classe maioritária
    do treino. O número de inválidas obtém-se com `ler_respostas`.
    """

    def __init__(self, modelo, config="C1", k=8, cache=None, paralelo=1, verboso=True):
        self.modelo = modelo
        self.config = config
        self.k = k
        self.cache = cache
        self.paralelo = paralelo
        self.verboso = verboso

    def fit(self, X, y):
        if self.config not in CONFIGURACOES:
            raise ValueError(f"config tem de ser uma de {CONFIGURACOES}, não {self.config!r}")
        self.treino_ = pd.DataFrame({"texto": list(X), "etiqueta": list(y)})
        contagens = self.treino_["etiqueta"].value_counts()
        self.classes_ = np.array(sorted(contagens.index))
        self.maioritaria_ = contagens.idxmax()

        if self.config == "C3":
            # Metade de cada classe, baralhados para as classes não ficarem em bloco.
            por_classe = self.k // len(self.classes_)
            amostra = self.treino_.groupby("etiqueta").sample(n=por_classe, random_state=dados.SEED)
            amostra = amostra.sample(frac=1, random_state=dados.SEED)
            self.exemplos_ = list(amostra.itertuples(index=False, name=None))
        elif self.config == "C4":
            self.vetores_ = _embeddings(self.treino_["texto"])
        return self

    def _exemplos(self, X):
        """Exemplos do prompt de cada pergunta de X."""
        if self.config == "C3":
            return [self.exemplos_] * len(X)
        if self.config == "C4":
            # Vetores normalizados: o produto interno é a semelhança do cosseno.
            semelhancas = _embeddings(X) @ self.vetores_.T
            exemplos = []
            for s in semelhancas:
                # Os k mais parecidos, do menos para o mais parecido: o mais
                # parecido fica mesmo antes da pergunta.
                vizinhos = _ordenar(s)[-self.k:]
                exemplos.append(list(self.treino_.iloc[vizinhos].itertuples(index=False, name=None)))
            return exemplos
        return [()] * len(X)

    def mensagens(self, X):
        """Prompts que o `predict` envia, para inspecionar nos notebooks."""
        X = list(X)
        return [construir_mensagens(p, self.config, e) for p, e in zip(X, self._exemplos(X))]

    def respostas(self, X):
        """Texto das respostas do LLM, pela ordem de X."""
        X = list(X)
        opcoes = {**OPCOES, "num_predict": MAX_TOKENS[self.config]}
        k = self.k if self.config in ("C3", "C4") else None
        info = [{"config": self.config, "k": k, "pergunta": p} for p in X]
        caminho = PASTA_CACHE / f"{self.cache or _nome_cache(self.modelo)}.jsonl"
        return perguntar(self.modelo, self.mensagens(X), opcoes, caminho, info,
                         self.paralelo, self.verboso)

    def predict(self, X):
        etiquetas = [extrair(r, self.config) for r in self.respostas(X)]
        return np.array([e or self.maioritaria_ for e in etiquetas])


def _nome_cache(modelo):
    return re.sub(r"[^a-z0-9]+", "_", modelo.lower()).strip("_")
