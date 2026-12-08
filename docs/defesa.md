# Guia da defesa da Meta 2 (seg. 16 nov. 2026, 10:30, ~10 min)

Documento interno (não é entregue). Uma secção por bloco: o que faz, porquê, números a saber e perguntas prováveis.

---

## 1. `src/dados.py` e `src/avaliacao.py`: o protocolo

### Ideia em uma frase
Todos os modelos são carregados, partidos e avaliados **pelo mesmo código**, por isso uma diferença de resultado vem do modelo e não da forma de o avaliar.

### `dados.py`
| Função | O que faz | Porquê |
| --- | --- | --- |
| `RAIZ = Path(__file__)...` | caminho absoluto da raiz | funciona em Windows e macOS, qualquer que seja a pasta de onde o notebook corre |
| `_ler` | lê o TSV e cria a coluna `id` = n.º da linha original | o `id` não muda depois de filtrar; serve para juntar previsões e para o `particoes.json` |
| `carregar_treino` | remove **as duas** ocorrências da pergunta repetida (`duplicated(keep=False)`) | "Em que ano foi fundada a Universidade de Coimbra?" é HUM num grupo e LLM noutro; ficar com uma = escolher a etiqueta à sorte. Ficam 340 (175 HUM, 165 LLM) |
| `particoes_estratificadas` | `StratifiedKFold(5, shuffle=True, random_state=42)` | mantém ~51/49 em cada partição; `shuffle` para as partições não dependerem da ordem do ficheiro, e a semente torna-as reprodutíveis |
| `particoes_por_tema` | `GroupKFold(5)` com `groups=Tema` | um tema nunca aparece nos dois lados; como 1 tema = 1 grupo, testa temas **e** grupos novos |
| `guardar_particoes` | grava os `id` de cada partição em JSON | reutilizar as mesmas partições na Meta 3 |

Cada partição: 272 perguntas de treino, 68 de validação (estratificada). Um erro em 68 vale ~1,5 pontos.

### `avaliacao.py`
| Função | O que faz |
| --- | --- |
| `METRICAS` | *accuracy*, F1 macro, precisão e recall de cada classe (`pos_label`); `zero_division=0` porque a classe maioritária nunca prevê LLM |
| `validar` | `cross_validate` nas partições dadas → média e desvio de cada métrica; com `com_treino=True` dá também o F1 no treino (*overfitting*) |
| `matriz_validacao` | `cross_val_predict`: cada pergunta do treino prevista uma vez por um modelo que não a viu (340 casos) |
| `testar` | treina nas 340 e prevê as 86 do teste |
| `avaliar` | os três cenários numa tabela (estratificada, por tema, teste) |
| `guardar` / `tabela_resumo` | CSV em `resultados/` e tabela "0,65 ± 0,04" |

### Porquê `Pipeline` + `clone`
Na Ficha 3 (Ex. 2.3): `fit_transform` no treino, `transform` no teste. Na validação cruzada há 5 treinos diferentes. Se o TF-IDF fosse ajustado às 340 perguntas antes da validação, o vocabulário e o IDF já incluíam as perguntas de validação, e o resultado ficava otimista (fuga de informação). Com o `Pipeline`, o `cross_validate` volta a ajustar o vetorizador em cada partição, só com as 272 de treino. O `clone` garante que cada avaliação começa de um modelo novo.

### Porquê 5 partições e não o `train_test_split` 70/30 da Ficha 3
Com 340 perguntas, uma divisão única daria ~100 perguntas de validação e um resultado que muda muito com a divisão. Com 5 partições, todas as perguntas são validadas uma vez e temos média ± desvio. O desvio (~±0,05) diz o que é ruído.

### Porquê F1 macro
Média do F1 das duas classes, com o mesmo peso. A classe maioritária tem *accuracy* de 51% mas F1 macro de **0,34** (F1 HUM ≈ 0,68, F1 LLM = 0). O F1 macro castiga um modelo que favorece uma classe. Também reportamos *accuracy*, precisão e recall por classe.

### Os três cenários
1. **Estratificada** → escolher hiperparâmetros e comparar modelos.
2. **Por tema** → generalização a temas/grupos nunca vistos (mede quanto do sinal é tema/grupo e não estilo).
3. **Teste oficial** → resultado final, uma vez por modelo, já com a configuração fechada. Temas já vistos (os 22 temas estão no treino e no teste). Nunca usado para escolher.

### Perguntas prováveis
1. *Porque removeram as duas ocorrências e não só uma?* → etiquetas contraditórias; ficar com uma seria escolher a etiqueta à sorte.
2. *Porque não ajustam o TF-IDF a todo o treino antes da validação?* → fuga de informação; o `Pipeline` reajusta em cada partição.
3. *Que diferença há entre a validação estratificada e por tema?* → a estratificada mistura temas (o modelo já viu o tema da pergunta); a por tema não (temas e grupos novos).
4. *Porquê F1 macro?* → 0,34 contra 51% na classe maioritária; dá o mesmo peso às duas classes.
5. *Porque não escolher pelo teste?* → o resultado no teste deixaria de ser uma estimativa honesta; seria afinar para aquelas 86 perguntas.
6. *Porquê `shuffle=True`?* → para as partições não dependerem da ordem das linhas do ficheiro (é a prática habitual); com `random_state=42` são sempre as mesmas. Nota: o TSV já vem misturado, por isso o efeito aqui é pequeno.

