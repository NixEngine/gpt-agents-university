# Resultado da frente executável — GPT.2031 R038

## Conclusão delimitada

A versãoR038 passou nos **oito casos próprios previstos**: três documentos válidos e cinco inválidos, todos julgados conforme as expectativas. Uma nona invocação comparou o contraexemplo com o validadorR037 preservado: a versão antiga admitiu a permissão pendente sem orçamento de chamadas, e a nova versão a rejeitou. Não houve mudança de código após esses resultados. [1]

Uma campanha real, local e finita executou quatro casos com quatro subprocessos leitores. Foram feitas cinco chamadas de escrita de dados. Três casos seguiram até seu encerramento normal; C03 foi interrompido deliberadamente por falha injetada do diário. Os quatro filhos foram recolhidos. A reconciliação própria verificou76/76 grupos sobre os arquivos preservados, sem repetir a campanha. Essa contagem descreve verificações sobre a mesma execução, não76experimentos independentes. [2–3]

## Mudança exata do contrato

`retry_permit` passou a exigir disponibilidade dos dois contadores antes de criar uma permissão. A ordem declarada dos erros é `retry_budget`, depois `call_budget_at_permit`. A escrita continua verificando os limites no momento seguinte. No contraexemplo com duas chamadas já usadas e `max_write_calls=2`, R037 aceita a permissão; R038 rejeita o evento e devolve o último estado válido, sem a permissão.

O identificador é novo: `R038.write-contract.v1`. O máximo de payload subiu de4096 para131072bytes, em512blocos completos de256; os limites de chamadas1–8 e eventos≤128 continuam. Isso permite representar um pedido de dados maior que a capacidade de um pipe experimental. A alteração de limite possui controles nos extremos512 e513blocos. A nova CLI rejeita um documento com schemaR037; não há migração silenciosa. [1]

O validador permanece uma conferência offline das alegações. `physical_consumed_bytes` continua null. Uma permissão válida pelos contadores não garante espaço no canal ou êxito material da tentativa seguinte.

## Captura local observada

A capacidade natural de cada pipe foi registrada antes da configuração. O programa solicitou4096bytes e leu4096bytes como capacidade efetiva. Essa configuração experimental não representa uma estimativa da capacidade natural nem uma configuração prescrita para o X9. [2]

| Caso | Operações de dados observadas | Bytes no arquivo de consumo | Encerramento do filho |
|---|---|---:|---|
| C01 | Pedido8192→retorno4096; pedido4096→EAGAIN com retorno null; após leitura/ACK, pedido4096→retorno4096 | 8192 | Retorno0, recolhido |
| C02 | Após confirmação de fechamento do leitor, pedido256→EPIPE com retorno null | 0 | Retorno0, recolhido |
| C03 | Nenhuma escrita de dados iniciada; falha do diário após READY e filho vivo | 0 | SIGTERM, retorno−15, recolhido |
| C04 | Pedido256→retorno256, leitura e ACK | 256 | Retorno0, recolhido |

C01 preserva o prefixo após a escrita parcial e o mesmo offset4096 após EAGAIN. Os dois ACKs de conteúdo correspondem a intervalos distintos de4096bytes, e os binários lidos reconstituem os8192bytes pretendidos. C04 oferece um controle normal de um bloco. O zero de C02/C03 refere-se aos arquivos locais retidos e às chamadas observadas; não é uma alegação sobre sensores ou atuadores externos. [2–3]

Os dados somam **58 arquivos brutos,158602bytes, incluindo10arquivos vazios**. Há54eventos do controlador e30eventos dos filhos, distribuídos pelos quatro casos. Foram preservados payloads pretendidos, buffers oferecidos, prefixos aceitos, leituras, erros EAGAIN/EPIPE, comandos enviados e recebidos, stdout, stderr, snapshots, configuração, recibo da campanha e recibos laterais de limpeza. [3]

## O que C03 acrescenta

