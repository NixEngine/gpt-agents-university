# R003 — Água, materiais bioinspirados, cristal líquido e grafeno

**Recorte dirigido para o Project Beats GPT 2031, 12 de dezembro de 2026.** Esta proposta organiza opções da rede térmica e dos elementos que mudam de forma. A seleção deve associar cada material a uma função e a um mecanismo mensurável: transportar calor, conduzir calor, detectar um estado ou produzir deslocamento sob carga.

## 2. Tabela de função, propriedade e limite

| Família ou arquitetura | Função candidata | Propriedade que precisa ser conhecida | Limite e ensaio decisivo |
|---|---|---|---|
| Água líquida de composição definida | Transporte de calor no circuito protegido | `ρ(T,p)`, `c_p(T,p)`, `μ(T,p)`, condutividade, pressão de vapor e mudança de fase | Usar a fase e a faixa de validade corretas; medir partida fria, perdas e troca térmica |
| Água + anticongelante formulado | Ampliar a faixa líquida do circuito | Composição, curva de congelamento, viscosidade, calor específico, condutividade e inibidores | Ponto de congelamento, capacidade de bombear e proteção contra ruptura são critérios diferentes; testar compatibilidade com a montagem |
| Canal complacente ou aba bioinspirada | Alterar seção, curvar uma superfície ou distribuir esforços | Rigidez direcional, deformação sob pressão, tempo de resposta, hidratação e ciclos | Identificar o estímulo e a força de retorno; comparar estados secos/úmidos e o fluido real |
| Cristal líquido em fase fluida | Elemento de resposta orientacional, óptica ou sensorial | Ordem molecular, transições, resposta a campo e confinamento | O material fluido requer contenção; ordem molecular não especifica, sozinha, uma peça que sustente carga |
| Elastômero de cristal líquido — LCE | Atuador termomecânico flexível | Reticulação, orientação dos mesógenos, curva deformação–temperatura–carga e relaxação | Medir curso e força bloqueada na faixa real de temperatura; caracterizar recuperação e ciclos |
| Rede polimérica de cristal líquido — LCN | Aba ou lâmina com deformação programada | Arquitetura da rede, orientação, espessura e resposta anisotrópica | LCN e LCE não são especificações intercambiáveis; composição e reticulação selecionam o comportamento |
| Grafeno ou derivado em filme, tinta ou compósito | Caminho elétrico/térmico, aquecedor ou sensor | Condutividade efetiva, contatos, percolação, orientação, resistência versus temperatura/deformação | Qualificar o filme real, substrato e interfaces; identificar grafeno, GO e rGO separadamente |
| Compósito com matriz ativa e fase carbonácea | Combinar atuação, condução e observação | Acoplamento entre calor, rigidez, resistência elétrica e deformação | Comparar matriz sem carga e compósito; o aditivo pode modificar tanto transporte quanto deformabilidade |

As funções são candidatas de projeto. Nenhum material, mistura ou mecanismo foi qualificado para operação antártica nesta rodada.

## 3. Água e anticongelante: o circuito depende da mistura completa

O calor transportado pode ser estimado por `P_térmica ≈ ṁ c_p ΔT` em um trecho sem mudança de fase, com propriedades adequadas ao estado. Mais geralmente, usa-se `P_térmica = ṁ(h_saída − h_entrada)`. A IAPWS fornece formulações separadas para propriedades termodinâmicas e viscosidade da água ordinária; são referências para água nas fases e regiões especificadas [P1]. **A composição é uma entrada adicional para uma solução anticongelante**, e sua tabela não deve ser substituída pela de água pura.

Para selecionar a mistura, precisamos das propriedades em toda a trajetória: partida fria, aquecimento, operação, parada e eventual perda de circulação. Uma mistura que permanece sem ruptura após congelamento parcial não demonstra capacidade de circulação naquela condição. A documentação do fabricante de DOWFROST, usada aqui como exemplo técnico e não como seleção de produto, diferencia proteção contra congelamento e contra ruptura, e associa uma propriedade de congelamento a uma diluição definida [P2]. Não adotamos sua temperatura nominal como limite de toda a roupagem.

Viscosidade, calor específico e condutividade entram em lados diferentes da decisão: vazão e bombeamento, capacidade de carregar calor e troca através da parede. A concentração que atende ao requisito de fase ainda precisa atender à partida da bomba e à potência auxiliar disponível. O programa de compatibilidade deve observar juntas, adesivos, elastômeros, metais e superfícies de troca em contato com a formulação real, incluindo variação dimensional, vazamento, corrosão, depósitos e envelhecimento.

Super-resfriamento de água é um estado metastável, dependente de nucleação e histórico; não o adotamos como margem operacional garantida. Água pesada, estados supercríticos ou vitrificação também não foram selecionados para o circuito.

## 4. Do vaso termorresponsivo ao material que realmente atua

A inspiração biológica é útil para canais ramificados, paredes complacentes, reforços orientados e abas que mudam forma. Para uma peça de engenharia, o próximo passo é escrever a relação realizada entre estímulo e geometria: por exemplo, `r = r(T_parede, Δp_transmural, estado interno)`. A dependência de temperatura não elimina o efeito da pressão ou da história de deformação. Materiais biológicos, géis e redes poliméricas podem depender também de hidratação e composição do meio; essas variáveis precisam permanecer observáveis.

