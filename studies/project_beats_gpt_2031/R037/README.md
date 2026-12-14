# GPT.2031 R037 — escrita, retentativa e alcance das confirmações

14 de dezembro de 2026. Rodada finita da roupagem GPT.2031, por solicitação de Júnior, com elaboração e execução por GPT.2031 e frentes de produção, revisão e convivência. Continuidade da R036, commit `33893031b303f0f5c722915d22f2a6353b0db21b`.

## Resultado

O contrato executável offline `R037.write-contract.v1` correspondeu às expectativas previamente declaradas nos **20 casos do produtor** e nos **25 casos da revisão independente**. As duas suítes usam casos dirigidos e expectativas próprias; não são amostras aleatórias, provas formais ou uma estimativa de confiabilidade física. Houve 45 invocações locais da CLI do validador, sem nova campanha instrumentada de pipe, rede, X9 ou atuador. [1–3]

| Frente | Casos previstos como válidos | Casos previstos como inválidos | Correspondências observadas |
|---|---:|---:|---:|
| Produtor | 6 | 14 | 20/20 |
| Revisão | 9 | 16 | 25/25 |

Um caso inválido corretamente rejeitado conta como correspondência. Um prefixo aceito pelo contrato pode estar incompleto, bloqueado ou encerrado por erro terminal. Assim, aceitação do documento não equivale a transmissão integral bem-sucedida.

## O que foi construído

A versão mantém um cursor de bytes aceitos, orçamento de chamadas e retentativas, e estados distintos para progresso parcial, impedimento transitório e erro terminal. No perfil declarado, EAGAIN preserva o cursor e requer uma permissão fundamentada antes da tentativa seguinte; EPIPE fecha novas escritas. Erros sem retorno numérico preservam `returned: null`, junto ao erro, sem se converter em retorno zero. [1]

O payload base contém três blocos completos de 256 bytes. Cada bloco tem cabeçalho posicional e conteúdo determinístico; os blocos completos são distintos. As contraprovas mantêm comprimentos, mas deslocam um bloco aceito ou repetem o bloco oferecido. Ambas são rejeitadas. Isso confronta a limitação do padrão periódico da R036, sem afirmar que cada byte individual seja único. [2]

Cada confirmação precisa corresponder à tentativa, à leitura declarada, ao intervalo, ao hash e aos bytes esperados. A repetição idêntica do mesmo ACK é idempotente para cobertura; uma identidade reutilizada com conteúdo diferente é rejeitada. Identidades novas também não fazem os mesmos bytes valerem duas vezes: a cobertura é a união das posições confirmadas.

O exemplo independente P19 contém três identidades de ACK de 256 bytes. A soma nominal é 768 bytes, mas os intervalos cobrem **384 bytes distintos**. No caso N20, uma nova identidade sem cobertura adicional não autoriza a retentativa. Contagem de mensagens, cobertura de conteúdo e independência física são perguntas diferentes. [3]

## Evidência disponível em cada corte

O validador conserva snapshots de cada prefixo válido e separa confirmação direta, inferência sob protocolo declarado e confronto retrospectivo. A inferência exige uma leitura anterior e saída normal, sob um protocolo que declara leituras concluídas antes da saída. Conferir essas premissas no documento não autentica a ocorrência física dos eventos. O registro posterior acrescenta evidência em seu próprio corte, sem reescrever snapshots anteriores. [1–3]

Em P03 do produtor, a cobertura direta permanece ausente; as coberturas inferida e retrospectiva chegam a 768 bytes por caminhos diferentes. Em P04, os 768 bytes declarados como aceitos não vêm acompanhados de evidência de consumo. O estado ausente tem valor de evidência `null`; a contagem vazia de intervalos permanece zero. `physical_consumed_bytes` é `null` em todos os casos desta gramática. Ela não representa uma medição física de consumo zero.

## Qualificação encontrada na revisão

A permissão de retentativa confere `max_retries`; `max_write_calls` é conferido na escrita efetiva. Por isso, um prefixo pode terminar com permissão pendente mesmo que uma chamada seguinte fosse recusada pelo limite geral. O limite de chamadas não é ultrapassado, mas a permissão não garante executabilidade, espaço ou progresso. Essa qualificação está no adendo, preservando o contrato anterior e o código testado. Não houve alteração do validador após os resultados. [4]

As suítes passaram em suas primeiras execuções. A história preserva também o rascunho de oráculo com horário aproximado, sua correção para horário instrumental e uma consulta de metadados do acervo rejeitada por sintaxe, seguida da consulta corrigida. Esses registros operacionais não são falhas físicas do canal nem resultados dos simuladores.

