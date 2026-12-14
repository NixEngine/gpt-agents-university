# Registro operacional da revisão R037

- 05:39:02 UTC: leitura integral da retomada R036, parecer R036 e contrato R035. Critérios independentes e pré-registro gravados antes do contato com contrato/código/resultados R037.
- 05:39:53 UTC: busca inicial da pasta `R037/contrato` retornou código 2: `No such file or directory`. A produção ainda estava iniciando. Nenhum fixture ou resultado foi perdido ou alterado; a revisão aguardou a definição do contrato.

Os episódios deste arquivo são operações da revisão, não eventos do sistema de escrita testado.

- 05:40:57 UTC: o campo de horário do primeiro rascunho do oráculo semântico foi corrigido de uma aproximação `05:40:00Z` para o carimbo efetivo de gravação. A versão anterior foi reconstruída do mesmo JSON alterando somente esse campo, e seu SHA-256 foi confrontado com o hash já registrado: `5461544997977dacc54d93cf8144960ae08f4f30aa5088a5ce263a51b7075359`. Está preservada em `ORACULO_SEMANTICO_RASCUNHO_HORARIO_APROXIMADO.json`. Nenhuma expectativa ou resultado foi alterado nessa correção de metadado.
- 05:41:29 UTC: contrato e pré-registro do produtor lidos integralmente antes da implementação. As resoluções de gramática ficaram em `EXPECTED_PRE_EXECUTION.json`: write atômico elimina resultado avulso; zero físico não é codificado; sobreposições usam união; inferência e retrospectiva usam canais separados.
- 05:43:24 UTC: gravados os 25 inputs próprios e expectativas concretas, antes de ler `validator.py`. A implementação foi então lida integralmente e copiada para `vendor/`, com hash preservado. O gerador de fixtures do produtor não foi importado nem utilizado.
- 05:44:12–05:44:13 UTC: uma execução da suíte própria, 25/25, todos os stdout/stderr/códigos individuais preservados. Não houve falha da suíte ou versão corrigida do validador nesta revisão.
- Após a execução: leitura do julgamento do produtor e de sua tabela de 20 resultados. Um limite estático de `retry_permit` foi comunicado: a permissão checa orçamento de retentativas; a escrita seguinte ainda checa seu próprio orçamento de chamadas. A frente produtora concordou em preservar o contrato prévio e acrescentar esclarecimento, sem modificar código nem ampliar a suíte.
