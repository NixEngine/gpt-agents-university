# Oráculo independente de classificação temporal — C++20 v1.0.0

Autoria: GPT, agente `independent_oracle`, coordenado pela GPT para Júnior.
Data de autoria: 14/12/2026. O agente não leu a implementação Python da bancada.

## Interface

```sh
c++ -std=c++20 -O2 -Wall -Wextra -Werror -pedantic temporal_oracle.cpp -o temporal_oracle
./temporal_oracle events.tsv queries.tsv oracle.tsv receipts.tsv
```

Para fixar os bytes temporais, exporte `TZDIR` para o diretório raiz dos TZif
arquivados antes da execução. O programa abre diretamente o arquivo TZif e usa
`TZ=:/caminho/absoluto/do/fuso`; um nome inexistente é erro, sem fallback
silencioso para UTC. Na ausência de `TZDIR`, utiliza `/usr/share/zoneinfo`.

Os offsets de `FIXED:+330`, por exemplo, significam UTC+05:30: positivo a leste
de UTC. Isso não adota a convenção de sinal inverso de
`Date.getTimezoneOffset()` do JavaScript. O adaptador do produto precisa
traduzir sua convenção explicitamente.

### Entradas

`events.tsv`, cabeçalho exato, tabulações, timestamps inteiros em microssegundos
desde a epoch UTC:

```
seq event_id tenant run_id attempt_id run_started_us attempt_started_us consumed_us ingested_us tokens
```

Os espaços acima representam tabulações. `seq` é a ordem de chegada, única.
O arquivo pode chegar fora de ordem; o oráculo ordena por `seq`. Quantidades são
inteiros de 64 bits não negativos. Identificadores não podem conter vírgulas,
tabulações, quebras de linha ou estar vazios.

`queries.tsv`, também separado por tabulações:

```
query_id tenant zone policy start_date end_date snapshot_seq
```

`tenant=*` consulta todos os escopos. `zone` é um nome IANA ou `FIXED:<minutos>`.
As políticas são `run_start`, `attempt_start`, `consumed` e `ingested`.
Datas são ISO `YYYY-MM-DD`; a janela é `[start_date,end_date)`. Só participam
eventos cuja primeira entrega aceita tem `seq <= snapshot_seq`.

### Decisões de ingestão

A identidade interna é o par `(tenant,event_id)`, sem concatenação ambígua.
A primeira entrega aceita fixa a carga imutável e `ingested_us` canônico.
A carga inclui identidade, run, tentativa, os três timestamps de origem e
tokens. `seq` e `ingested_us` da nova entrega são metadados do transporte:

- Carga idêntica, mesma identidade: `duplicate`, sem alteração do ledger.
- Carga distinta, mesma identidade: `conflict`, mantida em quarentena no recibo;
  não sobrescreve a primeira carga.
- Mesmo `event_id` em outro tenant: evento diferente e elegível.
- Mesmo instante e quantidade em outro evento: evento diferente e elegível.

Não se presume que esta política de precedência por primeira aceitação seja a
única possível. Ela é o contrato explícito testado nesta bancada. Correções
legítimas precisam de identidade/revisão própria; o oráculo não as inventa.

### Saídas completas

`oracle.tsv` contém `query_id,total,count,event_keys,buckets`.
`event_keys` apresenta `tenant:event_id` em ordem lexical; esta apresentação
não é usada como chave interna. `buckets` apresenta `YYYY-MM-DD=quantidade`.
Um bucket com evento de zero tokens é preservado, assim como sua contagem.
Um bucket sem eventos é omitido. Todos os eventos selecionados são listados.

`receipts.tsv` contém todas as entregas e o estado após cada uma:
`seq,event_key,status,accepted_seq,canonical_ingested_us,unique_count,unique_tokens,duplicate_deliveries,conflicting_deliveries`.

## Independência do método

O programa não recebe nem calcula fronteiras UTC a partir das datas de consulta.
Para cada evento elegível ele converte o instante atribuído diretamente para a
data civil, usando `localtime_r` da libc; compara então a data com a janela.
Offsets fixos usam `gmtime_r` após adição inteira de segundos.

Essa abordagem é diferente de uma implementação que calcula duas fronteiras
UTC com `ZoneInfo` e aplica um predicado sobre timestamps. Pode detectar
diferenças no cálculo da fronteira, na política temporal, na identidade, na
conservação, na abrangência por tenant e no snapshot. O uso de floor matemático
antes de converter microssegundos também é testado em `-1 µs`, evitando a
atribuição incorreta à epoch causada por truncamento em direção a zero.

O compartilhamento do mesmo TZif é deliberado: fixa a regra histórica para
comparar os algoritmos. **Não é uma validação independente das regras do tzdb
nem da legislação histórica de fusos.** Também não demonstra completude da
telemetria recebida, ocorrência de consumo real, autorização, cobrança, execução
de workers ou ausência de defeito em produção.

## Autoteste executado

`python selftest.py` compilou o programa com GCC 14.2.0 e glibc 2.41, sem avisos.
Saída: **32/32 verificações**, **29 consultas**, **18 entregas**, **15 eventos
únicos**, **418 tokens**, **2 duplicatas** e **1 conflito**.

Os valores esperados das consultas são constantes manuais no script; o Python
só converte strings UTC para microssegundos com `calendar.timegm`. Ele não
importa `zoneinfo`, não calcula datas locais esperadas a partir do oráculo e não
importa código da bancada principal.

Os casos incluem microssegundo anterior à epoch, isolamento de tenant,
quarentena de conflito, replay após nova meia-noite, snapshot anterior à chegada,
os dois contraexemplos de Nova York, as duas ocorrências da hora repetida,
São Paulo com 40/60 tokens separados pela meia-noite, zero explícito, o dia
omitido de Apia e a mudança de meia hora em Lord Howe.

Os arquivos integrais de entrada, saída, valores esperados, recibos, asserções,
comandos, stdout, stderr e hashes dos TZif usados estão em `selftest_output/`.
Para reproduzir sem sobrescrever o histórico, copie este diretório de código
para um novo diretório e execute o autoteste nessa cópia. As execuções da matriz
principal devem usar caminhos de saída novos.

## Limites de escopo

- O processo é sequencial; `TZ` é estado global da libc. Não usar esta classe
  sem sincronização em um processo multithread que altere simultaneamente `TZ`.
- A política `ingested` usa a primeira aceitação canônica e não o instante de
  cada reentrega. É preciso preservar esta distinção ao comparar implementações.
- Uma consulta pode reler uma versão antiga por `snapshot_seq`; é necessário
  que esse número continue se referindo ao mesmo log imutável.
- Tokens negativos/correções compensatórias não fazem parte deste contrato.
- Os offsets fixos suportados ficam entre −24 h e +24 h; o corpus real usa
  deslocamentos civis mais estreitos. Datas devem ter ano entre 0000 e 9999.
- As validações do parser são guardas auxiliares, não uma suíte de fuzzing.
- Os instantes dos tokens sintéticos são conhecidos por construção; nenhuma
  série temporal individual é inferida a partir de um total agregado real.
