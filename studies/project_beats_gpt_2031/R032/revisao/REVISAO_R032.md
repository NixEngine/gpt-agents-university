# Revisão independente R032 — diário, tempo de conhecimento e transporte local

## Parecer

O ensaio R032 preserva um denominador de **12 tentativas iniciadas antes do envio**, inclusive as que não enviaram ou não receberam. Os **81 eventos brutos** permitem reconstituir as **12 decisões e 12 revisões de horizonte** sem incorporar às decisões os resultados conhecidos depois. A biblioteca corrigida mantém essa reconstrução para o mesmo arquivo recebido; não houve novo ensaio UDP na revisão.

A revisão encontrou e ajudou a corrigir defeitos materiais de validação e, depois, um defeito de aliasing: objetos Python devolvidos ou recebidos pela API podiam modificar a história em memória depois da gravação. A contraprova e as versões afetadas foram preservadas. A correção das três fronteiras foi verificada e o mesmo bruto continuou aceito. Não há defeito material pendente dentro do escopo examinado.

Isso sustenta uma demonstração finita do contrato de aquisição **no transporte UDP local de payloads e estados sintéticos**. Não identifica probabilidades físicas ou populacionais de chegada, nem autentica uma fonte externa, um sensor, a X9 ou um experimento físico.

## Critérios anteriores à implementação

Foram lidos o protocolo R030 e o checkpoint final R031. `CRITERIOS_PREVIOS.md`, `PRECOMMIT_CRITERIOS.json` e `EXPECTATIVAS_PREVIAS.json` precedem a leitura do contrato e do código do produtor. O primeiro compromisso fixou denominador pré-envio, prazo inclusivo, qualificação de clock/época, validade do estado, tempo de conhecimento, censura, duplicatas, cancelamentos, erros, integridade e limites da inferência.

O contrato v1 foi revisado separadamente antes do código. Ele restringe a execução a um domínio monotônico e uma época. Deadline incerto não é suportado: deve permanecer recusado/indeterminado, sem reduzir silenciosamente um intervalo a seu centro. A biblioteca não pretende substituir a calibração R027.

## Evidência e suficiência

| Verificação | Abrangência | Resultado |
|---|---|---|
| Probes independentes contra v1 preservada | 30 fronteiras e condições de história | 20/30 aprovados; 10 falhas preservadas |
| Os mesmos probes após correções de validação, versão v2 | 30 condições | 30/30 aprovados |
| Recontagem independente do bruto | 81 eventos, todos os IDs e 24 snapshots | 12/12 grupos aprovados |
| Aliasing na versão v2 | Entrada de dados, evento retornado e histórico público | 0/3 fronteiras preservavam a história |
| Aliasing após cópias defensivas | As mesmas três mutações ordinárias | 3/3 fronteiras preservam a história |
| Replay após correção de aliasing | Mesmo arquivo de 81 eventos e 24 snapshots | Aceito, sem reexecução UDP |

A correção final de aliasing alterou somente a posse/cópia de objetos em `Ledger`, conforme diff inspecionado. As funções de classificação, validação e snapshot da versão com 30/30 probes não foram alteradas. A verificação final foi dirigida à nova mudança e ao replay do arquivo existente; não se repetiu uma campanha desnecessária de testes.

Esses números são grupos de verificação sobre o mesmo código/dados. Eles se sobrepõem, não devem ser somados como observações físicas independentes e não constituem prova geral de correção.

## Recontagem do ensaio

| Unidade | Contagem independente |
|---|---:|
| Tentativas iniciadas | 12 |
| Datagramas efetivamente registrados pelo consumidor | 9 |
| Tentativas distintas com recepção | 8 |
| Duplicata adicional preservada | 1 |
| Pacotes únicos tardios | 2 |
| Tentativas sem recepção observada até o horizonte | 4 |
| Decisões congeladas / revisões de horizonte | 12 / 12 |

As quatro ausências de recepção no horizonte compreendem duas supressões deliberadas, um cancelamento e um erro declarado. Esses eventos não foram descartados do denominador nem classificados como quatro perdas espontâneas da rede.

| Estado sintético válido no pedido e conhecido no corte | N iniciadas | K com recepção pontual |
|---|---:|---:|
| 0 | 5 | 2 |
| 1 | 5 | 2 |
| Desconhecido | 2 | 2 |

Essas frações descrevem somente o desenho artificial. A seleção, os atrasos, as supressões, o cancelamento e o erro foram impostos; a execução no mesmo processo não cria uma amostra independente de uma população externa.

