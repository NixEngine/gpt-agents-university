# R006 — Membros como baterias e distinção entre polos, eletrodos e módulos

**Projeto:** Project Beats GPT 2031 · **Data:** 12/12/2026 · **Estado:** estudo de arquitetura e evidências; sem qualificação de protótipo.

## 1. Decisão de arquitetura após a atualização do usuário

A referência desta rodada passa a ter **três baterias eletroquimicamente completas**: uma fixa na pelve, uma integrada ao membro inferior direito (MID) e outra ao membro inferior esquerdo (MIE). A bateria pélvica mantém a alimentação durante a troca de um membro, desde que a potência, a energia disponível e a transferência entre fontes tenham sido dimensionadas para essa condição. A eletrônica da interligação é tratada no estudo de integração da R006.

Essa referência preserva o objetivo de fazer o membro participar do armazenamento. Há diferentes níveis de integração possíveis: o membro pode reunir células distribuídas em sua geometria, pode integrar uma bateria ao conjunto resistente, ou pode empregar material que simultaneamente suporta cargas e armazena energia. Cada uma dessas construções pode ser modular e substituível. A existência de uma bateria pélvica independente acrescenta continuidade elétrica, mas não demonstra por si só que o robô se mantém mecanicamente estável sem um membro.

## 2. O que pode significar “um polo em cada lado”

Uma célula possui eletrodos positivo e negativo, meio de transporte iônico e separação eletrônica interna. O caminho externo dos elétrons e o caminho interno dos íons cumprem funções distintas. A explicação institucional do Argonne descreve os eletrodos, o separador e o eletrólito; ela sustenta essa distinção básica [S-EST-05].

| Construção | O que fica em cada lado | O que atravessa a ligação entre os lados | Consequência para a R006 |
|---|---|---|---|
| Terminais externos em posições diferentes | Conjuntos de células completas, ou apenas terminais remotos | Corrente eletrônica por condutores | A posição do terminal não determina a localização dos eletrodos dentro das células |
| Baterias completas distribuídas | Cada membro contém ambos os eletrodos de suas células | Energia elétrica pelo barramento | Permite que cada membro continue sendo uma unidade eletroquímica completa quando removido |
| Eletrodo positivo macroscópico num lado, negativo no outro | Cada lado contém apenas uma metade da célula | É necessário fechar também um caminho iônico | Exige outra geometria eletroquímica; uma ligação metálica sozinha não substitui o eletrólito |
| Bateria estrutural laminada | Material ativo e resistente em cada membro, com pares locais de eletrodos | Corrente eletrônica entre células/módulos | O material do membro pode armazenar energia preservando pequenas distâncias iônicas locais |
| Bateria de fluxo | Inventários químicos podem ocupar reservatórios em lados diferentes | Fluidos são bombeados até células próximas no stack | A separação espacial do armazenamento é mantida, mas as reações são realizadas num conjunto eletroquímico local |

As duas primeiras construções não exigem que a superfície metálica ou o material de toda a perna fique no potencial de um dos terminais. A geometria mecânica, a configuração elétrica e a organização eletroquímica são decisões diferentes.

### 2.1. Eletricamente em série não significa eletrodos distantes

Dois módulos em série conservam, em cada célula, o percurso iônico local. Para módulos compatíveis, as tensões somam, enquanto a quantidade de carga extraível pela cadeia é limitada pelo módulo que primeiro alcança seu limite de operação. Um ramo série simples é interrompido quando um de seus módulos é removido. Por isso, a continuidade proposta pelo usuário requer caminhos de alimentação que permaneçam disponíveis durante a retirada do membro.

Módulos de capacidades diferentes podem ser estudados com interfaces de conversão e controle adequadas. O fato de caberem fisicamente ou terem terminais semelhantes não basta para concluir que podem ser conectados diretamente em paralelo. A arquitetura de potência precisa tratar tensão, corrente, estado de carga e retorno de corrente. Esses detalhes ficam a cargo da integração elétrica da R006.

## 3. Avaliação literal de dois eletrodos separados

