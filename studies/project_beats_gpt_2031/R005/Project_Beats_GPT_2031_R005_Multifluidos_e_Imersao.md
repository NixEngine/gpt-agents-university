# Project Beats GPT 2031

## R005 - Fluidos especializados, imersão e regulação térmica

Bancada GPT.2031 - 12/12/2026. Estudo conceitual com cálculos reproduzíveis W007-W010. Esta rodada amplia R003/R004 e preserva os registros anteriores.

## 1. Resultado e decisão de projeto

A proposta de usar líquidos diferentes para funções diferentes é tecnicamente coerente e merece entrar na arquitetura de referência. O arranjo inicial é um **circuito A de imersão dielétrica, curto e protegido, ligado por trocador a um circuito B de distribuição térmica**. Cada circuito conserva sua composição e sua circulação; o trocador permite compartilhar calor.

A inspiração venosa/arterial entra como especialização e coordenação de funções. Na implementação proposta, cada líquido tem sua própria ida e retorno. É possível ajustar separadamente compatibilidade elétrica, viscosidade, capacidade térmica e resistência ao frio, sem exigir que uma única formulação seja a melhor em todas essas propriedades.

Os cálculos desta rodada mostram uma troca concreta: uma solução de água e propilenoglicol transporta os mesmos 100 W com menos vazão; em baixa temperatura, sua viscosidade pode tornar a circulação mais custosa que a de um silicone formulado para frio. A simulação dinâmica também encontrou duas limitações operacionais: um banho aquecido pode coexistir com bateria ainda fria, e uma redução tardia de carga pode ser insuficiente após perda do radiador. Duas variantes melhoraram esses resultados sob as hipóteses declaradas, com custos e limitações preservados.

**Decisão atual:** comparar duas substâncias como referência e acrescentar uma terceira apenas quando o balanço de massa, consumo e controle demonstrar benefício. Os produtos citados abaixo são referências de propriedades para cálculo; nenhum foi aprovado para montagem da roupagem.

## 2. O que foi lido e de onde vieram os parâmetros

A leitura dirigida no `_databank` e PowerBI incluiu seis textos integrais, contando três releituras de materiais preservados na R003, e seções completas de um documento de 60 páginas sobre infraestrutura de TPUs. Quatro novos originais foram preservados integralmente, totalizando 1.285.285 bytes. Os sete hashes dos documentos novos e reutilizados foram conferidos com os metadados atuais do Drive. O caderno privado registra arquivos, páginas, seções, consultas e limitações. A descoberta não foi um inventário completo das pastas.

O material sobre TPUs conduziu a uma confirmação primária: o Google descreve unidades de distribuição de refrigerante que separam o circuito do rack do circuito da instalação, usando bombas e trocadores [S1]. A NASA documenta outra arquitetura pertinente, com água nos circuitos internos e amônia nos externos, ligados por interfaces térmicas [S2]. Esses exemplos sustentam a separação de funções; sua escala e seu ambiente não validam a roupagem.

Uma discrepância do corpus foi registrada: a fonte original Google distingue capacidade de transportar calor por volume de condutividade térmica, enquanto a síntese privada confundia as duas. Nenhuma dessas razões genéricas entrou nos cálculos. **Todos os parâmetros comerciais utilizados em W007/W010 vieram de tabelas primárias com composição, temperatura e unidade explícitas.**

As fichas e os guias públicos abrangeram Dow, FUCHS, Shell e Castrol. As versões foram mantidas separadas. Valores de densidade a 15°C não foram combinados silenciosamente com viscosidade ou calor específico a 40°C. Os pontos completos estão nos JSON/CSV, e as lacunas também permanecem registradas.

## 3. Arquitetura proposta

