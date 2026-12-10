# Registo da Meta 3: testes, resultados e achados

Diário de tudo o que se corre na Meta 3, por ordem. Cada entrada diz **o quê**, **porquê**, **como**, **o que saiu**, **o que se aprendeu** e **o que mudou** por causa disso. É a memória do projeto para o relatório final e para a defesa.

- As decisões formais ficam em [decisoes.md](decisoes.md) (D15 em diante). Este registo é a evidência que as justifica.
- Os dados brutos das entradas ficam em [registo_meta3/](registo_meta3/).
- Atualiza-se **sempre que se corre alguma coisa**, mesmo que corra mal.

## Achados até agora (resumo vivo)

Lista acumulada do que se aprendeu, para o relatório (análise de erros, desafios) e para a defesa. Cada achado aponta para a entrada de onde vem.

1. **Os LLM tratam tudo o que está no turno do utilizador como texto a avaliar.** O "Vamos pensar passo a passo." da C2, posto a seguir à pergunta, foi usado como indício de quem a escreveu: o Gemma via-o como sinal de LLM, o AMALIA como sinal de humano. Pôr a pergunta entre « » não chegou. Só se resolveu passando o pedido para o turno de sistema (R2–R4). É um exemplo concreto da sensibilidade dos LLM à forma do *prompt*.
2. **Os dois LLM cumprem o formato da resposta.** 0 inválidas em todas as configurações e execuções (R2–R4), também na C2, que tem de terminar com `Resposta: HUM|LLM`.
3. **O AMALIA na C2 responde quase sempre HUM.** No teste rápido, pelo menos 17 das 20 (R4). **Confirmado no notebook 06: 97% HUM**, com justificações genéricas ("clara, concisa e bem estruturada… típico de um utilizador humano"). É a pior configuração: F1 0,36, pouco acima da classe maioritária (R6).
4. **O Gemma raciocina por passos e demora mais.** Depois da correção, a C2 do Gemma escreve "Passo 1… Passo 2…" e passou de cerca de 5 s para 12 s por resposta (R4).
5. **Pedir várias respostas ao mesmo tempo não acelera** numa T4: com 4 pedidos em simultâneo o tempo por resposta ficou igual ou pior (R2).
6. **O tempo não é problema.** O plano completo leva cerca de 45 min com o AMALIA e 2,5 h com o Gemma (R4), por isso o k fica em {4, 8, 16}. O notebook 06 levou de facto cerca de 38 min (R6) e o 07 cerca de 2 h 10 min (R10).
7. **O AMALIA fica perto do acaso e abaixo da Meta 2.** A melhor configuração é a C4 (exemplos parecidos, k = 16): F1 0,54 na estratificada, 0,48 por tema e 0,60 no teste. Os modelos supervisionados da Meta 2 têm 0,60–0,65, 0,56–0,61 e 0,58–0,71. As outras configurações ficam entre 0,36 e 0,49 (R6, R7). Na C4, a descida em temas nunca vistos (0,54 para 0,48) mostra que parte da vantagem vem de exemplos do mesmo tema.
8. **Viés para HUM em todas as configurações.** A fração de respostas HUM vai de 52% a 97%, com classes equilibradas. Mais exemplos reduzem o viés: na C3, 94–96% de HUM com k = 4 ou 8 e 52% com k = 16 (R6, R7).
9. **Com poucos exemplos, o AMALIA ignora-os; com 16, depende muito de quais são.** Na C3 com k = 4 e 8, o último exemplo é sempre LLM e o modelo responde HUM em 88–100% das perguntas. Com k = 16, a fração de HUM vai de 15% a 93% entre partições (R6). Para o relatório: instabilidade do *few-shot* à escolha dos exemplos. **Limitação (revisão do Gonçalo, R7):** a sequência de etiquetas da C3 é a mesma em todas as partições, por construção. O `sample(frac=1, random_state=42)` baralha sempre o mesmo número de exemplos com a mesma semente, por isso dá sempre a mesma permutação: `HLHL` com k = 4, `HLHLHLHL` com k = 8 e `HHHLLLLLHLHHLLHH` com k = 16. Mudam as perguntas, mas não a ordem das classes, por isso o efeito da ordem não se separa do efeito das perguntas. Não se muda, porque obrigaria a voltar a correr a C3 nos dois LLM; entra no relatório como limitação.
10. **Na C4, o AMALIA não copia os vizinhos.** A resposta coincide com o vizinho mais parecido em 53–62% das perguntas (R6). A vantagem da C4 vem de exemplos do mesmo assunto, não de copiar etiquetas.
11. **O *Chain-of-Thought* piora o AMALIA.** A C2 tem F1 0,36 contra 0,44 da C1: o raciocínio leva-o a concluir HUM quase sempre (R6).
12. **Problema de método: o `GroupKFold` muda com a versão do scikit-learn.** Em empates de tamanho, os temas trocavam de partição no Colab. Corrigiu-se lendo as partições do `data/particoes.json` (D24, R6). Lição: guardar as partições e verificar a reprodução fora do Colab apanhou o erro.
13. **A extração da etiqueta da C2 tem de exigir "Resposta: HUM|LLM" seguido.** A regra antiga aceitava a palavra "resposta" em qualquer frase ("para chegar à resposta, vejo se é HUM ou LLM"), e uma resposta cortada pelo limite de 400 *tokens* podia ganhar uma etiqueta em vez de contar como inválida. A proposta da revisão (linha a começar por "Resposta") deixaria inválidas 340 das 426 respostas do AMALIA, que escreve "… típico de um utilizador humano. Resposta: HUM" na mesma linha. A regra adotada exige "Resposta" (ou "Resposta final") seguida logo da etiqueta e não muda nenhuma etiqueta do AMALIA (D25, R7). Para o Gemma, que escreve mais na C2, convém ver se há respostas cortadas. **Visto: nenhuma.** As 426 respostas da C2 do Gemma terminam em "Resposta: HUM|LLM" (R10).
17. **O Gemma fica à frente do AMALIA, mas também abaixo da Meta 2.** F1 macro (estratificada / por tema / teste): C1 0,48 / 0,48 / 0,45 (AMALIA 0,44 / 0,44 / 0,40); C2 0,52 / 0,52 / 0,52 (0,36 / 0,36 / 0,35); C3 0,51 / 0,47 / 0,56 (0,45 / 0,49 / 0,40). A melhor do Gemma é a C4 com k = 4: 0,55 / 0,57 / 0,47 (AMALIA C4, k = 16: 0,54 / 0,48 / 0,60). O TF-IDF + LinearSVC tem 0,65 / 0,58 / 0,71 (R10).
18. **O *Chain-of-Thought* ajuda o Gemma e piora o AMALIA.** No Gemma, a C2 tem 0,52 contra 0,48 da C1, e é a configuração mais estável nos três cenários. Mesmo assim, as justificações não separam as classes: "direta" aparece em 100% das respostas, concluam HUM ou LLM, e "factual" em 89% e 100% (R10). É o mesmo padrão do achado 16 (o "clara" e o "estruturada" do AMALIA).
19. **O viés do Gemma muda de sentido com exemplos.** Sem exemplos responde HUM em 67% das perguntas (C1 e C2); com exemplos responde sobretudo LLM (HUM em 28–54% das respostas, conforme a configuração e o k). O AMALIA preferia HUM em todas as configurações (achado 8) (R10).
20. **A C3 do Gemma é menos instável do que a do AMALIA, e na C4 o Gemma copia ainda menos os vizinhos.** Com a mesma sequência de etiquetas em todas as partições, a fração de HUM na C3 varia entre partições de 26% a 87% com k = 4, de 18% a 59% com k = 8 e de 18% a 37% com k = 16 (AMALIA com k = 16: 15–93%). Na C4, a resposta coincide com a etiqueta do vizinho mais parecido em 38–43% das perguntas (AMALIA: 53–62%) e com a maioria dos vizinhos em 47–52% (R10).
21. **Na C4 do Gemma, o k escolhido na validação não se confirma no teste.** Com k = 4 tem 0,55 na estratificada e 0,57 por tema, mas 0,47 no teste, onde acerta só 13 das 44 perguntas HUM. O teste tem 86 perguntas (cerca de 1,2 pontos por erro) e não serve para escolher, por isso a escolha fica. Para o relatório: a variação entre cenários é da ordem das diferenças entre configurações (R10).
22. **O Gemma não tem turno de sistema.** O formato de conversa no Ollama (`ollama show gemma3:12b --template`) põe as mensagens de sistema num turno do utilizador à parte (`<start_of_turn>user`). As instruções e o "Vamos pensar passo a passo." da C2 ficam num turno separado da pergunta, que era o objetivo da D22. Responde à dúvida da revisão do #36 (R7, R10). Para o relatório: o mesmo *prompt* chega aos dois modelos com uma forma diferente.
23. **Há um artefacto de codificação no treino.** Uma pergunta HUM tem as aspas guardadas como `_x0093_…_x0094_` (nenhuma no teste, nenhuma LLM). Na C2, o Gemma conclui LLM por causa dessa marca (R10). Só afeta uma pergunta, mas é um exemplo para a análise de erros: o modelo usa sinais que vêm da preparação dos dados.