A hipótese original merece uma análise própria. Para um caminho iônico **homogêneo, isotérmico, de seção constante e regime ôhmico**, a parcela resistiva é:

\[
R_{\mathrm{ion}}=\frac{L}{\kappa A},\qquad
\Delta V_{\mathrm{ion}}=I R_{\mathrm{ion}},\qquad
P_{\mathrm{ion}}=I^2R_{\mathrm{ion}}.
\]

Aqui, \(L\) é a distância efetiva de condução, \(A\) a seção **do caminho que conduz íons** e \(\kappa\) a condutividade relevante desse caminho. A equação também aparece, reorganizada, no método de medição do eletrodo estrutural de [S-EST-02].

Essa relação permite formular requisitos, sem fingir que já existe uma bateria projetada. Para uma perda admissível \(\Delta V_{\max}\) e corrente \(I\):

\[
\kappa A/L \geq I/\Delta V_{\max}.
\]

O parâmetro a aumentar pode ser a área condutora, a condutividade, a quantidade de percursos em paralelo ou uma combinação. Reduzir a distância também reduz a parcela ôhmica. Isso não exclui uma arquitetura distribuída: determina quais caminhos devem ser dimensionados.

**A área aparente da perna, a superfície microscópica de um eletrodo poroso e a seção de um canal iônico não são intercambiáveis.** Somar volume ou área estrutural sem desenhar o transporte pode produzir uma previsão de resistência incorreta. Um material poroso exige condutividade efetiva, incluindo sua geometria e impregnação. Um canal variável exige integração espacial, e um eletrólito com gradientes de concentração exige modelagem de transporte além da relação ôhmica.

Também não se deve identificar essa parcela com a impedância completa da célula: permanecem cinética interfacial, difusão nos materiais ativos, polarização de concentração, condutores e contatos. Nenhuma resistência de uma perna foi calculada a partir dos dados de Chalmers neste estudo.

### Referências dimensionais, sem extrapolação

[S-EST-02] mede **7,4 × 10⁻⁴ S/cm = 0,074 S/m**, à temperatura ambiente, num **eletrodo positivo impregnado com eletrólito estrutural**. O método usa espessura de **80 µm** e área de **3 cm²**. Não é uma condutividade universal de líquidos, de todos os separadores ou de um componente a −40 °C. O dado é mantido como referência experimental com seu domínio original.

Como referência separada de membrana comercial, a ficha do fabricante Celgard 2325 informa **25 µm de espessura típica** e **39% de porosidade calculada** [S-EST-03]. Ela não fornece a condutividade efetiva do sistema projetado. Esse produto tampouco é o separador empregado na célula estrutural discutida a seguir.

## 4. O que a bateria estrutural de Chalmers demonstra

O artigo original de Chaudhary, Xu, Xia e Asp, publicado em *Advanced Materials* em 2024, demonstra fibra de carbono nos dois eletrodos: negativa sem revestimento ativo adicional e positiva revestida com LFP; separação local por celulose e matriz de eletrólito estrutural [S-EST-01].

| Dado publicado | Condição/base que deve acompanhar o valor |
|---|---|
| 30 Wh/kg; 46 W/kg | Base de massa dos eletrodos, separador e eletrólito estrutural; não de um membro completo |
| Separador de 30 µm; célula laminada de 102 µm | Separador NKK NF40-30; espessura da célula medida por microscopia |
| Módulo longitudinal ≈76 GPa; ≈65 GPa após ciclagem | Direção paralela às fibras; não isotrópico |
| Até 1.000 ciclos; eficiência coulômbica ≈100% | Ensaios a 0,1C, com corrente definida pela capacidade teórica do LFP; janela de 2–3,6 V |
| Corpos mecânicos ≈30 × 3 mm | Escala de amostra; ensaio longitudinal |

A pesquisa sustenta a possibilidade material de **estrutura com armazenamento integrado**. Aplicar seus números a uma perna exige outra etapa: juntas, conexões, selagem, proteção, bombas e demais massas entram no módulo final. As propriedades publicadas não demonstram, sozinhas, operação polar, impacto ou fadiga de marcha. O ensaio longitudinal também não determina a rigidez de uma peça em todas as direções.