| Domínio | Função principal | Escolha para o estudo |
|---|---|---|
| A: eletrônica | Capturar calor junto dos componentes e manter uma interface dielétrica compatível | Banho monofásico em cassete selado; fluido específico de imersão |
| B: distribuição | Levar calor aos destinos e rejeitar o excedente; suportar os trechos frios | Fluido de baixa viscosidade no frio, circulação e compensação próprias |
| Ramais de B | Bateria, superfície/dreno e colmeia | Aberturas independentes, conforme temperatura útil, demanda e limites |
| C: alternativa | Transporte com maior capacidade térmica em zona protegida | Água/glicol em placas frias, por outro trocador; comparação futura |
| Atuação hidráulica | Produzir força e movimento, se adotada no powertrain | Domínio próprio de pressão, lubrificação e limpeza; recuperação de calor por interface |

![Arquitetura de referência: dois fluidos independentes, trocador e distribuição por ramais](figuras/arquitetura_dois_fluidos.svg)

O cassete A pode reunir placas eletrônicas, distribuidor e coletor internos, circulação assistida quando necessária, trocador, sensores e compensador de volume. B atende passagens térmicas junto das baterias, superfícies de degelo e radiador. A água que surge do derretimento continua fora desses circuitos fechados. A colmeia mantém um caminho de ar separado das turbinas, conforme a referência R003.

Os ramais em paralelo permitem aquecer uma região enquanto outra rejeita calor. O retorno frio do radiador precisa ser considerado no controle do tronco e dos destinos; bypass, mistura e isolamento são alternativas a dimensionar. Uma válvula antirretorno controla direção hidráulica. A passagem de calor por condução e pela parede exige análise própria.

A regulação mantém os três níveis propostos em R004: respostas físicas locais, controle regional e coordenação de recursos. W009 implementa somente uma política proporcional ilustrativa com estados térmicos ideais. Não implementa autorização por dados frescos, comunicação distribuída ou toda a máquina de estados W003/R004.

## 4. Comparação de fluidos com estados definidos

Para B, a brochura SYLTHERM XLT fornece uma curva tabulada de propriedades em frio intenso. Para A, a brochura US FUCHS fornece um conjunto coincidente a 50°C. A ficha DOWFROST permite comparar a mistura aquosa em pontos definidos [S3-S5].

| Referência | T (°C) | Densidade (kg/m³) | cp (J/kg K) | Viscosidade (mPa s) |
|---|---:|---:|---:|---:|
| DOWFROST, PG 50% vol. | -20 | 1061,71 | 3378 | 73,0193 |
| DOWFROST, PG 50% vol. | 40 | 1032,17 | 3609 | 3,1103 |
| SYLTHERM XLT | -60 | 937,4 | 1604 | 9,4 |
| SYLTHERM XLT | -20 | 896,4 | 1688 | 3,1 |
| SYLTHERM XLT | 40 | 834,7 | 1814 | 1,0 |
| RENOLIN FECC 5 SYNTH, US | 50 | 775 | 2080 | 3,1 |

São propriedades típicas dos documentos. PG 50% significa concentração de propilenoglicol por volume da solução, não exatamente 50% do produto comercial formulado. A tabela XLT é de líquido saturado; não foi feita correção de pressão. O conjunto FECC a 50°C sustenta um cálculo pontual, sem extrapolação para partida polar. Ponto de fluidez e temperatura mínima de bombeamento não foram tratados como equivalentes.

Em condutividade térmica, por exemplo, PG50 a 40°C tem 0,3716 W/(m K) e XLT a 40°C, 0,1064 W/(m K). Isso influencia filmes e trocadores, mas não basta para prever seu desempenho: geometria, vazão, viscosidade e regime também importam. A menor viscosidade de XLT tampouco prova aptidão para contato direto com eletrônica. A documentação do XLT o caracteriza como fluido de transporte térmico e apresenta ponto de fulgor fechado de 47°C; essa combinação exige avaliação do circuito e de suas interfaces antes de qualquer escolha de hardware [S4].

## 5. W007: vazão e custo de circulação

O primeiro cálculo é local e usa propriedades constantes no ponto tabulado:

\[
\dot{V}=\frac{\dot{Q}}{\rho c_p\Delta T}
\]

Para um tubo circular com escoamento laminar desenvolvido:

\[
\Delta p=\frac{128\mu L\dot{V}}{\pi D^4}
\]

\[
P_{\mathrm{bomba}}=\frac{\Delta p\dot{V}}{\eta}
\]

