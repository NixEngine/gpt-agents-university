# R033 — ponte pequena para o contrato de relógios R027

## Escopo e origem

Esta frente usa a API existente de R027 com **fixtures sintéticas**, sem nova simulação física e sem calibrar relógio de modelo contra relógio do host. O módulo `vendor/r027/clock_contract.py` foi recuperado do repositório GAU no commit `93b82c332750aebf9c7e3a0722f48c2ddf9259c7`; seus 14.547 bytes coincidem com o blob Git `50cce58a18b9bdc8ea0d6d43e090a618563d23ec`, SHA-256 `e17989ccc8c33280ebfa85f0869b38f91215adb68f27d38d7fc98db77cdce29c`. A origem completa está em `vendor/r027/ORIGIN.json`.

O runner histórico `vendor/r027/run_study.py` foi lido e preservado como referência, sem execução. A única execução nova desta frente é `run_bridge.py`, que importa o módulo R027 sem alterá-lo. Os resultados completos, inclusive entradas e tentativas rejeitadas, ficam em `results/`.

**O literal legado `source_kind=physical_measurement` é obrigatório no parser R027 e aparece somente como parte do schema de fixtures explicitamente marcadas `scope=synthetic_contract_fixture` e `real_measurement=false`. Foram realizadas zero medições físicas.** O tipo declarado não autentica origem, evento, instrumento ou época. Uma contraprova usa `source_kind=model_time` e verifica sua rejeição; não se troca esse tipo em dados reais apenas para obter aceitação.

## Interface reutilizada

- `ClockSidecar.add_calibration(Calibration)` registra ID e versão de uma calibração declarada.
- `translate(receipt_id, raw_observation, SourceContext, calibration_id, version, query_cutoff)` preserva a linha original e produz um recibo separado quando as condições são satisfeitas.
- `assess_deadline(receipt, RefInstant)` avalia o intervalo na mesma referência do prazo.

As observações usam o envelope R026 `Observation`, com `event_time`, `available_at` e `received_at`. O contexto acrescenta geração, unidade e datas de disponibilidade/recepção. Nesta ponte não há contador periódico: `cycles=None`; não se inventa história de voltas. Para contadores periódicos, o vínculo de ciclos com ID e hash da observação continua sendo exigência do contrato original, sem novo ensaio dessa superfície.

## Casos executados

O evento sintético está no tick 50. A calibração v1, conhecida desde o tick zero, admite deslocamento entre −2 e +2: o recibo conserva **[48,52]**. A disponibilidade está em 60 e a chegada em 61, portanto o envelope do evento antecede ambas. A consulta ocorre em 100. Com prazo 50, a avaliação permanece indeterminada; com prazo 52, passa no limite inclusivo; com prazo 47, é tardia.

Outras tentativas trocam o domínio ou a etiqueta de época, usam tipo de tempo de modelo e fazem o contexto chegar após o corte. São rejeitadas sem acrescentar recibo. A calibração v2 só fica disponível em 105 e recebida em 106: consultas em 100 e 105 são rejeitadas; a consulta em 110 pode produzir novo intervalo **[49,51]** para os mesmos bytes. O recibo v1 e seu hash permanecem intactos. Essas verificações exercitam a interface necessária; não repetem toda a campanha histórica R027.

## Critérios para a integração do adaptador R033

| Referência | Significado permitido | Limite a preservar |
|---|---|---|
| Índice e `k*dt` da série R031 | Posição e tempo do modelo congelado | Não é instante medido de aquisição ou execução do filho. |
| `CLOCK_MONOTONIC` lido na execução R033 | Instante do evento instrumental do processo, sob domínio local declarado | Comparar somente sob vínculo explícito entre host, época e execução; não autentica o estado histórico da série. |
| Domínio desconhecido ou diferente | Identidade sem tradução estabelecida | Não subtrair como se fosse o mesmo relógio; conservar incompatibilidade ou indeterminação. |
| Época declarada | Rótulo de referência do registro | Igualdade textual não autentica boot, origem física ou continuidade do instrumento. |
| `run_id` | Identificador de organização da rodada | Não fornece taxa, offset, epoch física, calibração ou prova de host compartilhado. |

O replay em processo filho pode produzir tempos reais de leitura, preparação, envio e chegada dos registros históricos. Esses tempos descrevem essa execução de replay. Eles não retrodatam a aquisição do estado representado na série. O tempo de modelo deve conservar seu namespace e sua proveniência separadamente.

A classificação temporal deve preservar início pré-envio e cancelamento quando observados, identidade da primeira recepção, exclusão de duplicatas do denominador de tarefas e limites de relógio. Prazo na recepção não estabelece validade no uso posterior. Nenhum recibo desta frente autoriza atuação; a validade metrológica e o vínculo físico com a fonte permanecem externos.

## Reprodução

Executar `python run_bridge.py` a partir desta pasta reproduz apenas as fixtures sintéticas da ponte. O módulo original verifica racionais e inteiros; os intervalos não recebem probabilidade implícita. O runner histórico preservado em `vendor/` não é chamado e sua árvore R026 não foi incorporada a esta entrega.
