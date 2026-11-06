# CLAUDE.md

Contexto para o Claude Code neste repositório.

## O projeto

Projeto de PLN (LIACD, Universidade de Coimbra, 2026/27), feito em grupo por Emerson Neto e Gonçalo Bento. O enunciado está em `docs/enunciado_projeto.pdf`.

- **Meta 2 (atual):** classificar perguntas por autor (`HUM` vs `LLM`) com pelo menos dois modelos supervisionados com representações diferentes. Entrega a 6 nov. 2026, defesa a 9 nov. 2026. Relatório com máximo de **3 páginas**.
- **Meta 3 (a seguir):** a mesma tarefa com *in-context learning*, com o AMALIA (`teex/amalia:q4_K_M` via Ollama) e outro LLM aberto com menos de 21B parâmetros, comparada com os resultados da Meta 2. Relatório final com máximo de 7 páginas mais referências.

## Regras que não se mudam sem falar com o grupo

- **A entrada do modelo é só a coluna `Pergunta`.** O enunciado define a tarefa sobre as perguntas. As respostas foram testadas e não ajudam (ver `docs/decisoes.md`, D1).
- **A etiqueta é a coluna `Método`** (`HUM`/`LLM`).
- **Avaliação em três cenários**, todos com o mesmo protocolo:
  1. validação cruzada estratificada com 5 partições, só no treino (escolha de hiperparâmetros);
  2. `GroupKFold` por `Tema`, só no treino (temas e grupos nunca vistos);
  3. conjunto de teste oficial (`data/dataset_PLN_test.tsv`), usado só para o resultado final.
- **Nunca usar o conjunto de teste para escolher hiperparâmetros ou modelos.**
- Os vetorizadores e escaladores são ajustados só nos dados de treino de cada partição: usar `Pipeline` do scikit-learn.
- **Semente fixa:** `random_state=42` em tudo.
- **Carregar dados e partições sempre por `src.dados`** (`carregar_treino`, `carregar_teste`, `particoes_estratificadas`, `particoes_por_tema`) e **avaliar sempre com `src.avaliacao.avaliar`**. Guardar as métricas com `avaliacao.guardar(res, "<modelo>")` em `resultados/`. Não reimplementar partições nem métricas nos notebooks.
- O `carregar_treino()` já remove as duas ocorrências da pergunta repetida com etiquetas contraditórias (D3).
- **Métricas:** *accuracy*, F1 macro, precisão e recall por classe; média ± desvio nas partições; referência da classe maioritária.

## Convenções

- **Língua:** português europeu em todo o texto (notebooks, comentários, docs, relatório). Termos técnicos em inglês ficam em itálico no relatório (*embeddings*, *fine-tuning*).
- **Nada de referências internas nos entregáveis.** Nos notebooks, no `src/` e no relatório não se citam fichas das aulas ("Ficha 3", "Exercício 3.2"), decisões ("D4", "D12") nem ficheiros de `docs/` (`decisoes.md`, `plano.md`, `aulas.md`). Esses documentos não são entregues, e as referências tornam o texto artificial. Escreve-se a razão por extenso quando for precisa ("as *stopwords* ficam porque as palavras funcionais são sinal de estilo"). As referências só se usam nos documentos internos (`docs/`, `CLAUDE.md`, README, descrições de PR e issues).
- **Código:** Python 3, scikit-learn, sentence-transformers (versões fixadas no `requirements.txt`). O NLTK e o spaCy saíram das dependências porque nenhum notebook os usa. O estilo segue as fichas das aulas (ver `docs/aulas.md`), porque os docentes conhecem esse código.
- Os notebooks têm de correr do início ao fim sem erros (requisito de entrega).
- Os notebooks são guardados sem outputs e sem metadados do *kernel* (`nbstripout`, configurado em `.gitattributes`; cada clone corre `nbstripout --install` e `git config filter.nbstripout.extrakeys "metadata.kernelspec metadata.language_info metadata.vscode"`). Se o `git pull` bloquear por metadados de notebooks, `git add notebooks/` resolve.
- Não se fazem commits de modelos treinados, *embeddings* em cache ou ficheiros grandes.
- As decisões novas são registadas em `docs/decisoes.md`, com data, motivo e evidência.
- O relatório está em `docs/relatorio/relatorio.tex`. Os números nas tabelas vêm dos notebooks, nunca inventados. Os valores provisórios ficam marcados com `\todo{}`.

## Git

- **Nunca fazer commit nem push diretamente para a `main` ou a `dev`.**
- Cada bloco ou funcionalidade tem o seu ramo, criado a partir da `dev` atualizada (p. ex. `bloco-1-dados`, `modelo-a-tfidf`). O *pull request* vai para a `dev` (`gh pr create --base dev`).
- A `dev` só passa para a `main` antes de uma entrega, por *pull request*.
- Cada bloco tem um issue (milestone "Meta 2"): #2 bloco 1, #3 Modelo A, #4 Modelo B, #5 extras, #6 avaliação, #7 análise, #8 relatório, #9 entrega, #10 decisões em aberto. A descrição de cada PR começa por `Closes #N`. Ir marcando as tarefas do issue à medida que ficam feitas.
- O grupo trabalha em Windows (Emerson) e macOS (Gonçalo). Os caminhos no código são relativos e usam `pathlib` ou `/`, nunca `\`.

## Estrutura

- `data/`: TSV de treino e teste (não alterar) e `particoes.json` (gerado pelo `01_dados`)
- `src/`: `dados.py` (carregamento e partições) e `avaliacao.py` (protocolo dos três cenários)
- `notebooks/`: um notebook por bloco, numerados (`01_dados.ipynb`, `02_modelo_a.ipynb`, ...). Fazem `sys.path.insert` da raiz para importar `src`
- `resultados/`: CSV com as métricas de cada modelo
- `docs/plano.md`: plano e divisão de tarefas
- `docs/decisoes.md`: registo de decisões
- `docs/aulas.md`: material das aulas a reaproveitar
- `docs/relatorio/`: relatório em LaTeX
