# W002 — Referência de cascata sob pressão prescrita

Entrada geométrica de240mm; rho1,225kg/m³; Cdrive0,6; Kentrada=Ksaída=1; Kworkbase1; Kperda0,5 por estágio; rendimento0,70. Todos valores são hipóteses. Potência elétrica potencial sem os tetos ou critérios de operação de W001.

| Configuração | Sequência | Q a10m/s (m³/s) | P líquida6m/s (W) | 10m/s (W) | 15m/s (W) |
|---|---|---:|---:|---:|---:|
| S1 | 1xM240 | 0.18731 | -0.023 | 1.057 | 4.326 |
| S2 | 1xM240 -> 4xM120 | 0.15671 | -0.172 | 1.093 | 4.922 |
| S3 | 1xM240 -> 4xM120 -> 9xM80 | 0.13745 | -0.438 | 0.842 | 4.718 |
| S3_estreita | 1xM240 -> 1xM120 -> 1xM80 | 0.02871 | -0.295 | 0.086 | 1.239 |
| C1_Ksum2 | 1xM240 | 0.16519 | 0.088 | 1.569 | 6.054 |
| C1_Ksum3 | 1xM240 | 0.14942 | 0.133 | 1.777 | 6.756 |

C1_Ksum2 e C1_Ksum3 mantêm um único estágio e aumentam seu carregamento útil para a soma dos dois/três estágios. São controles matemáticos, não rotores já dimensionados. Sua inclusão distingue o efeito de mais carregamento do efeito de mais estágios.

As vazões dependem da condição de pressão assumida. Não são previsões da captação externa. O desempenho físico de estágios, manifolds e controle precisa de caracterização. Os resultados de W002 não são diretamente comparáveis aos de W001, que usa outra fronteira e outro modelo.
