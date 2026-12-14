# Revisão independente da GPT.2031 R039

## Parecer

**Aprovado com escopo explícito para a projeção finita da captura R038 preservada.** Nenhuma correção obrigatória foi encontrada no código auditado. A aprovação se refere ao adaptador de SHA-256 `9fdf9a19517297be28e9b31de6fc04d0426ecb908beb8fe41e298055659bfcbe`, ao perfil declarado e aos dados identificados no inventário independente. Não se estende a um simulador implantado no X9, a entradas arbitrárias ou à autenticação de origem.

A revisão não importou os auxiliares do adaptador para reconstruir o resultado esperado. Primeiro leu os contratos R037/R038, a proposta de adaptação R038 e os bytes da captura; fixou expectativas e sete mutações; depois executou uma cópia congelada do adaptador e comparou as saídas com a reconstrução própria.

## Evidência observada

| Item | Resultado | Significado |
|---|---:|---|
| Fonte R038 | 58 arquivos; 158.602 bytes; 10 vazios | Igualdade com o inventário original e ausência de alteração após a revisão |
| Recontagem independente da fonte | 60/60 grupos | Conferência de bytes, eventos, comandos, retornos, ACKs e canais separados |
| Julgamento da adaptação | 70/70 grupos | Cobertura do perfil e das mutações predefinidas |
| Referências conferidas | 160 ocorrências | Caminho, SHA-256, intervalo de bytes, registro e sequência quando aplicáveis |
| Registros contabilizados | 106 | Controlador, filho, stdout e comandos enviados/recebidos |
| Eventos candidatos | 12 | 8 + 1 + 0 + 3 nos quatro casos |
| Invocações CLI desta revisão | 8 | Uma adaptação da fonte e sete cópias sintéticas modificadas |
| Novas campanhas de captura | 0 | Nenhuma repetição de pipes, leitores, sinais, X9 ou GPU |

Essas contagens medem conjuntos diferentes. Grupos de conferência, referências e testes dirigidos não são ensaios estatísticos independentes nem podem ser somados para estimar confiabilidade.

## Casos da captura preservada

| Caso | Eventos no contrato | Prefixo aceito / ACK direto | Resultado separado da captura |
|---|---:|---|---|
| C01 | 8 | 8.192 bytes aceitos; 8.192 cobertos por 2 ACKs; 3 chamadas; 1 retentativa | Projeção concluída para o perfil observado |
| C02 | 1 | EPIPE/32; retorno numérico `null`; prefixo de 0 bytes; nenhum ACK de dados | Roteiro concluído com erro terminal preservado |
| C03 | 0 | Envelope vazio estruturalmente aceito; consumo físico `null` | Captura interrompida: falha de diário preservada, recolhimento e retorno −15 apenas no canal lateral |
| C04 | 3 | 256 bytes aceitos e confirmados por ACK; 1 chamada | Controle normal projetado |

O campo `completed_capture_projection` descreve a conclusão da projeção sob os registros e o perfil examinados. Ele não significa entrega física de todo payload: C02 tem esse estado de projeção, conserva EPIPE e permanece com 256 bytes não aceitos. O campo `whole_capture_certified_by_contract=false` está presente nos quatro casos.

Nenhum caso emite `child_exit`, `inferred` ou `retrospective`. A saída normal de um filho não foi convertida em declaração do protocolo `ordered_exact_reads_before_exit.v1`. As observações do canal lateral permanecem separadas, inclusive em C03. O valor de `physical_consumed_bytes` permanece `null`, tanto no contrato como no envelope de adaptação.

## Sete mutações dirigidas

Os diretórios `fixtures/M01` a `fixtures/M07` são cópias **sintéticas** da mesma captura; cada alteração está descrita em `MUTATION.json`. Eles não são sete campanhas executadas. Exceto M01, cada cópia recebe um manifesto próprio identificado como derivado, para testar o mapeamento sem confundir a verificação do pin original com a semântica dos registros.

