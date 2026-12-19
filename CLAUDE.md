# CLAUDE.md

Contexto para o Claude Code neste repositório.

## O projeto

Projeto de PLN (LIACD, Universidade de Coimbra, 2026/27), feito em grupo por Emerson Neto e Gonçalo Bento. O enunciado: material da cadeira, não incluído.

- **Meta 2 (entregue):** classificar perguntas por autor (`HUM` vs `LLM`) com dois modelos supervisionados (TF-IDF e *embeddings*). Entregue a 6 nov. 2026; o estado entregue tem a *tag* `meta-2`. Plano em `docs/plano.md`.
- **Meta 3 (atual):** a mesma tarefa com *in-context learning*, com o AMALIA (`teex/amalia:q4_K_M`) e o Gemma 3 12B (`gemma3:12b`), os dois pelo Ollama no Google Colab (T4). Compara-se com os resultados da Meta 2. **Entrega a 11 dez. 2026; defesa final de 14 a 18 dez.** Relatório final com o máximo de **7 páginas + referências**. Plano em `docs/plano_meta3.md`.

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
- **Carregar dados e partições sempre por `src.dados`** (`carregar_treino`, `carregar_teste`, `particoes_estratificadas`, `particoes_por_tema`) e **avaliar sempre com `src.avaliacao.avaliar`**. Guardar as métricas com `avaliacao.guardar(res, "<modelo>")` em `resultados/`. Não reimplementar partições nem métricas nos notebooks. As partições leem-se de `data/particoes.json` (D24): o `GroupKFold` dá partições diferentes conforme a versão do scikit-learn, e o Colab tem outra.
- O `carregar_treino()` já remove as duas ocorrências da pergunta repetida com etiquetas contraditórias (D3).
- **Métricas:** *accuracy*, F1 macro, precisão e recall por classe; média ± desvio nas partições; referência da classe maioritária.

### Regras da Meta 3 (*in-context learning*)

- **Configurações:** C1 *zero-shot*, C2 *zero-shot* com *Chain-of-Thought*, C3 *few-shot* aleatório, C4 *few-shot* por semelhança (*embeddings* MiniLM-L6, D27). Detalhes em `docs/decisoes.md`, D15–D27. Os dados foram atualizados a 10 dez. e tudo voltou a correr (D26).
- **O classificador ICL é um estimador do scikit-learn** (`src/icl.py`): o `fit` guarda os exemplos do treino da partição e o `predict` pergunta ao LLM. Avalia-se com o mesmo `avaliacao.avaliar`. **Os exemplos do *prompt* vêm só do treino da partição.**
- **k ∈ {4, 8, 16}** na C3 e na C4, escolhido pela validação estratificada. O teste oficial só no fim de cada notebook de LLM, com as configurações fechadas.
- **`ChatOllama` com `temperature=0` e `seed=42`.** As respostas ficam em `resultados/icl/<llm>.jsonl` e **entram no repositório**, para os notebooks correrem sem GPU.
- Resposta sem `HUM` nem `LLM` → classe maioritária do treino, e conta como inválida (reportar o número).
- **Forma do *prompt* (D22):** a pergunta vai entre « » e o turno do utilizador é só `Pergunta: «…»`. Na C2, o "Vamos pensar passo a passo." vai no turno de sistema: a seguir à pergunta, os LLM liam-no como parte dela.
- **Registo contínuo:** tudo o que se corre na Meta 3 (testes, execuções dos notebooks, problemas) regista-se em `docs/registo_meta3.md`, logo a seguir: o quê, porquê, como, resultados, achados e consequências. Os achados acumulam-se no topo do ficheiro; os dados brutos ficam em `docs/registo_meta3/`.

## Convenções

