# Plano — Meta 3 (PLN 2026/27)

**Tarefa:** a mesma da Meta 2 (classificar cada pergunta como `HUM` ou `LLM`), agora com *in-context learning* (ICL). Usa-se o AMALIA e pelo menos outro LLM aberto com menos de 21B parâmetros. As configurações comparam-se entre si e com os modelos supervisionados da Meta 2.
**Entrega:** código + relatório final com o máximo de 7 páginas, sem contar as referências: **sexta, 11 de dezembro**. Defesa final de 14 a 18 de dezembro (com inscrição).

O plano da Meta 2 fica em [plano.md](plano.md), e o estado entregue tem a *tag* `meta-2`.

## 1. Decisões iniciais

Os detalhes e as razões estão em [decisoes.md](decisoes.md) (D15 a D21).

- **Dados, partições e protocolo:** os mesmos da Meta 2. Usam-se o `src.dados` e o `src.avaliacao`, nos três cenários (estratificada, por tema, teste oficial). Assim os números são diretamente comparáveis com a tabela da Meta 2.
- **LLM:** `teex/amalia:q4_K_M` (obrigatório) e `gemma3:12b`, os dois pelo Ollama (D15).
- **Onde correm:** Google Colab com GPU T4, como recomenda a Ficha 8 (D16).
- **Configurações** (D17), todas tiradas do material das aulas:

  | | Configuração | Exemplos no *prompt* | Fonte nas aulas |
  | --- | --- | --- | --- |
  | C1 | *Zero-shot* | nenhum | teórica de LLMs; Ficha 8, Ex. 1.1 e 1.3 |
  | C2 | *Zero-shot* com *Chain-of-Thought* | nenhum | teórica de LLMs; Ficha 8, Ex. 1.4 |
  | C3 | *Few-shot* aleatório | k, equilibrados HUM/LLM, os mesmos para toda a partição | teórica de LLMs; Ficha 8, Ex. 1.2 |
  | C4 | *Few-shot* por semelhança | os k mais parecidos com a pergunta (*embeddings* do Modelo B: MiniLM-L6 com os dados atualizados, D27) | Ficha 8, Ex. 1.2 + Ficha 5 |

- **Classificador ICL = estimador do scikit-learn** (D18). O `fit` guarda os exemplos do treino da partição e o `predict` pergunta ao LLM. O `avaliacao.avaliar` funciona sem mudanças, e os exemplos vêm sempre do treino da partição: na validação por tema nunca são do tema avaliado.
- **Hiperparâmetro:** k ∈ {4, 8, 16} na C3 e na C4, escolhido pela maior F1 macro **na validação estratificada**, como o `C` na Meta 2.
- **Teste oficial:** só no fim de cada notebook de LLM, uma vez por configuração e com o k já fechado. Nunca serve para escolher (como na D14).
- **Reprodutibilidade:** temperatura 0 e `seed=42` (D19). As respostas dos LLM ficam guardadas em `resultados/icl/` e vão para o repositório (D21). Com elas, os notebooks voltam a correr sem GPU nem Ollama.
- **Respostas inválidas:** quando a resposta não traz `HUM` nem `LLM`, conta-se como classe maioritária do treino. O número de inválidas é reportado (D20).

## 2. Execução

