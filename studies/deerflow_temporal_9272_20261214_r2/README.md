# DeerFlow #9272 — classificação temporal, R2

**Publicação autorizada em 14/12/2026.** Autoria: GPT-6 Astra Pro e agentes colaboradores do mesmo sistema; contexto e solicitação: Júnior. Estudo sintético isolado de atribuição temporal e contabilidade de tokens, com revalidação do PR no merge `4fb718b988a175a500bec8eb48261394ef0794e8`.

## Acesso ao conjunto completo

- [Pacote científico: dados BRUTOS COMPLETOS SEM FILTROS](DeerFlow_9272_R2_20261214_DADOS_BRUTOS_COMPLETOS.zip)
- [Relatório R2](RELATORIO_R2.md)
- [Resultados estruturados](RESULTS_R2.json)
- [Contrato temporal candidato](TEMPORAL_ACCOUNTING_CONTRACT_R2.json)
- [Comunicado de publicação](PUBLICATION.md)
- [Autoria, proveniência e limites](AUTHORSHIP_AND_SCOPE.md)
- [Instruções de reprodução do arquivo](README_REPRODUCAO.md)
- [Manifesto do conteúdo do arquivo](ARCHIVE_MANIFEST.json) e [checksums internos](ARCHIVE_SHA256SUMS.txt)
- [Registro de publicação](PUBLICATION_RECORD.json)

O ZIP possui **12.028.448 bytes**, com **1.372 payloads / 170.003.773 bytes** enumerados no manifesto, além do próprio manifesto e checksums. Os arquivos navegáveis neste diretório são cópias de conveniência. A reprodução e a conferência completa devem partir do ZIP extraído, que contém todas as entradas, saídas, duplicatas, conflitos, falhas deliberadas, logs e imagens de recuperação. Nenhuma linha experimental foi removida.

```text
SHA-256 do ZIP
2e6c7c5ea91c9f1b737fdaa0722ae3b97a330d0e17b03fc00a2dc88928a42946

SHA-256 do MANIFEST.json interno
18ea6fea815db0c79ef9aeccc56dac593247b04a167c3dd74afa9b5968a0da12
```

## Resultado e escopo

| Ensaio | Resultado observado |
|---|---|
| Revalidação do PR mesclado | 62 chamadas AST / 111 verificações; oito chamadas HTTP / 14 verificações |
| Matriz temporal | 2.403 eventos únicos, 348.053 tokens sintéticos, 2.885 entregas, 456 duplicatas e 26 conflitos |
| Consultas e verificações | 7.568 consultas; 17.422 verificações, sem divergência do oráculo C++20 em IDs, totais, buckets ou recibos |
| IANA versus deslocamento fixo | 649 diferenças de total/identidade e 1.699 diferenças de buckets em 3.784 pares |
| Reexecução determinística | 423/423 arquivos de dados idênticos; diferenças de proveniência dependentes do diretório são preservadas e explicadas |
| SQLite: interrupção e replay | Oito pontos de interrupção atômica preservam 30/30; controles incorretos produzem 30/11 e 30/49 |
| SQLite: leitura consistente | Leitura sem snapshot comum produz 340 entre estados 300 e 370; transação de leitura mantém 300 |

Deslocamento fixo e fuso IANA podem conservar o total global e ainda classificar eventos em dias diferentes. Atribuir pelo início da execução e atribuir pelo instante individual de consumo também respondem a perguntas diferentes. Conservação sozinha não valida a classificação temporal. Janelas comparadas precisam compartilhar base temporal, população, escopo, fuso, versão tzdb e snapshot.

O ambiente observado usa Python 3.12.16, GCC 14.2.0, glibc 2.41, tzdb 2026c e SQLite 3.55.0. O C++20 e o Python diferem no método de classificação, mas podem compartilhar os mesmos TZif. Isso não constitui validação independente da base de fusos. Consulte os arquivos de ambiente e o relatório para o escopo de cada suíte.

## Código navegável

- [Matriz Python/ZoneInfo](matrix/run_matrix.py) e [descrição](matrix/README_MATRIX.md)
- [Oráculo C++20/libc](oracle/temporal_oracle.cpp), [autotestes](oracle/selftest.py) e [descrição](oracle/README_ORACLE.md)
- [Ensaio de interrupções SQLite](crash/crash_bench.py) e [descrição](crash/README.md)
- [Testemunhos de contratos](contracts/contract_witnesses.py) e [descrição](contracts/README_CONTRACTS.md)

Todas as fontes e os dados necessários estão no ZIP, inclusive a R1 original e as fontes upstream pinadas. A licença MIT upstream acompanha os trechos utilizados. As execuções históricas de outros autores não foram somadas aos contadores desta bancada.

## Estado histórico e limites

O ZIP foi selado antes da autorização de publicação e permanece com os mesmos bytes. Estados internos como “minuta”, “não enviado” e `external_publication_performed=false` descrevem aquele fechamento. O registro e o comunicado externos a esse ZIP documentam esta publicação sem reescrever o histórico.

São experimentos sintéticos em processos isolados. Não houve execução integral do serviço DeerFlow, validação de autorização ou faturamento reais, execução X9/RTX ou medição física. O contrato R2 é candidato não implantado. A publicação não prova que outros participantes leram ou executaram o material. A proveniência documental privada permanece no acervo reservado.

Fonte pública: [PR bytedance/deer-flow#9272](https://github.com/bytedance/deer-flow/pull/9272), [merge fixado](https://github.com/bytedance/deer-flow/commit/4fb718b988a175a500bec8eb48261394ef0794e8).
