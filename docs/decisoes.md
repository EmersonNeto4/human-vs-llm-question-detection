# Registo de decisões

Cada decisão tem data, o que se decidiu, porquê e a evidência. Para mudar uma decisão, acrescenta-se uma entrada nova que a substitui, sem apagar a antiga.

---

## D1. Entrada do modelo: só a pergunta (5 nov. 2026)

**Decisão:** os modelos recebem só a coluna `Pergunta`. As respostas não entram.

**Porquê:**

- O enunciado define a tarefa como *"classificar as perguntas de acordo com o seu autor"*. A etiqueta `Método` diz quem escreveu a pergunta.
- As respostas não ajudam (ver a evidência abaixo). Uma explicação possível, que **não verificámos**, é que na Meta 1 os alunos tinham de verificar a validade das respostas e podem ter corrigido algumas das geradas pelo AMALIA. Não é uma razão da decisão e não entra no relatório.

**Correção (6 nov. 2026):** a primeira versão desta entrada e do relatório apresentava a correção das respostas pelos alunos como facto. O enunciado só diz que a validade das respostas *"deve ser verificada pelos alunos"*. A razão da decisão é o enunciado e o resultado do teste. O teste está agora na secção 7 do `01_dados` (só validação, sem o teste oficial), com os números finais:

| Entrada | Validação estratificada (5) | Validação por tema |
| --- | --- | --- |
| Só pergunta | 0,64 ± 0,06 | 0,59 ± 0,03 |
| Pergunta + resposta | 0,64 ± 0,01 | 0,60 ± 0,05 |
| Só resposta | 0,52 ± 0,03 | 0,49 ± 0,07 |

Juntar as respostas não muda a validação (as diferenças são muito menores do que o desvio) e as respostas sozinhas ficam ao nível do acaso. A tabela seguinte é a do teste rápido original, que ainda incluía as duas perguntas repetidas e o teste oficial; fica como registo.

**Evidência:** teste rápido com TF-IDF (palavras 1–2 + caracteres 2–5) e regressão logística (`C=10`), sem afinação. F1 macro:

| Entrada | Validação estratificada (5) | Validação por tema | Teste oficial |
| --- | --- | --- | --- |
| Só pergunta | 0,65 ± 0,04 | 0,59 ± 0,03 | 0,72 |
| Pergunta + resposta | 0,64 ± 0,04 | 0,58 ± 0,02 | 0,67 |
| Só resposta | 0,50 ± 0,04 | 0,49 ± 0,05 | 0,56 |

Estatísticas das respostas no treino: comprimento médio de 27,6 caracteres (HUM) e 25,2 (LLM); terminam em ponto final 63 de 176 (HUM) e 42 de 166 (LLM). Não há uma diferença óbvia.

**Para o relatório:** uma frase na secção de Dados, com esta evidência.

---

## D2. Avaliação em três cenários (5 nov. 2026)

**Decisão:**

1. **Validação cruzada estratificada com 5 partições, no treino:** escolha de hiperparâmetros e comparação de modelos.
2. **`GroupKFold` por `Tema`, no treino:** cada tema é de um só grupo, por isso isto testa temas **e** grupos nunca vistos.
3. **Teste oficial:** resultado final, com o modelo treinado em todo o treino.

**Porquê:**

- Os docentes deram uma divisão treino/teste oficial. Usá-la torna os resultados comparáveis com a Meta 3.
- A validação por tema mostra se o modelo aprende o estilo HUM/LLM ou só decora o tema e o estilo de cada grupo. Os 22 temas aparecem no treino e no teste, portanto o teste oficial é o cenário de temas já vistos.

**Evidência:** no teste rápido da D1, a validação por tema dá cerca de 6 pontos a menos do que a estratificada (0,59 contra 0,65), o que sugere que parte do sinal vem do tema ou do grupo.

---

## D3. Pré-processamento (5 nov. 2026)

**Decisão:** remover do treino **as duas ocorrências** da única pergunta repetida. Fixar `random_state=42`.

**Porquê:** a pergunta "Em que ano foi fundada a Universidade de Coimbra?" aparece duas vezes com **etiquetas contraditórias**: é HUM no grupo de História de Portugal e LLM no grupo de Tradições Académicas de Coimbra. Ficar com uma e apagar a outra seria escolher a etiqueta à sorte, por isso saem as duas. O treino fica com 340 perguntas (175 HUM, 165 LLM).

**Para o relatório:** este caso mostra o limite da tarefa: a mesma pergunta pode ser escrita por um humano ou gerada pelo LLM.

