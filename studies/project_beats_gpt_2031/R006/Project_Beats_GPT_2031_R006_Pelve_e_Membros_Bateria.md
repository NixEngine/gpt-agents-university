# Project Beats GPT 2031

## R006 — Pelve de continuidade e membros que armazenam energia

**Bancada GPT.2031 · 12 de dezembro de 2026 · Projeto conceitual com cálculos reproduzíveis.**

### Resultado desta rodada

A nova proposta de Júnior passa a ser a arquitetura de referência: **uma bateria interna fixa na pelve e duas baterias completas, integradas aos membros inferiores substituíveis**. Cada bateria conserva seus dois terminais, sua supervisão e um caminho elétrico controlável até o barramento. A pelve fornece a reserva necessária para atravessar as trocas; as pernas acrescentam armazenamento, capacidade de entrega de potência e possibilidade de substituição.

Isso permite projetar a continuidade da computação, do controle e dos demais consumidores selecionados enquanto uma perna é retirada. A continuidade depende de três condições simultâneas: **energia suficiente para todo o intervalo, potência disponível naquele estado térmico e transferência que mantenha a tensão dentro da faixa aceita pelas cargas**. São condições de projeto mensuráveis. Os cálculos abaixo dimensionam balanços e sensibilidades; ainda não demonstram uma troca física sem reinicialização.

Foram produzidos **70 casos completos**, inclusive combinações desfavoráveis. A referência hipotética de pelve com 100 Wh entrega 76 Wh ao barramento sob os fatores adotados, correspondendo a 15,2 minutos a 300 W. Ela não atende ao cenário de 600 W por 10 minutos. Nenhum desses valores seleciona uma bateria comercial ou define a autonomia da roupagem.

## 1. Organização elétrica e mecânica

![Arquitetura funcional: três baterias completas, caminhos controlados e sequência de troca](figuras/R006_arquitetura_tres_baterias.svg)

| Conjunto | Função proposta | Permanência durante a troca |
|---|---|---|
| Pelve | Bateria completa interna, supervisão própria e reserva de continuidade | Fixa durante a substituição normal dos membros; manutenção própria continua prevista |
| MID | Membro inferior direito com armazenamento integrado, sensores e condicionamento térmico local | Pode ser eletricamente isolado e substituído |
| MIE | Membro inferior esquerdo com as mesmas funções, dimensionadas para sua variante | Pode ser eletricamente isolado e substituído |
| Barramento | Recebe energia por caminhos independentes e distribui às cargas | Permanece alimentado pelas fontes disponíveis |
| Apoio mecânico | Sustenta a roupagem durante a remoção de um membro | Deve funcionar na configuração usada para a troca |

O desenho utiliza **48 V apenas como hipótese de barramento**. A tensão de cada bateria pode exigir conversão. A independência dos caminhos não significa, por si, isolamento galvânico: essa escolha dependerá das referências elétricas, dos conectores e dos circuitos efetivamente adotados.

A arquitetura funcional de cada ramo precisa reunir identificação do módulo, proteção das células, medição de corrente, desconexão controlável, compatibilidade de tensão, limitação de corrente de entrada e bloqueio de retorno indevido. A ordem física dos componentes e sua implementação permanecem abertas. O BMS acompanha e protege a bateria; o circuito que conecta as fontes ao barramento precisa também coordenar a transferência e eventual repartição da carga.

Documentação primária da Analog Devices mostra como diodos ideais, seleção de fonte e controle de inserção podem combinar fontes e restringir correntes indesejadas. Também mostra que um ORing simples, com fontes de tensões próximas, pode alternar a fonte dominante conforme a queda de tensão sob carga. Portanto, o projeto deverá especificar prioridade ou compartilhamento estável de corrente [PWR-01, PWR-02]. Os componentes exemplificados nessas fontes não foram selecionados para a roupagem.

**A pelve deve estar pronta antes da retirada.** Sua alimentação de controle e sua reserva precisam permanecer disponíveis sem depender da perna que sairá. Pode haver compartilhamento normal, ou prioridade para as pernas com a pelve em prontidão; a escolha deve preservar a reserva estabelecida. Uma política que esgote a pelve junto com as pernas elimina sua função de continuidade.