Foram calculados **36 casos**: 12 pontos de propriedades e três diâmetros internos, 4, 6 e 8 mm. As hipóteses comuns são transporte de 100 W com aumento de 5 K, comprimento reto de 2 m e eficiência de bomba de 30%. A tabela seguinte usa 8 mm para manter todos estes exemplos dentro do critério de Reynolds adotado.

| Fluido e temperatura | Vazão (L/min) | Queda de pressão (Pa) | Contribuição elétrica do tubo (W) |
|---|---:|---:|---:|
| PG50, -20°C | 0,335 | 8101 | 0,151 |
| XLT, -20°C | 0,793 | 815 | 0,0359 |
| PG50, 40°C | 0,322 | 332 | 0,00595 |
| XLT, 40°C | 0,793 | 263 | 0,0116 |
| XLT, -60°C | 0,798 | 2487 | 0,110 |
| FECC 5 SYNTH, 50°C | 0,744 | 765 | 0,0316 |

**O ordenamento muda.** Neste termo idealizado de bombeamento, PG50 a -20°C exige aproximadamente 4,19 vezes a potência de XLT na mesma temperatura. A 40°C, PG50 exige aproximadamente metade, pois sua maior capacidade térmica volumétrica reduz a vazão necessária. Não há um vencedor universal nesse recorte.

![Vazão e contribuição idealizada do tubo ao bombeamento, usando propriedades coincidentes](figuras/hidraulica_w007.svg)

Os valores pequenos da tabela não representam o consumo total de uma bomba real. Estão excluídos trocador, válvulas, entrada, filtros, conexões, deformação do duto e consumo eletrônico de repouso. O arquivo registra uma estimativa do comprimento de entrada; para XLT a 40°C e 8 mm, ela representa cerca de 35% dos 2 m. A hipótese de perfil desenvolvido precisa, portanto, de tratamento geométrico posterior.

O ponto XLT a 40°C em 6 mm resultou em Reynolds aproximado de 2340. Sua pressão e potência por Poiseuille ficaram em branco, com marca de domínio excedido. O caso permanece no CSV. Não foi convertido artificialmente em resultado válido nem eliminado da série. A relação hidráulica e seu domínio estão apoiados no material didático oficial do MIT [S8].

## 6. W008: o trocador entre os líquidos

Foi usado o método de efetividade e número de unidades de transferência, com contracorrente, coeficientes constantes e sem perda ambiental [S7]:

\[
\dot{Q}=\varepsilon C_{\min}(T_{A,\mathrm{in}}-T_{B,\mathrm{in}})
\]

\[
C=\dot{m}c_p,\qquad NTU=\frac{UA}{C_{\min}}
\]

As taxas de capacidade de 10 e 20 W/K são hipóteses de dimensionamento, não vazões de um equipamento adquirido. Foram avaliados 15 casos, combinando entrada da fonte de 8, 20 ou 35°C, destino a 10°C e UA de 2, 5, 10, 20 ou 40 W/K.

Para fonte a 35°C e destino a 10°C:

| UA (W/K) | Efetividade | Transferência calculada (W) |
|---:|---:|---:|
| 2 | 0,174 | 43,45 |
| 5 | 0,362 | 90,57 |
| 10 | 0,565 | 141,18 |
| 20 | 0,775 | 193,65 |
| 40 | 0,927 | 231,86 |

Aumentar a capacidade do trocador eleva o calor transferido com retornos decrescentes nesse exemplo. Os 141,18 W calculados para UA=10 dependem de manter as condições de entrada: não autorizam retirar permanentemente essa potência de uma fonte que gera apenas 100 W. Na rede transiente, a temperatura de cada reservatório se altera conforme seu balanço.

Se a origem está a 8°C e o destino a 10°C, conectá-los produz transferência no sentido oposto ao aquecimento pretendido. A rota de aquecimento bloqueou esse pedido nos cinco casos de UA, com zero watt de aquecimento passivo permitido. Selecionar outro líquido pode melhorar a condução ou o transporte; para inverter o sentido térmico seria necessário outro mecanismo com seu próprio gasto energético.

