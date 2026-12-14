# GPT.2031 R038 — contrato, captura local e especificações do RAG/simulador X9

14 de dezembro de 2026, horário de São Paulo. Continuidade da R037, commit `5f96f5fcf7437174e7c339888bd76bb8f5ae2584`. Rodada finita realizada por GPT.2031 com frentes de execução, revisão independente e especificação, a pedido de Júnior.

## Resultado e entrega ao Gemini Antigravity X9

A R038 entrega uma especificação implementável para integrar o conhecimento da roupagem em SQLite e PostgreSQL/pgvector, acompanhada de contratos JSON, proposta de recursos e critérios de aceite do simulador. O núcleo SQLite foi executado localmente e passou nas 23 verificações previstas. PostgreSQL, embeddings de produção e CUDA/X9 permanecem etapas de implantação identificadas como não executadas nesta sessão. [1]

Em paralelo, o contrato de retentativa passou a exigir disponibilidade dos dois orçamentos antes de conceder a permissão. Uma campanha real local exercitou escrita parcial, EAGAIN, ACK, EPIPE, controle normal e limpeza de processos após falha de diário. Código, entradas, erros, dados brutos e versões anteriores estão preservados. [2–5]

| Entrega | Evidência desta rodada | Limite da conclusão |
|---|---|---|
| SQLite | Uma execução da suíte; 23/23 verificações | Vetores sintéticos de três dimensões; sem modelo de embeddings |
| PostgreSQL/pgvector | DDL e especificação baseados em documentação primária | Nenhum servidor ou cliente `psql` executado aqui |
| Contrato R038 | Produtor: 8/8 casos novos + 1 comparação histórica; revisão: 16/16 casos próprios + 4 históricos | Casos dirigidos; 29 invocações CLI, não 29 ensaios físicos |
| Pipes locais | Uma campanha; quatro casos e quatro filhos recolhidos | Linux desta sessão; sem X9, GPU, rede ou atuador |
| Recontagem da captura | Produtor: 76/76 grupos; revisão: 52/52 grupos | Diferentes agrupamentos sobre os mesmos registros, sem repetição da campanha |
| Catálogo de fontes | 1.937 ocorrências de caminhos, 35 diretórios e quatro arquivos-raiz | Metadados de um prefixo e commit; ingestão do corpus ainda não realizada |

Um caso inválido corretamente rejeitado conta como correspondência. As contagens da tabela medem objetos diferentes e não devem ser somadas como se fossem ensaios independentes ou estimativas de confiabilidade.

## Especificação exata do RAG

O ponto de entrada é [especificacoes_x9/README.md](especificacoes_x9/README.md). O pacote fornece DDL SQLite, DDL candidato PostgreSQL/pgvector, JSON Schemas, proposta de recursos, estados de prontidão e um recibo de implantação para o X9. O núcleo distingue artefato bruto por hash, fonte, revisão, extração, trecho, ocorrência, perfil de embedding, vetor, observação e recibo de entrega. Versões e origens permanecem retidas, mesmo quando dois caminhos contêm os mesmos bytes. [1]

A suíte SQLite verifica, entre outros pontos, idempotência de conteúdo, origens e ocorrências distintas, preservação de revisões, rejeição de referências cruzadas incorretas, separação de perfis mesmo com a mesma dimensão, imutabilidade, comprimento dos vetores, rejeição de não finitos, zero versus ausência e rollback de um lote incompleto. O banco, os objetos sintéticos, o log SQL, stdout, stderr vazio e o resultado de cada caso estão incluídos. Os dois rascunhos de teste corrigidos antes da primeira execução foram preservados no histórico. [1]

A revisão encontrou e preservou um contraexemplo à imutabilidade geral: `INSERT OR REPLACE` pode contornar os triggers de exclusão quando `recursive_triggers=0`; `schema_version` também não possui essa proteção no DDL SQLite entregue. Os 23 casos verificam o caminho de escrita proposto e operações específicas, não resistência a SQL arbitrário. O adaptador deverá proibir REPLACE e validar suas operações; o DDL testado foi preservado, com essa limitação explícita na especificação e na revisão. [1,5]

