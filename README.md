# PLN 2026/27 — Projeto "LLMs, LLMs Everywhere..."

Projeto de Processamento de Linguagem Natural (LIACD, Universidade de Coimbra).

**Grupo:** Emerson Neto e Gonçalo Bento

## Meta 2: Classificação de texto por autor (HUM vs LLM)

Classificar cada **pergunta** do conjunto de dados compilado pelos docentes como escrita por um humano (`HUM`) ou gerada pelo LLM AMALIA (`LLM`). Treinamos pelo menos dois modelos supervisionados com representações diferentes e comparamos o seu desempenho.

- **Entrega:** 6 de novembro de 2026 (código + relatório de 3 páginas)
- **Defesa:** 9 de novembro de 2026

## Estrutura

```
data/                    conjunto de dados dos docentes (treino e teste)
notebooks/               notebooks das experiências
docs/
  plano.md               plano de trabalho e divisão de tarefas
  decisoes.md            registo das decisões tomadas e porquê
  aulas.md               o que aproveitamos das fichas das aulas
  enunciado_projeto.pdf  enunciado do projeto
  relatorio/             rascunho do relatório em LaTeX
requirements.txt         dependências Python
```

## Dados

| Ficheiro | Perguntas | HUM | LLM |
| --- | --- | --- | --- |
| `data/dataset_PLN_train.tsv` | 342 | 176 | 166 |
| `data/dataset_PLN_test.tsv` | 86 | 44 | 42 |

Colunas: `Autor` (grupo que criou a pergunta), `Tema`, `Pergunta`, `Método` (etiqueta HUM/LLM), `Resposta`. São 22 temas, um por grupo.

## Como correr

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python -m spacy download pt_core_news_sm
jupyter notebook notebooks/
```

Também corre no Google Colab: basta carregar a pasta `data/` e instalar o `requirements.txt`.

## Relatório

O rascunho está em [docs/relatorio/relatorio.tex](docs/relatorio/relatorio.tex). Para compilar:

```bash
cd docs/relatorio
pdflatex relatorio.tex
```

Também se pode carregar no Overleaf. O limite é de **3 páginas**.

## Fluxo de trabalho

- Cada um trabalha num ramo próprio (p. ex. `modelo-a`, `modelo-b`) e junta ao `main` por *pull request*.
- As decisões novas vão para [docs/decisoes.md](docs/decisoes.md), com a data e o motivo.
- Não se fazem commits de modelos treinados nem de *embeddings* guardados em disco (ver `.gitignore`). O enunciado pede para entregar só código e relatório.
