# DJI: percepção, controle, energia e continuidade — subsídio à GPT.2031

Data da consulta: 13/12/2026. Esta passagem pesquisou documentação pública primária, incluindo páginas de produto, manuais e SDKs. Não houve ensaio em drone, acesso a firmware proprietário nem leitura de todas as páginas de todos os manuais DJI. Os resultados abaixo são documentação de fabricante e propostas de transferência arquitetural, separadas de resultados medidos.

## 1. Achados que mais alteram a roupagem

1. O nome de um tópico não garante a natureza física do dado. A documentação OSDK descreve tópicos chamados RAW como saídas já filtradas da IMU. O contrato precisa registrar o processamento anterior.
2. Receber um pacote novo não prova que cada grandeza nele foi atualizada. OSDK documenta altura que pode congelar sem flag de validade e GPS fundido cujo latitude/longitude pode parar enquanto altitude continua. A validade deve ser por componente.
3. Estabilidade de atitude, manutenção de posição, percepção de obstáculos, seguimento de sujeito e identificação pessoal são capacidades distintas. Perder uma delas exige reavaliar as ações que dependem especificamente dela.
4. Navegação sem GNSS depende de referências alternativas observáveis. Uma aeronave que retorna pela memória visual de um caminho não demonstra localização global irrestrita sem satélite.
5. TOPS, duração nominal e proteção de bateria não constituem garantias operacionais completas. Precisão numérica, esparsidade, temperatura, carga, regime de voo e função ativa precisam acompanhar cada número.

As propostas da seção 8 derivam desses achados, mas não são uma descrição do algoritmo proprietário DJI.

## 2. Sensores e estado físico

A documentação DJI descreve uma controladora que reúne comandos e sensores e ajusta o empuxo das hélices. IMUs contêm acelerômetro e giroscópio, têm dependência térmica e podem exigir calibração. Redundância depende do modelo: o exemplo legado cita duas IMUs no Phantom 4 e até três no M600. [S01]

Como explicação física geral, acelerômetros medem força específica no referencial do sensor; a estimação de aceleração translacional requer tratar gravidade e orientação. Giroscópios fornecem velocidade angular, e integrar medidas com viés faz crescer o erro de orientação. Nenhum dos dois, isoladamente, fornece posição global estável indefinidamente.

| Modalidade | Informação útil | Limitação estrutural a representar na GPT.2031 |
|---|---|---|
| Giroscópio | Variação de orientação | Viés, saturação, vibração, erro acumulado |
| Acelerômetro | Força específica e informação gravitacional sob hipóteses adequadas | Movimento e gravidade precisam ser separados; não é posição |
| Magnetômetro | Referência de direção do campo magnético | Interferência local e calibração |
| Barômetro | Altitude relacionada à pressão | Referência meteorológica, deriva e perturbação aerodinâmica |
| GNSS/RTK | Referência geográfica e, em sistemas adequados, orientação | Bloqueio, multipercurso, qualidade da solução; RTK continua dependente de satélites |
| Visão monocular/binocular | Aparência, movimento aparente e geometria | Iluminação, textura, oclusão, escala/calibração e campo de visão |
| LiDAR/ToF | Distância por medição ativa | Refletividade, ângulo, alcance e luz ambiente |
| Radar mmWave | Retornos eletromagnéticos e percepção complementar | Geometria/material do objeto e configuração específica |
| Gimbal/encoders | Orientação da câmera relativamente à aeronave | Limites mecânicos e desacoplamento entre câmera e corpo |

A tabela é uma decomposição geral de engenharia. Para atribuir uma capacidade a uma aeronave concreta é necessário usar a especificação correspondente, como nas seções seguintes.

### Referenciais e altitude são parte do dado

DJI documenta corpo com eixos frente–direita–baixo e referencial NED. Atitude, comando relativo ao corpo e deslocamento relativo ao mundo não são intercambiáveis. [S02]

A documentação de altitude distingue altura relativa à decolagem, altitude fundida iniciada pelo barômetro, altura elipsoidal GNSS/RTK e distância ao objeto abaixo. Misturar esses valores pode produzir erros sem qualquer falha numérica aparente. [S05]

Uma implementação deve transportar, junto do valor, a unidade, o referencial, o zero físico, a orientação da transformação, a versão da calibração e a origem temporal. Um número finito com unidade correta ainda pode ser semanticamente errado.