## 7. W009: oito cenários dinâmicos

A rede tem quatro nós de temperatura uniforme: banho de imersão, transporte, bateria e superfície/dreno. As capacidades térmicas são, respectivamente, **6000, 2400, 10000 e 1200 J/K**, incluindo massas de fluido e sólidos hipotéticas. As perdas pela envoltória são 0,20, 0,10, 0,15 e 0,30 W/K. O ambiente fica a -40°C. O trocador A/B tem UA=10 W/K e taxas de capacidade de 10/20 W/K. A rejeição variável tem condutância máxima prescrita de 3 W/K.

Essa rede é independente da comparação pontual de produtos em W007. Não foi atribuída a um fluido comercial uma curva inventada até -40°C. A simulação pressupõe circulação viável e não resolve viscosidade, pressão, fase, pontos quentes dos chips ou temperatura interna das células. A colmeia recebe uma condutância assumida; sua capacidade aerotérmica não foi demonstrada por essa escolha.

O balanço por nó é:

\[
C_i\frac{dT_i}{dt}=P_i+\sum_j \dot{Q}_{ji}-\sum_j\dot{Q}_{ij}-\dot{Q}_{i,\mathrm{amb}}
\]

O calor dos motores representa perdas térmicas. Trabalho mecânico exportado não foi recuperado. Bombas e aquecedores são contabilizados como fontes térmicas com potência explicitamente assumida. A energia de baterias e geração eólica necessária para alimentar toda a missão não foi dimensionada nesta rede.

Foram executadas quatro horas em cada cenário, com RK4 a passos de 10 e 5 segundos: **34.576 registros de estado completos**, incluindo resultados desfavoráveis. A tabela apresenta a resolução de 5 s.

| Caso | Banho final (°C) | Bateria final (°C) | Resultado da hipótese |
|---|---:|---:|---|
| S1: carga, 80 W eletrônica + 25 W perdas do motor | 31,21 | 6,71 | Banho estável no intervalo; alvo ilustrativo da bateria não atingido |
| S2: S1 com pedido temporário de superfície/dreno | 31,19 | 6,65 | Superfície seca chegou ao máximo de 2,37°C; sem cálculo de gelo |
| S3: conservação, 20 W eletrônica | 16,00 | 5,84 | O conjunto perde parte da energia térmica inicial |
| S4: partida de todos os nós a -40°C | 22,03 | -16,36 | Aquecedores aquecem o banho; ramal inicial limita a bateria |
| S5: radiador bloqueado em 1 h, sem resposta | 105,91 | 9,62 | Caso de estresse ultrapassa o limiar diagnóstico de 60°C |
| S6: S5 com redução de carga entre 55 e 65°C | 62,41 | 9,33 | Redução tardia ainda ultrapassa o limiar |
| S7: partida com ramal de bateria ampliado | 22,05 | 6,46 | Melhor transferência, ainda abaixo do alvo de 10°C em 4 h |
| S8: S5 com redução antecipada entre 45 e 55°C | 52,71 | 9,16 | Banho fica abaixo de 60°C, com carga reduzida |

![Trajetórias completas selecionadas: partida fria e perda do radiador](figuras/transientes_w009.svg)

### Partida fria: calor disponível precisa chegar ao destino

S4 usa aquecedores proporcionais de até 80 W no banho e 20 W no transporte. O ramal da bateria tem condutância máxima de 0,8 W/K e teto de 20 W. Em S7, esses limites passam a 2,4 W/K e 60 W; a bateria termina 22,82°C mais quente.

O benefício tem custo: os aquecedores entregam **285,46 Wh em S4 e 333,10 Wh em S7**, além de 8 Wh das bombas em cada caso. A diferença de 47,64 Wh acompanha a maior transferência de calor ao restante da rede. Não se trata de elevar a temperatura da bateria sem energia adicional. A política proporcional também admite erro estacionário sob perdas contínuas, pois a potência de aquecimento tende a zero ao se aproximar do alvo. Um alvo nominal não é garantia de temperatura atingida.