### Respostas afinadas (sessão 1)
- **Stateful = vocabulário + IDF**, calculados a partir dos documentos vistos.
- **Validação por tema retira duas fontes de sinal:** vocabulário do tema e estilo/*prompt* do grupo.
- **Teste:** "deixava de ser uma estimativa independente". Exemplo: o mpnet é o melhor no teste e não foi escolhido. Transparência: o teste é calculado no fim de cada notebook de modelo, nunca para escolher.

---

## 2. `01_dados.ipynb`

### Ideia em uma frase
Conhecer os dados antes de modelar: verificar que não há problemas, ver que não há atalho fácil, criar as partições, definir o mínimo a bater e decidir que a entrada é só a pergunta.

### Números a saber
- Treino bruto 342 → 340 (175 HUM / 165 LLM, 51,5%); teste 86 (44 HUM / 42 LLM).
- 22 temas, 1 tema = 1 grupo, todos os temas do teste estão no treino; 0 perguntas em comum treino/teste.
- Palavras por pergunta: 11,9 (HUM) contra 11,2 (LLM). Dígitos 25 contra 9; vírgulas 25 contra 14.
- Classe maioritária: F1 0,34, *accuracy* 51%.
- Entrada (F1, estratificada / por tema): só pergunta 0,64 / 0,59; pergunta + resposta 0,64 / 0,60; só resposta 0,52 / 0,49.

### Porquês
- **Sem `class_weight`:** as classes estão equilibradas.
- **`Tema`/`Autor` não são características:** cada tema é ~50/50, logo não dizem nada sobre o autor; a tarefa é sobre o texto.
- **Características por expressões regulares só na análise:** sinais fracos (o dígito, o mais forte, está em ~10% das perguntas).
- **GroupKFold com 5 e não LeaveOneGroupOut:** 22 partições de ~16 perguntas (cada uma vale 6 pontos) seriam muito ruidosas.
- **Só a pergunta:** (1) o enunciado define a tarefa sobre as perguntas; (2) as respostas sozinhas ficam ao nível do acaso e juntá-las não muda nada. Avaliado só na validação.
- ⚠️ **Não dizer** que os alunos corrigiram as respostas do AMALIA (hipótese não verificada).
- ⚠️ **`sublinear_tf=True` na secção 7 e não no Modelo A:** teste rápido só para decidir a entrada; em perguntas curtas as palavras quase não se repetem (tf = 1 → 1 + log 1 = 1), por isso o efeito é praticamente nulo.
- **Truque da secção 7:** troca-se o conteúdo da coluna `Pergunta` porque o `avaliacao.validar` lê sempre essa coluna.

### Perguntas prováveis
1. Porque verificaram perguntas em comum treino/teste? → senão o modelo decorava e o teste ficava inflacionado.
2. Porque é o teste "temas já vistos"? → os 22 temas estão no treino e no teste.
3. Conclusão das características superficiais? → não há atalho; esperar desempenho modesto.
4. Porque só a pergunta? → enunciado + evidência.
5. `sublinear_tf`? → ver acima.
6. Para que serve a classe maioritária? → mínimo a bater + confirmar que o protocolo funciona nos três cenários.

### Respostas afinadas (sessão 2)
- Conclusão das características superficiais: **não há atalho óbvio** (mesmo comprimento, mesmas aberturas) → desempenho modesto esperado. Dizer "sinais fracos", não "sem informação".
- `sublinear_tf`: modelo fixo só para decidir a entrada **e** em perguntas curtas tf = 1 → 1 + log 1 = 1, efeito nulo.

---

## 3. `02_modelo_a.ipynb` (TF-IDF)

### Ideia em uma frase
Representação esparsa (palavras e pedaços de palavras) com dois classificadores lineares; a variante do TF-IDF e o `C` escolhidos só pela validação estratificada.

### Números a saber
- Grelha: 3 variantes × `C` ∈ {0,01; 0,1; 1; 10; 100}. Tudo entre 0,63 e 0,65, exceto `C = 0,01`.
- LinearSVC (caracteres 2–5, `C = 10`): 0,65 ± 0,07 / 0,58 ± 0,03 / 0,71.
- Reg. logística (palavras + caracteres, `C = 100`): 0,64 ± 0,06 / 0,61 ± 0,01 / 0,71.
- 3 739 a 16 946 colunas; F1 treino 1,00 a partir de `C = 1`, validação ~0,64.
- Matriz na validação: LinearSVC 117/175 HUM, 104/165 LLM; RegLog 111/175 HUM, 108/165 LLM.
- *Stopwords* (só palavras): com 0,63 / 0,60; sem 0,63 / 0,50.

### Porquês
- **TF-IDF e não contagens:** o IDF baixa o peso dos termos que aparecem em todas as perguntas; a norma L2 tira o efeito do comprimento.
- **`char_wb` 2–5:** terminações, acentos, pontuação colada; robusto a flexões (papel parecido com o do *stemmer*).
- ⚠️ **Tokenizador por omissão ignora palavras de 1 letra** ("é", "o", "a"): a variante de palavras não tem "qual é" nem "o que". Os caracteres captam-nas.
- **Stopwords ficam:** sem elas sobra vocabulário de tema → por tema cai para 0,50.
- **Lineares:** padrão para texto esparso com colunas ≫ exemplos. KNN (distâncias sem sentido em 17 000 dimensões), Random Forest (fraco com esparso e poucos dados), SVC linear ≈ LinearSVC. Mesmos classificadores nas duas representações; MultinomialNB testado (0,63 / 0,53) e não aceita valores negativos dos *embeddings*. ⚠️ KNN e RF **não foram testados**.
- **`C`:** inverso da regularização; grelha em potências de 10 porque o efeito é multiplicativo. `C = 0,01` → perto da classe maioritária.
- **Escolha num empate:** regra fixada antes (maior média na estratificada); a conclusão não depende dela. Alternativa: o mais simples dentro de um desvio.
- **Overfitting não afeta a escolha:** escolha pela validação; aumentar `C` não piora a validação.
- **Teste 0,71 > validação 0,65:** 340 vs 272 no treino; temas já vistos (vocabulário de tema); 86 perguntas (1 erro = 1,2 pontos, a diferença são ~5 perguntas).
- **Termos pela RegLog e não pelo LinearSVC:** o LinearSVC só tem caracteres, ilegíveis.
- **Tentativas fora dos notebooks (só no registo interno):** bigramas por classe 0,53 / 0,47; classes gramaticais (spaCy) 0,58 / 0,50.
- **Não afinado:** `min_df`/`max_df`/`max_features` (com 340 perguntas, `min_df=5` cortava quase tudo), `strip_accents`, `lowercase`, *stemming*.

### Respostas afinadas (sessão 3)
- **IDF mede raridade, não discriminação.** Não conhece as etiquetas (é não supervisionado). Quem aprende o que separa HUM de LLM é o classificador. Juntar: norma L2 (tira o efeito do comprimento); em perguntas curtas tf ≈ 1, o ganho vem do IDF e da normalização.
- **"Robustez" a quê:** flexões (pergunta/perguntas, foi/foram), acentos e erros, pontuação colada ("?"), palavras de 1 letra que o tokenizador de palavras ignora, terminações (-mente, -ção). Evidência: a variante de caracteres foi a escolhida pelo LinearSVC.
- **Stopwords com o número:** estratificada 0,63 nas duas; por tema 0,60 → 0,50. Palavras funcionais = sinal de estilo (estilometria clássica).
- **`C` = inverso da força da regularização.** `C` pequeno → pesos encolhidos para perto de zero → prevê quase sempre a mesma classe. `C = 0,01`: RegLog 0,34 (igual à classe maioritária), LinearSVC 0,39.
- **Teste 0,71:** três razões (340 vs 272; temas já vistos; 86 perguntas = ruído). Extra: 0,65 ± 0,07 vai de 0,58 a 0,72, por isso 0,71 está dentro da variação das partições.
- **Lineares, dito em concreto:** 340 exemplos e 4 000–17 000 colunas esparsas → quase sempre linearmente separável; linear + regularização é o padrão; rápido; pesos legíveis (termos); mesmos classificadores nas duas representações. KNN e RF não testados.

---

## 4. `03_modelo_b.ipynb` (*sentence embeddings*)

### Ideia em uma frase
Representação densa: cada pergunta vira o vetor de um modelo pré-treinado; por cima, **os mesmos dois classificadores** do Modelo A, para a comparação medir só a representação.

### Números a saber
- 4 modelos: MiniLM-L6 (inglês, 384 dim.), MiniLM-L12 (multilingue, 384), mpnet (multilingue, 768), Serafim 100m (português, 768). Confirmar as dimensões ao correr (célula 3 imprime-as).
- Grelha: 2 classificadores × 4 *embeddings* × 5 `C`, só estratificada. Tudo entre 0,55 e 0,60.
- Escolhido pelos dois: **MiniLM-L12**. RegLog `C = 100`: 0,60 ± 0,05 / 0,56 ± 0,07 / 0,58. LinearSVC `C = 10`: 0,60 ± 0,07 / 0,56 ± 0,08 / 0,59.
- Melhor dos dois pela estratificada: RegLog (0,604 contra 0,598). Teste: HUM 28/44, LLM 22/42 (recall LLM 0,52; LinearSVC 0,57).
- Por tema: MiniLM-L12 cai 4 pontos (0,60 → 0,56); os outros caem para 0,49–0,52 (≈ acaso).
- mpnet no teste: 0,61 (RegLog) e 0,63 (LinearSVC), **não escolhido**.
- Serafim: último na estratificada (0,57 e 0,55).

### Porquês
- **O que é:** vetor denso (centenas de dimensões, todas com valor) que representa o **significado** da frase; frases com o mesmo sentido ficam próximas (semelhança de cosseno). O TF-IDF é esparso, ajustado aos nossos dados, e representa a **forma** (que palavras e pedaços aparecem).
- **Quatro modelos:** a língua do modelo é a dúvida natural (inglês, multilingue, português), como na comparação das aulas. O modelo de *embeddings* é um hiperparâmetro, tal como a variante do TF-IDF. O plano tinha só o MiniLM-L12; juntámos os outros para não depender de uma escolha arbitrária.
- **Classe `Embeddings` (transformador do scikit-learn):** para caber no `Pipeline` e no protocolo comum.
  - `fit` não faz nada → nada se aprende com os nossos dados → sem fuga de informação. O que se ajusta em cada partição é só o classificador.
  - *Cache* global partilhada entre partições **não é fuga**: o vetor de uma pergunta depende só dessa pergunta, não das outras. (Diferente do TF-IDF, cujo IDF depende de todos os documentos vistos.)
  - *Cache* em memória: 40 configurações × 5 partições; sem *cache* o `encode` repetia-se centenas de vezes.
  - CPU (`device="cpu"`): os mesmos números em Windows e macOS.
- **`tol=1e-8`:** com `C` alto, o treino é separável (centenas de dimensões para 272 perguntas) e o otimizador, com a tolerância por omissão, para antes do ótimo. Os vetores mudam ~1e-6 conforme o lote e a máquina, e isso mudava o resultado (0,598 contra 0,595 no mesmo modelo). Com `tol=1e-8` chega-se ao ótimo, que é único. No TF-IDF não é preciso: é determinístico.
- **Porque o TF-IDF ganha:** os *embeddings* foram treinados para que frases com o mesmo sentido fiquem iguais (paráfrases). HUM e LLM perguntam o mesmo de maneiras diferentes → os *embeddings* apagam precisamente a diferença que queremos. É a forma que distingue os autores.
- **Serafim último:** o problema não é a língua; é o tipo de representação (significado).
- **mpnet não escolhido:** o teste não serve para escolher; na estratificada empata com o MiniLM-L12 (0,58 contra 0,60) e cai mais por tema. 86 perguntas: 1 erro = 1,2 pontos.
- **Porque não *fine-tuning* (BERTimbau):** 340 exemplos são poucos para afinar um *transformer* (≈ 100 milhões de parâmetros → *overfitting*); precisava de GPU e de várias sementes; e queríamos comparar representações com os mesmos classificadores. A Meta 3 já traz os LLM.
- **Porque não MultinomialNB aqui:** os *embeddings* têm valores negativos; o NB multinomial espera contagens.
- ⚠️ **Não escalados (sem `StandardScaler`):** não foi testado. Resposta: as dimensões já saem numa escala parecida e os classificadores são regularizados; seria uma variação a experimentar.
- ⚠️ **Escolha pouco segura:** os quatro estão dentro do desvio (±0,05 a 0,08). O próprio notebook diz isto.
- **Truncagem:** as perguntas têm ~12 palavras, muito abaixo do limite de *tokens* destes modelos.

### Perguntas prováveis
1. O que é um *sentence embedding* e em que difere do TF-IDF?
2. A *cache* é partilhada entre partições: não há fuga?
3. Porquê quatro modelos e como escolheram?
4. O mpnet é melhor no teste: porque não o escolheram?
5. Porque perdem os *embeddings*? E o Serafim?
6. Para que serve `tol=1e-8`?
7. Porque não *fine-tuning* de um BERT?

### Respostas afinadas (sessão 4)
- **Definição:** "dá a cada pergunta um vetor **denso** num espaço comum, treinado para que frases com o mesmo sentido fiquem próximas". Significado contra forma.
- **Cache:** juntar o contraste: o IDF depende de todos os documentos vistos; o vetor de um *embedding* não. E o `fit` não faz nada.
- **Quatro modelos:** dizer o eixo (língua: inglês, multilingue ×2, português) e o critério (grelha 4 × 5 `C` por classificador, maior F1 médio na estratificada → MiniLM-L12 nos dois).
- **mpnet:** com factos: na estratificada 0,58 contra 0,60; por tema cai mais (0,52); escolher pelo teste tirava-lhe a independência; 0,63 contra 0,59 são ~3–4 perguntas em 86.
- **Porque perdem:** foram treinados para dar o mesmo vetor a paráfrases; HUM e LLM são, muitas vezes, a mesma pergunta com outra forma.
- **`tol=1e-8`, o mecanismo:** `C` alto → treino separável → com `tol` por omissão o otimizador para antes do ótimo → diferenças de ~1e-6 nos vetores (lote, máquina) mudavam o resultado (0,598 contra 0,595 no **mesmo** modelo e na mesma execução) → com `tol=1e-8` chega-se ao ótimo, que é único. Não é só "SOs diferentes".
- ***Fine-tuning*:** juntar o argumento de desenho: queríamos comparar representações com os mesmos classificadores; os LLM entram na Meta 3.

---

## 5. `04_avaliacao.ipynb` (tabela final)

### Ideia em uma frase
Não treina nada: junta os CSV dos notebooks 01–03, faz a tabela final, escolhe o melhor modelo pela estratificada e mostra as matrizes no teste (a partir das previsões gravadas).

### Tabela final (F1 macro; *accuracy* entre parênteses no teste)
| Modelo | Estratificada | Por tema | Teste |
| --- | --- | --- | --- |
| Classe maioritária | 0,34 ± 0,00 | 0,34 ± 0,01 | 0,34 (51%) |
| TF-IDF car. + LinearSVC (`C = 10`) ★ | 0,65 ± 0,07 | 0,58 ± 0,03 | 0,71 (61/86) |
| TF-IDF pal.+car. + RegLog (`C = 100`) | 0,64 ± 0,06 | 0,61 ± 0,01 | 0,71 (61/86) |
| *Embeddings* MiniLM-L12 + RegLog (`C = 100`) | 0,60 ± 0,05 | 0,56 ± 0,07 | 0,58 (50/86) |
| *Embeddings* MiniLM-L12 + LinearSVC (`C = 10`) | 0,60 ± 0,07 | 0,56 ± 0,08 | 0,59 (51/86) |

### Matrizes no teste (certas / total por classe)
| Modelo | HUM | LLM | recall HUM | recall LLM |
| --- | --- | --- | --- | --- |
| TF-IDF + LinearSVC | 33/44 | 28/42 | 0,75 | 0,67 |
| TF-IDF + RegLog | 30/44 | 31/42 | 0,68 | 0,74 |
| *Emb.* + RegLog | 28/44 | 22/42 | 0,64 | 0,52 |
| *Emb.* + LinearSVC | 27/44 | 24/42 | 0,61 | 0,57 |

### As quatro conclusões
1. Todos bem acima da referência nos três cenários.
2. TF-IDF > *embeddings* nos três cenários, com os dois classificadores (maior diferença no teste: 61 contra 50–51 certas).
3. Dentro de cada representação os classificadores empatam → **a representação pesa mais do que o classificador**.
4. Todos descem por tema (3 a 7 pontos) → parte do sinal é tema/grupo.

### Porquês
- **Notebook separado que só lê CSV:** cada notebook de modelo grava os resultados com o mesmo protocolo; aqui não se pode "afinar" nada sem querer. As matrizes são recalculadas das previsões gravadas e confirmadas com a *accuracy* dos CSV (`assert`).
- **Melhor = LinearSVC (0,648 contra 0,644):** regra fixada (maior média na estratificada). É um empate (desvio ±0,06–0,07). A conclusão a tirar é TF-IDF contra *embeddings*.
- ⚠️ **"A RegLog generaliza melhor por tema (0,61 ± 0,01 contra 0,58), porque não a escolheram?"** → o cenário por tema é de análise, não de escolha; a regra foi fixada antes; a diferença está dentro do desvio; escolher a RegLog não mudava nenhuma conclusão. A RegLog é a mais estável (desvio 0,01) — dizer isso como observação, sem trocar a escolha.
- **Os dois TF-IDF acertam 61/86, com erros diferentes:** o LinearSVC favorece HUM (recall 0,75 contra 0,67), a RegLog favorece LLM (0,74 contra 0,68).
- ***Accuracy* ≈ F1 macro nos modelos:** classes equilibradas e modelos sem preferência forte por uma classe. Na classe maioritária não (51% contra 0,34): é aí que se vê porque o F1 macro é a métrica principal.
- **Recall LLM baixo nos *embeddings* (0,52–0,57):** deixam passar perguntas do LLM como humanas; coerente com "o significado é o mesmo, muda a forma".
- **Sem desvio no teste:** é um único valor (um treino em 340, uma avaliação em 86).
- ⚠️ **Não houve teste estatístico** (p. ex. McNemar no teste, ou t emparelhado nas partições). Resposta honesta: não fizemos; a diferença TF-IDF/*embeddings* repete-se nos três cenários e com os dois classificadores (consistência); a diferença entre os dois TF-IDF é ruído. Seria o passo seguinte.

### Perguntas prováveis
1. Qual é o melhor modelo e porquê esse?
2. A RegLog é melhor por tema: porque não a escolheram?
3. Os dois TF-IDF têm 0,71 no teste: são iguais?
4. Porque é que *accuracy* e F1 macro quase coincidem nos modelos e não na referência?
5. O TF-IDF é mesmo melhor do que os *embeddings*, ou é ruído?
6. O que diz a matriz de confusão dos *embeddings*?

### Respostas afinadas (sessão 5)
- **Melhor modelo:** dizer a configuração (caracteres 2–5, `C = 10`; 0,65 / 0,58 / 0,71; 61/86) **e** que é um empate com a RegLog (0,648 contra 0,644). A conclusão é TF-IDF contra *embeddings*.
- **RegLog por tema:** juntar "a diferença está dentro do desvio".
- **Os dois TF-IDF:** com números: 33/44 HUM e 28/42 LLM contra 30/44 e 31/42.
- ***Accuracy* ≈ F1:** responder à segunda metade: na classe maioritária a *accuracy* é 51% e o F1 0,34, porque nunca prevê LLM (F1 LLM = 0). **É isso** que justifica o F1 macro, não o equilíbrio das classes.
- ***Embeddings*:** recall LLM 0,52 e 0,57, ligado a "o significado é o mesmo, muda a forma".

---

## 6. `05_analise.ipynb` (análise)

### Ideia em uma frase
Perceber **o que** os modelos aprenderam e **onde** falham, só com resultados e previsões já gravados (volta a treinar o Modelo A só para lhe ver os pesos e as previsões por tema; nada é escolhido aqui).

### As cinco partes e os números
1. **Queda estratificada → por tema:** TF-IDF 4 a 7 pontos (RegLog 0,04, LinearSVC 0,07); *embeddings* 4 a 9 (MiniLM-L6, o inglês, é o que mais cai e fica em 0,50–0,51). Teste acima da estratificada só no TF-IDF (e no mpnet).
2. **Temas difíceis** (previsões da validação por tema do melhor modelo, LinearSVC de caracteres):
   - *accuracy* por tema de 0,38 (Videojogos) a 0,81 (Cinema); ~16 perguntas por tema → 1 pergunta ≈ 6 pontos → ruidoso;
   - **5 de 22 temas**: o modelo dá > 75% (ou < 25%) das perguntas a HUM, quando a proporção real é ~50%;
   - **Pintura:** diz LLM a 14 de 15. As LLM seguem um molde curto ("Em que país nasceu Frida Kahlo?"), 7,2 palavras contra 10,3 nas HUM, e as HUM também têm "em que";
   - **Vinhos:** diz HUM a todas. As LLM são longas e descritivas (13,8 palavras contra 10,4; a média LLM do treino é 11,2);
   - correlação *accuracy* do tema × desequilíbrio das previsões = −0,25 (fraca: não é a única causa).
3. **Termos com mais peso** (RegLog, só n-gramas de palavras, 15 para cada lado):
   - **14 de 30 num só tema** ("oeste", "maior animal", "primeiro filme", "felino", "edição") → vocabulário de tema decorado; ajuda no teste, não em temas novos;
   - **8 de 30 em ≥ 5 temas** → candidatos a estilo. HUM: "os" (23 contra 7), "mais" (29 contra 11), "com" (19 contra 8), "tradicional" (7 contra 0). LLM: "em" (61 contra 43), "qual" (86 contra 75), "que país" (9 contra 1), "conquistou" (6 contra 0);
   - os de estilo frequentes são fracos; os fortes são raros.
4. **Erros no teste** (4 modelos finais):
   - 37 perguntas certas pelos quatro, **12 erradas pelos quatro** (5 HUM, 7 LLM);
   - melhor TF-IDF e melhor *embeddings*: **14 erros em comum**; o TF-IDF falha 11 que os *embeddings* acertam, os *embeddings* falham 22 que o TF-IDF acerta → captam sinais diferentes;
   - três causas das 12: (a) vocabulário de tema que engana ("edição", só nos Jogos Olímpicos, 4 de 5 LLM, numa pergunta HUM); (b) palavras "humanas" em perguntas LLM ("mais", "com"); (c) perguntas sem marcas de estilo ("Quantos habitantes tem o distrito de Coimbra?") — o mesmo limite da pergunta repetida.
5. **Características superficiais:** dígitos 14,3% HUM contra 5,5% LLM; vírgulas 14,3% contra 8,5%; aspas 3,4% contra 6,1%; "Em que" 9,1% contra 14,5%; "Qual" 38,3% contra 50,3%. No teste (indicativo): acerta 7/8 HUM com dígitos, só 2/5 HUM que começam por "Em que".

### Porquês
- **Termos pela RegLog e temas pelo LinearSVC:** os temas usam o melhor modelo; os termos precisam de n-gramas de palavras legíveis, e o LinearSVC só tem caracteres.
- **Contar em quantos temas aparece o termo:** é o critério simples para separar tema (1 tema) de estilo (muitos temas).
- **"Termos culpados" = valor TF-IDF × peso:** é a contribuição de cada termo para a decisão de um modelo linear (a decisão é a soma destas contribuições).
- **Analisar o teste não é batota:** a configuração já estava fechada; aqui só se descreve, não se escolhe.
- **Efeito de grupo = efeito de *prompt*:** cada grupo escreveu o seu *prompt* para o AMALIA → o "estilo LLM" muda de grupo para grupo e não se transfere. É a razão de fundo da queda por tema.
- ⚠️ **Causalidade:** dizer "parece", "candidatos a estilo". Com 340 perguntas e ~16 por tema, são indícios.

### Se perguntarem "como melhorariam?"
- Juntar TF-IDF e *embeddings* (*ensemble*), porque erram em perguntas diferentes (só 14 erros em comum).
- Representações que tirem o vocabulário de tema (tentámos classes gramaticais: 0,58 / 0,50, não ajudou).
- Mais dados por grupo / *prompts* mais variados.
- Meta 3: LLM com *in-context learning*, com as mesmas partições (`particoes.json`).

### Perguntas prováveis
1. Porque cai o desempenho em temas novos? Que evidência têm?
2. O que se passa na Pintura e nos Vinhos?
3. Como distinguem termos de tema de termos de estilo?
4. Que tipo de perguntas nenhum modelo acerta?
5. O que significa TF-IDF e *embeddings* terem só 14 erros em comum?
6. Analisar erros no teste não é usar o teste?
7. Como melhorariam?

### Respostas afinadas (sessão 6)
- **Queda por tema, com a causa e a evidência:** duas fontes, (1) vocabulário de tema (14 de 30 termos num só tema) e (2) estilo do grupo/*prompt* (5 de 22 temas com previsões quase todas de uma classe). Os números da queda são o sintoma; isto é a explicação.
- **Pintura/Vinhos, fechar com a conclusão:** cada grupo escreveu o seu *prompt* → o "estilo LLM" muda de grupo para grupo e não se transfere. Pintura: diz LLM a 14 de 15, e as HUM também têm "em que". Vinhos: LLM 13,8 palavras contra 10,4 nas HUM.
- **Tema contra estilo:** é uma heurística (n.º de temas em que o termo aparece): 14 de 30 num só tema, 8 de 30 em ≥ 5.
- **12 erradas por todos (5 HUM, 7 LLM), três causas:** vocabulário de tema que engana ("edição"), palavras "humanas" em perguntas LLM ("mais", "com"), perguntas sem marcas de estilo.
- **Ensemble:** juntar o número: 14 erros em comum.
- **Melhorias:** nunca acabar em "etc."; fechar com a Meta 3 (LLM com *in-context learning*, mesmas partições).

---

## 7. Ensaio dos 10 minutos

### Divisão (segue quem fez cada bloco; **os dois têm de saber tudo**, a nota pode ser individual)
| Tempo | Quem | O quê | Mostrar |
| --- | --- | --- | --- |
| 0:00–0:45 | Emerson | Abertura: tarefa, dados, métrica | enunciado / `01_dados` topo |
| 0:45–2:00 | Emerson | `src/`: protocolo dos três cenários | `dados.py`, `avaliacao.avaliar` |
| 2:00–3:00 | Emerson | `01_dados`: verificações, sem atalho, só a pergunta | tabela da secção 7 |
| 3:00–4:30 | Emerson | `02_modelo_a`: TF-IDF | grelha de `C`, tabela final do notebook |
| 4:30–6:00 | Gonçalo | `03_modelo_b`: *embeddings* | classe `Embeddings`, tabela de comparação |
| 6:00–7:15 | Gonçalo | `04_avaliacao`: tabela final, 4 conclusões | tabela F1, matriz do melhor |
| 7:15–8:45 | Gonçalo | `05_analise`: tema/grupo, termos, erros | Pintura/Vinhos, termos, 12 erros |
| 8:45–9:30 | Gonçalo | Conclusão + Meta 3 | resumo do `05` |

Com interrupções não há tempo para tudo: cada bloco tem uma **frase obrigatória** (abaixo). Se a professora interromper muito, diz-se só essa e passa-se ao seguinte.

### Frases obrigatórias
- **Abertura:** "Classificamos perguntas como humanas ou geradas pelo AMALIA, só a partir do texto da pergunta. 340 perguntas de treino, 86 de teste, 22 temas, cada tema feito por um grupo. Métrica principal: F1 macro; a classe maioritária dá 0,34."
- **`src/`:** "Todos os modelos passam pelo mesmo código: as mesmas partições e as mesmas métricas. Avaliamos em três cenários: validação estratificada para escolher, validação por tema para medir a generalização a temas e grupos novos, e o teste oficial, uma vez no fim e nunca para escolher. O `Pipeline` garante que o TF-IDF é ajustado só ao treino de cada partição."
- **`01_dados`:** "Não há atalho: o comprimento e as aberturas são quase iguais nas duas classes. A entrada é só a pergunta: é o que o enunciado pede, e as respostas sozinhas ficam ao nível do acaso."
- **`02_modelo_a`:** "TF-IDF de palavras, de caracteres e dos dois, com regressão logística e LinearSVC, escolhidos na estratificada. Ficam todos entre 0,63 e 0,65. As *stopwords* ficam: sem elas a validação por tema cai de 0,60 para 0,50, porque as palavras funcionais são estilo."
- **`03_modelo_b`:** "Quatro modelos de *embeddings*, com os mesmos classificadores. O MiniLM-L12 é o escolhido, com 0,60. O mpnet é melhor no teste e não o escolhemos, porque o teste não serve para escolher."
- **`04_avaliacao`:** "O TF-IDF ganha nos três cenários e com os dois classificadores; os classificadores empatam, por isso a representação pesa mais. Melhor modelo: caracteres + LinearSVC, 0,65 / 0,58 / 0,71."
- **`05_analise`:** "Parte do sinal é tema e grupo: 14 dos 30 termos com mais peso são de um só tema, e cada grupo escreveu o seu *prompt*, por isso o estilo LLM muda de grupo para grupo."
- **Conclusão:** "Há um sinal de estilo, fraco mas real, e é de forma, não de significado. Na Meta 3 comparamos com LLM em *in-context learning*, nas mesmas partições."

### Perguntas perigosas (resposta numa frase)
| Pergunta | Resposta curta |
| --- | --- |
| Calcularam o teste em cada notebook de modelo. Não o usaram? | Calculado no fim, com a configuração fechada; nunca escolheu nada. Prova: o mpnet é o melhor no teste e não foi escolhido. |
| Porque não testaram KNN / Random Forest? | Não testámos; escolhemos lineares porque são o padrão para texto esparso com muito mais colunas do que exemplos, e queríamos os mesmos classificadores nas duas representações. |
| O TF-IDF é significativamente melhor? | Não fizemos teste estatístico; a vantagem repete-se nos três cenários e com os dois classificadores. |
| `sublinear_tf` na secção 7 e não no Modelo A? | Modelo fixo só para decidir a entrada; em perguntas curtas tf = 1, o efeito é nulo. |
| A variante de palavras capta "qual é"? | Não: o tokenizador por omissão ignora palavras de uma letra; os caracteres captam-nas. |
| Porque não escalaram os *embeddings*? | Não testámos; as dimensões já estão numa escala parecida e os classificadores são regularizados. |
| Porque não BERTimbau? | 340 exemplos para ~100 M parâmetros, GPU, e queríamos os mesmos classificadores. |
| Usaram IA? | Sim, está declarado no relatório, com os *prompts*; as decisões e os números são nossos e vêm dos notebooks. |
| Quem fez o quê? | Emerson: dados, protocolo, Modelo A. Gonçalo: Modelo B. Avaliação, análise e relatório: os dois. |

### Antes de segunda
- [ ] Correr os cinco notebooks do início ao fim (o `03` descarrega ~1,6 GB na primeira vez) e deixá-los abertos com os resultados.
- [ ] Confirmar que os números batem com a tabela do relatório.
- [ ] Ler este guia uma vez em voz alta, cada um a parte do outro.
- [ ] Cronometrar o guião (sem interrupções deve dar ~8 min).
- [ ] Treinar as perguntas da secção 8 (um pergunta, o outro responde; ~20 s por resposta).

---

## 8. Perguntas de PLN (teoria ligada ao projeto)

A defesa vai puxar mais pela matéria de PLN do que pela análise dos dados. Cada resposta: definição curta + ligação ao projeto (com número sempre que houver). ⚠️ = não fizemos (resposta honesta pronta).

### Top 10 a treinar em voz alta
3 (*stopwords*), 8 (fórmula TF-IDF), 9 (o que mede o IDF), 11 (palavras vs caracteres), 18 (perplexidade), 23 (*sentence embedding*), 25 (porque perdem os *embeddings*), 29 (*feature extraction* / *fine-tuning* / ICL), 31 (BERT vs GPT), 40 (estilometria).

### 8.1 Pré-processamento e tokenização
1. **O que é tokenização e qual usaram?** Partir o texto em unidades. Três variantes do TF-IDF: **palavras** com unigramas e bigramas (`ngram_range=(1, 2)`), **caracteres** com janelas de 2 a 5 (`analyzer="char_wb"`, `ngram_range=(2, 5)`) e **palavras + caracteres** lado a lado (`FeatureUnion`). Nas palavras, o padrão do scikit-learn `(?u)\b\w\w+\b`: sequências de ≥ 2 caracteres alfanuméricos, por isso "é", "o", "a" desaparecem, e a pontuação também. Os bigramas formam-se **depois** desse filtro: "Qual é o maior…" dá "qual maior", não "qual é". Nos caracteres, as janelas ficam dentro de cada palavra, com um espaço em cada ponta (" qu", "ção "). Nos *embeddings*, o tokenizador de subpalavras do próprio modelo (WordPiece/SentencePiece).
2. **Que normalização fizeram?** Só minúsculas (por omissão). Não tirámos acentos nem pontuação: os acentos e o "?" colado podem ser estilo, e os caracteres captam-nos.
3. **O que são *stopwords* e porque não as tiraram?** Palavras funcionais muito frequentes (artigos, preposições, pronomes). Em classificação por tema tiram-se; em autoria/estilo são o sinal clássico (estilometria). Evidência: por tema 0,60 → 0,50 sem elas; o que sobra é vocabulário de tema.
4. ***Stemming* vs lematização?** O *stemming* corta sufixos por regras (RSLP: "perguntas" → "pergunt") e pode dar raízes que não são palavras; a lematização dá a forma de dicionário ("foram" → "ser") e precisa de análise morfológica (spaCy). ⚠️ Não usámos nenhum: os n-gramas de caracteres já aproximam as flexões (partilham pedaços), e a flexão pode ser estilo.
5. **Particularidades do português?** Contrações ("do" = de + o, "na" = em + a), clíticos ("chama-se"), acentos, flexão rica (género, número, tempos verbais). Daí a vantagem dos caracteres e dos modelos de subpalavras sobre um tokenizador de palavras simples.
6. **O que é uma palavra fora do vocabulário (OOV) e como lida cada modelo com ela?** Uma palavra do teste que não estava no treino. O TF-IDF de palavras ignora-a (não há coluna para ela); o de caracteres ainda apanha pedaços; os *embeddings* partem-na em subpalavras conhecidas, por isso nunca há OOV.

### 8.2 Representações esparsas (BoW, n-gramas, TF-IDF)
7. ***Bag-of-words*: o que perde?** A ordem das palavras (só conta ocorrências). Os n-gramas recuperam ordem local ("que país", "maior animal").
8. **Fórmula do TF-IDF no scikit-learn.** tf × idf, com idf(t) = ln((1 + n) / (1 + df(t))) + 1 (`smooth_idf=True`: o +1 dentro evita divisões por zero; o +1 final não anula os termos que aparecem em todos os documentos). Depois, norma L2 em cada linha.
9. **O que mede o IDF?** Raridade no corpus, não discriminação: não vê as etiquetas (não supervisionado). Quem aprende o que separa HUM de LLM é o classificador.
10. **Porque a norma L2?** Tira o efeito do comprimento: uma pergunta longa não fica com valores maiores só por ter mais palavras; o produto escalar passa a ser a semelhança de cosseno.
11. **n-gramas de palavras vs de caracteres: o que capta cada um?** Palavras (1–2): vocabulário e expressões de duas palavras com ≥ 2 letras cada ("em que", "que país"). Caracteres: morfologia (terminações "-ção", "-mente"), acentos, pontuação colada, palavras de 1 letra, robustez a erros. O `char_wb` não atravessa as fronteiras das palavras; o `char` sim (apanharia "é o").
12. **Porque é a matriz esparsa e porque isso importa?** 3 739 a 16 946 colunas, e cada pergunta (~12 palavras) ativa poucas dezenas. Só se guardam os valores diferentes de zero; e com muito mais colunas do que exemplos os dados são quase sempre separáveis por um hiperplano → modelos lineares com regularização.
13. **Lei de Zipf e `min_df`.** Poucas palavras muito frequentes e muitas raríssimas (*hapax*). Com 340 perguntas, a maioria dos n-gramas aparece 1 ou 2 vezes; `min_df=5` cortava quase tudo, por isso ficou o valor por omissão: `min_df=1` (basta aparecer numa pergunta, ou seja, fica todo o vocabulário do treino), `max_df=1.0` (não se corta nenhum termo por ser frequente) e `max_features=None` (sem limite de colunas). A regularização trata o ruído dos termos raros.
14. **Limitação de fundo do TF-IDF?** Não sabe que "carro" e "automóvel" são parecidos (cada termo é uma dimensão independente) e só conhece o vocabulário dos nossos dados. Aqui isso foi uma vantagem: queremos a forma, não o significado.

### 8.3 Modelos de linguagem de n-gramas
15. **O que é um modelo de linguagem?** Dá uma probabilidade a uma sequência: P(w1…wN) = Π P(wi | palavras anteriores). O modelo de n-gramas aproxima o histórico pelas n − 1 palavras anteriores (hipótese de Markov).
16. **MLE e o problema dos zeros.** P(wi | wi−1) = contagem(wi−1 wi) / contagem(wi−1). Um bigrama nunca visto dá probabilidade 0 → perplexidade infinita.
17. **Suavização: Laplace e Kneser-Ney.** O Laplace soma 1 a todas as contagens (simples, mas tira demasiada massa aos eventos vistos). O Kneser-Ney desconta as contagens e redistribui a massa pela diversidade de contextos em que cada palavra aparece (melhor na prática).
18. **Perplexidade.** PP = P(w1…wN)^(−1/N): o inverso da probabilidade, normalizado pelo comprimento. Quanto menor, menos o modelo é "surpreendido" pelo texto.
19. **Tentaram classificar por perplexidade?** Sim, fora da entrega: um modelo de bigramas com `Laplace` por classe; a classe é a de menor perplexidade. 0,53 / 0,47, perto do acaso: ~170 perguntas por classe são poucas para estimar bigramas, e muitos bigramas da validação nunca foram vistos. ⚠️ Kneser-Ney não testado (bastante mais lento).
20. **Ligação aos detetores reais de texto gerado.** GLTR, DetectGPT e afins usam a perplexidade de um LLM grande: o texto gerado tende a ter perplexidade baixa (o LLM escolhe palavras prováveis). Com um bigrama treinado em 340 perguntas não há essa vantagem; com o AMALIA (Meta 3) poderia haver.

### 8.4 *Embeddings*
21. **Hipótese distribucional.** "Conhece-se uma palavra pelas companhias": palavras em contextos parecidos têm significados parecidos. É a base de todos os *embeddings*.
22. ***Word embeddings* estáticos vs contextuais.** word2vec/GloVe: um vetor por palavra, igual em qualquer frase ("banco" de sentar = "banco" de dinheiro). BERT e afins: o vetor depende da frase (atenção).
23. **Como se obtém um *sentence embedding*?** Um *transformer* codificador dá um vetor por *token*; a média (*mean pooling*) dá um vetor por frase. Os sentence-transformers são afinados com pares de frases (paráfrases, NLI), em redes siamesas com perda contrastiva, para que frases equivalentes fiquem próximas no cosseno.
24. **Semelhança de cosseno.** cos = (u · v) / (‖u‖ ‖v‖): o ângulo entre os vetores, independente do tamanho. É a medida com que estes modelos foram treinados.
25. **Porque perderam aqui?** Foram treinados para dar o mesmo vetor a paráfrases; HUM e LLM são muitas vezes a mesma pergunta dita de outra forma → apagam a diferença que procuramos. Recall LLM 0,52–0,57 no teste.
26. **Multilingue vs monolingue.** Os modelos multilingues (destilados de um modelo inglês para dezenas de línguas) partilham o espaço entre línguas; o Serafim foi treinado para o português. O Serafim ficou em último (0,57 / 0,55): o problema não é a língua, é o tipo de representação.
27. **Tokenização por subpalavras (WordPiece/BPE/SentencePiece).** Divide palavras raras em pedaços frequentes (p. ex. "desconhecidas" → "des", "##conhec", "##idas"); vocabulário fixo (dezenas a centenas de milhares de unidades) e sem OOV.
28. **Porque não afinar (*fine-tuning*) o modelo?** 340 exemplos para ~100 milhões de parâmetros → *overfitting*; precisava de GPU e de várias sementes; e o desenho era comparar representações com os mesmos classificadores.
29. ***Feature extraction* vs *fine-tuning* vs *in-context learning*.** Nós: modelo congelado, treina-se só um classificador por cima. *Fine-tuning*: atualizam-se os pesos do modelo. ICL (Meta 3): não se treina nada; dão-se instruções e exemplos no *prompt*.

### 8.5 *Transformers* e LLM (ponte para a Meta 3)
30. **O que é a atenção?** Cada *token* calcula pesos sobre todos os outros (consultas × chaves, *softmax*) e faz a soma pesada dos valores; dá contexto a cada palavra e permite processar a frase em paralelo (ao contrário das RNN).
31. **Codificador (BERT) vs descodificador (GPT, AMALIA).** O BERT vê a frase toda (bidirecional, treinado a adivinhar palavras mascaradas) → representações. O GPT gera da esquerda para a direita (prevê a palavra seguinte) → geração e ICL. Os *embeddings* que usámos vêm de codificadores.
32. ***Zero-shot* vs *few-shot*.** *Zero-shot*: só a instrução. *Few-shot*: instrução + alguns exemplos com etiqueta no *prompt*. É sensível à escolha e à ordem dos exemplos e à redação do *prompt*; por isso a Meta 3 usa as mesmas partições (`particoes.json`).
33. **Porque esperar que o AMALIA reconheça o próprio texto?** Pode dar maior probabilidade (menor perplexidade) ao que ele próprio gerou. Mas cada grupo usou um *prompt* diferente, e um LLM a "julgar" autoria só por instrução costuma ficar perto do acaso. É uma hipótese a testar, não uma promessa.
34. **O que é a quantização `q4_K_M`?** Pesos guardados com ~4 bits em vez de 16/32 → o modelo cabe na memória de um portátil, com pequena perda de qualidade.

### 8.6 Classificadores para texto
35. **Regressão logística em PLN.** Combinação linear dos valores TF-IDF passada pela sigmoide → probabilidade. Cada peso é a contribuição de um termo: foi assim que tirámos os 30 termos com mais peso.
36. **SVM linear.** Procura o hiperplano de margem máxima (perda *hinge*); só os exemplos perto da fronteira contam. Funciona bem em alta dimensão esparsa.
37. **Naive Bayes multinomial.** P(classe) × Π P(termo | classe), assumindo os termos independentes dada a classe. Clássico em texto e rápido; testado no TF-IDF (0,63 / 0,53). Não serve para *embeddings*: espera contagens, e os *embeddings* têm valores negativos.
38. **Regularização e `C`.** A L2 encolhe os pesos; `C` é o inverso da força. `C` baixo → prevê quase sempre a mesma classe (0,34 com `C = 0,01` na RegLog). Sem regularização forte, o modelo decora termos raros (F1 no treino 1,00).
39. **Porque não KNN?** ⚠️ Não testado. Em ~17 000 dimensões esparsas as distâncias ficam todas parecidas (maldição da dimensionalidade), e duas perguntas curtas partilham poucos termos.

### 8.7 A tarefa: deteção de texto gerado e estilometria
40. **O que é estilometria?** Atribuir autoria por marcas de estilo independentes do conteúdo: palavras funcionais, comprimento, pontuação, n-gramas de caracteres. É exatamente o que funcionou melhor (caracteres + *stopwords*).
41. **Que marcas de estilo encontraram?** HUM: mais dígitos (14,3% contra 5,5%), vírgulas, "os", "mais", "com". LLM: "Qual" (50% contra 38%), "Em que", "que país", "conquistou", aspas. Os sinais frequentes são fracos; os fortes são raros.
42. **Porque é difícil esta tarefa?** Textos curtíssimos (~12 palavras, pouco sinal); perguntas factuais deixam pouca margem de estilo ("Quantos habitantes tem o distrito de Coimbra?"); o "estilo LLM" depende do *prompt* de cada grupo.
43. **Tema vs estilo: como os separaram?** Heurística: em quantos temas aparece o termo. 14 dos 30 termos com mais peso aparecem num só tema (vocabulário decorado); 8 em ≥ 5 temas (candidatos a estilo). A validação por tema mede quanto sobra sem o tema.
44. **Mudança de domínio.** O modelo aprende associações do treino que não se transferem (tema, *prompt* do grupo). Daí a queda por tema (4 a 7 pontos no TF-IDF).
45. **Outras abordagens da literatura?** Detetores por perplexidade (GLTR, DetectGPT), classificadores *transformer* afinados (p. ex. o detetor RoBERTa do GPT-2) e *watermarking* (o gerador marca estatisticamente o texto). Todos sofrem com textos curtos e com modelos ou *prompts* novos.
46. **Riscos éticos de um detetor destes?** Os falsos positivos acusam pessoas (p. ex. alunos); com F1 de 0,65–0,71 nunca deveria decidir sozinho. Pode penalizar quem escreve de forma mais "padrão" (p. ex. não nativos).

### 8.8 Classes gramaticais e entidades
47. **O que é *POS tagging* e porque o tentaram?** Etiquetar cada palavra com a sua classe gramatical (NOUN, VERB, ADP…). As sequências de classes não veem o tema, por isso seriam um sinal de estilo "puro". Resultado 0,58 / 0,50: não ajudou. Explicação provável: com frases tão curtas e do mesmo tipo, as sequências repetem-se nas duas classes.
48. **O reconhecimento de entidades (NER) teria ajudado?** ⚠️ Não testado. As entidades (Frida Kahlo, Coimbra) são sobretudo tema; podiam servir para as mascarar e tirar o tema do TF-IDF. É uma ideia de melhoria.
