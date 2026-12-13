# R013 — Processamento, repouso e calor útil

Estudo numérico próprio de uma tarefa periódica que, por hipótese, entrega a mesma saída e qualidade nos três perfis. **Os perfis ECO, BALANCED e FAST não representam chips medidos.** O objetivo é preparar comparações por serviço útil, com latência de despertar e aquecimento incluídos, para posterior calibração na bancada X9.

## Parâmetros e equações

| Perfil hipotético | Ativo (W) | Tarefa (ms) | Ocioso (W) | Repouso (W) | Entrada + saída (ms) | Despertar (ms) | Energia da transição (mJ) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ECO | 8 | 24 | 0,8 | 0,1 | 4 | 3 | 6 |
| BALANCED | 18 | 10 | 1,2 | 0,2 | 3 | 2 | 12 |
| FAST | 45 | 4 | 2,5 | 0,4 | 2 | 1,5 | 25 |

Para período `T`, duração de tarefa `t` e transição total `δ`:

- Acordado: `E = P_ativa·t + P_ociosa·(T−t)`.
- Repouso: `E = P_ativa·t + E_transição + P_repouso·(T−t−δ)`.
- Potência média de processamento: `P_comp = E/T`.
- Demanda de calor: `H = UA·max(5 °C−T_ambiente, 0)`.
- Calor aproveitado: `Q = min(H, β·P_comp)`.
- Aquecedor elétrico: `P_aq = (H−Q)/η`, com `η=1` neste estudo.
- Consumo total: `P_total = 1,5 W + P_comp + P_aq`.

A carga essencial de 1,5 W é contínua e, por hipótese, está fora do volume térmico recuperado. O estudo não credita o seu calor. A transição tem energia total própria, e sua duração é retirada do patamar de repouso. O despertar entra na resposta da tarefa uma vez. Nenhuma antecipação especulativa de despertar é creditada.

A tarefa acordada responde em `t`; após repouso, em `t + despertar`. É necessário caber no período e respeitar o prazo. O campo `service_feasible` nos dados significa **viabilidade temporal**, sem validar refrigeração, autoridade, qualidade ou mecânica. Casos atrasados não recebem crédito de energia por serviço válido nem duração de serviço.

## Varredura preservada

Foram calculados 1.296 casos, em 216 grupos de condições: seis períodos (10, 20, 50, 100, 500 e 2.000 ms), dois prazos relativos (25% e 100% do período), três temperaturas (−50, −20 e 20 °C), duas condutâncias térmicas (0,05 e 0,2 W/K), três frações de recuperação (0, 0,7 e 1), três perfis e duas políticas.

São 954 candidatos temporalmente viáveis e 342 inviáveis; 18 grupos não têm opção viável. Todos permanecem nos CSVs. A revisão independente em Decimal reconstruiu as 1.296 linhas, os 216 grupos e os três limiares; 29.177 comparações de campos não encontraram divergências. Existem 27 grupos com empate exato, sem superioridade entre os perfis empatados.

## Exemplo com a mesma tarefa

Para 10 tarefas/s, prazo de 25 ms, `UA=0,2 W/K` e recuperação de 70%:

- ECO acordado responde em 24 ms. Em repouso responde em 27 ms e perde o prazo, embora consuma menos.
- BALANCED reduz processamento de 2,88 para 2,094 W ao repousar: 27,29% nesta parcela.
- A 20 °C, o consumo total BALANCED passa de 4,38 para 3,594 W: redução de 17,95%.
- A −20 °C, o aquecedor sobe de 2,984 para 3,5342 W quando o processamento repousa. O total passa de 7,364 para 7,1282 W: redução de apenas 3,20%.

O ganho de processamento não deve ser contado novamente como ganho térmico. Calor recuperado substitui parte do aquecimento necessário; não é nova energia elétrica. Sob aquecimento ativo, eficiência unitária e recuperação integral, uma redução do processamento pode ser exatamente compensada pelo aquecedor.

A figura `energia_servico.svg` mostra os seis candidatos, incluindo o candidato que perde o prazo. Ela não seleciona comercialmente um processador.

## Limites e reprodução

Modelo estacionário médio: não inclui capacitância térmica, partida a frio, capacidade de resfriamento, descarga real da bateria, motores, geração eólica, LLM, transferências entre packs ou custos de aprendizagem. A reserva de 87,704 Wh é a hipótese herdada da R009. O quociente Wh/W é duração condicional, sem validação da roupagem.

Em ambiente Python 3, executar `python estudo_energia.py` e depois `python revisao_independente.py` no diretório deste arquivo. A figura é reproduzida por `python gerar_figura.py`, que requer Matplotlib e lê os resultados salvos. O protótipo C++ tem instruções próprias no diretório `prototipo/`.

A documentação oficial de [CPUIdle do Linux](https://docs.kernel.org/admin-guide/pm/cpuidle.html) distingue residência mínima e latência de saída. Essa distinção fundamenta as restrições temporais; os números acima são hipóteses locais. O repouso de um processo não implica repouso de todos os núcleos ou de todo o pacote de um processador compartilhado.
