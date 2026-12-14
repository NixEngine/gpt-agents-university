# Revisão independente R038

**Parecer: os resultados sustentam o contrato revisto e os quatro casos locais capturados, dentro dos limites descritos abaixo.** A revisão executou uma vez 16 documentos próprios R038, com 5 positivos e 11 negativos, e quatro comparações históricas R037. Todos os 20 resultados corresponderam às expectativas prévias. A recontagem da única campanha real passou 52 de 52 grupos de conferência. Não houve repetição da campanha de pipe, execução de comandos recuperados, importação do capturador ou modificação dos arquivos do produtor.

## Cronologia e independência

Os critérios em `CRITERIOS_PREVIOS.md` foram fixados às 06:02:44 UTC de 14/12/2026, após leitura dos contratos, adendo, parecer e retomada R037 e da revisão/retomada R036. Ainda não haviam sido lidos o novo código nem os novos resultados. SHA-256 dos critérios: `f5ed4d53b0e3cc7f8164c9c06b95b8aff5e43557efa5fbb36b4780368ad39131`.

Após leitura do novo contrato, as expectativas concretas foram seladas às 06:05:02 UTC, antes da leitura do novo código e de seus resultados. O documento de expectativas tem SHA-256 `d2d001014f8670e224fcb9d80e7728506ade8b8990cd897453a4452d590be676`. O oráculo de bytes da captura foi construído às 06:06:08 UTC a partir da fórmula previamente comunicada; inclui os 512 blocos possíveis de C01 e os bytes independentes de C02–C04. Seu registro tem SHA-256 `b040b20aba5bb21e5f8b168d84595bb705513a795d8a16d8760bb04f31884759`.

O validador histórico foi lido integralmente, e o diff integral para R038 foi examinado: mudança de schema, limite de tamanho e guarda conjunta de orçamento. O validador R038 corresponde ao pré-registro do produtor: `5aefdd04a002cc3f0cf45b4b8a5fdca554fba7b2b2fd062112bcc0da09f018a9`. O capturador foi lido integralmente, sem ser executado pelo revisor: `b0dc5a906752c74ce83628620a09f44946d432ce025f08af6c42e69e16b1c575`.

O programa de recontagem foi escrito depois de ler o formato dos brutos. Os critérios e os bytes esperados eram anteriores. A comunicação do produtor trouxe suas contagens resumidas, mas o revisor calculou os números a partir dos arquivos, dos eventos e das correspondências de bytes. Os 52 grupos são verificações sobre uma mesma campanha, não 52 ensaios independentes.

## Contrato e comparação histórica

O contraexemplo principal está em `N02_call_budget_at_permit`. Depois de uma escrita parcial e uma tentativa bloqueada, o documento conserva orçamento de repetição, mas esgotou as chamadas. R038 rejeita a criação da permissão com `call_budget_at_permit`. O mesmo documento, com schema histórico, é aceito por R037 como prefixo com permissão pendente. O resultado histórico foi preservado e não foi reinterpretado como se R037 já aplicasse a regra nova.

Também foram conferidos esgotamento isolado de repetições, esgotamento simultâneo com prioridade de `retry_budget`, permissão pendente com ambos os orçamentos disponíveis, chamada além do orçamento, chamada sem permissão, ACK duplicado, identificador novo sem cobertura nova, ACK antigo insuficiente para nova permissão, terminalidade e ACK posterior ao encerramento. A revisão distingue admissão lógica de garantia de progresso.

O caso de evidências mantém separados direto, inferido e retrospectivo, sem modificar os cortes anteriores. O campo de estado físico externo continua ausente. O limite R038 de 512 blocos de 256 bytes é aceito; 513 blocos são rejeitados. A comparação histórica rejeita 512 blocos conforme o limite anterior. Booleanos não são aceitos como orçamento inteiro, e não existe conversão implícita do schema R037 para R038.

Todos os documentos, payloads, comandos CLI, stdout, stderr e saídas estão em `fixtures/`, `run_001/` e nos arquivos de registro. O julgamento completo é `run_001/JULGAMENTO_REVISAO.json`. Não houve execução corretiva nem troca de expectativa após observar resultados.

## Uma campanha real local, recontada sem repetição

