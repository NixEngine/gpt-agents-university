# Contrato R037 — escritor único, retentativa limitada e cobertura de evidência

## Escopo

Contrato OFFLINE sintético novo (`R037.write-contract.v1`), sem campanha de processos, syscalls, X9, GPU, sensores ou atuadores. Preserva R035 e R036. Os eventos são alegações fornecidas ao validador: aceitação significa consistência sob as premissas abaixo, não autenticação de origem nem comprovação de ocorrência física. Nenhum código ou comando histórico é executado.

## Envelope fechado

Objeto JSON com exatamente `schema`, `attempt_id`, `payload_hex`, `payload_sha256`, `block_bytes`, `max_write_calls`, `max_retries`, `events`. `attempt_id` é string não vazia, no máximo64 caracteres; `schema` deve ser R037.write-contract.v1. `block_bytes=256`. Payload:1–16 blocos completos de256bytes. Cada bloco inicia com seu índice local em8bytes big-endian; blocos completos devem ser distintos. Gerador de fixtures preenche o restante com SHAKE256 de rótulo+índice; índice embutido distingue os blocos completos, sem alegar unicidade de bytes individuais. SHA256 e bytes declarados precisam coincidir. Inteiros usam type(x) is int: bool não é inteiro válido. max_write_calls1–8; max_retries0–max_write_calls. Lista com no máximo128 eventos, inclusive lista vazia admitida como corte sem execução. Campos extras são rejeitados em todos os níveis. Todos os hexadecimais devem ser strings minúsculas canônicas sem espaços.

## Escrita e estados

Cursor começa em0. `write` contém exatamente kind, call_id, offset, requested, offered_hex, status, returned, errno, accepted_hex. Identidade call_id é única; offset deve ser cursor; requested>0 e offset+requested<=payload_length; offered_hex é exatamente o segmento solicitado. Registros de chamadas são atômicos neste esquema (não representam início sem resultado). Cada write usa uma unidade do orçamento de chamadas.

- status=progress: returned inteiro em1..requested, errno=null; accepted_hex deve ser exatamente o prefixo do buffer oferecido de tamanho returned. Somente aqui cursor avança. requested pode exceder returned.
- status=would_block: returned=null, errno=11, accepted_hex vazio. Cursor permanece. Abre bloqueio lógico pendente identificado por call_id.
- status=terminal: returned=null, errno=32, accepted_hex vazio. Cursor permanece. Fecha a escrita; nenhum write ou retry_permit posterior é aceito. ACK/evidência já relacionada a bytes aceitos ainda pode chegar.

Depois de would_block, write exige `retry_permit` e consome uma retentativa. `retry_permit` contém kind, after_call, basis_ack_id. after_call deve identificar o bloqueio pendente mais recente; basis_ack_id deve ser um ACK direto já validado, recebido depois desse bloqueio e que tenha acrescentado pelo menos1byte de cobertura ainda não confirmada diretamente. Duplicata exata ou outra identidade cobrindo somente bytes já confirmados não autoriza retry. Permissão só pode ser emitida uma vez por bloqueio; orçamento disponível obrigatório. A próxima escrita consome a permissão e mantém o offset. Essa autorização é condição lógica deste contrato: NÃO garante espaço real no canal nem sucesso da próxima chamada. Outro would_block exige outra permissão pertinente.

## Leitura declarada, ACK e cobertura

`read_command` contém kind, read_id, start, count, ack_expected. read_id único; intervalo não vazio inteiramente no prefixo já aceito; ack_expected booleano estrito. É comando declarativo sobre um intervalo identificado, não prova da leitura. Pode sobrepor outro intervalo para confrontar duplicidade de cobertura; este esquema não impõe cursor de leitor de pipe e não é adaptador físico de os.read.

