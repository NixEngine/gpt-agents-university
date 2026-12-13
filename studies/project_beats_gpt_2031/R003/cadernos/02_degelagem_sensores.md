# R003 — Proteção contra gelo, sensores e gestão térmica adaptativa

Data de referência: 12 de dezembro de 2026. Escopo: transferência conceitual para os captadores eólicos do Project Beats GPT 2031. Esta rodada define arquitetura e fronteiras para W003; não fornece sistema aeronáutico certificado, geometria térmica validada ou demonstração de funcionamento na Antártida. R002 permanece preservada.

## 1. Decisão de arquitetura

Adotar uma **proteção híbrida por zonas**, com calor recuperado da eletrônica onde houver caminho térmico útil, aquecimento resistivo controlado, drenagem e verificação antes da retomada. A detecção combina ambiente, evidência local de gelo e resposta do captador. A aplicação inicial deve poder aliviar e isolar um módulo, mantendo os demais conforme suas condições e o orçamento comum.

A transferência das asas, hélices e rotores é funcional: proteger bordos críticos, distribuir o aquecimento, controlar ciclos e observar assimetrias. Não se pressupõe a fonte de energia de uma aeronave. A roupagem terá de fornecer sua própria energia elétrica e transportar apenas o calor efetivamente disponível.

**Refinamento posterior desta rodada:** o encaminhamento preferido para a rede usa dutos termorresponsivos para regular passagem e retenções flexíveis para limitar refluxo, conforme `04_dutos_termorresponsivos.md`. A resposta material pode realizar essa função sem comando eletrônico contínuo; sensores e supervisão permanecem disponíveis para observar o conjunto e para as demais funções de proteção.

## 3. Condição de gelo e modos de proteção

Temperatura baixa é uma condição do problema, não um detector suficiente. É preciso considerar água disponível, fase, umidade, deposição, neve transportada, temperatura da superfície e fluxo local. Estar a −40 °C, por si só, não prova acúmulo de gelo. O diagnóstico deve distinguir gelo aderido, neve/debris retidos, água de degelo e falha mecânica.

**Antigelo** busca impedir a formação problemática; **degelo** remove gelo já formado, podendo usar pulsos. A orientação técnica da FAA descreve operação térmica sequencial/periódica, recongelamento da água que escoa para regiões desprotegidas e efeitos de proteção assimétrica. Também enfatiza que a posição e o fluxo local alteram a resposta do detector. Essa consulta é precedente de engenharia, não aplicação de regras aeronáuticas à roupagem. [S1]

Um experimento de 2023 em rotor de drone comparou modos eletrotérmicos e encontrou compromisso entre energia de aquecimento, estabilidade aerodinâmica e vibração. Isso favorece investigar ciclos; não estabelece que qualquer ciclo ou rotor pequeno seja mais econômico. [S3]

Para R003, o modo normal será monitorar sem aquecer superfícies desnecessárias. Havendo condição compatível e indício local, o supervisor decide entre prevenção localizada, ciclo de degelo e retirada temporária de serviço do módulo. Vento forte também aumenta solicitações e trocas térmicas; o estado de corte ou uma entrada obstruída podem tornar a geração indisponível.

## 4. Zonas físicas propostas

| Zona | Tratamento proposto | Variável que decide o comando |
|---|---|---|
| Lábio de entrada e primeiro plano da colmeia | Aquecedor resistivo laminado em setores; condução de calor recuperado na parte fixa | Temperatura superficial, evidência local e perda de passagem |
| Bordos e paredes críticas das células | Trilhas/insertos térmicos apenas onde o mapa de deposição justificar | Diferença de pressão, observação e resposta térmica |
| Bordo de ataque das pás | Faixas radiais equivalentes agrupadas entre todas as pás, ou tratamento com rotor estacionado | Estado mecânico, temperatura, corrente e vibração |
| Saída, calha e dreno | Caminho contínuo para água e aquecimento prioritário quando necessário | Temperatura de saída e confirmação de drenagem |
| Sensor de gelo e janela óptica | Autoverificação e limpeza/degelo próprios, contabilizados | Estado de saúde do sensor e qualidade da observação |

