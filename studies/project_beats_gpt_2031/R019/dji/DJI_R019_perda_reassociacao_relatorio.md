# DJI e contrato de perda/reassociação — R019

## Conclusão técnica

A documentação permite sustentar uma separação clara entre **índice de rastreador**, **evidência de continuidade**, **seleção explícita** e **autoridade para agir**. O desenho proposto para a R019 é coerente como máquina sintética de qualificação de evidência. Sua suspensão após perda é uma decisão local: não descreve uma parada física universal de drones DJI.

A ressalva principal tem fonte explícita. O manual Air 3S admite troca inadvertida de sujeito quando pessoas/objetos passam próximos e descreve continuação na velocidade/orientação atuais para tentar redetecção após obstrução/perda. O voo pairado e a saída automática vêm após a falha dessa tentativa. Nenhum prazo universal dessa tentativa foi estabelecido nas páginas consultadas. [T06]

Este trabalho foi pesquisa **dirigida** de documentação primária, não leitura integral de todos os manuais. Reutilizei o catálogo de 29 fontes R018 e abri 18 fontes relevantes nesta rodada, incluindo referências atuais rotuladas MSDKv5.21.0. Os arquivosJSON preservam URLs, referências citáveis, escopo e respostas da pesquisa. Não foram feitos reconhecimento biométrico, conexão de aeronaves, comandos de voo ou ensaios físicos.

## 1. O que os estados oficiais significam

### MobileSDK legado

O operador ActiveTrack distingue encontrar/selecionar um sujeito, pedir confirmação e seguir. Uma redução de confiança pode levar a perda ou nova confirmação; Spotlight pode continuar ajustando câmera/yaw. Há exceções explícitas: Mavic Air 2/Air 2S TRACE/PROFILE não seguem a mesma exigência de confirmação de CIRCLE, e auto sensing com alta confiança também pode dispensá-la. O M300RTK aparece com suporte restrito a Spotlight nessa API. Portanto, confirmação sempre explícita na R019 é requisito próprio. [T01]

|Informação|Semântica documentada|Leitura para a R019|
|---|---|---|
|WAITING_FOR_CONFIRMATION|Alvo encontrado, câmera acompanha, confirmação pendente.|Uma candidata pode existir sem seleção local aceita.|
|CANNOT_CONFIRM|Há impedimento; razões incluem oclusão/obstáculo, distância, instabilidade ou problema de sensor.|Não tratar presença de retângulo como elegibilidade.|
|TRACKING_WITH_HIGH/LOW_CONFIDENCE|Estados de confiança do alvo; baixa confiança pode preceder perda ou nova confirmação.|Confiança do fornecedor não é identidade nem probabilidade calibrada.|
|FINDING_TRACKED_TARGET|Missão iniciada, alvo perdido, sistema procura o anterior.|Buscar não equivale a ter reencontrado.|
|ONLY_CAMERA_FOLLOWING|Câmera acompanha em Spotlight/SpotlightPro.|Não implica ausência de atuação física.|

As descrições de alvo vêm de[T02]; a busca e o acompanhamento de câmera vêm de[T05]. Os nomes pertencem a contratos diferentes e não devem virar um enum único sem mapeamento explícito.

`ActiveTrackMissionEvent.getTrackingState()` é válido apenas nos quatro estados WAITING_FOR_CONFIRMATION,CANNOT_CONFIRM,AIRCRAFT_FOLLOWING eONLY_CAMERA_FOLLOWING; nos demais retorna`null`. O evento também fornece estado anterior,atual e eventual erro. Um adaptador precisa interpretar esses campos em conjunto; reutilizar a última caixa diante de`null` produziria continuidade artificial. [T03]

A seleção por retângulo é normalizada no preview e usada por`startTracking`. A seleção por índice pertence ao conjunto de sujeitos auto detectados e é usada por`startAutoSensingMission`; o campo que não corresponde ao método é ignorado. Isso exige vincular a seleção ao modo e à observação que a originou. [T04]

