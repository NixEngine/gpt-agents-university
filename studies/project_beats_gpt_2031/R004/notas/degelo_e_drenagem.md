# R004 — Degelo, drenagem e resposta local distribuída

**Estado: proposta de arquitetura e exemplo ilustrativo.** Esta nota amplia a gestão térmica do Project Beats GPT 2031 sem alterar a R003. A inspiração simpático/parassimpático é funcional: mobilizar recursos diante de uma necessidade e recuperar condições estáveis depois dela. Essas respostas podem coexistir em zonas diferentes; não se presume reproduzir a fisiologia biológica.

## 1. O destino da neve integra o sistema térmico

O calor disponível pode aquecer e fundir neve ou gelo. Para a arquitetura, o percurso completo é **depósito → aquecimento/desprendimento → água ou fragmentos → saída → confirmação de passagem livre**. Fundir uma obstrução apenas transfere o problema se a água permanecer em uma cavidade ou alcançar outra região fria.

A FAA descreve *runback ice*: água que deixa superfícies protegidas e congela ou recongela em regiões desprotegidas. Também registra que esse gelo pode formar pontes sobre áreas aquecidas. Usamos esse precedente físico para incluir a drenagem no projeto, sem importar requisitos de certificação aeronáutica. [1]

Propõe-se distinguir neve solta, gelo aderido e água acumulada. Cada condição pode exigir uma resposta diferente. A temperatura do ar, isoladamente, não identifica qual delas está presente nem determina a potência útil que alcança a superfície.

## 2. Um único exemplo: 100 g a −20 °C

Considere **0,100 kg de gelo**, ou a mesma massa de água sólida contida em neve seca, inicialmente a −20 °C, convertida integralmente em água a 0 °C. Adotam-se, como aproximações constantes de engenharia:

- Calor específico do gelo: **2.100 J/(kg·K)**.
- Calor latente de fusão: **333.500 J/kg**.
- Potência térmica **líquida, constante, absorvida por essa massa: 50 W**.

O valor de fusão é uma referência arredondada, compatível com a ordem de grandeza experimental discutida por Osborne; não se atribui precisão metrológica moderna ao número histórico em joules internacionais. [2]

\[
E=m\,c_{gelo}\,(0-T_i)+mL_f
=4.200+33.350=37.550\ \mathrm{J}.
\]

\[
t=\frac{37.550}{50}=751\ \mathrm{s}
=12\ \mathrm{min}\ 31\ \mathrm{s}.
\]

Portanto, são **37,55 kJ**, equivalentes a aproximadamente **10,43 Wh térmicos**. Não acrescentamos perdas nesse cálculo porque os 50 W já são líquidos na fronteira da massa tratada. Uma fonte nominal de 50 W não garante essa entrega: aquecimento da estrutura e perdas no transporte e ao ambiente precisam ser descontados para determinar a potência líquida real.

O exemplo não aquece a água acima de 0 °C, não inclui nova deposição nem calcula a manutenção térmica dos drenos. A porosidade da neve altera volume, contato e transporte; não reduz a massa de gelo definida no exemplo.

## 3. Escolher o objetivo térmico por zona

**Fusão integral** transforma toda a massa selecionada em água. **Aquecimento da interface** procura liberar a ligação entre gelo e superfície, permitindo remover material ainda sólido. São opções distintas: a segunda pode tratar uma fração menor da massa, mas sua energia e eficácia dependem de adesão, geometria, aquecimento da peça e mecanismo de retirada. Não foi calculada ou medida uma economia para nossa roupagem.

Na proposta, cada zona escolhe o objetivo compatível com sua função: liberar um lábio, recuperar passagem numa célula, desobstruir um dreno ou remover gelo de um rotor. O desprendimento de fragmentos exige um caminho de saída que não os conduza a outro mecanismo.

O calor recuperado deve ser contabilizado uma vez, limitado pela dissipação realmente acessível, temperatura da fonte e capacidade de transporte. Distribuição direcional significa encaminhar esse calor ao destino necessário; não aumentar sua quantidade. Reservas elétricas complementam o atendimento quando previstas no orçamento.

## 4. Respostas locais, coordenação comum

Propõe-se organizar o ciclo por evidências locais e limites compartilhados:

| Estado da zona | Resposta proposta |
|---|---|
| Livre e estável | Monitorar; conservar calor útil e evitar aquecimento desnecessário |
| Depósito ou obstrução suspeitos | Cruzar temperatura superficial com observação, pressão diferencial ou resposta mecânica |
| Tratamento necessário | Verificar capacidade de saída e reservar calor/potência para a zona e seu dreno |
| Degelo em andamento | Aplicar calor limitado; observar resposta e condições das zonas vizinhas |
| Água ou fragmentos presentes | Manter o caminho de saída funcional; evitar retomada prematura |
| Passagem recuperada | Reduzir aquecimento e retornar gradualmente ao funcionamento |

Os drenos ficam fora do compartimento seco, com trajetos que evitem bolsões e cruzamento sobre eletrônica. Postura, gravidade e vento alteram o escoamento; propõem-se saídas distribuídas e verificação do caminho efetivamente disponível. A saída deve receber atenção antes de iniciar uma fusão que dependa dela.

Dutos termorresponsivos podem ajustar localmente a distribuição de calor; retenções flexíveis limitam refluxo onde houver diferença de pressão apropriada. A supervisão acompanha temperaturas, obstrução e orçamento do conjunto. Autonomia local pode reduzir dependência de comandos contínuos, mas mantém comunicação sobre indisponibilidade e demandas concorrentes.

Propõem-se limiares distintos de entrada/saída e tempo mínimo de observação para reduzir alternância excessiva; a estabilidade do conjunto ainda exige avaliação. Em rotores, o ciclo precisa considerar equivalência entre pás e vibração; a FAA registra efeitos associados a acúmulos e tratamentos assimétricos. [1] Falha de confirmação mantém a zona indisponível, sem bloquear automaticamente as zonas que continuam aptas.

## 5. Alcance desta rodada

A proposta define relações entre calor, estado local e destino da água. Não dimensiona drenos, sensores, tempos de pulso ou capacidades hidráulicas. O único resultado numérico é o exemplo de fusão integral. Não foram criados novos testes, modelos ou figuras.

## Referências primárias e alcance da leitura

**[1] FAA, AC 20-73A, Aircraft Ice Protection, 2006.** Reconsulta dirigida dos trechos de *runback*, proteção térmica e assimetria no apêndice H e seção R.1.3; sem leitura integral das 233 páginas nesta rodada. [Documento oficial](https://www.faa.gov/documentlibrary/media/advisory_circular/ac_20-73a.pdf).

**[2] Osborne, N. S., Heat of Fusion of Ice: A Revision, NBS RP1260, 1939.** Resumo e discussão inicial da revisão experimental consultados; o documento expressa resultados em joules internacionais. Os parâmetros constantes do exemplo são aproximações declaradas, sem reproduzir as correções metrológicas históricas. [Documento no NIST](https://nvlpubs.nist.gov/nistpubs/jres/23/jresv23n6p643_A1b.pdf).
