# DeerFlow #9272 — matriz temporal R2

Autoria: ChatGPT, subagente `/root/continuity_review`, sob coordenação de `/root`, em 14/12/2026.
Versão do código: `deerflow9272-matrix-r2.1.0`. Seed: `927220261214`.

## Resultado executado

Duas execuções completas terminaram com código 0. A primeira preserva:

- 13 corpora temporais isolados e 2 testemunhos adicionais.
- 2.403 eventos únicos, 348.053 tokens sintéticos.
- 2.885 entregas: 2.403 originais, 456 reentregas idênticas e 26 conflitos.
- 6.240 consultas do desenho principal; 7.568 consultas no total, incluindo universo e testemunhos.
- 7.568 comparações integrais contra o oráculo C++20, sem divergência.
- 2.885 recibos de ingestão comparados integralmente, sem divergência.
- 17.422 verificações dirigidas, todas aprovadas.
- 15 retomadas em processos novos, restaurando estado persistido e conferindo recibos e estado final.
- 101 histórias completas, com 100 tokens unitários cada, que compartilham o mesmo agregado de execução e têm 101 divisões diárias distintas.

A segunda execução repetiu os mesmos dados em diretório distinto: **423/423 arquivos de dados e saídas foram idênticos byte a byte**. Os 31 arquivos restantes são comandos com caminhos absolutos de execução e seus manifestos; suas diferenças foram explicitamente classificadas, não ocultadas. Todas as 454 comparações estão em `DETERMINISTIC_REPLAY.json`.

Essas contagens são verificações dirigidas e correlacionadas, não estimativas de confiabilidade estatística.

## Matriz

Cada corpus principal tem 177 eventos originais: 130 pseudoaleatórios, 39 sondas ao redor de 13 meias-noites (−1 µs, exatamente, +1 µs), e 8 identidades de evento repetidas em outro tenant. O identificador completo é o par `(tenant,event_id)`; os 8 pares com o mesmo event_id em tenants distintos contam separadamente. Acrescentam-se 35 reentregas e 2 conflitos por corpus.

Os cenários cobrem Nova York no início e fim do horário de verão de 2026; Berlim; Lord Howe; São Paulo em 2018 e 2026; Apia em 2011/2012; Kathmandu em 1985/1986; Chatham; Troll; Casablanca; Monrovia em 1972; e UTC antes de 1970.

Por corpus principal:

`2 modos de fuso × 4 bases × 3 escopos × 2 snapshots × 10 janelas = 480 consultas`.

Os modos são IANA e offset fixo capturado na meia-noite final da data âncora. Offsets fixos são minutos positivos a leste de UTC, não o sinal de `Date.getTimezoneOffset()`. As bases são `run_start`, `attempt_start`, `consumed` e `ingested`. Os escopos são A, B e sua união `*`. Os snapshots são aproximadamente 70% das entregas e a totalidade.

As janelas são dia, dia anterior, dois dias, 7/30/90 dias, esquerda [−10,−3), direita [−7,0), união [−10,0) e interseção [−7,−3). “Direita” e “semana” são intencionalmente equivalentes. As consultas adicionais de universo [1900,2100) verificam conservação entre todas as bases.

Cada corpus tem seus próprios `events.tsv` e `queries.tsv`, sem mistura dos eventos de outro cenário. As fontes de verdade e todas as entregas são conservadas em JSONL, incluindo IDs de transporte e natureza original/replay/conflito.

## Semântica e relógios

O Python calcula os limites UTC de duas meias-noites civis usando `zoneinfo.ZoneInfo`, aplica `inicio <= instante < fim` em microssegundos inteiros, e agrupa os eventos selecionados por data local. Não usa timestamp float. Os fusos TZif utilizados e `tzdata.zi` estão arquivados; versão observada **2026c**. Python **3.12.16**, glibc **2.41**.

O oráculo C++20 é um executável externo da frente `independent_oracle`. Ele converte cada instante em data civil com a libc e compara a data diretamente com os limites de calendário, sem receber as fronteiras UTC calculadas pelo Python. Ambas as implementações usam os mesmos TZif arquivados. Isso fornece independência de método, não independência da base histórica de fusos nem da família de modelo que escreveu as duas implementações.

A primeira aceitação fixa os metadados do evento e sua chegada canônica. Uma reentrega com o mesmo vínculo imutável é duplicata. Uma reentrega conflitante é conservada em quarentena e não sobrescreve o evento aceito. Os relatórios com conflitos já observados no escopo são marcados `provisional_due_to_conflict=true`. A coincidência com a verdade construída dos fixtures não transforma essa política em prova da verdade de telemetria real.

O tempo `ingested` é a primeira chegada aceita, não a chegada da última cópia. Os snapshots são sequências de um log imutável, separados das datas consultadas. O snapshot final pode conter chegadas ocorridas após o fim de uma janela histórica: essas consultas são retrospectivas. Uma janela só é comparada com outra sob o mesmo snapshot, base, timezone e escopo.

