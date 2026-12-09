"""Carregamento dos dados e partições partilhadas por todos os notebooks.

Todos os modelos usam estas funções, para que sejam avaliados exatamente
nas mesmas partições.
"""

import json
from pathlib import Path

import pandas as pd
from sklearn.model_selection import GroupKFold, StratifiedKFold

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "data"
PARTICOES = DADOS / "particoes.json"

SEED = 42
N_PARTICOES = 5

TEXTO = "Pergunta"   # entrada do modelo: só a pergunta
ETIQUETA = "Método"  # HUM ou LLM
GRUPO = "Tema"       # um tema = um grupo de alunos


def _ler(nome):
    df = pd.read_csv(DADOS / nome, sep="\t")
    # id = número da linha no TSV original, estável mesmo depois de filtrar
    return df.rename_axis("id").reset_index()


def carregar_treino():
    """Conjunto de treino, sem as perguntas repetidas.

    A única pergunta repetida aparece com etiquetas diferentes (HUM num
    grupo, LLM noutro), por isso removem-se as duas.
    """
    df = _ler("dataset_PLN_train.tsv")
    repetidas = df[TEXTO].duplicated(keep=False)
    return df[~repetidas].reset_index(drop=True)


def carregar_teste():
    """Conjunto de teste oficial. Usar só para o resultado final."""
    return _ler("dataset_PLN_test.tsv")


def _calcular(treino, cenario):
    """Partições calculadas com o scikit-learn (índices posicionais)."""
    if cenario == "estratificadas":
        cv = StratifiedKFold(n_splits=N_PARTICOES, shuffle=True, random_state=SEED)
        return list(cv.split(treino[TEXTO], treino[ETIQUETA]))
    cv = GroupKFold(n_splits=N_PARTICOES)
    return list(cv.split(treino[TEXTO], treino[ETIQUETA], groups=treino[GRUPO]))


def _particoes(treino, cenario):
    """Partições guardadas em data/particoes.json, em índices posicionais de `treino`.

    O GroupKFold distribui os temas com o mesmo número de perguntas de forma
    diferente consoante a versão do scikit-learn: no Colab, vários temas
    mudavam de partição. Lidas do ficheiro, as partições são as mesmas em
    qualquer máquina. Sem o ficheiro, calculam-se.
    """
    if not PARTICOES.exists():
        return _calcular(treino, cenario)
    posicao = pd.Series(range(len(treino)), index=treino["id"])
    guardadas = json.loads(PARTICOES.read_text(encoding="utf-8"))[cenario]
    return [(posicao[p["treino"]].to_numpy(), posicao[p["validacao"]].to_numpy())
            for p in guardadas]


def particoes_estratificadas(treino):
    """5 partições estratificadas pela etiqueta (índices posicionais)."""
    return _particoes(treino, "estratificadas")


def particoes_por_tema(treino):
    """5 partições em que cada tema fica todo do mesmo lado (índices posicionais)."""
    return _particoes(treino, "por_tema")


def guardar_particoes(treino, caminho=None):
    """Calcula as partições e guarda-as com os ids das perguntas, para reutilizar na Meta 3."""
    caminho = caminho or PARTICOES

    def ids(particoes):
        return [
            {"treino": treino["id"].iloc[tr].tolist(), "validacao": treino["id"].iloc[va].tolist()}
            for tr, va in particoes
        ]

    conteudo = {
        "seed": SEED,
        "nota": "ids = número da linha em data/dataset_PLN_train.tsv (a contar de 0, sem cabeçalho)",
        "estratificadas": ids(_calcular(treino, "estratificadas")),
        "por_tema": ids(_calcular(treino, "por_tema")),
    }
    caminho.write_text(json.dumps(conteudo, ensure_ascii=False, indent=1), encoding="utf-8")
    return caminho
