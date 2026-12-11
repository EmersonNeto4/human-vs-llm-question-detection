# Registo da Meta 3: testes, resultados e achados

Diário de tudo o que se corre na Meta 3, por ordem. Cada entrada diz **o quê**, **porquê**, **como**, **o que saiu**, **o que se aprendeu** e **o que mudou** por causa disso. É a memória do projeto para o relatório final e para a defesa.

- As decisões formais ficam em [decisoes.md](decisoes.md) (D15 em diante). Este registo é a evidência que as justifica.
- Os dados brutos das entradas ficam em [registo_meta3/](registo_meta3/).
- Atualiza-se **sempre que se corre alguma coisa**, mesmo que corra mal.

## Achados até agora (resumo vivo)

> **Atenção (10 dez.):** os achados 1 a 27 foram obtidos com a versão antiga dos dados (D26, R13). **Foram revistos com os dados novos na R17 (11 dez.):** a tabela dessa entrada diz, para cada um, se se mantém e quais são os números novos. Para o relatório, valem os números da R17 e os achados 28 e 29.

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
14. **O AMALIA sem exemplos parecidos e o TF-IDF erram em perguntas diferentes; com exemplos parecidos (C4), aproximam-se.** O kappa de Cohen entre o TF-IDF e o AMALIA C1–C3 é praticamente zero (−0,05 a 0,00). Na C4 é 0,20, e a C4 erra mais nas perguntas em que o TF-IDF erra (59% contra 39%). Uma explicação possível: a C4 usa as perguntas do treino mais parecidas, que são em parte a mesma informação que o TF-IDF aprende (R8).
15. **Há perguntas LLM que ninguém reconhece.** No teste, 13 das 86 perguntas são erradas pelo TF-IDF e pela C4 ao mesmo tempo. Dez são perguntas LLM curtas e factuais ("Quem criou o Pac-Man?"), que não se distinguem de uma pergunta escrita por uma pessoa (R8). Para a análise de erros e a defesa: o limite da tarefa só com a pergunta.
16. **As justificações da C2 do AMALIA são genéricas.** "Clara" e "estruturada" aparecem em 85–100% das respostas, concluam HUM ou LLM. O raciocínio não usa sinais que separem as classes, o que explica o 97% de HUM (R8).
17. **O Gemma fica à frente do AMALIA, mas também abaixo da Meta 2.** F1 macro (estratificada / por tema / teste): C1 0,48 / 0,48 / 0,45 (AMALIA 0,44 / 0,44 / 0,40); C2 0,52 / 0,52 / 0,52 (0,36 / 0,36 / 0,35); C3 0,51 / 0,47 / 0,56 (0,45 / 0,49 / 0,40). A melhor do Gemma é a C4 com k = 4: 0,55 / 0,57 / 0,47 (AMALIA C4, k = 16: 0,54 / 0,48 / 0,60). O TF-IDF + LinearSVC tem 0,65 / 0,58 / 0,71 (R10).
18. **O *Chain-of-Thought* ajuda o Gemma e piora o AMALIA.** No Gemma, a C2 tem 0,52 contra 0,48 da C1, e é a configuração mais estável nos três cenários. Mesmo assim, as justificações não separam as classes: "direta" aparece em 100% das respostas, concluam HUM ou LLM, e "factual" em 89% e 100% (R10). É o mesmo padrão do achado 16 (o "clara" e o "estruturada" do AMALIA).
19. **O viés do Gemma muda de sentido com exemplos.** Sem exemplos responde HUM em 67% das perguntas (C1 e C2); com exemplos responde sobretudo LLM (HUM em 28–54% das respostas, conforme a configuração e o k). O AMALIA preferia HUM em todas as configurações (achado 8) (R10).
20. **A C3 do Gemma é menos instável do que a do AMALIA, e na C4 o Gemma copia ainda menos os vizinhos.** Com a mesma sequência de etiquetas em todas as partições, a fração de HUM na C3 varia entre partições de 26% a 87% com k = 4, de 18% a 59% com k = 8 e de 18% a 37% com k = 16 (AMALIA com k = 16: 15–93%). Na C4, a resposta coincide com a etiqueta do vizinho mais parecido em 38–43% das perguntas (AMALIA: 53–62%) e com a maioria dos vizinhos em 47–52% (R10).
21. **Na C4 do Gemma, o k escolhido na validação não se confirma no teste.** Com k = 4 tem 0,55 na estratificada e 0,57 por tema, mas 0,47 no teste, onde acerta só 13 das 44 perguntas HUM. O teste tem 86 perguntas (cerca de 1,2 pontos por erro) e não serve para escolher, por isso a escolha fica. Para o relatório: a variação entre cenários é da ordem das diferenças entre configurações (R10).
22. **O Gemma não tem turno de sistema.** O formato de conversa no Ollama (`ollama show gemma3:12b --template`) põe as mensagens de sistema num turno do utilizador à parte (`<start_of_turn>user`). As instruções e o "Vamos pensar passo a passo." da C2 ficam num turno separado da pergunta, que era o objetivo da D22. Responde à dúvida da revisão do #36 (R7, R10). Para o relatório: o mesmo *prompt* chega aos dois modelos com uma forma diferente.
23. **Há um artefacto de codificação no treino.** Uma pergunta HUM tem as aspas guardadas como `_x0093_…_x0094_` (nenhuma no teste, nenhuma LLM). Na C2, o Gemma conclui LLM por causa dessa marca (R10). Só afeta uma pergunta, mas é um exemplo para a análise de erros: o modelo usa sinais que vêm da preparação dos dados.
24. **O AMALIA não reconhece melhor as perguntas que gerou.** Todas as perguntas LLM são do AMALIA, mas o recall de LLM do Gemma é maior nas quatro configurações: 0,33–0,76 contra 0,03–0,52. Mesmo na C1, em que os dois preferem HUM, o Gemma acerta mais LLM (0,33 contra 0,22) e perde pouco nas HUM (0,66 contra 0,73). O AMALIA tende a achar humanas as perguntas que ele próprio gerou (R11). Para a defesa: contraria a hipótese da preferência de um LLM pelo próprio texto, dada na teórica.
25. **Na C2, os dois LLM descrevem as perguntas da mesma maneira, conclua o que concluir.** O AMALIA usa "clara" e "estruturada" (85–100% das respostas), o Gemma "direta", "factual" e "simples" (89–100%), sejam as conclusões HUM ou LLM. O AMALIA liga essas descrições a HUM. O Gemma usa-as para justificar as duas classes. O raciocínio justifica uma decisão que não decorre da análise (R11).
26. **Nos LLM, a queda para a validação por tema não é sistemática.** Os supervisionados caem todos 0,04–0,07 da estratificada para a validação por tema. No ICL, duas configurações caem como eles, a C4 do AMALIA (0,05) e a C3 do Gemma (0,04), e duas sobem, a C3 do AMALIA e a C4 do Gemma. Tudo dentro do desvio. Não se pode dizer que os exemplos mudam pouco as respostas: na C3 do AMALIA com k = 16, a fração de HUM vai de 15% a 93% conforme a partição (R12). O Gemma C4 por tema (0,57) fica ao nível da Meta 2 (R11).
27. **Os LLM concordam mais entre si do que com o TF-IDF, mas pouco.** O kappa entre os dois LLM na mesma configuração é de 0,34 na C1 e 0,37 na C3 (com os mesmos exemplos), mas só 0,01 na C2 e 0,19 na C4. Com o TF-IDF, o kappa não passa de 0,20. No teste, os três melhores modelos erram juntos só 6 das 86 perguntas. O Gemma acerta perguntas LLM curtas e factuais que o TF-IDF e o AMALIA erram, mas toma 23 perguntas HUM por LLM (R11).
28. **Os vizinhos da C4 dependem da máquina, e o limite do empate tem de cair entre os casos que decidem.** Os *embeddings* variam até 3,6e-7 entre o Windows e o macOS, e a ordem em que se calculam também muda os valores. Um empate verdadeiro (1,8e-7 a 2,4e-7) tem de contar como empate; uma ordem real (0,95e-6 a 1,31e-6) não. A tolerância de 1e-6 ficava em cima do segundo caso, por isso passou a 5e-7 (D28, R14, R15). Lição: guardar as respostas e verificar fora do Colab é o que apanha estes problemas, tal como nas partições (achado 12).
29. **Com os dados novos, o Gemma mantém as conclusões, mas a C4 já não aguenta os temas novos.** F1 macro (estratificada / por tema / teste): C1 0,48 / 0,48 / 0,46; C2 0,55 / 0,55 / 0,48; C3 (k = 4) 0,51 / 0,53 / 0,50; C4 (k = 16) 0,57 / 0,52 / 0,55. A C4 continua a melhor na validação, a C2 continua a melhorar a C1 e, com exemplos, o Gemma continua a preferir LLM (HUM em 27–47% das respostas). Mudam os k (C3 de 16 para 4, C4 de 4 para 16). A C4 cai de 0,57 para 0,52 na validação por tema, e o teste (0,55) deixa de contradizer a validação: corrige o achado 21 e a parte do Gemma no achado 26. Na C4, o Gemma e o AMALIA ficam ao mesmo nível (AMALIA 0,56 / 0,55 / 0,57) (R16).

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

