# Plano — Meta 2 (PLN 2026/27)

**Tarefa:** Classificação de Texto por autor (HUM vs LLM)
**Entrega:** código + relatório com o máximo de 3 páginas — **6 de novembro**; defesa a 9 de novembro

## 1. Decisões iniciais (15 min)

- **Dados:** conjunto de todos os grupos, compilado pelos docentes, já dividido em `data/dataset_PLN_train.tsv` (342 perguntas: 176 HUM, 166 LLM) e `data/dataset_PLN_test.tsv` (86 perguntas: 44 HUM, 42 LLM). 22 temas, cada um de um grupo diferente; os 22 aparecem no treino e no teste.
- **Entrada do modelo: só a Pergunta.** O enunciado define a tarefa como classificar as *perguntas* pelo seu autor. As respostas não entram no modelo: testámos e não ajudam (ver [decisoes.md](decisoes.md), D1).
- **Avaliação em três cenários:**
  1. **Validação cruzada estratificada com 5 partições, só no treino:** escolha de hiperparâmetros (`C`) e comparação de modelos (média ± desvio).
  2. **Validação por tema, só no treino** (`GroupKFold` com `Tema`): o modelo é testado em temas que nunca viu. Como cada tema é de um só grupo, isto também testa grupos que nunca viu, com o seu estilo de escrever perguntas e o seu *prompt* para o AMALIA. Mostra se o modelo aprende o estilo HUM/LLM ou só decora tema e grupo. É o melhor ponto de análise do trabalho.
  3. **Conjunto de teste oficial:** resultado final de cada modelo, treinado em todo o treino com o `C` escolhido. Os temas são os mesmos do treino, portanto é o cenário de temas já vistos.
- **Reprodutibilidade:** semente fixa. O conjunto de teste oficial é a base de comparação com a Meta 3 (*in-context learning*). Guardar também os índices das partições.

## 2. Execução

| Bloco | O quê | Quem | Tempo |
| --- | --- | --- | --- |
| 1. Dados | Carregar os dois TSV, remover duplicados (há 1 pergunta repetida no treino), contar HUM/LLM e perguntas por tema, criar as partições (estratificadas e por tema) no treino | Emerson | 45 min |
| 2. Modelo A | TF-IDF (palavras 1–2 + caracteres 2–5) + regressão logística e LinearSVC, com pequena pesquisa de `C` na validação cruzada | Emerson | 1 h |
| 3. Modelo B | *Embeddings* (sentence-transformers) + regressão logística e LinearSVC (os mesmos classificadores do Modelo A, ver D10), com as mesmas partições: comparar `all-MiniLM-L6-v2`, `paraphrase-multilingual-MiniLM-L12-v2`, `paraphrase-multilingual-mpnet-base-v2` e Serafim (ver [decisoes.md](decisoes.md), D5) | Colega | 1 h |
| 4. Extra (só se sobrar tempo) | *Fine-tuning* do BERTimbau (`neuralmind/bert-base-portuguese-cased`), 3 épocas no Colab com GPU | Colega | 1–1,5 h |
| 5. Avaliação | Referência com a classe maioritária (≈ 51%); *accuracy*, F1 macro, precisão/recall por classe; média ± desvio nas partições; resultados no teste oficial; matriz de confusão no teste oficial | Os dois | 45 min |
| 6. Análise | Termos com maior peso no TF-IDF (p. ex. aberturas formulaicas), comprimento das perguntas, 5–10 erros comentados, queda de desempenho da validação estratificada para a validação por tema | Os dois | 1 h |
| 7. Relatório | Redigir em paralelo com os blocos 5 e 6 | Os dois | 1,5 h |
| 8. Revisão final | Correr o notebook de raiz, confirmar 3 páginas, juntar os ficheiros | Os dois | 30 min |

O mínimo exigido (dois modelos com representações diferentes) fica coberto pelos blocos 2 e 3. O BERTimbau só vale a pena se os blocos 1 a 3 estiverem prontos na véspera.

**Calendário:**

- **Hoje à noite (5 nov.):** blocos 1 a 3.
- **Amanhã de manhã (6 nov.):** blocos 5 a 8, deixando margem antes da hora de entrega.

## 3. Estrutura do relatório (3 páginas)

1. **Introdução e tarefa** (¼ pág.)
2. **Dados:** tamanho, divisão treino/teste, distribuição HUM/LLM e por tema, porque só a pergunta (¼ pág.)
3. **Métodos:** os dois modelos, os três cenários de avaliação, as métricas (½ pág.)
4. **Resultados:** tabela com os modelos nos três cenários (validação estratificada, validação por tema, teste oficial) + matriz de confusão (¾ pág.)
5. **Análise:** termos mais discriminativos, erros, generalização a temas e grupos novos (¾ pág.)
6. **Conclusões, ligação à Meta 3 e declaração de uso de IA** (½ pág.)

## 4. A entregar

- [ ] Notebook `.ipynb` que corre do início ao fim
- [ ] `requirements.txt`
- [ ] Relatório em PDF (máx. 3 páginas)
