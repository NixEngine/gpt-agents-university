# R024 — observação e carga do instrumento

13/12/2026. Requisitos anteriores à implementação. Motivação histórica: Tesla R005, PDF 73–74 da edição de 1978; a leitura local desta rodada trata da inferência de capacitância e da alteração causada por uma esfera de medição. Os parâmetros abaixo são novos e ilustrativos, não estimados do aparelho histórico.

## Perguntas

Que mudança ocorre ao acrescentar capacitância e condutância ao sistema observado? Que parte pode ser compensada por ressintonia? A resposta depende do que a fonte conserva?

1. Modelo linear concentrado de RLC paralelo: L=10 mH, C0=1 nF, R0=100 kΩ; fonte ideal de corrente senoidal de 1 µA RMS. Usar Cp={0,10 pF,100 pF,1 nF} e Rp={infinito,1 MΩ,100 kΩ} em paralelo. Não simular descargas, acoplamento distribuído, saturação, streamers, ionização ou a alimentação real de Tesla.
2. Calcular H(ω)=1/[G+j(ωC−1/(ωL))], com C=C0+Cp e G=1/R0+1/Rp. Comparar frequência fixa original com ressintonia na nova frequência de susceptância zero. Calcular potência ativa total e repartir entre R0 e Rp.
3. Conferir balanço de potência usando fonte e resistores, susceptância nula na ressintonia, tensão e frequência de referência sem instrumento, monotonicidade sob condições declaradas e distinção da condição sem carregamento resistivo.
4. Comparar separadamente relações V/V0 sob energia armazenada fixa e sob carga elétrica fixa. Essas condições não são automaticamente mantidas pelo gerador de corrente e não descrevem conectar instantaneamente um capacitor sem modelo de chaveamento.
5. Preservar todos os 12 casos de impedância e 4 casos estáticos, inclusive zeros. Requisitos, código, resultados e limitações devem permitir reexecução. As verificações são internas ao modelo; revisão independente será registrada separadamente.

Não concluir que todos os observadores perturbam igualmente, nem que esses números reproduzem qualquer medição histórica. Nenhuma montagem ou atuação física.
