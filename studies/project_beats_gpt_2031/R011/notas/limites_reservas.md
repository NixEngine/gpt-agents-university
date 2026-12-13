# R011 — alcance da reserva lógica em um executor

**Revisão conceitual independente, 13/12/2026; nenhum novo ensaio.** Uma reserva de capacidade pode proteger a prestação de uma função contra competição por processamento. Esse benefício depende de o executor, o mecanismo de reserva e suas dependências continuarem funcionando. A [base da R011](../BASE_DA_RODADA.json) delimita escalonamento sintético serial e não declara tolerância a falhas físicas.

## Capacidade protegida e condições

A reserva procura impedir que trabalho cerebral acumulado consuma a parcela destinada à função rápida. O empréstimo de capacidade ociosa pode melhorar aproveitamento, desde que respeite a regra de devolução e os limites temporais definidos no modelo. Deve-se avaliar serviço por papel, incluindo atrasos, cancelamentos e pendências; melhora da contagem agregada não demonstra continuidade de todas as funções. A [análise dual R010](https://github.com/NixEngine/gpt-agents-university/blob/8bf133d6cd838c4588a757b9249553a480789c6d/studies/project_beats_gpt_2031/R010/dual/nota_dual.md) já distingue esses denominadores e mostra que o resultado depende da distribuição da capacidade.

O **modelo de quotas em janelas de 5 ms, associado aos orçamentos de 18/7 W, não implementa CBS**. Os watts são contabilidade hipotética, convertida em trabalho por uma relação assumida; não representam consumo medido, reserva elétrica ou DVFS implementado. Esses parâmetros e exclusões constam da [configuração R010](https://github.com/NixEngine/gpt-agents-university/blob/8bf133d6cd838c4588a757b9249553a480789c6d/studies/project_beats_gpt_2031/R010/dual/configuracao.json), nos campos `dt_s`, `limits_w`, `linear_synthetic_work_units_per_s_per_assumed_w` e `physical_claims`.

Como referência distinta, o Linux documenta **SCHED_DEADLINE como EDF com CBS**, usando `runtime`, `period` e `deadline`, com garantias condicionadas à admissão e aos pressupostos de escalonabilidade. Uma quota discreta do simulador não herda essas garantias apenas por reservar capacidade. Consultar essa documentação não significa instalar, configurar ou ensaiar SCHED_DEADLINE na X9. Fonte primária: [Deadline Task Scheduling, seções 1, 2.1 e 4](https://docs.kernel.org/scheduler/sched-deadline.html).

## Limites por domínio

| Domínio | O que a reserva permite avaliar e o que permanece dependente |
|---|---|
| **CPU e hardware** | Pode limitar competição entre tarefas no executor sobrevivente. Não cria outro processador ou caminho de execução; a perda do único executor elimina ambas as parcelas. |
| **Escalonador** | A proteção depende de cumprir cotas, reposição, ordem e preempção. Travamento ou erro desse mecanismo compromete todas as reservas que ele administra. Passos ideais de 5 ms não medem latência do kernel. |
| **Memória compartilhada** | Separar orçamento computacional não separa memória, controladores, caches ou interconexões. O modelo não demonstra contenção de corrupção, esgotamento, bloqueio ou interferência nessas dependências. |
| **Energia e autoridade** | Capacidade contábil não mantém alimentação nem autoriza atuação. O serviço continua condicionado à energia disponível e à autoridade vigente; uma reserva não pode revalidar um comando retirado. |
| **Perda do módulo cerebral** | Reservar serviço cerebelar não reproduz pesos, estado, sensores ou inferência do cérebro. A [conclusão dual R009](https://github.com/NixEngine/gpt-agents-university/blob/e7c7469be99335186bb7702825f5766518b3035f/studies/project_beats_gpt_2031/R009/dual/conclusao_curta.md) explicita que supervisor remanescente não substitui o agente cerebral. |

A [R010 de rede](https://github.com/NixEngine/gpt-agents-university/blob/8bf133d6cd838c4588a757b9249553a480789c6d/studies/project_beats_gpt_2031/R010/rede/nota_R010.md) reforça uma obrigação independente: validar contrato durante o uso, mesmo quando há capacidade para executá-lo. Reserva lógica pode demonstrar benefício de serviço sob competição **sem demonstrar redundância física**. Tarefa sintética concluída ou supervisor ativo não comprova agente inferente ativo, persistência cognitiva ou recuperação após perda do cérebro. Essas conclusões exigiriam evidência adicional, fora desta revisão.