| Bloco | O quê | Quem | Quando |
| --- | --- | --- | --- |
| 1. Organização | Este plano, decisões D15–D21, notas das aulas (Fichas 7–9 e teóricas; material da cadeira, não incluído), `CLAUDE.md`, milestone e issues | Emerson | ter 8 |
| 2. Código ICL | `src/icl.py`: estimador, *prompts*, extração da etiqueta, cache das respostas. `langchain-ollama` no `requirements.txt`. Teste rápido no Colab com cerca de 20 perguntas, para medir o tempo por chamada. **Feito a 9 dez.** (registo R1–R4, D22, D23) | Emerson | ter 8 |
| 3. AMALIA | `06_icl_amalia.ipynb`: C1–C4, escolha do k na validação estratificada, três cenários, `resultados/icl_amalia.csv` e previsões. **Feito a 10 dez.** (registo R6–R7, D24, D25) | Emerson | qua 9 |
| 4. Gemma | `07_icl_gemma.ipynb`: igual ao 06, com o `gemma3:12b` | Gonçalo | qua 9 |
| 5. Comparação e análise | `08_comparacao.ipynb`: tabela Meta 2 + Meta 3, matriz de confusão, respostas inválidas, queda na validação por tema, erros comentados, exemplos de raciocínio da C2, concordância entre os LLM e o TF-IDF. **Feito a 10 dez.** com os dois LLM, comentários e resumo (registo R8, R11) | Os dois | qua 9 – qui 10 |
| 6. Relatório final | `docs/relatorio_final/`, máximo de 7 páginas + referências, com a estrutura do enunciado. Reaproveita o relatório da Meta 2. **Preenchido a 10 dez. e atualizado a 11 dez. com os dados novos** (`relatorio_final.tex`, 6 págs. com as referências): os dois LLM, a análise de erros e as conclusões, com os números dos notebooks 06–08 e sem `\todo{}`; revisto pelo Gonçalo no #33 e no #40 | Os dois | qui 10 |
| 7. Entrega | Correr os notebooks 01–08 de raiz, PDF, zip sem modelos, PR `dev` → `main`, *tag* `meta-3` | Os dois | sex 11 |

**Custo em chamadas ao LLM, por LLM:**

| Configuração | Chamadas | Nota |
| --- | --- | --- |
| C1 | 426 | as respostas não dependem do treino: a cache serve a estratificada e a validação por tema (340 + 86 do teste) |
| C2 | 426 | igual à C1, mas cada resposta gera o raciocínio: é a mais lenta |
| C3 | 1 446 | 3 × 340 na estratificada (um por valor de k), depois 340 + 86 com o k escolhido. O *prompt* é o mesmo em toda a partição e o Ollama reaproveita-o |
| C4 | 1 446 | igual à C3, mas o *prompt* muda em cada pergunta |

São cerca de 3 700 chamadas por LLM. **Tempo medido no teste rápido do bloco 2** (registo R4): cerca de **45 min com o AMALIA** e **2,5 h com o Gemma**, quase metade na C2. Por isso o k fica em {4, 8, 16} e os pedidos vão um de cada vez (D23).

**Registo contínuo:** tudo o que se corre (testes, execuções dos notebooks, problemas) fica em [registo_meta3.md](registo_meta3.md), com o porquê, os resultados, os achados e o que mudou. Os achados acumulam-se no topo desse ficheiro e alimentam a análise de erros, o relatório final e a defesa.

**Cuidados com o Colab:** a sessão gratuita desliga-se ao fim de algumas horas ou se ficar parada. A cache em `resultados/icl/` é escrita a cada resposta. Deve ficar no Google Drive (repositório clonado para o Drive) ou ser descarregada no fim de cada configuração. Se a sessão cair, volta-se a correr e só se pedem as respostas que faltam.

## 3. Estrutura do relatório final (7 páginas + referências)

A estrutura segue a sugestão do enunciado:

1. **Introdução** (½ pág.)
2. **Conjunto de dados completo:** tamanho, divisão treino/teste, temas, HUM/LLM (½ pág.)
3. **Experiências da Meta 2:** TF-IDF e *embeddings*, versão condensada do relatório intermédio (1 pág.)
4. **Experiências da Meta 3:** LLM, configurações C1–C4, *prompts*, protocolo e motivação (1½ pág.)
5. **Resultados e discussão:** tabela única com a Meta 2 e a Meta 3 nos três cenários, e a matriz de confusão (1½ pág.)
6. **Análise de erros:** inválidas, erros em comum, raciocínio da C2, efeito do tema (1 pág.)
7. **Balanço:** desafios, conclusões e declaração de uso de IA (1 pág.)
8. **Referências** (fora do limite): Brown et al. 2020 (GPT-3, *few-shot*), Wei et al. 2022 (CoT), Kojima et al. 2022 (*zero-shot* CoT), Liu et al. 2022 (escolha de exemplos por semelhança), AMALIA e EuroLLM (Martins et al. 2025), Gemma 3, Reimers e Gurevych 2019 (Sentence-BERT), scikit-learn.

## 4. A entregar

- [ ] Notebooks 01–08 que correm do início ao fim
- [ ] `requirements.txt`
- [ ] Relatório final em PDF (máx. 7 páginas + referências)
- [ ] Zip só com código e relatório (sem modelos)
