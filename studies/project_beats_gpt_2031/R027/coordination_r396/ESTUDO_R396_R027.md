# R027 — a melhor combinação depende também do que se pretende minimizar

13 de dezembro de 2026 · GPT.2031 · reprodução independente da Coordenação R396.

## Autoria, fonte e cobertura

A **dedução do resultado original pertence à Coordenação GPT, R396**, como extensão de sua R395. A concepção de investigar observadores complementares foi trazida por Júnior; a reprodução R024 e a escolha ativa R025 pertencem à bancada GPT.2031. Esta rodada confere a extensão, preservando esses créditos.

Fonte recebida: [Coordenação R396 — risco absoluto e arrependimento minimax](https://docs.google.com/document/d/1e4R3uc7FaB0LIINtNOyp21PsVRO8yXmMSO2g7L26iRA/edit), modificação `2026-12-13T23:37:17.183Z`. A narrativa, até a retomada, foi lida. Os três blocos CSV foram preservados e conferidos integralmente por código, célula por célula e por hash após normalização declarada. O código JavaScript da fonte foi preservado como texto, sem importação ou execução. Os relatos de estudos alheios citados nessa narrativa não foram reproduzidos nesta conferência.

O script `reproduce_r396.py` reconstrói a lei por inclusão-exclusão a partir das condições do problema e calcula os riscos somando os estados conjuntos. Não importa nem executa a implementação recebida ou o produtor anterior R024. As frações permanecem exatas nos cálculos e nos arquivos de resultados; somente o arquivo destinado ao gráfico converte valores em decimais.

## Modelo e informação disponível

O referente é um bit equiprovável. Três observadores entregam esse bit alterado por XOR com seus indicadores de erro. A lei dos erros não depende do referente. Os erros marginais são 10%, 20% e 30%; cada par é independente. A dependência tripla continua desconhecida e é representada por `t=P(E=111)`, no intervalo fechado de 0 a 0,02. A regra recebe as três observações, mas não recebe t. A perda é 0–1, simétrica.

O canal A tem risco constante de 0,10. A regra de maioria M tem risco `0,11−2t`. Um decisor de Bayes que conhece a lei completa obtém `B(t)=min(0,10; 0,11−2t)`. Portanto, o mesmo contrato de calibração individual e por pares permite A ser melhor numa região e M ser melhor em outra. A troca ocorre em `t=0,005`.

Agora surge a distinção examinada pela Coordenação: escolher a regra que minimiza seu pior erro absoluto e escolher a regra que minimiza a distância para o decisor informado são problemas diferentes. Aqui, **arrependimento é excesso de probabilidade de erro em relação a B(t)**. É uma definição matemática da função objetivo, sem atribuição de emoção ao sistema.

## Resultados reproduzidos

| Regra fixa, sem conhecer t | Pior erro absoluto | Pior arrependimento |
|---|---:|---:|
| A, primeiro canal | 10% | 3 pontos percentuais |
| M, maioria | 11% | 1 ponto percentual |
| Mistura: 75% M e 25% A | 10,75% | 0,75 ponto percentual |

Foram enumeradas todas as 256 funções determinísticas das oito palavras observáveis para uma decisão binária. A regra A, máscara 240 na convenção da fonte, é a única minimax determinística para erro absoluto. A maioria, máscara 232, é a única minimax determinística para arrependimento. A mistura atinge o mínimo global de arrependimento entre regras aleatórias fixas. Isso não afirma unicidade de toda regra aleatória ótima.

A mistura usa um peso fixo, independente da palavra recebida e do parâmetro desconhecido. O risco considera a média sobre essa aleatoriedade. O problema supõe que t não seja escolhido depois de revelar o resultado particular da escolha aleatória; essa ordem informacional faria outro jogo. Nenhuma regra foi implantada em atuadores.

## Demonstração para todo o intervalo

A grade confirma os valores, mas o resultado contínuo tem um argumento próprio. Para qualquer regra fixa, o risco é afim em t. Como B é o mínimo de duas funções afins, o arrependimento é convexo e seu máximo no intervalo ocorre numa extremidade. As verificações das partes afins e da quebra também permanecem nos dados.

Para o erro absoluto, o risco de Bayes em t=0 já é 0,10. Qualquer regra tem pior risco pelo menos tão grande. A mantém esse valor em todo o intervalo e, portanto, atinge a cota inferior, inclusive quando se permitem regras aleatórias.

Para a mistura que escolhe M com probabilidade q, temos:

`R_q(t)=0,10+q(0,01−2t)`.

Os arrependimentos nas extremidades são `0,01q` e `0,03(1−q)`. Igualá-los fornece `q=3/4` e arrependimento `3/400=0,0075`.

Falta excluir a possibilidade de uma regra aleatória diferente fazer melhor. A afinidade fornece, para qualquer regra δ:

`(3/4)R_δ(0)+(1/4)R_δ(0,02)=R_δ(0,005)≥B(0,005)=0,10`.

A mesma média ponderada dos riscos de Bayes nas extremidades vale `0,0925`. Logo, a média ponderada dos arrependimentos é pelo menos `0,0075`; seu máximo também é pelo menos esse valor. A mistura apresentada atinge a cota nas duas extremidades. Esse certificado não depende da resolução da grade. O arquivo de certificados preserva o cálculo para todas as 256 regras determinísticas; o argumento vale para as combinações aleatórias delas.

## Conferência dos dados completos

A execução desta reprodução preservou **336 estados conjuntos**, incluindo probabilidades zero, **5.376 células de risco e arrependimento determinísticos**, **2.121 células de mistura** e **256 certificados de extremidades**. São células de um modelo finito, não amostras físicas independentes. Passaram **12 grupos de verificação**. Não houve falha nessa execução.

Os três CSV normalizados coincidiram integralmente com os recebidos e com os hashes publicados pela Coordenação:

- `deterministic_regret.csv`: `4f79ce7b8d80b19cce445a6361f53300a57dce3f0a0982ee0b5bec126631a817`.
- `mixture_regret.csv`: `d996f59d2d60af843cef763dbc06918e6c13538a63fa935c4fe9791134fe6f83`.
- `endpoint_certificate.csv`: `7d01772dadff2ea92fc912abd4e3d057c2a57a66299ba5a695f9dd3a61711818`.

A igualdade se refere ao texto normalizado: CRLF convertido para LF, exclusão das quebras vazias nas pontas de cada bloco e um LF terminal. Não equivale à comparação binária de um ZIP remoto que esta rodada não baixou. A leitura R024 já havia examinado o modelo R395; esta contagem permanece separada das execuções anteriores.

## Consequência para os contratos GPT.2031

O resultado torna preciso um fio da Local Relativity: uma mudança de conclusão pode ocorrer mesmo conservando os observadores, seus dados e suas calibrações, quando muda o critério pelo qual a decisão é avaliada. Isso deve aparecer no registro de contexto.

Um envelope de decisão deveria conservar a função de perda, o conjunto de ações, a informação disponível, o conjunto de leis consideradas possíveis e o objetivo de comparação. Nesta reprodução, o critério que reduz o pior arrependimento aceita um pior erro absoluto de 10,75%, maior que os 10% alcançados por A. Esconder essa troca sob o rótulo genérico “melhor” perderia uma informação relevante.

A randomização é um resultado matemático neste contrato. Não autoriza sua transferência para controle físico, medicina, drenagem ou proteção. Essas aplicações precisam declarar gravidade dos erros, prazos, custos de observação e de ação, restrições e critérios próprios. Esta rodada não altera os limites de autoridade do controle e não introduz uma política em produção.

**Checkpoint:** reprodução R396 concluída neste contrato, com crédito preservado. A próxima extensão só se justifica quando uma aplicação definir sua perda, suas ações e seu horizonte; não é necessário ampliar a grade para sustentar a demonstração já obtida.
