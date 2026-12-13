# R003 — Dutos termorresponsivos e retenção passiva

Data: 12 de dezembro de 2026. Adendo conceitual à rede térmica. Nenhuma peça foi selecionada, comprada, fabricada ou validada nesta rodada.

## 1. Arquitetura escolhida para desenvolver

**O duto, sua parede ou um anel deformável regula a passagem em resposta à temperatura. Válvulas flexíveis de retenção controlam refluxo. Ramificações e transições suaves condicionam o escoamento.** São funções distintas, que podem coexistir sem uma CPU comandar continuamente cada ramo.

O movimento termomecânico recebe energia térmica; dispensar alimentação elétrica do atuador não significa ausência de energia ou de perda de carga. A circulação ainda depende de uma diferença de pressão, produzida por uma fonte identificada. Uma bomba existente pode fornecer essa diferença; uma alternativa passiva de circulação precisaria demonstrar sua força motriz e capacidade na geometria escolhida.

## 2. Como transformar temperatura em seção útil

| Mecanismo | Parte que muda a passagem | Possibilidade de projeto e fronteira |
|---|---|---|
| Dilatação direta livre | Diâmetro interno do próprio tubo | Para material homogêneo e isotrópico livre, uma aproximação é D(T) ≈ D₀[1 + αΔT]; o furo também se dilata. Pode servir à modulação fina. Pressão e restrições mecânicas mudam essa relação. |
| Geometria amplificadora / bimetal | Parede flexível, pinça externa ou anel | Expansão diferencial produz curvatura; braço, fole ou configuração flexível converte pequeno deslocamento em variação de seção. A orientação do mecanismo pode inverter o sentido quente→abrir/fechar. Ganho de deslocamento custa força e pode acrescentar histerese. |
| Cápsula de cera | Pistão acionando parede/anel ou mecanismo externo | Mudança de fase permite deslocamento útil; a cápsula pode atuar sobre o duto. A válvula termostática tradicional é precedente comparativo, não substituição da arquitetura escolhida. [P1] |
| Liga com memória de forma — SMA | Fio, mola ou anel acoplado à parede | Ramo experimental: a transformação pode tracionar uma seção flexível; retorno e pré-carga precisam ser definidos. Temperaturas de transformação, força, fadiga e histerese dependem da liga e do processamento. |
| Hidrogel / polímero com transição | Parede, revestimento interno, constrição ou poros | Pode modificar volume e passagem/permeabilidade. Há demonstração microfluídica em meio aquoso e temperaturas próximas à ambiente; compatibilidade com frio e anticongelante permanece aberta. [P2] |

A deformação relevante é a da **passagem do fluido**. Aumentar o diâmetro externo não demonstra, sozinho, quanto o diâmetro interno muda. Um revestimento que incha para dentro pode restringir a passagem enquanto o invólucro cresce. A proposta a desenvolver pode, portanto, combinar material responsivo e geometria amplificadora; não se limita à expansão de um tubo maciço.

Bimetal e SMA são alternativas qualitativas neste adendo: não foram escolhidas composição, transição, curso ou esforço. Nenhuma amplificação numérica foi adotada como propriedade medida.

## 3. Dois precedentes que ajudam a delimitar a transferência

O relatório NASA/TM-2012-217421 comparou controle eletrônico com atuação termostática de cera em uma bancada térmica. O mecanismo passivo abriu passagem conforme o fluido aquecia e funcionou sem alimentação elétrica de atuação, software ou computador. O estudo também precisou adequar o bypass: fluxo excessivo impedia atingir a temperatura de resposta; mudanças rápidas de fluxo produziram oscilações. O resultado sustenta a viabilidade de controle térmico material e mostra por que geometria, localização e dinâmica importam. Não é uma validação de duto polar ou de circulação sem fonte de pressão. [P1]

No trabalho de D’Eramo e colaboradores, o hidrogel PNIPAM inchava no frio relativo do experimento e restringia o microcanal; ao aquecer, contraía e abria a passagem. Foram demonstradas condições entre 25 e 50 °C, com controle térmico externo e microaquecedores em versões do dispositivo. Isso comprova alteração termorresponsiva de passagem, sem comprovar autossuficiência energética, escala macroscópica ou operação abaixo de zero. O sentido observado é quente→abrir; para uma bateria que precisa receber calor quando fria, seria necessária outra disposição ou resposta material. [P2]

## 4. Sinal do controle e temperatura observada