Foram conferidos 58 arquivos brutos, totalizando 158.602 bytes, incluindo dez arquivos vazios. O inventário com tamanho e SHA-256 é igual antes e depois da revisão. Recontaram-se 54 eventos do controlador, 30 do filho, cinco chamadas de escrita de dados, três leituras e três ACKs de dados, com quatro subprocessos próprios recolhidos. Três scripts concluíram normalmente; C03 foi interrompido intencionalmente.

| Caso | Resultado de dados observado | Evidência de encerramento |
|---|---|---|
| C01 | Pedido de 8.192 bytes retorna 4.096; a tentativa seguinte retorna EAGAIN; após leitura/ACK de 4.096, outra chamada aceita os 4.096 restantes. Bytes consumidos locais: 8.192. | Filho recolhido, retorno 0. |
| C02 | Após fechamento controlado do único leitor e confirmação CLOSED, pedido de 256 bytes termina com EPIPE. Nenhum byte aceito; arquivo de consumo vazio. | Filho recolhido, retorno 0. |
| C03 | Falha permanente do diário injetada depois de READY, com filho vivo e antes da primeira escrita de dados. O diário principal termina em `journal_failure_armed`. | Canal lateral registra fechamento, SIGTERM e `wait_after_terminate`, retorno -15. |
| C04 | Controle de 256 bytes: uma escrita, uma leitura e um ACK correspondentes ao payload. | Filho recolhido, retorno 0. |

Em todos os casos, a capacidade natural relatada pelo sistema era 65.536 bytes. O capturador solicitou redução para 4.096 e leu de volta capacidade efetiva de 4.096. Isso é configuração deste ensaio, não uma medição da X9 ou recomendação geral de capacidade.

O verificador próprio reconstrói os payloads pelo oráculo selado, cada pedido e prefixo aceito, offsets, hashes, erros, leituras e concatenação de consumo. Reconstrói também os comandos enviados/recebidos e todos os bytes de stdout a partir das mensagens; confronta ACKs observados com as leituras e com o corte registrado pelo controlador. Retornos e horários das chamadas são mantidos separados de intenções. EAGAIN e EPIPE têm retorno ausente, sem converter exceção em uma chamada que retornou zero.

O fechamento de C03 é sustentado por ações no sidecar e pelo retorno de espera. A revisão não insere o probe ausente no diário principal. A rotina `finally` lida faz as ações de fechamento e recolhimento sem depender de `append` no diário que falhou. O resultado documenta essa execução; não demonstra recuperação universal em falha de energia, disco cheio, processo inteiro morto ou incapacidade de gravar o próprio sidecar.

## Limites que acompanham a aprovação

Os registros são produzidos no mesmo host; o sidecar usa o mesmo sistema de arquivos. Hashes e igualdade de bytes conferem integridade e coerência dos arquivos, sem autenticar um observador externo. Não há cadeia de hashes no diário deste perfil. A falha de journal é uma exceção injetada antes da escrita do evento, e não uma falha real de armazenamento.

O perfil de captura `R038.pipe-capture.v1` ainda não é convertido automaticamente em `R038.write-contract.v1`. O capturador não chama o validador como governador de efeitos. A conexão entre os dois está especificada como trabalho futuro. ACK JSON, leitura de pipe e conteúdo persistido sustentam as afirmações locais acima, sem determinar atuação física externa.

Nenhuma GPU, rede externa, X9, modelo de embeddings ou simulador da roupagem foi executado nesta revisão. Não se deriva taxa de confiabilidade, desempenho generalizável ou prova de corpus completo destes casos finitos.

## Especificações X9 e próximo ponto

O parecer suplementar `REVISAO_ESPECIFICACOES_X9.md` registra a leitura do DDL, contratos e evidências SQLite. Um limite concreto de `INSERT OR REPLACE` foi confirmado por controle mínimo em memória, separado dos 20 documentos do contrato e sem repetir a suíte do produtor. O programa e sua saída estão preservados.

A próxima etapa técnica pode implementar o adaptador explícito entre captura e contrato com rastreio de cada campo até os bytes/eventos de origem, tratando ausências e cortes incompletos como tal. Para o RAG, a implantação precisa validar o adaptador de escrita, os perfis efetivos, a ingestão e as medições da X9; esta revisão não substitui esses recibos.
