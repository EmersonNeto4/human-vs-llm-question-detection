# Registo de decisões

Cada decisão tem data, o que se decidiu, porquê e a evidência. Para mudar uma decisão, acrescenta-se uma entrada nova que a substitui, sem apagar a antiga.

---

## D1. Entrada do modelo: só a pergunta (5 nov. 2026)

**Decisão:** os modelos recebem só a coluna `Pergunta`. As respostas não entram.

**Porquê:**

- O enunciado define a tarefa como *"classificar as perguntas de acordo com o seu autor"*. A etiqueta `Método` diz quem escreveu a pergunta.
- As respostas não ajudam. Na Meta 1, os alunos tinham de verificar as respostas, e muitas das geradas pelo AMALIA terão sido corrigidas. A autoria das respostas é mista.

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

## Propostas em aberto (por decidir entre os dois)

Vêm das fichas das aulas (ver `aulas.md`).

- [ ] **Modelo B:** comparar três *sentence embeddings*: inglês (`all-MiniLM-L6-v2`), multilingue (`paraphrase-multilingual-mpnet-base-v2`) e português (Serafim `PORTULAN/serafim-100m-portuguese-pt-sentence-encoder`). O plano original tinha só o `paraphrase-multilingual-MiniLM-L12-v2`.
- [ ] **Modelo C (extra barato):** modelos de linguagem de bigramas por classe (`nltk.lm`, com `Laplace` ou `KneserNeyInterpolated`), classificando pela menor perplexidade. Fazer antes do BERTimbau.
- [ ] **Representação sem tema:** TF-IDF sobre sequências de classes gramaticais (spaCy). Comparar na validação por tema.
- [ ] **Stopwords:** comparar com e sem remoção. Hipótese: as palavras funcionais são sinal de estilo, por isso removê-las piora.
- [ ] **Classificadores extra no Modelo A:** `MultinomialNB` (Ficha 3, Exercício 2.2).
- [ ] **Características por expressões regulares para a análise:** dígitos (25 HUM contra 9 LLM no treino), vírgulas (25 contra 14), palavra inicial ("O que": 11 LLM).
