# Project Beats GPT 2031 — R003

## Adendo — Envoltória isolante e colmeia estrutural como radiador

**12/12/2026 · Bancada GPT.2031 · propostas de Júnior, desenvolvimento e cálculos por GPT.** Este adendo incorpora a camada sintética análoga à gordura e a colmeia com função de trocador de calor, inclusive em uma área estrutural separada das turbinas. Complementa o relatório de geometria e rede térmica; os documentos anteriores são preservados. O estado é conceitual, com cálculos estacionários condicionais, sem protótipo, CFD ou qualificação polar.

## 1. Arquitetura de referência

A envoltória reduz perdas térmicas dispersas. O circuito interno leva calor aos destinos que precisam dele, e uma saída térmica definida permite rejeitar o excedente. A vedação mantém a fronteira ambiental; a camada isolante aumenta a resistência térmica dessa fronteira. São funções complementares. Não é necessário expor o compartimento eletrônico ao vento para transferir calor ao ambiente.

Para a primeira comparação, adotamos **colmeia/radiador em módulo próprio nas costas ou nos flancos**, com passagem de ar independente do canal das turbinas. A ligação entre ambos é térmica e estrutural. A opção com colmeia no mesmo canal das turbinas permanece como variante de ensaio: só seus resultados podem demonstrar se o aproveitamento de espaço e fluxo compensa a perda de pressão introduzida.

| Parte | Função proposta | Interface a dimensionar |
|---|---|---|
| Pele externa | Proteção ambiental e mecânica | Juntas, abrasão, reparo e água |
| Barreira estanque | Manter o compartimento seco e limitar renovação de ar | Passagens de eixos, cabos e tubos |
| Camada isolante | Reduzir a perda de calor pela envoltória | Espessura, condutividade, compressão e pontes térmicas |
| Placas e circuito internos | Captar e transportar calor de componentes | Contato térmico, temperatura disponível e vazão |
| Ramos para baterias e degelo | Entregar calor conforme demanda local | Temperaturas admissíveis e prioridade |
| Colmeia/radiador separada | Trocar calor com o ar e contribuir estruturalmente | Área, orientação de cargas, circulação de ar e pressão do fluido |

![Envoltória isolante, rede térmica e colmeia/radiador com passagem de ar própria. Esquema funcional; não define dimensões de fabricação.](figuras/envoltoria_isolante_r003.svg)

## 2. Materiais por função

A camada isolante pode ser estudada com espumas de células fechadas, mantas de aerogel reforçado e composições em camadas. A seleção deve usar condutividade e comportamento mecânico nas condições de temperatura, umidade e compressão da peça. A NASA descreve aerogéis compósitos flexíveis reforçados por tecidos, papéis ou feltros [1]. Um estudo experimental de aerogel de sílica hidrofóbico relata condutividade de 0,022 W/(m·K) a −10 °C e ensaios de deformação antes e depois de exposição a nitrogênio líquido [2]. São precedentes de materiais; não especificações já aprovadas para esta roupagem.

A água ou solução de trabalho exerce o papel de transportar calor; a escolha da mistura precisa considerar congelamento, viscosidade e compatibilidade, como discutido no caderno de materiais. Grafeno ou grafite podem entrar em caminhos de espalhamento térmico, sensores ou aquecimento resistivo conforme sua forma e suas interfaces. Uma trilha condutora que atravesse a camada isolante também pode constituir uma ponte térmica. A combinação material deve favorecer condução onde há transporte desejado e resistência térmica onde se quer conservar calor.

O controle local proposto permanece: dutos termorresponsivos modificam a passagem; retenções flexíveis respondem à diferença de pressão; curvas e junções são desenhadas para orientar o escoamento. A rejeição pela colmeia pode ser reduzida pelo ramo térmico, preservando sua passagem de ar. A hipótese de atuação passiva ainda requer medida de deslocamento, força, histerese, vazamento e resposta térmica.

## 3. W005 — O efeito da camada isolante

Foi calculada uma grade de **270 cenários**. O núcleo equivalente é isotérmico a 20 °C; os ambientes são −20, −40 e −60 °C. Variam a espessura de 0 a 40 mm, a condutividade assumida entre 0,02 e 0,04 W/(m·K) e a condutância de pontes térmicas entre 0 e 0,3 W/K. Os valores são hipóteses de sensibilidade, sem atribuição a produtos.

A parede possui resistências em série, com pontes térmicas em paralelo. O modelo usa área de 0,5 m², resistência interna por área de 0,1 m²·K/W e coeficiente externo prescrito de 20 W/(m²·K):

\[
R''=R''_{interno}+t/k+1/h_{ext}
\]

\[
P_{envoltoria}=\left(A/R''+G_{pontes}\right)(T_{nucleo}-T_{ambiente})
\]