## Entradas

### R1. Teste do `src/icl.py` com um LLM falso (8 dez. 2026)

**O quê:** verificar o código do classificador ICL sem GPU, num portátil sem Ollama.

**Porquê:** antes de gastar horas de GPU, garantir que o protocolo está certo, que não há fuga de informação e que a cache funciona. Um erro aqui invalidaria todos os resultados da Meta 3.

**Como:** o LLM foi substituído por uma função que responde HUM ou LLM ao acaso (e às vezes uma resposta inválida). Os *embeddings* também foram substituídos por vetores falsos. Usaram-se os dados reais, as partições do `src.dados` e o `avaliacao.avaliar` sem mudanças.

**Resultados:**

- Os exemplos do *prompt* vêm sempre do treino da partição. Na validação por tema, nunca são de um tema avaliado. Na C3 com k = 8 há 4 HUM e 4 LLM.
- Número de chamadas: C1 = 426 (a cache serve a estratificada, a validação por tema e o teste); C3 numa avaliação completa = 766 (340 + 340 + 86). Coincide com o plano.
- Uma segunda execução faz 0 chamadas, também depois de reler a cache do disco.
- A extração da etiqueta aceita `**Resposta:** HUM`, `Resposta final: llm` e `llm.`; "Humano" e uma C2 sem linha de resposta contam como inválidas.
- `clone` e `get_params` do scikit-learn funcionam.