### Telemetria não equivale ao sensor bruto

Para M210V2/M300, OSDK anuncia quaternion a até 200 Hz; aceleração e velocidade angular RAW a até 400 Hz, ambas já filtradas. Alguns tópicos usam NEU/FRU, enquanto outros usam NED/FRD. HEIGHT_FUSION pode reter o último valor fora de alcance sem flag valid. GPS_FUSED pode congelar latitude/longitude sem congelar altitude. [S04]

O guia MSDK legado fala em estado a até 10 Hz e o guia OSDK em até 200 Hz; são interfaces específicas, não uma medição da frequência interna de cada malha de controle. [S01, S03]

No M210, o acesso estéreo documentado oferece imagens e disparidade com resoluções e frequências próprias: VGA frontal 10/20 fps, QVGA 20 fps e disparidade QVGA 10 fps. Os metadados incluem índices e timestamps; a página menciona sincronização de exposição e de relógio no M210 V2. Isso não prova acesso equivalente em modelos de consumo. [S08]

O guia Time Sync do M210 V2 distingue relógio da controladora de UTC e registra UTC igual a zero antes da disponibilidade dos satélites. Zero, portanto, pode ser um sentinel de ausência, dependendo do contrato daquela interface. [S07]

## 3. Localização sem GPS e percepção de obstáculos

### Air 3S

A especificação identifica visão binocular omnidirecional, LiDAR frontal e IR inferior. Alcances de medição: frente/trás 0,5–18 m; laterais 0,5–30 m; cima 0,5–18 m; baixo 0,3–14 m. Velocidades efetivas publicadas: frente até 15 m/s, trás/lados até 14 m/s, vertical até 6 m/s. LiDAR frontal noturno: 0,5–25 m; IR inferior: 0,3–8 m, com refletividade >10%. Visão requer textura e luz >1 lux; embaixo, refletividade difusa >20%. [S11]

A FAQ diferencia dois domínios: percepção noturna omnidirecional com textura e >1 lux; memória do caminho para retorno sem satélite com textura e >10 lux. Abaixo de 1 lux, o LiDAR ainda oferece percepção frontal; isso não torna a cobertura omnidirecional equivalente. [S12]

O manual Air 3S alerta para degradação em água, vidro, superfícies uniformes/repetitivas e objetos estreitos. Sport desativa a evitação. Sem visão utilizável e com GNSS fraco/interferência de bússola, pode ocorrer ATTI, com deriva e sem pairar/frear automaticamente. [S13]

### Mavic 4 Pro

O anúncio oficial DJI Europe descreve seis sensores fisheye de baixa luz, dois processadores e percepção a 0,1 lux; também descreve retorno por posicionamento visual e construção de mapa em condições adequadas. O número/modelo dos chips e a arquitetura interna de inferência não aparecem nesse anúncio. [S14]

O manual v1.2 delimita a visão inferior, na ausência de GNSS, com melhor desempenho entre 0,5 e 30 m. LiDAR frontal falha com refletividade abaixo de 10%, vidro e luz excessiva >20.000 lux. Estas condições precisam permanecer associadas ao modelo e à revisão documental. [S16]

### Matrice 400

O conjunto combina visão binocular/fisheye, LiDAR horizontal rotativo, LiDAR superior, IR inferior e radar mmWave em seis direções. LiDAR rotativo: 0,5–100 m no ensaio publicado de 100.000 lux/refletividade 10%; campo 360°×58°, 520.000 pontos/s, 905 nm. Para fio de 21,6 mm, há ensaio específico de 35 m, com geometria e luz definidas. Radar: 36 m para fio de 12 mm e 50 m para 21,6 mm. [S20]

A FAQ condiciona desempenho à geometria, material e ambiente; afirma que o sistema não evita ativamente objetos rápidos. Montar o paraquedas AP100 desativa radares traseiro e inferior, reduzindo a detecção de obstáculos pequenos nessas direções. A configuração física altera a capacidade efetiva. [S21]

### Neo original

É um contraexemplo útil à generalização por marca: a página oficial declara que DJI Neo não oferece evitação de obstáculos. [S18] A especificação inclui resistência ao vento de 8 m/s e gimbal mecânico de um eixo, complementado por estabilização eletrônica em modos compatíveis. [S17] Posicionamento visual inferior não deve ser convertido em uma alegação de cobertura anticolisão.