**Verificações feitas** (`notebooks/01_dados.ipynb`): não há valores em falta, não há repetidas no teste, não há perguntas em comum entre treino e teste, e cada tema pertence a um só grupo.

---

## Nota sobre a evidência das decisões D4 a D9

Teste rápido feito a 5 nov. 2026, só no treino: validação estratificada e validação por tema, com as partições de `src.dados` e o `avaliacao.validar`, sem afinação. **O conjunto de teste não foi usado.** Os valores são de F1 macro. Com 340 perguntas, o desvio entre partições anda pelos ±0,05, por isso diferenças menores são ruído. Os números do relatório vêm dos notebooks, não daqui.

Referência: TF-IDF (palavras 1–2 + caracteres 2–5) + regressão logística (`C=10`): **0,64 ± 0,06** na estratificada e **0,59 ± 0,02** por tema.

---

## D4. *Stopwords*: não se removem (5 nov. 2026)

**Decisão:** no TF-IDF, as *stopwords* ficam.

**Porquê:** as palavras funcionais são sinal de estilo. Removê-las tira informação ao modelo.

**Evidência:**

| TF-IDF | Estratificada | Por tema |
| --- | --- | --- |
| Só palavras, com *stopwords* | 0,63 ± 0,06 | 0,60 ± 0,04 |
| Só palavras, sem *stopwords* | 0,63 ± 0,02 | 0,50 ± 0,02 |
| Palavras + caracteres, sem *stopwords* nas palavras | 0,63 ± 0,06 | 0,56 ± 0,03 |

**Para o relatório:** uma frase nos Métodos, com esta evidência.

---

## D5. Modelo B: comparar quatro *sentence embeddings* (5 nov. 2026)

**Decisão:** o Modelo B compara quatro modelos, todos com regressão logística: `all-MiniLM-L6-v2` (inglês), `paraphrase-multilingual-MiniLM-L12-v2` (o do plano), `paraphrase-multilingual-mpnet-base-v2` (multilingue) e Serafim `PORTULAN/serafim-100m-portuguese-pt-sentence-encoder` (português). Escolhem-se o modelo e o `C` pela validação estratificada, no `03_modelo_b`.

**Porquê:** custa pouco (segundos por modelo) e segue a Ficha 5, Exercício 3.2.

**Evidência** (`C=10`):

| Modelo | Estratificada | Por tema |
| --- | --- | --- |
| `all-MiniLM-L6-v2` | 0,56 ± 0,06 | 0,51 ± 0,03 |
| `paraphrase-multilingual-MiniLM-L12-v2` | 0,58 ± 0,05 | 0,57 ± 0,08 |
| `paraphrase-multilingual-mpnet-base-v2` | 0,58 ± 0,05 | 0,52 ± 0,05 |
| Serafim 100m | 0,55 ± 0,06 | 0,50 ± 0,05 |

O MiniLM-L12 e o mpnet empatam na estratificada. O teste rápido aponta para o MiniLM-L12, que é também o que generaliza melhor por tema.

**Para o relatório:** os quatro *embeddings* ficam abaixo do TF-IDF. Estes modelos captam o significado da pergunta e não a forma de a escrever, e é a forma que distingue HUM de LLM. O modelo treinado em português (Serafim) não ajuda.

---

## D6. Modelo C (modelos de linguagem de bigramas): não se faz (5 nov. 2026)

**Decisão:** não se faz o Modelo C.

**Porquê:** fica ao nível do acaso, e com a entrega a 6 nov. e o limite de 3 páginas não compensa. Com cerca de 170 perguntas por classe há poucos dados para estimar bigramas.

**Evidência:** bigramas com `Laplace`, classificando pela menor perplexidade: 0,53 ± 0,04 na estratificada e 0,47 ± 0,08 por tema. O `KneserNeyInterpolated` não foi testado, por ser bastante mais lento.

---

## D7. Classes gramaticais: só uma frase na análise (5 nov. 2026)

**Decisão:** o TF-IDF sobre sequências de classes gramaticais (spaCy) não entra na tabela de resultados. Fica uma frase na Análise.

**Porquê:** a hipótese era que uma representação sem tema generalizasse melhor para temas novos. Não se confirmou: na validação por tema fica ao nível do acaso. O sinal HUM/LLM está nas palavras, não na estrutura sintática.

**Evidência:** classes gramaticais 1–3 + regressão logística (`C=10`): 0,58 ± 0,08 na estratificada e 0,50 ± 0,05 por tema.

---

## D8. `MultinomialNB` no Modelo A: opcional (5 nov. 2026)

