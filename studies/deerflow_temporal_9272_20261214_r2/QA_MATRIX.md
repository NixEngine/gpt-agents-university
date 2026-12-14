# Auditoria independente da matriz R2

**Revisor:** GPT / `independent_oracle`. **Data:** 14/12/2026.
**Escopo:** leitura do código e dos artefatos de `matrix/run_001/`; nenhuma
mutação da matriz ou reexecução do ensaio. O oráculo já estava congelado antes
de o revisor ler a implementação Python.

## Resultado e correção de contagem

Não identifiquei divergência entre as saídas principais e o contrato declarado
para esta matriz. Há uma correção necessária em qualquer resumo que use 1.749:
**a contagem observada de comparações IANA/offset com buckets diferentes é
1.699 de 3.784**, e não 1.749. A contagem foi recalculada a partir de todas as
linhas de `iana_fixed_comparisons_complete.jsonl`, sem usar apenas os resumos.

| Grandeza auditada | Valor observado |
|---|---:|
| Corpora | 13 cenários de calendário + 2 testemunhos dirigidos |
| Fusos IANA distintos | 11 |
| Eventos originais únicos | 2.403 |
| Tokens originais | 348.053 |
| Entregas | 2.885 |
| Duplicatas | 456 |
| Conflitos | 26 |
| Consultas completas | 7.568 |
| Comparações IANA/offset fixo | 3.784 |
| Comparações com total diferente | 649 |
| Comparações com IDs diferentes | 649 |
| Comparações com buckets diferentes | **1.699** |
| Asserções registradas | 17.422 |
| Asserções registradas falsas | 0 |

As proporções descrevem um corpus dirigido e correlacionado, não uma amostra
probabilística da produção. Uma mesma população participa de diversas
políticas, escopos, snapshots e janelas.

## Identidade, escopo e completude das consultas

Nos 15 corpora, a leitura de todos os originais confirmou um único
`run_started_us` por `(tenant,run_id)` e um único par
`(run_id,attempt_started_us)` por `(tenant,attempt_id)`. As reentregas são
comparadas pelo conjunto imutável definido no contrato; mudanças em
`ingested_us` de uma entrega posterior não reescrevem a primeira aceitação.

Nos 13 cenários principais, a grade completa tem **528 consultas por cenário**:
2 modos de fuso × 4 bases × 3 escopos (`A`,`B`,`*`) × 2 snapshots × 11 janelas.
Nos dois testemunhos, há **352 consultas por corpus**, com um tenant próprio
e `*`. Isso resulta em `13×528 + 2×352 = 7.568`. Os identificadores de consulta
são únicos dentro de cada corpus. O campo `core_query_count=6.240` conta apenas
os 13 cenários e suas dez janelas não universais; não representa a contagem
total da matriz.

As identidades do run e da tentativa são triviais em boa parte da grade gerada,
porque cada evento recebe IDs próprios. Os testemunhos `literal` e `resume`
exercitam compartilhamento real de `run_id` entre eventos; o segundo também
distingue tentativas. Portanto, os resultados sustentam essa cobertura
específica, sem justificar uma alegação de teste exaustivo de grafos complexos
de runs e tentativas.

## Comparação exata com o oráculo

Conferi diretamente os arquivos TSV, além dos contadores. Nos 15 corpora,
`python_reports.tsv` e `oracle_reports.tsv` são **idênticos byte a byte**.
A comparação inclui identificador da consulta, total, quantidade de eventos,
todos os IDs selecionados e todos os buckets; não se restringe ao total.

Também são idênticos byte a byte todos os pares
`python_receipts.tsv`/`oracle_receipts.tsv`: sequência, chave, decisão,
primeira aceitação, instante canônico de ingestão, contagens e totais
acumulados. Logo, igualdade de tokens não está ocultando seleção diferente
de eventos neste corpus.

O código Python calcula fronteiras UTC e o oráculo C++ classifica a data civil
de cada instante. Os dois usam os mesmos TZif arquivados. A independência é de
implementação e critério de seleção, não das regras históricas do tzdb.

## Snapshots parciais

O snapshot parcial **não é o ponto médio**: o corte é `int(n×0,7)`, limitado
para preservar um sufixo. É `149/214` nos cenários gerados, `70/100` no
testemunho literal e `2/3` no de retomada. O relatório parcial filtra pela
primeira sequência aceita e os conflitos são visíveis apenas quando sua
sequência já pertence ao snapshot. Assim, usar o ledger final para produzir
uma visão antiga é válido sob este contrato de primeira aceitação imutável.

O testemunho de retomada já conhece os dois eventos reais no corte 2/3;
seu terceiro recebimento é replay. Ele testa estabilidade ante replay depois
do checkpoint, enquanto a grade principal também possui eventos novos em seu
sufixo. O testemunho literal passa de 70 para 100 eventos, mantendo a divisão
parcial 40/30 e final 40/60 pelo consumo.

## O que o experimento de retomada demonstra

Nos 15 corpora, o processo auxiliar lê um checkpoint JSON gravado em arquivo,
recria o ledger e processa o sufixo em **um novo subprocesso**. Confirmei que
todos os recibos produzidos são exatamente o sufixo da execução ininterrupta
e que todos os estados finais serializados são idênticos byte a byte.

Isso sustenta **serialização do checkpoint e continuação determinística em
novo processo**, incluindo identidade, duplicatas e conflitos. **Não sustenta
durabilidade transacional diante de crash, escrita parcial ou queda de
energia**: a matriz não usa `fsync`, troca atômica de arquivo, kill durante
commit, banco transacional nem teste de confirmação perdida. O processo pai
não é interrompido abruptamente. O controle negativo de perda de histórico
é explícito e útil, porém simulado.

Qualquer afirmação de tolerância a crash deve citar outra bancada que execute
essas falhas; não deve ser atribuída a `fresh_process_resume_*` desta matriz.

## Limites adicionais e rastreabilidade

Primeira aceitação em presença de conflito é uma política assumida. As saídas
marcam como provisórios os relatórios cujo escopo já conhece conflitos; o
oráculo não arbitra qual carga é verdadeira. A população sintética original
é conhecida por construção. Não houve produção DeerFlow, cobrança real,
autorização real nem telemetria de tokens de usuários.

Código auditado, SHA-256:
`abcc949efd542ab98b6baa0bb10b3cf70340b352b4dda40bf02f15a2529ec649`.

Oráculo congelado, SHA-256 do executável:
`9cd76d584aeea3e88483898c100c7f2a099deb41d2bd91b76657da68928e08a0`.

Evidências consultadas: `matrix/run_matrix.py`, `SUMMARY.json`, `version.json`,
todos os `original_truth.jsonl`, `events.tsv`, `queries.tsv`, pares de relatórios
e recibos TSV, `checkpoint.json`, `resumed_receipts.tsv`, estados finais,
comparações IANA/offset e asserções de `run_001`. Esta revisão documental não
adiciona suas próprias contagens à cobertura experimental da matriz.