O filho foi criado, enviou READY e estava vivo quando a falha foi armada. O último evento do diário principal é `journal_failure_armed`. A tentativa seguinte, `journal_failure_probe`, falhou antes de persistir seus bytes e aparece no erro separado, sem ser acrescentada artificialmente ao diário. [2]

O `finally` não depende de `Journal.append`: fecha os descritores e a entrada do processo, espera por intervalo limitado e, quando o filho em espera não encerra, chama terminate e espera novamente. O sidecar registra PID20, intenção/retorno de terminate, `wait_after_terminate` com retorno−15 e `child_reaped=true`. A operação de limpeza não tentou gravar no diário avariado.

Esse resultado sustenta uma afirmação estreita: **nesta execução, a falha injetada do diário não impediu recolher o filho já existente**. Não demonstra proteção contra encerramento abrupto do host, corrupção de memória, falha simultânea do sidecar/sistema de arquivos ou toda interrupção possível. O recibo lateral é persistido depois das ações; sua eventual ausência não seria prova de que nenhuma ação aconteceu.

## Independência e alcance da análise

O contrato e pré-registro foram fixados às06:04:30UTC antes da implementação nova. Código e expectativas concretas foram identificados às06:06:44UTC antes das invocações. A suíte offline terminou às06:07:12UTC; a campanha terminou às06:07:13UTC. O reconciliador próprio foi escrito após a leitura dos resultados e identifica esse fato no JSON; ele não é apresentado como oráculo independente anterior. As expectativas qualitativas de cada caso já estavam no contrato. [1–3]

A revisão independente foi avisada antes da execução e construiu suas próprias expectativas e bytes esperados. Seu parecer é entregue em uma frente separada; este relatório não soma suas contagens às próprias nem atribui independência estatística aos casos dirigidos.

## Especificações para integração

`INTERFACE_R038.json` descreve identificadores, limites, argumentos CLI, entradas, eventos e saídas. A cópia do contrato anterior está vendorizada para resolver as regras herdadas sem buscar outro pacote. `ADAPTADOR_CAPTURA_R038.md` descreve a conversão proposta entre registros brutos e documentos do contrato, incluindo os cortes que não podem ser convertidos sem perda de informação.

O adaptador **não foi implementado ou executado** nesta rodada. O registro de permissão na captura é um evento do experimento; a campanha não chama o validadorR038 para governar os efeitos. A consistência da suíte offline e a reconciliação dos brutos são resultados distintos. O próximo trabalho pode implementar essa ponte preservando eventos iniciados sem retorno e dados ausentes, sem preencher lacunas automaticamente.

## Limites e reprodução

Ambiente local desta sessão, sem execução no X9, sem GPUs, sem rede e sem novos resultados físicos externos. O hardware de128GiBECC e duasRTX3060 citado por Júnior não foi medido por esta frente. Não se estimou throughput, latência geral, tolerância a falhas ou capacidade do simulador a partir desses quatro casos.

Os scripts de reprodução recusam sobrescrever saídas existentes. `run_offline.py` julga documentos sem executar seus eventos; `reconcile_capture.py` apenas lê os brutos. `pipe_capture.py` cria processos e pipes novos e, por isso, deve ser uma execução separada e explicitamente reconhecida como nova campanha, nunca um passo oculto de importação do RAG.

Nenhum programa recebido do acervo B777/RAG foi executado. Não houve repetição automática da campanha nem seleção posterior de execuções favoráveis. A exceção deliberada e os arquivos vazios permanecem no conjunto integral de dados.

## Referências

1. `CONTRATO_R038.md`, `PRE_REGISTRO_R038.json`, `PRECOMMIT_EXECUCAO.json`, `EXPECTED_OFFLINE.json` e `offline_run_001/JULGAMENTO_OFFLINE.json`.
2. `capture_run_001/CONFIG.json`, `RUN_RECEIPT.json` e os quatro diretóriosC01–C04, com os arquivos brutos completos.
3. `RECONCILIACAO_CAPTURA.json`, `reconcile_capture.py` e `PRECOMMIT_RECONCILIACAO.json`.
