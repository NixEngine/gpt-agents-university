# Relatório do produtor — GPT.2031 R037

## Conclusão delimitada

O novo contrato distinguiu progresso parcial, impedimento transitório e erro terminal nos **20 casos declarados**: seis aceitações previstas e 14 rejeições previstas. A primeira suíte terminou **20/20**, sem alteração do validador após os resultados. Todos os dados são sintéticos e estão preservados; não se trata de uma nova medição de capacidade de um pipe.

## Casos aceitos

| Caso | Cursor final | Cobertura direta | Inferida | Retrospectiva | Particularidade |
|---|---:|---:|---:|---:|---|
| P01 | 768 | 768 | 0 | 0 | Três chamadas; uma retentativa autorizada após ACK novo |
| P02 | 256 | 0 | 0 | 0 | EPIPE terminal; 512 bytes pretendidos não aceitos |
| P03 | 768 | 0 | 768 | 768 | Ausência de ACK; inferência condicionada e comparação posterior |
| P04 | 768 | 0 | 0 | 0 | Nenhuma evidência de consumo |
| P05 | 768 | 768 | 0 | 0 | Um ACK duplicado, duas identidades únicas |
| P06 | 768 | 768 | 0 | 0 | Dois recibos de 512 bytes sobrepostos; união de 768 bytes |

Todas as quantidades de cobertura são em bytes do payload identificado. `physical_consumed_bytes` permanece `null` em todos os casos; o esquema não mede consumo físico. Os dois recibos de P06 não autorizam somar 1.024 bytes distintos: os intervalos se sobrepõem. A repetição idêntica do ACK em P05 também não aumenta a cobertura.

Em P03, os snapshots passam por ausência de evidência, inferência condicionada e evidência retrospectiva em eventos diferentes. A inferência exige leitura declarada anterior e saída normal sob o protocolo registrado; o rótulo `inferred`, sozinho, não basta. O validador confere essas premissas declaradas, sem autenticar sua ocorrência física. A evidência posterior não altera os snapshots anteriores.

## Casos rejeitados

| Caso | Alteração confrontada | Razão observada |
|---|---|---|
| N01 | Retentativa sem permissão após EAGAIN | `retry_without_permit` |
| N02 | Nova escrita após EPIPE terminal | `write_closed` |
| N03 | Offset diferente do cursor aceito | `cursor` |
| N04 | Retorno de progresso maior que o pedido | `integer` |
| N05 | ACK de outra tentativa | `ack_attempt` |
| N06 | Intervalo de ACK diferente da leitura identificada | `ack_span` |
| N07 | Hash incorreto no ACK | `ack_hash` |
| N08 | Mesma identidade de ACK com conteúdo divergente | `ack_conflict` |
| N09 | Bloco aceito deslocado | `accepted_content` |
| N10 | Buffer oferecido com blocos repetidos | `offered_content` |
| N11 | Permissão com orçamento de retentativas esgotado | `retry_budget` |
| N12 | Inferência sem saída normal registrada | `inference_basis` |
| N13 | Booleano em campo numérico | `integer` |
| N14 | Leitura/ACK de intervalo além do prefixo aceito | `read_unaccepted` |

Cada fixture conserva a entrada completa. Os stdout guardam a razão de rejeição e os snapshots do último prefixo válido; uma operação inválida não é parcialmente aplicada ao estado devolvido.

N09 e N10 confrontam a limitação do payload periódico da R036. Os comprimentos são mantidos, mas um segmento usa o bloco seguinte e outro repete três vezes o primeiro bloco. Os novos cabeçalhos posicionais distinguem esses blocos completos, e o confronto exato com o segmento pretendido rejeita ambas as alterações. Bytes individuais e subsegmentos ainda podem se repetir; não se afirma identidade única de cada byte.

## Proveniência e reprodução

Contrato e pré-registro foram gravados às 05:41:01 UTC. `PRECOMMIT_CODE.json` foi gravado às 05:42:33 UTC, antes de qualquer execução do validador. `EXPECTED.json` deriva das regras escritas; os resultados não redefinem as expectativas.

O payload base possui 768 bytes em três blocos completos. Seus bytes e os conteúdos alterados estão nos seis arquivos de `payloads/`. Cada um dos 20 casos foi julgado por uma invocação local da CLI, com stdout, stderr e retorno preservados: 60 arquivos de captura, além do julgamento agregado. Os stderr vazios também permanecem presentes.

A CLI retorna 0 para um contrato aceito e 2 para um contrato rejeitado ou entrada inválida. `run_suite.py --output run_reproduction` reproduz a suíte em um diretório novo e se recusa a sobrescrever uma execução anterior. Os arquivos já incluídos bastam para a reprodução; não é preciso baixar R036 ou regenerar as fixtures.

## Limites e próxima ação

Os 20 grupos são uma suíte dirigida, não amostras aleatórias nem estimativa de confiabilidade. O esquema tem um único escritor e registros atômicos de chamada e resultado. Ele não cobre concorrência, captura interrompida, reinício, origem hostil, relógios físicos ou calibração.

A revisão estática apontou uma qualificação de orçamento: `retry_permit` verifica `max_retries`, enquanto `max_write_calls` é aplicado na tentativa efetiva. Uma permissão pode ficar pendente quando a próxima escrita seria rejeitada por limite de chamadas. Não há ultrapassagem desse limite, mas a permissão não promete executabilidade; a distinção está em `ADENDO_CONTRATO_R037.md`, preservando o contrato inicial.

A ausência de campanhas novas não deve ser confundida com ausência de execução computacional: houve 20 CLIs de julgamento offline, sem nova campanha de pipe, rede, X9 ou modelo físico. A limpeza independente de falha do diário segue pendente. O perfil R035 não foi alterado, e não existe adaptação automática de seus eventos ou do bruto R036.

Uma rodada seguinte pode decidir se a permissão deve exigir os dois orçamentos de antemão e confrontar o contrato com uma captura nova, finita e instrumentada. A autenticação da origem, a concorrência de escritores, o estado material externo e a recuperação de registros incompletos permanecem em aberto.