### R8. Notebook 08 (comparação), primeira versão só com o AMALIA (10 dez. 2026)

**O quê:** o notebook `08_comparacao` junta a Meta 2 e a Meta 3. Tem sete secções: tabela geral, queda por tema, previsões e matrizes de confusão (com a pergunta "o AMALIA reconhece melhor as perguntas que gerou?"), respostas inválidas, concordância com o TF-IDF, erros comentados no teste e o raciocínio da C2.

**Porquê:** o Gonçalo está a correr o notebook 07 (Gemma, cerca de 2,5 h). Para não ficar parado à espera, o 08 fica feito já. Um LLM entra quando existe o seu `resultados/icl_<llm>.csv`, por isso as linhas do Gemma aparecem sem mudar o código.

**Como:**

- O 08 não chama nenhum LLM. As previsões da validação (340 perguntas, 5 partições estratificadas) refazem-se a partir da cache, com o mesmo `ClassificadorICL`.
- O TF-IDF volta a ser treinado com as mesmas peças do 05.
- O teste lê as previsões guardadas por cada notebook.
- Corrido neste portátil, sem GPU nem Ollama, do início ao fim, sem erros.
- **Nomes que o 07 tem de usar:** cache `gemma`, `icl_gemma.csv` e `previsoes_icl_gemma.csv`, com a coluna `llm` a começar por "Gemma" e as colunas das previsões "Gemma C1" a "Gemma C4", como no 06.

**Resultados (só AMALIA):**

- **Os números batem com o 06:** a C4 acerta 111 HUM e 73 LLM na validação. O TF-IDF + LinearSVC acerta 117 HUM e 104 LLM, como na Meta 2.
- **O controlo da queda por tema funciona.** Na C1 a queda é 0,000 e na C2 0,001. Sem exemplos no *prompt*, cada pergunta recebe a mesma resposta nos dois cenários. A C4 cai 0,05, perto dos modelos supervisionados (0,04–0,07). A C3 *sobe* 0,04 por tema, dentro do desvio entre partições (0,05–0,07).
- **Concordância com o TF-IDF (kappa de Cohen, validação):**
  - C1–C3: entre −0,05 e 0,00.
  - C4: 0,20.
  - Das 119 perguntas em que o TF-IDF erra, a C4 erra 59%. Nas outras erra 39%.
  - Na C1–C3, a taxa de erro é a mesma nos dois grupos (47–52%).
- **13 das 86 perguntas do teste ninguém acerta** (nem o TF-IDF, nem a C4). Dez são perguntas LLM curtas e factuais classificadas como HUM, como "Quem criou o Pac-Man?" ou "Em que cidade se realizam os Jogos Olímpicos de 2028?". Três são perguntas HUM classificadas como LLM.
- **No teste, a C4 acerta 12 perguntas que o TF-IDF erra**, e o TF-IDF acerta 20 que a C4 erra. Destas 20, 14 são LLM classificadas como HUM.
- **As justificações da C2 não distinguem as classes.** "Clara" aparece em 99% das que concluem HUM e em 85% das que concluem LLM; "estruturada", em 97% e 100%. "Humano" aparece em 49% e 31%.
- **Recall de LLM do AMALIA** (o AMALIA gerou todas as perguntas LLM): 0,22 na C1, 0,03 na C2, 0,52 na C3 e 0,44 na C4. Só se conclui alguma coisa ao lado do Gemma.