Na tentativa A12, a referência de estado permanece desconhecida na decisão. Uma divulgação posterior com validade declarada para o pedido passa a constar somente na revisão de horizonte. O oráculo independente confirmou os dois estados de conhecimento sem modificar a decisão anterior.

## Defeitos e correções que permanecem visíveis

A versão inicial aceitava algumas entradas incompatíveis com o contrato: clocks vazios, limites extras de incerteza silenciosamente ignorados, cutoff de decisão/horizonte diferente da fronteira imutável, uso anterior ao cutoff, referência futura e rótulo de estado com tipo inadequado. Os probes também verificaram a restrição declarada de geração controlada após o pedido. A versão corrigida rejeita ou mantém indeterminadas essas entradas conforme seu escopo.

Em seguida, a coordenação levantou um risco específico de aliasing. O probe independente confirmou que três caminhos normais de uso da API — mutar o dicionário entregue a `append`, mutar o evento retornado ou mutar a lista obtida por `events` — mudavam o estado do snapshot em memória de 0 para 1. Os bytes já sincronizados continuavam representando estado 0; seu replay era diferente da memória. Portanto, a cadeia em disco, sozinha, não protegia a história operacional em memória.

A correção faz uma cópia canônica dos dados recebidos, retorna outra cópia e mantém a lista interna em `_events`, expondo `events` como cópia defensiva. Repetidas somente essas três mutações, memória e replay permaneceram no estado 0. Isso não cria proteção contra código que deliberadamente acesse objetos internos ou reescreva arquivos; estabelece isolamento das fronteiras normais examinadas.

O revisor também corrigiu sua própria fixture de referência expirada: a primeira versão tinha intervalo invertido, em vez de intervalo válido já encerrado. A fixture atual usa validade [0,9], referência em 5 e pedido em 10. Foi ainda alinhado o carimbo dentro de um payload ao carimbo de geração alterado, para isolar o defeito temporal. Script e resultados anteriores foram preservados em arquivos `FIRST_FIXTURE` e `review_r032_first_fixture.py`, com explicação em `CORRECOES_DO_REVISOR.md`.

## Fronteiras da conclusão

- `receipt_time` é amostrado depois de `recvfrom`, em espaço de usuário. Não é carimbo de chegada do kernel nem latência isolada do fio.
- `recorded_time` é o ingresso/construção do evento usado como tempo de conhecimento; o fsync conclui depois. O filtro exige observação e registro até o corte. O instante real da decisão é preservado em `used_time`.
- Recepção exatamente no deadline inclusivo foi testada em fixture determinístico separado; não foi inventada uma observação UDP nessa borda.
- Uma ausência até 450 ms permanece censurada nesse horizonte; não é perda definitiva. Duplicatas e eventos tardios permanecem no bruto.
- Estados, validade e confiança são declarações sintéticas do desenho. Geração no payload é metadado confrontado com o produtor controlado, não assinatura de origem.
- Hash e cadeia detectam inconsistências relativas ao compromisso preservado. Não autenticam produtor ou instrumento e não impedem que alguém reescreva toda a cadeia.
- O CONFIG do ensaio v1 registrou o hash do driver, mas não o da biblioteca importada. A associação da biblioteca v1 foi preservada posteriormente na proveniência; não se declara que esse compromisso existia no CONFIG original. O driver atual registra as duas dependências em execuções futuras.

A recuperação paralela de registros R010/R011 impede transformar a ausência de campos no pacote de drenagem R031 numa alegação de ausência de diários em toda a GAU/BVG. A revisão histórica foi conduzida em outra frente. Aqui não se repetiram seus cálculos nem se autenticou a origem desse acervo.

## Artefatos e encerramento

`review_r032.py` preserva o oráculo de classificação histórica, os probes e a recontagem; os JSONs distinguem v1, versão corrigida e resultados brutos. `probe_aliasing.py`, `ALIASING_INITIAL.json`, `ALIASING_FINAL.json` e `REPLAY_POS_ALIASING.json` registram a contraprova e a correção dirigida. Os originais do produtor não foram alterados pelo revisor.

Hash do bruto examinado: `8ae4a44c78d87c2c1108756bbbefe9d0bd2de19973b29b94230932e28ffd8ede`.

Hash da biblioteca final verificada: `851fab2f00ea3108b9d031d0320289b80a4f007674a36ba418aee4f4e35d940d`.

Suficiência atingida: critérios prévios, contrato examinado, fronteiras confrontadas, contagem integral do único ensaio, falhas preservadas, correção dirigida e replay final. A continuação é integrar o contrato a uma aquisição declarada, mantendo população e referência de estado explícitas; não inferir uma lei populacional dos 12 controles artificiais.
