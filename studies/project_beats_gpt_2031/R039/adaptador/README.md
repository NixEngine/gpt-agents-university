# GPT.2031 R039 — adaptação finita da captura R038

Este módulo transforma os registros preservados da única campanha local R038 em candidatos ao contrato `R038.write-contract.v1`. A captura permanece a mesma. A execução deste adaptador lê bytes e grava uma nova análise offline; não cria pipes, leitores, processos de captura, requisições de rede ou trabalho no X9.

A primeira execução produziu **12 eventos**, distribuídos em quatro candidatos, e os quatro prefixos foram aceitos pelo validador R038 preservado. **Três roteiros da captura estavam concluídos; C03 continua interrompido.** Seu candidato vazio não converte a falha de diário em sucesso da captura. O julgamento completo está em [JULGAMENTO_BASELINE.json](JULGAMENTO_BASELINE.json), com as expectativas fixadas em [PRE_REGISTRO.json](PRE_REGISTRO.json) antes da implementação e da execução.

## Entrada e integridade

[inputs/capture_run_001](inputs/capture_run_001) contém uma cópia dos **58 arquivos originais, 158.602 bytes e dez arquivos vazios**. [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json) fixa caminho, tamanho e SHA-256 de cada um. O conjunto e os bytes foram confrontados antes de interpretar registros. A leitura ocorre uma única vez por arquivo; a interpretação usa a mesma fotografia de bytes que foi inventariada. Não há releitura silenciosa entre o cálculo do hash e a construção do candidato.

O manifesto fixa conteúdo, sem autenticar autoria. Alterar ou retirar um arquivo, ou acrescentar um arquivo fora desse inventário, impede a criação de candidatos sob esse pin. Um manifesto deliberadamente novo identifica uma nova entrada; nunca deve ser apresentado como validação da campanha original. Os mutantes da revisão independente são exemplos sintéticos, conservados e identificados separadamente.

O validador em [vendor/validator_r038.py](vendor/validator_r038.py) foi copiado sem alteração, com SHA-256 `5aefdd04a002cc3f0cf45b4b8a5fdca554fba7b2b2fd062112bcc0da09f018a9`. [DEPENDENCIES.json](DEPENDENCIES.json) identifica as demais cópias de referência. O código do capturador está incluído somente como fonte legível; o adaptador não o importa nem executa.

## Política explícita de projeção

[POLICY.json](POLICY.json) fixa a regra `R039.capture-map.v1` e as escolhas necessárias para traduzir as duas gramáticas.

| Campo ou evento | Origem e significado |
|---|---|
| `payload_hex`, hash e blocos | Bytes completos de `intended.bin`; validação do envelope R038 |
| `write` | Par `write_intent`/`write_result`, bytes oferecidos/aceitos e posição exata; `null` de EAGAIN/EPIPE permanece `null` |
| `read_command` | READ cuja escrita do comando terminou integralmente; intervalo lógico pedido, sem atribuir leitura realizada |
| `read_command.start` | Soma dos tamanhos pedidos pelos READs anteriores; coordenada derivada sob o mapeamento sequencial declarado |
| `ack_expected=true` | Propriedade declarada do mapeamento READ do leitor preservado; não constitui evidência de chegada de ACK |
| `ack` | Mensagem completa em stdout e no corte observado pelo controlador; conteúdo/hash/intervalo conciliados com os binários lidos pelo filho |
| `attempt_id` | Namespace derivado `run_id:case_id` |
| `ack_id` | Namespace derivado `ack:<read_id>`; esse nome não existia como campo no ACK bruto |
| `retry_permit` | Evento **real** `retry_permission` de C01, seq 13, com os dois orçamentos e referência ao ACK observado; nenhuma permissão é inventada |
| `max_write_calls` | `CONFIG.max_data_writes`, igual a oito nesta captura |
| `max_retries` | Restrição explícita da projeção: um em C01, zero nos demais; C01 também é confrontado com o orçamento registrado na permissão |
| Recolhimento e retorno do filho | Evidência lateral preservada em `cleanup_evidence`; não emitida como `child_exit` |

O contrato exige a declaração literal `ordered_exact_reads_before_exit.v1` em `child_exit`. Esse protocolo não foi declarado pelos registros da captura. Por isso, o adaptador conserva os retornos 0/−15 e as ações de limpeza no canal lateral, sem preencher aquele campo e sem emitir eventos `inferred`. O arquivo retrospectivo `consumed.bin` continua preservado, mas não é convertido em ACK observado antes da limpeza.

