# PLN 2026/27 — Projeto "LLMs, LLMs Everywhere..."

Projeto de Processamento de Linguagem Natural (LIACD, Universidade de Coimbra).

**Grupo:** Emerson Neto e Gonçalo Bento

## Meta 2: Classificação de texto por autor (HUM vs LLM)

Classificar cada **pergunta** do conjunto de dados compilado pelos docentes como escrita por um humano (`HUM`) ou gerada pelo LLM AMALIA (`LLM`). Treinamos pelo menos dois modelos supervisionados com representações diferentes e comparamos o seu desempenho.

- **Entrega:** 6 de novembro de 2026 (código + relatório de 3 páginas)
- **Defesa:** 9 de novembro de 2026

## Estrutura

```text
data/                    conjunto de dados dos docentes (treino e teste) e particoes.json
src/                     código partilhado: dados.py (carregar, partições), avaliacao.py (protocolo)
notebooks/               01_dados, 02_modelo_a, 03_modelo_b, 04_avaliacao, 05_analise
resultados/              métricas e previsões de cada modelo em CSV (juntam-se no 04_avaliacao)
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

- **Cada bloco tem um issue no GitHub** (milestone "Meta 2"), com a lista de tarefas e o responsável. Antes de começar, ver qual é o issue.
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
