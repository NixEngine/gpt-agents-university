# R005 — Fluidos especializados e interfaces entre circuitos

## Conclusão técnica

A separação por função permite manter um banho dielétrico junto da eletrônica e um circuito de transporte exposto ao frio, ligados por trocador de calor. Uma eventual terceira ramificação aquosa, mantida numa zona termicamente protegida, pode aproveitar a capacidade térmica de água/glicol. A escolha de fluido passa a acompanhar temperatura, contato elétrico, materiais molhados e esforço de bombeamento de cada zona. Trata-se de uma arquitetura proposta para ensaios; as fichas abaixo não qualificam a roupagem inteira.

O retorno resfriado e a ida aquecida existem dentro de cada circuito. Os dois fluidos permanecem separados no trocador: suas vazões, pressões e composições podem ser independentes. A passagem de calor exige uma diferença de temperatura e condutância suficientes. O fluido de menor temperatura pode receber calor; sua viscosidade baixa, por si só, não define a quantidade transferida.

## Pontos utilizáveis em cálculos

As unidades da tabela são SI. Cada linha reúne propriedades explicitamente publicadas à mesma temperatura. São valores típicos do documento indicado, sem tratamento de incerteza experimental.

| Fluido e versão | T (°C) | Densidade (kg/m³) | cp (J/kg K) | Viscosidade dinâmica (Pa s) | Condutividade (W/m K) |
|---|---:|---:|---:|---:|---:|
| SYLTHERM XLT, brochura Dow, tabela 5 | −60 | 937,4 | 1604 | 0,0094 | 0,1269 |
| SYLTHERM XLT, mesma tabela | −40 | 916,9 | 1646 | 0,0052 | 0,1231 |
| SYLTHERM XLT, mesma tabela | 0 | 875,8 | 1730 | 0,0020 | 0,1150 |
| SYLTHERM XLT, mesma tabela | 20 | 855,3 | 1772 | 0,0014 | 0,1108 |
| SYLTHERM XLT, mesma tabela | 40 | 834,7 | 1814 | 0,0010 | 0,1064 |
| RENOLIN FECC 5 SYNTH, brochura US, p6 | 50 | 775 | 2080 | 0,0031 | 0,133 |
| RENOLIN FECC 7, mesma brochura | 50 | 809 | 1920 | 0,0047 | 0,126 |