**Inconsistência documental a preservar:** o texto do método`acceptConfirmation` mencionaIDLE, enquanto o fluxo geral descreve confirmação pendente. Não adote essa frase isolada como precondição operacional. A R019 pode definir sua própria transição sem alegar equivalência completa com o fabricante. [T01]

### MSDKv5.21.0

As páginas atuais consultadas apresentam outro contrato: `IIntelligentFlightManager` e gestores específicos desde 5.14, com tipos de alvo INDEX,LOCATION eRECT. `IntelligentFlightInfo` permite consultar capacidades do dispositivo conectado e missão em execução. [T09,T10]

`AutoSensingTarget` fornece tipo,índice,retângulo e label; `SmartTrackTarget` expõe índice. Essas páginas não oferecem garantia de que o número identifique a mesma entidade em outra sessão,outra câmera ou após reinício. Essa ausência não prova que índices sejam necessariamente reutilizados; torna injustificável assumir persistência. [T11,T14]

O gestor SmartTrack diferencia chamadas start/stop/updateTarget, callbacks de resultado, listeners de informação e listeners de capacidade. `SmartTrackInfo.isRunning()` informa execução. O listener de auto sensing relata mudanças de alvos e do modelo em uso. A conclusão de projeto é separar sucesso de comando,execução e aquisição visual; não há nessas páginas uma garantia de que cada callback represente um frame novo. [T12,T13,T15]

`SmartTrackCapability` publica tipos suportados; `AutoSensingInfo` publica uma lista de alvos; `SpotLightTarget` admite índice,localização e retângulo. Uma lista com vários objetos é um conjunto de candidatas, não uma seleção automática autorizada. [T16,T17,T18]

## 2. Limites de associação documentados por modelo

|Fonte/modelo|Limite relevante|Consequência|
|---|---|---|
|Air3S manualv1.0|Oclusão prolongada,alteração de forma,semelhança visual e sujeitos próximos podem comprometertracking;perda pode iniciar tentativa de redetecção mantendo movimento.|Não usar a expressão “alvo perdido” como prova de parada física; não assumir que reaparição é a mesma entidade.|
|Mavic4Pro manualv1.2|Admite troca de sujeito quando passam próximos; descreve condições de visibilidade e movimento para FocusTrack.|Uma caixa e um índice consistentes podem acompanhar o sujeito errado.|
|FAQ DJI multissérie|Luz,enquadramento,mudança de postura,movimento rápido e alvo semelhante próximo são causas de erro.|Uma regra de continuidade precisa ter estado de ambiguidade/qualidade, não apenas presença da caixa.|

Fontes:[T06,T07,T08]. Os limites não foram medidos nesta bancada. A especificação de um modelo não foi transferida para outro.

A mudança de câmera/lente/crop/rotação é uma lacuna especialmente importante para o contrato. Nas páginas examinadas não há garantia de identidade entre câmeras. **Proposta local:** toda mudança de origem ou transformação geométrica altera a epoch correspondente; a mesma coordenada normalizada não mantém significado sem essa origem. Uma transformação calibrada pode converter coordenadas, mas não prova identidade ou autorização.

Não foi incorporado um rastreador acadêmico. O requisito concreto de ensaio é simples: o oráculo sintético deve identificar objetos A/B independentemente do índice do rastreador. Caso contrário, um teste que só verifica “ID permaneceu7” passa mesmo quando o fornecedor mudou de pessoa. Isso decorre dos erros de troca já admitidos nos manuais.

## 3. Crítica do desenho proposto pelo agente principal

**Seleção explícita escopada em sessão:** adequada, com um complemento: a confirmação deve referir-se a uma candidata específica, sua origem,frame/seq,selection_epoch e prazo. Um clique atrasado não pode confirmar a caixa que ocupou depois a mesma região.

**Observação por componente R018:** adequada. Preserve a diferença entre aquisição,recepção e inferência. Câmera,detector,associador e estado da missão podem ter relógios e ritmos distintos. Um callback recente não torna recente uma aquisição. A perda do canal de observação deve retirar a sustentação da conclusão mesmo que a missão ainda apareça como running.

**Perda/oclusão suspende continuidade:** adequada como política conservadora local. A bancada deve aplicar a semântica que recebeu e qualificar o tipo de oclusão; não pode detectar uma oclusão que não foi observada/reportada. Estado validado significa consistência das declarações e evidências disponíveis, não certificação física.

