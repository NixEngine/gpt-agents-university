# R033 — dicionário dos registros

## Envelope JSONL

| Campo | Significado |
|---|---|
| `seq` | Sequência zero-based dos eventos do observador |
| `kind` | Tipo de evento descrito abaixo |
| `attempt_id` | P01…P12; null somente na configuração |
| `recorded_time` | Stamp do observador ao construir o registro; não é conclusão do fsync |
| `data` | Dados próprios do evento |
| `prev_hash`, `hash` | Cadeia SHA-256 de JSON canônico; integridade interna, sem assinatura |

Um stamp tem `ns` inteiro, `clock_id` e `epoch_id`. Domínios diferentes não são subtraídos. O rótulo run_id do driver é um nome do ensaio; não é identidade global nem calibração. Uma reprodução tem nova época, outro arquivo/commitment e diretório próprio.

## Tipos de evento

| Tipo | Conteúdo |
|---|---|
| `config` | Versões, precommit, plano, oráculo, domínio e fontes |
| `started` | Pedido, deadline, horizonte, referência do registro e seletor, persistidos antes da ação |
| `process_started` | PID e comando observados depois de Popen |
| `request_written` | Bytes completos escritos no stdin e instante observado depois da escrita |
| `stdout_chunk`, `stderr_chunk` | Bytes exatos, offset, hash e instante após os.read |
| `received` | Stdout completo ao EOF, incluindo vazio/malformado; validade rederivada dos bytes |
| `process_exited` | Código retornado pelo processo, após poll |
| `cancelled` | Pedido explícito de cancelamento do fixture |
| `termination_requested` | terminate/kill, motivo e instante observado; não se apaga se posterior ao horizonte |
| `producer_error` | Retorno não zero do filho na fronteira exercitada |
| `decision` | Prefixo, corte no prazo, instante de uso e snapshot admitido |
| `horizon` | Revisão no corte fixo, sem alterar decisão anterior |

`raw_base64`, `raw_bytes` e `raw_sha256` identificam a representação integral de cada entrada/saída. O received deve corresponder exatamente à concatenação dos chunks stdout anteriores.

## Registro do modelo, sinal e referência

`record_reference.scope=immutable_simulation_record`. `state` é o predicado pré-comprometido sobre `min_open_begin_geometry`; null em P06 é supressão deliberada da declaração, embora o registro permita calcular o predicado. `model_event_time` conserva índice k e limites simulados do passo. A geometria se refere ao início; `outlet_increment_kg` é massa transferida no intervalo de atualização. `record` preserva os 16 campos originais como strings, e o pacote inclui os bytes completos da linha original.

`packet_creation_claim` é uma alegação do filho em domínio/época próprios, conhecida somente depois da observação do stdout. Nenhuma transformação para o domínio pai foi aplicada.

## Tabela TODAS_TENTATIVAS.csv

Campos `*_observer_ns` e `receipt_recorded_known_ns` estão no domínio do pai. `request_to_complete_stdout_ns` é a diferença entre pedido e EOF observado no mesmo domínio, inclusive quando o stdout está vazio. `model_step_*_s` são segundos simulados; não são convertidos para nanossegundos do host.

`valid_payload_observed` descreve a validação do pacote; `valid_payload_known_by_deadline` exige recepção e registro até o prazo inclusivo. `valid_payload_seen_by_horizon` conta registros conhecidos até o corte posterior. Esses campos não equivalem a uma observação física fresca.

`signal_consumed_kg_per_step` conserva zero quando um registro válido pontual contém zero. Campo vazio indica que nenhum sinal foi admitido; não significa zero. `stdout_bytes` e `stderr_bytes` podem ser zero porque um stream observado fechou vazio. `process_returncode` é o valor retornado pelo processo; nesta execução, −15 acompanha terminação solicitada e7 é o erro controlado.

`physical_current_state` permanece unknown na tabela/null nos snapshots; `fresh_physical_observation` permanece not_demonstrated. `child_to_observer_calibration` e `model_to_observer_calibration` permanecem false.