### Falha de rejeição: antecipação preserva temperatura à custa de atividade

S5, S6 e S8 compartilham a falha em uma hora. O limiar de 60°C serve apenas para diagnóstico do estudo; não representa limite de um chip ou fluido específico. A comparação mostra que a política 55-65°C foi insuficiente e a faixa 45-55°C manteve margem térmica no cenário simulado.

Em S8 entram **142,39 Wh menos de geração térmica** que no caso sem redução ao longo das quatro horas. Essa diferença combina menor dissipação eletrônica e menores perdas de motor, ambas impostas pela política. Não foi convertida em economia elétrica, autonomia, trabalho mecânico ou desempenho computacional. A atividade foi restringida; sua consequência operacional precisará de um modelo de missão.

### Superfície e drenagem

S2 aquece uma massa seca equivalente por um período prescrito. O cálculo não inclui neve, calor latente, água, escoamento ou recongelamento. A passagem da temperatura acima de 0°C não demonstra um ciclo completo de degelo. A sequência R004 - preparar a saída, liberar material, conduzir água e confirmar desobstrução - continua sendo requisito de um modelo próprio.

## 8. W010: compartimento selado e expansão

Conservar a massa do fluido permite calcular a mudança livre de volume entre dois pontos tabulados:

\[
V_f=V_i\frac{\rho_i}{\rho_f}
\]

Para 1 L de XLT inicialmente a -60°C, aquecer até 40°C corresponde a **1,1230 L**, aumento de cerca de **123 mL**. De 20 para 40°C, o aumento é cerca de 24,7 mL por litro inicial. Para 2 L, os aumentos dobram. Oito casos ficam no CSV W010 [S4].

Essa expansão precisa de espaço dentro do sistema fechado. Um diafragma, fole ou acumulador pode oferecer compensação sem expor o líquido ao ar externo. W010 não calcula pressão, pré-carga de gás, compressibilidade ou resistência do invólucro; o resultado é deslocamento volumétrico, não volume final certificado de um compensador.

Em uma plataforma móvel, o posicionamento também precisa manter sucção, cobertura dos componentes e controle de bolhas durante inclinação e aceleração. Um banho bem misturado em repouso não resolve, sozinho, esse requisito. O cassete e as divisórias internas são propostas para a próxima comparação mecânica.

## 9. Materiais e dutos termorresponsivos

O guia Shell para seus fluidos GTL classifica EPDM e borracha de silicone como inadequados e lista PTFE, FKM e certas nitrilas como aceitáveis na triagem. Ele também ressalva variações de formulação, fornecedor e condição de uso [S6]. Essa matriz não foi aplicada ao XLT ou a outro fabricante.

Uma melhoria possível para os dutos propostos anteriormente é **separar a função de atuar da função de conter o fluido**: o elemento sensível à temperatura pode atuar externamente sobre um revestimento, diafragma ou passagem compatível. A escolha ainda precisa preservar força, curso, vedação e vida em ciclos. Borracha de silicone sólida e fluido silicone são materiais distintos.

Imersão monofásica é a primeira comparação porque permite estudar circulação sem introduzir, simultaneamente, ebulição, condensador e controle de inventário de vapor. A versão bifásica continua possível como variante, mas requer outro balanço de massa, pressão e fase. Também permanecem em aberto a compatibilidade de adesivos e conectores, estabilidade dielétrica com envelhecimento e manutenção do líquido.

## 10. Verificação, limites e próxima bancada

O integrador foi confrontado com a solução analítica de dois corpos isolados trocando calor. O erro final caiu de aproximadamente 6,61 × 10^-7°C a passo de 20 s para 2,35 × 10^-9°C a 5 s. Na rede completa, a maior diferença entre trajetórias a 10 e 5 s foi **0,0001194°C**. O maior resíduo do balanço global ficou em aproximadamente **5,24 × 10^-9 J**. São verificações da implementação e da resolução temporal; não medem a precisão do mundo físico.

