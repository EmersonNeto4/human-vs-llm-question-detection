> Original working README of the course project (Portuguese), kept for reference. Some files it mentions
> (the class dataset, the project brief, `docs/aulas.md` and the cached LLM answers) are not included in this public version.

# PLN 2026/27 — Projeto "LLMs, LLMs Everywhere..."

Projeto de Processamento de Linguagem Natural (LIACD, Universidade de Coimbra).

**Grupo:** Emerson Neto e Gonçalo Bento

## Meta 3 (atual): *in-context learning*

A mesma tarefa da Meta 2, agora sem treinar nenhum modelo: o AMALIA (`teex/amalia:q4_K_M`) e o Gemma 3 12B (`gemma3:12b`) classificam cada pergunta a partir de instruções e exemplos no *prompt*. Há quatro configurações: *zero-shot*, *zero-shot* com *Chain-of-Thought*, *few-shot* com exemplos aleatórios e *few-shot* com os exemplos mais parecidos. Avaliam-se com o mesmo protocolo e são comparadas com os modelos supervisionados da Meta 2.

- **Entrega:** 11 de dezembro de 2026 (código + relatório final de 7 páginas + referências)
- **Defesa final:** 14 a 18 de dezembro de 2026
- Plano em [docs/plano_meta3.md](docs/plano_meta3.md)

## Meta 2 (entregue): Classificação de texto por autor (HUM vs LLM)

Classificar cada **pergunta** do conjunto de dados compilado pelos docentes como escrita por um humano (`HUM`) ou gerada pelo LLM AMALIA (`LLM`). Treinamos pelo menos dois modelos supervisionados com representações diferentes e comparamos o seu desempenho.

- **Entrega:** 6 de novembro de 2026 (código + relatório de 3 páginas). O estado entregue tem a *tag* `meta-2` (`git checkout meta-2`).
- **Defesa:** 9 de novembro de 2026

## Estrutura

```text
data/                    conjunto de dados dos docentes (treino e teste) e particoes.json
src/                     código partilhado: dados.py (carregar, partições), avaliacao.py (protocolo),
                         icl.py (classificador por in-context learning, Meta 3)
notebooks/               Meta 2: 01_dados, 02_modelo_a, 03_modelo_b, 04_avaliacao, 05_analise
                         Meta 3: 06_icl_amalia, 07_icl_gemma, 08_comparacao
resultados/              métricas e previsões de cada modelo em CSV
  icl/                   respostas dos LLM (Meta 3), para os notebooks correrem sem GPU
docs/
  plano.md               plano da Meta 2
  plano_meta3.md         plano da Meta 3
  decisoes.md            registo das decisões tomadas e porquê
  registo_meta3.md       diário da Meta 3: testes, resultados e achados (dados em registo_meta3/)
  aulas.md               o que aproveitamos das fichas e teóricas das aulas
  enunciado_projeto.pdf  enunciado do projeto
  relatorio/             relatório da Meta 2 em LaTeX
  relatorio_final/       relatório final (Meta 3)
requirements.txt         dependências Python
```

## Dados

| Ficheiro | Perguntas | HUM | LLM |
| --- | --- | --- | --- |
| `data/dataset_PLN_train.tsv` | 342 (340 usadas) | 176 (175) | 166 (165) |
| `data/dataset_PLN_test.tsv` | 86 | 44 | 42 |

Colunas: `Autor` (grupo que criou a pergunta), `Tema`, `Pergunta`, `Método` (etiqueta HUM/LLM), `Resposta`. São 22 temas, um por grupo. No treino sai uma pergunta repetida com etiquetas contraditórias (ver [docs/decisoes.md](docs/decisoes.md), D3).

**Nos notebooks, carregar sempre os dados e as partições através de `src`**, para todos os modelos serem avaliados da mesma forma:

```python
from src import dados, avaliacao
treino, teste = dados.carregar_treino(), dados.carregar_teste()
resultados = avaliacao.avaliar("TF-IDF + RegLog", pipeline, treino, teste)
avaliacao.guardar(resultados, "modelo_a")
```

## Como correr

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
nbstripout --install
git config filter.nbstripout.extrakeys "metadata.kernelspec metadata.language_info metadata.vscode"
jupyter notebook notebooks/
```

Se o PowerShell bloquear o `Activate.ps1`, correr primeiro `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

