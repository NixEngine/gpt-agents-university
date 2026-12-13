# Esquema dos registros R011

Chave de cenário: `policy`, `load_multiplier`. Os identificadores de tarefa são estáveis entre políticas e cargas; a carga multiplica trabalho, sem alterar chegada, prazo ou papel. Unidades de trabalho são abstratas.

## Tarefas — `tarefas_completas.csv`

`id`, `mode`, `role`, `release_s`, `deadline_s`, `work_units`, `remaining`, `status`, `start_s`, `end_s`, `late`, `cancel_s`, `cancel_reason`, `latency_s`, `completed_work_units`, `deadline_due_at_close`, `already_late_at_close`, `deadline_missed`.

`status` final é `complete`, `cancelled_mode_change` ou `pending_end`. `end_s` de uma cancelada é o instante de interrupção, não de conclusão. `completed_work_units` descreve trabalho atendido inclusive em tarefas parcialmente executadas; não implica conclusão. `late` identifica conclusão atrasada, enquanto `deadline_missed` inclui canceladas e pendentes. `cancel_reason` registra os modos de origem/destino. Valores ausentes são campos vazios no CSV.

## Segmentos — `segmentos_completos.csv`

Cada linha registra um intervalo de serviço efetivamente consumido na simulação:

| Campo | Significado |
|---|---|
| `tick_id` | Índice do tick de 5 ms |
| `resource_id` | `single`, `brain_lane` ou `cerebellum_lane` |
| `service_class` | `shared_edf`, `split_lane`, `reserved_fast`, `reserved_brain` ou `borrow_idle` |
| `role`, `job_id` | Dono e identidade da tarefa atendida |
| `start_s`, `end_s` | Instantes no eixo temporal virtual comum |
| `service_units` | Trabalho atendido no segmento |
| `capacity_rate_units_s` | 500 no executor único; 360/140 nas pistas separadas |
| `quota_donor_role` | Dono da quota cedida, apenas em `borrow_idle` |

Para cada linha, `service_units = (end_s − start_s) × capacity_rate_units_s`, com tolerância de ponto flutuante. Não pode haver sobreposição no mesmo recurso. No split, recursos distintos podem executar simultaneamente. No reservado, todos os segmentos pertencem a `single` e ocupam um único eixo serial. Nenhuma tarefa pode começar antes de sua chegada ou receber trabalho depois de cancelada.

## Ticks — `passos_completos.csv`

Cada linha preserva capacidade disponível/consumida/ociosa, potência assumida, energia integrada, backlog por papel antes e depois, e flags funcionais do modo. Para a política reservada há quotas próprias, serviço próprio, saldo, backlog antes da cessão, unidades cedidas em cada sentido, início da fase de cessão e fim do período ocupado.

A capacidade total é 2,5 unidades/tick. `brain_quota_units=1.8` e `fast_quota_units=0.7`. `brain_borrowed_from_fast_units` exige saldo de quota rápida e ausência de backlog rápido no instante da cessão; o caso oposto é simétrico. `credit_carried_to_next_tick` é zero. As chegadas deste ensaio são alinhadas ao tick: nenhum job novo surge dentro das etapas de quota/cessão.

As quotas não pertencem a dois recursos físicos na política nova. Para auditar a sequência, reconstruir o trabalho dos jobs por seus segmentos, ordenando por instante e recurso, e não confiar apenas nos resumos de quota do simulador.

## Resumos e tempos

Os resumos por cenário/modo/papel registram separadamente conclusão no prazo, conclusão atrasada, cancelamento e pendência. Também distinguem prazo já devido no fechamento de prazo estritamente ultrapassado, evitando ocultar a interrupção no instante exato do deadline.

`tempos_executor.csv` mede CPU e relógio do laço Python e do registro de segmentos. Não mede a duração dos segmentos em hardware, energia de processador ou latência de inferência. `compute_assumed_wh` integra 25 W hipotéticos e não representa uma leitura elétrica.