**Consequências:**

- Quando chegarem os resultados do Gemma, corre-se o 08 de novo e escrevem-se os comentários de cada secção e o resumo.
- Os achados 14 a 16 entram no topo deste registo.
- A tabela para o relatório fica em `resultados/tabela_final_meta3.csv`.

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

### R11. Notebook 08 com os dois LLM e revisão do Gonçalo (10 dez. 2026)

**O quê:** juntar o ramo do Gemma (#38) ao `meta-3-comparacao`, tratar a revisão do 08 que o Gonçalo deixou no #32 e voltar a correr o 08 com os dois LLM.

**Porquê:** o 08 é a fonte dos números da comparação no relatório. A análise dos exemplos da C3 e da C4 estava só no `analise_vies.py`, que não é entregue.

**Verificação do 07, antes de usar os números:** o 07 voltou a correr neste portátil (Windows), numa cópia do ramo `meta-3-gemma`, só com a cache. O `icl_gemma.csv` e o `previsoes_icl_gemma.csv` ficaram iguais byte a byte aos do Colab, e a cache não ganhou nenhuma resposta. Confirma a R10 noutro sistema.

**Revisão do Gonçalo (#32), os quatro pontos tratados:**

1. **Secção nova "Os exemplos do *prompt*"**, para os dois LLM e os três valores de k:
   - na C3, a fração de HUM por partição, com a sequência de etiquetas dos exemplos;
   - na C4, a concordância com o vizinho mais parecido e com a maioria dos vizinhos.
   Na maioria, os empates (possíveis com k par) ficam de fora e são contados à parte: 126 perguntas com k = 4, 84 com k = 8 e 72 com k = 16. O `analise_vies.py` resolvia os empates pela etiqueta que aparecia primeiro. Por isso, a concordância do Gemma com a maioria dá 47–49% no notebook, contra 47–52% na R10. Os outros números da R6 e da R10 confirmam-se.
2. O comentário da lista `outros` (acertos por classe) foi corrigido: tem os outros modelos da Meta 2, não só os de *embeddings*.
3. Nos termos da C2, "natural" deixou de contar "pouco natural" e "não natural", que passaram a ter linha própria. "Direta" e "factual" entraram por causa do Gemma.
4. Na C2 mostram-se 2 perguntas HUM e 2 LLM, em vez de 2 e 1.

**Resultados (08 com os dois LLM; as interpretações ficam nos comentários de cada secção e no resumo do 08):**

- **Melhor de cada família pela estratificada** (F1 estratificada / por tema / teste): TF-IDF + LinearSVC 0,65 / 0,58 / 0,71; *embeddings* + regressão logística 0,60 / 0,56 / 0,58; AMALIA C4 (k = 16) 0,54 / 0,48 / 0,60; Gemma C4 (k = 4) 0,55 / 0,57 / 0,47.
- **Queda por tema** (estratificada − por tema): C1 e C2 entre −0,002 e 0,005 nos dois LLM; AMALIA C3 −0,04 e C4 0,05; Gemma C3 0,04 e C4 −0,02.
- **Recall de LLM / HUM na validação:**

  | | AMALIA | Gemma |
  | --- | --- | --- |
  | C1 | 0,22 / 0,73 | 0,33 / 0,66 |
  | C2 | 0,03 / 0,97 | 0,36 / 0,71 |
  | C3 | 0,52 / 0,47 | 0,76 / 0,33 |
  | C4 | 0,44 / 0,63 | 0,70 / 0,43 |

- **Teste, Gemma C4:** acerta 13 de 44 HUM e 29 de 42 LLM.
- **Kappa de Cohen (validação):**
  - TF-IDF com o AMALIA: −0,05 a 0,20; com o Gemma: −0,03 a 0,09.
  - AMALIA com o Gemma, na mesma configuração: C1 0,34, C2 0,01, C3 0,37, C4 0,19.
- **Erros em comum com o TF-IDF** (taxa de erro quando o TF-IDF erra / quando acerta): Gemma C1 0,49 / 0,51, C2 0,51 / 0,43, C3 0,47 / 0,46, C4 0,45 / 0,44.
- **Teste:**
  - os três melhores (TF-IDF, AMALIA C4 e Gemma C4) erram juntos 6 das 86 perguntas: 3 HUM e 3 LLM;
  - o Gemma acerta 12 perguntas que o TF-IDF erra, das quais 9 são LLM;
  - erra 31 que o TF-IDF acerta, das quais 23 são HUM.
- **Termos da C2** (fração nas respostas que concluem HUM / LLM):
  - Gemma: "direta" 1,00 / 1,00; "factual" 0,89 / 1,00; "simples" 0,92 / 0,97; "modelo de linguagem" 0,13 / 0,87;
  - AMALIA: "clara" 0,99 / 0,85; "estruturada" 0,97 / 1,00;
  - "pouco natural" ou "não natural": quase nunca (0,00 arredondado).

**Achados:** 24 a 27, no topo deste registo.

**Consequências:**

- O 08 tem comentários em todas as secções e um resumo.
- O relatório final passa a usar os números do 08, incluindo os da análise dos exemplos.
- O `meta-3-comparacao` inclui o ramo do Gemma. O PR deste ramo fica para depois do #38.

### R12. Revisão do Gonçalo no PR #39 (10 dez. 2026)

**O quê:** o Gonçalo reviu o PR #39 (notebook 08). Correu o 08 no macOS (scikit-learn 1.9.1) só com as respostas guardadas: a `tabela_final_meta3.csv` ficou igual byte a byte. Conferiu com os outputs as afirmações dos comentários e pediu duas correções e um pormenor.

**Correções** (os números confirmados nos outputs do 08):

1. **Secção 5, Gemma.** "Os exemplos puxam-no sempre para LLM" era falso com k = 4: nas partições 1 e 5 responde HUM a 72% e 87% das perguntas, mais do que sem exemplos (66% na C1, 67% na C2). Passou a "Com 8 e 16 exemplos, puxam-no para LLM em todas as partições (18–59% de HUM, contra 66–67% sem exemplos). Com 4, depende da partição (26–87%)."
2. **Secção 2, último ponto.** "Os LLM não mostram a dependência do tema" era forte demais, porque a C4 do AMALIA cai 0,05, tanto como os supervisionados. Também saiu "bate com o pouco que os exemplos mudam as respostas": na C3 do AMALIA com k = 16, a fração de HUM vai de 15% a 93%. Passou a "a queda não é sistemática: duas configurações caem como os modelos supervisionados e duas sobem". Achado 26 ajustado.
3. **Pormenor, secção 6.** "Os erros dos LLM não dependem dos do TF-IDF" passou a "dependem pouco", com o maior caso: Gemma C2, 51% contra 43%.

**Verificação:** o 08 corre do início ao fim no Windows. Os CSV de `resultados/` não mudam. No relatório, a frase "no ICL não há padrão" passa a ter a mesma redação.

### R13. Conjunto de dados atualizado: partições novas e Meta 2 outra vez (10 dez. 2026)

**O quê:** os TSV de treino e teste foram substituídos pela versão atualizada dos docentes. Gerou-se outra vez o `particoes.json` e voltaram a correr os notebooks 01 a 05 (Meta 2). Ramo `meta-3-dados-novos`.

**Porquê:** os resultados até aqui usavam uma versão antiga dos dados (D26). O `particoes.json` guardava os números das linhas do TSV antigo: com os ficheiros novos, os notebooks falhavam ou usavam partições erradas.

**Como:**

- Comparação das duas versões (pandas):
  - treino de 342 para 362 linhas, comparando pelo texto da pergunta: 267 iguais, 74 saem e 94 entram (corrigido na revisão do #41; os números antes escritos aqui estavam errados);
  - teste de 86 para 91: só 22 perguntas se mantêm;
  - colunas iguais e cerca de 50% de HUM nos dois conjuntos;
  - tema novo, Geografia do Brasil: 16 perguntas no treino e 4 no teste, cada uma com um código de autor diferente;
  - a pergunta repetida é a mesma ("Em que ano foi fundada a Universidade de Coimbra?", HUM num grupo e LLM noutro) e continua a ser removida, por isso o treino fica com 360;
  - nenhuma pergunta aparece no treino e no teste.
- `particoes.json` apagado e gerado outra vez pelo `01_dados`, no Windows (scikit-learn 1.9.1, ambiente do `requirements.txt`).
- Notebooks 01 a 05 executados com o nbclient. Foi preciso corrigir o código em dois sítios:
  - 04: o `assert` tinha o tamanho do teste escrito à mão (86); passou a usar `len(dados.carregar_teste())`;
  - 05: a análise dos termos assumia que a regressão logística escolhida usava palavras + caracteres. Com os dados novos usa só caracteres, que não se leem, e a tabela de termos ficava vazia. A análise passou a treinar uma regressão logística com palavras + caracteres, com o mesmo `C`. Os dois temas de exemplo (eram Vinhos e Pintura, escritos à mão) passaram a ser os extremos calculados.
- Todos os comentários dos notebooks 01 a 05 foram reescritos com os números novos.

**Resultados (F1 macro: estratificada / por tema / teste):**

| Modelo | Antes | Agora |
| --- | --- | --- |
| Classe maioritária | 0,34 / 0,34 / 0,34 | 0,34 / 0,34 / 0,34 |
| TF-IDF + Regressão logística | 0,64 / 0,61 / 0,71 (palavras + caracteres, `C = 100`) | **0,65 / 0,61 / 0,68** (caracteres, `C = 100`) |
| TF-IDF + LinearSVC | **0,65 / 0,58 / 0,71** (caracteres, `C = 10`) | 0,65 / 0,62 / 0,68 (caracteres, `C = 1`) |
| *Embeddings* + Regressão logística | **0,60 / 0,56 / 0,58** (MiniLM-L12, `C = 100`) | 0,59 / 0,57 / 0,54 (MiniLM-L6, `C = 1`) |
| *Embeddings* + LinearSVC | 0,60 / 0,56 / 0,59 (MiniLM-L12, `C = 10`) | **0,60 / 0,56 / 0,53** (MiniLM-L6, `C = 0,1`) |

A negrito, o melhor de cada família pela estratificada. A entrada só com a pergunta continua a ser a melhor (0,63 contra 0,62 com a resposta).

**Achados:**

- **Os melhores modelos da Meta 2 mudam, mas as conclusões mantêm-se:** o TF-IDF ganha aos *embeddings* nos três cenários, os dois classificadores empatam e todos caem na validação por tema (agora 2 a 4 pontos no TF-IDF).
- **A escolha dos *embeddings* é instável:** o MiniLM-L6 (inglês) ganha na estratificada, mas é o pior dos quatro no teste (0,53–0,54). O Serafim, último na estratificada, é o melhor no teste (0,60–0,62).
- **Os dois TF-IDF dão a mesma matriz de confusão no teste** (31/15 e 14/31).

**Consequências:**

- A C4 passa a usar o MiniLM-L6 (D27, decisão do grupo). `src/icl.py` alterado.
- O 06 (AMALIA) e o 07 (Gemma) voltam a correr no Colab com os dados e as partições novas. Na C1 e na C2, as respostas guardadas servem para as perguntas que não mudaram; na C3 e na C4, os exemplos mudam com as partições e as respostas têm de ser pedidas outra vez.
- Depois: o 08 e o relatório final, com todos os números novos, e os achados 1 a 27 revistos.

### R14. Notebook 06 (AMALIA) com os dados atualizados: Colab e verificação (10 dez. 2026)

**O quê:** voltar a correr o 06 no Colab com os dados e as partições novas (R13), e confirmar no portátil que o notebook corre só com as respostas guardadas.

**Como:**

- No Drive (`pln-projeto/`, pelo conector), as versões novas de `data/`, `src/`, `resultados/` (referência e Meta 2) e do 06. As antigas foram para o lixo. O `amalia.jsonl` ficou, para aproveitar as respostas da C1 e da C2 das perguntas que não mudaram.
- Colab no browser, GPU T4, *Run all*: das 17h59 às 18h25 (UTC), cerca de **26 min**.
- No portátil, o 06 correu numa cópia temporária com a cache do Drive e com um LLM que dá erro se for chamado.

**Problema: faltava uma resposta.** O portátil precisava de 1 resposta que o Colab não pediu: C4 com k = 16, pergunta "Na mecânica automóvel, o que significa a sigla DPF?". Dois dos vizinhos têm semelhanças que diferem só 1,8e-7, e o arredondamento de cada máquina trocava a ordem dos dois no *prompt*. Há 6 *prompts* com empates destes (diferença < 1e-6), todos na C4 com k = 16.

**Correção (D28):** semelhanças a menos de 1e-6 contam como empate, e os empatados ficam pela ordem do treino. Com a regra nova, as 3 962 respostas que o 06 usa estão todas na cache do Colab: o portátil não pede nenhuma, e as métricas e as previsões ficam iguais às do Colab (só muda o fim de linha dos CSV, LF no Colab e CRLF no Windows).

**Cache:** o `amalia.jsonl` do Drive tinha 7 490 linhas, com as respostas dos dados antigos. O `icl.ler_respostas` lê o ficheiro inteiro (respostas inválidas, tendência para cada classe), por isso ficaram só as **3 962** entradas que o 06 usa. As antigas estão no histórico do git.

**Resultados (F1 macro: estratificada / por tema / teste):**

| Configuração | Antes (dados antigos) | Agora |
| --- | --- | --- |
| C1 | 0,44 / 0,44 / 0,40 | 0,45 / 0,44 / 0,39 |
| C2 | 0,36 / 0,36 / 0,35 | 0,37 / 0,37 / 0,33 |
| C3 | 0,45 / 0,49 / 0,40 (k = 16) | 0,49 / 0,42 / 0,50 (k = 16) |
| C4 | 0,54 / 0,48 / 0,60 (k = 16) | **0,56 / 0,55 / 0,57** (k = 8) |

- Escolha do k (estratificada): C3 0,38 / 0,37 / 0,49 para k = 4 / 8 / 16; C4 0,51 / 0,56 / 0,55.
- 0 respostas inválidas em 3 962.
- Fração de HUM: C1 76%, C2 97%, C3 96% / 98% / 33% (k = 4 / 8 / 16), C4 76% / 69% / 55%.
- Matriz da validação (360): C2 acerta 178 de 183 HUM e 6 de 177 LLM; C4 131 HUM e 75 LLM; C3 72 HUM e 110 LLM.

**Achados:**

- **As conclusões do AMALIA mantêm-se:** a C4 é a melhor, a C2 é a pior e o AMALIA fica abaixo dos modelos supervisionados.
- **Mudam dois pormenores:** a C4 escolhe k = 8 e quase não cai na validação por tema (0,56 para 0,55, antes 0,54 para 0,48); a C3 com 16 exemplos passa a puxar para LLM (33% de HUM, antes 52%).

**Consequências:** o 07 (Gemma) usa os mesmos vizinhos, por isso a regra nova também serve as respostas que o Gonçalo pedir no Colab. Falta o 07, depois o 08 e o relatório.

### R15. Tolerância do empate: verificação no Windows da proposta de 5e-7 (10 dez. 2026)

**O quê:** no #41, o Gonçalo mostrou que, com a tolerância de 1e-6, o 07 pede 1 resposta no macOS (albufeira, C4 com k = 16, por tema). A diferença entre o 16.º e o 17.º vizinho fica entre 0,95e-6 e 1,13e-6 no macOS, mesmo em cima do limite. Propôs 5e-7. Aqui verifica-se a proposta no Windows.

**Como:** os *embeddings* foram calculados pela ordem do notebook (treino sem a primeira pergunta, depois a primeira, depois o teste), porque a ordem muda os valores. Para cada pergunta das partições das duas validações e do teste, compararam-se os 16 vizinhos com 1e-6, com 5e-7 e sem regra de empate.

**Resultados (diferenças mais pequenas entre vizinhos consecutivos, até ao 17.º):**

| Pergunta | Windows | macOS (Gonçalo) |
| --- | --- | --- |
| DPF | 2,4e-7 | 1,8e-7 |
| pirâmides | 6,6e-7 | 3,0e-7 |
| Medusa | 8,1e-7 | 1,04e-6 |
| albufeira | 1,31e-6 | 0,95e-6 a 1,13e-6 |

- No Windows, 1e-6 e 5e-7 dão os mesmos vizinhos, pela mesma ordem, em todas as partições. A regra só muda o *prompt* do DPF, que as duas tratam como empate.
- Nas pirâmides e na Medusa, a ordem do treino coincide com a ordem por semelhança, por isso contar ou não como empate não muda nada.

**Achados:**

- **A variação entre máquinas chega a 3,6e-7** (pirâmides), mais do que se pensava.
- **Só dois casos decidem o limite:** o DPF precisa de empate (no máximo 2,4e-7) e a albufeira não pode ter empate (no mínimo 0,95e-6). O 5e-7 fica entre os dois, com folga dos dois lados.

**Consequências:** a tolerância passa a 5e-7 (o Gonçalo muda o `src/icl.py` e a D28 no ramo do Gemma). O 06 não muda no Windows.

### R16. Notebook 07 (Gemma) com os dados atualizados: Colab, tolerância do empate e verificação (10 dez. 2026)

**O quê:** voltar a correr o 07 no Colab com os dados e as partições novas (R13), confirmar no macOS que o notebook corre só com as respostas guardadas, e atualizar os textos do 07.

**Porquê:** os resultados do Gemma no repositório eram dos dados antigos. O #41 só entra na `dev` com as respostas novas dos dois LLM.

**Como:**

- **Drive** (`pln-projeto/`, pelo conector): as versões novas de `data/`, `src/` (do `61cc1b1`, ainda sem a regra do empate da D28), `resultados/` (referência e Meta 2) e do 07. O `gemma.jsonl` antigo ficou, para aproveitar as respostas da C1 e da C2 das perguntas que não mudaram.
- **Colab:** a quota de GPU da primeira conta tinha acabado, por isso o 07 correu noutra conta do Gonçalo, com a pasta do Drive partilhada. Correu com GPU T4 e *Run all* numa cópia do notebook; a cópia partilhada não deixava usar o *Run all*. Acabou às 19h07 (UTC) e pediu 3 138 respostas novas (o `gemma.jsonl` passou de 3 740 para 6 878 linhas).
- **macOS:** o 07 correu numa cópia limpa do `a8dc37d` com a cache do Colab e com um LLM que dá erro se for chamado. Uma versão do `perguntar` registava as chaves usadas.

**Problema: faltava uma resposta.** Com a tolerância de 1e-6, o macOS pedia 1 resposta em 3 873. Era a C4 com k = 16, validação por tema, pergunta "Qual é a maior albufeira de Portugal em área de espelho de água?". O 16.º e o 17.º vizinho dela diferem 0,95e-6 a 1,13e-6, conforme a ordem em que se calculam os *embeddings*, e a regra de empate tratou-os como empatados: o 17.º entrou no lugar do 16.º. A chave em falta é exatamente a dessa troca. O Colab usou a ordem por semelhança.

**Correção (D28, revista; R15):** tolerância de 5e-7. Fica entre o maior empate que tem de contar como tal (DPF, até 2,4e-7) e a menor diferença que não pode contar (albufeira, a partir de 0,95e-6).

**Cache:** o `gemma.jsonl` fica só com as **3 964** entradas que o 07 usa. As restantes 2 914 eram dos dados antigos, e o `icl.ler_respostas` lê o ficheiro inteiro. As antigas estão no histórico do git.

**Verificação:** numa cópia limpa do ramo `meta-3-gemma-dados-novos`, com a tolerância a 5e-7 e o LLM bloqueado, os notebooks 01 a 08 correm por ordem sem erros.

- **O 06 e o 07 não pedem nenhuma resposta.** O `icl_amalia.csv`, o `icl_gemma.csv` e os dois ficheiros de previsões ficam iguais aos do repositório. Os do Gemma ficam iguais aos que o Colab escreveu.
- Os ficheiros que mudam são os esperados:
  - o `modelo_b.csv` e o `modelo_b_comparacao.csv`: um número do MiniLM-L6 com regressão logística na estratificada (0,5913 no macOS, 0,5885 no Windows; R13);
  - a `tabela_final_meta3.csv`: ainda é a dos dados antigos e é atualizada com o 08.

**Resultados (F1 macro: estratificada / por tema / teste):**

| Configuração | Antes (dados antigos) | Agora |
| --- | --- | --- |
| C1 | 0,48 / 0,48 / 0,45 | 0,48 / 0,48 / 0,46 |
| C2 | 0,52 / 0,52 / 0,52 | 0,55 / 0,55 / 0,48 |
| C3 | 0,51 / 0,47 / 0,56 (k = 16) | 0,51 / 0,53 / 0,50 (k = 4) |
| C4 | 0,55 / 0,57 / 0,47 (k = 4) | **0,57 / 0,52 / 0,55** (k = 16) |

- **Escolha do k** (estratificada): C3 0,511 / 0,497 / 0,491 para k = 4 / 8 / 16 (desvios 0,06 / 0,03 / 0,02); C4 0,513 / 0,514 / 0,569 (desvio de 0,03 com k = 16).
- **Respostas inválidas:** 0 em 3 964. Nenhuma resposta da C2 ficou cortada antes da linha `Resposta: …`.
- **Fração de HUM** (todas as respostas): C1 e C2 67%, C3 47% / 39% / 27% (k = 4 / 8 / 16), C4 33% / 28% / 32%.
- **Matriz da validação (360):** a C1 acerta 122 HUM e 58 LLM, a C2 134 e 70, a C3 101 e 88, e a C4 73 e 137. A C4 acerta mais perguntas (210).
- **Teste (C4, a melhor na validação):** acerta 15 de 46 HUM e 38 de 45 LLM.
- **C2 no treino:** 57% de respostas certas. "Direta" aparece em 100% das justificações e "factual" em 89% (conclusão HUM) e 100% (LLM). Na pergunta com `_x0093_…_x0094_`, o Gemma continua a concluir LLM por causa da marca.

**Achados:**

- **As conclusões do Gemma mantêm-se:** a C4 é a melhor na validação, a C2 melhora a C1, com exemplos o Gemma prefere LLM, e fica abaixo dos modelos supervisionados (TF-IDF + LinearSVC 0,65 / 0,62 / 0,68).
- **Muda o k** (C3 de 16 para 4, C4 de 4 para 16), e **a C4 passa a cair na validação por tema** (0,57 para 0,52, com desvio 0,09; antes subia, 0,55 para 0,57). O teste deixa de contradizer a validação (0,55, antes 0,47). Corrige o achado 21 e a parte do Gemma no achado 26.
- **Na C4, o Gemma e o AMALIA ficam ao mesmo nível:** 0,57 / 0,52 / 0,55 contra 0,56 / 0,55 / 0,57 (R14). Nas outras configurações o Gemma continua à frente (na C3, no teste, só por 0,01).

**Consequências:** o PR do 07 vai para o `meta-3-dados-novos`. Falta o 08 (Emerson), a revisão dos achados 1–27 com os dados novos e o relatório.

### R17. Notebook 08 (comparação) com os dados atualizados e revisão dos achados 1–27 (11 dez. 2026)

**O quê:** voltar a correr o 08 com os resultados novos dos dois LLM (R14, R16), reescrever os comentários com os números novos e confirmar ou corrigir cada achado anterior.

**Porquê:** o 08 e os achados 1–27 eram dos dados antigos, e o relatório tira os números daqui.

**Como:**

- Antes de integrar o #42, o 06, o 07 e o 08 correram no Windows numa cópia limpa do `34bb0a3`, sem Ollama. O 06 e o 07 não pediram nenhuma resposta, e só mudou a `tabela_final_meta3.csv`.
- No 08, dois tamanhos estavam escritos à mão no código ("Validação (340)" e "Teste (86)"). Passaram a vir de `len(...)`. Os textos das células 0, 5, 8, 9, 12, 14, 15, 17, 20, 26, 28, 29, 32, 36, 39 e 41 foram reescritos com os números novos.
- O 08 voltou a correr do início ao fim no Windows, sem erros.

**Resultados (F1 macro: estratificada / por tema / teste; melhor de cada família pela estratificada):**

| Modelo | Agora |
| --- | --- |
| Classe maioritária | 0,34 / 0,34 / 0,34 |
| TF-IDF + regressão logística | 0,65 / 0,61 / 0,68 |
| *Embeddings* + LinearSVC | 0,60 / 0,56 / 0,53 |
| AMALIA C4 (k = 8) | 0,56 / 0,55 / 0,57 |
| Gemma C4 (k = 16) | 0,57 / 0,52 / 0,55 |

- **Validação, previsto HUM:** AMALIA C1 74%, C2 97%, C3 39%, C4 65%; Gemma C1 e C2 67%, C3 53%, C4 31%; TF-IDF 49%.
- **Recall de LLM (AMALIA / Gemma):** C1 0,24 / 0,33, C2 0,03 / 0,40, C3 0,62 / 0,50, C4 0,42 / 0,77. Recall de HUM: 0,73 / 0,67, 0,97 / 0,73, 0,39 / 0,55, 0,72 / 0,40.
- **Kappa:** TF-IDF com o AMALIA até 0,21 (C4), com o Gemma −0,03 a 0,00. Entre os LLM: 0,35 (C1), 0,01 (C2), 0,41 (C3), 0,15 (C4).
- **Teste:** os três melhores erram juntos 6 das 91 (5 HUM, 1 LLM). O Gemma C4 acerta 18 que o TF-IDF erra (13 LLM, em 10 das quais o AMALIA também erra). O TF-IDF acerta 27 que o Gemma erra (21 HUM). O AMALIA C4 acerta 13 que o TF-IDF erra (10 HUM). O TF-IDF acerta 22 que o AMALIA erra (14 LLM).

**Revisão dos achados 1–27:**

| Achado | Estado com os dados novos |
| --- | --- |
| 1, 2, 4, 5, 12, 13, 22 | Não dependem dos dados (forma do *prompt*, formato, tempo, partições, extração, modelo de conversa). Mantêm-se. 0 inválidas nos dois LLM (R14, R16). |
| 3 | Confirmado: o AMALIA na C2 responde HUM a 97% e tem F1 0,37, a pior configuração. |
| 6 | Mantém-se (o tempo do 06 foi cerca de 26 min com as respostas que já havia). |
| 7 | **Corrigido.** O melhor do AMALIA é a C4 com k = 8: 0,56 / 0,55 / 0,57. Os supervisionados têm 0,59–0,65, 0,56–0,62 e 0,53–0,68. A C4 já quase não cai com temas novos (0,56 para 0,55). No teste, a C4 fica acima dos *embeddings*. |
| 8 | **Corrigido.** O viés para HUM já não está em todas as configurações: a C3 com k = 16 responde HUM a só 33% (39% nas previsões da validação). Nas outras, 55–98%. |
| 9 | **Corrigido.** Com 4 e 8 exemplos, o AMALIA ignora-os (93–100% de HUM em todas as partições). Com 16, passa a puxar para LLM: 19–47% de HUM conforme a partição (antes 15–93%). A limitação da sequência de etiquetas fixa mantém-se. |
| 10, 20 | Confirmados, com números novos. Na C4, a resposta coincide com o vizinho mais parecido em 50–62% (AMALIA) e 35–44% (Gemma), e com a maioria dos vizinhos em 62–69% e 42–47%. Na C3 do Gemma, a fração de HUM entre partições vai de 28–74% (k = 4), 25–47% (k = 8) e 19–49% (k = 16). Já não diminui sempre com mais exemplos. |
| 11, 18 | Confirmados. CoT: AMALIA 0,37 contra 0,45 da C1; Gemma 0,55 contra 0,48. A C2 do Gemma já não é igual nos três cenários: 0,55 / 0,55 / 0,48. |
| 14 | Confirmado. Kappa do TF-IDF com o AMALIA C1–C3 entre −0,07 e 0,03, com a C4 0,21. A C4 erra 55% das perguntas em que o TF-IDF erra, contra 36% nas outras. |
| 15 | **Corrigido.** Os três melhores modelos erram juntos 6 das 91, e agora são quase todas HUM (5), perguntas factuais e bem escritas. A ideia geral mantém-se: há perguntas sem marcas de estilo que ninguém classifica bem. |
| 16, 25 | Confirmados. AMALIA: "clara" e "estruturada" em 85–100% das respostas da C2. Gemma: "direta", "factual" e "simples" em 90–100%. O AMALIA conclui HUM em 438 das 451. |
| 17, 21 | Substituídos pelo achado 29. |
| 19 | Confirmado: o Gemma responde HUM a 67% sem exemplos e a 27–47% com exemplos. |
| 23 | Confirmado (R16). |
| 24 | **Corrigido.** O recall de LLM do Gemma é maior em três das quatro configurações, não em todas. Na C3, o AMALIA puxa para LLM e tem mais recall de LLM (0,62 contra 0,50), à custa do de HUM (0,39 contra 0,55). A média dos dois recalls é maior no Gemma nas quatro. Na C1: 0,33 contra 0,24 (LLM) e 0,67 contra 0,73 (HUM). A conclusão mantém-se. |
| 26 | **Corrigido.** Os supervisionados caem 0,02–0,04. Nos LLM, a C3 do AMALIA cai 0,08, a C4 do Gemma 0,05 e a C4 do AMALIA 0,02; a C3 do Gemma sobe 0,02. As diferenças são da ordem do desvio (0,03–0,09). |
| 27 | **Corrigido nos números.** Kappa entre os LLM 0,35 / 0,01 / 0,41 / 0,15 (C1 a C4); com o TF-IDF até 0,21. Erram juntos 6 das 91. O Gemma acerta 13 perguntas LLM que o TF-IDF erra e toma 21 HUM por LLM. |

**Consequências:** o relatório usa estes números e os achados revistos. Falta integrar o #41 na `dev` e atualizar o relatório (#40).

### R18. Execução final dos notebooks 01–08 e zip da entrega (11 dez. 2026)

**O quê:** correr os notebooks 01 a 08 de raiz, a partir do estado final do relatório (`9d0faac`, que já inclui a `dev` com o #41), e montar o zip da entrega com os notebooks executados.

**Porquê:** o enunciado pede o código e o relatório, sem modelos. Os notebooks têm de correr do início ao fim, e com os resultados à vista os docentes não precisam de os correr.

**Como:**

- Numa cópia limpa do `9d0faac`, no Windows, sem Ollama: o 01 a 08 por ordem, com o `nbclient`. Um LLM que fosse chamado daria erro.
- Das saídas tiraram-se só os avisos do `stderr` (barras de progresso, aviso do Hugging Face, um caminho local). No 06 e no 07, a linha que imprime a raiz do projeto mostra `pln-projeto` em vez do caminho da cópia temporária.
- O zip leva: `relatorio_final.pdf`, um `README.md` próprio da entrega (conteúdo e como correr), `requirements.txt`, `src/`, `notebooks/`, `data/` e `resultados/` (com `resultados/icl/`). Não leva `docs/`, o `CLAUDE.md` nem o README do repositório, que são internos.

**Resultados:**

- Os 8 notebooks correram sem nenhuma célula com erro e sem pedir respostas aos LLM.
- `data/`, `resultados/` e `src/` ficaram iguais aos do commit: o `particoes.json` sai igual, e as métricas e as previsões também.
- Não há referências internas (D#, R#, Ficha, `docs/`) nos notebooks, no `src/`, no relatório nem no README da entrega.
- O zip `PLN_Meta3_Emerson_Neto_Goncalo_Bento.zip` tem 32 ficheiros (cerca de 0,9 MB). Está no Drive, na pasta `pln-projeto`, junto do PDF final.
- **Repetido no macOS** (Gonçalo, Python 3.14), numa cópia limpa do `3d7893e`. Os notebooks, o `src/`, os dados e os resultados desse commit são iguais aos do `9d0faac`. O `langchain-ollama` não estava instalado e o `_llm` da cópia dava erro, por isso qualquer pedido ao LLM falhava. Os oito notebooks correram sem erros em cerca de 1 min 50 s (o 03, com os quatro modelos de *embeddings*, demora 58 s), e o 06, o 07 e o 08 não pediram nenhuma resposta. Tudo saiu igual byte a byte, exceto o `modelo_b.csv` e o `modelo_b_comparacao.csv`, pela diferença já conhecida entre sistemas (R13): o MiniLM-L6 com regressão logística na validação estratificada dá 0,5913 no macOS e 0,5885 no Windows. Arredondado fica 0,59 nos dois, e não muda nenhuma escolha, nenhuma previsão nem a tabela final. Noutro computador, o 03 precisa de internet na primeira execução, para descarregar os modelos de *embeddings*.
- **Zip gerado outra vez** depois da revisão do #40: a Tabela 3 (resultados) voltou a ser citada no texto ("três cenários (Tabela 3: 0,65, 0,61 e 0,68)"). Muda só o PDF; os notebooks, o `src/`, os dados e os resultados são os mesmos do `9d0faac`. Todas as tabelas e figuras do relatório são agora citadas no texto.
- **Zip gerado outra vez** por causa da Tabela 2 (*prompts*): a última linha do item da C4 não cabia na página 2 e aparecia na página 3, depois da tabela. Um `\enlargethispage` dá mais uma linha à página 2, e o item acaba lá. O texto não muda, e o relatório continua com 6 páginas.

**Consequências:** o #40, o #43, o #44 e o #45 estão integrados na `dev`. Falta fazer o PR da `dev` para a `main`, criar a *tag* `meta-3` e submeter no Inforestudante. Se o relatório mudar depois disto, o zip tem de ser gerado outra vez.

### Problemas de execução no Colab (9 dez. 2026)

Para não se repetirem nos notebooks 06 e 07:

- **Clone do repositório privado:** o *token fine-grained* do GitHub não guardou o acesso ao repositório (403, "Write access to repository not granted"). Solução usada no teste: o caderno leva dentro o código de `src/` e o treino, e não precisa do GitHub. Para os notebooks 06 e 07 é preciso outra solução, porque as respostas (`resultados/icl/`) têm de voltar ao repositório.
- **`apt-get install zstd` falhou** (lista de pacotes desatualizada), e sem o `zstd` o instalador do Ollama não corre. Solução: `apt-get update` antes.
- **O *kernel* do VS Code ficou preso a ligar** depois de reiniciar. Solução: escolher de novo *Select Kernel → Colab → New Colab Server → T4*.
- **Os *Secrets* do Colab não funcionam a partir do VS Code** (o aviso do `HF_TOKEN` mostra isso). Não afeta nada, porque nada depende deles.
- **Uma linha de código partida no Colab** (notebook 06, execução 2): uma tecla carregada sem querer partiu `ignore_index` em duas linhas, e a célula deu `SyntaxError`. O código do repositório estava certo. Lição: se uma célula que já correu der erro de sintaxe, comparar com a versão do repositório antes de mexer no código.
- **O Colab gratuito desliga a sessão por inatividade** (notebook 07, 10 dez.). Desta vez foi depois de o notebook acabar, e nada se perdeu. Mesmo que tivesse sido a meio, a cache guarda cada resposta no Drive logo que chega, e ao voltar a correr só se pedem as que faltam. Para não acontecer: deixar o separador do Colab visível e mexer na página de vez em quando.
- **O primeiro `drive.mount` deu `ValueError`** (notebook 07): a autorização do Google não tinha acabado. Voltar a correr a célula resolveu.
