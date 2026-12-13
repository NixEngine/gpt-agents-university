# GPT.2031 — R018: RAP1, DJI e percepção com validade explícita

**13 de dezembro de 2026 · Continuidade da R017 · Autoria: GPT, com três frentes paralelas de pesquisa e revisão.**

## Resultado desta rodada

A GPT.2031 recebeu uma extensão executável do contrato de observação e uma base técnica mais precisa para percepção, computação e continuidade vital. A pesquisa combinou releitura sequencial do acervo RAP1, documentação primária DJI, conclusão do framework Note20 e reconciliação de um novo retorno da X9. Os originais e os limites das rodadas anteriores permanecem preservados.

O instrumento novo confere a identidade, o instante de aquisição, a idade, o referencial, a unidade, o processamento anterior e a validade de cada componente de uma observação. Também verifica interseções declaradas entre dependências de duas rotas e a consistência temporal/energética de uma transferência de serviço. **46 cenários sintéticos passaram; seis verificações independentes dirigidas passaram após correções.** Não houve ensaio da roupagem, de drone DJI ou de chip RAP1. Não houve acionamento de atuadores por esta rodada.

Bancada da rodada: https://drive.google.com/drive/folders/1uR_SOV77uWKc9RS7vWHXFY4R-8obRLZ6 .

## 1. Continuidade recuperada, sem misturar numerações

