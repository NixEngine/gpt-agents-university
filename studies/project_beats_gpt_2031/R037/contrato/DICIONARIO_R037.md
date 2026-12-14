# Dicionário de resultados R037

`accepted` julga a consistência do documento inteiro sob o contrato. Não indica envio completo, execução física, autenticidade ou disponibilidade de retry. `failure` contém código, índice zero-based do evento e mensagem; uma falha de envelope não tem índice de evento.

`accepted_events` conta apenas eventos integralmente admitidos. Cada evento é aplicado a uma cópia do estado; em rejeição, a cópia é descartada. `snapshots[0]` é o estado inicial e cada posição seguinte representa mais um evento válido. `final` é o último snapshot válido, ou `null` se o envelope foi rejeitado antes de criar o estado.

| Campo de estado | Significado |
|---|---|
| accepted_prefix_bytes | Cursor do único escritor, avançado somente pelos resultados progress válidos |
| remaining_unaccepted_bytes | Comprimento pretendido menos cursor; não mede perdas ou consumo |
| calls | Quantidade de eventos write válidos, incluindo EAGAIN e EPIPE |
| retries_consumed | Escritas admitidas depois de uma permissão para bloqueio pendente |
| terminal_write | Presença de resultado EPIPE admitido |
| would_block_call | Identidade do bloqueio pendente, ou null |
| retry_permit_outstanding | Permissão registrada ainda não consumida; não garante próxima chamada admissível |
| child_exit | Saída declarada e protocolo, ou null |
| direct_ack_count_unique | Número de identidades distintas de ACK admitidas |
| direct_ack_duplicates | Repetições idênticas de uma identidade já admitida |
| direct_ack_coverage_bytes | Cardinalidade da união de posições cobertas pelos ACKs diretos |
| inferred_coverage_bytes | União de posições sustentadas por inferências condicionadas às premissas registradas |
| retrospective_coverage_bytes | União de posições de registros retrospectivos cujos bytes conferiram |
| physical_consumed_bytes | Sempre null; a versão não mede consumo físico |

`evidence_status` preserva três canais: direct_ack, inferred_under_declared_protocol e retrospective_record. Cada um tem `coverage_count` inteiro; `status=absent` e `covered_bytes=null` quando não há posições cobertas. Uma contagem zero de registros não é uma medição de consumo zero.

Todas as posições e contagens de dados usam bytes. Não há duração ou relógio de modelo nos eventos. Os horários UTC nos registros de execução apenas documentam quando os programas da suíte foram executados. Não estabelecem latência de transporte ou ordem física dos eventos sintéticos.