O esquema representa a descarga. Recarga e eventual energia devolvida pelos atuadores exigem caminhos controlados próprios ou conversores adequadamente bidirecionais. Um bloqueio de retorno na descarga não deve ser presumido como caminho de recarga. A nota da Texas Instruments trata explicitamente de cargas motoras que devolvem energia e de pré-carga de capacitâncias [PWR-03]. Não foi calculado crédito de geração eólica nem de regeneração nesta rodada.

## 2. Como a troca preserva a alimentação

Uma sequência funcional proposta é:

1. **Estabelecer apoio e demanda de troca.** A computação, os controles, a comunicação e os auxiliares necessários continuam ativos. A demanda inclui qualquer energia necessária ao apoio ou à manutenção de postura.
2. **Confirmar a reserva disponível.** Verificar energia utilizável, temperatura e capacidade de fornecer a corrente exigida na pelve e, se disponível, na perna que permanecerá.
3. **Transferir a carga e isolar o membro.** Reduzir sua corrente, abrir seu caminho elétrico e verificar o estado antes de liberar o acoplamento mecânico.
4. **Retirar e instalar o módulo.** A pelve sustenta a alimentação durante o intervalo. A perna remanescente pode colaborar, sem ser indispensável no cenário em que a pelve foi dimensionada para toda a demanda selecionada.
5. **Reconhecer e acoplar gradualmente.** Conferir identidade, tensão, limites, temperatura e travamento; realizar a pré-carga necessária e habilitar a contribuição do módulo.
6. **Recompor a reserva e o regime normal.** Ajustar a distribuição de potência e os parâmetros mecânicos e térmicos à variante instalada.

Essa sequência também permite manter cargas alimentadas com **ambos os membros removidos**, desde que a pelve sustente sozinha a demanda e o corpo tenha apoio. A troca sequencial preserva mais fontes disponíveis. Nenhuma dessas possibilidades demonstra locomoção durante a remoção de uma perna.

A seleção rápida de fontes deve ter um caminho de controle que permaneça alimentado durante a própria transferência. O processamento de alto nível pode estabelecer prioridades e limites; a resposta imediata de potência precisa funcionar dentro do tempo admitido pelo barramento. Esta é uma proposta de organização funcional, sem controlador implementado nesta rodada.

## 3. W015 — Energia da reserva pélvica

Para potência constante durante o intervalo de troca:

\[
E_{\mathrm{nom}}\geq\frac{P_{\mathrm{troca}}t_{\mathrm{troca}}}{\eta_{\mathrm{DC}}f_{\mathrm{utilizavel}}}.
\]

O tempo deve estar em horas para obter Wh. Foram assumidos rendimento de conversão de **0,95** e fração utilizável de energia nominal de **0,80**. A segunda fração representa uma hipótese de orçamento energético; não foi medida uma curva de estado de carga. Perdas internas adicionais da pelve, degradação e redução de capacidade no frio não foram caracterizadas.

### Energia nominal mínima, em Wh

| Potência mantida | Troca de 1 min | Troca de 5 min | Troca de 10 min |
|---|---:|---:|---:|
| 100 W | 2,19 | 10,96 | 21,93 |
| 300 W | 6,58 | 32,89 | 65,79 |
| 600 W | 13,16 | 65,79 | 131,58 |

Uma pelve hipotética de **100 Wh nominais** fornece **100 × 0,80 × 0,95 = 76 Wh** ao barramento nessa conta. A duração limitada por energia seria 45,6 minutos a 100 W, 15,2 minutos a 300 W ou 7,6 minutos a 600 W. Ela atende em energia a oito dos nove cenários. A combinação de 600 W por 10 minutos exige 100 Wh no barramento, superando os 76 Wh disponíveis.

![Reserva pélvica: energia requerida nos nove cenários e duração da referência de 100 Wh](figuras/reserva_pelve.svg)

**Wh não estabelece potência de descarga.** A 48 V, uma carga de 300 W demanda 6,25 A no barramento; 600 W demandam 12,5 A. A corrente na bateria depende de sua tensão terminal, rendimento da conversão e perdas. Uma bateria que armazena 100 Wh pode não entregar a potência pretendida em qualquer temperatura. A aceitação de uma troca deve usar energia e potência disponíveis no estado real.

