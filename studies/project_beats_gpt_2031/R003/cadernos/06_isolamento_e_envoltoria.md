# R003 — Isolamento, envoltória seca e colmeia térmica

**Estado: proposta de arquitetura.** Referência: 12 de dezembro de 2026. Este adendo não seleciona materiais comerciais nem demonstra autonomia térmica. A analogia com uma camada de gordura é funcional: reduzir perdas e preservar calor útil junto aos subsistemas.

## 1. Três funções complementares

| Função | Resultado pretendido | Limite |
|---|---|---|
| Isolamento térmico | Reduzir a transferência indesejada através da envoltória | Não produz calor nem elimina perdas por juntas e conexões |
| Estanqueidade e barreira seca | Limitar entrada de ar, água e vapor no compartimento protegido | A vedação precisa incluir passagens, tampas e articulações; água já aprisionada continua presente |
| Gestão do calor | Distribuir calor disponível e rejeitar excedentes | Exige caminhos térmicos, temperaturas e capacidades compatíveis |

A solução proposta combina essas funções. Uma caixa bem vedada pode conduzir muito calor pela parede; um isolante pode permitir passagem de vapor; reter calor excessivamente pode ultrapassar limites internos. O projeto deve dimensionar o conjunto.

## 2. Organização da envoltória

Propõe-se uma casca externa resistente ao vento e à abrasão, uma camada isolante protegida contra compressão excessiva, uma barreira contínua ao redor do compartimento seco e caminhos internos deliberados de distribuição térmica. As zonas de computação, bateria e atuação podem ter limites distintos, ligados pela rede térmica conforme necessidade.

O volume seco deve permanecer separado dos canais de ar das turbinas e dos radiadores. O calor pode atravessar sua fronteira por uma interface condutiva ou circuito fechado; não é necessário introduzir ar externo sobre a eletrônica. Cabos, tubos e eixos exigem interfaces compatíveis com movimento, contração e diferença de pressão.

Parafusos, suportes metálicos e conexões podem formar pontes térmicas. Nas articulações, foles e sobreposições precisam conservar cobertura durante o movimento sem exigir grande torque adicional. Um isolante rígido adequado ao tórax pode ser inadequado a um cotovelo.

Para uma câmara realmente fechada, montagem seca, acompanhamento de umidade/ponto de orvalho e controle da água residual são medidas propostas. Dessecantes têm capacidade finita. Variações de temperatura e pressão externa também solicitam paredes e selos. Uma membrana que equaliza pressão por troca gasosa seria outra opção de arquitetura, não um compartimento hermético em sentido estrito.

## 3. Materiais candidatos e evidência disponível

| Família | Papel possível | Incógnita principal |
|---|---|---|
| Espuma de célula fechada | Núcleo isolante moldado ou painéis segmentados | Condutividade, absorção e deformação após ciclos e montagem |
| Aerogel flexível reforçado | Isolamento onde a espessura disponível é pequena | Desempenho comprimido, bordas, encapsulamento e flexão repetida |
| Espuma elastomérica; elastômero maciço | Respectivamente isolamento flexível; selos e foles | Flexibilidade no frio e resistência das emendas; são funções diferentes |
| Sanduíche de faces e núcleo isolante | Proteção, isolamento e possível participação estrutural | Ligações, pontes térmicas, orientação de carga e danos locais |

A ficha Cryogel Z, revisão 9.0 de 2024, declara uma manta de aerogel laminada a retardador de vapor. Informa **k = 0,016 W/(m·K) à temperatura média de −17,8 °C**, segundo ASTM C177, sob **carga mecânica de compressão de 2 psi**. Também apresenta ensaios de flexibilidade, compressão e umidade. São dados de uma formulação e condições determinadas, não de toda família de aerogéis ou da roupagem montada. [1]

Para a espuma NH/ArmaFlex, a ficha declara **k ≤ 0,036 W/(m·K) à temperatura média de 0 °C**, segundo ASTM C518, e registra redução de flexibilidade abaixo de −29 °C. Isso mostra por que resistência térmica e mobilidade precisam ser verificadas separadamente. [2]

Como referência experimental distinta, Zhao e colaboradores relatam aerogel de sílica flexível com **k = 0,022 W/(m·K) a −10 °C** e comportamento mecânico avaliado após ciclos e tratamento em nitrogênio líquido. O resumo não demonstra uma junta articulada operando continuamente nessas condições. Suas propriedades não devem ser combinadas com as de outro produto para criar um material hipotético superior. [3]

Também não se transferem resultados de isolamento multicamada em alto vácuo para ar frio. O registro experimental da NASA distingue explicitamente os regimes de pressão para combinações de aerogel e isolamento multicamada. [4]

## 4. Retenção, partida e rejeição

Para um painel homogêneo ideal, a resistência por área cresce aproximadamente como **R = espessura/k**. Na envoltória real, entram resistências de contato, juntas, pontes e trocas externas. A espessura útil é a que permanece após montagem e movimento; o menor k isoladamente não determina a melhor solução.

Uma representação concentrada do compartimento é:

