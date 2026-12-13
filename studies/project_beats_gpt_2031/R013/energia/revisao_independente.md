# R013 — Revisão independente do cálculo de energia

## Conclusão e escopo

**Os 1.296 casos salvos concordam com a reconstrução independente em Decimal.** A revisão não encontrou dupla contagem do tempo de transição, recuperação de calor acima da demanda ou crédito de serviço para candidatos que não atendem ao prazo. Também conferiu os 216 grupos de seleção e os três limiares analíticos de repouso.

O escopo do resultado é **viabilidade temporal**, acompanhada de uma contabilidade estacionária e hipotética de energia. O campo `service_feasible` significa exclusivamente que tarefa, transições e repouso cabem no período e que a resposta atende ao prazo. Não demonstra viabilidade da refrigeração, da partida a frio, da bateria, da qualidade do modelo ou do sistema físico completo.

## Método executado

O auditor leu integralmente `estudo_energia.py` e `configuracao.json`, e processou todas as linhas de `todos_casos.csv`, `melhores_por_servico.csv` e `limiares_repouso.csv`. O programa do estudo **não foi importado nem executado**. Seus parâmetros literais foram comparados com a configuração salva por análise da árvore sintática, sem execução. O auditor próprio leu os arquivos salvos e reconstruiu os valores com 50 dígitos de precisão decimal.

Foram avaliados 29.177 predicados e comparações de campos. Esse número conta verificações de auditoria; não representa ensaios físicos ou experimentos adicionais. Os seis arquivos de entrada mantiveram SHA-256 idênticos antes e depois. O JSON da revisão registra hashes, limites numéricos, contagens, diferenças e ausência de falhas. O CSV da revisão contém uma linha de reconstrução para cada um dos 1.296 casos, inclusive os inviáveis.

As decisões booleanas foram reconstruídas por comparação decimal exata, sem tolerância. Apenas a comparação com números serializados pelo programa original em ponto flutuante usou tolerância absoluta de `1e-11` mais relativa de `1e-12`. A maior diferença observada foi aproximadamente `9,95 × 10⁻¹⁵ h`, no quociente de duração; para potência total, `2 × 10⁻¹⁵ W`. São diferenças de representação numérica, não medições de precisão física.

## Partição do tempo e da energia

Sejam `T` o período, `t` o tempo da tarefa, `δ` a duração total de entrada e saída do repouso e `w` a latência de despertar. Na política de repouso, o patamar efetivamente dormindo é `T − t − δ`; a resposta da tarefa é `w + t`. Nos três perfis, `0 ≤ w ≤ δ`, coerente com despertar contido na transição total.

A energia do ciclo foi reconstruída por três parcelas disjuntas:

`E_ciclo = P_ativa · t + E_transição + P_repouso · (T − t − δ)`.

O despertar não recebe uma segunda cobrança de energia: já pertence à energia total da transição. Sua latência entra uma única vez no prazo de resposta. Na política acordada, tanto `δ` quanto energia de transição e latência de despertar são zero, e o intervalo `T − t` recebe a potência ociosa.

Quando o ciclo não cabe, as potências médias e energias calculadas para um ciclo periódico ficam vazias. Quando o ciclo cabe mas a resposta perde o prazo, o arquivo mantém a energia consumida, porém deixa vazios tanto `J_per_completed_on_time_service` quanto `conditional_service_h`. Assim, consumo continua observável e a execução atrasada não é contada como serviço válido.

| Classificação reconstruída | Casos |
|---|---:|
| Ciclo não cabe e prazo perdido | 180 |
| Ciclo cabe e prazo perdido | 162 |
| Ciclo cabe e prazo atendido | 954 |
| Total preservado | 1.296 |

Dos 216 grupos de condições, 18 não têm candidato temporalmente viável. Os demais selecionam um mínimo exato de potência total entre os candidatos viáveis. Existem **27 grupos com empate exato**: o perfil selecionado nesses grupos é um dos mínimos; essa seleção não prova superioridade em energia sobre os demais empatados.

## Aquecedor e calor aproveitado

A demanda é `H = UA · max(T_alvo − T_ambiente, 0)`. O calor aproveitado é limitado simultaneamente pela demanda e pela fração recuperável da potência de processamento: `Q = min(H, β · P_processamento)`. O consumo do aquecedor é `(H − Q) / η`, e a potência elétrica total soma processamento, aquecedor e carga essencial contínua.

O balanço `Q + η · P_aquecedor = H` foi conferido em todos os ciclos que cabem no período. Não há crédito para calor excedente. A energia por serviço válido é `P_total · T`, em joules; a duração condicional é `reserva_Wh / P_total`, em horas. O cálculo pressupõe uma tarefa por período, qualidade idêntica da saída entre os perfis e os valores de reserva fornecidos; não verifica essas premissas.

## Limiar de repouso

Definindo o intervalo disponível sem tarefa como `g = T − t`, a diferença entre a energia em repouso e acordada é:

`E_repouso − E_acordado = E_transição − P_repouso · δ − (P_ociosa − P_repouso) · g`.

O empate ocorre em `g* = (E_transição − P_repouso · δ) / (P_ociosa − P_repouso)`.

| Perfil hipotético | Intervalo de empate `g*` (ms) | Período de empate `t + g*` (ms) | Período mínimo para caber (ms) | Prazo mínimo com despertar (ms) |
|---|---:|---:|---:|---:|
| ECO | 8 | 32 | 28 | 27 |
| BALANCED | 11,4 | 21,4 | 13 | 12 |
| FAST | 11,5238095… | 15,5238095… | 6 | 5,5 |

Esses limiares pertencem à energia do processamento. O ganho estrito no consumo elétrico do conjunto pode desaparecer quando o aquecedor precisa repor exatamente o calor que o processamento deixou de fornecer. Por exemplo, sob recuperação integral, eficiência unitária e demanda térmica suficiente, processamento mais aquecedor podem somar a mesma potência antes e depois da redução da atividade. Essa observação decorre das próprias equações, sem simulação adicional.

## Limites preservados

As hipóteses não incluem capacidade térmica, partida a frio, limite de refrigeração, temperatura espacial dos componentes, curva de descarga, dinâmica do BMS, motores, esforço de marcha, sensores reais ou qualidade de inferência. Não há novo ensaio X9. A comparação de perfis não identifica um chip comercial nem mede seus modos de repouso.

Nenhuma verificação desta revisão autoriza uma transição de `ISOLATED` ou `SHUTDOWN` para trabalho ativo. Autoridade de execução e viabilidade física continuam sendo condições externas. Os quocientes de horas são resultados condicionais do cálculo, não autonomia validada da roupagem.

## Arquivos da revisão

- `revisao_independente.py`: auditor próprio, sem importação do modelo.
- `revisao_independente.json`: evidência estruturada, contagens e hashes.
- `revisao_casos_decimal.csv`: reconstrução de todos os casos.
- Este documento: conclusão, derivação e limites.
