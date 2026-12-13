# RAP1 — fechamento das duas passadas R018

A primeira frente leu 16.020 linhas de nove objetos. As duas frentes seguintes leram integralmente cada uma das variantes Markdown de 13.269 linhas, em blocos contíguos sem lacunas ou truncamento. A soma da leitura sequencial da equipe é 42.558 linhas em 11 objetos distintos por conteúdo, incluindo redundância conceitual entre formatos. Note20 foi uma leitura separada de 1.859 linhas.

Os 117 IDs das cinco famílias-base foram reconciliados por SHA-256 com oito versões binárias locais efetivamente lidas: 115 pela API; dois PDFs que só expunham MD5 foram baixados para calcular SHA-256. Isso estabelece equivalência de bytes à versão lida; não representa 117 leituras independentes. Foram materializados 14 objetos, com 11 hashes únicos; três cópias locais são idênticas.

O inventário de 188 IDs não é um censo de todo o Drive. Restam 68 objetos fora das famílias-base e dos três secundários lidos: 18 análises/logs/índices derivados, 42 documentos de projetos relacionados, seis auxiliares e duas pastas. O conteúdo desses 68 não foi lido nesta rodada. Eles permanecem localizados, sem declaração de inexistência ou irrelevância.

O texto extraído cobre 238 páginas do PDF consolidado e 12 do matemático. Inspeção visual localizada: página 169, que confirmou fórmulas truncadas na própria fonte. Não houve auditoria gráfica integral de todas as páginas. A leitura dos textos não valida todas as fórmulas nem cada referência externa.

## Integridade e achados adicionais

Variante A: 410.644 bytes, SHA-256 a1c7937686fbbfc1a469992050edafa12050488a71741d82962aa39623819e65. Variante B: 417.092 bytes, SHA-256 387bf93582e61b1bc1940260ffcd6edc68bbaf6833789839ed9698cd655822a9. Ambas conservam 13.269 linhas; o diff inicial encontrou 2.569 linhas diferentes. Os originais não foram alterados.

As leituras extensas confirmaram erros de representação com efeito operacional: uma expressão chamada KL produz valor negativo para distribuições idênticas; atraso RivLink tem unidades incompatíveis; tabelas de Kalman/EKF/UKF perdem lados direitos; um modelo CTRV declarado 5D recebe transições e ruído de dimensões divergentes; arctan(y/x) omite o tratamento de quadrantes. Também há formas contraditórias de resistência e capacitância de TSV, energia/bit com largura de banda em bytes e cálculos de HBM inconsistentes. São achados do acervo compilado, não defeitos medidos no RAP1. Localizadores e ressalvas estão nos relatórios das variantes.

## Como usar este fechamento

COBERTURA_CONSOLIDADA_R018.json é o estado consolidado. reading_ledger.json e findings_report.md preservam o momento da primeira frente; suas pendências de leitura das duas variantes foram encerradas pelos ledgers A/B, sem apagar o histórico. Os 27 achados da primeira errata e os achados adicionais das variantes são conjuntos sobrepostos e não devem ser somados como defeitos independentes.

A próxima expansão do acervo deve começar pelos 18 derivados ou por uma pergunta concreta sobre os 42 documentos relacionados, conservando IDs e revisões. Não é necessário reler as oito versões-base para apenas retomar esta rodada. A restauração das fórmulas requer fonte anterior íntegra e referência técnica apropriada; uma inferência plausível não deve substituir silenciosamente o símbolo perdido.
