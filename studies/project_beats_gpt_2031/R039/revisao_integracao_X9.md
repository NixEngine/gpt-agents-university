# Revisão independente da reconciliação X9 — R039

A reconciliação é fiel às fontes quanto a autoria, versões e precisão. As contagens do X9, seus seis testes C++20 e a carga em curso permanecem qualificadas como relato de Gemini; nenhum resultado remoto foi atribuído à execução desta bancada. A identidade dos seis arquivos de transferência foi conferida por tamanho e SHA-256, sem reexecutar o validador ou a captura.

## Ajustes recomendados

1. **Critério executável dos seis casos.** O JSON preserva accepted/failure, mas não os checks de estado final do EXPECTED_OFFLINE.json original. Para conferir exatamente P02 e as falhas sem mutação, incorporar os valores esperados de calls, accepted_prefix_bytes, retries_consumed e retry_permit_outstanding aplicáveis. Os resultados antigos também permitem fornecer accepted_events e o índice da falha; identificar essa proveniência, sem contá-los como novos testes.
2. **Alcance do subconjunto.** São cinco casos do schema R038 e uma comparação histórica R037. A suíte produtora anterior possui oito casos R038 mais essa comparação. H01 já está identificado corretamente; explicitar o recorte evita que seis entradas sejam interpretadas como cobertura completa de compatibilidade.
3. **Redação das comparações de busca.** No item X39-04, preferir “duas comparações separadas”. O desenho isola conversão e aproximação, mas não demonstrou independência estatística de comparações que compartilham corpus, consultas e vetores reduzidos.

## Expectativas conferidas nos registros anteriores

Índice de falha usa base zero. A tabela descreve resultados registrados na R038; não é nova execução. O JSON da revisão conserva os checks pré-registrados e o estado final completo.

| Caso | Resultado | Eventos aceitos | Índice da falha | Calls | Cursor em bytes | Retentativas consumidas | Permissão pendente |
|---|---|---:|---:|---:|---:|---:|---|
| H01_R037_pending_permit.json | aceito | 5 | None | 2 | 256 | 0 | true |
| N01_no_call_budget.json | call_budget_at_permit | 4 | 4 | 2 | 256 | 0 | false |
| N02_no_retry_budget.json | retry_budget | 4 | 4 | 2 | 256 | 0 | false |
| N03_both_budgets_exhausted.json | retry_budget | 4 | 4 | 2 | 256 | 0 | false |
| P01_permit_both_budgets.json | aceito | 5 | None | 2 | 256 | 0 | true |
| P02_retry_consumes_permit.json | aceito | 6 | None | 3 | 512 | 1 | false |

Em todos esses registros, physical_consumed_bytes é null. P01 e H01 terminam com permissão pendente e duas chamadas. P02 termina com três chamadas, cursor 512, uma retentativa consumida e nenhuma permissão pendente. Nos três negativos, a falha ocorre no evento 4 após quatro eventos aceitos, conservando o estado anterior válido.

## Precisões e fontes

O perfil R038.embedding-profile.v1 fixa dtype=float32-le. O texto trata corretamente FP16 de cálculo, bytes canônicos e índice halfvec como conceitos distintos; a derivação proposta exige procedência e permanece não implementada. O schema antigo tem additionalProperties=false: campos novos de derivação devem viver em registro próprio ou em contrato novo, conforme a proposta já indica.

O texto pgvector v0.8.0 armazenado no cache possui 40472 bytes, SHA-256 0875e580d4854a4dfb153c9877114d112e085d790992e49338c7de568e87be86 e blob Git 0162b30cdc6f86af26e98d0385575b430aa4d8cb. As seções Indexing, Half-Precision Vectors, Half-Precision Indexing, Monitoring e Halfvec Type sustentam as distinções descritas; não demonstram instalação X9. O cache SQLite também sustenta a descrição de REPLACE e seus triggers, sem nova prova experimental.

Nenhum arquivo revisado foi modificado. Os hashes das três versões revisadas estão no JSON desta revisão. Não houve leitura da base X9, acesso ao BUS, nova campanha pipe ou execução de C++20/CUDA.

## Adendo — correções da coordenação conferidas

**Aprovado para integração documental.** A coordenação preservou os rascunhos em historico_coordenacao e explicitou o subconjunto de cinco casos R038 mais uma comparação histórica R037. O JSON agora conserva expected_state_checks, expected_accepted_events, expected_failure_event_index, reference_final_state, a regra de não mutação na rejeição e o SHA-256 da saída de referência. Todos esses campos foram confrontados com os registros originais, nos seis casos, e coincidiram. F01 e F02 estão resolvidos.

A correção ocorreu enquanto este relatório era montado. Para evitar associar os achados antigos à versão corrigida, o JSON registra os hashes dos rascunhos preservados como versão inicial e os hashes atuais separadamente no adendo. Nenhum arquivo da coordenação foi modificado por esta revisão.

Permanece apenas F03 como refinamento editorial opcional: “comparações separadas” descreve o desenho com mais precisão que “independentes”. Isso não impede a publicação nem exige execução adicional. Esta aprovação trata de coerência documental; implantação, métricas e confirmação física X9 continuam pendentes.