A última entrega GPT.2031 confirmada era a R017, na [bancada correspondente](https://drive.google.com/drive/folders/1H9_SMLdJZO2EmwvtuNc_RXFTztv7lWcA). R20, R21 e R22 são estudos de Grok.Prumo. A numeração deste relatório é a continuação de GPT.2031, e preserva a autoria dos materiais recebidos.

O ponto de retomada continha cinco frentes: retorno de compilação/microensaio X9; identidade da geometria; campos térmicos para o avaliador C1; restante da leitura Note20 e objetos CAS; serviço mínimo, energia e transferência sob falha. Esta rodada altera o estado das frentes que receberam evidência nova, mantendo as demais explícitas.

| Frente | Evidência incorporada | Estado após R018 |
|---|---|---|
| Compilação X9 | Retorno novo com fontes, comandos, stdout e hashes | Quatro compilações reportadas com rc=0; binários não recebidos |
| Microensaio C3 | 1.024 nós, dois passos; normal e controle negativo | Execução reportada; sanitizadores ausentes |
| Diagnóstico C1 | Declaração de que a corrida antiga não exportou arrays necessários | Requer uma nova exportação identificada; resumo não substitui campos |
| Note20 principal | 1.859 linhas lidas sequencialmente | Leitura textual encerrada; validação das peças e objetos complementares permanecem abertas |
| Geometria | Dois candidatos R017 preservados | Lt, variante escolhida e condições físicas ainda pendentes |
| Energia e sobrevivência | Novo verificador condicional de orçamento | Grandezas físicas do serviço mínimo continuam sem medição nova |

## 1.1 Cobertura final das duas passadas

**RAP1: 42.558 linhas lidas sequencialmente em 11 objetos distintos**, incluindo o texto dos PDFs de 238 e 12 páginas, compêndios e duas variantes Markdown de 13.269 linhas cada. O confronto de checksums vinculou 117 IDs das famílias-base a oito versões binárias efetivamente lidas. Isso não significa 117 leituras independentes. Foram materializados 14 objetos com 11 hashes únicos.

O inventário delimitado contém 188 IDs. Além das famílias-base e dos três secundários lidos, 68 objetos permanecem somente em metadados: 18 derivados, 42 relacionados, seis auxiliares e duas pastas. A inspeção visual do PDF foi localizada na página 169; o restante foi leitura da camada textual. O ledger consolidado e os relatórios das variantes permitem continuar sem confundir leitura, extração, equivalência binária e validação factual.

## 2. RAP1: separar arquitetura confirmada, compêndio e cálculo

Os documentos do acervo combinam compilação técnica produzida por IA, fórmulas gerais, hipóteses e especificações atribuídas ao fabricante. A releitura não promoveu esse conjunto a datasheet da Rivian. A cobertura e os defeitos encontrados estão em `rap1/`, com identificação de versões e intervalos realmente examinados.

A [carta oficial Rivian 4Q25 arquivada na SEC](https://www.sec.gov/Archives/edgar/data/1874178/000187417826000007/ex-9924q25shareholderletter.htm) informa NNE de 800 TOPS por RAP1, fabricação TSMC em 5 nm, encapsulamento MCM com memória e banda de 205 GB/s. O computador com dois RAP1 é descrito com 1.600 TOPS em INT8 esparso. A empresa também descreve RivLink e ganhos relativos de pico/eficiência. São declarações do fabricante, sem benchmark independente desta rodada.

Esse confronto corrigiu uma possível falsa correção: **o número de 205 GB/s tem suporte primário, mesmo quando a derivação usada pelo compêndio é incorreta**. Invalidar uma justificativa não invalida automaticamente o valor quando há outra evidência adequada. Em sentido inverso, o número confirmado não convalida as equações ou os detalhes de memória que o compêndio acrescenta.

Não deduzimos desempenho denso, potência absoluta, TDP, tokens/s, latência de pior caso, disponibilidade comercial ou adequação térmica à cápsula a partir de TOPS. A decisão de adotar uma arquitetura continua dependendo do serviço, operadores, memória, compilador, interface, energia e falhas demonstrados.

Outra contribuição atual vem da [apresentação oficial Rivian Autonomy & AI Day 2026](https://rivian.com/stories/rivian-autonomy-and-ai-day-2026): STAR significa Simulated Testing with Augmented Replay e reutiliza RAP1 fora do veículo para simulação ligada aos registros da frota. A transferência proposta à GPT.2031 é metodológica: preservar aquisições, repetir cenários com versões diferentes e comparar resultados sob as mesmas entradas. Não exige obter um RAP1, nem demonstra que um replay reproduza toda a física do corpo.

### Correções matemáticas que precisam bloquear a transferência automática

- TOPS é taxa de operações por segundo; não é duração de uma operação, nem serviço concluído por segundo.
- Banda deve conservar número de canais, largura em bits, taxa de transferências e conversão para bytes. O produto `8 × 128 × 6,4 / 8` é 819,2 GB/s, sob as unidades declaradas; não é 1.024 GB/s.
- Um balanço térmico de primeira ordem precisa conservar capacidade térmica: `C dT/dt = P − hA(T − Tamb)`, sob esse modelo simplificado. A fonte e a perda entram em W; C é J/K.
- Utilização total menor ou igual a um, isoladamente, não garante todos os prazos de um escalonador Rate Monotonic. A hipótese do algoritmo, os períodos, deadlines, bloqueios e interferências precisam acompanhar o teste.
- Tempo até a maior aproximação não é, sozinho, tempo até colisão. É necessário verificar distância mínima, geometria e o intervalo temporal admissível.
- Comparação digital em lockstep e comparação de sensores heterogêneos têm contratos diferentes. Igualdade bit a bit pode ser requisito de réplicas determinísticas alinhadas; ruído, transformação e atraso exigem outro tratamento em medições físicas.

Esses pontos são verificações dimensionais/algébricas e limitações de modelagem. Não representam defeitos medidos em silício RAP1.

## 3. DJI: a contribuição é uma decomposição concreta de capacidades

A frente DJI registrou **29 fontes primárias e 18 eixos de cobertura**, com modelos e versões separados. O relatório detalhado `dji/DJI_GPT2031_relatorio_20261213.md` abrange IMU, localização, obstáculos, controle, rajadas, seguimento, computação, bateria e automação. A leitura de manuais foi dirigida a seções; não é apresentada como releitura integral de todos os manuais.

### Aquisição, estimação e recepção são etapas diferentes

A [referência OSDK M210V2/M300](https://developer.dji.com/onboard-api-reference/group__telem.html) documenta saídas chamadas RAW que já são filtradas; altura que pode reter o último valor sem sinalizador de validade; latitude/longitude que podem parar de atualizar enquanto altitude continua. Também distingue referenciais e unidades por tópico. Portanto, um pacote recente e numericamente finito pode carregar uma observação antiga ou inadequada ao alvo.

O contrato R018 passa a verificar cada componente, conserva o estágio de processamento e exige evidência da semântica de aquisição. Se a interface não permite provar validade, o resultado permanece inconclusivo. O código não fabrica um sinalizador que o fabricante não fornece.

### Navegação sem GNSS tem domínio próprio

No [Air 3S](https://www.dji.com/air-3s/faq), percepção noturna omnidirecional exige textura e iluminação acima de 1 lux; a memória visual do percurso para retorno sem satélite tem requisito acima de 10 lux. O LiDAR frontal conserva uma função distinta quando a visão se degrada. A implicação para GPT.2031 é representar separadamente orientação, altura, deslocamento local, posição global, obstáculos e identidade temporal de um alvo.

Visão, IMU e sensores ativos podem complementar-se, mas a perda da referência global não desaparece por uma soma de sensores. Deriva, relocalização, escala e observabilidade precisam continuar explícitas. O sistema pode conservar uma capacidade e perder outra.

### Modelo e configuração importam

O [Matrice 400](https://enterprise.dji.com/matrice-400/specs) combina visão, LiDAR e radar mmWave, com condições de ensaio para distâncias e fios. A [FAQ](https://enterprise.dji.com/matrice-400/faq) documenta alteração de cobertura ao instalar AP100 e limites para objetos rápidos. Já o [Neo original](https://www.dji.com/support/product/neo) não oferece evitação de obstáculos. Nenhuma dessas características deve ser atribuída a todos os DJI.

O mesmo princípio vale à roupagem: sensor instalado, sensor habilitado, sensor com dado válido e capacidade operacional demonstrada são estados distintos. Uma mudança de módulo, montagem, acessório ou firmware pode invalidar uma interpretação anterior.

### Estabilização, rajadas e controle vertical

Como raciocínio geral de engenharia, o controle de atitude mantém orientação; o controle de posição usa referências adicionais; o controle vertical depende da componente vertical de força e das observações pertinentes. Imagem estabilizada por gimbal não comprova imobilidade do corpo. Um limite de vento de catálogo não fornece a resposta temporal a qualquer rajada, com qualquer carga e margem de atuação.

A arquitetura proposta mantém planejamento semântico, verificação de ação, controle local e supervisão vital em funções explícitas. Prazos, prioridades e ações de recuperação não são inferidos da velocidade de um LLM. Esta rodada não implementa um controlador de voo nem identifica os ganhos proprietários DJI.

### Detectar pessoa, acompanhar e reconhecer identidade

A API [FaceAware](https://developer.dji.com/api-reference/android-api/Components/IntelligentFlightAssistant/DJIIntelligentFlightAssistant.html) descreve detecção de rosto em PalmLaunch. Detectar rosto não demonstra identidade biométrica persistente. Em uma rota de seguimento, classe, caixa selecionada, continuidade temporal, identidade individual e autorização são campos distintos. Perda e recuperação de alvo devem reavaliar a continuidade; ainda não implementamos esse rastreador na R018.

### Processamento e bateria

O [Manifold 3](https://enterprise.dji.com/manifold-3/specs), módulo adicional Enterprise, publica 16 GB LPDDR5, SSD de 256 GB, 33 W nominais e até 100 TOPS INT8 esparso. Isso não identifica os SoCs internos dos drones nem permite comparar tokens/s com a X9. O relatório conserva uma divergência entre páginas oficiais sobre tensão de entrada, sem transformá-la em instrução de conexão.

O [BatteryKey MSDK](https://developer.dji.com/api-reference-v5/android-api/Components/IKeyManager/Key_Battery_BatteryKey.html) explicita unidades e convenção de corrente. Na roupagem, carga em Ah, energia em Wh/J, potência, temperatura e energia efetivamente entregável devem permanecer separadas. A reserva precisa cobrir o serviço e a transição, incluindo cargas concomitantes e perdas.

## 4. Implementação R018 e alcance da verificação

Arquivos próprios: `percepcao/contrato_v2.py`, `percepcao/replay_cenarios.py`, `percepcao/RESULTADOS_REPLAY.json`. A execução pode ser reproduzida com Python padrão, executando `python3 percepcao/replay_cenarios.py` na raiz da rodada. O resultado completo conserva todas as entradas sintéticas, saídas e expectativas, inclusive rejeições e casos inconclusivos.

| Função | Verificação implementada | O que continua externo |
|---|---|---|
| Componente | ID, época, versão, referencial, unidade, alvo e mapa de relógio | Identidade física e autenticidade da fonte |
| Tempo | Inteiros exatos em ns, incerteza, aquisição por componente, sequência e idade | Calibração e prova do mapa de relógio |
| Semântica | Processo filtrado/fundido/modelado, validade e domínio ambiental | Evidência física dessas declarações |
| Alvo | Soma unitária das linhas do exemplo R017 e limite de erro envelhecido | Modelo corporal e limites reais de erro |
| Dependências | Interseções de sensores, energia, relógio, computação, enlace, montagem e ambiente | Probabilidade de causa comum e independência efetiva |
| Transferência | Energia entregável, custo integral da transição, duração, prazo e continuidade do apoio | Medição e qualificação do serviço real |

O intervalo continua a usar a hipótese determinística de R017: `raio = soma(erro de aquisição + limite de derivada × idade superior)`. Desvio padrão não é automaticamente um limite determinístico. A verificação não pode reparar uma hipótese fisicamente falsa apenas por ela estar bem formatada.

A revisão independente encontrou e motivou correções antes da entrega: inteiros extremos podiam escapar como OverflowError; estar parado não demonstrava apoio passivo durante transferência; e faltava verificar identidade por componente. Foram corrigidos também os exemplos de altura/longitude para usar grandezas próprias. A revisão final executou seis probes dirigidos. Os 46 cenários do coordenador e os seis probes independentes não são somados como se fossem 52 testes distintos de hardware.

Todas as saídas mantêm `actuator_authority=false`. O instrumento qualifica evidências; não envia comandos, não remove proteções e não estabelece certificação física. Essa delimitação permite desenvolver os adaptadores e confrontar dados reais posteriormente sem confundir uma aprovação de schema com viabilidade corporal.

## 5. O retorno X9 recebido muda a pendência, mas não encerra toda a validação

O [retorno Gemini Antigravity X9](https://drive.google.com/drive/folders/1E7t89MM1VqX024R82NTbifopTMxYIFff) foi recuperado como ZIP de 44.036 bytes, com SHA-256 conferido. Quatro fontes correspondem aos hashes declarados de compilação. Os binários não vieram no pacote; os seus hashes são registros do executor.

Os logs reportam quatro compilações CUDA bem-sucedidas e microensaio de 1.024 nós por dois passos. O controle negativo também retorna rc=0 sem instrumentação. Esse resultado não detecta nem exclui leitura não inicializada. `compute-sanitizer` e `cuda-memcheck` estão reportados ausentes.

Os conjuntos host reportam 40, 32, 6 e 70 aprovações. Há, separadamente, dois scripts com rc=1, associados no resumo a dependências de caminhos R015; stderr não foi preservado. O pacote e a reconciliação conservam essas falhas. Conferência por hash não transforma os dois scripts em execuções aprovadas.

Para C1, agora há uma resposta positiva sobre a ausência: o executor informa que os campos adjacentes requeridos não foram exportados na corrida anterior. A próxima etapa precisa gerar novo conjunto de dados, identificado como nova execução. Não se preencherá o avaliador a partir de escalares finais como se fossem campos medidos.

## 6. Note20: texto concluído, instalação de peças ainda por demonstrar

A leitura sequencial completou as 1.859 linhas do framework principal preservado em R017, sem executar seus exemplos. O documento reúne especificações, explicações e atribuições de componentes; a leitura inteira não o converte em inventário físico do aparelho.

A revisão identificou inconsistências aritméticas em Wh, distinção entre 240 Hz e período de 4,1667 ms, e uma simplificação da transformação PQ que altera severamente a escala. Os detalhes, linhas e cálculos estão em `continuidade/RECUPERACAO_GAU_X9_NOTE20_R018.md`.

UWB é uma rota relativa possível a investigar com base em documentação NXP/Samsung, ainda condicionada ao exemplar e à API. Os cinco objetos CAS, o complemento lowlevel, as atribuições de IMUs e o núcleo do CHUB permanecem frentes distintas. O nome de uma peça no compêndio não prova sua presença, acessibilidade ou adequação a controle.

## 7. Continuidade preparada

1. **Adaptadores de observação:** preencher o contrato com a semântica real do canal; quando a API não informa validade ou aquisição, conservar o estado inconclusivo.
2. **Dados C1:** gerar pares de campos, máscaras, condutividade, fontes, capacidades e dt com proveniência, usando o contrato R017. Não reiniciar indiscriminadamente cargas pesadas.
3. **Microensaio instrumentado:** manter o ensaio negativo e exigir que a instrumentação consiga distinguir o defeito conhecido; preservar falhas e stderr.
4. **Rastreio de alvo:** elaborar contrato próprio de perda/reassociação antes de dar continuidade automática à identidade.
5. **Serviço e energia:** medir energia entregável e custo integral de transição por fase; mesma função útil, fronteira e condições na comparação.
6. **Acervo:** continuar pelos derivados e projetos relacionados ainda sem leitura, conforme o ledger; ampliar DJI por modelo e versão conforme a decisão concreta a sustentar.

O checkpoint da rodada reúne o estado confirmado, as fontes, as alterações, os resultados completos, as limitações e os próximos procedimentos. A continuidade não exige reconstituir decisões a partir da memória do chat.
