# R021 — revisão independente final de idade por mensagem

## Conclusão

**Os três problemas concretos encontrados na revisão inicial foram corrigidos. As 24 verificações independentes da versão corrigida passaram.** Os oráculos analíticos confirmam que um workload inferior a 1,602 ms de serviço pode coexistir com mensagem de idade superior a esse prazo durante uma interrupção de serviço de 2 ms.

O código final entregue tem SHA-256 `fcc2813bcd4dbfba250ba390caca2a82aa3ede2906112debd03b254a453dbd93`. O vínculo exato entre essa versão e a versão submetida aos 24 probes consta em `VINCULO_VERSAO_FINAL.json`. O estudo permanece um servidor único abstrato, sem validação física CAN FD, dispositivo ou atuação.

## O que os oráculos sustentam

| Grandeza | Resultado confirmado |
|---|---:|
| Utilização nominal | 0,7117 |
| Pausa do servidor | [5;7) ms |
| Pico de workload discreto | 1,49457 ms de serviço |
| Espera da mensagem adquirida em 5 ms | 2 ms |
| Idade dessa mensagem na conclusão/uso imediato | 2,07117 ms |
| Amostra adquirida em 6,6 ms | Idade 1,60989 ms; vencida |
| Amostra adquirida em 6,7 ms | Idade 1,58106 ms; fresca |
| Quantidade vencida no cenário de 200 mensagens | 17, conforme resultado do produtor e sequência analítica |
| AoI de recepção no tick anterior à primeira entrega após pausa | 2,171169 ms |
| Limite esquerdo contínuo dessa AoI | 2,171170 ms |
| AoI imediatamente após essa entrega | 2,071170 ms |

A primeira mensagem após a pausa entrega informação vencida embora a fila tenha permanecido abaixo do número usado como prazo. A diferença é dimensional e temporal: trabalho pendente em tempo de serviço não contabiliza automaticamente o período sem capacidade, a idade anterior à chegada ou a espera posterior à entrega.

O caso de serviço atravessando a pausa também foi confirmado: iniciado em 4,95 ms, requer 0,10 ms de trabalho ativo e termina em 7,05 ms. Ele conserva os dois segmentos de 0,05 ms e tem 2,10 ms de idade final. Essa verificação impede confundir serviço ativo com tempo de parede.

## Correções verificadas

1. **Premissa causal com tipo estrito.** A string `"false"` não pode mais funcionar como verdadeiro por convenção de Python. A flag exige booleano e o valor falso não concede a premissa.
2. **Sequência booleana rejeitada antes de alterar o armazenamento.** `seq=True` é rejeitada antes de consultar a chave que poderia colidir com `seq=1`. O registro válido permanece fora da quarentena.
3. **Revalidação do estado no uso.** `EvidenceStore.qualify_use` consulta o registro atual e a quarentena e então aplica a porta temporal. Uma observação selecionada antes de um conflito é rejeitada no uso. A função `temporal_gate`, isolada, continua apenas calculando qualificação temporal condicional; ela não conhece o armazenamento.

Também passaram novamente os probes de prazo exato e 1 ns após o prazo, incerteza cruzando o limite, interseção causal sem descartar o intervalo original, duplicata fora de ordem, seleção de aquisição mais recente, expiração posterior à seleção e heartbeat sem renovação da idade do dado.

## Curva e recibo de uso

A saída temporal agora identifica a amostra recebida e contém pontos em `done−1 ns`, além de conclusões, chegadas e grade de 10 µs. O máximo amostrado passou de 2,170000 ms para 2,171169 ms; o supremo contínuo de 2,171170 ms é declarado separadamente. A curva foi identificada como **AoI de recepção, incluindo entregas vencidas**. Ela não representa estado aplicado.

O recibo final de uso chama `store.qualify_use` e registra revisão do armazenamento. No caso preservado, a seleção ocorre em 2,2 ms e o uso em 4 ms; a amostra de 2 ms está vencida no segundo instante. O recibo registra `EXPIRED`, revisão 2 e ausência de atuação.

## Versões e contagens sem reclassificação

| Etapa | Versão/evidência | Resultado |
|---|---|---|
| Primeiro disparo do harness | Campo da curva renomeado antes da captura | Interrompido por `KeyError`; não contado como execução aprovada |
| Probes iniciais completos | Snapshot `5ff4a12176d2ef6f104fae6598193ee6f9e70bd0b6941b0e9321d12fd8e7cae4` | 20/24; quatro falhas representando três problemas |
| Rechecagem corrigida | Snapshot `782c02f350135796de49960a5f8a8aaa22caa1b21f1883ca35c383864c12c5e7` | 24/24 |
| Ajuste final do recibo | Código `fcc2813bcd4dbfba250ba390caca2a82aa3ede2906112debd03b254a453dbd93` | Única troca comprovada: `at_use` passa de `temporal_gate` para `store.qualify_use` |

A comparação byte a byte demonstrou que a última mudança foi exclusivamente a chamada do recibo. As equações e funções submetidas aos 24 probes não mudaram. Foi inspecionado o recibo produzido, sem repetir a campanha independente após essa única alteração. O JSON final do produtor registra **38/38 verificações próprias**; essa contagem não foi somada às 24 como evidência independente de novos cenários.

As falhas iniciais, seu snapshot, seu script e seus resultados continuam preservados. `PROBE_EXECUCOES.json` distingue a tentativa interrompida das duas execuções completas.

## Limites que permanecem

O modelo admite intervalos de aquisição e identidades como entradas; não comprova sua veracidade, sincronização física ou calibração de relógios. Validade metrológica e atualização dos limites precisam ser fornecidas pela integração. Comparação de época ajuda a detectar incompatibilidade declarada, mas não autentica o produtor.

O armazenamento é sequencial. A consulta seguida de eventual ação real não constitui transação atômica sob concorrência. `actuator_authority` permanece falso; a revalidação local não concede autorização para operar equipamento.

A disciplina FCFS, as pausas conhecidas e a ausência de descarte antecipado definem o cenário. Prioridades, política de descarte, retransmissões, consumo de energia, execução física e controle fechado exigiriam contratos e ensaios próprios. Os parâmetros atuais não devem ser promovidos a desempenho de barramento CAN FD.

## Arquivos da revisão

- `REQUISITOS_E_ORACULO.md`: definições, ordem causal e oráculos.
- `oraculos_analiticos.json`: 11 casos/grupos mínimos e solução fluida.
- `proveniencia.json`: leitura estática dos documentos de origem.
- `REVISAO_INICIAL.md` e `RESULTADOS_PROBES_INICIAIS.json`: estado inicial preservado.
- `probes_independentes.py` e `message_age_review_snapshot.py`: reprodução da revisão inicial.
- `probes_finais.py`, `message_age_review_final_snapshot.py` e `RESULTADOS_PROBES_FINAIS.json`: rechecagem corrigida.
- `message_age_delivery_snapshot.py` e `VINCULO_VERSAO_FINAL.json`: versão final e prova da alteração restrita do recibo.

Nenhum código histórico R25 foi executado, nenhum arquivo do implementador foi alterado por este revisor e nenhuma escrita remota foi realizada.