\[
C_{ef}\frac{dT}{dt}=P_{diss}+\dot Q_{recebido}
-\dot Q_{perdido}-\dot Q_{rejeitado}.
\]

O isolamento reduz perdas; a capacidade térmica retarda mudanças. Ambos preservam calor existente. Após permanência suficientemente longa no frio, sem dissipação ou fonte externa, o compartimento também esfria. A partida exige reserva e sequência compatíveis com as temperaturas admissíveis dos subsistemas.

Durante atividade intensa, o mesmo isolamento pode dificultar o resfriamento. Por isso, a proposta mantém uma rota de rejeição controlada, vinculada à necessidade térmica, com limites independentes. O calor recuperado atende destinos que possam recebê-lo; se não houver demanda útil, o radiador precisa poder dissipar o excedente. A barreira seca permanece fechada durante essa transferência.

## 5. Colmeia como trocador e elemento estrutural

A referência inicial é um **painel nas costas ou flancos, com passagem de ar própria, separado das turbinas e ligado à rede térmica comum**. Isso permite estudar sua resistência ao ar sem inseri-la automaticamente no canal de geração. Compartilhar o canal continua uma alternativa comparativa, dependente de medição.

O ar circula pelos vãos. O líquido permanece em canais fechados nas paredes, em tubos associados ou em uma placa acoplada às aletas. A parede transfere calor entre circuitos sem misturar seus fluidos. O mesmo painel pode receber calor para prevenir gelo local ou rejeitar excedentes, conforme o objetivo. Reduzir a alimentação térmica permite conservar calor interno mantendo a passagem de ar aberta.

A comparação deve considerar **transferência térmica, perda de pressão, massa e energia de circulação**. Doğan e colaboradores compararam experimentalmente trocadores com diferentes aletas, colmeia e espuma metálica; o precedente sustenta avaliar desempenho térmico e hidráulico conjuntamente, sem declarar a colmeia universalmente ótima. [5]

Com canais aproximadamente verticais e ar aquecido, convecção natural é uma opção de estudo; há investigação experimental específica em colmeias hexagonais. [6] Altura útil, postura, diferença de temperatura, obstrução e vento alteram o funcionamento. Não se presume vazão suficiente em qualquer orientação.

A participação estrutural depende da orientação das células, faces do sanduíche, juntas, cargas e condições de apoio. Canais de líquido e recortes também alteram resistência, massa e concentração de tensões. O painel térmico não será classificado como estrutural apenas por possuir geometria celular.

## 6. Cinco ensaios para resolver as principais incógnitas

1. **Painel térmico montado:** medir perda de calor com juntas, fixações e compressão reais, em ar parado e sob vento, comparando os candidatos.
2. **Compartimento seco:** acompanhar vazamento, umidade e condensação durante ciclos térmicos e diferenças de pressão, incluindo conectores e tampas.
3. **Articulação no frio:** medir torque, integridade das camadas e desempenho térmico antes/depois de flexão e compressão repetidas.
4. **Partida e carga máxima:** registrar aquecimento inicial, retenção em espera e rejeição de excedentes, verificando limites separados de bateria e eletrônica.
5. **Painel de colmeia:** comparar calor transferido e perda de pressão com referência simples, em convecção natural/forçada, incluindo postura, água e obstrução.

São ensaios propostos, ainda não executados. Seus resultados devem substituir hipóteses de condutância, capacidade, fuga, durabilidade e vazão antes de ampliar a envoltória.

## Referências públicas e alcance da consulta

[1] **Aspen Aerogels, Cryogel Z, Rev. 9.0, 4/2024.** Tabelas e condições técnicas das duas páginas consultadas; sem seleção comercial. https://www.aerogel.com/wp-content/uploads/2024/08/Cryogel_Z_Datasheet_English_v9.0.pdf

[2] **Armacell, NH/ArmaFlex — Technical specs.** Tabela e nota sobre flexibilidade consultadas. https://www.armacell.com/en-US/product/technical-specs/nharmaflex

[3] **Zhao et al., 2021, ACS Applied Materials & Interfaces.** Resumo integral consultado; artigo completo não auditado. DOI 10.1021/acsami.1c02910. https://pubmed.ncbi.nlm.nih.gov/33904728/

[4] **Johnson, Fesmire e Demko, 2009, NASA KSC-2009-111.** Resumo do registro consultado; sem transferência de coeficientes. https://ntrs.nasa.gov/citations/20130012459

[5] **Doğan, Öztürk e Turhan, 2025.** Precedente experimental identificado e resumo conferido na pesquisa desta rodada; sem leitura integral nem transferência de ganhos. DOI 10.1016/j.jestch.2025.102242. https://avesis.ogu.edu.tr/publication/details/b2d1d223-d480-464a-8158-bd01b8176447/air-side-thermal-and-hydraulic-performance-assessment-of-skived-louver-offset-honeycomb-and-metal-foam-finned-mini-channel-heat-exchangers

[6] **Yang, Bai, Lu e Kim, 2014.** Precedente de convecção natural identificado na pesquisa; nenhum coeficiente adotado. DOI 10.1063/2.1403205. https://www.sciencedirect.com/science/article/pii/S2095034915303147

