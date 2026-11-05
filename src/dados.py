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

SEED = 42
N_PARTICOES = 5

TEXTO = "Pergunta"   # entrada do modelo (ver docs/decisoes.md, D1)
ETIQUETA = "Método"  # HUM ou LLM
GRUPO = "Tema"       # um tema = um grupo de alunos


def _ler(nome):
    df = pd.read_csv(DADOS / nome, sep="\t")
    # id = número da linha no TSV original, estável mesmo depois de filtrar
    return df.rename_axis("id").reset_index()


def carregar_treino():
    """Conjunto de treino, sem as perguntas repetidas.

    A única pergunta repetida aparece com etiquetas diferentes (HUM num
    grupo, LLM noutro), por isso removem-se as duas (docs/decisoes.md, D3).
    """
    df = _ler("dataset_PLN_train.tsv")
    repetidas = df[TEXTO].duplicated(keep=False)
    return df[~repetidas].reset_index(drop=True)


def carregar_teste():
    """Conjunto de teste oficial. Usar só para o resultado final."""
    return _ler("dataset_PLN_test.tsv")


def particoes_estratificadas(treino):
    """5 partições estratificadas pela etiqueta (índices posicionais)."""
    cv = StratifiedKFold(n_splits=N_PARTICOES, shuffle=True, random_state=SEED)
    return list(cv.split(treino[TEXTO], treino[ETIQUETA]))


def particoes_por_tema(treino):
    """5 partições em que cada tema fica todo do mesmo lado (índices posicionais)."""
    cv = GroupKFold(n_splits=N_PARTICOES)
    return list(cv.split(treino[TEXTO], treino[ETIQUETA], groups=treino[GRUPO]))


def guardar_particoes(treino, caminho=DADOS / "particoes.json"):
    """Guarda as partições com os ids das perguntas, para reutilizar na Meta 3."""
    def ids(particoes):
        return [
            {"treino": treino["id"].iloc[tr].tolist(), "validacao": treino["id"].iloc[va].tolist()}
            for tr, va in particoes
        ]

    conteudo = {
        "seed": SEED,
        "nota": "ids = número da linha em data/dataset_PLN_train.tsv (a contar de 0, sem cabeçalho)",
        "estratificadas": ids(particoes_estratificadas(treino)),
        "por_tema": ids(particoes_por_tema(treino)),
    }
    caminho.write_text(json.dumps(conteudo, ensure_ascii=False, indent=1), encoding="utf-8")
    return caminho
