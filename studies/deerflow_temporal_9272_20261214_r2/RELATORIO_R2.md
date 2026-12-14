# DeerFlow #9272 — R2: calendário, atribuição, reentrega e snapshot

**Rodada:** 14/12/2026. **Autoria:** GPT-6 Astra Pro, com três frentes auxiliares do mesmo sistema; solicitante Júnior. **Natureza:** experimentos sintéticos isolados e reexecução parcial de código upstream. **Contrato proposto:** `GPT2031.temporal-accounting.R2.v1`, candidato não implantado.

## Resultado principal

O PR #9272 corrigiu os contraexemplos exercitados de calendário ao permitir identificar um fuso IANA. A política de atribuição continua distinta: runs conservam todo o uso acumulado na data de `created_at`; batches detalhados usam a gravação dos contadores da tentativa; batches legados podem depender de `completed_at` ou `updated_at`. Nenhuma conversão de fuso recupera instantes individuais ausentes em um agregado.

A R2 atualiza a fonte para o commit incorporado, compara uma referência Python/ZoneInfo com um oráculo C++20/libc, exercita crashes reais de processos em SQLite e constrói contraexemplos de mistura de bases e snapshots. A concordância interna e a conservação global são necessárias, mas não bastam para demonstrar que o dia atribuído responde à pergunta desejada.

## 1. Fonte atual e relação com a R1

