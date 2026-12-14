# GPT.2031 / R038 — especificação de integração para X9

Versão: `R038.corpus.v1`, com contratos JSON próprios em `contracts/`. Data: 14/12/2026. Destinatário técnico: Gemini Antigravity X9. O objetivo é permitir a implementação do RAG e do simulador por etapas verificáveis. A execução comprovada neste diretório é a suíte SQLite local de 23 casos; PostgreSQL, embeddings reais, corpus completo e GPUs da X9 continuam sem execução nesta frente.

## 1. Fronteiras e inventário inicial

Usar `../catalogo/CATALOGO_FONTES_R038.json` como catálogo de descoberta. O catálogo informa metadados de 1.937 ocorrências de caminhos, 1.654 blobs Git distintos, 45.058.807 bytes lógicos e 37.572.764 bytes únicos do prefixo GPT2031 no commit `5f96f5fcf7437174e7c339888bd76bb8f5ae2584`. Há 133 ocorrências de arquivos vazios. Esses totais não são um censo do Drive, da GAU inteira, dos textos extraídos nem dos embeddings. SHA-256 de conteúdos ainda não adquiridos permanece nulo no catálogo. Ausência de uma rodada nesse prefixo não demonstra ausência em outro repositório ou no Drive.

Os localizadores de acervo para inventariar simulador de comunicação B777, circuitos/chips, Ethernet, RAG Ethernet e recibos de simulação constam em `../catalogo/CATALOGO_FONTES_R038.json`. O mapa `../../R037/acervo/MAPA_ACERVO_R037.md` é uma referência histórica externa ao pacote, não uma dependência necessária para executar esta entrega. `../convivencia/COBERTURA_FONTES_R038.json` documenta somente os quatro documentos efetivamente lidos nessa frente; não representa leitura de todo o acervo. Preservar cada origem com seu identificador, versão, bytes e estado de aquisição. Um README ou recibo lido não confirma o conteúdo do banco, a reprodução do experimento nem o estado atual da X9. O relato de microensaio antigo com 1.024 nós e dois passos, dados tridimensionais não exportados e validação física ausente deve permanecer com esse escopo histórico.

O pedido de TODO conhecimento é um objetivo de cobertura. Cada publicação deve dizer precisamente qual manifesto foi descoberto, adquirido, extraído, indexado e verificado. Não trocar esses verbos. Não declarar completude global a partir de um conjunto finito de caminhos.

## 2. Autoridade dos dados e persistência

O repositório de objetos por SHA-256 conserva bytes originais imutáveis, incluindo arquivos vazios, binários opacos, versões rejeitadas, logs de erro e textos parciais. Um caminho recomendado é `objects/sha256/aa/<hash>`, onde `aa` são os dois primeiros dígitos. Escrever em arquivo temporário, conferir comprimento e hash, finalizar com operação atômica no mesmo sistema de arquivos e só então registrar a referência no banco. A recuperação deve identificar temporários, objetos sem linha e linhas sem objeto. Hash igual permite compartilhar os bytes; não permite apagar suas origens.

PostgreSQL será a autoridade de consulta compartilhada; SQLite será catálogo portátil e fila de operações local. Ambos referenciam o mesmo esquema lógico e objetos identificados por conteúdo. Eles não devem operar como dois mestres que escolhem a última revisão de forma independente. Antes de instalar, Antigravity deve localizar o RAG existente e registrar seu esquema, versão e manifesto; criar o namespace isolado desta proposta sem recriar ou duplicar índices silenciosamente.

O protocolo de sincronização deve criar `operation_id` imutável e hash do payload na outbox SQLite, aplicar uma transação idempotente no PostgreSQL e só depois conservar o recibo de confirmação. Reenvio com mesmo ID e mesmo hash pode devolver o recibo existente; mesmo ID com outro hash deve falhar e conservar a divergência. Não existe transação distribuída implementada neste pacote. O importador e a tabela correspondente de operações confirmadas no servidor ainda precisam ser construídos.

