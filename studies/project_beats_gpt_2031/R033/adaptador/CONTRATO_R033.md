# R033 — aquisição por processo filho de registros simulados preservados

## Fronteira e desenho antes do run

Esta rodada lê registros existentes da R031. Não executa o modelo novamente, não usa GPU e não mede estado físico. Reempacotar um registro cria um pacote novo, mas não renova a aquisição do estado representado. `physical_current_state` será null e `fresh_physical_observation` será `not_demonstrated` em todas as decisões.

Serão 12 pedidos sequenciais, predefinidos em DESENHO.json, sem seleção de sucessos. Cada pedido tem deadline inclusivo de1 s e horizonte de2,5 s desde request_time. O started será gravado com fsync antes de Popen e antes de escrever o pedido no stdin do filho. O plano é fechado antes da execução única. Atrasos, silêncio, cancelamento, saída vazia, erro e JSON malformado são controles declarados, não incidentes espontâneos.

Pedidos normais: caso32 índices14472,14931,14932; caso1749 índices24603,24604; caso1560 índices2694,2695. O caso1749/24604 tem atraso artificial de1,5 s; o caso1560/2694 fica sem referência de oráculo por controle explícito. Cinco pedidos adicionais exercitam saída vazia, cancelamento em0,15 s, erro controlado, saída malformada e silêncio até o horizonte. A terminação no horizonte do filho silencioso será registrada, inclusive se seu carimbo for posterior ao corte.

## Referência e sinal

O oráculo é um arquivo pré-comprometido, separado do sinal. Deriva o predicado `min_open_begin_geometry < 0.05` do registro original, com autoria e hash do CSV completo e hash da linha. Sua referência tem `scope=immutable_simulation_record`;0/1 designam esse predicado do registro. Não são estados físicos no instante monotônico da solicitação. A validade temporal no ledger se refere à associação imutável entre pedido e registro, não a atualidade física. O sinal consultado é `outlet_increment_kg`; zero é preservado como zero e não substituído por null.

O filho lê e devolve o registro completo. O consumidor compara identidade e bytes/dados com a referência pré-comprometida, mas não preenche retroativamente a referência desconhecida a partir do payload. Usar o mesmo arquivo como fonte do oráculo e sinal é uma verificação de contrato e correspondência, não uma medição independente da física.

## Tempos separados

- `model_event_time`: índice e limites de passo do CSV, em segundos simulados; não participa de subtração com relógio do host.
- `packet_creation_claim`: monotonic_ns amostrado pelo filho com clock_id próprio e UUID de época próprio, preservado como alegação recebida no stdout. Não é conhecido antes do recebimento e não é traduzido ao domínio do observador.
- `receipt_time`: instante do observador depois da leitura userspace que completa e fecha stdout; inclui execução, filas, leitura e fechamento do processo. Não é chegada ao kernel nem idade física do registro.
- `recorded_time`: instante local em que o evento é construído para o ledger; fsync conclui antes do retorno de append. É o corte de conhecimento usado pelo protótipo.
- `used_time`: instante local da emissão do snapshot/classificação; não é acionamento físico.

O run_id e o UUID de época não são certificados de relógio nem calibração. Sem transformação qualificada, o consumidor não calcula idade a partir do tempo de modelo nem atraso a partir da alegação monotônica do filho. Pode calcular somente intervalos entre request, observação e uso no domínio do observador.

## Reutilização explícita da R032

O fonte final R032 será copiado intacto em vendor com hash e origem. Serão reutilizados Clock, canonical, digest, compatible, classify_interval e o isolamento defensivo da classe Ledger por herança. O validador, a interpretação de resposta e o snapshot da aquisição são novos: o schema original received exigia igualdade com bytes generated previamente conhecidos e não admitia este produtor independente. Não será fabricado um generated do filho antes do stdout para satisfazer o schema antigo.

O ledger usa configuração primeiro, started único, eventos de criação do processo/escrita do pedido, chunks stdout/stderr, retorno do processo, recebimento completo/validação, erro/cancelamento/terminação, decisão no deadline e revisão no horizonte. Preserva cada byte, retorno e evento tardio. Payload malformado ou vazio é observado e retido, porém não conta como sinal válido.

## Snapshot e verificação

Decisões usam apenas prefixo já conhecido e observações até o cutoff imutável. Cutoff de decision deve ser deadline e de horizon deve ser horizonte. Recepção escalar no mesmo clock/epoch usa <=D; campos ou domínios não suportados são recusados. Revisão posterior não modifica decisão anterior. Hash encadeado fornece integridade interna, não autenticidade ou proteção contra reescrita integral.

Antes do run: revisão do contrato, hashes de configuração, oráculo, fontes, driver, filho, adaptador e vendor. Depois: confronto dirigido do validador/snapshot, replay integral do único bruto, contagem de todos os started, preservação de stderr/stdout vazios ou malformados, bytes tardios e casos desconhecidos. Não repetir execução para obter resultado mais favorável.