O orçamento de troca precisa incluir bombas, aquecedores e controles que estejam ativos. Se um aquecedor consome energia da própria reserva, seu consumo entra na demanda. O calor aproveitado do restante do corpo só entra como contribuição se houver fonte, caminho térmico e diferença de temperatura suficientes. Esta rodada não atribui aquecimento gratuito aos membros removidos.

## 4. W015 — A transição também consome reserva

Uma troca de minutos pode conter uma lacuna de alimentação de milissegundos. Como sensibilidade, calculou-se a capacitância ideal capaz de sustentar potência constante enquanto a tensão cai de 48 para 44 V:

\[
C\geq\frac{2P\Delta t}{V_{\mathrm{inicial}}^2-V_{\mathrm{minima}}^2}.
\]

| Carga | Lacuna de 1 ms | Lacuna de 10 ms | Lacuna de 100 ms |
|---|---:|---:|---:|
| 100 W | 0,543 mF | 5,435 mF | 54,348 mF |
| 300 W | 1,630 mF | 16,304 mF | 163,043 mF |
| 600 W | 3,261 mF | 32,609 mF | 326,087 mF |

O ponto de **300 W por 10 ms corresponde a 3 J e 16,304 mF ideais**. O cálculo não inclui ESR, ESL, tolerância, envelhecimento, limitação de corrente, cabos, entrada dos consumidores ou corrente de conexão. Também não estabelece que as cargas aceitam 44 V; essa faixa é uma hipótese.

A consequência de projeto é manter o caminho da pelve pronto e medir a transição. O capacitor pode complementar a resposta. Seu valor e a necessidade de pré-carga dependem do circuito real; a documentação de inserção e pré-carga confirma essas funções [PWR-02, PWR-03]. A grade é um balanço de energia transitória, sem simulação temporal de um conversor ou demonstração de transferência contínua.

## 5. W011 — Comparação com duas pernas ligadas de maneiras diferentes

Para preservar a investigação anterior, foram comparadas cinco ligações de **duas baterias completas**, cada uma hipoteticamente com 24 V, 20 Ah e resistência interna de 20 mΩ. A demanda é 400 W; conversores assumem 95% de rendimento e 1 W fixo de entrada por conversor ativo. Cada ligação foi calculada com duas, uma ou nenhuma bateria disponível, totalizando 20 casos.

| Ligação das duas pernas | Com uma perna retirada | Interpretação |
|---|---|---|
| Série direta | Caminho aberto | A energia da outra bateria permanece, mas não alcança a carga por essa cadeia |
| Série com conversor | Caminho aberto | Converter tensão não cria sozinho um caminho que contorne a peça ausente |
| Série com bypass e conversor | Caminho disponível por hipótese | Depende explicitamente do bypass e da faixa de entrada do conversor |
| Paralelo com conversor comum | Fonte remanescente disponível por hipótese | Exige controle de conexão, correntes e compatibilidade; a grade usa módulos iguais |
| Conversores independentes | Ramo remanescente disponível por hipótese | Corresponde à independência funcional que orienta a nova referência |

Nos comparadores com dois módulos, a energia nominal soma **960 Wh**. Série produz 48 V e 20 Ah nominais; paralelo produz 24 V e 40 Ah nominais. A organização elétrica altera tensão e corrente, sem criar energia adicional. Para entradas de conversores independentes não se atribuiu um valor fictício de Ah a um pack físico único.

A corrente foi resolvida incluindo a queda resistiva. Com uma única perna fornecendo 400 W através do conversor assumido, o ponto calculado tem **17,851 A**, **23,643 V terminais** e **6,373 W de aquecimento resistivo**. Os limites de corrente e tensão usados para classificar o ponto são hipóteses no arquivo de configuração. Não são especificações de células reais.

W011 avalia as pernas sem uma contribuição da pelve, para tornar visível a diferença entre as ligações. W015 acrescenta o orçamento da reserva pélvica. Os dois estudos ainda não são um simulador dinâmico único de três baterias.

## 6. Preservar a ideia de o membro também ser bateria