**Consequência:** o código seguiu para o teste com os LLM verdadeiros.

### R2. Teste rápido no Colab, execução 1 (9 dez. 2026)

**O quê:** as quatro configurações nos dois LLM, com 20 perguntas do treino (10 HUM e 10 LLM; os exemplos da C3 e da C4, com k = 16, vêm das outras 320).

**Porquê:** responder a três perguntas práticas antes dos notebooks 06 e 07: quanto tempo demora cada resposta (o plano cabe até sexta?), se os modelos respeitam o formato pedido, e se as respostas fazem sentido. **Não serve para escolher nada:** são só 20 perguntas, e as escolhas fazem-se na validação cruzada com as 340.

**Como:** Colab com GPU T4, Ollama 0.40.21, ligado a partir do VS Code (extensão do Colab). O caderno leva dentro o código de `src/` e o treino (ver "Problemas de execução" abaixo). Script que gera o caderno: [registo_meta3/criar_teste_rapido.py](registo_meta3/criar_teste_rapido.py).

**Resultados** (segundos por resposta; inválidas = 0 em todas as linhas):

| | C1 | C2 | C3 | C4 |
| --- | --- | --- | --- | --- |
| AMALIA | 0,12 | 2,33 | 0,16 | 0,71 |
| Gemma | 0,31 | 4,23 | 1,89 | 1,34 |

Com 4 pedidos em simultâneo: AMALIA C2 3,83 s e C4 0,68 s; Gemma C2 4,22 s e C4 1,39 s. Os dois modelos cabem na GPU (100% GPU; 11 GB de 15 GB usados).

**Achado:** ao ler as respostas da C2, os dois modelos comentavam o "Vamos pensar passo a passo." como parte da pergunta. O Gemma: *"A adição de 'Vamos pensar passo a passo' é um indicador claro de que foi gerada por um modelo de linguagem"*. O AMALIA: *"O pedido de 'pensar passo a passo' sugere uma abordagem metódica"*.

**Consequência:** a pergunta passou a ir entre « », e o turno de sistema passou a dizer para avaliar só esse texto (em todas as configurações, para a C1 e a C2 diferirem só no raciocínio). O `paralelo` fica em 1.

### R3. Teste rápido, execução 2: pergunta entre « » (9 dez. 2026)

**O quê:** a mesma execução, com a pergunta entre « ». Nova coluna: quantas respostas citam o "passo a passo".

**Porquê:** confirmar se o delimitador chega para o modelo separar a pergunta do pedido de raciocínio.

**Resultados:** os tempos e as inválidas ficaram iguais (0). Mas **continuaram a citar o pedido 13 das 20 respostas do AMALIA e 7 das 20 do Gemma**, e a usá-lo como indício: o AMALIA para dizer HUM (*"sugere uma intenção pedagógica… típico de um ser humano"*), o Gemma para dizer LLM (*"é um comportamento típico de modelos de linguagem"*).

**Consequência:** o delimitador não resolve. O pedido de raciocínio passou para o turno de sistema, junto das outras instruções; o turno do utilizador fica só com a pergunta, igual em todas as configurações (D22).

### R4. Teste rápido, execução 3: pedido de raciocínio no turno de sistema (9 dez. 2026)

**O quê:** a mesma execução, com o "Vamos pensar passo a passo." no turno de sistema.

**Resultados:**

- **Nenhuma resposta cita o pedido** (0 de 20 nos dois modelos) e continua a haver 0 inválidas.
- Só a C2 mudou de *prompt*, por isso só a C2 foi pedida de novo: as outras configurações vieram da cache da sessão (0,0 s), e os seus tempos válidos são os da execução 2.
- C2: AMALIA 3,05 s por resposta; Gemma 12,22 s (agora escreve "Passo 1… Passo 2… Passo 3…").
- O AMALIA respondeu HUM em pelo menos 17 das 20 perguntas na C2 (achado 3).