O caso sem fontes permaneceu em equilíbrio com o ambiente. Os cinco casos de fonte a 8°C bloquearam aquecimento do destino a 10°C. Os casos hidráulicos fora do domínio foram preservados com resultados inaplicáveis explicitamente vazios. Uma revisão independente examina o balanço, as unidades e os limites em `notas/revisao_independente.md`.

Para a próxima rodada, a bancada prioritária é um pequeno conjunto com dois reservatórios, trocador, um simulador térmico de bateria e superfície/dreno instrumentados. As grandezas necessárias são temperaturas de entrada/saída, vazão, pressão, potência elétrica das bombas e potência térmica injetada. O procedimento deve:

1. Determinar UA e perda de pressão do trocador real em várias vazões.
2. Medir viscosidade ou usar curvas qualificadas na faixa de partida, sem substituir essa informação pelo ponto de fluidez.
3. Comparar o ramal inicial e o ampliado sob o mesmo orçamento energético, além da comparação sob os mesmos limites de potência já feita.
4. Integrar gelo, calor latente e drenagem ao modelo de superfície.
5. Ensaiar os pares exatos de fluido/material e os estados de orientação da roupagem.

O resultado desta rodada é uma arquitetura mais específica e um conjunto de escolhas verificáveis: líquido dielétrico onde existe contato elétrico, líquido adequado ao frio onde o ambiente o exige, trocadores para compartilhar calor e controle local para impedir que a transferência prejudique outro subsistema. A composição final e o dimensionamento físico continuam condicionados aos ensaios.

## Referências públicas e arquivos de apoio

- [S1 - Google Cloud, 29/04/2025: unidades de distribuição e separação de circuitos](https://cloud.google.com/blog/topics/systems/enabling-1-mw-it-racks-and-liquid-cooling-at-ocp-emea-summit).
- [S2 - NASA: Active Thermal Control System Overview, circuitos internos/externos e trocadores](https://www.nasa.gov/wp-content/uploads/2021/02/473486main_iss_atcs_overview.pdf).
- [S3 - Dow: DOWFROST TDS 180-01592-0613, tabelas e composição](https://www.dow.com/content/dam/internal/documents/180/180-01592-05-dowfrost-technical-data-sheet.pdf).
- [S4 - Dow: SYLTHERM XLT, brochura técnica original, tabela 5 SI, página impressa 14](https://cms.chempoint.com/getmedia/27813f61-a6d3-4fa3-89d5-0999af23ce4a/SylthermXLTBrochure.pdf.aspx).
- [S5 - FUCHS: brochura US Single Phase Immersion Cooling Fluids, tabelas páginas 6-7](https://wwwfuchscom-94ba.kxcdn.com/fileadmin/us/product-data/Single-Phase-Immersion-Cooling-Fluids_Brochure_US.pdf).
- [S6 - Shell: Material Compatibility Guide para fluidos de imersão GTL](https://www.shell.in/content/dam/shell/assets/en/business-functions/business-customer/lubricants-for-business/documents/shell-immersion-cooling-fluid-material-compatibility-guide.pdf).
- [S7 - ASHRAE Handbook, capítulo 4, análise de efetividade/NTU e tabela 10](https://handbook.ashrae.org/Handbooks/F25/SI/f25_ch04/f25_ch04_si.aspx).
- [S8 - MIT OpenCourseWare, 2.25 Advanced Fluid Mechanics: Couette and Poiseuille Flows](https://ocw.mit.edu/courses/2-25-advanced-fluid-mechanics-fall-2013/1a114d602956fa0dd328155f9b45f93d_MIT2_25F13_Couet_and_Pois.pdf).

Os arquivos `modelo/configuracao.json`, `modelo/estudo_multifluidos.py`, `modelo/W007_hidraulica_completa.csv`, `modelo/W008_trocador_completo.csv`, `modelo/W009_resumo_todos.csv` e as 16 séries W009 preservam as hipóteses e resultados completos. `modelo_expansao/` contém W010. Os cadernos adicionais detalham arquitetura, fontes e leitura do corpus. As figuras são geradas pelos scripts que as acompanham. As versões de documentos públicos e suas limitações permanecem no catálogo de fontes; seus PDFs integrais são cache de consulta e não integram o pacote entregue.
