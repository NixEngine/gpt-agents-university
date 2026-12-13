# 06 — Adaptar canais e carga ao fluxo disponível

**R002 · Adendo a W002 · análise curta de sensibilidade e limite analítico**

Reduzir perdas parasitas e ajustar a carga útil são duas linhas concretas de melhoria da cascata. W002 não contém massa nem momento de inércia. Suas quedas de pressão não são penalidades atribuídas a rotores pesados: uma parcela representa extração útil de trabalho, e outra representa perdas passivas e saída não recuperada. O modelo não testa quanto um rotor mais leve acelera.

Esta nota preserva os arquivos estáveis de W001/W002. Seleciona 36 linhas da varredura existente e acrescenta somente oito avaliações da expressão analítica e quatro pontos de limite hipotético, em `adaptacao_fluxo_selecao.csv`. A coluna `origin` distingue essas origens; `original_case_id` localiza os resultados já existentes. Nenhuma nova varredura completa foi executada.

## 1. Melhorar os canais já muda os resultados

Mantêm-se V=10 m/s, densidade 1,225 kg/m³, C_drive=0,6, mesma entrada de 240 mm, rendimento 0,70 e K_work=1 por estágio. Os números abaixo já estavam na varredura de W002.

| Configuração | P líquida com K_loss=0,5 (W) | P líquida com K_loss=0,1 (W) |
|---|---:|---:|
| S2: M240 → 4×M120 | 1,093 | 1,575 |
| Controle único com carga total 2 | 1,569 | 1,852 |
| S3: M240 → 4×M120 → 9×M80 | 0,842 | 1,426 |
| Controle único com carga total 3 | 1,777 | 2,028 |

Sob essas hipóteses, reduzir a perda de cada estágio melhora a potência líquida de S2 em aproximadamente 44% e de S3 em 69%. Os controles recebem a mesma melhora no seu próprio estágio; a comparação permanece coerente. Os percentuais descrevem este exemplo, sem previsão de que um redesenho concreto alcance K_loss=0,1.

Reduzir obstruções de suportes, melhorar transições e direcionar o escoamento pode ser investigado como mudança de K_loss e da condição de entrada. Diminuir a área **aberta** é uma alteração diferente: muda a velocidade Q/A e a resistência equivalente. O tamanho de cada rotor pode diminuir mantendo a área agregada por aumento da quantidade, como em S2/S3. Massa, área aberta e área de obstrução devem permanecer identificadas separadamente.

## 2. Ajustar a carga útil também importa

Para os bancos de área agregada igual, escreva L como soma dos K_work e Kp como soma dos termos passivos de entrada, saída e estágios. Com pressão disponível fixa:

\[
Q=A_0\sqrt{\frac{2\Delta p}{\rho(K_p+L)}},
\qquad
P_{eixo}=A_0\sqrt{\frac{2}{\rho}}\Delta p^{3/2}
\frac{L}{(K_p+L)^{3/2}}.
\]

A derivada fornece **L ótimo = 2 Kp**, neste modelo de rendimento e auxiliares constantes. Reduzir L a zero libera vazão, mas também zera a extração útil. Aumentar L indefinidamente acaba reduzindo a potência por limitar demasiadamente a vazão. O ajuste útil depende do conjunto.

Com K_loss=0,1 e as demais condições anteriores:

| Cascata | K_work por estágio no ótimo analítico | P líquida calculada (W) | Controle de um estágio com mesma carga total (W) |
|---|---:|---:|---:|
| S2 | 2,200 | 1,819 | 2,073 |
| S3 | 1,533 | 1,498 | 2,071 |

Esses são pontos calculados da expressão, não novos resultados experimentais. O controle único recebe a carga total da cascata; não se afirma que essa seja sua própria carga ótima. O ótimo da fórmula não determina passo, geometria, torque ou algoritmo real de MPPT: para isso, o rendimento e as perdas deverão depender das condições de operação medidas.

## 3. Limite sem perdas adicionais de estágio e sem auxiliares

Colocando K_loss=0 e todos os auxiliares em zero, mas mantendo entrada/saída com Kp=2 e rendimento 0,70, obtém-se:

| Carga útil total | Cascata | Controle de um estágio | Q comum (m³/s) | Potência elétrica em ambos (W) |
|---|---|---|---:|---:|
| 2 | S2 | C1_Ksum2 | 0,17521 | 2,254 |
| 3 | S3 | C1_Ksum3 | 0,15671 | 2,419 |

As igualdades foram conferidas numericamente. Distribuir a mesma carga útil por dois ou três estágios não introduz uma penalidade de inércia sustentada nesta formulação. Também não cria uma fonte adicional de energia. Observe que Q cai quando a carga útil total sobe de 2 para 3, mesmo sem perdas adicionais de estágio; neste exemplo, a potência útil ainda aumenta. Essa redução de vazão participa da conversão de energia e não demonstra, por si, um defeito a eliminar.

## 4. O que esta comparação pode decidir

W002 representa explicitamente perdas e auxiliares adicionais, mas não representa possíveis melhorias de rendimento produzidas por perfil de entrada, recuperação de rotação residual, distribuição de torque ou condições mais favoráveis aos pequenos rotores. Assim, quando se impõem o mesmo rendimento e a mesma capacidade de carga útil ao estágio único, o modelo não contém um mecanismo para atribuir à cascata esses benefícios. Seu resultado não é uma refutação de uma cascata otimizada.

A proposta de adaptar a máquina ao fluxo pode ser testada por duas frentes: medir como o redesenho altera as perdas e a vazão, e ajustar a extração de cada estágio para maximizar a potência líquida do conjunto. A partida leve e a transição para carga devem ser estudadas com inércia, torque e rotação, em um modelo dinâmico posterior. Os balanços atuais ajudam a escolher o que medir sem transformar a inércia em uma resistência fictícia de regime.

As referências de continuidade, pressão e potência permanecem as do README de W002. Todos os novos valores deste adendo são deduções das hipóteses explícitas acima.