O recorte anterior de dilatação térmica comum calcula a alteração geométrica por um coeficiente de expansão. Um LCE permite investigar outro mecanismo: a ordem orientacional dos grupos mesogênicos está acoplada a uma rede elastomérica reticulada, produzindo deformação macroscópica dependente da arquitetura e do estímulo. Uma rede com orientação programada pode produzir contração, alongamento relativo ou curvatura nas direções apropriadas. **Não se deve representar toda essa resposta por um único coeficiente de dilatação isotrópica.**

“Cristal líquido” identifica uma classe de organização da matéria; não designa automaticamente um elastômero. O fluido de cristal líquido, o LCE e a LCN têm estruturas mecânicas distintas. Para a bancada, a proposta é caracterizar primeiro uma tira ou anel do material escolhido: temperatura de atuação, curso livre, força bloqueada, retorno, tempo de aquecimento/resfriamento e deriva sob carga. Só depois a peça pode ser acoplada ao canal ou à aba.

A atuação pode receber calor recuperado, desde que o circuito alcance a temperatura e o fluxo térmico necessários à resposta desejada. Seu uso como regulador passivo local exige escolher o sinal da resposta: uma região fria pode abrir o ramal de fluido quente; uma região quente pode abrir o caminho de resfriamento. Temperatura percebida, histerese, atraso e interação com outros ramais determinam o comportamento do conjunto.

## 5. Grafeno e cristal líquido: uma combinação já demonstrada, com funções separáveis

O estudo *Hot Fingers* apresenta redes LCN que se curvam por aquecimento de trilhas impressas à base de grafeno. O artigo relaciona geometria, interfaces e aquecimento, com verificação térmica e demonstrações de garras controladas individualmente. É evidência experimental de uma arquitetura em que **a trilha fornece aquecimento resistivo e a rede de cristal líquido fornece a deformação** [P3]. O resultado não demonstra uma válvula passiva, uma pá eólica ou funcionamento polar.

Para o projeto, há três caminhos distintos a comparar: receber calor da rede térmica; gerar calor localmente por resistência elétrica; ou combinar ambos. O balanço precisa identificar de onde vem o calor e a energia de atuação. Um sensor carbonáceo pode ajudar a observar a peça, mas uma resistência elétrica que varia simultaneamente com temperatura e deformação exige calibração para separar as causas.

Folha ideal, filme, tinta, revestimento e compósito devem receber especificações próprias; o desempenho de uma forma não é automaticamente atribuído às demais. Número de camadas, oxidação, aglomeração, orientação, contatos e matriz devem integrar a especificação. Assim, o grafeno pode ser um componente útil de condução, aquecimento, sensoriamento ou reforço, enquanto **o movimento autônomo precisa de um mecanismo acoplado e de uma fonte de energia identificada**. Nenhum ganho de condutividade, curso ou potência foi incorporado ao W003 por analogia.

## 6. Próxima comparação material, finita e mensurável

Recomendamos comparar uma referência convencional com um único candidato termorresponsivo na mesma montagem: mesma pressão disponível, fluido, carga externa e ambiente. Registrar a curva `seção × temperatura × pressão`, o calor recebido, a vazão, o atraso e a recuperação. Para um candidato carbonáceo, acrescentar a versão sem aditivo e caracterizar resistência elétrica e temperatura independentemente. Isso permite decidir se a função útil vem da geometria, do transporte, da atuação ou da combinação.

O resultado desta rodada é um mapa de materiais e mecanismos para seleção experimental. Não houve cálculo novo de potência eólica, fabricação de atuador, ensaio ambiental ou escolha definitiva de fluido.

## Fontes primárias complementares e escopo

- **[P1] IAPWS.** [IAPWS-95 — propriedades termodinâmicas da água ordinária](https://iapws.org/technical-guidance/release/IAPWS-95) e [R12-08 — viscosidade](https://iapws.org/technical-guidance/release/viscosity). Descrições oficiais e domínios publicados consultados; não se reivindica implementação ou validação numérica das formulações nesta nota.
- **[P2] Dow.** [DOWFROST Heat Transfer Fluid](https://www.dow.com/en-us/pdp.dowfrost-heat-transfer-fluid.23545z.html). Descrição e propriedades publicadas consultadas para distinguir formulação, diluição, congelamento e ruptura. Não foi adotada uma receita nem uma seleção de fornecedor.
- **[P3] van Hazendonk, L. S. et al. (2024).** [Hot Fingers: Individually Addressable Graphene-Heater Actuated Liquid Crystal Grippers](https://doi.org/10.1021/acsami.4c06130). *ACS Applied Materials & Interfaces*, 16, 32739–32747. [Registro PubMed](https://pubmed.ncbi.nlm.nih.gov/38869014/) e [texto aberto](https://pmc.ncbi.nlm.nih.gov/articles/PMC11212024/). Resumo e trechos indexados de introdução/mecanismo consultados; o acesso direto ao texto retornou bloqueio, portanto não se declara leitura integral desse artigo.