### 4.1. Cuidados de leitura do próprio artigo

O texto contém uma inconsistência secundária entre 72 e 75 Wh/kg ao descrever a base de material ativo da célula de celulose. A referência desta rodada é o valor consistente de **30 Wh/kg na base de célula declarada**, acompanhado da definição de massa. A definição de massa da Figura 6B não constitui contabilização de uma embalagem final, eletrônica de proteção ou sistema térmico.

O artigo também aproxima verbalmente eficiência coulômbica e energética. As definições físicas precisam permanecer distintas:

\[
\eta_Q=Q_{\mathrm{descarga}}/Q_{\mathrm{carga}},\qquad
\eta_E=\frac{\int_{\mathrm{descarga}}VI\,dt}{\int_{\mathrm{carga}}VI\,dt}.
\]

Recuperar praticamente a mesma carga não demonstra ausência de perdas de energia, porque a tensão durante a carga e a descarga pode ser diferente. Não adotamos uma eficiência energética de 100% para nenhum balanço da R006.

Os resultados de pesquisa não estabelecem uma data de disponibilidade comercial. “Membro estrutural que é bateria” permanece uma linha experimental; “membro modular com células completas integradas à sua geometria” pode ser estudado separadamente, sem esperar que a primeira linha esteja qualificada.

## 5. Alternativa de fluxo: separar inventários sem alongar a membrana

O PNNL descreve baterias de fluxo com reservatórios de eletrólitos e células com eletrodos separados por membrana. No stack, as células podem ser combinadas eletricamente; o inventário químico armazenado e a área de reação podem ser dimensionados com maior independência [S-EST-04].

**Proposta para investigação, não solução selecionada:** alojar um inventário em cada conjunto pelve/membro, mantendo o stack numa região protegida próxima à pelve. O arranjo preserva parte da intuição original de distribuir os dois lados químicos pelo corpo. Os líquidos precisam chegar ao stack; não basta fazer de cada reservatório um terminal.

A comparação futura deve contabilizar reservatórios, eletrólitos, bombas eletroquímicas, tubulações, membrana, stack e gerenciamento térmico. A bomba do eletrólito de reação e a bomba do fluido térmico têm funções distintas. Usar uma mesma bomba ou o mesmo fluido para ambas seria uma nova hipótese de materiais e compatibilidade, não uma economia já obtida.

A documentação consultada trata predominantemente de aplicações estacionárias. A opção de fluxo não foi qualificada aqui para locomoção, troca rápida, geometria de membro ou clima antártico. Retirar um tanque de reagente também pode interromper a reação: a bateria pélvica independente continua útil como fonte de continuidade, se essa alternativa for investigada.

## 6. O que realmente amplia capacidade

Um ganho pode vir de aproveitar geometria ociosa, eliminar duplicação de invólucros, transformar parte da estrutura em material ativo ou liberar volume no torso. Separar fisicamente os polos, por si só, não cria inventário eletroquímico adicional.

Uma comparação honesta mantém equivalentes a função mecânica, a potência e a energia utilizável. Para três baterias completas:

\[
E_{\mathrm{utilizavel}}\approx\sum_i m_i\,e_i\,f_i\,\eta_i,
\]

com \(e_i\) medido na mesma base de massa de \(m_i\), \(f_i\) representando a fração utilizável no estado térmico, de carga, saúde e potência especificado, e \(\eta_i\) a eficiência da interface elétrica. A expressão é um balanço de projeto, não uma simulação. Se \(e_i\) já inclui alguma dessas reduções, elas não devem ser aplicadas novamente.

Para materiais estruturais, é necessário comparar a massa da estrutura convencional mais a bateria convencional com a massa da solução multifuncional **mais todos os auxiliares**. Um material com menor Wh/kg pode beneficiar o conjunto se substituir massa que antes só suportava carga; também pode perder a comparação caso a peça exija muito reforço adicional. O resultado depende da peça e do cenário de operação.