É um mapa inicial, não uma distribuição ótima demonstrada. Aquecer todas as paredes da colmeia pode consumir energia desproporcional; concentrar em bocas, ligações e escoamento de água exige confirmar que não surgem pontes de gelo no interior.

O grupo de pás deve evitar um comando que aqueça persistentemente uma só pá. Mesmo com comando simétrico, diferenças de adesão podem produzir desprendimento desigual; a resposta em vibração continua necessária. Alternar módulos ou grupos equivalentes permite limitar potência instantânea, mas prolonga o tempo até que todo o conjunto seja tratado.

Aquecer pás giratórias exige uma interface elétrica própria: anéis coletores ou acoplamento sem contato são candidatos a estudar, com massa, perdas, desgaste e isolamento ainda desconhecidos. O gerador existente não fornece automaticamente essa interface. O degelo estacionado simplifica essa fase do estudo, mas exige antes aliviar a carga aerodinâmica e definir a retenção mecânica. Cortar a corrente de geração não elimina o vento sobre o rotor.

## 5. Balanço térmico e elétrico para W003

Para uma camada de gelo idealizada de área A, espessura δ e massa m = ρ_gelo Aδ, a referência para aquecê-la de T_i até a fusão e fundi-la integralmente é:

\[
E_{gelo,integral}=m\left[\int_{T_i}^{0\,^{\circ}C}c_{gelo}(T)\,dT+L_f\right].
\]

Essa é uma referência de **fusão integral**. O desprendimento pode exigir apenas amolecer ou fundir uma interface, consumindo menos; a energia real também pode crescer por aquecimento da estrutura, perdas, nova deposição e drenagem. Portanto, ela não é a energia mínima universal de qualquer técnica de degelo.

Um balanço conceitual de zona pode separar:

\[
P_{aquec,util}+\dot Q_{rec}
=\dot E_{gelo}+\dot E_{estrutura}
+hA(T_s-T_\infty)+\dot Q_{rad}
+\dot Q_{contatos}+\dot Q_{água}.
\]

Os termos devem ser definidos sem dupla contagem. A água incidente nova, evaporação e recongelamento não estão automaticamente representados pelo simples aquecimento de uma massa inicial. Convecção, condução e calor específico precisam ser caracterizados para a peça e as condições reais.

Samad e colaboradores mediram transferência de calor em um pequeno rotor sob condições secas, molhadas e com gelo. Posição radial, rotação, vento e estado da superfície alteram a troca térmica; uma correlação de um desses regimes não se torna automaticamente a de nossa peça. [S2]

### Rede distribuída: eletrônica, powertrain e conversão

O calor recuperável é limitado simultaneamente pela dissipação disponível e pelo caminho térmico. Uma representação inicial é:

\[
0\le\dot Q_{rec}\le\min\!\left(\dot Q_{diss,acessível},\,UA\,[T_{fonte}-T_{zona}]_+\right).
\]

A expressão é uma hipótese concentrada para transporte passivo; não especifica bomba de calor. É necessário medir temperaturas, resistência térmica e perdas do trajeto. Se a eletrônica estiver desligada, pode restar calor armazenado por algum tempo, mas não há fonte contínua presumida. O consumo elétrico que produziu a dissipação continua sendo uma carga no orçamento; recuperar o calor não o transforma em geração elétrica adicional.

Uma derivação controlada do circuito térmico pode priorizar eletrônica, bateria ou zona de gelo conforme temperaturas e necessidades. Não se injeta calor indiscriminadamente nas baterias. Se houver bomba de circulação, atuador elétrico ou ventilador dedicado, seus consumos entram no balanço.

A rede pode integrar fontes distribuídas sem reduzir todas elas à potência elétrica de entrada:

| Fonte | Calor local disponível para estudar | Parcela que continua separada |
|---|---|---|
| Processadores, memória e eletrônica | Dissipação efetivamente acessível ao circuito | Armazenamento térmico transitório e perdas fora do caminho de recuperação |
| Motor e inversor | Perdas de conversão no motor/inversor | Trabalho mecânico útil entregue às articulações e cargas |
| Gerador, retificador e DC/DC | Perdas locais entre potência mecânica recebida e elétrica entregue | Eletricidade exportada ao barramento e variação de energia armazenada |