Fontes: [Dow, dados técnicos XLT](https://cms.chempoint.com/getmedia/27813f61-a6d3-4fa3-89d5-0999af23ce4a/SylthermXLTBrochure.pdf.aspx); [FUCHS, brochura US](https://wwwfuchscom-94ba.kxcdn.com/fileadmin/us/product-data/Single-Phase-Immersion-Cooling-Fluids_Brochure_US.pdf).

O JSON `fontes_publicas/fluidos_fichas.json` contém 18 pontos coincidentes, condições, URLs, identificadores de fonte e ressalvas. Nenhum dos dados de imersão a 50°C foi extrapolado até −40°C. A tabela XLT é de líquido saturado e não resolve efeitos de pressão. O ponto −30°C apresenta precisão irregular na transcrição original e ficou fora da seleção.

## O que as fontes acrescentam

**Circuito externo frio.** A tabela XLT permite estudar a viscosidade dependente da temperatura de um silicone líquido: 9,4 mPa s a −60°C, contra 1,0 mPa s a 40°C. A faixa de uso de −100 a 260°C é apresentada pela Dow para transporte térmico em fase líquida. Ela não constitui qualificação da eletrônica imersa nem prova de compatibilidade de todos os selos. Sua adequação ao circuito externo deve considerar a bomba, as conexões, a pressão e os materiais da montagem. A brochura apresenta ponto de fulgor fechado de 47°C; portanto, a boa fluidez no frio vem acompanhada de requisitos próprios para o circuito fechado. [Página atual Dow](https://www.dow.com/en-us/pdp.syltherm-xlt-heat-transfer-fluid.23834z.html).

**Banho dielétrico temperado.** A brochura FUCHS fornece um conjunto completo a 50°C, que serve a um cálculo pontual verificável. A página US atual traz outros dados a 25°C; a página UK traz cp diferente a 40°C. A causa dessa diferença regional/documental não foi estabelecida. Usou-se uma única versão por cálculo e não uma curva combinando as páginas. O pour point de −66°C do FECC 5 SYNTH não demonstra vazão ou partida da bomba nessa temperatura. [Página US](https://www.fuchs.com/us/en/single-phase-immersion-cooling-fluids/); [página UK](https://www.fuchs.com/uk/en/products/product-program/special-application-lubricants/single-phase-immersion-cooling-fluids/).

**Candidatos com ficha incompleta para comparação hidráulica estrita.** A TDS Shell S3 X traz densidade a 15°C, viscosidades cinemáticas a 0 e 40°C e pour point −42°C, sem tabela de cp/condutividade. A PDS Castrol DC15 de 22/08/2023 traz cp 2240 J/kg K e condutividade 0,126 W/m K a 40°C, mas densidade a 15,6°C. Esses conjuntos permanecem registrados, sem fingir que todas as propriedades foram medidas à mesma temperatura. [Shell TDS](https://www.shell.in/business/lubricants-and-engine-oils/sector-expertise/process-oils/immersion-cooling-fluids/_jcr_content/root/main/section_1327176521/text_485820167.multi.stream/1661500072322/977defff023425a0a5a6d5995a7c9509ec42dc7f/tds-immersion-cooling-fluid-s3-x.pdf); [Castrol PDS](https://www.castrol.com/content/dam/castrol/country-sites-new/en_gb/united-kingdom/home/documents/products/castrol-on-immersion-cooling-fluid-dc-15-product-data.pdf).

## Interfaces e materiais

O [guia Shell de compatibilidade](https://www.shell.in/business/lubricants-and-engine-oils/sector-expertise/process-oils/immersion-cooling-fluids/_jcr_content/root/main/section_1327176521/text_485820167.multi.stream/1670322520424/0855319fd60995fa625688ac5db228850281025c/shell-immersion-cooling-fluid-material-compatibility-guide.pdf) classifica EPDM e borracha de silicone como inadequados para seus fluidos GTL. PTFE, FKM e nitrila com teor superior a 35% aparecem como aceitáveis na triagem. A avaliação permanece dependente de formulação, fornecedor e condições reais. **Borracha de silicone é um elastômero sólido; XLT é um fluido silicone.** A matriz para óleo GTL não se transfere automaticamente ao circuito XLT.

Isso muda a implementação dos dutos e válvulas maleáveis já propostos: o atuador termorresponsivo pode ficar externamente ao tubo e movimentar um elemento compatível com o fluido. Assim, a função de resposta térmica não precisa ser exercida pelo mesmo material que contém o líquido. Essa é uma proposta de projeto, ainda sem ensaio de deformação, vedação ou fadiga.

Imersão não elimina automaticamente incompatibilidades de adesivos, materiais de interface térmica, vedações, conectores, capacitores e isolamento. O artigo técnico próprio da Shell relata contaminantes provenientes da interação de fluidos com materiais de hardware em tanques de mineração; seus ganhos térmicos não foram transferidos à roupagem. O artigo oferece evidência de que a qualidade do fluido e a compatibilidade devem ser acompanhadas ao longo do uso. [Shell TechXplorer, 2024, pp70–77](https://www.shell.com/what-we-do/technology-and-innovation/shell-techxplorer-digest/2024-2-shell-techxplorer-digest/_jcr_content/root/main/section_1944918422/text_52551135_copy.multi.stream/1733905937706/9fd4662bd944feff58b1b5f08ab89e570e99c4ac/STCHDigest2024_12_shivaprasad.pdf).

## Hermeticidade e mobilidade: decisões propostas

Cada circuito deve ter compensação de volume, pressão de trabalho definida, enchimento e manutenção próprios. O compartimento de imersão pode usar um volume de compensação separado por diafragma, evitando um reservatório aberto. A massa de líquido e sua movimentação durante inclinação e aceleração precisam entrar no desenho mecânico; divisórias internas e volumes menores são variantes a comparar. A disposição do trocador deve manter os componentes cobertos em todas as posturas previstas. Esses aspectos não foram simulados nesta nota.

Os ramais para bateria, degelo e radiador podem continuar seguindo a regulação distribuída R004. O calor só é destinado ao ramal quando a fonte tem temperatura útil e a transferência respeita os limites do destino. Em partida fria, a porção de imersão pode permanecer isolada do radiador até aquecer; já a circulação externa usa o fluido escolhido para o frio. O circuito hidráulico de atuação mecânica deve permanecer independente: a adequação térmica de um líquido não demonstra lubricidade, resistência ao desgaste ou compatibilidade necessária ao powertrain.

## Alcance da leitura e preservação

Foram lidas integralmente as TDS/PDS Shell e Castrol e o guia Shell, os textos e tabelas do artigo Shell e da brochura FUCHS; não foram digitalizadas curvas gráficas. Da brochura Dow foram lidos os trechos técnicos e a tabela SI relevantes, não todas as curvas de engenharia. Os originais baixados e extratos são cache de consulta em `fontes_publicas/originais`, excluído do pacote entregue e do Git; hashes e URLs ficam nos recibos de download. As cópias Dow e FUCHS retornaram HTTP403 e451 na tentativa de download local, mas seus textos foram acessíveis pela ferramenta de pesquisa. Não houve contato com fabricantes ou ensaio físico.
