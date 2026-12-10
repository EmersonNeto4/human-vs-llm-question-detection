"""Protocolo de avaliação comum a todos os modelos.

Uso típico num notebook:

    from src import dados, avaliacao
    treino, teste = dados.carregar_treino(), dados.carregar_teste()
    res = avaliacao.avaliar("TF-IDF + RegLog", pipeline, treino, teste)
    avaliacao.guardar(res, "modelo_a")

O modelo tem de ser um estimador do scikit-learn (de preferência um Pipeline)
que receba texto em bruto, para que a representação seja ajustada só aos
dados de treino de cada partição.
"""

from pathlib import Path

import pandas as pd
from sklearn.base import clone
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    make_scorer,
    precision_score,
    recall_score,
)
from sklearn.model_selection import cross_val_predict, cross_validate

from . import dados

RESULTADOS = dados.RAIZ / "resultados"
CLASSES = ["HUM", "LLM"]

METRICAS = {
    "accuracy": make_scorer(accuracy_score),
    "f1_macro": make_scorer(f1_score, average="macro"),
    "precisao_HUM": make_scorer(precision_score, pos_label="HUM", zero_division=0),
    "recall_HUM": make_scorer(recall_score, pos_label="HUM", zero_division=0),
    "precisao_LLM": make_scorer(precision_score, pos_label="LLM", zero_division=0),
    "recall_LLM": make_scorer(recall_score, pos_label="LLM", zero_division=0),
}


def _metricas(y_real, y_prev):
    return {
        "accuracy": accuracy_score(y_real, y_prev),
        "f1_macro": f1_score(y_real, y_prev, average="macro"),
        "precisao_HUM": precision_score(y_real, y_prev, pos_label="HUM", zero_division=0),
        "recall_HUM": recall_score(y_real, y_prev, pos_label="HUM", zero_division=0),
        "precisao_LLM": precision_score(y_real, y_prev, pos_label="LLM", zero_division=0),
        "recall_LLM": recall_score(y_real, y_prev, pos_label="LLM", zero_division=0),
    }


def validar(modelo, treino, particoes, com_treino=False):
    """Média e desvio de cada métrica nas partições dadas.

    Com `com_treino=True` também devolve o F1 macro médio no próprio treino de
    cada partição (`f1_macro_treino`), para medir o overfitting.
    """
    r = cross_validate(clone(modelo), treino[dados.TEXTO], treino[dados.ETIQUETA],
                       cv=particoes, scoring=METRICAS, return_train_score=com_treino,
                       error_score="raise")  # um erro numa partição para tudo, em vez de dar NaN
    linha = {}
    for m in METRICAS:
        valores = r[f"test_{m}"]
        linha[m] = valores.mean()
        linha[f"{m}_std"] = valores.std()
    if com_treino:
        linha["f1_macro_treino"] = r["train_f1_macro"].mean()
    return linha


def matriz_validacao(modelo, treino):
    """Matriz de confusão das 5 partições estratificadas juntas (só treino).

    Cada pergunta do treino é prevista uma vez, por um modelo que não a viu.
    """
    prev = cross_val_predict(clone(modelo), treino[dados.TEXTO], treino[dados.ETIQUETA],
                             cv=dados.particoes_estratificadas(treino))
    return pd.DataFrame(
        confusion_matrix(treino[dados.ETIQUETA], prev, labels=CLASSES),
        index=[f"real {c}" for c in CLASSES],
        columns=[f"prev. {c}" for c in CLASSES],
    )


def testar(modelo, treino, teste):
    """Treina em todo o treino e avalia no teste oficial.

    Devolve (métricas, matriz de confusão, previsões).
    """
    m = clone(modelo).fit(treino[dados.TEXTO], treino[dados.ETIQUETA])
    prev = m.predict(teste[dados.TEXTO])
    matriz = pd.DataFrame(
        confusion_matrix(teste[dados.ETIQUETA], prev, labels=CLASSES),
        index=[f"real {c}" for c in CLASSES],
        columns=[f"prev. {c}" for c in CLASSES],
    )
    return _metricas(teste[dados.ETIQUETA], prev), matriz, prev


def avaliar(nome, modelo, treino, teste):
    """Avalia um modelo nos três cenários. Devolve uma tabela com uma linha por cenário."""
    linhas = [
        {"modelo": nome, "cenario": "estratificada",
         **validar(modelo, treino, dados.particoes_estratificadas(treino))},
        {"modelo": nome, "cenario": "por_tema",
         **validar(modelo, treino, dados.particoes_por_tema(treino))},
    ]
    metricas_teste, _, _ = testar(modelo, treino, teste)
    linhas.append({"modelo": nome, "cenario": "teste", **metricas_teste})
    return pd.DataFrame(linhas)


def guardar(resultados, nome_ficheiro):
    """Guarda em resultados/<nome>.csv para juntar tudo no bloco 5."""
    RESULTADOS.mkdir(exist_ok=True)
    caminho = RESULTADOS / f"{nome_ficheiro}.csv"
    resultados.to_csv(caminho, index=False)
    return caminho


def tabela_resumo(resultados, metrica="f1_macro"):
    """Tabela modelo × cenário no formato do relatório ("0,65 ± 0,04")."""
    def fmt(linha):
        valor = f"{linha[metrica]:.2f}"
        desvio = linha.get(f"{metrica}_std")
        if pd.notna(desvio):
            valor += f" ± {desvio:.2f}"
        return valor.replace(".", ",")

    t = resultados.assign(valor=resultados.apply(fmt, axis=1))
    t = t.pivot(index="modelo", columns="cenario", values="valor")
    colunas = [c for c in ["estratificada", "por_tema", "teste"] if c in t.columns]
    return t.reindex(index=resultados["modelo"].unique(), columns=colunas)