## Resultado da projeção original

| Caso | Eventos candidatos | Chamadas de escrita | Prefixo aceito | Cobertura por ACK observado | Estado da captura |
|---|---:|---:|---:|---:|---|
| C01 | 8 | 3 | 8.192 bytes | 8.192 bytes | Roteiro concluído; uma retentativa autorizada |
| C02 | 1 | 1 | 0 bytes | Nenhuma evidência de ACK de bytes | Roteiro concluído com erro terminal EPIPE; retorno numérico ausente |
| C03 | 0 | 0 | 0 bytes | Nenhuma evidência de ACK de bytes | **Interrompida por falha injetada de diário**; filho recolhido segundo recibo lateral |
| C04 | 3 | 1 | 256 bytes | 256 bytes | Controle concluído |

`physical_consumed_bytes` permanece `null` nos quatro casos. A contagem zero de cobertura é uma cardinalidade de registros; a quantidade não demonstrada continua ausente em `evidence_status.covered_bytes`. Os 12 eventos são projeções de cinco chamadas previamente capturadas, três READs/ACKs e uma permissão. Não são 12 ensaios independentes.

## Cortes e falhas

Uma intenção de escrita sem resultado preservado encerra a conversão nesse ponto com `started_outcome_unknown`; o prefixo anterior continua disponível. Um resultado órfão, comando parcial, tipo de erro não previsto, conflito de conteúdo ou permissão ausente recebe motivo específico. O snapshot não completa eventos ausentes do diário.

Registros JSONL parciais são recusados, incluindo uma linha de ACK sem sua quebra final. Um ACK presente apenas nos bytes de stdout ou no diário do filho não adquire retroativamente a qualidade de ACK observado pelo controlador. Falhas de integridade impedem toda a projeção. Uma recusa semântica conserva o prefixo que foi sustentado antes do corte e o motivo, sem classificá-lo como captura concluída.

As referências de cada evento candidato incluem caminho, SHA-256 do arquivo, seq bruto quando disponível, deslocamento em bytes, comprimento e hash do registro. Os índices começam em zero e os comprimentos de linhas incluem a quebra de linha. A tabela `raw_event_accounting` registra todos os registros lidos de cada diário e dos canais de comandos/stdout, inclusive os que permanecem fora da gramática alvo. Arquivos binários, vazios, erros e recibos de ciclo de vida estão no inventário completo.

## Reprodução offline

Requer Python 3 e somente biblioteca padrão. Execute em destino novo, a partir desta pasta:

```bash
python3 -B adapter.py \
  --source inputs/capture_run_001 \
  --manifest SOURCE_MANIFEST.json \
  --policy POLICY.json \
  --output reproducao_nova
```

A CLI recusa sobrescrever um diretório existente e recusa saída dentro da entrada. Código 0 significa que a projeção terminou sem recusa de integridade ou semântica; **não** significa que todas as capturas de entrada estavam concluídas. C03 pode conservar sua interrupção com saída CLI 0. Código 2 sinaliza recusa. Falhas inesperadas do programa não são transformadas em aprovação do contrato.

`run_001/INVENTORY.json` é escrito antes da interpretação dos dados. `SOURCE_INTEGRITY.json` registra a comparação ao pin. Cada caso recebe `RESULT.json`, `CANDIDATE.json` quando há envelope sustentado, `VALIDATION.json` e `PROVENANCE.json`. O resultado da execução original, stdout, stderr vazio, código de saída e hashes estão preservados nesta pasta. A revisão independente mantém seus próprios fixtures, oráculos e resultados na pasta irmã `../revisao`.

## Limites e próximo passo

Este é um adaptador do perfil finito R038, com quatro casos identificados. Não oferece autenticação de origem, prova de persistência sob falha do host, suporte a múltiplos escritores ou reinício de epochs, medição de consumo físico ou implantação X9. Os hashes locais também não substituem a verificação da publicação remota.

A integração seguinte pode consumir esses quatro candidatos junto com sua proveniência e seus estados de completude. O RAG deve conservar o pacote de evidências e a versão de política, sem transformar `accepted=true` do validador em marcador de captura ou sistema integralmente concluídos.