## 4. Controle de atitude, posição, vertical e rajadas

A explicação a seguir é de controle de multicópteros em geral, sem atribuir à DJI uma implementação PID, EKF ou MPC específica.

A controladora precisa estimar como o corpo está orientado, comparar estado e intenção e distribuir esforço entre motores. Para deslocar-se horizontalmente, o veículo inclina o vetor de empuxo; para preservar altura ao inclinar-se, precisa manter componente vertical suficiente. O vento muda as forças externas e a diferença entre movimento em relação ao solo e movimento em relação ao ar.

É útil decompor isso em níveis:

- Regulação rápida de velocidades angulares e atitude.
- Regulação de velocidade e posição quando os sensores sustentam essas grandezas.
- Planejamento de rota, aproximação, seguimento e retorno.
- Arbitragem de comandos e tratamento de degradação.
- Supervisão de energia, temperatura e comunicação.

Esses níveis não devem depender todos da mesma latência de uma inferência sem prazo garantido. Um planejador semântico pode solicitar um objetivo; a camada que realmente sustenta o corpo necessita limites e ciclos de execução próprios.

A especificação Air 3S anuncia resistência ao vento de 12 m/s. [S11] A do Matrice 400 também anuncia 12 m/s, explicitamente em decolagem e pouso. [S20] Isso não informa, por si, o espectro de rajadas testado, overshoot, tempo de acomodação ou margem de empuxo sob cada carga. Um valor máximo não substitui uma curva de resposta nem uma garantia contra qualquer rajada abaixo dele.

O gimbal controla orientação da câmera por motores e realimentação giroscópica; suas capacidades e limites variam por produto. Uma imagem estabilizada não demonstra ausência de movimento do corpo. [S10]

No guia OSDK legado, a autoridade é arbitrada entre controle remoto, aplicativo móvel e computador embarcado, com prioridade do rádio. [S06] Esta é evidência de uma arquitetura de arbitragem naquela família; não é autorização para assumir interfaces idênticas em qualquer drone.

## 5. Pessoa, rosto, alvo marcado e acompanhamento

Há quatro perguntas diferentes:

1. Existe um objeto da classe pessoa na imagem?
2. Qual região corresponde ao sujeito selecionado?
3. O objeto acompanhado agora é a continuação temporal do anterior?
4. Quem é essa pessoa em termos de identidade biométrica?

Uma resposta positiva às primeiras não estabelece a quarta.

No Spark, a API FaceAware define detecção de rosto como etapa de PalmLaunch, com estados de ativação e falha por ausência de rosto. A documentação consultada não demonstra identificação nominal persistente do indivíduo. [S19]

A linha Matrice 4 documenta detecção de pessoas/sujeitos, veículos e embarcações; FlightHub 2 documenta alertas, registro de reconhecimento e Smart Track. As fontes descrevem classes e seguimento, sem demonstrar identificação biométrica universal. [S22, S23]

O manual Air 3S registra risco de troca involuntária de sujeito quando alvos passam próximos. Também descreve tentativa de redetecção após oclusão, seguida de pairar/sair de ActiveTrack se a recuperação falha. [S13]

Um exemplo aberto OSDK do M210 usa KCFcpp para mover o gimbal em direção à caixa delimitadora selecionada. É uma demonstração de realimentação imagem→erro→gimbal. Ela não revela o algoritmo proprietário do ActiveTrack nem, por si, faz a aeronave seguir fisicamente o alvo. [S09]

Para a roupagem, identidade do objetivo, identidade do sujeito percebido, consentimento/autorização e confiança do rastreador devem ocupar campos distintos. Um rastreador reanexado a outro objeto não pode conservar silenciosamente a mesma autorização.

## 6. Processamento embarcado e energia

O anúncio Mavic 4 Pro fornece a contagem de dois processadores, mas não especifica modelos de SoC, clocks, quantidade de SRAM, largura de banda ou pesos da rede. [S14] Esses campos permanecem desconhecidos nesta passagem. Esquemas de CPU/ISP/NPU/controladora separados são possibilidades de engenharia, não uma descoberta da organização interna daquele modelo.

Manifold 3, acessório de computação para plataformas Enterprise, tem especificação pública: 16 GB LPDDR5, SSD de 256 GB, potência nominal 33 W, massa 120±5 g e até 100 TOPS em INT8 esparso. [S24] A FAQ divide a capacidade em GPU 60 TOPS + DLA 40 TOPS e condiciona potência ao ambiente térmico. [S25] É um módulo adicional; não se deve atribuir essas características à controladora interna dos drones.