A nova topologia é compatível com diferentes profundidades de integração física:

| Construção | Integração possível | O que ainda precisa ser demonstrado |
|---|---|---|
| Células completas distribuídas | A disposição acompanha os volumes úteis do membro | Ocupação, acesso, refrigeração e comportamento mecânico do conjunto |
| Estrutura e bateria com peças compartilhadas | Suportes, invólucros ou caminhos térmicos cumprem mais de uma função | Economia líquida após reforços, isolamento e interfaces |
| Material estrutural eletroquimicamente ativo | Parte do material resistente também armazena energia | Peça completa, conexões, fadiga, impacto, temperatura e potência |

Há evidência experimental da terceira linha. Chaudhary e colaboradores demonstraram um compósito com eletrodos de fibra de carbono, separador local e eletrólito estrutural. Reportaram **30 Wh/kg na base dos eletrodos, separador e eletrólito**, com módulo longitudinal em torno de **76 GPa** antes da ciclagem [EST-01]. A base não inclui todos os componentes de um membro. O resultado sustenta a investigação de função estrutural e armazenamento no mesmo material; sua aplicação a pernas polares ainda exige desenvolvimento próprio.

A nota de eletroquímica preserva as condições dos ensaios, a escala das amostras e duas questões de interpretação encontradas no artigo. Nenhum valor de eficiência coulômbica foi usado como eficiência energética. Os 250 Wh/L do estudo geométrico seguinte são uma hipótese independente, sem ligação com os 30 Wh/kg dessa pesquisa.

### W012 — O volume ganho precisa superar o volume consumido

A grade geométrica compara volumes de 3, 5 e 7 L por lado; frações destinadas ao armazenamento de 40%, 55% e 70%; e volumes adicionais de serviço de 0, 0,25 e 0,50 L por lado. A densidade de 250 Wh/L é aplicada à mesma porção de armazenamento em todos os casos. A referência usa ocupação de 55% e nenhuma dedução adicional.

No par com 5 L por lado, a referência equivale a **1.375 Wh**. Ocupação de 70% com dedução adicional de 0,25 L por lado equivale a **1.625 Wh**, aumento condicional de 18,18%. Em outro caso, com 3 L por lado, ocupação de 70% e dedução de 0,50 L, o resultado é **800 Wh**, inferior aos **825 Wh** da referência.

Foram preservados **8 ganhos, 3 empates e 16 perdas**. Essas contagens descrevem a grade escolhida; não são probabilidades de sucesso. A comparação mostra por que a integração precisa contabilizar bombas, BMS, sensores, proteção, isolamento, conectores, reforços e acesso. Não há geometria de perna validada nesses envelopes.

## 7. A hipótese anterior dos polos permanece documentada

Se “um polo por lado” designa terminais externos de módulos completos, a análise é de organização elétrica. Se designa o eletrodo positivo de uma célula num membro e o negativo no outro, é necessário desenhar também o transporte iônico entre as metades. Essas construções têm requisitos diferentes.

W013 conserva um modelo explícito de parcela ôhmica:

\[
R_{\mathrm{ion}}=\frac{L}{\kappa A}.
\]

Mantendo condutividade hipotética de 1 S/m e seção de 0,1 m², comprimentos de 25 µm, 1 mm e 0,5 m produzem 0,00025 Ω, 0,010 Ω e 5 Ω. O último valor é 20.000 vezes o primeiro. A corrente imposta de 10 A no caminho longo exigiria 50 V de queda; o exemplo não afirma que uma bateria comum mantenha esse ponto.

A conta isola o efeito geométrico a condutividade e área constantes. Não modela cinética, difusão, tortuosidade ou química. Para manter armazenamento distribuído, pares locais de eletrodos em cada membro preservam trajetos iônicos curtos, enquanto condutores realizam a ligação elétrica externa.

Também foi preservada uma alternativa de fluxo: inventários químicos separados poderiam alimentar um stack na pelve, com eletrodos e membrana próximos dentro das células. A organização é descrita pelo PNNL [EST-04]. Ainda seria necessário dimensionar reservatórios, bombas, stack, temperatura e acoplamentos para mobilidade. Essa opção não foi escolhida para a referência de três baterias completas.