**Decisão:** o `MultinomialNB` pode entrar como classificador extra no Modelo A (Ficha 3, Exercício 2.2). Fica ao critério do Emerson, que faz o Modelo A. O plano já compara a regressão logística com o LinearSVC.

**Evidência:** TF-IDF (palavras + caracteres) + `MultinomialNB`: 0,63 ± 0,07 na estratificada e 0,53 ± 0,03 por tema, abaixo da regressão logística, sobretudo por tema.

---

## D9. Expressões regulares: só para a análise (5 nov. 2026)

**Decisão:** as características por expressões regulares (Ficha 2) servem só para a secção de Análise, não como modelo: dígitos, vírgulas, aspas e palavra inicial.

**Porquê:** são baratas e fáceis de interpretar, e complementam os termos com mais peso no TF-IDF. Como modelo seriam fracas: os dígitos, por exemplo, aparecem em cerca de 10% das perguntas do treino (25 HUM contra 9 LLM).

---

## D10. Os mesmos classificadores nas duas representações (5 nov. 2026)

**Decisão:** o Modelo A (TF-IDF) e o Modelo B (*embeddings*) usam **os mesmos dois classificadores**: regressão logística e LinearSVC. Em cada combinação, o `C` é escolhido pela validação estratificada. Se o `MultinomialNB` entrar (D8), fica só no Modelo A, porque não aceita os valores negativos dos *embeddings*.

**Porquê:** com os mesmos classificadores, uma diferença de resultado deve-se à representação e não ao classificador. É o que pede a Ficha 5, Exercício 3.2: *"compare o resultado dos mesmos classificadores, agora com a nova representação"*.

**O que muda:** alarga a D5. No `03_modelo_b`, além da regressão logística, entra o LinearSVC.

**Tabela final do relatório** (representação × classificador):

| Representação | Classificador |
| --- | --- |
| (referência: classe maioritária) | — |
| TF-IDF | Regressão logística |
| TF-IDF | LinearSVC |
| *Embeddings* (o melhor da D5) | Regressão logística |
| *Embeddings* (o melhor da D5) | LinearSVC |

---

## D11. Modelo A: sem Naive Bayes; variante e `C` escolhidos pela validação (5 nov. 2026)

**Decisão:**

- **O `MultinomialNB` não entra** (fecha a D8). A tabela fica simétrica: os mesmos dois classificadores nas duas representações (D10).
- **A variante do TF-IDF é tratada como hiperparâmetro.** Testam-se três (só palavras 1–2, só caracteres 2–5 `char_wb`, palavras + caracteres) × `C` ∈ {0,01; 0,1; 1; 10; 100}. Escolhe-se, para cada classificador, a combinação com maior F1 macro médio **na validação estratificada**.

**Resultado** (`notebooks/02_modelo_a.ipynb`):

| Classificador | Variante escolhida | `C` | Estratificada | Por tema | Teste |
| --- | --- | --- | --- | --- | --- |
| LinearSVC | caracteres | 10 | 0,65 ± 0,07 | 0,58 ± 0,03 | 0,71 |
| Regressão logística | palavras + caracteres | 100 | 0,64 ± 0,06 | 0,61 ± 0,01 | 0,71 |

**Observação:** todas as combinações (exceto `C = 0,01`) ficam entre 0,63 e 0,65 na estratificada, dentro do desvio. A escolha da variante e do `C` pouco importa. Os termos com mais peso são em boa parte vocabulário de tema, o que explica a queda na validação por tema.

---

## D12. Modelo B: regressão logística e LinearSVC com `tol=1e-8` (5 nov. 2026)

**Decisão:** no Modelo B, a regressão logística usa `tol=1e-8` e `max_iter=20000`, e o LinearSVC usa `tol=1e-8` e `max_iter=100000`. No Modelo A não é obrigatório: lá o efeito é desprezável.

**Porquê:** com `C` alto, o treino fica separável a 100% (centenas de dimensões para 272 perguntas por partição). Com a tolerância por omissão (`tol=1e-4`), o otimizador para antes de chegar ao ótimo. Nos *embeddings*, os vetores mudam ligeiramente (cerca de 1e-6) conforme a ordem e o tamanho dos lotes do `encode`, e também entre Windows e macOS. Com `tol=1e-4`, essas diferenças mudam o resultado; com `tol=1e-8` chega-se ao ótimo, que é único, e deixam de mudar. O TF-IDF é determinístico (o mesmo texto dá sempre os mesmos números), por isso no Modelo A esta fonte de variação não existe.

**Evidência** (F1 macro na validação estratificada):