**macOS (Terminal):**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
nbstripout --install
git config filter.nbstripout.extrakeys "metadata.kernelspec metadata.language_info metadata.vscode"
jupyter notebook notebooks/
```

No macOS usa-se `python3` para criar o ambiente, porque `python` pode não existir. Depois de ativar o ambiente, `python` e `pip` já apontam para o `.venv`. Se `python3` não existir, instalar com `brew install python` ou a partir de python.org. Para sair do ambiente: `deactivate` (igual nos dois sistemas).

O `nbstripout --install` faz-se **uma vez por clone**, com o ambiente ativado. Configura o git para guardar os notebooks **sem outputs**, o que dá *diffs* pequenos e menos conflitos. O ficheiro `.gitattributes` já está no repositório, mas o filtro é local e cada um tem de o ativar. Para confirmar: `nbstripout --status`.

A linha `git config filter.nbstripout.extrakeys ...` também se corre **uma vez por clone**. Faz o filtro retirar os metadados do *kernel* (`kernelspec`, `language_info`, `vscode`), que o VS Code reescreve sempre que se abre um notebook e que dependem do computador. Assim os notebooks no repositório não trazem metadados do Windows de um nem do Mac do outro.

**Se o `git pull` falhar com "Your local changes … would be overwritten" num notebook:** correr `git add notebooks/` e repetir o `git pull`. Se a alteração for só de metadados, desaparece sem criar nada para commit. Se continuar a falhar, a alteração é real: fazer commit ou `git stash`.

Também corre no Google Colab: basta carregar as pastas `data/` e `src/` e instalar o `requirements.txt`.

Os notebooks correm por ordem (`01` a `05`): o `04_avaliacao` e o `05_analise` leem os CSV que o `01`, o `02` e o `03` gravam em `resultados/`. A primeira execução do `03_modelo_b` descarrega os quatro modelos de *embeddings* (cerca de 1,6 GB).

**Meta 3:** o `06_icl_amalia` e o `07_icl_gemma` pedem as respostas aos LLM pelo Ollama, no Google Colab com GPU T4. Cada resposta fica em `resultados/icl/`. Com esses ficheiros, os notebooks voltam a correr em qualquer computador sem GPU nem Ollama. Só se chama o LLM para as respostas que faltam.

## Relatório

O rascunho está em [docs/relatorio/relatorio.tex](docs/relatorio/relatorio.tex). Para compilar:

```bash
cd docs/relatorio
pdflatex relatorio.tex
```

Também se pode carregar no Overleaf. O limite é de **3 páginas**.

## Fluxo de trabalho

### Ramos

```text
main      versões entregues (Meta 2, Meta 3); só recebe merges da dev
 └─ dev   ramo de integração (ramo por omissão no GitHub)
     ├─ bloco-1-dados
     ├─ modelo-a-tfidf
     ├─ modelo-b-embeddings
     └─ relatorio ...
```

- **Cada bloco tem um issue no GitHub** (milestone "Meta 3"; os da Meta 2 estão fechados), com a lista de tarefas e o responsável. Antes de começar, ver qual é o issue.
- **Ninguém faz push direto para a `main` nem para a `dev`.**
- Cada bloco ou funcionalidade tem o seu ramo, criado a partir da `dev`, e volta para a `dev` por *pull request*. O outro elemento revê antes do merge.
- A `dev` passa para a `main` por *pull request* só antes de cada entrega.
- Nomes dos ramos: minúsculas com hífens, a começar pelo bloco ou assunto (`bloco-1-dados`, `modelo-a-tfidf`, `relatorio-resultados`).

O plano gratuito do GitHub não bloqueia pushes diretos em repositórios privados, por isso esta regra depende de nós.

### Comandos do dia a dia

```bash
# começar um bloco novo
git switch dev
git pull
git switch -c bloco-1-dados

# guardar e enviar o trabalho
git add <ficheiros>
git commit -m "Carrega dados e cria partições"
git push -u origin bloco-1-dados

# abrir o pull request para a dev (escrever "Closes #N" na descrição)
gh pr create --base dev
```

Com `Closes #N` na descrição do PR (N = número do issue), o issue fecha sozinho quando o PR entra na `dev`. Ver os issues: `gh issue list` ou o separador *Issues* no GitHub.

Depois do merge, apagar o ramo e voltar à `dev` atualizada (`git switch dev && git pull`).

### Outras regras

- As decisões novas vão para [docs/decisoes.md](docs/decisoes.md), com a data e o motivo.
- **Notebooks:** o `nbstripout` retira os outputs no commit (o ficheiro local fica com eles). Antes da entrega, correr os notebooks de raiz para o professor ver os resultados. Evitar que os dois editem o mesmo notebook ao mesmo tempo, porque os conflitos em `.ipynb` são difíceis de resolver.
- Não se fazem commits de modelos treinados nem de *embeddings* guardados em disco (ver `.gitignore`). O enunciado pede para entregar só código e relatório.
