# Registo da Meta 3: testes, resultados e achados

Diário de tudo o que se corre na Meta 3, por ordem. Cada entrada diz **o quê**, **porquê**, **como**, **o que saiu**, **o que se aprendeu** e **o que mudou** por causa disso. É a memória do projeto para o relatório final e para a defesa.

- As decisões formais ficam em [decisoes.md](decisoes.md) (D15 em diante). Este registo é a evidência que as justifica.
- Os dados brutos das entradas ficam em [registo_meta3/](registo_meta3/).
- Atualiza-se **sempre que se corre alguma coisa**, mesmo que corra mal.

## Achados até agora (resumo vivo)

Lista acumulada do que se aprendeu, para o relatório (análise de erros, desafios) e para a defesa. Cada achado aponta para a entrada de onde vem.

1. **Os LLM tratam tudo o que está no turno do utilizador como texto a avaliar.** O "Vamos pensar passo a passo." da C2, posto a seguir à pergunta, foi usado como indício de quem a escreveu: o Gemma via-o como sinal de LLM, o AMALIA como sinal de humano. Pôr a pergunta entre « » não chegou. Só se resolveu passando o pedido para o turno de sistema (R2–R4). É um exemplo concreto da sensibilidade dos LLM à forma do *prompt*.
2. **Os dois LLM cumprem o formato da resposta.** 0 inválidas em todas as configurações e execuções (R2–R4), também na C2, que tem de terminar com `Resposta: HUM|LLM`.
3. **O AMALIA na C2 tende a responder sempre HUM.** Na execução 3, pelo menos 17 das 20 respostas dizem HUM (as outras 3 aparecem cortadas na tabela), com justificações genéricas ("clara, concisa e bem estruturada… típico de um utilizador humano"). A confirmar com as 340 perguntas no notebook 06 (R4).
4. **O Gemma raciocina por passos e demora mais.** Depois da correção, a C2 do Gemma escreve "Passo 1… Passo 2…" e passou de cerca de 5 s para 12 s por resposta (R4).
5. **Pedir várias respostas ao mesmo tempo não acelera** numa T4: com 4 pedidos em simultâneo o tempo por resposta ficou igual ou pior (R2).
6. **O tempo não é problema.** O plano completo leva cerca de 45 min com o AMALIA e 2,5 h com o Gemma (R4), por isso o k fica em {4, 8, 16}.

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

### Problemas de execução no Colab (9 dez. 2026)

Para não se repetirem nos notebooks 06 e 07:

- **Clone do repositório privado:** o *token fine-grained* do GitHub não guardou o acesso ao repositório (403, "Write access to repository not granted"). Solução usada no teste: o caderno leva dentro o código de `src/` e o treino, e não precisa do GitHub. Para os notebooks 06 e 07 é preciso outra solução, porque as respostas (`resultados/icl/`) têm de voltar ao repositório.
- **`apt-get install zstd` falhou** (lista de pacotes desatualizada), e sem o `zstd` o instalador do Ollama não corre. Solução: `apt-get update` antes.
- **O *kernel* do VS Code ficou preso a ligar** depois de reiniciar. Solução: escolher de novo *Select Kernel → Colab → New Colab Server → T4*.
- **Os *Secrets* do Colab não funcionam a partir do VS Code** (o aviso do `HF_TOKEN` mostra isso). Não afeta nada, porque nada depende deles.
