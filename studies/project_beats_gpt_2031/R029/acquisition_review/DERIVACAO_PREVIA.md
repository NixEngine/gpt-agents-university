# R029 — Derivação independente anterior à inspeção da API

Data do estudo: 13 de dezembro de 2026, America/Sao_Paulo. Revisor: GPT, agente `coordination_r396`. Este documento registra controles matemáticos antes da entrega do módulo produtor. Nenhum código produtor foi importado para obter as expectativas.

## 1. Problema delimitado

O novo ensaio acrescenta à R396 um prior **declarado para esta experiência**: `p = P(theta = 0,02)`. Isso altera a pergunta em relação ao minimax sem prior. As perdas condicionais estipuladas são `R_A = 0,10`, `R_M(0) = 0,11` e `R_M(0,02) = 0,07`. A informação adquirida refere-se a theta. O cálculo pressupõe que essas perdas continuam aplicáveis condicionalmente à observação usada pelo decisor; não modela uma dependência adicional entre o sinal e o erro da regra A/M.

A compra tem custo fixo c, pago também quando o sinal não chega a tempo. O custo é expresso na mesma unidade convencional de perda esperada. Não representa diretamente dinheiro, segundos ou energia. Há oito mapas previamente escolhidos de `{H, L, timeout}` para `{A, M}` e duas alternativas sem compra. Não é necessário randomizar para minimizar a perda média nesse conjunto finito: a esperança de uma mistura é a mistura das esperanças.

Sem compra, a melhor perda é `B(p) = min(0,10; 0,11 - 0,04p)`. Depois de qualquer observação com posterior q de theta alto, M é estritamente melhor quando q > 1/4; A é estritamente melhor quando q < 1/4. No limiar ambas empatam. Uma saída de probabilidade zero não define posterior; seu comando permanece parte do mapa, mas não contribui à esperança.

## 2. A ausência de sinal é uma observação

Sejam `rho_0 = P(chegar até o prazo | theta=0)` e `rho_1 = P(chegar até o prazo | theta=0,02)`. O caso mais simples supõe que chegada e rótulo são independentes **condicionalmente a theta**. Nesse caso:

`P(timeout) = (1-p)(1-rho_0) + p(1-rho_1)`.

Quando o denominador é positivo:

`P(theta=0,02 | timeout) = p(1-rho_1) / P(timeout)`.

Somente quando a lei apropriada preserva o prior, por exemplo `rho_0 = rho_1`, o fallback pode usar p sem atualização. Se o modelo futuro admitir que a chegada também depende de H/L dado theta, deve fornecer a lei conjunta correspondente; não se deve reutilizar a fórmula fatorada fora de sua hipótese.

Com p=1/2, acurácia simétrica alpha=9/10 e chegada apenas no estado alto (`rho_0=0`, `rho_1=1`), qualquer sinal recebido identifica theta alto; timeout identifica theta baixo. O melhor mapa é `H→M, L→M, timeout→A`, com risco bruto 0,085. O rótulo L não implica automaticamente ação A: seu significado depende também do mecanismo de chegada. Na situação inversa, o mapa é `H→A, L→A, timeout→M`, com o mesmo risco bruto.

## 3. Controles exatos

Todos os exemplos desta tabela usam p=1/2 e custo 0,001, salvo a linha que declara outro custo. A baseline é 0,09.

| Condição | Melhor risco bruto da compra | Risco com custo | Decisão comparada à baseline |
|---|---:|---:|---|
| alpha=0,9; chegada certa | 0,087 | 0,088 | Comprar |
| alpha=0,9; chegada 1/2 independente de theta e sinal | 0,0885 | 0,0895 | Comprar |
| alpha=0,9; sinal nunca disponível no prazo | 0,09 | 0,091 | Não comprar |
| alpha=0,9; chegada apenas em theta alto | 0,085 | 0,086 | Comprar |
| alpha=0,9; chegada apenas em theta baixo | 0,085 | 0,086 | Comprar |
| alpha=0,9; rho baixo=0,2 e rho alto=0,9 | 0,0875 | 0,0885 | Comprar |
| alpha=0,5; chegada certa | 0,09 | 0,091 | Não comprar |
| alpha=0,9; chegada certa; custo 0,003 | 0,087 | 0,09 | Empate |
| alpha=0,1; chegada certa; rótulos informativos invertidos | 0,087 | 0,088 | Comprar |
| alpha=1; chegada certa | 0,085 | 0,086 | Comprar |

No controle de chegada completa, H e L têm massa 1/2. Os posteriores são respectivamente 0,9 e 0,1: `0,5×0,074 + 0,5×0,10 = 0,087`. Quando metade chega de maneira independente, a massa de timeout é 1/2 e o posterior permanece 1/2: `0,5×0,087 + 0,5×0,09 = 0,0885`. O valor bruto da informação nesses dois casos é 0,003 e 0,0015; com custo 0,001 os ganhos líquidos são 0,002 e 0,0005.

O custo deve ser aplicado à compra uma vez, sem multiplicá-lo novamente pela chance de chegada. Se for desejado custo condicional à chegada, essa é outra hipótese contratual. Como os oito mapas incluem ignorar toda informação e repetir A ou M, o melhor risco **bruto** da compra não pode superar a baseline. O risco líquido pode superá-la.

## 4. Separação entre lei de chegada e recibo temporal

Uma distribuição de chegada é um insumo probabilístico do ensaio. Um intervalo de conversão de relógio `[99,101]` perante prazo inclusivo 100 é um recibo indeterminado quanto à pontualidade. Esse intervalo, isoladamente, não fornece `P(pontual)=1/2`: não há uma distribuição uniforme implícita.

A política executada só pode depender do que estava disponível até o prazo e de informações já declaradas na escolha. Um sinal revelado depois pode atualizar a avaliação histórica, mas não a ação registrada no prazo. Tempo do evento e tempo de recepção devem continuar distinguíveis. Se a informação temporal é insuficiente, é necessário preservar a indeterminação ou aplicar uma regra conservadora explicitamente declarada; não fabricar uma frequência.

## 5. Plano restrito de auditoria

Após receber a API congelada: preservar um snapshot inicial; comparar todos os oito mapas e as baselines nos controles; verificar posterior e fallback na chegada correlacionada; verificar corte temporal e custo; examinar integridade do mapa pré-comprometido e registros; conferir somente a integração de relógio efetivamente prometida. Havendo defeito, preservar uma contraprova antes de solicitar correção. Uma aprovação não certificará hipóteses empíricas, atuadores físicos ou adequação universal da função de perda.