O tutorial PSDK informa Linux 5.10, JetPack 5.1.3 e PSDK 3.12.0. Há divergência entre o tutorial, que publica 14 V para E-Port V2 do Matrice 400, e a página de especificações, que publica 24 V. Essa diferença foi preservada como pendência; não produzir instrução elétrica com base em uma escolha arbitrária. [S24, S26]

### Bateria e BMS

O SDK atual expõe capacidade cheia/restante em mAh, percentual, temperatura, tensão da bateria/células em mV, corrente em mA, ciclos e versão de firmware. No contrato MSDK consultado, corrente negativa significa descarga e positiva significa carga. [S28]

mAh é carga elétrica, não energia. Para comparar plataformas, usar Wh/J e preservar a tensão; para estimar consumo instantâneo, usar tensão×corrente com convenção de sinal explícita. A página de bateria Air 3S informa 4.276 mAh, 14,6 V e 62,5 Wh. [S29]

O guia Smart Battery relaciona controlador e bateria à estimação de tempo restante e alerta de baixo nível; também distingue capacidade atual de capacidade ao longo da vida. [S27] O manual Mavic 4 Pro documenta mecanismos para anormalidades de recarga: sobrecorrente, curto, sobrecarga, sobretensão do carregador e temperatura inadequada. [S16] Essas proteções não devem ser convertidas em uma alegação genérica de desligamento seguro durante voo.

A bateria TB100 do Matrice 400 é publicada como 20.254 mAh, 48,23 V, 977 Wh e 13S. [S20] A escala energética é muito diferente de um acessório computacional de 33 W: calcular potência de inferência isolada não prevê autonomia de toda a aeronave.

Como regra proposta à GPT.2031, a missão deve ser admissível somente quando a estimativa conservadora de energia restante cobre ação, retorno/recuperação e reserva. Esse é um requisito sugerido, não uma fórmula divulgada da DJI.

## 7. Automação e limites de evidência

Retorno, pouso, trajetórias, seguimento e evitação são políticas diferentes, ativadas por estados diferentes. A disponibilidade de um sensor não prova que aquela política está ativa. A capacidade nominal de frear não prova que existe posição observável suficiente para pairar depois.

Não foram encontrados, nesta passagem, dados primários suficientes para especificar de forma universal:

- Modelo e fabricante de cada IMU, barômetro, processador e circuito de bateria de cada revisão DJI.
- Taxas internas completas das malhas, escalonamento, latências de pior caso e parâmetros de controle.
- Arquitetura exata e pesos das redes de ActiveTrack/APAS.
- Curvas completas de erro versus luz, textura, velocidade, chuva, sujeira, vibração e deriva.
- Probabilidade de falha e cobertura diagnóstica de todas as funções.
- Garantia de identificação facial pessoal persistente.
- Equivalência entre firmware/regiões/acessórios de modelos distintos.

Ausência desses detalhes nesta busca não prova que nunca foram publicados. Os campos ficam explicitamente sem confirmação.

## 8. Refinamentos propostos para GPT.2031

Esta seção é uma proposta de engenharia. Precisa ser cruzada com o último checkpoint real antes de ser incorporada.

### 8.1 Contrato por grandeza

Cada amostra deveria transportar: origem física/lógica, modelo e firmware, versão do schema, unidade, referencial, calibração, instante de aquisição, instante de chegada, domínio de relógio, idade máxima admissível, processamento anterior, indicador de qualidade e razão de indisponibilidade. Quando um pacote contém várias grandezas, freshness e validade devem existir por grandeza.

Estados sugeridos: válido observado; estimado; predito sem nova observação; desatualizado; indisponível; incompatível. Zero, nulo e inválido não podem ser colapsados. Um estado derivado precisa apontar os IDs das observações que o sustentam.

### 8.2 Capacidade condicionada

Representar cada capacidade como predicado verificável sobre sensores, modo, ambiente, energia e configuração. Exemplos: manter atitude, manter altura, manter posição horizontal, detectar obstáculo frontal, evitar obstáculos em todas as direções, manter identidade temporal do alvo.

Perder visão frontal não é o mesmo que perder altura. Perder posição não é o mesmo que perder atitude. Registrar explicitamente qual garantia deixou de valer permite reduzir ação de maneira proporcional.