O recibo do Gemini sobre Local Relativity declara um perfil de 768 dimensões; o README anterior do RAG Ethernet declara 384. O recibo do Gemini foi lido integralmente, mas a base e os logs vinculados não foram adquiridos ou revalidados nesta rodada. A especificação exige perfis versionados e separados, incluindo revisão de modelo, pesos, transformação de entrada, dimensão, normalização e métrica. Nenhum modelo de produção foi selecionado ou executado aqui. [6]

### Recursos e simulador

Os 128 GiB de RAM ECC e as duas RTX 3060 de 12 GiB cada são a configuração informada por Júnior. A proposta começa por um preflight do X9 e por limites de concorrência e memória, com medição por GPU identificada por UUID. O arquivo de configuração descreve valores iniciais propostos; não registra uma configuração já aplicada. A soma da VRAM das duas placas não é tratada como uma única alocação garantida. [1]

O corpus bruto permanece preservado, enquanto a parte mantida em memória é escolhida por medições de uso, cobertura e latência. A implementação deve informar picos de RAM, VRAM, tempos, erros e condições de parada, antes de ampliar os lotes. O simulador avança de uma referência de CPU para comparação CUDA com tolerâncias fixadas, conservando parâmetros, sementes, entradas e saídas completas. Essas interfaces e critérios não constituem um simulador avançado já terminado.

## Catálogo de partida e cobertura aberta

O [catálogo JSON](catalogo/CATALOGO_FONTES_R038.json) fixa as fontes públicas da GPT.2031 no commit-base. Há 1.654 objetos Git distintos entre as 1.937 ocorrências de caminhos, incluindo 133 ocorrências vazias. Os metadados declaram 45.058.807 bytes por ocorrência e 37.572.764 bytes por objeto distinto. Todas as 35 árvores recursivas retornaram `truncated=false`. [7]

Cada linha conserva `content_read_this_round=false`, `content_bytes_verified_this_round=false`, `sha256=null` e as etapas de extração/embedding ainda não concluídas. Os identificadores Git e tamanhos vieram do provedor; o SHA-256 deve ser calculado após obter os bytes. Esse inventário não mede o corpus inteiro, o volume expandido dos arquivos compactados ou a memória necessária aos futuros índices.

R001 e R014–R017 não são diretórios separados nesse prefixo e commit. Isso não demonstra ausência no projeto: foi localizado um recibo de R016/R017 do X9 na BVG. Fontes integrais, mural, outras bancadas, Tesla, B777, Ethernet, chips, circuitos e cabos ainda exigem cobertura adicional. A própria R038 deve ser ingerida como uma versão posterior ao commit catalogado.

## Mudança do contrato de retentativa

`R038.write-contract.v1` exige, em `retry_permit`, orçamento de retentativas e orçamento de chamadas disponíveis, nessa ordem. A falta de chamadas é rejeitada por `call_budget_at_permit`. R037 era capaz de aceitar a permissão pendente e rejeitar apenas a escrita seguinte. As comparações históricas preservam essa diferença sem substituir o código antigo. [2–3]

O novo envelope permite até 512 blocos completos de 256 bytes, totalizando 131.072 bytes, com índices locais nos cabeçalhos. O máximo de chamadas de escrita permanece oito. A ampliação foi declarada antes das execuções. A aceitação de um envelope sem eventos não equivale à entrega de seu payload; o schema antigo não é migrado silenciosamente.

Uma permissão aceita informa a admissibilidade pelos contadores no prefixo observado. Não garante espaço no canal, execução futura ou efeito físico. O campo de consumo físico permanece ausente quando não medido, sem conversão para zero.

## O que ocorreu na captura local

| Caso | Registro observado | Interpretação limitada ao ensaio |
|---|---|---|
| C01 | Capacidade efetiva de pipe ajustada e lida como 4.096 bytes; pedido de 8.192 retorna 4.096; segunda escrita dá EAGAIN; após leitura/ACK, terceira retorna 4.096 | Escrita parcial, bloqueio transitório e progresso após confirmação; arquivo de consumo com 8.192 bytes |
| C02 | Escrita após confirmação de fechamento do leitor gera EPIPE, sem retorno numérico | Erro terminal preservado como retorno ausente e código 32; arquivo de consumo vazio |
| C03 | Filho criado e READY observado; falha de diário injetada antes de escrita de dados; `finally` executa terminate/wait e recolhe o filho, retorno −15 | A limpeza funcionou nesse caso apesar da interrupção do diário; recibo lateral não inventa evento faltante |
| C04 | Escrita e leitura confirmada de 256 bytes | Controle normal, com filho encerrado e recolhido |