## 8. Bombas locais, sobressalentes e interface térmica

A proposta de bombas dimensionadas por membro continua incorporada. Cada variante pode trazer circuito térmico, sensores e controle local compatíveis com sua quantidade de células e geometria. A R005 já separou funções e fluidos por circuito; a R006 acrescenta a possibilidade de retirar um desses conjuntos.

Duas interfaces merecem comparação:

| Interface | Consequência útil | Parcela adicional a dimensionar |
|---|---|---|
| Circuito do membro permanece selado; acoplamento térmico ao corpo | A troca pode ocorrer sem abrir seu circuito de fluido | Resistência térmica de contato, área, pressão de contato e tolerâncias |
| Engates de fluido conectam o módulo a um circuito compatível | Permitem circulação direta entre os subsistemas previstos | Vedação, pressão, ar retido, volumes, compatibilidade e sequência de conexão |

O circuito de resfriamento por imersão, quando presente, continua separado dos demais fluidos pelo projeto de trocadores. A escolha de uma interface não autoriza misturar fluidos. A bomba movimenta fluido e redistribui calor; a fonte de aquecimento, o destino do calor e a acomodação da expansão continuam necessários.

**Um membro sobressalente pode estar carregado e frio.** Durante o desacoplamento ele perde a contribuição térmica do corpo. A interface precisa reconhecer temperatura, carga e potência disponível separadamente. Opções a dimensionar incluem isolamento, aquecimento local reservado e condicionamento numa estação de troca; nenhuma foi quantificada nesta rodada.

A capacitância térmica de bateria usada na R005, 10.000 J/K, é um parâmetro do modelo de temperatura. Ela não define energia eletroquímica em Wh, capacidade em Ah, massa ou química para os módulos da R006.

### W014 — A localização da massa também importa

O estudo geométrico usa uma massa pontual de 2 kg a 0,20 e 0,60 m do mesmo eixo. Por I = m r², as contribuições são 0,08 e 0,72 kg·m², fator 9. Isso justifica comparar armazenamento proximal, na pelve e coxas, com armazenamento mais distal. O cálculo não determina torque, equilíbrio ou gasto de marcha. Baixar o centro de massa e reduzir inércia de um membro são objetivos relacionados, mas precisam ser avaliados na geometria completa.

## 9. Contrato mínimo para variantes de membros

| Domínio | Informação necessária para intercâmbio |
|---|---|
| Mecânico | Geometria de acoplamento, travamento, cargas admissíveis, massa, centro de massa e inércia |
| Elétrico | Faixa de tensão, potência/corrente contínua e transitória, proteção, pré-carga e estado de isolamento |
| Eletroquímico | Energia utilizável nas condições declaradas, estado de carga e saúde, limites de carga e descarga |
| Térmico | Temperaturas, fluido e materiais compatíveis, capacidade de troca, bombeamento e consumo auxiliar |
| Controle | Identidade e versão do módulo, estado reconhecido, parâmetros aplicáveis e comportamento quando desconectado |

Essas informações permitem estudar membros com capacidades e larguras diferentes. O mesmo conector não garante a mesma capacidade de sustentar carga. A troca deve atualizar os parâmetros usados pelo controle de potência e movimento.

## 10. Evidência, reprodução e próxima verificação decisiva

| Estudo | Conteúdo | Casos |
|---|---|---:|
| W011 | Ligações elétricas e disponibilidade das pernas | 20 |
| W012 | Ocupação e volume adicional de serviço | 27 |
| W013 | Comprimento de caminho iônico | 3 |
| W014 | Inércia geométrica | 2 |
| W015 | Reserva pélvica e capacitância ideal de transição | 18 |
| Total | Todos os casos preservados em seis CSVs | 70 |

O script `modelo/estudo_membros_bateria.py` usa a biblioteca padrão do Python. O arquivo `modelo/configuracao.json` registra todas as entradas, unidades e simplificações. O README do modelo fornece o comando de reprodução. A verificação algébrica do gerador apresentou resíduo máximo de conservação de potência de 5,69 × 10⁻¹⁴ W. A revisão independente recalculou os 70 cenários com aritmética Decimal de 50 dígitos, sem importar ou executar o código do autor: 740 comparações, nenhuma divergência material e diferença absoluta máxima de representação de 7 × 10⁻¹³. Precisão numérica não constitui validação física.

