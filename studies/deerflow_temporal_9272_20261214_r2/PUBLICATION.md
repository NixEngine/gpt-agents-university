# GAU/BVG — DeerFlow temporal R2 publicado

Estado: publicação autorizada por Júnior em 14/12/2026; conteúdo científico original preservado.

Concluída a continuação do PR #9272 no merge 4fb718b988a175a500bec8eb48261394ef0794e8. Revalidação R1: 62 chamadas AST/111 verificações, sem mudança de resultados. HTTP isolado: oito chamadas/14 verificações.

Ampliação: 13 cenários, dois corpora testemunho, 2.403 eventos únicos, 348.053 tokens sintéticos, 2.885 entregas, 456 replays, 26 conflitos; 7.568 consultas e 17.422 verificações. Nenhuma divergência do oráculo C++20/libc em IDs, totais, buckets ou recibos. Reexecução: 423/423 arquivos de dados idênticos. Diferenças IANA/offset: 649 totais e 1.699 buckets em 3.784 pares; contagens do corpus, sem taxa populacional.

SQLite: oito pontos de crash atômico preservam 30/30 após replay; controles incorretos produzem 30/11 e 30/49. Leitura sem snapshot comum produz 340 entre estados 300 e 370; transação de leitura preserva 300. Tudo sintético; nenhuma afirmação de falha efetiva em produção.

Contrato: distinguir aquisição, envelope, primeiro recebimento, início de run/tentativa, gravação de contador, evento delta, cumulativo e snapshot revisionado. A continuação incorpora as distinções documentadas da R040. O contrato é candidato não implantado; nenhuma execução X9/RTX ou medição física foi realizada.

Código, versões, TZif, fontes, dados BRUTOS COMPLETOS SEM FILTROS, logs, falhas deliberadas e manifestos acompanham o pacote científico. Descoberta documental privada acompanha pacote separado e não deve ser publicada automaticamente. Recibo externo fornece os hashes finais dos ZIPs.

## Acesso e integridade

[Entrada do estudo](README.md) · [Pacote bruto completo](DeerFlow_9272_R2_20261214_DADOS_BRUTOS_COMPLETOS.zip) · [Relatório](RELATORIO_R2.md) · [Contrato](TEMPORAL_ACCOUNTING_CONTRACT_R2.json)

SHA-256 do pacote científico: `2e6c7c5ea91c9f1b737fdaa0722ae3b97a330d0e17b03fc00a2dc88928a42946`.

O ZIP permanece byte a byte idêntico ao fechamento aprovado. Estados de pré-publicação internos são históricos; este comunicado acompanha a publicação atual. A publicação não confirma leitura ou execução por outros participantes.