Em um regime aproximadamente estacionário, um conjunto motor/inversor pode usar a estimativa \(\dot Q_{perdas}=P_{el,in}-P_{mec,out}\). Em transientes, acrescenta-se explicitamente a variação da energia armazenada e respeita-se a fronteira escolhida. Trabalho mecânico pode dissipar-se depois em outras partes do robô ou no ambiente; não é, por isso, calor imediatamente acessível ao circuito do motor. A relação análoga do gerador separa potência mecânica recebida, elétrica entregue e perdas. Trata-se de balanço, não de uma eficiência medida nesta rodada.

**Topologia proposta:** circuitos primários locais para eletrônica, powertrain e conversores; trocadores entre eles e um secundário de distribuição; reservatório térmico de pequena escala a dimensionar; ramos termorresponsivos para componentes/baterias, superfícies fixas e radiador. Fontes com temperaturas e fluidos incompatíveis podem permanecer separadas. Misturar retornos indiscriminadamente pode reduzir a temperatura útil de uma fonte e comprometer o controle de outra.

A prioridade depende das margens térmicas: preservar limites dos componentes e atender baterias que precisem de calor; direcionar excedente útil para antigelo/degelo; rejeitar o restante. Se houver necessidade de resfriar a fonte e os destinos não aceitarem calor, o radiador participa imediatamente da proteção da fonte. Não se mantém calor represado para privilegiar o degelo. O buffer desloca calor no tempo, com capacidade, temperatura e perdas finitas; não cria calor nem garante que a temperatura de descarga seja suficiente.

Para cada ramo, o controlador observa temperaturas de ida/retorno e destino, estado da bomba/válvula e, se disponível, vazão ou pressão diferencial. Limites independentes preservam a eletrônica, bateria, adesivos e dielétricos mesmo se o supervisor ou uma válvula falhar. A mistura anticongelante será escolhida por faixa de congelamento, viscosidade, capacidade térmica e compatibilidade com metais, polímeros e selos. Não se fixa concentração universal; mudar a mistura também muda perda de carga e potência de bombeamento.

O secundário deve favorecer **lábio, colmeia e drenos fixos**, cujo trajeto pode ser construído sem atravessar um eixo giratório. Levar fluido até uma pá exige junta rotativa, vedação, balanceamento e percurso térmico demonstrados; condução pelo cubo também exige quantificar a resistência até a região desejada. Enquanto essas soluções não forem definidas, aquecimento elétrico complementar das pás é a alternativa explícita. Calor morno só contribui quando chega ao destino com diferença de temperatura e potência suficientes para aquela condição de vento e água.

O diagrama `figuras/rede_termica_distribuida_r003.svg` e sua versão PNG mostram essa topologia funcional. W003 e o adendo de fontes distribuídas continuam modelos concentrados: não simulam toda a hidráulica, temperaturas tridimensionais ou transientes do powertrain.

### Fonte instantânea e energia acumulada

\[
P_{eólico,disponível}+P_{bateria}
\ge P_{computação}+P_{sensores}+P_{atuadores}
+P_{aquecedores}+P_{outras\ cargas}.
\]

Além dessa condição instantânea, a integral das cargas deve caber na energia disponível. Um capacitor ou bateria pode fornecer o pico de um pulso; depois será preciso repor essa energia. Capacidade nominal da bateria, capacidade utilizável no frio e limite de descarga são grandezas diferentes. W003 deve usar limites declarados, sem supor química ou desempenho térmico não especificados.

Os pontos de partida enviados ao agente de W003 foram: zona de 0,01 m²; gelo de 0,2/0,5 mm; −10/−20 °C; h de 10/30/60 W/(m²·K); intervalos térmicos de 60/180 s; aquecedor limitado a 20/60 W; fator útil de 0,9. **São hipóteses para sensibilidade, não características de produtos nem dimensionamento aprovado.** A configuração final de W003 registra os casos efetivamente executados. A faixa de h não representa um envelope validado para pá girando; o estudo deve explicitar sua relação com módulo aliviado/isolado e a possibilidade de valores fora da faixa.

Recuperar a geração após um ciclo pode compensar seu gasto ao longo de uma janela futura, mas o retorno depende do vento, do gelo e do estado do captador. Não há tempo de retorno fixo dedutível somente do diâmetro.