**Tempo previsto para o plano completo**, com os tempos válidos mais recentes de cada configuração:

| | C1 | C2 | C3 | C4 | Total |
| --- | --- | --- | --- | --- | --- |
| Chamadas | 426 | 426 | 1 446 | 1 446 | 3 744 |
| AMALIA | 1 min | 22 min | 4 min | 18 min | **≈ 45 min** |
| Gemma | 3 min | 87 min | 27 min | 34 min | **≈ 2,5 h** |

**Consequência:** o bloco 2 fica fechado. O k mantém-se em {4, 8, 16} (o plano B de reduzir para {4, 16} não é preciso). O Gemma precisa de uma sessão de Colab de cerca de 2,5 h: a cache garante que uma queda não faz perder respostas.

**Dados:** [registo_meta3/teste_rapido_tabela.csv](registo_meta3/teste_rapido_tabela.csv) (tempos, inválidas, certas, citações do pedido, por execução) e [registo_meta3/teste_rapido_respostas.csv](registo_meta3/teste_rapido_respostas.csv) (respostas em bruto; as de 300 caracteres ou mais aparecem cortadas, porque vêm da tabela mostrada no caderno).

### R5. Notebook 06 (AMALIA): verificação com um LLM falso e envio para o Drive (9 dez. 2026)

**O quê:** escrever o `06_icl_amalia.ipynb` e corrê-lo do início ao fim neste portátil, com o LLM e os *embeddings* substituídos por versões falsas, numa cópia temporária do repositório.

**Porquê:** apanhar erros de código antes de gastar cerca de 45 min de GPU, e confirmar que o notebook volta a correr sem Ollama quando as respostas estão todas guardadas (requisito de entrega: os notebooks correm do início ao fim).

**Resultados:**

- Todas as células correm. O notebook pede 3 684 respostas (as 3 744 do plano menos as repetidas, que a cache aproveita) e escreve `resultados/icl_amalia.csv`, `resultados/previsoes_icl_amalia.csv` e `resultados/icl/amalia.jsonl`.
- Uma segunda execução, com a cache completa, faz 0 chamadas ao LLM.
- A tabela comparativa junta a referência, os modelos da Meta 2 e as quatro configurações. (Os números do LLM falso não têm significado.)

**Como se corre no Colab (com o Drive):** o Google Drive faz de ponte entre o Colab e o repositório, porque o *token* do GitHub não funcionou.

1. Os ficheiros necessários foram enviados para `O meu disco/pln-projeto/` pelo conector do Google Drive: `src/` (4 ficheiros), `data/` (treino e teste), `notebooks/06_icl_amalia.ipynb` e `resultados/` (referência e Meta 2).
2. O notebook abre-se no Colab **do browser** (a extensão do VS Code pode não conseguir montar o Drive, tal como não lê os *Secrets*), com GPU T4, e corre-se tudo. A primeira célula monta o Drive, e as respostas são escritas em `pln-projeto/resultados/icl/amalia.jsonl` à medida que chegam.
3. No fim, os resultados vêm do Drive para o repositório pelo conector, e o registo segue com os números reais (R6).

**Atenção:** se o `src/icl.py` ou o notebook mudarem no repositório, têm de ser enviados outra vez para o Drive antes de correr.

### R6. Notebook 06 (AMALIA), execução 1 no Colab (9 dez. 2026)

**O quê:** o `06_icl_amalia.ipynb` completo com o AMALIA verdadeiro: grelha do k na C3 e na C4, as quatro configurações nos três cenários, e o teste oficial uma vez por configuração.

**Porquê:** é o bloco 3 do plano, o primeiro resultado real da Meta 3.

**Como:** Colab no browser, GPU T4, *Run all*, com os ficheiros no Google Drive (fluxo da R5). Durou cerca de 38 min, da montagem do Drive (13h20) à última escrita (13h58), dentro da previsão de 45 min da R4. Correu sem erros: 3 744 respostas, **0 inválidas**. Tempos por resposta: C1 0,1 s, C2 2,1–2,2 s, C3 0,1–0,2 s, C4 0,3–0,8 s (sobe com o k).

**Escolha do k** (F1 macro, validação estratificada):

| | k = 4 | k = 8 | k = 16 |
| --- | --- | --- | --- |
| C3 | 0,392 | 0,383 | **0,446** |
| C4 | 0,509 | 0,519 | **0,535** |

Nas duas configurações escolhe-se k = 16, mas na C4 as diferenças cabem no desvio (cerca de 0,04).

**Resultados** (F1 macro; média ± desvio nas 5 partições):

