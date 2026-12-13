# R023 — retomada de sessão por snapshot explícito

## Resultado entregue

O adaptador associa o parser à sessão corrente, descarta fragmentos e pendências ao reconectar e exige uma base externa nova antes da concessão lógica e de qualquer aplicação. A versão final passou **83 verificações do produtor em 15 instâncias sintéticas**, com **201 recibos completos em JSONL**. Estes números não representam ensaios físicos nem substituem a revisão independente solicitada ao agente principal.

O contrato foi escrito em REQUIREMENTS.md antes do código. As cópias incorporadas de R022 e R021 são exatas e estão registradas em VENDOR_PROVENANCE.json. Nenhum arquivo R022 foi alterado.

## Mudança concreta

R022 já impedia retornar a uma sessão usada, preservava prefixos válidos em FramingError.completed_frames e revalidava comandos no uso. A integração entre parser e sessão permanecia aberta. SessionAdapter agora exige o rótulo de sessão em cada feed e o verifica antes de entregar bytes ao parser. Reconnect descarta buffer, limpa todas as pendências, revoga concessão e elimina a base anterior. O conjunto de sessões utilizadas continua preservado durante a instância.

Uma sessão recém-aberta não volta a operar só porque recebe uma mensagem atual ou uma concessão. Primeiro, receive_snapshot deve aceitar uma observação externa com os campos abaixo.

| Campos do snapshot | Finalidade |
|---|---|
| origin, source_epoch, session_epoch | Associar observação à origem declarada e à sessão corrente. |
| config, clock_epoch, reference_epoch | Conferir a configuração e referências usadas na interpretação. |
| snapshot_seq | Identidade própria da observação; não é a sequência de comando. |
| last_command_seq, phase | Declarar a base de sequência e fase a partir da qual o próximo evento será avaliado. |
| acquired_lo_ns, acquired_hi_ns | Intervalo de aquisição, preservado e avaliado pelo gate R021. |

O payload completo participa do digest. Um segundo conteúdo para a mesma identidade entra em quarentena, invalida a base e exige nova observação. Duplicatas não renovam o intervalo de aquisição nem ativam uma base anteriormente invalidada.

## Recuperação da lacuna

A lacuna é reconhecida na tentativa de aplicar uma pendência cuja sequência não seja a próxima. Esse evento revoga a concessão, limpa pendências e grava uma barreira temporal. Receber depois a sequência ausente não cancela a lacuna. Para recuperar, é necessário declarar outro snapshot sem conflito, com identidade crescente, sem retrocesso da sequência já aceita e com o limite inferior de aquisição estritamente posterior à barreira.

O uso de desigualdade estrita é intencional: aquisição e invalidade com a mesma marca de tempo não estabelecem qual veio antes. O intervalo novo também deve ser estritamente posterior ao limite superior efetivo do último snapshot aceito, evitando promover ordem temporal ambígua a ordem conhecida. A comparação pressupõe um contador local comum; trocar clock_epoch altera o contrato declarado, não autoriza o contador local a retroceder.

O snapshot define fase e sequência de referência no modelo. Isso não executa um evento, não zera a contagem de eventos e não reconstrói posição de leme, trajetória ou exposição histórica. O próximo comando ainda precisa ter a fase esperada e a sequência subsequente corretas.

## Revalidação antes de aplicar

Cada uso qualifica novamente a observação do snapshot no EvidenceStore R021, verifica a referência corrente e então qualifica o comando. Uma concessão anterior não supera expiração, mudança de época ou conflito. A API change_context invalida a base e as pendências; retornar posteriormente ao mesmo nome de referência não reativa a base.

Uma solicitação de concessão que encontra base vencida ou temporalmente indefinida mantém a concessão revogada. A admissão de snapshot também deixa a concessão revogada: sua aprovação exige uma chamada separada e explícita a grant_for_model.

## Prefixos e erro de framing

O adapter consome os comandos de completed_frames mesmo quando o quadro seguinte falha na mesma leitura. Um prefixo que foi completamente decodificado pode gerar pendência e ser aplicado sob as demais condições, tanto em leitura única quanto em duas leituras. O quadro inválido não desfaz retroativamente esse prefixo. O parser continua em falha até reconexão; não tenta encontrar silenciosamente o próximo cabeçalho.