- **Língua:** português europeu em todo o texto (notebooks, comentários, docs, relatório). Termos técnicos em inglês ficam em itálico no relatório (*embeddings*, *fine-tuning*).
- **Nada de referências internas nos entregáveis.** Nos notebooks, no `src/` e no relatório não se citam fichas das aulas ("Ficha 3", "Exercício 3.2"), decisões ("D4", "D12") nem ficheiros de `docs/` (`decisoes.md`, `plano.md`, notas das aulas). Esses documentos não são entregues, e as referências tornam o texto artificial. Escreve-se a razão por extenso quando for precisa ("as *stopwords* ficam porque as palavras funcionais são sinal de estilo"). As referências só se usam nos documentos internos (`docs/`, `CLAUDE.md`, README, descrições de PR e issues).
- **Código:** Python 3, scikit-learn, sentence-transformers, langchain-ollama (versões fixadas no `requirements.txt`). O NLTK e o spaCy saíram das dependências porque nenhum notebook os usa. O estilo segue as fichas das aulas (material da cadeira, não incluído), porque os docentes conhecem esse código.
- Os notebooks têm de correr do início ao fim sem erros (requisito de entrega).
- Os notebooks são guardados sem outputs e sem metadados do *kernel* (`nbstripout`, configurado em `.gitattributes`; cada clone corre `nbstripout --install` e `git config filter.nbstripout.extrakeys "metadata.kernelspec metadata.language_info metadata.vscode"`). Se o `git pull` bloquear por metadados de notebooks, `git add notebooks/` resolve.
- Não se fazem commits de modelos treinados, *embeddings* em cache ou ficheiros grandes. Exceção: as respostas dos LLM em `resultados/icl/` (são resultados, não modelos).
- As decisões novas são registadas em `docs/decisoes.md`, com data, motivo e evidência.
- O relatório da Meta 2 está em `docs/relatorio/relatorio.tex` e não se altera. O relatório final fica em `docs/relatorio_final/`. Os números nas tabelas vêm dos notebooks, nunca inventados. Os valores provisórios ficam marcados com `\todo{}`.

## Git

- **Nunca fazer commit nem push diretamente para a `main` ou a `dev`.**
- Cada bloco ou funcionalidade tem o seu ramo, criado a partir da `dev` atualizada (p. ex. `bloco-1-dados`, `modelo-a-tfidf`). O *pull request* vai para a `dev` (`gh pr create --base dev`).
- A `dev` só passa para a `main` antes de uma entrega, por *pull request*.
- Cada bloco tem um issue (milestone "Meta 3"): #28 organização, #29 código ICL (`src/icl.py`), #30 AMALIA (Emerson), #31 Gemma (Gonçalo), #32 comparação e análise, #33 relatório final, #34 entrega. A descrição de cada PR começa por `Closes #N`. Ir marcando as tarefas do issue à medida que ficam feitas. Os issues da Meta 2 (#2–#10) estão fechados.
- O grupo trabalha em Windows (Emerson) e macOS (Gonçalo). Os caminhos no código são relativos e usam `pathlib` ou `/`, nunca `\`.

## Estrutura

- `data/`: TSV de treino e teste (não alterar) e `particoes.json` (gerado pelo `01_dados`; o `src.dados` lê as partições daqui)
- `src/`: `dados.py` (carregamento e partições), `avaliacao.py` (protocolo dos três cenários) e `icl.py` (classificador por *in-context learning*, Meta 3)
- `notebooks/`: um notebook por bloco, numerados. Meta 2: `01_dados` a `05_analise`. Meta 3: `06_icl_amalia`, `07_icl_gemma`, `08_comparacao`. Fazem `sys.path.insert` da raiz para importar `src`
- `resultados/`: CSV com as métricas de cada modelo; `resultados/icl/` com as respostas dos LLM
- `docs/plano.md` e `docs/plano_meta3.md`: plano e divisão de tarefas de cada meta
- `docs/decisoes.md`: registo de decisões
- `docs/registo_meta3.md` e `docs/registo_meta3/`: diário da Meta 3 (testes, resultados, achados) e os dados brutos
- Notas sobre o material das aulas: material da cadeira, não incluído
- `docs/relatorio/`: relatório da Meta 2 em LaTeX; `docs/relatorio_final/`: relatório final