| | Estratificada | Por tema* | Teste |
| --- | --- | --- | --- |
| Classe maioritária | 0,34 | 0,34 | 0,34 |
| Meta 2, melhor (TF-IDF + LinearSVC / Regressão logística) | 0,65 ± 0,07 | 0,61 ± 0,01 | 0,71 |
| AMALIA C1 | 0,44 ± 0,06 | 0,44 ± 0,02 | 0,40 |
| AMALIA C2 | 0,36 ± 0,02 | 0,36 ± 0,05 | 0,35 |
| AMALIA C3 (k = 16) | 0,45 ± 0,07 | 0,44 ± 0,05 | 0,40 |
| AMALIA C4 (k = 16) | **0,54 ± 0,04** | 0,46 ± 0,03 | **0,60** |

\* A coluna "por tema" desta execução **não vale**: usou partições diferentes das da Meta 2 (ver o problema abaixo). As colunas estratificada e teste valem e não mudam.

**Fração de respostas HUM** (as classes estão equilibradas: 175 HUM e 165 LLM no treino):

| C1 | C2 | C3 k=4 | C3 k=8 | C3 k=16 | C4 k=4 | C4 k=8 | C4 k=16 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0,76 | 0,97 | 0,94 | 0,96 | 0,59 | 0,76 | 0,67 | 0,63 |

**Análise do enviesamento** (feita neste portátil a partir das respostas guardadas; script em [registo_meta3/analise_vies.py](registo_meta3/analise_vies.py)):

- **C3:** na validação estratificada, cada partição usa um único conjunto de exemplos.
  - Com k = 4 e k = 8, os exemplos alternam HUM, LLM, HUM, LLM… e o último é sempre LLM. Mesmo assim, o modelo responde HUM em 88% a 100% das perguntas. Não copia o último exemplo: ignora-os.
  - Com k = 16, o último exemplo é sempre HUM. Mesmo assim, a fração de HUM varia de 15% a 93% entre partições, consoante os exemplos sorteados.
- **C4:** a resposta coincide com a etiqueta do vizinho mais parecido em só 53% a 62% das perguntas, e com a maioria dos vizinhos em 59%. O modelo também não copia os exemplos.
- **C2:** as justificações são quase sempre a mesma ("clara, concisa e bem estruturada… típico de um utilizador humano"), e chega a concluir HUM depois de descrever a pergunta como "pouco natural".

**Problema encontrado: as partições por tema do Colab não eram as da Meta 2.**

- Ao correr o notebook neste portátil só com as respostas guardadas (para confirmar que reproduz sem GPU), as previsões no teste e os resultados estratificados saíram iguais. A C1 e a C2 por tema, porém, saíram diferentes: por exemplo, F1 de 0,440 ± 0,037 em vez de 0,437 ± 0,022. Na C3 e na C4 por tema faltavam 610 respostas na cache. Sem LLM, o `cross_validate` transforma o erro em NaN e não para, e foi por isso que a reprodução pareceu passar.
- **Causa:** o `GroupKFold` distribui os temas do maior para o menor, e há 15 temas com 16 perguntas. Para os desempatar, o scikit-learn 1.9.1 (o do projeto) usa uma ordenação estável, e a versão do Colab uma ordenação instável. As partições ficam com os mesmos tamanhos (63, 63, 63, 76, 75), mas os temas trocam de partição.
- **Confirmação:**
  - com a ordenação instável, a C1 dá exatamente os números do Colab, e não falta nenhuma resposta;
  - com a estável, as partições são idênticas às do `data/particoes.json` da Meta 2.

**Consequências:**

- O `src/dados.py` passa a ler as partições do `data/particoes.json` (D24). Verificado: dão exatamente as partições que o scikit-learn 1.9.1 calcula, nos dois cenários, por isso a Meta 2 não muda. O Gonçalo (notebook 07, Gemma) fica protegido do mesmo problema.
- O `avaliacao.validar` passa a usar `error_score="raise"`: um erro numa partição (por exemplo, uma resposta em falta sem Ollama) para o notebook, em vez de dar NaN em silêncio. Verificado: a reprodução local passou a parar com o erro.
- O `dados.py` e o `avaliacao.py` novos e o `particoes.json` foram enviados para o Drive (as versões antigas foram para o lixo do Drive).
- O notebook 06 tem de voltar a correr no Colab. A cache aproveita tudo menos as 610 respostas que faltam: cerca de 5 min de pedidos (C3 340 × 0,2 s; C4 270 × 0,8 s), mais a preparação. As 610 respostas das partições erradas saem da cache do repositório e ficam guardadas em `registo_meta3/`.
- Achados novos: 7 a 12.

**Dados:** [registo_meta3/icl_amalia_execucao1.csv](registo_meta3/icl_amalia_execucao1.csv) (métricas desta execução, com a coluna por tema inválida).