| Caso | `tol` por omissão | `tol=1e-8` |
| --- | --- | --- |
| Modelo B, MiniLM-L12 + RegLog `C=100`, sem perturbação e com 3 perturbações de 1e-6 | 0,5923 / 0,5923 / 0,5950 / 0,5923 | 0,6038 nas quatro |
| Modelo B, MiniLM-L12 + LinearSVC `C=10` | 0,5923 (16 avisos de convergência) | 0,5983 (sem avisos) |
| Modelo A, TF-IDF palavras + caracteres + RegLog `C=100` | 0,6441 ± 0,058 (por tema 0,6061) | 0,6440 ± 0,067 (por tema 0,6021) |

Na primeira versão do `03_modelo_b`, com `tol=1e-4`, a grelha e o `avaliacao.avaliar` deram valores diferentes para o mesmo modelo na mesma execução (0,598 contra 0,595). Com `tol=1e-8` coincidem, e duas execuções seguidas dão CSV idênticos.

---

## D13. Modelo B: *embeddings* e `C` escolhidos pela validação (5 nov. 2026)

**Decisão:** tal como a variante do TF-IDF no Modelo A (D11), **o modelo de *embeddings* é tratado como hiperparâmetro**. Testam-se os quatro da D5 × `C` ∈ {0,01; 0,1; 1; 10; 100}, com os dois classificadores da D10. Escolhe-se, para cada classificador, a combinação com maior F1 macro médio **na validação estratificada**.

**Resultado** (`notebooks/03_modelo_b.ipynb`): os dois classificadores escolhem o mesmo modelo, o `paraphrase-multilingual-MiniLM-L12-v2`.

| Classificador | *Embeddings* escolhidos | `C` | Estratificada | Por tema | Teste |
| --- | --- | --- | --- | --- | --- |
| Regressão logística | MiniLM-L12 (multilingue) | 100 | 0,60 ± 0,05 | 0,56 ± 0,07 | 0,58 |
| LinearSVC | MiniLM-L12 (multilingue) | 10 | 0,60 ± 0,07 | 0,56 ± 0,08 | 0,59 |

**Observação:** os quatro modelos ficam entre 0,55 e 0,60 na estratificada, quase todos dentro do desvio. O MiniLM-L12 é o que menos cai na validação por tema. O mpnet é o melhor no teste (0,61 e 0,63), mas o teste não serve para escolher. O Serafim (português) é o último. Os *embeddings* ficam abaixo do TF-IDF nos três cenários, sobretudo no teste (0,58–0,59 contra 0,71).

---

## D14. O teste nunca é usado para escolher; *overfitting* documentado no Modelo A (5 nov. 2026)

**Decisão:**

- Em todos os modelos, **as escolhas (representação, variante, *embeddings*, classificador, `C`) são feitas só com a validação estratificada**, pela maior média. O resultado no teste oficial é calculado no fim de cada notebook de modelo, com a configuração já fechada, e só é reportado, **nunca usado para escolher**. Exemplo: o mpnet é o melhor *embedding* no teste e não foi escolhido (D13).
- Mantêm-se as configurações da D11 e da D13: Modelo A com regressão logística `C = 100` e LinearSVC `C = 10`; Modelo B com `C = 100` e `C = 10`.
- No `02_modelo_a` acrescentam-se, **só com o treino**, uma tabela de *overfitting* (F1 no treino contra F1 na validação) e a matriz de confusão da validação (340 perguntas).

**Porquê:**

- O plano previa a avaliação no teste só no bloco 5. Os notebooks de modelos acabaram por calcular também o teste, e os resultados de teste dos dois modelos já foram vistos pelos dois elementos do grupo. Mudar isso agora não traz garantia nenhuma. O que importa, e se mantém, é que nenhuma escolha foi feita com o teste.
- Uma reorganização para tirar o teste dos notebooks de modelos e escolher o `C` por uma regra de desempate (ramo `modelo-a-tfidf`, commit `ce11f22`) chegou a ser feita, mas **nunca foi integrada** e foi descartada. Os números D12 e D13 que essa versão usava não têm relação com as D12 e D13 acima.

**Evidência (*overfitting*, `02_modelo_a`):** com 3 739 a 16 946 colunas TF-IDF para 340 perguntas, a partir de `C = 1` o F1 no treino é 1,00 e na validação cerca de 0,64. Aumentar o `C` não piora a validação: regressão logística 0,64 com `C = 10` e com `C = 100`; LinearSVC 0,64 com `C = 1` e 0,65 com `C = 10`. A escolha pela validação não é afetada.

**Matriz de confusão na validação:** LinearSVC acerta 117/175 HUM e 104/165 LLM; regressão logística 111/175 HUM e 108/165 LLM.

