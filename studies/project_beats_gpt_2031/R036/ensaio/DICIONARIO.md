# Campos e cortes de conhecimento — R036

## Arquivos e unidades

Todos os comprimentos e offsets são números inteiros de bytes. Tempos `*_ns` são inteiros de nanossegundos do relógio monotônico declarado deste host. O run ID identifica a sessão lógica e não calibra nem autentica relógios. Não existe tempo de modelo neste ensaio.

`intended.bin` contém o payload completo previamente definido. `*.requested.bin` contém exatamente o buffer oferecido à chamada correspondente, a partir de `offset`; `*.accepted.bin` contém seu prefixo do tamanho retornado positivamente. Um arquivo solicitado pode repetir bytes ainda não aceitos por uma chamada que lançou EAGAIN; isso não significa retransmissão de bytes previamente confirmados.

`consumed.bin` é escrito pelo filho a partir dos buffers retornados por os.read. `reads/read_*.bin` preserva cada buffer individual e `child.jsonl` descreve a operação. Esses arquivos dão evidência separada da soma de os.write; não são um instrumento externo autenticado. `stdout.bin` transporta ACKs JSONL, e não os bytes do payload.

## Diário

Cada evento possui `schema`, `seq`, `kind`, `case_id`, `run_id`, `component`, `clock_id`, `epoch`, `recorded_monotonic_ns`, `data`, `prev_sha256` e `sha256`. A cadeia usa JSON canônico UTF-8, ordenado por chave, sem espaços adicionais, excluindo o próprio `sha256` no cálculo. A sequência é local a cada arquivo. Cadeias não se estendem entre processos nem provam autenticidade ou completude histórica.

`recorded_monotonic_ns` é lido antes da escrita do evento. O append retorna apenas depois de fsync; nas chamadas instrumentadas, `intent_fsync_returned_ns` registra quando esse retorno foi observado e `call_begin_ns`/`call_end_ns` delimitam a chamada. Não se apresenta o carimbo inicial do evento como conclusão de persistência, nem fsync como garantia de sobrevivência a toda falha física de armazenamento.

`data_write_intent` informa identidade, offset, tamanho e hash do buffer antes da chamada. `data_write_result` registra `returned` numérico quando houve sucesso; em OSError, `returned=null`, `errno`, classe e mensagem reais ficam preservados. EAGAIN não é convertido em retorno zero nem em EPIPE. O offset da chamada seguinte avança somente pelos retornos positivos confirmados.

`ack_observed` significa que uma linha completa foi recebida em userspace pelo controlador. `child_message_created_ns` é a leitura de relógio declarada no payload pelo filho. O filho preserva `ack_intent` e `ack_write_result`; esses momentos não são substitutos da recepção no controlador. READY, reader_closed e drained têm significados distintos.

`controller_snapshot_saved` conserva hash do snapshot produzido sem ler consumed.bin. `analysis_started_monotonic_ns`, em JULGAMENTO.json, pertence à análise posterior. No caso C03, o snapshot já contém retorno zero/EOF e o controlador conhece a ordem READ→EXIT; não se declara ignorância de todo o consumo, apenas ausência do ACK drained e ausência de exame daquele arquivo até o corte.

## Fronteira do perfil

Os eventos de R036 são instrumentação deste experimento. `data_write_result` com EAGAIN é um desfecho transitório previamente esperado e permite a tentativa seguinte depois de drenagem confirmada. Essa semântica não é a de `write_failed` do perfil R035, que encerra o canal. Nenhuma tradução foi feita silenciosamente.

O orçamento e os timeouts pertencem ao controlador local; não garantem tempo real rígido de Popen, fsync ou de um host travado. Estado físico externo permanece `null`. Uma cadeia coerente não autoriza replay de efeitos nem prova identidade de remetente.