As entradas de 42 e 105 W correspondem apenas às magnitudes de calor gerado dos exemplos F1/F2 do W003. **W005 supõe que esse calor esteja efetivamente disponível no núcleo.** Não transporta as temperaturas ou ofertas recuperáveis daqueles exemplos. Uma fonte mais fria que o núcleo não entrega espontaneamente calor a ele. O modelo também não calcula temperatura real de equilíbrio, partida a frio, radiação, vazamentos ou circulação.

No exemplo abaixo, o ambiente é −40 °C, a condutividade assumida é 0,03 W/(m·K), as pontes somam 0,1 W/K e há 105 W efetivamente disponíveis no núcleo. A demanda dos subsistemas é 20 W, com transferência útil ilustrativa de 60% do calor encaminhado.

| Camada | Perda pela envoltória | Déficit para manter núcleo | Calor entregue aos subsistemas | Rejeição adicional requerida |
|---|---:|---:|---:|---:|
| 0 mm | 206,00 W | 101,00 W | 0 W | 0 W |
| 5 mm | 100,74 W | 0 W | 2,56 W | 0 W |
| 10 mm | 68,07 W | 0 W | 20,00 W | 3,60 W |
| 20 mm | 42,73 W | 0 W | 20,00 W | 28,93 W |
| 40 mm | 26,22 W | 0 W | 20,00 W | 45,44 W |

Com 20 mm, o balanço é: **105 = 42,73 + 20,00 + 13,33 + 28,93 W**, por arredondamento. São, respectivamente, perda pela envoltória, serviço térmico, perda de transporte e calor ainda a rejeitar. O isolamento aumenta a disponibilidade para uso e torna mais relevante o caminho deliberado para dissipar o excedente. Os 28,93 W são uma exigência térmica calculada; a capacidade da colmeia de dissipá-los ainda não foi dimensionada.

O exemplo de fonte menor evita uma conclusão universal: com 42 W e 40 mm, restam 15,78 W após a envoltória; a entrega de 60% fornece 9,47 W, mantendo déficit de 10,53 W nos subsistemas. As pontes também importam: a 0,3 W/K e diferença de 80 K, representam 24 W independentemente da espessura principal. Essas saídas, inclusive as desfavoráveis, permanecem no CSV completo.

![Sensibilidade do isolamento: perda pela envoltória, calor útil e necessidade de rejeição sob hipóteses explícitas.](modelo_isolamento/sensibilidade_isolamento.svg)

## 4. A colmeia como trocador e peça estrutural

Propomos manter o líquido em canais fechados ligados às paredes, à base ou às aletas da colmeia, enquanto o ar atravessa seus vãos. A peça pode espalhar calor, transferi-lo ao ar e receber calor para manter regiões funcionais contra gelo. A potência destinada à manutenção contra gelo e a potência rejeitada ao ar precisam constar do mesmo balanço.

Há precedente experimental próximo: Doğan, Öztürk e Turhan compararam quatro superfícies de trocadores compactos, incluindo colmeia deslocada, em túnel de ar. O estudo avalia transferência térmica e queda de pressão conjuntamente; seus resultados dependem da métrica e das condições ensaiadas [3]. O resumo consultado não demonstra operação polar ou associação a turbinas. Ele sustenta a escolha da colmeia como candidata real para ensaio.

O módulo separado permite variar tamanho das células, profundidade, área frontal e densidade de aletas sem obrigar o vento das turbinas a atravessá-lo. Continua existindo resistência ao ar no próprio radiador e possível arrasto sobre a roupagem. Sua posição e orientação podem aproveitar vento disponível; em calmaria, a rejeição precisa ser reavaliada para convecção natural ou ventilação auxiliar, cujo consumo deve entrar no orçamento.

A contribuição estrutural depende da construção. O guia da Hexcel descreve o trabalho conjunto entre faces, núcleo e adesivo e a direcionalidade das propriedades [4]. Devem ser comparadas duas soluções: **colmeia aberta com moldura e caminhos de carga próprios**, que permite ar pelos vãos, e **painel sanduíche fechado que transfere calor a superfícies ou aletas externas**. A resistência de um painel fechado não pode ser atribuída diretamente a uma colmeia aberta de radiador. Canais internos, fixações e ciclos térmicos entram no cálculo da peça real.

## 5. Colmeia vertical e circulação natural do ar

A diferença de temperatura pode sustentar movimento passivo do ar: o líquido aquece as paredes da colmeia, as paredes aquecem o ar, sua densidade diminui e o ar sobe. Entradas inferiores e saídas superiores permitem renovação. Esse caminho fica fora do compartimento eletrônico estanque. O funcionamento não exige abrir a barreira ambiental da eletrônica.