`ack` contém kind, ack_id, attempt_id, read_id, start, count, sha256, data_hex. ACK deve identificar a tentativa corrente, uma leitura declarada que solicitou ack e exatamente o seu intervalo. Hash e bytes devem corresponder exatamente ao segmento do payload aceito. ACKs não podem confirmar bytes apenas pretendidos. ack_id repetido com conteúdo idêntico é aceito idempotentemente; conteúdo divergente com a mesma identidade é rejeitado. Identidades diferentes com intervalos sobrepostos são admitidas, mas a cobertura é a união dos intervalos e não a soma de seus comprimentos.

## Evidência indireta e retrospectiva

`child_exit` contém kind, returncode, protocol. Somente uma saída é admitida; protocol literal `ordered_exact_reads_before_exit.v1`, returncode inteiro (zero ou não). Fecha novas escritas e novos read_command. O literal declara a premissa de que todos os comandos de leitura aceitos antes da saída são concluídos antes de uma saída normal. O validador não autentica essa premissa nem executa o protocolo.

`inferred` contém kind, evidence_id, read_id. Exige leitura declarada anterior e child_exit com returncode0 sob o protocolo acima. O rótulo sozinho não basta. Guarda o intervalo em uma cobertura independente `inferred_under_declared_protocol`. Ausência de ACK não apaga essa inferência. A validade é condicional às premissas registradas, não verdade física certificada.

`retrospective` contém kind, evidence_id, read_id, sha256, data_hex. Exige leitura declarada; confronto exato de comprimento, hash e bytes. Guarda cobertura `retrospective_record`. evidence_id é único entre inferred/retrospective. Esses eventos não aumentam ACKs diretos e não autorizam retry. Cada snapshot de saída do validador é calculado no prefixo exato de eventos; uma evidência posterior não reescreve snapshots anteriores.

## Saída e corte

Resultado JSON inclui accepted, failure, cursor/accepted_prefix_bytes, remaining_unaccepted_bytes, calls, retries_consumed, terminal_write, child_exit, direct_ack_count_unique, direct_ack_duplicates, direct_ack_coverage_bytes, inferred_coverage_bytes, retrospective_coverage_bytes, evidence_status por canal e snapshots de todos os prefixos válidos. Cobertura vazia tem count0 (contagem de registros cobertos); sua avaliação recebe `absent` e valor de evidência null. `physical_consumed_bytes` permanece null: união de intervalos de evidência não mede consumo físico nem volume cumulativo de leituras. Nenhum final obrigatório: prefixo válido pode terminar incompleto; accepted não significa payload completo. CLI exit0 se accepted, exit2 se rejeitado ou entrada inválida.

## Confrontos predefinidos

Seis positivos: parcial/EAGAIN/ACK/permissão/novo progresso; EPIPE após parcial sem retry; ausência de ACK com inferência apoiada em saída e comparação retrospectiva; nenhum registro de consumo; ACK idêntico duplicado sem dupla contagem; sobreposição de ACKs sem dupla contagem.

Negativos: retry sem permissão; retry após EPIPE; cursor incorreto; progresso acima do pedido; ACK de outra tentativa; ACK com intervalo incorreto; ACK com hash incorreto; ACK conflitante sob mesma identidade; bloco aceito deslocado; offered_hex com bloco repetido; orçamento de retry esgotado; inferred sem saída normal; booleano em campo numérico; ACK de bytes não aceitos. Total previsto20casos (6positivos,14negativos).

## Limites e seguimento

Sem concorrência de escritores, reinício, tempo físico, perdas de captura, autenticação, calibração, timestamp/latência ou garantias de liveness. Nenhuma taxa de sucesso inferida da suíte. Não é compatibilidade automática com write_failed terminal de R035 nem tradução completa do bruto R036. Limpeza independente de falha do diário permanece pendente; nenhuma campanha nova a valida nesta rodada. Retomada: confrontar o contrato com captura instrumentada nova e delimitada, incluindo timeout/limpeza sob falha de registro, preservando contraprovas.