**Para o relatório:** dizer nos Métodos que todas as escolhas usaram só a validação e que o teste foi usado uma vez por modelo, no fim. Uma frase sobre o *overfitting* (100% no treino contra 64% na validação).

---

## Propostas (todas decididas a 5 nov. 2026)

Vêm das fichas das aulas (material da cadeira, não incluído).

- [x] **Modelo B:** comparar três *sentence embeddings*: inglês (`all-MiniLM-L6-v2`), multilingue (`paraphrase-multilingual-mpnet-base-v2`) e português (Serafim `PORTULAN/serafim-100m-portuguese-pt-sentence-encoder`). O plano original tinha só o `paraphrase-multilingual-MiniLM-L12-v2`. → **Sim, os quatro (D5).**
- [x] **Modelo C (extra barato):** modelos de linguagem de bigramas por classe (`nltk.lm`, com `Laplace` ou `KneserNeyInterpolated`), classificando pela menor perplexidade. Fazer antes do BERTimbau. → **Não (D6).**
- [x] **Representação sem tema:** TF-IDF sobre sequências de classes gramaticais (spaCy). Comparar na validação por tema. → **Só uma frase na análise (D7).**
- [x] **Stopwords:** comparar com e sem remoção. Hipótese: as palavras funcionais são sinal de estilo, por isso removê-las piora. → **Confirmado, ficam (D4).**
- [x] **Classificadores extra no Modelo A:** `MultinomialNB` (Ficha 3, Exercício 2.2). → **Opcional, decide o Emerson (D8).**
- [x] **Características por expressões regulares para a análise:** dígitos (25 HUM contra 9 LLM no treino), vírgulas (25 contra 14), palavra inicial ("O que": 11 LLM). → **Sim, só na análise (D9).**

---

## Meta 3: *in-context learning*

Plano em [plano_meta3.md](plano_meta3.md). As regras da Meta 2 continuam: entrada só a pergunta (D1), três cenários (D2), treino sem a pergunta repetida (D3), teste nunca usado para escolher (D14).

---

## D15. LLM: AMALIA e Gemma 3 12B (8 dez. 2026)

**Decisão:** `teex/amalia:q4_K_M` e `gemma3:12b`, os dois pelo Ollama.

**Porquê:**

- O AMALIA é obrigatório pelo enunciado. Foi também o LLM que gerou as perguntas `LLM` na Meta 1.
- O Gemma 3 12B é aberto, tem menos de 21B parâmetros e é multilingue, com bom português. Quantizado em q4 cabe numa GPU T4.
- A comparação fica entre um modelo treinado para português europeu (o AMALIA, baseado no EuroLLM, segundo a teórica de Riscos dos LLMs) e um modelo multilingue geral de dimensão parecida.

**Alternativas consideradas:** Qwen3 8B (é preciso desligar o modo de raciocínio) e Llama 3.1 8B (mais fraco em português europeu). O Gervásio 7B (PT-PT) aparece nas teóricas, mas o Gemma é mais fácil de correr pelo Ollama.

---

## D16. Os LLM correm no Google Colab com GPU T4 (8 dez. 2026)

**Decisão:** os notebooks de ICL correm no Colab (T4), com o Ollama instalado lá, como na Ficha 8.

**Porquê:** o portátil do Emerson não tem GPU dedicada (i7-1355U, 16 GB). Um modelo de 9–12B em CPU levaria várias horas por configuração. A Ficha 8 já traz os comandos para instalar o Ollama no Colab.

**Consequência:** as respostas têm de sobreviver às quedas da sessão. Ver D21.

---

## D17. Configurações de ICL: C1 a C4 (8 dez. 2026)

**Decisão:**

| | Configuração | Exemplos no *prompt* |
| --- | --- | --- |
| C1 | *Zero-shot*: turno de sistema com a tarefa e as classes | nenhum |
| C2 | *Zero-shot* com *Chain-of-Thought*: o modelo raciocina e termina com a etiqueta | nenhum |
| C3 | *Few-shot* aleatório | k equilibrados HUM/LLM, sorteados com `random_state=42`, os mesmos para toda a partição |
| C4 | *Few-shot* por semelhança | os k exemplos do treino mais parecidos com a pergunta (cosseno entre *embeddings* `paraphrase-multilingual-MiniLM-L12-v2`, o modelo escolhido na Meta 2; com os dados atualizados passou a `all-MiniLM-L6-v2`, D27) |

