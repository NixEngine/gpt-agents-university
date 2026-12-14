# Adendo de escopo ao contrato R037

Registrado após a revisão independente, sem alterar o contrato prévio, código, fixtures ou resultados.

## Permissão e dois orçamentos

No contrato inicial, a expressão “orçamento disponível” no parágrafo de `retry_permit` refere-se ao orçamento de retentativas `max_retries`. A versão executada verifica esse orçamento ao emitir uma permissão; o orçamento geral `max_write_calls` é verificado na chamada de escrita efetiva.

Consequência: um prefixo pode ser aceito com uma permissão pendente mesmo quando a próxima escrita seria rejeitada por `call_budget`. A permissão não garante que a tentativa ainda caiba em todos os demais critérios do contrato. Não há ultrapassagem do limite de chamadas: a escrita continua sendo rejeitada quando esse limite foi alcançado.

Essa distinção foi apontada pela revisão estática. Não foi tratada como prova de disponibilidade real do canal, nem motivou novo ensaio. Um contrato futuro poderá exigir orçamento conjunto já na emissão da permissão; essa regra adicional não está implementada aqui.

## Evidência e zero

As coberturas são contagens de posições do payload sustentadas por cada tipo de registro, não volume cumulativo realmente lido. Cobertura direta zero significa que nenhum intervalo foi validado nesse canal de evidência. O estado desse canal é `absent`, com valor de evidência `null`; `physical_consumed_bytes` permanece `null` em toda a versão R037. Não há representação de medição física de consumo zero neste esquema.

## Escopo do contador de campanhas

`new_process_campaigns: 0` em `run_001/JULGAMENTO.json` significa que não foi criada campanha de produtor/leitor, como a R036. A suíte executou **20 invocações locais da CLI Python do validador**. Essas execuções calculam julgamentos offline dos documentos sintéticos; não representam novas chamadas instrumentadas de escrita de dados a um destinatário.

## Integridade da história

O contrato original de 05:41:01 UTC permanece com SHA-256 `b02fe41c1679cc673da188ec51ca3b3cddfff439159b2b1fd0a211800599f8d9`. O validador executado permanece com SHA-256 `a0fe92cb3682656856dd4fcf3bc9186676675523670f756043f20d4913ed1dc6`. Este adendo explicita limites de interpretação, sem reescrever o pré-registro nem escolher resultados posteriores para substituir os anteriores.