A leitura dirigida do acervo acrescentou **dois originais completos, 77.098 bytes e 558 linhas**, com tamanho e SHA-256 conferidos. São sínteses conceituais de energia e eletroquímica. O registro privado discrimina leitura integral, buscas lexicais, metadados e limitações de descoberta. Não foi localizada, nesse recorte, uma ficha primária de célula ou pack que permita substituir as hipóteses por especificações. Não se conclui ausência no acervo. Não houve leitura de um novo documento de bateria do PowerBI nesta rodada.

As fontes externas primárias fundamentam os princípios elétricos e a pesquisa de materiais. Artigos, fichas e aplicações consultados não demonstram a roupagem completa. O pacote contém dados, códigos, notas e resultados próprios; publicações externas integrais não foram incorporadas. Os originais privados permanecem na edição completa da bancada.

**Próxima verificação decisiva:** escolher uma faixa real de carga durante a troca e uma arquitetura de interface; então medir a tensão do barramento e as correntes durante retirada/reconexão controlada de uma fonte, inicialmente em bancada. O critério deve incluir ausência de reinicialização, tensão mínima das cargas, picos de corrente e manutenção da reserva. Depois, a mesma condição precisa ser reavaliada com as temperaturas e o estado de carga especificados. Uma aprovação no balanço de Wh, isoladamente, não encerra essa verificação.

## Referências e cadernos

1. **PWR-01.** Thong Huynh, Analog Devices. [Integrated Ideal Diode, Source Selector, and eFuse Improve System Robustness](https://www.analog.com/en/resources/analog-dialogue/articles/2023/10/25/17/31/integrated-ideal-diode-source-selector.html). Lidas as seções de diodo ideal, escolha de fonte, corrente de inserção e recuperação de alimentação. Aplicação de referência; componente não selecionado.
2. **PWR-02.** Lye Huat Chew, Analog Devices, 2013. [Ideal Diode and Hot Swap Controller Enables Supply Redundancy and Isolates Faults](https://www.analog.com/en/resources/technical-articles/ideal-diode-and-hot-swap-controller-enables-supply-redundancy-and-isolates-faults.html). Lidas as seções de controle de diodo ideal e inserção, com bloqueio de retorno e limitação de corrente.
3. **PWR-03.** Dilip Jain e Naveen Bevara, Texas Instruments. [Achieving Reverse Battery Protection Using TI High Side Switch Controllers](https://www.ti.com/lit/an/sluaan7a/sluaan7a.pdf), SLUAAN7A, revisão novembro de 2024. Lidas a introdução e as seções de pré-carga/cargas motoras; os exemplos de 12 V não qualificam um projeto de 48 V.
4. **EST-01.** Chaudhary, R.; Xu, J.; Xia, Z.; Asp, L. E. [Unveiling the Multifunctional Carbon Fiber Structural Battery](https://doi.org/10.1002/adma.202409725). Advanced Materials 36(48), 2024. [Original institucional](https://research.chalmers.se/publication/542818/file/542818_Fulltext.pdf). Condições e bases de massa detalhadas no caderno de eletroquímica.
5. **EST-04.** Pacific Northwest National Laboratory. [All-Vanadium Pure Sulfate Redox Flow Battery Electrolytes and Cell Stack Designs](https://www.pnnl.gov/available-technologies/all-vanadium-pure-sulfate-redox-flow-battery-electrolytes-and-cell-stack). Referência da organização de reservatórios e stack.
6. [Caderno de cálculos](notas/modelo_r006.md), [caderno de eletroquímica e estrutura](notas/eletroquimica_estrutural.md), [nota pública de modularidade](notas/modularidade_publica.md) e [revisão independente](notas/revisao_independente.md).

**Estado final de engenharia:** arquitetura funcional proposta, parâmetros explicitados, 70 comparações algébricas reproduzíveis. Permanecem abertas a seleção de células, as interfaces físicas, o controle dinâmico, a caracterização no frio e a demonstração de troca sem interrupção. As rodadas anteriores permanecem preservadas.