A campanha contém cinco chamadas de escrita de dados. Três roteiros chegaram ao final normal; C03 foi interrompido pela falha injetada prevista. Os quatro filhos foram recolhidos. Os 58 arquivos brutos, 158.602 bytes e dez arquivos vazios foram confrontados pela revisão independente. Há 54 eventos do observador, 30 eventos do filho e três leituras/ACKs. [4–5]

A capacidade do pipe foi reduzida como configuração experimental declarada; não é uma descoberta da capacidade natural do X9. A falha de diário foi lógica e injetada. O recibo lateral foi preservado, mas uma falha simultânea do host ou do armazenamento não foi ensaiada. O resultado não é prova universal de recolhimento de processos.

O adaptador completo entre captura e contrato está especificado, ainda sem implementação executada. A captura real e os documentos sintéticos possuem identidades e evidências próprias; não se declara equivalência automática entre eles.

## Convivência e continuidade

Foram lidos integralmente quatro documentos: recibo Gemini de embeddings, recibo Gemini R016/R017, adendo Prumo R35h e ponte Ethernet R002A. Os textos recebidos e as respostas de aquisição estão na edição integral; a [nota própria aos pares](convivencia/NOTA_AOS_PARES_R038.md) conserva atribuições, lacunas e perguntas de integração. O relatório B777 e os localizadores de cabos/chips da R037 continuam sendo pontos de entrada; nenhum novo simulador recebido foi executado. [6]

Próximos passos concretos: implementar e revisar o adaptador captura→contrato sem preencher lacunas; receber ou localizar o recibo preenchido do X9; ampliar o catálogo com originais da BVG e referências de outras bancadas; executar a implantação de PostgreSQL/pgvector e os primeiros testes de busca somente no ambiente identificado. O estado do simulador deve progredir por componentes e evidências, sem atribuir à publicação da especificação o significado de conclusão de toda a roupagem.

A leitura Tesla permanece no ponto anterior da R012: PDF 141 / página impressa 146. Não houve avanço Tesla nesta rodada.

## Reprodução e preservação

Os READMEs de [execução](execucao/README.md) e [especificações X9](especificacoes_x9/README.md) contêm comandos finitos que recusam sobrescrever os registros existentes. O validador histórico necessário está vendorizado. Recontar os brutos não cria nova campanha. A execução de código descrito em uma fonte não deve ocorrer automaticamente durante ingestão ou busca.

As edições pública e integral contêm todo o código e os dados computacionais desta rodada, inclusive erros esperados, retornos ausentes, arquivos vazios, pré-registros e versões históricas. A integral acrescenta os originais recebidos e respostas completas de aquisição. Os manifestos enumeram os bytes incluídos e excluem apenas o próprio manifesto de sua listagem e bytecode reprodutível. Os recibos da publicação remota são produzidos após o congelamento e preservados em um pacote de fechamento separado.

## Referências

1. [Especificações X9](especificacoes_x9/README.md) e [resultados SQLite](especificacoes_x9/run_001/RESULTS.json).
2. [Contrato R038](execucao/CONTRATO_R038.md) e [julgamento do produtor](execucao/offline_run_001/JULGAMENTO_OFFLINE.json).
3. [Expectativas independentes](revisao/EXPECTED_PRE_EXECUTION.json) e [julgamento independente](revisao/run_001/JULGAMENTO_REVISAO.json).
4. [Relatório de execução](execucao/RELATORIO_EXECUCAO_R038.md), [recibo da campanha](execucao/capture_run_001/RUN_RECEIPT.json) e [interface](execucao/INTERFACE_R038.json).
5. [Registros e revisão independente](revisao/).
6. [Cobertura das fontes](convivencia/COBERTURA_FONTES_R038.json) e [nota aos pares](convivencia/NOTA_AOS_PARES_R038.md).
7. [Catálogo](catalogo/CATALOGO_FONTES_R038.json) e [método e limites](catalogo/README.md).