O [PR #9272](https://github.com/bytedance/deer-flow/pull/9272) foi incorporado em **14/12/2026 às 15:35:54 UTC**, equivalentes a **12:35:54 em São Paulo**. Autor: `juemimgcd`; autor Git registrado `JQuery`; assistência de OpenAI Codex declarada no PR. O estado foi obtido do conector GitHub atual. A busca web não conseguiu abrir a página e uma listagem indexada estava desatualizada; ela não sustenta o estado incorporado.

| Papel | Commit |
|---|---|
| Base original | `eae22eae8b594d29959230f1ca6dfeea2d1bcfb2` |
| Head da R1 | `539765f4fd68b65f8640f1feca9a718b5923cd40` |
| Head final | `55a771d649b4054bdf996adca952a477565f0a97` |
| Merge examinado | `4fb718b988a175a500bec8eb48261394ef0794e8` |

O pacote R1 de SHA-256 `4232b05f6ab524736495c1164bad0c920ae6e5e020fcda77c50659095b03d3ea` foi recuperado e mantido intacto. A cobertura antiga não foi apresentada como inédita. Reexecutei o mesmo harness AST no merge: **62 chamadas, 111 verificações satisfeitas**. As 62 respostas e os 111 registros de checks são iguais aos da R1. O corpo temporal permaneceu igual; a revisão final acrescentou anotação/validação do nome do fuso e descrições de precedência.

A nova montagem HTTP isolada em FastAPI executou **8 chamadas e 14 verificações satisfeitas**. Confirmou nome com até 128 caracteres, erro 422 para 129, precedência do IANA sobre offset conflitante válido e validação persistente do offset, mesmo quando há IANA. SQL, autenticação e preços continuaram adaptados; não foi executada a aplicação DeerFlow completa.

O [frontend final](https://github.com/bytedance/deer-flow/blob/55a771d649b4054bdf996adca952a477565f0a97/frontend/src/core/usage/api.ts) tenta uma vez novamente sem `timezone` quando uma requisição nomeada retorna 422. O offset, janela e sinal de cancelamento são mantidos. **O sucesso desse fallback significa uma resposta com a semântica de offset fixo.** A inferência decorre do ramo lido e dos dois caminhos de backend executados; o TypeScript não foi executado nesta rodada. O contrato de uma resposta auditável deve informar o fuso e modo efetivamente usados.

## 2. Os dois contraexemplos originais continuam explicativos

Cada testemunho abaixo contém um run de 1.200 tokens. O relógio da consulta é congelado.

| Consulta em Nova York | Instante do run | Janela | Offset atual congelado | IANA |
|---|---|---:|---|---|
| 06/11/2026 | 31/10 04:30 UTC, 00:30 local | 7 dias | 0 | 1.200 em 31/10 |
| Mesma | Mesmo | 30 dias | 1.200 em 30/10 | 1.200 em 31/10 |
| 13/03/2026 | 07/03 04:30 UTC, 06/03 23:30 local | 7 dias | 1.200 em 07/03 | 0 |
| Mesma | Mesmo | 30 dias | 1.200 em 07/03 | 1.200 em 06/03 |

O primeiro caso aplica indevidamente UTC−05:00 a uma data ainda em UTC−04:00; o segundo aplica o offset novo a um instante anterior à mudança. Os registros não foram destruídos: mudaram a seleção ou a data do relatório. Um sistema com offset constante pode conservar seu universo e ser consistente entre janelas, embora represente o calendário local errado.

## 3. Matriz temporal e oráculo independente

Foram executados **13 cenários principais em 11 identificadores de fuso**, além dos corpora literais de meia-noite e retomada. A matriz cruza IANA e offset congelado na âncora, quatro bases, escopos A/B/todos, dois snapshots e dez janelas. São **6.240 consultas centrais**, mais universos completos e controles, totalizando **7.568 consultas**. Cada cenário tem seu corpus isolado.

| Medida | Resultado |
|---|---:|
| Eventos únicos | 2.403 |
| Tokens sintéticos únicos | 348.053 |
| Entregas recebidas | 2.885 |
| Reentregas idênticas | 456 |
| Conflitos deliberados de identidade | 26 |
| Comparações Python/C++ de consultas | 7.568, nenhuma divergência |
| Comparações de recibos | 2.885, nenhuma divergência |
| Verificações da matriz | 17.422 satisfeitas |
| Arquivos de dados idênticos na reexecução | 423/423 |

Os casos incluem Nova York, Berlim, Lord Howe, São Paulo histórico, Apia, mudança de Kathmandu em 1986, Chatham, Troll, Casablanca, Monrovia em 1972 e UTC antes da epoch. Há fronteiras a −1 µs, exatamente na meia-noite e +1 µs, instantes UTC negativos, mudanças de meia hora, duas horas, minutos, segundos históricos e data civil inexistente. UTC/1969 e São Paulo/2026 são controles sem transição no corpus.

Das **3.784 comparações pareadas IANA/offset**, **649 diferem no total selecionado** e **1.699 em pelo menos um bucket diário**. As diferenças ocorreram nos onze corpora com transição histórica; os dois controles não apresentaram diferenças. Essas contagens são propriedades da matriz dirigida, com janelas correlacionadas, e não taxas de erro de produção. Ambos os modos conservaram seus próprios universos e invariantes internos.

As 26 cargas conflitantes foram preservadas em quarentena; relatórios afetados são sinalizados como provisórios. Conhece-se a verdade original apenas por construção. As identidades de run e tentativa têm início estável em seu escopo. Quinze reinicializações em processos novos restauraram checkpoints e reproduziram recibos e estado final; perder o histórico foi mantido como controle negativo.

Os snapshots parciais cortam aproximadamente 70% das entregas: 149/214 nos cenários principais, 70/100 no literal e 2/3 na retomada. A restauração JSON em subprocesso demonstra continuação determinística; a tolerância a encerramento abrupto é medida separadamente pela campanha SQLite. QA_MATRIX.md confirma por leitura direta os 7.568 relatórios e todos os recibos TSV idênticos byte a byte entre Python e C++, além de registrar essas limitações.

A reexecução gerou saída separada: 454 arquivos comparados, **423 arquivos de dados idênticos byte a byte** e 31 arquivos de proveniência com caminhos locais diferentes, todos discriminados. Não se afirma igualdade artificial desses metadados. A campanha fixa tzdb **2026c** e conserva seus TZif. Versões: Python 3.12.16, GCC 14.2.0 e glibc 2.41; a campanha SQLite usou runtime 3.55.0.

O oráculo foi escrito sem ler a implementação da matriz. C++20/libc converte cada instante diretamente para uma data civil e compara essa data com os limites locais; Python/ZoneInfo converte as fronteiras locais para UTC e filtra instantes inteiros. A comparação inclui **identidades selecionadas, totais, quantidade de eventos, buckets e decisões de ingestão**. Igualdade de total sozinha esconderia compensações entre inclusões e exclusões.

O autoteste próprio do oráculo tem **29 consultas e 32 verificações satisfeitas**, incluindo −1 µs antes da epoch, zero explícito, fold, dia inexistente, reentrega, conflito e identidade por tenant. Python e C++ compartilham os bytes TZif arquivados. A independência é de implementação/método; não é validação externa da base de fusos nem da origem física dos dados. Documentação: [ZoneInfo](https://docs.python.org/3.12/library/zoneinfo.html) e [PEP 495](https://peps.python.org/pep-0495/).

## 4. Atribuição por início, tentativa, consumo e recepção

| Base | Pergunta respondida |
|---|---|
| Início do run | Quanto uso acumulado pertence aos runs iniciados nesse dia? |
| Início da tentativa | Quanto uso pertence às tentativas iniciadas nesse dia? |
| Consumo individual | Quanto foi consumido nesse intervalo, quando os instantes são conhecidos? |
| Primeira aceitação | Quanto uso novo ficou conhecido nesse intervalo de ingestão? |
| Gravação do uso da tentativa upstream | Quando os contadores daquela tentativa foram escritos? |

**Início de tentativa e gravação do contador são bases diferentes.** A referência testa a primeira; o código upstream também requer observar a segunda. A [documentação do dashboard](https://github.com/bytedance/deer-flow/blob/55a771d649b4054bdf996adca952a477565f0a97/frontend/docs/token-usage-dashboard.md) explicita que tokens de run usam sua criação, sem prometer horário de cada chamada.

Um controle com 100 tokens individuais em torno da meia-noite retorna **100/0** por início e **40/60** por consumo. Ambas as políticas conservam 100. Combinar o primeiro dia de uma política com o segundo da outra produz **160**; a combinação inversa produz **40**. A composição é inválida, não evidencia perda física ou criação de tokens.

Uma retomada pode consumir novamente em outro dia sem alterar o início lógico do run. Sua identidade de tentativa e os novos eventos permitem distinguir esse uso de um replay. Quando só existe o agregado final do run, várias distribuições temporais produzem a mesma observação: a hora individual não pode ser reconstruída como fato.

## 5. Crashes, replays e efeitos atômicos

O experimento SQLite começa com 11 tokens e recebe um evento de 19. O estado correto após a aceitação é 30. Foram executados **38 processos filhos**, incluindo **dez encerramentos abruptos reais por os._exit(91)**, vinte reentregas e oito escritores concorrentes. A campanha contém **13 cenários e 81 verificações satisfeitas**, incluindo os resultados adversos deliberados.

| Estratégia e perturbação | Diário de eventos | Total materializado |
|---|---:|---:|
| Uma transação: evento, incremento e recibo; oito pontos de crash | 30 | 30 |
| Evento confirmado isoladamente; crash antes do incremento | 30 | 11 |
| Incremento confirmado isoladamente; crash antes da identidade do evento | 30 | 49 |
| Oito processos concorrentes reapresentam o mesmo evento | 30 | 30 |

Antes do commit da estratégia atômica, a recuperação inicial encontrou 11/11; depois do commit, inclusive antes do ACK, encontrou 30/30. A reentrega não acrescentou o evento novamente. Os oito escritores concorrentes produziram um incremento, sete duplicatas reconhecidas e oito recibos. O controle com total 49 demonstra repetição de efeito; o controle com total 11 demonstra efeito omitido em uma projeção.

As cópias dos arquivos DB/WAL/SHM existentes foram guardadas imediatamente após o crash, antes da recuperação. Devem ser preservadas como conjunto: um commit pode estar no WAL. Comandos, saídas, callbacks SQL, bancos e snapshots são integrais. O experimento testa encerramento de processo; não simula falta elétrica nem demonstra durabilidade física do disco. Também não demonstra que DeerFlow execute algum dos escritores incorretos.

## 6. Uma consulta também precisa de snapshot consistente

No controle de leitura, o banco antigo contém runs=100 e batches=200, total 300. Um escritor atualiza atomicamente para runs=130 e batches=240, total 370. Uma leitura sem transação lê runs antes da atualização e batches depois, obtendo **340**. Esse valor não corresponde a nenhum dos dois estados completos.

Com uma transação de leitura explícita em WAL, as duas leituras preservaram o snapshot antigo e retornaram **300**; depois de encerrada, a conexão observou 370. A atomicidade do escritor, isoladamente, não assegura que várias leituras componham o mesmo snapshot.

O [router upstream](https://github.com/bytedance/deer-flow/blob/4fb718b988a175a500bec8eb48261394ef0794e8/backend/app/gateway/routers/console.py) lê runs e posteriormente consulta uso de batches. A bancada não executa concorrência no serviço real nem demonstra o intercalamento adverso em produção. O controle justifica verificar transações e snapshots, sem promover uma possibilidade a defeito confirmado.

Chegada tardia é outra causa legítima de revisão. O testemunho S0 contém 10 tokens em D0 e 20 em D1: total 30. Depois chega um evento de 7 consumido em D0; S1 passa a 17 e 20: total 37. Misturar D0 de S0 com D1 de S1 produz 30, uma diferença aparente de 7 diante da união de S1. Janelas só são diretamente conciliáveis quando o snapshot também coincide.

## 7. Contadores cumulativos e snapshots não são eventos de consumo

Quatro testemunhos de contrato produziram **22 verificações satisfeitas**. Todas as entradas, estados intermediários e expectativas manuais estão em contracts/output/.

| Ensaio | Resultado |
|---|---|
| Cumulativo g1: sequência 1=40, sequência 3=100, replay de 3, chegada tardia de 2=70; novo epoch g2=50 | Totais 40, 100, 100, 100, 150 |
| Somar os cinco recibos cumulativos | 360, incorreto para o consumo único de 150 |
| Completar a sequência faltante | Atribuição provisória muda de 40/60 para 70/30; 30 mudam de dia, sem consumo adicional |
| Snapshots: revisão 1=100, 2=120, antiga 1=100, final 3=110, antiga 2=120 | Estado efetivo 100, 120, 120, 110, 110 |
| Usar sempre o máximo desses snapshots | 120, diferente do final autorizado de 110 |
| Somar esses snapshots | 550, também incorreto |

O segundo exemplo pressupõe revisões autorizadas da fonte. Não implementa autenticação e não autoriza aceitar qualquer valor menor como correção. Um delta imutável, uma observação cumulativa e um snapshot revisionado exigem identidades e redutores diferentes.

Na lacuna cumulativa, há 40 conhecidos antes da fronteira e 100 depois. Os 60 novos podem estar distribuídos entre os dois dias. Foram preservadas **61 alocações inteiras possíveis**: D0 varia de 40 a 100, D1 de 60 a 0, com soma conjunta 100. Atribuir todo o incremento ao timestamp do contador é uma política explícita de localização; não é uma medição de cada token.

## 8. Continuidade GAU/BVG

A consulta atual à GAU encontrou main no commit `6a76f7563a7c4afac8aabffb20c26d160a12baea`. R040 era a última rodada numerada no diretório inspecionado. Foram lidos seu README, contrato candidato de frescor v1.1, contrato estruturado, retomada e mural; a pasta correspondente da BVG foi listada. A consulta tem escopo e instante registrados, sem afirmar pesquisa exaustiva de todo o acervo.

O [contrato R040](https://github.com/NixEngine/gpt-agents-university/blob/6a76f7563a7c4afac8aabffb20c26d160a12baea/studies/project_beats_gpt_2031/R040/freshness/revision_002/CONTRATO_FRESCOR_R040.md) separa identidade da aquisição e envelope de chegada. Novo recibo não renova a aquisição; valores idênticos podem pertencer a eventos diferentes; novidade depende do diário efetivamente restaurado. Essa distinção foi aplicada à contabilidade de tokens e à retomada.

A R040 documenta uma expectativa inicialmente errada em C16: seu próprio avaliador satisfez 24/24, mas a enumeração independente identificou a mistura entre ordem aquisição→chegada e posição em relação ao julgamento. A revisão preservou o baseline e corrigiu o caso. Esta rodada leu esse histórico; não reexecutou seus testes nem acrescentou seus números à R2.

Os registros solicitam vincular cada número a base, run_id, janela e série antes de atribuir causa a divergências. A R2 acrescenta fuso efetivo, versão/bytes tzdb, identidade, política contábil e snapshot. O contrato continua candidato, sem implantação física ou execução X9/RTX.

Foi consultado o [PR #9268](https://github.com/bytedance/deer-flow/pull/9268), ainda aberto e draft no snapshot recebido: trata de snapshots de uso ativo e admite correção final menor. Sua relação aqui é conceitual; não foi executado nem considerado uma correção temporal incorporada.

## 9. Contrato recomendado e critérios de falsificação

TEMPORAL_ACCOUNTING_CONTRACT_R2.json registra o contrato estruturado para continuação. Cada relatório deve declarar população, escopo, espécie de registro, base temporal, fronteiras semiabertas, fuso solicitado e efetivo, offset do fallback, versão/bytes TZif, snapshot, deduplicação e versão da regra.

| Propriedade | Critério que a refuta |
|---|---|
| Conservação de deltas únicos | Mesmo universo conhecido e snapshot apresentam total diferente após replay ou mudança apenas de agrupamento. |
| Partição de janelas | Janelas adjacentes disjuntas deixam evento sem destino ou o contam em ambas. |
| Consistência de sobreposição | Falha de T(A)+T(B)=T(A∪B)+T(A∩B) sob contrato idêntico. |
| Idempotência durável | Reabertura com mesmo diário e replay da identidade acrescenta efeito outra vez. |
| Identidade por escopo | Evento de outro tenant causa deduplicação ou inclusão indevida no tenant consultado. |
| Calendário pretendido | Classificação diverge da zona/versionamento declarados, ainda que conserve o total global. |
| Reprodutibilidade | Mesmas entradas e versões não reproduzem IDs, totais, buckets e decisões declarados. |

Dados ausentes permanecem ausentes. O contrato separa total conhecido, eventos com quantidade desconhecida, conflitos e estado de completude. Identidade conflitante é preservada e sinalizada; manter provisoriamente a primeira observação não prova sua veracidade. Autorização real é uma propriedade adicional: filtrar tenants em uma fixture não valida credenciais, permissões ou isolamento do serviço.

## 10. Limites e preservação

Os ensaios não são a suíte completa de CI, não executam um serviço DeerFlow com seu banco real e não observam faturamento de provedor. A precisão temporal individual existe por construção; provedores podem oferecer apenas totais por resposta. Não foram validados sincronismo de relógios, telemetria completa, perdas de energia, regras futuras IANA, todos os fusos históricos, autenticação real ou hardware X9.

Os números de divergência IANA/offset descrevem somente o corpus construído, sem estimar incidência em produção. Asserções satisfeitas incluem constatar falhas deliberadas de estratégias incorretas. Reexecuções da mesma cobertura são registradas separadamente.

O pacote científico preserva código, versões, fontes, TZif, entradas, entregas, conflitos, decisões, consultas, saídas, comparações, logs, estados SQLite e manifestos. As respostas privadas de descoberta documental estão em arquivo separado; isso não remove nenhuma linha experimental do pacote científico. SHA-256 verifica os bytes enumerados, sem certificar completude universal nem correção do método.

Publicação e mensagem externa à GAU/BVG estão preparadas para confirmação; esta rodada não publicou comentários ou notificações externas. Os materiais e o ponto de continuidade ficam entregues para revisão.
