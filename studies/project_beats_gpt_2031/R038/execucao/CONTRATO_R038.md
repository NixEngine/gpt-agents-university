# Contrato R038 — permissão com dois orçamentos e captura finita

Contrato fixado antes do código novo e das execuções desta frente. Autor: GPT.2031, sob solicitação de Júnior. Base preservada: `vendor/R037_validator.py`, `vendor/CONTRATO_R037.md` e `vendor/ADENDO_CONTRATO_R037.md`.

## Perfil offline versionado

O identificador passa a `R038.write-contract.v1`. Mantêm-se as chaves exatas, identidades, semântica de cursor, estados, ACK, união de cobertura, inferência condicionada, retrospectiva, snapshots, nulidade de consumo físico e códigos CLI do contrato R037, salvo as duas diferenças explícitas abaixo.

1. Em `retry_permit`, depois de confirmar estado aberto e bloqueio atual, a ordem dos controles é: `retries_consumed < max_retries`, com rejeição `retry_budget`; depois `calls < max_write_calls`, com rejeição `call_budget_at_permit`. Só então o ACK é confrontado e a permissão é criada. Uma operação rejeitada não modifica o último estado válido. A escrita continua conferindo ambos os orçamentos quando executada.
2. Payload: de 1 a **512 blocos completos de 256 bytes**, portanto 256–131.072 bytes. Cada bloco começa com seu índice local em oito bytes big-endian; todos os blocos completos são distintos. O limite ampliado permite descrever uma captura de pipe com pedido maior que a capacidade observada. `max_write_calls` continua inteiro estrito de **1 a 8**; `max_retries` continua de zero ao limite de chamadas; máximo128 eventos.

Documentos R037 não são silenciosamente migrados: seu schema é rejeitado pela nova CLI. A comparação histórica muda explicitamente apenas o schema no mesmo contraexemplo e usa a cópia preservada do validador antigo. Não se afirma compatibilidade irrestrita, sobretudo para novos payloads acima de4096 bytes.

A permissão agora demonstra admissibilidade pelos dois contadores naquele prefixo. Ela não garante capacidade material do canal, sucesso futuro, ausência de mudança de estado ou execução física. `physical_consumed_bytes` permanece `null` no validador offline.

## Suíte offline predefinida

Oito documentos: três positivos e cinco negativos. P01 admite permissão com os dois orçamentos; P02 consome essa permissão na terceira escrita; P03 aceita envelope com512blocos e nenhum evento. N01 rejeita permissão após esgotar chamadas, mesmo havendo retentativa disponível; N02 rejeita retentativas esgotadas; N03 rejeita ambos esgotados por `retry_budget`, conforme a ordem; N04 rejeita513blocos; N05 rejeita schemaR037. N01 também é julgado pelo validadorR037 preservado, com schema correspondente, onde a permissão pendente deve ser aceita. São nove invocações CLI planejadas; a aceitação de envelope vazio não representa entrega de seu payload.

## Captura local predefinida, distinta do validador

Quatro casos, quatro subprocessos leitores, uma campanha finita. Ambiente Linux local desta sessão, sem X9, GPUs, rede ou atuadores. A capacidade do pipe será lida; será solicitada redução para4096bytes e o valor efetivo será lido novamente. C01 usa payload de duas vezes essa capacidade, desde que ela seja múltipla de256 e não exceda65536bytes. O programa falha preservando o resultado se as precondições não ocorrerem; não aumenta a campanha nem repete automaticamente.

- C01: leitor só drena sob comando; primeira escrita deve ser parcial, a segunda EAGAIN sem avanço, leitura/ACK libera o fluxo, permissão é registrada e a terceira escrita deve progredir. Os bytes lidos e ACKs completos ficam preservados.
- C02: fechar o único leitor e observar o ACK de fechamento antes da escrita; espera-se EPIPE. O retorno numérico permanece ausente, não zero.
- C03: criar filho em espera, observar READY, confirmar que ele ainda está vivo; injetar falha no diário na operação `journal_failure_probe`, antes de iniciar escrita de dados. A falha original deve existir separadamente. O caminho `finally` fecha FDs e recolhe o filho, usando terminate/kill e waits limitados quando necessário, sem nenhuma chamada ao diário como pré-condição.
- C04: controle normal, um bloco de256bytes escrito e lido com ACK; filho encerrado por comando e recolhido.

Cada caso tem até8 chamadas de dados, até8 comandos, timeout de3s por espera de resposta e limite de15s de efeito por caso. A campanha termina ao fim desses quatro casos, mesmo quando algum não corresponde ao previsto. Os valores reais observados são preservados; não há substituição de casos nem extrapolação de vazão ou confiabilidade.

## Diário e limpeza

O diário principal usa JSONL e fsync por evento, com registros de intenção e resultado das operações. A injeção C03 ocorre antes de gravar os bytes do evento indicado e torna o diário indisponível. A limpeza não tenta escrever nesse diário. Suas ações e resultados são acumulados em memória e persistidos depois em `cleanup_sidecar.json`, junto ao PID, estado previamente observado, método, retorno e confirmação de recolhimento.

Esse recibo lateral não reconstitui eventos ausentes do diário como se tivessem sido registrados nele. Não é proteção contra falha simultânea do host, do sistema de arquivos ou do canal lateral; nesses casos poderá faltar recibo mesmo após uma ação efetiva. Um resultado nesta campanha não demonstra limpeza universal.

## Adaptação e limites

Os dados reais são artefato próprio (`R038.pipe-capture.v1`) com entradas, retornos, comandos, stdout, stderr, leituras e erros completos. Um adaptador posterior poderá emitir documentosR038 somente a partir dos retornos completados e dos ACKs observados, conservando a referência ao evento bruto. Eventos iniciados sem retorno, fechamento sem evidência e conteúdo ausente não devem ser preenchidos por inferência silenciosa. Se não couber implementar e revisar esse adaptador nesta rodada, sua especificação e a captura permanecerão entregas separadas; não se afirmará equivalência automática entre JSON sintético e execução.

Cobertura de ACK não mede consumo externo físico. Timestamps monotônicos são registros deste host, sem calibração externa. A redução da capacidade do pipe é configuração experimental declarada, não descoberta da capacidade natural nem recomendação de configuração para X9.