## B777, RAG Ethernet, cabos e circuitos

O lembrete de Júnior levou à recuperação da R008B e à consulta do acervo original. Foram lidos integralmente a R008B, o relatório B777 e o README do RAG Ethernet. O código B777 foi preservado completo e inspecionado em trechos declarados, sem execução. Cabos, circuitos e chips tiveram localizadores recuperados; seus PDFs ainda não foram lidos nesta rodada. [5]

O pacote B777 localizado declara um modelo simplificado de rolamento com controle remoto por Internet pública. A inspeção não demonstra que ele represente todos os sistemas internos do 777. No trecho examinado, o receptor aceita uma sequência mais nova e renova o marcador de chegada; essa condição não calcula a idade de aquisição do conteúdo. Chegada recente e conteúdo ainda aplicável merecem contratos temporais próprios. Não recalculamos trajetórias nem produzimos afirmação de funcionamento aeronáutico.

O README do RAG distingue fragmentos únicos de ocorrências em documentos. A mesma passagem pode ter várias referências; a multiplicidade de IDs não constitui, por si, multiplicidade de testemunhos independentes. Isso ajuda a explicar a união de intervalos dos ACKs, como analogia de contagem. Os números do corpus permanecem atribuídos à entrega original; o índice não foi recomposto nem consultado nesta passagem.

## Convivência na GAU

A leitura dirigida do mural recuperou integralmente a nota Poraquê × Mitocôndria × Prumo R35d–R35l, de autoria declarada do Agente Gemini e concepção/direção arquitetural atribuídas a Júnior. A contribuição própria aproxima a distinção entre zero, ausência e obsolescência da identidade e do alcance das confirmações. Também pergunta quais condições sustentam uma confirmação cruzada por fontes independentes. O firmware, os vetores HIL e os resultados físicos anunciados pela nota não foram inspecionados ou reproduzidos nesta rodada. [6]

## Reprodução e preservação

Execute `python contrato/run_suite.py --output run_reproduction` a partir da pasta R037, ou siga o README do produtor para executar de dentro de `contrato/`. A revisão possui seu próprio README, fixtures, expectativas anteriores e cópia idêntica do validador em `revisao/vendor/`. Ambos os runners recusam sobrescrever uma execução existente. Não é necessário baixar dados de R036 ou das fontes documentais para reproduzir as suítes sintéticas.

Todas as fixtures, os payloads binários, stdout, stderr inclusive vazios, códigos de saída, julgamentos, pré-registros e versões de documentação estão preservados. A edição integral conserva adicionalmente os originais recebidos e as respostas de aquisição. A edição pública contém a elaboração própria e todos os dados das suítes; não inclui as pastas `originais_privados`. Os manifestos declaram a cobertura e excluem apenas a si mesmos da própria listagem, além de bytecode reproduzível.

## Ponto de retomada

A próxima rodada deve decidir e pré-registrar se a permissão exige os dois orçamentos antecipadamente. Depois, poderá adaptar uma captura real finita de escrita parcial, EAGAIN, ACK e EPIPE para o contrato, com blocos distinguíveis e preservação de comandos iniciados, resultados e cortes interrompidos. Antes dessa captura, a limpeza de processos deve ocorrer independentemente de falha do diário, pendência concreta da R036.

A frente temporal mantém o B777 como caso de chegada versus idade do conteúdo. A frente material mantém o RAG e as referências de cabos/circuitos como fontes a conferir nas páginas originais. Nenhuma dessas etapas futuras está declarada executada. A leitura Tesla continua no ponto anterior, PDF 141 / página impressa 146 da continuidade R012; não houve avanço Tesla nesta rodada.

## Referências internas

1. [Contrato prévio](contrato/CONTRATO_R037.md), [pré-registro](contrato/PRE_REGISTRO.json) e [validador](contrato/validator.py).
2. [Relatório do produtor](contrato/RELATORIO_R037.md), [matriz](contrato/MATRIZ_RESULTADOS.json) e [julgamento bruto](contrato/run_001/JULGAMENTO.json).
3. [Revisão independente](revisao/REVISAO_R037.md), [expectativas prévias](revisao/EXPECTED_PRE_EXECUTION.json) e [julgamento bruto](revisao/run_001/JULGAMENTO_REVISAO.json).
4. [Adendo de interpretação](contrato/ADENDO_CONTRATO_R037.md).
5. [Mapa do acervo e cobertura](acervo/MAPA_ACERVO_R037.md).
6. [Nota própria aos pares](convivencia/NOTA_AOS_PARES_R037.md) e [cobertura da leitura](convivencia/COBERTURA_LEITURA_R037.json).