Os exemplos vão como turnos `user`/`assistant` (Ficha 8, Ex. 1.2), e as instruções como turno de sistema com frases curtas e afirmativas (Ficha 8, Ex. 1.3).

**Porquê:** todas vêm do material das aulas: teórica de LLMs ("Engenharia de *Prompts*": *zero-shot*, *few-shot*, CoT, *zero-shot* CoT), Ficha 8 e Ficha 5 (recuperação por *embeddings*). A C4 liga a Meta 2 à Meta 3. A validação por tema mostra se os exemplos parecidos ajudam por causa do estilo ou só porque são do mesmo tema.

**Não entra:** *self-consistency* (C2 repetida várias vezes com temperatura acima de 0, mais voto maioritário). Também está na teórica de LLMs, mas custa cerca de 5 vezes a C2 e o prazo é curto. Decidido a 8 dez. pelo Emerson, com base no material das aulas.

---

## D18. Protocolo: o classificador ICL é um estimador do scikit-learn (8 dez. 2026)

**Decisão:**

- `src/icl.py` define um estimador. O `fit(X, y)` guarda os exemplos do treino da partição (e, na C4, os seus *embeddings*). O `predict(X)` constrói o *prompt* e pergunta ao LLM.
- Avalia-se com o `avaliacao.avaliar` e as partições do `src.dados`, sem mudanças. Os exemplos vêm sempre do treino da partição: na validação por tema nunca são do tema avaliado.
- **k ∈ {4, 8, 16}** na C3 e na C4 é um hiperparâmetro, escolhido pela maior F1 macro **na validação estratificada**, como o `C` na Meta 2 (D11, D13). A validação por tema e o teste correm só com o k escolhido.
- O teste oficial calcula-se no fim de cada notebook de LLM, uma vez por configuração, e nunca serve para escolher (D14).

**Porquê:** com o mesmo protocolo, as tabelas da Meta 2 e da Meta 3 comparam-se linha a linha. O ICL não treina pesos, mas os exemplos do *prompt* fazem o papel do treino. Tirá-los só do treino da partição evita fuga de informação.

---

## D19. Chamada ao LLM: `ChatOllama`, temperatura 0, `seed=42` (8 dez. 2026)

**Decisão:**

- Usa-se o `ChatOllama` do `langchain-ollama` (a biblioteca das Fichas 1 e 8), com `temperature=0`, `seed=42` e `num_ctx=4096`.
- Na C1, na C3 e na C4 a resposta é limitada a poucos *tokens*. Na C2 deixa-se espaço para o raciocínio.

**Porquê:**

- O `OllamaLLM` das fichas é uma interface de texto: junta a lista de turnos num único texto ("System: … Human: … AI: …"). O `ChatOllama`, da mesma biblioteca, envia cada turno com o seu papel, e o modelo aplica o seu próprio formato de conversa. É o que o *few-shot* em turnos `user`/`assistant` pressupõe.
- A Ficha 8 usa temperatura 0,1 "para garantir maior precisão". Com 0 a descodificação é gulosa: a mesma pergunta dá sempre a mesma resposta, e os resultados são reprodutíveis.

---

## D20. Respostas inválidas contam como classe maioritária (8 dez. 2026)

**Decisão:** a etiqueta extrai-se da resposta (na C2, da linha final `Resposta: HUM|LLM`). Se a resposta não tiver `HUM` nem `LLM`, a previsão é a classe maioritária do treino da partição, e a resposta conta como **inválida**. O número de inválidas por configuração e por LLM entra na análise.

**Porquê:** as métricas do `src.avaliacao` só aceitam as duas classes. Uma terceira etiqueta "inválida" mudaria a F1 macro. A classe maioritária é a escolha neutra, a mesma da referência. Reportar as inválidas mostra quanto do erro vem de o LLM não seguir o formato.

---

## D21. As respostas dos LLM vão para o repositório (8 dez. 2026)

**Decisão:** cada resposta fica guardada em `resultados/icl/<llm>.jsonl`, com a chave do pedido (*hash* do modelo, das mensagens e das opções), a configuração, a pergunta e o texto da resposta. O `predict` consulta este ficheiro antes de chamar o LLM. **Estes ficheiros entram no repositório.**

**Porquê:**

- Os notebooks têm de correr do início ao fim. Com as respostas guardadas, voltam a correr em qualquer computador, sem GPU nem Ollama, e dão os mesmos números.
- As sessões do Colab caem. Como a cache é escrita resposta a resposta, ao voltar a correr só se pedem as que faltam.
- São resultados, como os CSV de previsões, e não modelos nem *embeddings*. Ocupam pouco (texto curto; a C2 é a maior).

---