| Teste | Alteração | Resultado observado |
|---|---|---|
| M01 | Um byte do payload alterado sem atualizar o manifesto esperado | Integridade divergente; nenhum caso candidato emitido; CLI 2 |
| M02 | Diário C04 termina após `write_intent`; outros canais permanecem | `started_outcome_unknown`; nenhuma escrita fabricada; prefixo vazio separado da captura incompleta |
| M03 | Permissão observada de C01 removida | `missing_observed_retry_permission`; prefixo de 4 eventos preservado; nenhuma permissão criada |
| M04 | ACK removido do corte do controlador, mas presente em stdout e no filho | `observer_snapshot_mismatch`; 2 eventos, sem confirmação direta |
| M05 | Remoção do terminador da linha ACK em stdout | `incomplete_control_record`; nenhuma reparação silenciosa da linha |
| M06 | Um byte do arquivo de bytes aceitos alterado, com manifesto sintético atualizado | `accepted_binary_mismatch`; nenhum conteúdo substituído por bytes pretendidos |
| M07 | Resultado de escrita permanece sem sua intenção | `orphan_write_result`; nenhuma intenção inventada |

Os sete retornaram CLI 2. Um prefixo candidato ainda pode ser aceito pelo validador em M02–M07; a classificação da captura permanece `unsupported_or_incomplete`. Isso preserva a distinção entre consistência de um prefixo e completude da conversão.

## Proveniência e derivações

Os 12 eventos foram confrontados diretamente com os pares de intenção/resultado, binários de escrita/leitura e ACKs observados. As 160 ocorrências de referências foram verificadas por caminho, hash completo e intervalo de bytes; as referências a JSONL também foram conferidas por hash do registro, sequência e linha. Os 106 registros dos cinco canais receberam classificação e motivo, sem desaparecerem da contabilidade.

O identificador de tentativa `run_id:case_id`, os identificadores `ack:<read_id>`, a coordenada solicitada de cada leitura e os limites de retentativas da política estão marcados como derivações do mapeamento. A permissão C01 provém de `retry_permission` efetivamente preservada no controlador, sequência 13; seus contadores são confrontados antes da emissão. Nos outros casos, zero retentativas é uma restrição da política de projeção, não uma medida do hardware.

O manifesto compara o conteúdo ao pin fornecido. Ele não autentica o autor, o host ou o acontecimento que produziu os registros. O adaptador opera sobre uma única fotografia dos bytes lidos e não executa código presente nas fontes.

## Limites e pendências

- O perfil continua sendo o de uma captura local R038, com escritor único e leitor sequencial; não há modelo de múltiplos escritores, reinício de epochs ou relógios cruzados.
- As sete mutações são dirigidas aos riscos declarados. Não houve fuzzing exaustivo de todos os formatos de política, campos JSON ou cenários concorrentes do sistema de arquivos.
- Os campos do canal de limpeza são preservados como relatos de origem. A revisão conferiu os registros originais, mas não repetiu terminate/wait nem produziu nova evidência de recolhimento universal.
- PostgreSQL/pgvector, embeddings de produção, GPUs e implantação no X9 permanecem fora desta revisão.
- A limitação SQLite da R038 permanece em seu registro histórico e não é resolvida por este adaptador de captura.

O próximo trabalho pode consumir esta interface com a proveniência e os estados separados. Um novo ensaio real só é necessário quando houver uma lacuna concreta que não possa ser resolvida com os registros preservados.

## Arquivos de evidência

- `PRE_REGISTRO_REVISAO_R039.json`: expectativas fixadas antes de ler o código novo.
- `SOURCE_INVENTORY_INDEPENDENT.json` e `RAW_OBSERVATIONS_INDEPENDENT.json`: hashes e observações da fonte histórica.
- `RECONTAGEM_BRUTOS_R038.json`: 60 grupos de recontagem, com referências aos eventos originais.
- `run_001/PRECOMMIT_REVIEW_EXECUTION.json`: pin do código e da política usados nas oito invocações.
- `run_001/BASELINE` e `run_001/M01`–`M07`: comandos, stdout, stderr, códigos de saída e resultados completos.
- `JULGAMENTO_REVISAO_R039.json`: 70 grupos, contagens e veredito qualificado.
- `MANIFESTO_REVISAO_R039.json`: inventário de todos os artefatos distribuídos desta frente, excluindo somente ele próprio e bytecode reprodutível.