**Candidata de reassociação não herda identidade/autorização:** essencial. O histórico pode manter a hipótese “talvez seja o alvo anterior”, mas a hipótese não reativa a seleção. Nova seleção cria novoepoch, inclusive se o índice reaparecer igual.

**Timeout e ordem temporal:** o prazo conta desde a última observação qualificada. Duplicatas,heartbeats,erros ou ACKs não o renovam. Comparação de sequência é local à origem; reset,wrap ou troca de clock precisam de epoch explícita. Eventos conflitantes com a mesma identidade temporal merecem quarentena, não “último vence”.

**Sem autoridade de atuadores:** deve ser invariante de todas as transições. A palavra “suspender” na saída descreve a conclusão local. Uma integração futura com hardware precisaria tratar separadamente pedido de parada,confirmação do comando e observação do comportamento; isso não faz parte desta R019.

O ponto ainda não resolvido por umaFSM é a associação incorreta que chega com índice,confiança e timestamps aparentemente válidos. Só checagens de esquema não identificam esse caso. A saída deve continuar explicitamente condicional à evidência de associação e à fidelidade do fornecedor. Não denominar esse resultado“identidade verificada”.

## 4. Requisitos verificáveis

`requisitos_verificaveis.json` eCSV contêm 22 requisitos,com prioridade,cenário e resultado esperado. Os testes decisivos cobrem: troca de sujeito com mesmoID; índice reutilizado; confirmação obsoleta; callback após cancelamento; heartbeat sem nova aquisição; frame fora de ordem; câmera/modelo alterado; candidato de reassociação; lista ambígua; timeout; camposnull/unknown; e invariância de`actuator_authority=false`.

Os requisitos são propostas locais derivadas da documentação e do escopoR019, não promessas de comportamento internoDJI. Nenhum controlador foi implementado por esta frente. A revisão de código ficou com a frente indicada pelo agente principal.

## Fontes abertas