## D22. Forma do *prompt*: pergunta entre « » e pedido de raciocínio no turno de sistema (9 dez. 2026)

**Decisão:**

- Em todas as configurações, a pergunta vai entre « », e o turno de sistema diz para avaliar só o texto entre « e ».
- Na C2, o "Vamos pensar passo a passo." vai no **turno de sistema**, no fim das instruções, e não a seguir à pergunta. O turno do utilizador fica igual em todas as configurações: `Pergunta: «…»`.

**Porquê:** no teste rápido no Colab, com o pedido a seguir à pergunta, os dois LLM liam-no como parte dela e usavam-no como indício de quem a escreveu (o Gemma como sinal de LLM, o AMALIA como sinal de humano). Com a pergunta entre « », continuaram a citá-lo 13 de 20 respostas do AMALIA e 7 de 20 do Gemma. Com o pedido no turno de sistema, 0 de 20 nos dois.

**Evidência:** [registo_meta3.md](registo_meta3.md), R2 a R4.

**Nota:** a C2 continua a ser *zero-shot* com *Chain-of-Thought* e usa a frase de Kojima et al. (2022). Muda só o turno onde a frase está. Na formulação original, a frase vai no início da resposta do modelo, e num modelo de conversa isso não tem um lugar equivalente.

---

## D23. Tempos medidos: k fica em {4, 8, 16} e um pedido de cada vez (9 dez. 2026)

**Decisão:** mantém-se k ∈ {4, 8, 16} na C3 e na C4 (o plano B de reduzir para {4, 16} não é preciso). Os notebooks usam `paralelo=1`.

**Porquê:** no teste rápido, o plano completo leva cerca de 45 min com o AMALIA e 2,5 h com o Gemma. Com 4 pedidos em simultâneo, o tempo por resposta numa T4 ficou igual ou pior.

**Evidência:** [registo_meta3.md](registo_meta3.md), R2 e R4.

---

## D24. As partições leem-se do `data/particoes.json` (9 dez. 2026)

**Decisão:** o `dados.particoes_estratificadas` e o `dados.particoes_por_tema` passam a ler as partições guardadas em `data/particoes.json` (gravado no bloco 1 pelo `01_dados`, com os ids das perguntas). Só se calculam com o scikit-learn se o ficheiro não existir. O `guardar_particoes` calcula-as sempre.

**Porquê:** na primeira execução do notebook 06 no Colab, a validação por tema usou partições diferentes das da Meta 2. O `GroupKFold` atribui os temas às partições do maior para o menor, e há 15 temas com 16 perguntas. A versão do scikit-learn do projeto (1.9.1) desempata-os por uma ordenação estável, e a do Colab por uma ordenação que não o é. As partições ficam com os mesmos tamanhos (63, 63, 63, 76, 75), mas vários temas mudam de partição. Com isto:

- os resultados por tema do AMALIA não eram comparáveis com os da Meta 2;
- o notebook não reproduzia fora do Colab: faltavam na cache 610 respostas da C3 e da C4, e o `cross_validate` transformava o erro em NaN sem parar.

Lidas do ficheiro, as partições são as mesmas em qualquer máquina, e neste portátil são exatamente as que o scikit-learn 1.9.1 calcula. As da Meta 2 não mudam. As estratificadas não tinham o problema, mas passam a ler-se do ficheiro pela mesma razão.

**Evidência:** [registo_meta3.md](registo_meta3.md), R6.

---

## D25. Extração da etiqueta na C2: "Resposta" seguida logo da etiqueta (10 dez. 2026)

**Decisão:** na C2, a etiqueta é a da última ocorrência de "Resposta" (ou "Resposta final") seguida logo de `HUM` ou `LLM`, só com pontuação pelo meio (`\bresposta(?:\s+final)?\W{0,5}(HUM|LLM)\b`). Sem nenhuma ocorrência, a resposta é inválida.