Há um precedente direto: Yang et al. ensaiaram colmeias hexagonais de alumínio com extensões de chaminé para resfriamento de LEDs [5]. O resumo relata dependência do desempenho com altura e forma da extensão. Esses resultados apoiam o ensaio de uma colmeia vertical; suas condições não demonstram a capacidade térmica da roupagem.

O **W006** calcula somente a pressão motriz de nove situações, usando ar ideal a uma mesma pressão de referência e temperatura média representativa de cada coluna:

\[
\Delta p=gH(\rho_{externo}-\rho_{canal})
\]

\[
\rho_{canal}=\rho_{externo}\,T_{externo}/(T_{externo}+\Delta T_{ar})
\]

Com ambiente de −20 °C, densidade externa assumida de 1,4 kg/m³, altura vertical de 0,5 m e ar no canal em média 20 K mais quente, a pressão calculada é aproximadamente **0,503 Pa**. A diferença usada é entre o ar das duas colunas; a diferença entre o líquido e o ambiente não pode ser substituída diretamente nela. O aquecimento efetivo do ar depende da troca térmica e da vazão.

A vazão aparece no ponto em que a pressão motriz equilibra as perdas dos canais e aberturas. Por isso W006 não converte esse valor em vazão nem em watts dissipados. Canais verticais, área livre, entradas arredondadas, saídas desobstruídas e espaçamento adequado são variáveis para comparação. A posição do corpo modifica a altura vertical útil; vento externo pode ajudar ou contrariar o escoamento. Manteremos a ventilação natural como modo a dimensionar, com eventual assistência avaliada apenas onde a carga exceder sua capacidade demonstrada.

Dados e hipóteses estão em [modelo_pressao_natural/README.md](modelo_pressao_natural/README.md). Esse estudo também não afirma que a circulação do líquido ocorrerá sem bomba: o circuito líquido possui seu próprio balanço hidráulico e de flutuabilidade.

## 6. Comparação que orienta a próxima bancada

| Variante | Passagem do ar | Pergunta principal |
|---|---|---|
| Referência: colmeia estrutural/radiador separada | Costas ou flancos; canal próprio | Quanto calor rejeita por massa e área, preservando função estrutural? |
| Colmeia no canal das turbinas | Compartilhada com os rotores | O ganho de integração compensa a mudança da curva de geração e a perda de pressão? |
| Painel estrutural fechado com troca externa | Ar sobre faces ou aletas externas | A transferência pela face mantém área e resistência mecânica adequadas? |

Os primeiros ensaios devem medir, sob as mesmas condições, temperatura e vazão do fluido, calor transferido ao ar, queda de pressão, potência auxiliar, massa e deformação sob carga. No frio, acrescentam-se drenagem e obstrução por gelo. Uma comparação com fluxo de ar fixado e outra com a mesma pressão disponível evitam confundir melhoria térmica com mudança involuntária da vazão.

O W005 inclui verificação de balanço, comportamento com espessura e independência da condutividade quando a camada tem espessura zero. O maior resíduo do balanço foi 1,78×10⁻¹⁵ W. Isso verifica a implementação da hipótese. Dados, configuração e código estão em [modelo_isolamento/README.md](modelo_isolamento/README.md). O caderno de envoltória complementa a seleção de interfaces e materiais.

## Referências e alcance da consulta

1. NASA Glenn Research Center. [Aerogel Reinforced Composites, LEW-TOPS-141](https://technology.nasa.gov/patent/LEW-TOPS-141). Página institucional consultada; seus ensaios de alta temperatura não foram convertidos em qualificação polar.
2. Zhao et al. [Thermal and Mechanical Performances of the Superflexible, Hydrophobic, Silica-Based Aerogel for Thermal Insulation at Ultralow Temperature](https://doi.org/10.1021/acsami.1c02910), ACS Applied Materials & Interfaces, 2021. Resumo indexado do artigo consultado; não se reivindica leitura integral.
3. Doğan, Öztürk e Turhan. [Air side thermal and hydraulic performance assessment of skived, louver, offset honeycomb, and metal foam finned mini-channel heat exchangers](https://doi.org/10.1016/j.jestch.2025.102242), 2025. Resumo integral consultado no registro institucional dos autores; artigo completo não recuperado.
4. Hexcel. [Honeycomb Sandwich Design Technology](https://www.hexcel.com/wp-content/uploads/2026/01/Honeycomb_Sandwich_Design_Technology.pdf), dezembro de 2000. Trechos de construção, seleção e comportamento estrutural consultados; sem adoção de valores admissíveis para uma peça fabricada.
5. Yang, Bai, Lu e Kim. [Experimental investigation of chimney-enhanced natural convection in hexagonal honeycombs](https://doi.org/10.1063/2.1403205), Theoretical and Applied Mechanics Letters 4, 032005, 2014. Resumo editorial indexado consultado; sem leitura integral ou transferência dos resultados para operação polar.