## 6. Sensores: sinais complementares e limitações

| Sinal | Contribuição proposta | Ambiguidade a manter visível |
|---|---|---|
| T do ar, T superficial, umidade/ponto de orvalho ou geada | Contexto e possibilidade de mudança de fase | T do ar não é T da pá; umidade isolada não mede água líquida incidente |
| Sensor direto de gelo, ressonante ou dielétrico | Indício de material aderido na posição medida | Não representa sozinho toda a colmeia; requer calibração e autoverificação |
| Diferença de pressão e estimativa de vazão | Tendência de obstrução e mudança de passagem | Tomadas também podem obstruir; vento, posição e carga alteram o sinal |
| RPM, corrente/tensão e comando de carga | Desvio do funcionamento esperado sob vento semelhante | Atrito, falha elétrica e sujeira também alteram potência e rotação |
| Acelerômetro e harmônicos de rotação | Assimetria, desprendimento e condição mecânica | Vibração é alarme de condição, não identificação exclusiva de gelo |
| Imagem/iluminação local | Verificação visual de formação e drenagem | Janela congelada, neve e iluminação podem ocultar a superfície |

A proposta mantém qualidade, horário, calibração e posição associados a cada sinal, para avaliar erros de observação e de representatividade. O algoritmo deve aceitar que sensores discordem e conservar a diferença entre “gelo provável”, “observação insuficiente” e “falha do módulo”.

A ficha Collins 0871TD descreve detecção por mudança de ressonância, autodegelo e retenção temporária da indicação para reduzir comutação em condições intermitentes. Informa **5 W máximos na detecção e 42 W máximos no autodegelo, a 28 VDC**. É um exemplo técnico real de função e de custo energético; não é componente selecionado para a roupagem. [S4]

O orçamento sugerido de 0,2/0,5/1 W para supervisão e sensores compactos é apenas sensibilidade de uma implementação ainda indefinida. Não representa o consumo desse detector aeronáutico. Autodegelo de sensores, aquecimento de janelas e linhas de pressão precisam de entradas próprias se forem implementados.

## 7. Gestão por estados, histerese e limites

| Estado proposto | Comportamento | Condição de saída |
|---|---|---|
| Normal | Geração e observação com limites de rotação e temperatura | Evidência persistente de mudança ou condição térmica relevante |
| Suspeita | Confere sinais e qualidade; reduz solicitação se necessário | Confirmação suficiente, desaparecimento sustentado do indício ou falha |
| Alívio/isolar módulo | Adapta a passagem/carga aerodinâmica e estabelece estado mecânico conhecido | Confirmação de estado e orçamento térmico disponível |
| Degelo zonado | Aplica pulso limitado; mede corrente e resposta térmica | Meta térmica/observação atendida, limite de tempo/energia ou anomalia |
| Drenagem/verificação | Evita retomada imediata; observa água, obstrução e vibração | Condições aceitáveis sustentadas por janela de verificação |
| Retomada gradual | Reabre ou aumenta solicitação em etapas observáveis | Estabilidade confirmada ou retorno a estado restrito |
| Restrito/falha | Mantém módulo fora da geração prevista e registra motivo | Diagnóstico e critérios de retorno atendidos |

Esses estados são uma proposta, não firmware validado. A histerese deve usar limiares distintos de entrada/saída, tempos mínimos e confirmação compatível com a latência de cada sensor. Não se transferem os tempos do detector Collins para os atuadores da roupagem.

Cada zona terá limites independentes de temperatura, corrente, duração e energia acumulada; os valores dependem da pá, dielétrico, adesivo e revestimento escolhidos. Um corte térmico independente do software pode limitar uma falha de comando. Falta de resposta térmica, corrente incompatível, sinal contraditório persistente ou desequilíbrio impedem a retomada automática daquele módulo. Não se exige desligar módulos saudáveis por uma suspeita localizada, salvo comprometimento da fonte ou estrutura comum.

O supervisor térmico coordena os controladores de geração por estágio. Durante um ciclo, maximizar a potência elétrica local pode contrariar a necessidade de reduzir convecção, estabilizar o rotor ou preservar uma reserva. Perda da carga elétrica requer uma estratégia de alívio aerodinâmico; não autoriza rotação livre ilimitada.