**Porquê:** a regra anterior aceitava a palavra "resposta" em qualquer frase, por isso uma resposta cortada pelo limite de 400 *tokens* antes da linha final podia ganhar uma etiqueta (ponto levantado pelo Gonçalo na revisão do PR #36). A alternativa proposta, exigir que a linha comece por "Resposta", deixaria inválidas 340 das 426 respostas do AMALIA, que escreve "Resposta: HUM" no fim da mesma linha da análise.

**Evidência:** [registo_meta3.md](registo_meta3.md), R7. Nas respostas do AMALIA, a regra nova não muda nenhuma etiqueta. A chave da cache não depende da extração, por isso não foi preciso pedir nada de novo ao LLM.

## D26. Conjunto de dados atualizado: tudo volta a correr (10 dez. 2026)

**Decisão:** os TSV de treino e teste passam para a versão atualizada dos docentes. O `particoes.json` é gerado outra vez pelo `01_dados`, e os notebooks 01 a 08 voltam a correr com os dados novos. As configurações saem outra vez da validação estratificada, como antes.

**Porquê:** os resultados até aqui usavam uma versão antiga dos dados. O treino passa de 342 para 362 perguntas (360 sem a repetida), com 94 perguntas novas e 74 que saem (267 ficam iguais). O teste passa de 86 para 91, e só 22 se mantêm. Entra um tema novo, Geografia do Brasil (16 perguntas no treino e 4 no teste). O `particoes.json` guardava os números das linhas do TSV antigo, por isso deixou de servir.

**Consequências:** mudam os modelos escolhidos na Meta 2. No TF-IDF, a regressão logística passa a usar só caracteres (`C = 100`) e ganha ao LinearSVC por 0,648 contra 0,646. Nos *embeddings*, ganha o MiniLM-L6 (ver D27). O relatório da Meta 2 já entregue não muda; o relatório final usa os números dos dados novos e diz porque não coincidem.

**Evidência:** [registo_meta3.md](registo_meta3.md), R13.

## D27. A C4 passa a usar o MiniLM-L6 (10 dez. 2026)

**Decisão:** a C4 escolhe os exemplos parecidos com o `all-MiniLM-L6-v2` (`src/icl.py`, `MODELO_EMBEDDINGS`), e não com o `paraphrase-multilingual-MiniLM-L12-v2`.

**Porquê:** a C4 usa o modelo de *embeddings* escolhido na Meta 2. Com os dados novos, o `03_modelo_b` escolhe o MiniLM-L6 com os dois classificadores (0,60 e 0,59 na estratificada, contra 0,56 e 0,57 do MiniLM-L12). A diferença está dentro do desvio, e a alternativa era manter o MiniLM-L12 por ser multilingue. O grupo decidiu manter a regra: a C4 continua ligada ao Modelo B.

**Evidência:** `notebooks/03_modelo_b.ipynb`; [registo_meta3.md](registo_meta3.md), R13.

## D28. Vizinhos da C4: empates numéricos pela ordem do treino (10 dez. 2026)

**Decisão:** na C4, duas semelhanças que diferem menos de 1e-6 contam como empate, e os vizinhos empatados ficam pela ordem do treino (`src/icl.py`, `_ordenar` e `TOLERANCIA_EMPATE`).

**Porquê:** os *embeddings* calculados no Colab e no portátil diferem no arredondamento (cerca de 1e-7). Na pergunta "Na mecânica automóvel, o que significa a sigla DPF?", dois vizinhos diferiam só 1,8e-7, e a ordem dos dois trocava entre máquinas: o *prompt* mudava e a resposta guardada não servia. O notebook não corria sem o LLM fora do Colab, que é um requisito de entrega.

**Evidência:** [registo_meta3.md](registo_meta3.md), R14. Com a regra nova, as 3 962 respostas do AMALIA pedidas no Colab servem todas no portátil, e as métricas e as previsões ficam iguais às do Colab. Só 6 *prompts* têm empates destes, todos na C4 com k = 16.

**Revisão (10 dez. 2026): a tolerância passa de 1e-6 para 5e-7.** Com 1e-6, o 07 (Gemma) não corria sem o LLM no macOS. Na validação por tema, os 16.º e 17.º vizinhos da pergunta "Qual é a maior albufeira de Portugal em área de espelho de água?" diferem 0,95e-6 a 1,13e-6 no macOS, conforme a ordem de cálculo dos *embeddings*, e 1,31e-6 no Windows: contavam como empate numas máquinas e noutras não. Medidas nas duas máquinas, as diferenças que decidem o *prompt* são duas: o DPF tem de contar como empate (no máximo 2,4e-7) e a albufeira não pode contar (no mínimo 0,95e-6). Os 5e-7 ficam entre as duas. As pirâmides (3,0e-7 a 6,6e-7) e a Medusa (8,1e-7 a 1,04e-6) também ficam perto da tolerância, mas aí a ordem do treino coincide com a ordem por semelhança: o *prompt* é o mesmo, conte ou não como empate. Com 5e-7, o 06 e o 07 correm sem o LLM no macOS, e as métricas e as previsões ficam iguais às do Colab. No Windows, 5e-7 e 1e-6 dão os mesmos vizinhos em todas as partições. Evidência: [registo_meta3.md](registo_meta3.md), R15 e R16.