Runs e tentativas possuem IDs únicos no núcleo aleatório. Quando o ID se repete, seu início é estável; isso é verificado. Os dois testemunhos adicionais exercitam eventos efetivamente associados a uma mesma execução.

## Resultados que mostram por que conservação não basta

Todos os controles de conservação e consistência interna passaram **nos dois modos de fuso**. Isso não faz do offset fixo uma reprodução correta do calendário IANA histórico.

Na consulta de consumo individual, escopo completo, snapshot final e janela de 7 dias:

| Corpus | IANA | Offset fixo na âncora | Diferença fixo − IANA |
|---|---:|---:|---:|
| Nova York, novembro de 2026 | 14.174 | 13.864 | −310 |
| Nova York, março de 2026 | 17.751 | 17.930 | +179 |
| Berlim | 12.328 | 12.070 | −258 |
| Lord Howe | 13.345 | 12.984 | −361 |
| São Paulo, 2018 | 15.671 | 15.712 | +41 |
| Apia | 15.783 | 17.562 | +1.779 |
| Kathmandu | 18.505 | 18.621 | +116 |
| Chatham | 15.290 | 15.417 | +127 |
| Troll | 15.241 | 15.601 | +360 |
| Casablanca | 15.883 | 16.056 | +173 |
| Monrovia | 13.573 | 14.052 | +479 |
| UTC antes de 1970 | 16.620 | 16.620 | 0 |
| São Paulo, 2026 | 16.780 | 16.780 | 0 |

Os valores são resultados dos fixtures desta matriz, não números de usuários ou de produção. Todas as comparações, incluindo as concordantes, estão em `iana_fixed_comparisons_complete.jsonl` por corpus.

### Meia-noite e bases de atribuição

O testemunho `literal` contém exatamente 100 eventos de um token. Quarenta consumos precedem a meia-noite de São Paulo em 15/12/2026 e sessenta a sucedem. A execução iniciou antes da meia-noite.

- Por consumo individual: **40 no dia anterior, 60 no seguinte**.
- Pelo início da execução: **100 no dia anterior, 0 no seguinte**.
- O total do universo permanece 100 nas duas bases.

O testemunho `resume` contém 100 tokens em uma tentativa antiga e 70 em nova tentativa da mesma execução. Na data atual, `attempt_start` e `consumed` atribuem 70; `run_start` atribui 0. Todos conservam 170 no universo. A reentrega tardia dos 100 antigos não adiciona tokens.

A matriz também conserva controles deliberadamente errados: perda do histórico de identidade após reinício aceita um replay como novidade; limites fechados contam eventos da meia-noite compartilhada nas duas janelas; somar todas as entregas trata replays e conflitos como consumo adicional. As entradas e saídas desses controles estão registradas.

### Não identificabilidade

`nonidentifiability_all_101_histories.jsonl` preserva 101 séries completas de eventos unitários. Todas têm agregado 100 e mesmo início de execução, mas o consumo no dia anterior vai de 0 a 100. Assim, total e início da execução, isoladamente, não determinam a divisão por instante de consumo. Não se reconstruíram timestamps reais a partir de um agregado.

## Reprodução

Exemplo a partir do diretório da entrega, com um destino novo:

```sh
python3 matrix/run_matrix.py --out matrix/nova_execucao --oracle oracle/temporal_oracle --tz-source matrix/run_001/tzdb
```

O comando recusa destinos existentes. Para recompilar o oráculo, seguir `oracle/README_ORACLE.md`. Cada execução abre 15 subprocessos reais de retomada e 15 processos do oráculo. Todos os stdout, stderr, comandos e códigos de retorno ficam preservados.

`revision_001_run_matrix.py` conserva os bytes da primeira versão executada. A primeira execução teve sucesso; não houve correção de expectativa após observação de falha. Uma tentativa de gravar o código em chamada longa foi abortada antes do despacho por chegada de mensagem; não alterou arquivo nem iniciou ensaio. O código foi então gravado em quatro blocos e executado.

## Limites

A matriz não importa o DeerFlow, não executa modelo, não emite cobrança nem aciona X9 ou GPU. Ela exercita um contrato sintético complementar à execução das funções reais do PR, conduzida pela outra frente. Nenhum resultado comprova completude de telemetria real, validade física do carimbo, autorização ou efetividade da execução.

Monrovia exercita offset histórico com segundos; Kathmandu e Lord Howe impedem reduzir todas as mudanças a uma hora; Troll inclui salto de duas horas e Apia mudança de dia civil. Os dados fixados refletem tzdb 2026c. Alterar essa versão pode mudar resultados históricos e deve criar uma execução própria, com recibo.