### R7. Notebook 06, execução 2, e revisão do Gonçalo (9 e 10 dez. 2026)

**O quê:** voltar a correr o notebook 06 no Colab com as partições corrigidas (D24), e tratar a revisão do Gonçalo aos PR #35 e #36.

**Como:** sessão nova do Colab, *Run all*. A célula da avaliação deu um `SyntaxError`, porque a linha `pd.concat(resultados, ignore_index=True)` tinha ficado partida (`igno` / `e_index`) por uma tecla carregada sem querer no Colab. Corrigida à mão, a célula e as seguintes correram sem erros.

**Resultados:**

- Pediram-se exatamente as 610 respostas que faltavam: 340 da C3 e 270 da C4 (cerca de 0,1–0,8 s por resposta). As outras vieram da cache, e a escolha do k ficou igual (k = 16 nas duas).
- A cache no Drive ficou com 4 354 respostas. As 610 das partições erradas da execução 1 saíram do `resultados/icl/amalia.jsonl` (fica com as 3 744 que o notebook usa) e estão em [registo_meta3/amalia_particoes_colab.jsonl](registo_meta3/amalia_particoes_colab.jsonl).
- **Reprodução neste portátil, sem GPU nem Ollama:** com as partições do ficheiro e com `error_score="raise"`, o notebook corre do início ao fim sem pedir nada ao LLM. As métricas coincidem com as do Colab (diferença máxima 0,0), e as previsões no teste também.

Resultados finais (F1 macro). A estratificada e o teste são os da R6; por tema muda:

| | Estratificada | Por tema | Teste |
| --- | --- | --- | --- |
| AMALIA C1 | 0,44 ± 0,06 | 0,44 ± 0,04 | 0,40 |
| AMALIA C2 | 0,36 ± 0,02 | 0,36 ± 0,03 | 0,35 |
| AMALIA C3 (k = 16) | 0,45 ± 0,07 | 0,49 ± 0,05 | 0,40 |
| AMALIA C4 (k = 16) | 0,54 ± 0,04 | 0,48 ± 0,03 | 0,60 |

Fração de HUM na C3 com k = 16, com a cache limpa: 52% (era 59% com as respostas das partições erradas).