- **T01** — [ActiveTrackOperator — Mobile SDK legado](https://developer.dji.com/api-reference/android-api/Components/Missions/DJIActiveTrackMissionOperator.html). Referência da pesquisa:`turn297899745view3`. Métodos e fluxo; ressalvas por modelo Mavic Air2/Air2S e M300RTK; inconsistência em acceptConfirmation observada em turn582001806view6.
- **T02** — [ActiveTrackTrackingState — Mobile SDK legado](https://developer.dji.com/api-reference/android-api/Components/Missions/DJIActiveTrackTrackingState.html). Referência da pesquisa:`turn297899745view4`. Índice, retângulo, categorias, confiança e cannotConfirmReason; não apresenta identidade biométrica ou estabilidade global do índice.
- **T03** — [ActiveTrackMissionEvent — Mobile SDK legado](https://developer.dji.com/api-reference/android-api/Components/Missions/DJIActiveTrackMissionEvent.html). Referência da pesquisa:`turn297899745view5`. Validade condicional do campo trackingState e estado anterior/atual.
- **T04** — [ActiveTrackMission — Mobile SDK legado](https://developer.dji.com/api-reference/android-api/Components/Missions/DJIActiveTrackMission.html). Referência da pesquisa:`turn297899745view6`. Seleção por retângulo versus índice; métodos usam campos diferentes.
- **T05** — [ActiveTrackState — Mobile SDK legado](https://developer.dji.com/api-reference/android-api/Components/Missions/DJIActiveTrackMissionState.html). Referência da pesquisa:`turn336561714view4`. FINDING_TRACKED_TARGET significa perda e busca do alvo anterior.
- **T06** — [Air3S User Manual v1.0,2024.10](https://dl.djicdn.com/downloads/DJI_Air_3S/UM/20260423/DJI_Air_3S_um_en.pdf). Referência da pesquisa:`turn336561714view2`. Leitura dirigida FocusTrack, páginas29–31 impressas, especialmente página30; diretório20260423 não é versão do conteúdo.
- **T07** — [Mavic4Pro User Manual v1.2,2025.09](https://dl.djicdn.com/downloads/mavic-4-pro/20250925/DJI_Mavic_4_Pro_User_Manual_v1.2_en.pdf). Referência da pesquisa:`turn627764185view5`. Leitura dirigida FocusTrack,páginas30–33 impressas; modos, limites, trocas de sujeitos próximos.
- **T08** — [DJI Support — FAQs FocusTrack/ActiveTrack](https://repair.dji.com/help/content?customId=01700006813&lang=en&paperDocType=ARTICLE&re=US&spaceId=17). Referência da pesquisa:`turn582001806view2`. Causas de falha e troca: luz,enquadramento,movimento,postura,alvo semelhante próximo; lista multissérie não substitui manual de modelo.
- **T09** — [IIntelligentFlightManager — MSDKv5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IIntelligentFlightManager/IIntelligentFlightManager.html). Referência da pesquisa:`turn917804551view6`. API desde 5.14; auto sensing, gestores separados, tipos de alvo INDEX/LOCATION/RECT.
- **T10** — [IntelligentFlightInfo — MSDKv5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IIntelligentFlightManager/IIntelligentFlightManager_IntelligentFlightInfo.html). Referência da pesquisa:`turn706857755view0`. Lista de missões suportadas pelo dispositivo conectado, missão em execução,auto sensing.
- **T11** — [AutoSensingTarget — MSDKv5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IIntelligentFlightManager/IIntelligentFlightManager_AutoSensingTarget.html). Referência da pesquisa:`turn706857755view1`. Tipo,índice,retângulo,label; contrato não declara índice como identidade persistente.
- **T12** — [ISmartTrackMissionManager — MSDKv5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IIntelligentFlightManager/IIntelligentFlightManager_ISmartTrackMissionManager.html). Referência da pesquisa:`turn627764185view2`. Callbacksstart/stop/updateMissionTarget e listenersde capacidade/informação; disponibilidade precisa qualificação por dispositivo.
- **T13** — [SmartTrackInfo — MSDKv5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IIntelligentFlightManager/IIntelligentFlightManager_SmartTrackMissionManager_SmartTrackInfo.html). Referência da pesquisa:`turn706857755view2`. isRunning é informação de execução; não é enum de confiança ou prova de identidade.
- **T14** — [SmartTrackTarget — MSDKv5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IIntelligentFlightManager/IIntelligentFlightManager_SmartTrackMissionManager_SmartTrackTarget.html). Referência da pesquisa:`turn706857755view3`. getIndex/setIndex; nenhuma garantia publicada nesta página de persistência global.
- **T15** — [AutoSensingInfoListener — MSDKv5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IIntelligentFlightManager/IIntelligentFlightManager_AutoSensingInfoListener.html). Referência da pesquisa:`turn917804551view7`. Callbacksde alvo e mudança do modelo em execução; atualização não equivale a instante de aquisição comprovado.
- **T16** — [SmartTrackCapability — MSDKv5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IIntelligentFlightManager/IIntelligentFlightManager_SmartTrackMissionManager_SmartTrackCapability.html). Referência da pesquisa:`turn379015597view2`. getSupportedTargetTypes; não é garantia sobre todos modelos.
- **T17** — [AutoSensingInfo — MSDKv5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IIntelligentFlightManager/IIntelligentFlightManager_AutoSensingInfo.html). Referência da pesquisa:`turn379015597view0`. Lista de candidatos e estado do auto sensing.
- **T18** — [SpotLightTarget — MSDKv5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IIntelligentFlightManager/IIntelligentFlightManager_SpotLightManager_SpotLightTarget.html). Referência da pesquisa:`turn379015597view1`. Tipos de alvoíndice,localização e retângulo; leitura dirigida dos membros.

## Continuidade de trabalho

PesquisaDJI R019 consolidada. Próxima frente atribuída: leitura sequencial do índice RAP1 source_registry v0.633.1,arquivo`1LAxG6iZ0qKjNvy-audsts3iS57mPbD4S.raw.txt`,com cobertura separada em`registry_reading/`. Fontes externas listadas nesse índice não serão contadas como lidas.