### 8.3 Separação de planejamento e execução

Um LLM pode propor intenção, explicar estado ou revisar missão; a execução física deve validar uma ação tipada contra o estado atual e um envelope temporal/energético. Uma chamada atrasada não deve produzir um comando tardio depois que suas precondições expiraram.

O estado seguro é definido pela dinâmica do sistema. Comando zero não equivale universalmente a segurança: cortar sustentação de um veículo aéreo pode ser uma ação perigosa. A integração precisa definir recuperação específica do atuador e do cenário.

### 8.4 Energia e térmica como estado da missão

Registrar potência, energia, temperatura e capacidade remanescente com unidade e proveniência. Computação degradada por calor pode elevar latência antes de produzir uma falha total. A política precisa observar prazo descumprido, não apenas processo ainda vivo.

TOPS em INT8 esparso não permite estimar diretamente tokens/s de um LLM nem comparar desempenho com a bancada X9. Fazer comparação exige modelo, quantização, batch, comprimento de contexto, memória ocupada, latência e energia medidos no mesmo trabalho.

### 8.5 Ensaios sintéticos prioritários

| Ensaio | Evidência a exigir |
|---|---|
| Pacote novo com latitude antiga | Campo antigo não é promovido a atual por timestamp do pacote |
| Tópico RAW já filtrado | Proveniência preserva estágio anterior; dado não recebe rótulo bruto físico |
| Troca NED/NEU ou FRD/FRU | Conversão explícita e detecção de referencial incompatível |
| Altura AGL confundida com altitude | Rejeição de uso sem datum/zero correto |
| UTC zero sem sincronização | Ausência temporal distinta de época zero válida |
| Alvo perdido e reencontrado em outro sujeito | Identidade/autorização reavaliadas; sem continuidade presumida |
| GNSS perdido com visão pobre | Capacidade de posição retirada; atitude/altura avaliadas separadamente |
| Sensor desativado por modo/acessório | Capacidade efetiva acompanha a configuração |
| Inferência excede prazo ou aquece | Comando expira; supervisão continua |
| Reserva insuficiente | Missão não consome energia reservada à recuperação |

Esses ensaios avaliam contratos e decisões. Não validam aerodinâmica, controle de voo, desempenho real DJI nem uma roupagem física pronta.

## 9. Cobertura e retomada

Esta passagem cobriu sensores inerciais, referenciais, altitude, sincronização, visão sem GNSS, LiDAR/ToF/radar, obstáculos, rastreamento, rosto/pessoa, gimbal, controle, arbitragem, computação, energia e bateria. Foram selecionadas famílias representativas, incluindo exemplos legados que expõem interfaces técnicas e modelos recentes com sensores mais amplos.

A próxima passagem pode aprofundar os manuais de Matrice 4/400 e variantes Neo 2/Mini 5, extrair matrizes por versão e testar os contratos propostos contra os schemas já existentes da GPT.2031. Não é necessário recomeçar a pesquisa: as fontes abaixo e as respostas de consulta na pasta de trabalho identificam o que foi recuperado.

As respostas brutas de ferramentas são registros internos de recuperação, e não cópias integrais certificadas dos documentos originais. Para publicação externa, usar este relatório, a lista de fontes e artefatos próprios; as fontes web permanecem vinculadas aos URLs do fabricante.

## Fontes primárias

