"""Gera o caderno do teste rápido do src/icl.py no Colab (registo da Meta 3, R2–R4).

Uso: python criar_teste_rapido.py <caderno.ipynb> <raiz do repositório>
"""
import json
import sys
from pathlib import Path

# argv[1]: caderno a escrever; argv[2]: raiz do repositório (ramo meta-3-icl)
REPO = Path(sys.argv[2])
FICHEIROS = ["src/__init__.py", "src/dados.py", "src/avaliacao.py", "src/icl.py",
             "data/dataset_PLN_train.tsv"]
conteudos = {f: (REPO / f).read_text(encoding="utf-8").replace(chr(13), "") for f in FICHEIROS}
CELULA_FICHEIROS = """# Código e treino copiados do ramo meta-3-icl (sem precisar do GitHub)
import os
from pathlib import Path

PASTA = Path("/content/pln-projeto")
FICHEIROS = """ + repr(conteudos) + """

for nome, texto in FICHEIROS.items():
    (PASTA / nome).parent.mkdir(parents=True, exist_ok=True)
    (PASTA / nome).write_text(texto, encoding="utf-8")
os.chdir(PASTA)
import sys; sys.path.insert(0, str(PASTA))
print(os.getcwd(), sorted(FICHEIROS))"""

celulas = [
    ("markdown", """# Teste rápido do `src/icl.py` no Colab

Mede o tempo por resposta de cada LLM e configuração em 20 perguntas do treino, e mostra se os modelos respeitam o formato da resposta. Não é um resultado do projeto: as respostas ficam num ficheiro à parte (`resultados/icl/teste_rapido_*.jsonl`), que não se guarda.

**Antes de correr:**
1. *Runtime → Change runtime type → T4 GPU*.
2. Correr tudo. Não é preciso o GitHub: a primeira célula escreve no Colab o código de `src/` e o treino, copiados do ramo `meta-3-icl`. Os dois modelos ocupam cerca de 14 GB a descarregar."""),
    ("code", CELULA_FICHEIROS),
    ("code", """# Ollama (como na ficha de prompting), a aceitar 4 pedidos em simultâneo
!apt-get update -qq > /dev/null && apt-get install -y -qq zstd > /dev/null
!curl -fsSL https://ollama.com/install.sh | sh
!OLLAMA_NUM_PARALLEL=4 nohup ollama serve > ollama.log 2>&1 &
!sleep 5
!ollama -v"""),
    ("code", """!ollama pull teex/amalia:q4_K_M > /dev/null 2>&1
!ollama pull gemma3:12b > /dev/null 2>&1
!ollama list
!pip install -q langchain-ollama==1.2.0 sentence-transformers"""),
    ("code", """import time
import pandas as pd
from src import dados, icl

treino = dados.carregar_treino()
# 20 perguntas (10 HUM + 10 LLM); os exemplos da C3 e da C4 vêm das outras 320
amostra = treino.groupby(dados.ETIQUETA).sample(n=10, random_state=dados.SEED)
resto = treino.drop(amostra.index)

LLMS = {"AMALIA": "teex/amalia:q4_K_M", "Gemma": "gemma3:12b"}
# chamadas previstas por LLM em cada configuração (plano da Meta 3)
CHAMADAS = {"C1": 426, "C2": 426, "C3": 1446, "C4": 1446}
linhas, exemplos = [], []


def medir(nome, config, k=16, paralelo=1):
    m = icl.ClassificadorICL(LLMS[nome], config=config, k=k, paralelo=paralelo,
                             cache=f"teste_rapido_p{paralelo}", verboso=False)
    m.fit(resto[dados.TEXTO], resto[dados.ETIQUETA])
    inicio = time.time()
    respostas = m.respostas(amostra[dados.TEXTO])
    seg = (time.time() - inicio) / len(amostra)
    prev = [icl.extrair(r, config) for r in respostas]
    certas = sum(p == y for p, y in zip(prev, amostra[dados.ETIQUETA]))
    linhas.append({"LLM": nome, "config": config, "paralelo": paralelo,
                   "s/resposta": round(seg, 2), "inválidas": prev.count(None), "certas/20": certas,
                   "horas previstas": round(seg * CHAMADAS[config] / 3600, 1),
                   # o pedido de raciocínio não pode ser lido como parte da pergunta
                   "citam o gatilho": sum("passo a passo" in r.lower() for r in respostas)})
    n = len(respostas) if config == "C2" else 3
    exemplos.extend({"LLM": nome, "config": config, "resposta": r} for r in respostas[:n])
    print(linhas[-1])"""),
    ("code", """# Aquece cada modelo (a primeira chamada carrega-o na GPU) e mede as quatro configurações
for nome in LLMS:
    icl.ClassificadorICL(LLMS[nome], cache="teste_rapido_aquecer", verboso=False) \\
        .fit(resto[dados.TEXTO], resto[dados.ETIQUETA]).predict(["Qual é a capital de Portugal?"])
    for config in ["C1", "C2", "C3", "C4"]:
        medir(nome, config)
    !ollama ps"""),
    ("code", """pd.set_option("display.max_colwidth", 300)
display(pd.DataFrame(linhas))
display(pd.DataFrame(exemplos))"""),
]

nb = {
    "cells": [
        {"cell_type": t, "metadata": {}, "source": s.splitlines(keepends=True),
         **({"execution_count": None, "outputs": []} if t == "code" else {})}
        for t, s in celulas
    ],
    "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4"},
                 "kernelspec": {"display_name": "Python 3", "name": "python3"}},
    "nbformat": 4, "nbformat_minor": 5,
}
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("escrito", sys.argv[1])