## 7. Bombas internas e intercambialidade

O módulo de membro pode incluir circuito térmico, bomba, sensores e controle local dimensionados para sua própria capacidade. Isso ajuda a tornar explícito o contrato de cada unidade: tensão/potência, energia disponível, limites térmicos, interface mecânica e troca de calor com a pelve. Variantes mais largas ou pesadas deixam de ser apenas uma alteração cosmética: mudam massa, inércia, área de troca e distribuição de temperatura.

O fluido térmico deve permanecer separado da química da bateria, salvo escolha expressa de uma arquitetura que tenha sido validada para outra organização. Uma bomba transporta calor e consome potência; a fonte e o destino desse calor ainda precisam ser definidos. A reserva pélvica precisa incluir os auxiliares indispensáveis durante a troca, além da computação e do controle.

## 8. Alcance da leitura e limites

- **S-EST-01:** obtido PDF integral do repositório Chalmers. Lidos resumo, contexto, resultados eletroquímicos, mecânicos e de energia pertinentes, seção de multifuncionalidade, conclusão e métodos. Conferidas as definições de massa e os tamanhos. Não obtido o arquivo suplementar; não apresentados novos valores de gráficos suplementares como verificados.
- **S-EST-02:** lidas as seções de impedância/condutividade, descrição da matriz e método de medição no artigo integral hospedado no PMC. A nota usa apenas a condutividade medida e suas condições; não converte desempenho de meia célula em desempenho de bateria completa.
- **S-EST-03:** lida ficha pública de duas páginas do fabricante, versão 2026-01. Extraídos apenas espessura e porosidade típicas.
- **S-EST-04:** lidas descrições institucionais do PNNL sobre sua arquitetura e tecnologia de fluxo. Não lidos nem utilizados dados experimentais completos de um stack específico.
- **S-EST-05:** lida explicação institucional do Argonne sobre os componentes e percursos da célula.

Não foi realizado nesta nota ensaio de bateria, modelo eletroquímico distribuído, cálculo de autonomia de membro, simulação térmica adicional ou validação mecânica. Os PDFs externos integrais permanecem em cache de pesquisa separado do pacote R006. As decisões propostas são identificadas como propostas; as medições pertencem às fontes citadas.

## Fontes primárias e institucionais

1. **S-EST-01.** Chaudhary, R.; Xu, J.; Xia, Z.; Asp, L. E. *Unveiling the Multifunctional Carbon Fiber Structural Battery*. Advanced Materials 36(48), 2409725, 2024. [DOI](https://doi.org/10.1002/adma.202409725) · [Artigo integral no repositório dos autores](https://research.chalmers.se/publication/542818/file/542818_Fulltext.pdf).
2. **S-EST-02.** Chaudhary, R.; Chetry, A.; Xu, J.; Xia, Z.; Asp, L. E. *Structural Positive Electrodes Engineered for Multifunctionality*. Advanced Science 11(33), 2404012, 2024. [DOI](https://doi.org/10.1002/advs.202404012) · [Artigo integral](https://pmc.ncbi.nlm.nih.gov/articles/PMC11434205/).
3. **S-EST-03.** Celgard. *Celgard 2325 Commercial Product Data Sheet*, versão 2026-01. [Ficha do fabricante](https://www.celgard.com/storage/components/2325_com_data_2026-01.pdf).
4. **S-EST-04.** Pacific Northwest National Laboratory. [Vanadium Redox Flow Battery](https://www.pnnl.gov/projects/esgc-cost-performance/vanadium-redox-flow-battery) e [All-Vanadium Pure Sulfate Redox Flow Battery Electrolytes and Cell Stack Designs](https://www.pnnl.gov/available-technologies/all-vanadium-pure-sulfate-redox-flow-battery-electrolytes-and-cell-stack).
5. **S-EST-05.** Argonne National Laboratory. [Science 101: Batteries](https://www.anl.gov/science-101/batteries).