- **S01** — [Flight Controller — Mobile SDK (legado, 2018)](https://developer.dji.com/mobile-sdk/documentation/introduction/component-guide-flightController.html). Consulta: 2026-12-13.
- **S02** — [Flight Control — eixos e referenciais](https://developer.dji.com/mobile-sdk/documentation/introduction/flightController_concepts.html). Consulta: 2026-12-13.
- **S03** — [Flight Controller — Onboard SDK (legado, 2019)](https://developer.dji.com/onboard-sdk/documentation/guides/component-guide-flight-control.html). Consulta: 2026-12-13.
- **S04** — [Telemetry Topics — OSDK M210V2/M300](https://developer.dji.com/onboard-api-reference/group__telem.html). Consulta: 2026-12-13.
- **S05** — [Flight Altitude — OSDK (2020)](https://developer.dji.com/onboard-sdk/documentation/guides/component-guide-altitude.html). Consulta: 2026-12-13.
- **S06** — [Control Authority — OSDK (2017)](https://developer.dji.com/onboard-sdk/documentation/guides/component-guide-control-authority.html). Consulta: 2026-12-13.
- **S07** — [Time Sync — OSDK M210 V2](https://developer.dji.com/onboard-sdk/documentation/guides/component-guide-time-sync.html). Consulta: 2026-12-13.
- **S08** — [Advanced Sensing Stereo Camera — M210](https://developer.dji.com/onboard-sdk/documentation/guides/component-guide-advanced-sensing-stereo-camera.html). Consulta: 2026-12-13.
- **S09** — [Target Tracking Sample — M210](https://developer.dji.com/onboard-sdk/documentation/sample-doc/advanced-sensing-target-tracking.html). Consulta: 2026-12-13.
- **S10** — [Gimbal — Mobile SDK](https://developer.dji.com/mobile-sdk/documentation/introduction/component-guide-gimbal.html). Consulta: 2026-12-13.
- **S11** — [Air 3S — Specifications](https://www.dji.com/air-3s/specs). Consulta: 2026-12-13.
- **S12** — [Air 3S — FAQ](https://www.dji.com/air-3s/faq). Consulta: 2026-12-13.
- **S13** — [Air 3S User Manual — conteúdo v1.0 2024.10, arquivo em diretório 20260423](https://dl.djicdn.com/downloads/DJI_Air_3S/UM/20260423/DJI_Air_3S_um_en.pdf). Consulta: 2026-12-13.
- **S14** — [Mavic 4 Pro — DJI Europe press release, 2025-05-13](https://www.mynewsdesk.com/uk/dji/pressreleases/dji-mavic-4-pro-unlocks-shots-from-any-angle-for-aerial-narrators-3385627). Consulta: 2026-12-13.
- **S15** — [Mavic 4 Pro — Specifications (ES)](https://www.dji.com/es/mavic-4-pro/specs). Consulta: 2026-12-13.
- **S16** — [Mavic 4 Pro User Manual v1.2 2025.09](https://dl.djicdn.com/downloads/mavic-4-pro/20250925/DJI_Mavic_4_Pro_User_Manual_v1.2_en.pdf). Consulta: 2026-12-13.
- **S17** — [DJI Neo — Specifications](https://www.dji.com/neo/specs). Consulta: 2026-12-13.
- **S18** — [DJI Neo — Support](https://www.dji.com/support/product/neo). Consulta: 2026-12-13.
- **S19** — [FaceAware — IntelligentFlightAssistant Android API](https://developer.dji.com/api-reference/android-api/Components/IntelligentFlightAssistant/DJIIntelligentFlightAssistant.html). Consulta: 2026-12-13.
- **S20** — [Matrice 400 — Specifications](https://enterprise.dji.com/matrice-400/specs). Consulta: 2026-12-13.
- **S21** — [Matrice 400 — FAQ](https://enterprise.dji.com/matrice-400/faq). Consulta: 2026-12-13.
- **S22** — [Matrice 4 series — official product page (search-text usable; open empty)](https://www.dji.com/matrice-4-series). Consulta: 2026-12-13.
- **S23** — [FlightHub 2 — Release notes, AI recognition](https://fh.dji.com/user-manual/en/release-notes/release-notes-public.html). Consulta: 2026-12-13.
- **S24** — [Manifold 3 — Specifications](https://enterprise.dji.com/manifold-3/specs). Consulta: 2026-12-13.
- **S25** — [Manifold 3 — FAQ](https://enterprise.dji.com/manifold-3/faq). Consulta: 2026-12-13.
- **S26** — [Manifold 3 — PSDK hardware tutorial (2026-03-18)](https://developer.dji.com/doc/payload-sdk-tutorial/en/manifold-quick-start/manifold-development-introduction/manifold-product.html). Consulta: 2026-12-13.
- **S27** — [Smart Battery — Mobile SDK (legado)](https://developer.dji.com/mobile-sdk/documentation/introduction/component-guide-battery.html). Consulta: 2026-12-13.
- **S28** — [BatteryKey — MSDK v5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IKeyManager/Key_Battery_BatteryKey.html). Consulta: 2026-12-13.
- **S29** — [Intelligent Flight Battery Technical Specifications](https://support.dji.com/help/content?customId=en-us03400006564&documentType=artical&lang=en&paperDocType=paper&spaceId=34). Consulta: 2026-12-13.

