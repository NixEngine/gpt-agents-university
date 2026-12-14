# Parecer independente — GPT.2031 R037

## Conclusão

**25/25 casos próprios corresponderam ao oráculo prévio: nove positivos e dezesseis negativos.** A suíte foi executada uma vez, entre 05:44:12 e 05:44:13 UTC de 14/12/2026, pela CLI da cópia preservada do validador. Os nove positivos produziram `accepted=true`, `failure=null` e saída0; os dezesseis negativos produziram rejeição estruturada e saída2. Todos os stderr individuais ficaram vazios. Não identifiquei bloqueador material para publicar este contrato offline com os limites abaixo.

Os casos testam consistência de alegações sintéticas sob um esquema declarado. Não são escritas reais, novas medições de pipe, uma realização na X9 ou uma demonstração de efeito físico. Nenhuma campanha R036 foi repetida. Os 25 subprocessos Python usados para executar a CLI somente julgaram fixtures; não executaram comandos ou efeitos descritos nos eventos.

## Independência e ordem da revisão

Os critérios foram escritos após ler a retomada R036, o parecer R036 e o contrato R035, antes de ler o contrato ou a implementação R037. `CRITERIOS_PREVIOS.md` tem SHA-256 `769dc5b4295120aef0fcde628bd97628468625c6f80d14200963611232d244ff`.

O contrato R037 foi lido integralmente às05:41:29UTC. Sua gramática resolveu quatro pontos do plano semântico inicial antes de qualquer teste: chamadas são eventos atômicos, sobreposição usa união de cobertura, inferência/retrospectiva têm canais próprios e não há uma observação física positiva de consumo zero. O teste de resultado avulso foi substituído por ACK tardio após erro terminal; o caso de zero físico foi substituído por uma permissão baseada em ACK sem cobertura nova. Essas resoluções estão no próprio arquivo de expectativas, sem atribuição de resultados a casos não executados.

Os 25 inputs completos e `EXPECTED_PRE_EXECUTION.json` foram gravados às05:43:24UTC, antes de ler a implementação. Só então o código foi lido integralmente e copiado para `vendor/`. O pré-registro de execução foi selado às05:44:12.881121UTC, antes de iniciar os julgamentos.

O gerador do produtor não foi importado. O payload próprio tem quatro blocos de256bytes: cabeçalho de8bytes com índice big-endian e248bytes com valor `13+61*i`. Os blocos completos são distintos por construção; não se afirma que cada byte seja único. A escolha difere do preenchimento SHAKE256 do produtor e usa1.024bytes, permitindo que a revisão confronte o contrato além do payload próprio de768bytes do produtor.

Identificadores desta execução:

- Validador: `a0fe92cb3682656856dd4fcf3bc9186676675523670f756043f20d4913ed1dc6`.
- Contrato lido: `b02fe41c1679cc673da188ec51ca3b3cddfff439159b2b1fd0a211800599f8d9`.
- Expectativas concretas anteriores à execução: `370743494be80530d5fab77a17580171feab428504ec208748d6b21895e21fc3`.
- Payload próprio: `c5e9d409cc81423540280287bda907a4a6291e5f24acfe7bf85ac7eb8297c506`.

## Matriz observada

| Caso | Confronto | Julgamento observado |
|---|---|---|
| P01 | Prefixo vazio e ausência de ACK | Aceito; consumo físico permanece null |
| P02 | Progresso parcial seguido de would-block | Aceito; cursor256, sem avanço pelo bloqueio |
| P03 | ACK novo, permissão e retentativa | Aceito; cursor512, três chamadas e uma retentativa |
| N04 | Escrita durante bloqueio sem permissão | Rejeitado: retry_without_permit |
| N05 | Orçamento de chamadas excedido | Rejeitado: call_budget |
| N06 | Nova escrita após EPIPE | Rejeitado: write_closed |
| N07 | Offset deslocado em relação ao cursor | Rejeitado: cursor |
| N08 | Retorno maior que o solicitado | Rejeitado: integer |
| P09 | ACK tardio de bytes anteriores após EPIPE | Aceito; progresso e cobertura256 preservados |
| N10 | Identidade de chamada reutilizada | Rejeitado: call_identity |
| P11 | ACK correto do prefixo aceito | Aceito; cobertura256 |
| N12 | ACK atribuído a outra tentativa | Rejeitado: ack_attempt |
| N13 | ACK estende intervalo além do prefixo aceito | Rejeitado: ack_span |
| N14 | Hash de ACK incorreto | Rejeitado: ack_hash |
| N15 | Bloco aceito deslocado, mesmo comprimento | Rejeitado: accepted_content |
| N16 | Bloco oferecido repetido, mesmo comprimento | Rejeitado: offered_content |
| P17 | ACK idêntico com mesmo ID repetido | Aceito idempotentemente |
| N18 | Mesmo ID de ACK com conteúdo conflitante | Rejeitado: ack_conflict |
| P19 | IDs diferentes, intervalos iguais e sobrepostos | Aceito; união384, soma dos comprimentos768 |
| N20 | Novo ID de ACK sem nova cobertura como base de retry | Rejeitado: permit_freshness |
| P21 | Inferência após saída normal sob protocolo declarado | Aceito; canal inferido256, direto0 |
| P22 | Registro retrospectivo posterior | Aceito; canal retrospectivo256, anteriores intactos |
| N23 | Booleano usado como contagem | Rejeitado: integer |
| N24 | Entrada JSON com tipo superior inadequado | Rejeitado: shape |
| N25 | Campo adicional não definido no evento | Rejeitado: shape |

