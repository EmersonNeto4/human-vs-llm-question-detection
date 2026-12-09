"""Viés das respostas do AMALIA na C3 e na C4 (registo R6), a partir de resultados/icl/amalia.jsonl.

Corre-se na raiz do repositório: python docs/registo_meta3/analise_vies.py .
"""
import sys; sys.path.insert(0, sys.argv[1])
import collections
from src import dados, icl
treino = dados.carregar_treino(); X, y = treino[dados.TEXTO], treino[dados.ETIQUETA]
for k in [4, 8, 16]:
    for i, (tr, te) in enumerate(dados.particoes_estratificadas(treino)):
        m = icl.ClassificadorICL("teex/amalia:q4_K_M", config="C3", k=k, cache="amalia", verboso=False).fit(X.iloc[tr], y.iloc[tr])
        p = m.predict(X.iloc[te])
        seq = "".join("H" if e == "HUM" else "L" for _, e in m.exemplos_)
        print(f"k={k:2d} partição {i+1}: exemplos {seq:16s} último {m.exemplos_[-1][1]} | HUM previsto {(p == 'HUM').mean():.2f}")
# C4: a resposta segue a etiqueta do vizinho mais parecido?
for k in [4, 8, 16]:
    iguais, n, maior = 0, 0, 0
    for tr, te in dados.particoes_estratificadas(treino):
        m = icl.ClassificadorICL("teex/amalia:q4_K_M", config="C4", k=k, cache="amalia", verboso=False).fit(X.iloc[tr], y.iloc[tr])
        p = m.predict(X.iloc[te]); ex = m._exemplos(list(X.iloc[te]))
        for pi, e in zip(p, ex):
            iguais += pi == e[-1][1]; n += 1
            maior += pi == collections.Counter(et for _, et in e).most_common(1)[0][0]
    print(f"C4 k={k}: resposta = etiqueta do vizinho mais parecido {iguais/n:.2f} | = maioria dos vizinhos {maior/n:.2f}")