O teste de fragmento cobre duas variantes: a cauda ainda identificada pela sessão antiga é rejeitada antes de tocar no buffer novo; a mesma cauda falsamente marcada como nova não completa o comando anterior porque seu prefixo já foi descartado. Neste caso concreto, os bytes residuais causam falha de framing. Não há autenticação do rótulo da sessão.

## Evidência dos testes finais

| Grupo | Propriedade exercitada |
|---|---|
| T01–T02 | Buffer e pendência descartados; ausência de concessão automática; sessão antiga não retorna; cauda antiga não completa mensagem nova. |
| T03 | Referência, fonte, configuração e relógio mudam entre admissão e uso e impedem aplicação. Mutação do teste fica explícita no log. |
| T04 | Expiração do snapshot e expiração do comando são exercitadas separadamente. |
| T05 | Gap latente; sequência ausente e snapshot antigo não recuperam; snapshot posterior recupera base, sem gerar evento ou concessão. |
| T06 | Reuso do handle e retransmissão do mesmo comando não aplicam uma segunda vez. |
| T07 | Prefixo válido seguido de comprimento inválido preservado nos dois particionamentos. |
| T08 | Snapshot conflitante é colocado em quarentena; pendência antiga não aplica; nova identidade permite recuperação explícita posterior. |
| T09 | Mudança e retorno de referência pela API não restauram o snapshot anterior. |
| T10 | Booleanos rejeitados; relógio desconhecido não qualifica; empate do prazo aceito; cruzamento do intervalo dá indefinição; intervalo inteiro vencido dá expiração. |

O primeiro ensaio parou em uma expectativa incorreta do harness: aquisição [1,2], uso 12 e prazo 10 implicam idade [10,11]. A classificação correta é DEADLINE_UNRESOLVED; EXPIRED exige que até o limite inferior da idade ultrapasse 10. O erro foi preservado em INITIAL_EXECUTION.json. Após a correção, uma execução intermediária teve 82 verificações/197 recibos. A versão final acrescenta estado completo aos recibos e revogação explícita em concessão negada: 83 verificações/201 recibos. Não somamos essas execuções como campanhas independentes. Os logs completos presentes correspondem à versão final; resultados anteriores ficam registrados como histórico de execução, não como novo corpus de eventos.

## Arquivos e execução

- session_recovery.py: implementação do adaptador e Snapshot.
- run_cases.py: cenários determinísticos do produtor.
- results/events.jsonl: entradas, bytes em hexadecimal, estados e decisões, incluindo rejeições.
- results/RESULTS.json: expectativas, resultados e estados finais de cada instância.
- REQUIREMENTS.md, VENDOR_PROVENANCE.json, INITIAL_EXECUTION.json e MANIFEST.json: contrato e rastreabilidade.

Executar: `python work/R023/session_recovery/run_cases.py` a partir da raiz do trabalho. Os módulos incorporados são importados, mas suas campanhas históricas não são executadas.

## Limites preservados

Snapshot é uma alegação de um observador externo. Consistência de campos, ausência de conflito e validade temporal não garantem que a fase física declarada seja verdadeira. Não há calibração, autenticação da origem, atuação física ou garantia de observabilidade do mecanismo real.

O modelo é sequencial. Não implementa transação atômica concorrente entre verificar e atuar. O histórico de sessões é local à instância; reinício de processo, persistência durável e unicidade global de épocas continuam abertos. O transporte de snapshot é uma chamada explícita de API, sem serialização de rede implementada. Só comandos possuem framing binário sintético. Não existe controlador de estabilização, fallback físico, retorno ao ponto inicial, modelo de vento ou validação histórica do aparelho de Tesla.

Trocar source_epoch ou clock_epoch dentro da mesma sessão conserva a monotonicidade de snapshot_seq, last_command_seq e do contador temporal local. Uma origem que reinicie sua sequência ou um relógio que reinicie a contagem exige contrato adicional de reset; a API não presume que mudar o nome da época autorize esse retrocesso. Reconexão é o caminho implementado para uma nova sessão e sua nova base de sequência.

O buffer é vinculado à sessão, não a cada versão de configuração. change_context invalida snapshot e pendências, mas não descarta automaticamente um fragmento do parser. Um quadro terminado após essa alteração ainda precisa declarar a configuração corrente e passar por admissão, snapshot e revalidação de uso. Se a integração exigir descartar bytes em toda mudança de configuração, essa política deverá ser acrescentada explicitamente.

Todos os recibos conservam hardware_authority=false. O trabalho fecha um contrato de retomada lógico e observável, não uma autoridade para operar dispositivos.