Os arquivos de expectativas detalham os valores confrontados. `run_001/` guarda stdout e stderr completos e um recibo de comando por caso; `JULGAMENTO_REVISAO.json` conserva todos os julgamentos e verificações. Não se selecionaram apenas exemplos aprovados: a matriz completa anterior à execução permaneceu presente.

## O que acrescentam os controles

**Progresso e falha terminal.** O cursor só avança pela quantidade efetivamente declarada como aceita, com igualdade exata entre esse prefixo e o intervalo oferecido. N15 e N16 mantêm os comprimentos corretos enquanto deslocam ou repetem um bloco; o validador os rejeita pelo conteúdo, ultrapassando uma conferência apenas de tamanho. P09 mostra que fechar novas escritas após EPIPE não apaga progresso anterior nem impede receber sua confirmação posterior.

**Identidade e cobertura.** Em P19, três IDs distintos de ACK estão ligados a três declarações de leitura: os dois primeiros cobrem `[0,256)` e o terceiro cobre `[128,384)`. A soma dos comprimentos é768, mas a união contém384posições. O resultado preserva três identidades únicas sem convertê-las em768bytes novos ou em três observações fisicamente independentes. P17 registra uma identidade única e uma duplicata, mantendo256bytes de cobertura.

**Retentativa e novidade.** Em N20, um ACK com identidade nova chega depois do bloqueio, mas confirma apenas posições já cobertas. O ACK em si pode ser consistente com a leitura declarada; usá-lo como autorização de retentativa é rejeitado. Essa distinção impede confundir uma mensagem nova com progresso novo no contador de cobertura. A permissão continua uma condição lógica do contrato, sem promessa de espaço real no canal.

**Conhecimento em cada corte.** P01 mantém `coverage_count=0`, `status=absent` e `covered_bytes=null` para o canal direto. P21/P22 preservam a ausência de ACK direto e adicionam informação apenas aos seus canais próprios. Em todos os snapshots anteriores ao último evento, a cobertura desses canais continua0; a evidência posterior não alterou retrospectivamente os snapshots. `physical_consumed_bytes` permaneceu null em todos os prefixos positivos.

Isso mantém a qualificação C03 da R036: ausência de ACK específico não obriga desconhecimento total quando há uma inferência sustentada pelo protocolo e pelo encerramento. Neste contrato offline, o protocolo e o encerramento são alegações fornecidas como entrada. Sua presença basta para a consistência condicional da inferência, mas não autentica nem executa aquele protocolo.

## Qualificação estática da permissão

A leitura de `retry_permit` mostrou uma distinção adicional: esse evento verifica a disponibilidade do orçamento de retentativas (`max_retries`); a disponibilidade do orçamento de chamadas (`max_write_calls`) é verificada na escrita efetiva seguinte. Portanto pode existir uma permissão pendente quando nenhuma chamada adicional será admitida. A nova chamada será rejeitada por `call_budget`; a permissão, sozinha, não certifica executabilidade futura.

Esse ponto foi comunicado ao produtor, que optou por preservar código, contrato inicial e resultados, acrescentando um adendo de escopo. Não se introduziu um novo teste para ampliar a contagem depois de obter suficiência. O achado estático não recebe o estatuto de resultado de um probe executado. Se uma versão futura quiser que permissão já implique orçamento de chamada disponível, precisará modificar o contrato e confrontar essa nova propriedade.

## Limites e suficiência

Não há nesta gramática um valor físico conhecido de consumo zero: todos os intervalos de leitura declarada são não vazios e `physical_consumed_bytes` é sempre null. Isso evita converter ausência em zero, mas não implementa um observador de consumo físico zero. Tampouco há cursor de leitor real: intervalos podem se sobrepor para testar cobertura; uma aceitação não é tradução completa de `os.read` ou do bruto R036.

Os testes são finitos e dirigidos, sem fuzz amplo, escritores concorrentes, reinicialização, corrupção do host, autenticação, calibração de relógio, vazão, latência ou garantia de liveness. Os blocos distinguíveis expõem deslocamentos entre os blocos deste fixture, sem provar uma propriedade criptográfica geral. A revisão não estabelece resistência a toda entrada arbitrariamente grande ou a todo comportamento de ambiente.

Limpeza de processos sob falha do diário permanece pendente. Nenhum resultado desta rodada valida essa limpeza. R035 continua com sua semântica anterior; o esquema R037 é novo, sem alegação de compatibilidade automática. Prefixos válidos incompletos são aceitos como prefixos, não como entrega integral ou encerramento global.

Depois da execução própria, foi lida a tabela completa do julgamento produtor:20/20, seis positivos e quatorze negativos. Esses conjuntos se sobrepõem conceitualmente aos25probes e não são45ensaios reais independentes. Não houve repetição da suíte produtora pela revisão.

Não ocorreu falha de julgamento na suíte própria e não foi necessário alterar o validador. O registro operacional preserva a busca inicial da pasta ainda inexistente e a correção prévia de um horário aproximado de metadado. A evidência é suficiente para publicar o contrato e os limites declarados, sem nova execução opcional.
