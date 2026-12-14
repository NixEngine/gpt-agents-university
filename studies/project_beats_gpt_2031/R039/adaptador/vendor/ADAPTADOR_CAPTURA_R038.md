# Especificação de adaptação — captura local para contrato R038

**Estado: especificação proposta; adaptador não implementado nem executado nesta rodada.** A captura `R038.pipe-capture.v1` e o julgamento offline `R038.write-contract.v1` são artefatos distintos. A R038 não declara equivalência automática entre os dois.

## Entradas exatas e resultado separado

Entrada: diretório de uma captura, `CONFIG.json`, `RUN_RECEIPT.json`, arquivos `observer.jsonl`, `child.jsonl`, `CONTROLLER_SNAPSHOT.json`, `cleanup_sidecar.json`, `intended.bin`, `stdout.bin`, `stderr.bin`, comandos enviados/recebidos, todos os binários de `reads/` e `writes/` e erros eventualmente presentes. A primeira operação deve produzir um inventário de bytes/hashes, sem executar os programas recebidos.

Saída proposta: um envelope com três partes separadas: `source_integrity`, `capture_completeness` e `candidate_contract`. O resultado do validador deverá permanecer subordinado a essas partes. Um contrato vazio ou um prefixo aceito não pode promover uma captura interrompida a campanha concluída.

O contrato tem chaves fechadas e não admite campos adicionais. Portanto referências de proveniência (`source_path`, `source_sha256`, `raw_seq`, `byte_offset`, `rule_version`) devem ficar em uma tabela lateral, com uma linha para cada evento candidato. A tabela também lista cada evento bruto omitido, sua classe e o motivo. O adaptador nunca edita os arquivos brutos.

## Regras de correspondência propostas

| Origem preservada | Candidato | Condições obrigatórias |
|---|---|---|
| `intended.bin` | payload, SHA-256 e blocos | Bytes completos e hash, comprimento no limite R038, cabeçalhos posicionais e blocos distintos |
| `write_intent` + `write_result` | `write` | Mesma identidade, offset/pedido conciliados, ambos eventos presentes, binário oferecido completo e resultado com intervalo aceito exato |
| Retorno positivo | status `progress` | Retorno inteiro positivo e prefixo binário exato; não inferir consumo |
| Exceção EAGAIN/errno11 | status `would_block` | `returned=null`, binário aceito vazio, cursor preservado |
| Exceção EPIPE/errno32 | status `terminal` | `returned=null`, binário aceito vazio; não apagar progresso anterior |
| `command_intent` + `command_result` de READ | `read_command` | Comando enviado por inteiro, identidade única, intervalo candidato limitado a bytes já aceitos; intervalo ainda não prova leitura |
| Linha ACK observada em stdout | `ack` | Linha completa, identidade da campanha/caso, leitura correspondente, intervalo/conteúdo/hash exatos e origem no corte do controlador |
| `retry_permission` | `retry_permit` | Bloqueio atual identificado, ACK pertinente observado depois dele com cobertura nova, dois orçamentos disponíveis |
| `cleanup_sidecar` com wait retornado | `child_exit`, quando semanticamente cabível | Recolhimento confirmado, retorno preservado e protocolo efetivamente declarado; não adotar `ordered_exact_reads_before_exit.v1` apenas porque o campo seria exigido pela gramática |

Uma leitura posterior de `consumed.bin` pertence à evidência retrospectiva, não ao ACK observado antes da limpeza. A inferência por saída normal depende da declaração e da verificação do protocolo do produtor/leitor; não deve ser criada somente pela presença de returncode0. O consumidor morto por SIGTERM no C03 não sustenta essa inferência.

## Cortes, falhas e recusas

- `write_intent` sem resultado: preservar `started_outcome_unknown`, sem fabricar retorno, zero, exceção ou avanço de cursor. A gramática R038 atual não representa esse intervalo; o adaptador deve interromper a conversão nesse ponto e retornar o motivo.
- Linha de ACK parcial: preservar bytes e classificação `incomplete_control_record`; não completar JSON nem criar confirmação.
- Resultado órfão, erro diferente do conjunto11/32, comandos parciais ou conteúdo faltante: resultado de adaptação `unsupported_or_incomplete`, com evento exato e nenhuma substituição silenciosa.
- Falha do diário: não preencher eventos ausentes por mensagens presentes somente no recibo lateral. Cada observador mantém seu próprio corte e canal.
- Permissão pendente sem orçamento: rejeição do novo contrato, mesmo que o contrato históricoR037 admitisse aquele prefixo.

No C03 efetivamente capturado, o diário termina em `journal_failure_armed`, a exceção `journal_failure_probe` está no registro de erro separado e a limpeza está no sidecar. Emitir um documento de eventos vazios pode ser estruturalmente aceitável para representar ausência de escritas, mas não pode representar o encerramento integral dessa captura ou apagar sua falha.

## Aceite futuro do adaptador

Antes da implementação, fixar a versão da tabela de mapeamento e casos de recusa. A revisão deve reconstruir bytes e cortes sem importar o gerador do adaptador, confrontar chamadas iniciadas sem retorno e verificar que alterar um bruto altera seu hash e invalida a proveniência correspondente. A primeira integração deve usar uma cópia da captura preservada, sem repetir os efeitos de escrita ou comandos de processos.

Ainda não foram implementados autenticação de origem, múltiplos escritores, reinício de epochs, relógios cruzados, falhas simultâneas de armazenamento ou efeitos físicos externos. Esses pontos não podem ser promovidos a requisitos atendidos pela simples aceitação do JSON.