**Revisão do Gonçalo (aprovou e integrou o #35 e o #36):**

1. **Extração da C2.** A regra `resposta[^\n]*?\b(HUM|LLM)\b` aceitava a palavra "resposta" a meio de uma frase, por isso uma resposta cortada antes da linha final podia ganhar uma etiqueta. A proposta dele (exigir que a linha comece por "Resposta") foi testada nas 426 respostas da C2 do AMALIA: **340 passariam a inválidas**, porque o AMALIA escreve "Resposta: HUM" no fim da mesma linha. Regra adotada: "Resposta" (ou "Resposta final") seguida logo da etiqueta, só com pontuação pelo meio (D25).
   - Casos verificados:
     - "Para chegar à resposta, vejo se é HUM ou LLM.\nPasso 1…" → inválida;
     - "**Resposta:** HUM" → HUM;
     - "Resposta final: llm" → LLM;
     - "… humano. Resposta: HUM" → HUM.
   - Nas respostas do AMALIA não muda nenhuma etiqueta (0 alterações, 0 inválidas). Nenhuma foi cortada: a mais longa tem 531 caracteres, e todas terminam na etiqueta.
   - Fica um caso ambíguo: "Resposta: HUM ou LLM? Diria LLM" dá HUM.
2. **Ordem das classes na C3.** Confirmado: a sequência de etiquetas é a mesma em todas as partições, por construção. Explicação no achado 9; entra no relatório como limitação.
3. **Descrição do #36 contraditória** quanto à dependência do #35. Os dois já estão integrados, pela ordem certa.
4. **A dúvida sobre o turno de sistema do Gemma** fica com o Gonçalo, para o notebook 07.

**Consequências:** o `src/icl.py` passa a ter a regra nova, e o teste com o LLM falso continua a passar. O notebook 06 ganhou a secção "Resumo". O bloco 3 fica pronto para o PR (`Closes #30`).

### R9. Notebook 07 (Gemma): verificação com um LLM falso e envio para o Drive (10 dez. 2026)

**O quê:** criar o `07_icl_gemma.ipynb` a partir do 06 e corrê-lo do início ao fim neste portátil (macOS), com um LLM falso, numa cópia temporária do repositório.

**Porquê:** apanhar erros de código antes de gastar cerca de 2,5 h de GPU (R4), e confirmar que o notebook volta a correr sem Ollama quando as respostas estão todas guardadas.

**Como:**

- O 07 é o 06 com `MODELO = "gemma3:12b"`, `cache="gemma"`, os nomes "Gemma" nas tabelas e `icl_gemma` nos ficheiros. Os *prompts*, as configurações e o protocolo são os mesmos. Duas diferenças:
  - a introdução diz porquê o Gemma;
  - a instalação no Colab mostra o formato de conversa do modelo (`ollama show gemma3:12b --template`), para ver onde entra o turno de sistema (dúvida da revisão do #36, R7).
- O "Resumo" do 06 não foi copiado: escreve-se com os resultados reais.
- Usa o `src/` do ramo `meta-3-amalia` (partições do ficheiro, D24; extração da C2, D25).
- LLM falso: responde HUM ou LLM conforme o *hash* do *prompt*. Na C2 termina em "Resposta: …", e 1 em cada 50 respostas vem cortada a meio do raciocínio. Os *embeddings* são os verdadeiros (MiniLM-L12 em CPU).

**Resultados:**

- Todas as células correm, em cerca de 11 s. O notebook pede **3 744 respostas**, o mesmo número do `amalia.jsonl`. Escreve `resultados/icl_gemma.csv`, `resultados/previsoes_icl_gemma.csv` e `resultados/icl/gemma.jsonl`.
- As respostas cortadas da C2 contam como inválidas (5 em 426), como pede a D25.
- Segunda execução com um LLM que dá erro se for chamado: **0 pedidos**, e as métricas e as previsões ficam iguais byte a byte às da primeira.
- (Os números do LLM falso não têm significado.)

**Envio para o Drive do Gonçalo** (`O meu disco/pln-projeto/`, pelo conector do Google Drive): `src/` (4 ficheiros), `data/` (treino, teste e `particoes.json`), `notebooks/07_icl_gemma.ipynb` e `resultados/` (`referencia.csv`, `modelo_a.csv`, `modelo_b.csv`). Os tamanhos no Drive coincidem com os do repositório.

**A seguir:** correr o 07 no Colab do browser (GPU T4, *Run all*), trazer `resultados/icl/gemma.jsonl` e os dois CSV para o repositório, e voltar a correr o 07 neste portátil só com a cache, para confirmar os números e que não falta nenhuma resposta. Ver também quantas respostas da C2 são cortadas pelo limite de 400 *tokens*.

### R10. Notebook 07 (Gemma), execução no Colab e verificação (10 dez. 2026)

**O quê:** correr o 07 no Colab (*Run all*, GPU T4, `gemma3:12b`), trazer os resultados para o repositório e confirmar que o notebook os reproduz sem GPU.

**Porquê:** são os resultados do bloco 4 (#31). Também falta o 08, que lê os três ficheiros do Gemma.

**Como:**

- O 07 correu no Colab do browser, a partir do Drive (como o 06). As respostas foram escritas no `gemma.jsonl` do Drive à medida que chegavam: o ficheiro foi criado às 12h57 e os dois CSV às 15h04 (UTC), por isso o notebook levou cerca de **2 h 10 min**, contando a instalação. A estimativa era de 2,5 h (R4).
- Pouco depois de acabar, o Colab desligou a sessão por inatividade. Ao voltar a correr o notebook, todas as respostas já estavam na cache: nenhum pedido novo, e os CSV foram escritos outra vez, iguais.
- Os três ficheiros vieram do Drive pelo conector: `resultados/icl/gemma.jsonl` (973 842 bytes), `resultados/icl_gemma.csv` e `resultados/previsoes_icl_gemma.csv`. O código das células do notebook no Drive é igual ao do repositório.
- O 07 voltou a correr neste portátil, numa cópia do repositório, com um LLM que dá erro se for chamado.
- A análise dos exemplos da C3 e da C4 é a do `docs/registo_meta3/analise_vies.py`, com `gemma3:12b` e `cache="gemma"` no lugar do AMALIA.

**Verificação:**

- O notebook correu do início ao fim em cerca de 10 s, sem nenhum pedido ao LLM. O `icl_gemma.csv` e o `previsoes_icl_gemma.csv` ficaram **iguais byte a byte** aos do Colab.
- O `gemma.jsonl` tem **3 740 respostas**, cada uma com uma chave diferente. Não são 3 744 como no AMALIA porque na C4 com k = 4 há 4 perguntas do treino com o mesmo *prompt* nas duas validações (os mesmos 4 vizinhos), e cada uma só precisa de uma resposta. Na C4 com k = 16, que o AMALIA usou, isso não acontece.
- **0 inválidas** em todas as configurações. As 426 respostas da C2 terminam em "Resposta: HUM|LLM" (entre 426 e 1 016 caracteres, mediana 662): **nenhuma foi cortada** pelo limite de 400 *tokens*.
- As colunas das previsões são `Gemma C1` a `Gemma C4`, e a coluna `llm` é "Gemma", como o 08 pede (comentário do Emerson no #31).

**Resultados:**

Escolha do k (F1 macro, validação estratificada):

| | k = 4 | k = 8 | k = 16 |
| --- | --- | --- | --- |
| C3 | 0,467 ± 0,036 | 0,491 ± 0,053 | **0,515 ± 0,065** |
| C4 | **0,552 ± 0,040** | 0,486 ± 0,035 | 0,518 ± 0,038 |

F1 macro nos três cenários:

| | Estratificada | Por tema | Teste |
| --- | --- | --- | --- |
| Gemma C1 | 0,48 ± 0,09 | 0,48 ± 0,04 | 0,45 |
| Gemma C2 | 0,52 ± 0,08 | 0,52 ± 0,09 | 0,52 |
| Gemma C3 (k = 16) | 0,51 ± 0,06 | 0,47 ± 0,06 | 0,56 |
| Gemma C4 (k = 4) | 0,55 ± 0,04 | 0,57 ± 0,05 | 0,47 |

- *Accuracy* entre 0,48 e 0,57.
- **Matriz de confusão na validação** (certas: HUM de 175, LLM de 165): C1 115 e 55; C2 124 e 60; C3 57 e 126; C4 75 e 115.
- **Teste, C4** (a melhor na validação): acerta 13 de 44 HUM e 29 de 42 LLM.
- **Fração de respostas HUM** (todas as respostas guardadas): C1 e C2 67%; C3 54% (k = 4), 40% (k = 8), 34% (k = 16); C4 37% (k = 4), 28% (k = 8), 35% (k = 16).
- **C3, fração de HUM por partição** (exemplos `HLHL`, `HLHLHLHL` e `HHHLLLLLHLHHLLHH` em todas): 0,72 / 0,50 / 0,35 / 0,26 / 0,87 com k = 4; 0,44 / 0,38 / 0,41 / 0,18 / 0,59 com k = 8; 0,26 / 0,25 / 0,37 / 0,18 / 0,35 com k = 16.
- **C4, a resposta é igual à etiqueta do vizinho mais parecido** em 38% (k = 4), 42% (k = 8) e 43% (k = 16) das perguntas; igual à maioria dos vizinhos em 52%, 48% e 47%.
- **C2:** 54% de respostas certas no treino. Termos nas justificações, entre as que concluem HUM (285) e LLM (141): "direta" 100% e 100%; "factual" 89% e 100%; "modelo de linguagem" 13% e 87%; "humano" 9% e 26%.
- **Formato de conversa do Gemma** (`ollama show gemma3:12b --template`): as mensagens com papel `system` e `user` passam as duas a `<start_of_turn>user`. Não há turno de sistema.

**Achados:** 17 a 23, no topo deste registo.

**Consequências:**

- O bloco 4 fica pronto para o PR (`Closes #31`): o notebook 07 com a secção "Resumo" e os três ficheiros de resultados.
- O Emerson pode voltar a correr o 08 com os dois LLM.
- Os números da análise dos exemplos (C3 por partição e vizinhos da C4) estão só neste registo. Para entrarem no relatório, têm de sair do 08 (comentário no #32).

### Problemas de execução no Colab (9 dez. 2026)

Para não se repetirem nos notebooks 06 e 07:

- **Clone do repositório privado:** o *token fine-grained* do GitHub não guardou o acesso ao repositório (403, "Write access to repository not granted"). Solução usada no teste: o caderno leva dentro o código de `src/` e o treino, e não precisa do GitHub. Para os notebooks 06 e 07 é preciso outra solução, porque as respostas (`resultados/icl/`) têm de voltar ao repositório.
- **`apt-get install zstd` falhou** (lista de pacotes desatualizada), e sem o `zstd` o instalador do Ollama não corre. Solução: `apt-get update` antes.
- **O *kernel* do VS Code ficou preso a ligar** depois de reiniciar. Solução: escolher de novo *Select Kernel → Colab → New Colab Server → T4*.
- **Os *Secrets* do Colab não funcionam a partir do VS Code** (o aviso do `HF_TOKEN` mostra isso). Não afeta nada, porque nada depende deles.
- **Uma linha de código partida no Colab** (notebook 06, execução 2): uma tecla carregada sem querer partiu `ignore_index` em duas linhas, e a célula deu `SyntaxError`. O código do repositório estava certo. Lição: se uma célula que já correu der erro de sintaxe, comparar com a versão do repositório antes de mexer no código.
- **O Colab gratuito desliga a sessão por inatividade** (notebook 07, 10 dez.). Desta vez foi depois de o notebook acabar, e nada se perdeu. Mesmo que tivesse sido a meio, a cache guarda cada resposta no Drive logo que chega, e ao voltar a correr só se pedem as que faltam. Para não acontecer: deixar o separador do Colab visível e mexer na página de vez em quando.
- **O primeiro `drive.mount` deu `ValueError`** (notebook 07): a autorização do Google não tinha acabado. Voltar a correr a célula resolveu.