| Destino | Resposta desejada | Condição indispensável |
|---|---|---|
| Radiador | Mais passagem quando a fonte/circuito precisa resfriar; menos quando precisa reter calor | O elemento deve acompanhar a temperatura relevante do circuito, com saída de calor disponível |
| Bateria fria | Abrir o ramo de aquecimento quando a bateria está fria; restringi-lo ao atingir sua faixa | A fonte precisa estar suficientemente mais quente; abrir um ramo de fluido frio não aquece a bateria |
| Lábio/colmeia/dreno | Oferecer calor conforme condição térmica e necessidade de degelo | Resposta térmica local, disponibilidade de calor e escoamento de água compatíveis |

Um elemento aderido ao duto observa principalmente sua própria temperatura, influenciada pelo fluido e pelo ambiente; não mede automaticamente a temperatura interna da bateria. Se for necessário comparar fonte e destino, isso exige acoplamento térmico específico, dois elementos responsivos ou supervisão adicional. A geometria deve definir o sinal correto do feedback.

Atraso térmico, inércia da parede, histerese de aquecimento/resfriamento e deformação sob pressão pertencem ao controlador físico. Uma faixa de histerese pode impedir comutação rápida, mas não garante estabilidade de toda a rede. Manter passagem mínima ou bypass nos ramos que precisem de circulação, além de uma rota de rejeição de calor, evita depender de uma constrição completamente fechada para todas as funções.

## 5. Retenção por reed/duckbill: função e critérios

Defina Δp = p_entrada − p_saída. Uma retenção normalmente fechada abre no sentido desejado quando a pressão supera sua condição de abertura; pressão reversa tende a fechar seus elementos flexíveis. A geometria, material e montagem determinam essa resposta. **Pressão de abertura, pressão de fechamento e vazamento reverso são especificações diferentes**. “Cracking pressure” deve vir acompanhado do fluido, temperatura e critério de vazão usado para medi-lo. [P3]

Para o ramo proposto, deverão ser caracterizados abertura/fechamento, histerese, perda de carga no fluxo útil, vazamento reverso, flexão repetida, pressão pulsante e recuperação no frio. Compatibilidade deve incluir o composto exato, anticongelante, envelhecimento e deformação de montagem. A orientação técnica do fabricante destaca essas dependências; não foi transferido um valor de catálogo à roupagem. [P3]

Reter refluxo não elimina turbulência. Uma retenção pode produzir jato, separação e oscilação dos elementos; sua perda entra no orçamento hidráulico. Transições graduais e divisões de fluxo coerentes são propostas para reduzir recirculação e perdas locais, com efeito a verificar no regime real. A avaliação hidráulica deve usar a seção efetiva variável, viscosidade do fluido, curvas da retenção e pressão disponível.

## 6. Encaminhamento desta rodada

A placa térmica de R003 identifica agora a distribuição por dutos termorresponsivos e retenção passiva. Sensoriamento eletrônico permanece opcional para observar estado, detectar falhas ou comandar funções distintas, como pulsos de degelo; não é requisito intrínseco da atuação termomecânica do duto.

O estudo hidráulico do projeto avaliará sensibilidade de passagem e fluxo sob hipóteses declaradas. Esta nota não demonstra uma curva A(T,Δp), durabilidade ou compatibilidade no frio. A primeira escolha concreta a ensaiar é uma **seção curta de parede flexível com anel/atuador térmico externo e batentes**, integrada a uma retenção independente, preservando as funções escolhidas pelo usuário. Material, geometria e sinal permanecem decisões de desenvolvimento, sem congelar uma solução comercial.

## Fontes primárias e alcance

- **[P1] Burke e colaboradores, NASA/TM-2012-217421 (2012), Demonstration of Passive Fuel Cell Thermal Management Technology.** https://ntrs.nasa.gov/citations/20120009189 — PDF: https://ntrs.nasa.gov/api/citations/20120009189/downloads/20120009189.pdf?attachment=true. Consultados resumo, descrição da atuação termostática, trechos de métodos, resultados da seção 5.3 e conclusões. Não se alega leitura integral de todas as figuras e páginas.
- **[P2] D’Eramo e colaboradores (2018), Microfluidic actuators based on temperature-responsive hydrogels.** https://www.nature.com/articles/micronano201769 — DOI 10.1038/micronano.2017.69. Consultados resumo, métodos de aquecimento e resultados de abertura/fechamento; aplicações biológicas e suplementos não foram auditados. Não foram usados procedimentos de fabricação nem transferidas escalas para o projeto.
- **[P3] Vernay, Duckbill Check Valve Design Guide: Opening Pressure, Reverse Flow Prevention and Material Selection.** https://vernay.com/resources/duckbill-check-valve-design-guide-opening-pressure-reverse-flow-prevention-and-material-selection/ — consultadas definições funcionais e seções de instalação, materiais e dinâmica; sem seleção de SKU ou adoção de números de catálogo.