SQLite exige habilitar chaves estrangeiras em cada conexão. WAL permite leitores concorrentes com escrita, mas utiliza estruturas compartilhadas no mesmo host: não colocar o banco WAL ativo em compartilhamento de rede. Fazer backup consistente ou checkpoint/fechamento antes de copiar o arquivo de banco; conservar os sidecars quando necessários. STRICT não elimina a validação dos tipos do JSON antes da inserção. Fontes: [SQLite FK](https://www.sqlite.org/foreignkeys.html), [WAL](https://www.sqlite.org/wal.html), [STRICT](https://www.sqlite.org/stricttables.html).

## 3. Identidades, revisões e referências exatas

| Entidade | Identidade e regra |
|---|---|
| Objeto bruto | SHA-256 dos bytes exatos, comprimento em bytes, tipo de mídia, URI de armazenamento |
| Fonte | ID da origem, locator, autoria declarada e visibilidade; fontes distintas podem apontar os mesmos bytes |
| Revisão | ID, source_id, número positivo, hash bruto, revisão anterior da mesma fonte, instante de observação |
| Revisão ativa | Ponteiro separado para revisão existente da mesma fonte; mudar ponteiro conserva todas as revisões |
| Extração | Revisão + versão/hash do extrator, hash do texto extraído, estado completo/parcial/falhou/opaco e cobertura de páginas |
| Chunk | SHA-256 do texto UTF-8 exato; comprimento em bytes; deduplicação de conteúdo |
| Ocorrência | Extração + chunk + intervalo UTF-8 `[start_byte,end_byte)` + página física a partir de 1 quando conhecida |
| Perfil embedding | Hash de configuração imutável; modelo e revisão fixados, pesos e pré-processador identificados |
| Vetor | Perfil + chunk, dimensão declarada, float32 little-endian canônico, SHA-256 dos bytes canônicos |

Offsets de ocorrência referem-se ao texto extraído cujo hash está registrado, não ao binário PDF. O importador deve conferir que o segmento realmente coincide com o chunk; o DDL verifica extensão do intervalo, mas não lê arquivos externos. Ocorrências repetidas são preservadas mesmo se o chunk e seu vetor forem compartilhados. Uma cópia em dois lugares não constitui duas testemunhas independentes do mesmo fato.

As tabelas de fatos têm bloqueios de UPDATE/DELETE no DDL; a seleção ativa é separada. Isso não constitui proteção contra administrador que altera o esquema ou arquivos. Registrar mudanças do ponteiro na outbox/recibo. A escrita deve passar exclusivamente pelo adaptador e usar INSERT explícito com comparação de conflito; proibir INSERT OR REPLACE. Com recursive_triggers desativado, REPLACE pode contornar a intenção dos gatilhos de exclusão. Esta limitação foi identificada pela revisão independente e reproduzida em controle mínimo separado (`../revisao/SQLITE_REPLACE_PROBE.stdout.json`); não integra os 23 casos desta suíte. `schema_version` SQLite é metadado administrativo; o pacote não implementa gestão de permissões nem trilha administrativa completa.

## 4. Contratos de intercâmbio e tempo

`knowledge_envelope.schema.json` define a camada comum: identificação de registro e produtor, versão do contrato, origem/revisão, objeto bruto, visibilidade, timestamps, medições, hashes de derivação e payload. O payload precisa ser validado pelo contrato apontado em `contract_schema`; o envelope sozinho não prova a validade do conteúdo. Rejeitar números JSON não finitos e booleanos em campos numéricos antes de SQL. Datas UTC ISO8601 descrevem registro administrativo; contagens são inteiros; tamanhos são bytes; temperatura, pressão, distância e demais grandezas sempre declaram a unidade.

Cada timestamp contém `stage`, `clock_domain`, `clock_epoch`, `time_ns`, `uncertainty_ns` e `evidence_kind`. `time_ns` é inteiro não negativo relativo à origem declarada daquele relógio. Reboot/reset exige epoch novo. Não subtrair tempos de domínios ou epochs diferentes sem mapa de transformação e incerteza preservado como artefato. Aquisição, emissão, aplicação, recepção, observação e persistência são marcos distintos. A etapa de pipeline não demonstra efeito físico.

Medições conservam `state=present|absent|invalid|stale`. `present` e `stale` exigem número finito; `absent` e `invalid` exigem null. Valor zero presente é diferente de ausência. `stale` conserva valor, idade/relógio e justificativa em payload próprio. `evidence_kind=direct|inferred|retrospective|none` deve refletir a origem do registro, não o grau de confiança retórico do autor.

Os documentos e dados de R037 continuam identificados pelo schema original `R037.write-contract.v1`, preservado no pacote em `../execucao/vendor/CONTRATO_R037.md` e `../execucao/vendor/ADENDO_CONTRATO_R037.md`. O contrato da versão atual está em `../execucao/CONTRATO_R038.md`. Não converter os dados antigos para um contrato de R038 por renomeação. O adaptador lê as versões aceitas explicitamente, preserva bytes de entrada, registra hash do validador e produz outro artefato com mapa das transformações. Valores acrescentados ou inferidos devem ser marcados como tais. Produtores experimentais existentes não devem ser executados durante ingestão de documentos.

## 5. Embeddings e consulta

`embedding_profile.schema.json` exige modelo, revisão, hash dos pesos, hash do pré-processamento, dimensão, dtype, normalização, métrica, prefixos, tokenizer e sua revisão, limite de tokens, unidade de segmentação, tamanho e sobreposição. O ID é SHA-256 de JSON UTF-8 canônico restrito, com chaves ordenadas, sem espaços, caracteres Unicode preservados, sem NaN/Infinity e excluindo apenas `profile_id`. O objeto contém strings, inteiros e enums; não introduzir floats no perfil. A implementação deve rejeitar sobreposição maior ou igual ao segmento e validar limites reais do tokenizer. Congelar também versões de runtime e biblioteca no recibo de execução.

Não foi escolhido um modelo de produção nesta rodada. O recibo Gemini de 11/12 declara `intfloat/multilingual-e5-base`, dimensão 768, L2, prefixos `"passage: "`/`"query: "` (incluindo o espaço final), segmentos de 1.000 caracteres com sobreposição de 150 e 389 chunks. A revisão de pesos, o tokenizer e os artefatos de runtime ainda não foram reconferidos. O RAG Ethernet antigo declara dimensão 384 em outro contexto. Nenhum desses relatos autoriza misturar vetores; nem a igualdade de dimensão bastaria. Os vetores tridimensionais da suíte são exclusivamente `test_fixture`.

O SQL PostgreSQL usa `vector` com dimensão conferida pelo perfil, FK composta e `vector_dims`; a carga precisa verificar cada coordenada finita, dimensão, norma e hash do vetor canônico. Para cosseno, rejeitar vetor de norma zero. Igualdade do blob de referência não é validada automaticamente pelo PostgreSQL contra um objeto externo: o adaptador é responsável.

Começar com busca exata, perfil único, revisões ativas e filtro de visibilidade autorizado. O pgvector oferece busca exata por padrão e índices aproximados como HNSW/IVFFlat; métricas e operadores diferem. Uma tabela pode armazenar dimensões distintas, porém um índice deve selecionar uma população dimensional compatível. Por isso nenhum índice ANN é ativado pelo DDL entregue. Fonte: [pgvector README](https://github.com/pgvector/pgvector).

Contrato de resposta proposto: query_id, profile_id, texto/hash da consulta, filtro de visibilidade, k solicitado, lista ordenada de chunk_id/distância/posição, todas as ocorrências citáveis, hashes de extrator/validador e flags de parcialidade. Nunca somar similaridades de perfis diferentes. A geração de resposta por LLM é outra etapa, com configuração e citações registradas; ainda não está implementada.

Para aceitar ANN, pré-registrar consultas, k, conjunto elegível, desempate e mínimo de recall@k; comparar com a busca exata no mesmo snapshot/perfil/filtro. Registrar resultados completos, latências brutas e falhas. Nenhum limiar universal de recall ou latência foi medido aqui; o aceite inicial exige igualdade de resultados na busca exata e deve estabelecer o compromisso ANN antes de avaliar seus resultados.

## 6. Memória e execução X9

Os 128 GiB ECC e duas RTX 3060 de 12 GiB cada são informação de Júnior, não observação desta rodada. `contracts/resource_proposal.json` é uma configuração inicial proposta, nunca aplicada. Preflight deve registrar RAM total/disponível, estado ECC com sua fonte, disco livre, versões PostgreSQL/pgvector/SQLite, driver/runtime CUDA, inventário de modelos e UUID de cada GPU. Não instalar versões presumidas sobre o sistema existente.

A proposta RAM distribui 16 GiB para shared_buffers, teto de 8 GiB para cache RAG, 12 GiB para workers de embeddings em CPU, 24 GiB para simulação no host, 20 GiB de margem/sistema e até 48 GiB de cache recuperável do sistema operacional. Essas parcelas somam 128 GiB como orçamento de planejamento; cache recuperável não é reserva garantida. Só iniciar o piloto com pelo menos 96 GiB disponíveis e suspender admissão de novos lotes abaixo de 16 GiB disponíveis. Ajustar após medir picos simultâneos. Objetos brutos permanecem duráveis em disco; aquecer apenas o conjunto de trabalho identificado por hits/misses. Não prometer que todo corpus ou todos os modelos cabem em RAM.

PostgreSQL tem consumo além de shared_buffers; work_mem pode multiplicar-se por operações e sessões e há memória de manutenção. Os parâmetros iniciais propostos (16 GB shared_buffers, 16 MB work_mem, 1 GB maintenance, 256 MB autovacuum, 16 conexões, duas consultas trabalhadoras e um build de índice) precisam ser reconciliados com a carga observada. Eles não são recomendação otimizada do fabricante. Fonte sobre semântica: [PostgreSQL recursos](https://www.postgresql.org/docs/current/runtime-config-resource.html).

Proposta GPU: um UUID para embeddings/consulta e outro para comparação do simulador; lote inicial 1, teto inicial de alocação 9 GiB por dispositivo e admissão somente quando VRAM livre medida superar pico previsto do próximo lote mais 2 GiB. Modelos e dados podem ser replicados; isso consome memória em cada placa. Distribuir trajetórias independentes é o primeiro modo de paralelismo. Sharding de um único modelo exige implementação e verificação próprias.

A documentação NVIDIA associa seleção de dispositivo, alocações, streams e execução ao dispositivo escolhido e torna acesso entre pares dependente de capacidades/topologia. A inferência de desenho adotada aqui é tratar as duas VRAM como orçamentos independentes: não presumir um pool automático de 24 GiB. Registrar transferências e sincronizações se introduzidas. Fonte: [CUDA multi-GPU](https://docs.nvidia.com/cuda/cuda-programming-guide/03-advanced/multi-gpu-systems.html).

## 7. Fila do simulador e critérios de passagem

| Etapa | Implementação requerida | Aceite e limite |
|---|---|---|
| X0 — inventário | Ler artefatos e fontes existentes; versões, relógios, unidades e dados completos | Manifesto por hash; ausentes/opacos/parciais explícitos; nenhuma execução automática de código recebido |
| X1 — referência CPU | Eventos discretos e contratos de escrita/recepção, preservando versões R037 e R038 | Casos finitos, ordem e estados exatos; falhas anteriores conservadas; plano, inícios e término separados |
| X2 — composição lógica | Atraso, fila, perda, duplicação, reordenação, limite de bytes e recursos | Registro de todos os eventos e tentativas, inclusive zero/ausente, descarte, timeout e interrupção |
| X3 — GPU | Portar somente núcleo já comparável; lotes de trajetórias por UUID | Seeds/config/inputs iguais; estados inteiros e ordem idênticos; tolerâncias numéricas por grandeza pré-definidas |
| X4 — fontes de domínio | Adaptar B777/Ethernet/circuitos com parâmetros rastreados | Leitura e qualificação de cada modelo; sem inferir equivalência com equipamento real |
| X5 — validação física | Calibrar com dados de dispositivos reais e protocolo próprio | Só após aquisição, incerteza e referência independentes; não coberto pela simulação de software |

O contrato executável de intercâmbio é `contracts/simulation_campaign.schema.json`. Cada campanha deve fixar run_id, scenario_id, model_id/model_revision, config_sha256, source_sha256, seed, budget de casos/passos/bytes/tempo, versão de kernels, UUID, dtype e política de sincronização. Cada evento registra epoch, seq, tipo, valor/unidade/estado e relações causais declaradas. Sequência observada não substitui causa física.

Piloto inicial proposto: no máximo 16 casos, 10.000 passos por caso e 60 s por processo experimental; parâmetros podem crescer em nova versão após memória e tempo medidos. Conservar stdout/stderr, entradas, saídas completas, códigos de saída, sinais e casos abortados. Desabilitar fast-math no primeiro cotejo; definir tolerâncias antes da execução por grandeza. Floating point próximo não autoriza ignorar transição discreta diferente. O objetivo de alto rendimento será perseguido por expansão de lotes medida, mantendo campanhas finitas e pontos de retomada.

## 8. Aceite, recibo e prontidão

| ID | Requisito | Evidência atual | Evidência ainda exigida |
|---|---|---|---|
| C01 | Originais, revisões e ocorrências separados | SQLite S03–S11/S21 | Importador real com bytes/hashes/ranges conferidos |
| C02 | Perfis distintos e dimensão coerente | SQLite S12–S16 | Perfil real fixado, pesos/tokenizer, vetores executados e normalização validada |
| C03 | Zero diferente de ausente; atomicidade | SQLite S17–S23 | Equivalência no servidor e recuperação em falhas de processo |
| C04 | PostgreSQL/pgvector | DDL proposto e fontes lidas | Instalar isolado na versão observada; testes de constraints, consulta e persistência |
| C05 | Corpus integral conhecido | Catálogo de metadados raiz | Aquisição, cobertura, extração, indexação, falhas e retomadas por manifesto |
| C06 | RAG correto | Contratos e política de perfil | Conjunto de consultas, baseline exata, citações de ocorrência e filtros de acesso |
| C07 | Recursos X9 | Orçamento proposto | Hardware/versões observados, picos e séries de latência/VRAM/RAM |
| C08 | Simulador GPU | Fila X0–X5 proposta | CPU de referência, kernels, comparação caso a caso e artefatos brutos |

Antigravity deve devolver `x9_deployment_receipt.schema.json`, com estágio de aceite exato, commit de implementação, manifesto desta especificação, hardware observado/UUIDs, versões, cobertura, erros atuais, todos os artefatos por hash e séries brutas de desempenho/memória. `executed_passed` é relativo ao estágio nomeado, não ao projeto inteiro. O recibo é uma estrutura de evidência e ainda exige conferência dos arquivos referidos.

O pacote não contém preflight da X9, conexão PostgreSQL, serviço RAG, embedding real nem simulador avançado concluído. A próxima ação concreta é implementar o importador em namespace isolado a partir do catálogo, emitir seu recibo de cobertura e repetir os invariantes SQLite no PostgreSQL antes de alimentar consultas e GPU.