## 8. Materiais, revestimentos e água de degelo

O aquecedor proposto é uma camada resistiva com isolamento e sensoriamento de temperatura, integrada de modo a preservar a superfície aerodinâmica. Em peças deformáveis, trilhas, contatos e adesivos devem acomodar a deformação e os ciclos térmicos. Condutividade, expansão, rigidez e aderência precisam ser avaliadas juntas.

Revestimentos de baixa adesão ao gelo entram como auxiliares. A NASA descreve formulações e experimentos de redução da adesão, com durabilidade em ambiente severo ainda como requisito de desenvolvimento. Isso não sustenta dispensar aquecimento, sensoriamento ou manutenção da superfície. [S5]

A água liberada deve encontrar uma saída que não atravesse mancais, conexões ou eletrônica. Uma sequência térmica deve verificar primeiro a disponibilidade do caminho de drenagem e mantê-lo durante o escoamento. São hipóteses de arranjo a conferir: aquecer apenas a entrada pode transferir o problema para uma célula fria; material removido de uma pá pode atingir outra zona ou bloquear a proteção frontal. Drenagem, retenção de fragmentos e perda de área livre pertencem ao mesmo desenho.

## 9. O que esta rodada entrega e o que permanece aberto

Esta nota entrega mapa de zonas, sinais, estados e balanços para um estudo energético condicionado. Não foram simulados deposição de gotas, pressão/temperatura locais, cinética de congelamento, distribuição térmica tridimensional, adesão, desprendimento ou fadiga de aquecedores flexíveis. Também não foi demonstrada a simetria real do degelo ou medido o consumo do sensor proposto.

O próximo incremento útil é medir uma zona e seu caminho térmico em bancada, com temperatura, corrente, fluxo e observação de água/gelo registrados, distinguindo corpo estacionado de rotor em movimento. Isso permitirá substituir hipóteses de área efetivamente aquecida, massa térmica, h, calor recuperável e duração por valores observados. A passagem aos demais módulos deve preservar as diferenças de escala e exposição.

## Fontes e alcance exato da leitura

- **[S1] FAA, AC 20-73A, Aircraft Ice Protection, 2006.** https://www.faa.gov/documentlibrary/media/advisory_circular/ac_20-73a.pdf — trechos de operação térmica no apêndice H, proteção de hélices no J, características/instalação de detectores no K e assimetria de desprendimento na seção de rotorcraft. Não foi lido integralmente o documento de 233 páginas; não se afirma aplicação normativa à roupagem.
- **[S2] Samad, Villeneuve, Blackburn, Morency e Volat, 2021.** *An Experimental Investigation of the Convective Heat Transfer on a Small Helicopter Rotor with Anti-Icing and De-Icing Test Setups*. https://www.mdpi.com/2226-4310/8/4/96 — DOI 10.3390/aerospace8040096. Resumo, passagens de métodos/balanço térmico e conclusões consultados; nenhuma correlação foi transplantada para W003.
- **[S3] Experimental assessment of the ice protection effectiveness of electrothermal heating for a hovering drone rotor, 2023.** DOI https://doi.org/10.1016/j.expthermflusci.2023.110992 — resumo e introdução recuperados da página primária https://www.sciencedirect.com/science/article/pii/S0894177723001486. A abertura direta não retornou o corpo integral; nenhum valor de potência foi inferido.
- **[S4] Collins Aerospace, 0871TD series ice detectors, ficha técnica ©2025.** Texto técnico completo da ficha consultado, incluindo consumo, operação, autodegelo e consideração de instalação. Página pública do fabricante: https://www.rtx.com/collinsaerospace/what-we-do/industries/business-aviation/exteriors/ice-detection-systems. Uso como precedente, sem seleção comercial.
- **[S5] NASA Technology Transfer, Durable Anti-Icing Coatings, LAR-TOPS-381.** https://technology.nasa.gov/patent/LAR-TOPS-381 — visão geral, descrição da tecnologia, benefícios e limites de desenvolvimento consultados; patentes e ensaios subjacentes não foram auditados integralmente.

