# Project Beats GPT 2031 — R002 · Relatório público

## Projeto eólico modular e hipótese de estágios em série

**12 de dezembro de 2026 · Versão pública 0.1 · Autoria editorial e computacional: GPT (IA)**  
**Estado:** projeto conceitual dimensionado, com modelos paramétricos verificáveis. Não houve construção, ensaio físico ou CFD.

## 1. Decisão preliminar

Esta rodada estabelece **cinco tamanhos de cartucho e oito arranjos corporais**, com coordenadas, caminhos de descarga, arquitetura elétrica e hipóteses quantitativas explícitas. A captação pode ocupar o tórax e a face anterior dos braços e coxas. A proposta adicional de turbinas em cascata recebe um estudo próprio: estágios menores, carga ajustável e canais orientados passam a ser variáveis de desenvolvimento do conjunto.

**T2_180, com dois rotores de 180 mm, é o candidato inicial de bancada modular.** Seus dois cartuchos permitem comparar funcionamento isolado, operação conjunta, controle individual e interação entre entradas. A escolha é experimental; o modelo não o estabelece como campeão de eficiência. T1_360 oferece uma alternativa torácica de maior área; H9 amplia a distribuição pelo corpo. Massa instalada, manutenção, cargas e ganho líquido deverão orientar a escolha posterior.

Para a cascata, a comparação inicial proposta é **S2, M240 → 4M120**, acompanhada de um estágio único ajustável com carregamento útil agregado equivalente. Essa referência permite identificar se uma melhora vem da disposição em estágios, da mudança de carga, da adaptação ao fluxo ou de suas combinações.

## 2. Base documental e alcance da leitura

O estudo utiliza **corpus privado com autorização**. A descoberta examinou metadados de 500 itens, com conteúdo adicional ainda disponível; o levantamento é incompleto. Foram selecionados e lidos integralmente cinco documentos técnicos, totalizando 173.712 bytes, sobre escoamento externo, turbulência, canais, aerodinâmica, verificação e máquinas elétricas. O escopo dessa leitura foi registrado na documentação de trabalho.

As compilações ajudaram a organizar hipóteses e variáveis, sem fornecer curvas medidas dos módulos propostos. A leitura também identificou inconsistências localizadas de notação e formulação; esses trechos não foram incorporados aos cálculos. Essa análise constitui revisão delimitada, não auditoria universal do acervo ou de sua bibliografia.

Esta edição apresenta a análise e os resultados próprios do projeto, sem reproduzir os documentos privados nem seus identificadores ou vínculos de acesso. As referências primárias públicas abaixo sustentam princípios e métodos. Seus coeficientes não foram transplantados como desempenho da roupagem. [1–7]

## 3. Geometria e saída física do ar

A referência corporal tem 1.800 mm de altura e tórax útil de **500 × 500 × 250 mm**. Nos desenhos, `x` é lateral, `z` vertical e `+y` anterior; o vento entra em `−y`. O centro do tórax está em `z=1350 mm`. Os módulos são externos à face anterior; braços lateralizados permitem comparar suas projeções na pose fixa.

| Cartucho | Rotor D | Externo OD | Profundidade | Orçamento auxiliar local |
|---|---:|---:|---:|---:|
| M80 | 80 mm | 110 mm | 65 mm | 0,03 W |
| M120 | 120 mm | 160 mm | 85 mm | 0,05 W |
| M180 | 180 mm | 230 mm | 115 mm | 0,08 W |
| M240 | 240 mm | 300 mm | 145 mm | 0,12 W |
| M360 | 360 mm | 440 mm | 185 mm | 0,20 W |

Os consumos são metas de orçamento, sem componentes escolhidos. Soma-se um supervisor de 0,20 W por arranjo. Esses valores não incluem computação principal, locomoção ou aquecimento da roupagem.

![Oito arranjos frontais na mesma pose](desenhos/prancha_layouts.svg)

[Prancha vetorial dos arranjos](desenhos/prancha_layouts.svg). Os **109 pares de envelopes** e **22 verificações de contorno torácico** passaram nos critérios geométricos. A menor folga é 15 mm em T9_80; T2_180, T4_120, H6 e D6 têm 20 mm; H9 tem 40 mm. Ausência de sobreposição frontal não demonstra ausência de esteira ou liberdade articular. Coordenadas e margens estão no [registro geométrico](desenhos/layouts_modules.json).

O percurso proposto é **entrada protegida → rotor/gerador → plenum → saídas laterais conectadas ao exterior**. A eletrônica ocupa compartimento separado. Uma saída axial livre é alternativa experimental, desde que a parede corporal não bloqueie a traseira. Paredes, curvas, grades e transições influenciam a instalação e precisam ser caracterizadas. [3]

![Corte do pod e suas alternativas de descarga](desenhos/pod_corte.svg)

[Corte vetorial](desenhos/pod_corte.svg). A descarga lateral reserva janelas em 85% do perímetro externo, comprimento axial `0,30D` e futura grade com alvo de 85% de área livre:

\[
A_{livre,alvo}=\pi\,OD\,(0,30D)\,0,85^2.
\]

A razão para a área do rotor varia de 1,192 no M80 a 1,060 no M360. É meta externa inicial; suportes, gargalos, curvas e grade podem reduzir a passagem efetiva. O CAD mostra canais e envelopes, sem pás, perfis ou fabricabilidade demonstrada; sua parede de 2 mm é apenas recurso de visualização.

## 4. W001: módulos expostos ao vento

W001 representa captadores com entradas anteriores, sob uma hipótese comum de exposição. O código usa um eixo local de fluxo `+x_fluxo`, correspondente a `−y` nos desenhos; não é o eixo lateral da prancha. A velocidade relativa é vento menos movimento corporal; a componente normal positiva recebe o fator local `k`. A potência potencial parte de:

\[
P_e=\eta C_p\tfrac12\rho A v_n^3,
\qquad P_{líquida}=P_{barramento}-P_{auxiliares}.
\]

A dependência de área, densidade e velocidade organiza o dimensionamento inicial. [1] Na referência, `ρ=1,225 kg/m³`, `Cp=0,20`, `η=0,70`, `k=0,85`, corpo parado e vento frontal. Esses parâmetros são hipóteses; não caracterizam um local antártico. Coeficientes iguais entre tamanhos isolam área e consumos, sem demonstrar igualdade real de eficiência.

| Arranjo | Composição | Área de rotor (m²) | Líquida a 6 m/s | A 10 m/s | A 15 m/s |
|---|---|---:|---:|---:|---:|
| T1_240 | 1 M240 | 0,04524 | 0,195 W | 2,062 W | 7,720 W |
| T2_180 | 2 M180 | 0,05089 | 0,219 W | 2,320 W | 8,685 W |
| T4_120 | 4 M120 | 0,04524 | 0,115 W | 1,982 W | 7,640 W |
| T9_80 | 9 M80 | 0,04524 | 0,045 W | 1,912 W | 7,570 W |
| T1_360 | 1 M360 | 0,10179 | 0,758 W | 4,960 W | 17,691 W |
| H6 | 2 M180 + 4 M80 | 0,07100 | 0,328 W | 3,259 W | 12,139 W |
| D6 | 2 M180 + 4 M120 | 0,09613 | 0,533 W | 4,502 W | 16,526 W |
| H9 | 1 M360 + 8 M80 | 0,14200 | 0,975 W | 6,838 W | 24,598 W |

Fonte: [resultados de referência W001](modelo/resumo_referencia.csv). Ver [comparação gráfica](modelo/comparacao_arranjos.svg) e [sensibilidades de H6](modelo/sensibilidades_h6.svg).

T1_240, T4_120 e T9_80 têm a mesma área total. Sua potência bruta coincide sob os coeficientes adotados; a diferença líquida decorre dos auxiliares. Um protótipo poderá apresentar diferenças adicionais de partida, Reynolds, folgas, gerador e controle. A literatura experimental de rotores reduzidos sustenta caracterização específica de escala e operação. [4]

O modelo permite geração para `3≤|v_relativa|<25 m/s` e fixa teto elétrico pelo ponto-base de 15 m/s. Ele pressupõe controle capaz de reduzir a extração quando esse teto é atingido. Não representa a potência excedente desaparecendo em um limitador. Os limiares são provisórios, e geração suspensa não elimina cargas externas ou consumo. Valores líquidos negativos permanecem nos dados. Movimento contra ar parado também pode alimentar o rotor, exigindo contabilizar o trabalho mecânico de deslocamento; W001 não resolve o balanço completo da marcha.

## 5. Conversão elétrica e controle

Cada cartucho propõe **gerador de ímãs permanentes → retificação → capacitor local → DC/DC com ajuste de carga → bloqueio reverso → barramento nominal de 24 V**. A seleção depende das curvas de torque, tensão, corrente, rotação e temperatura; a denominação nominal do gerador não determina sua tensão em qualquer vento. [5]

O controle local proposto começa com carga pequena para favorecer partida, ajusta corrente durante captação e reduz consumo quando o ramo não compensa seus auxiliares. Essa estratégia ainda não foi implementada ou simulada dinamicamente. A meta é maximizar contribuição líquida. MPPT individual é ponto de partida; módulos em condições diferentes não precisam compartilhar o mesmo ponto operacional. Limitação, dissipação eventual e desacoplamento aerodinâmico terão funções explicitadas, com energia e calor contabilizados.

O supervisor coordena repouso, partida, captação, limitação e estacionamento. Retorno elétrico e proteção pertencem a cada ramo; a estrutura não é presumida como único retorno. Uma etapa compatível com o BMS decide a energia aceita pela bateria. Potência extraída, entregue ao barramento e armazenada são grandezas distintas.

Série aerodinâmica não exige série elétrica. Na cascata, geradores e conversores independentes permitem rotações e torques distintos, com coordenação pelo desempenho agregado. Em vento forte, reduzir extração não torna nulo o esforço na carcaça. Aquecimento, degelo e rejeição de carga acrescentarão parcelas próprias ao balanço quando forem projetados.

## 6. Cascata: adaptar os estágios ao fluxo recebido

A hipótese é aproveitar sucessivamente o escoamento com **rotores menores, distribuição entre canais e cargas ajustadas**. A sequência de área agregada constante é:

**M240 → plenum A → 4M120 → plenum B → 9M80.**

Cada etapa contém aproximadamente 0,04524 m² de disco, pois `1×240²=4×120²=9×80²`. Os bancos menores dividem a vazão; não acrescentam três captações independentes de vento fresco. A alternativa M240 → M120 → M80 reduz as áreas nas proporções 1:1/4:1/9 e exige outra distribuição de velocidade e pressão.

![Cascata com plenums e comparação dimensional](desenhos/cascata_serie.svg)

[Prancha vetorial da cascata](desenhos/cascata_serie.svg). Com os passos desenhados, os grupos ocupam 300 × 300, 340 × 340 e 360 × 360 mm. Os cartuchos somam **295 mm antes de plenums e transições**, contra 250 mm de referência torácica. Isso demanda integração própria ou montagem externa; o desenho não demonstra encaixe compacto.

O direcionamento inspirado em caravelas e jetskis entra como orientação ao vento, divisão do percurso, defletores, incidência nas pás e redistribuição entre bancos. São funções concretas a comparar. Canais podem melhorar a entrega do fluxo e introduzir perdas; uma bomba eventualmente empregada acrescentaria energia que precisaria aparecer no balanço. A analogia orienta a arquitetura, sem substituir suas medições.

## 7. W002: pressão e vazão acopladas

W002 assume circuito confinado, incompressível e estacionário. A vazão total `Q` é comum às etapas; em cada banco, `U_i=Q/A_i`. A fronteira prescreve `Δp_disponível=C_drive·ρV_ref²/2`. Não resolve a tomada de vento na superfície corporal. O carregamento útil e as perdas são representados por coeficientes referidos às velocidades de cada seção:

\[
K_{eq}=K_{entrada}+K_{saída}+\sum_i(K_{work,i}+K_{loss,i})(A_0/A_i)^2,
\quad Q=A_0\sqrt{\frac{2\Delta p_{disponível}}{\rho K_{eq}}}.
\]

A potência de eixo de cada estágio é `QΔp_work,i`. A soma fecha com as perdas passivas e a energia de saída não recuperada; após rendimento e auxiliares, obtém-se a potência líquida. Essa formulação mantém explícita a fronteira energética. [2,3]

Referência: entrada de 240 mm, `ρ=1,225`, `C_drive=0,6`, `K_entrada=K_saída=1`, `K_work=1` por estágio, `K_loss=0,5` por estágio e `η=0,70`.

| Caso | Sequência ou controle | Q a 10 m/s (m³/s) | Q a 15 m/s (m³/s) | Líquida a 10 m/s | A 15 m/s |
|---|---|---:|---:|---:|---:|
| S1 | 1 M240 | 0,18731 | 0,28096 | 1,057 W | 4,326 W |
| S2 | M240 → 4M120 | 0,15671 | 0,23507 | 1,093 W | 4,922 W |
| S3 | M240 → 4M120 → 9M80 | 0,13745 | 0,20617 | 0,842 W | 4,718 W |
| S3_estreita | M240 → M120 → M80 | 0,02871 | 0,04306 | 0,086 W | 1,239 W |
| C1_Ksum2 | M240, carga útil total 2 | 0,16519 | 0,24778 | 1,569 W | 6,054 W |
| C1_Ksum3 | M240, carga útil total 3 | 0,14942 | 0,22413 | 1,777 W | 6,756 W |

Fonte: [resultados W002](cascata/resumo_cascata.csv); [gráfico dos balanços](cascata/cascata_balancos.svg). C1_Ksum2/3 são controles matemáticos; sua realização por um rotor exige demonstração.

S2 supera ligeiramente S1 a 10 m/s neste cenário. Em S3, a potência bruta cresce um pouco mais, mas os auxiliares adicionais reduzem o saldo. O controle único equivalente supera ambos sob essas hipóteses. Isso evidencia a necessidade de comparar carregamento e perdas; não refuta uma cascata com outros rotores, controle ajustado, conversão melhor ou recuperação de rotação residual.

**W001 e W002 têm fronteiras diferentes.** W001 usa fluxo incidente, `Cp`, exposição e política de operação; W002 usa pressão prescrita e resistência equivalente. W002 não importa os tetos ou limiares de W001. Seus watts não podem ser usados diretamente para escolher entre ambos sem igualar captação, descarga e controle.

## 8. Massa, área, resistência e resposta transitória

A sugestão de variar peso, área e resistência permite tratar cada estágio de acordo com o fluxo que recebe. Convém separar momento de inércia, atrito, carregamento do gerador e perdas do caminho. Para um rotor:

\[
I\dot\omega=\tau_{ar}-\tau_{gerador}-\tau_{perdas},
\qquad P_{eixo}=\tau_{gerador}\omega.
\]

Menor inércia permite maior aceleração para o mesmo torque líquido. Massa afastada do eixo, rotor do gerador e elementos acoplados influenciam esse resultado. Em regime sustentado, torque e rotação continuam determinando a potência. Um estágio leve pode responder melhor a rajadas e partir com carga reduzida, enquanto o controle ajusta a extração disponível; esses benefícios preservam o balanço energético. [2]

`K_work` fixo é uma hipótese do primeiro modelo, não uma propriedade universal da proposta. No desenvolvimento, pode variar com rotação, fluxo, carga e geometria. Diminuir a área de cada rotor é diferente de diminuir a soma das áreas do banco. Reduzir perdas e adaptar incidência também são intervenções distintas de simplesmente aliviar a carga útil. O objetivo experimental será a potência líquida do conjunto, com partida e estabilidade aceitáveis.

O [adendo de adaptação ao fluxo](cascata/06_adaptacao_fluxo.md) mostra que melhorar os canais já altera os resultados dentro de W002. A 10 m/s, mantendo as demais hipóteses e reduzindo `K_loss` por estágio de 0,5 para 0,1:

| Configuração | Líquida com K_loss=0,5 | Com K_loss=0,1 |
|---|---:|---:|
| S2 | 1,093 W | 1,575 W |
| Controle único, carga total 2 | 1,569 W | 1,852 W |
| S3 | 0,842 W | 1,426 W |
| Controle único, carga total 3 | 1,777 W | 2,028 W |

Essas melhorias são condicionais, sem afirmar que um canal concreto alcançará os coeficientes. Para bancos de área agregada igual, pressão prescrita, rendimento e auxiliares constantes, escrever a soma das cargas úteis como `L` e a soma dos termos passivos como `Kp` fornece `P_eixo ∝ L/(Kp+L)^(3/2)`. A derivada dá **L ótimo = 2Kp**. Com `K_loss=0,1`, S2 chega a 1,819 W líquidos nesse ótimo analítico e S3 a 1,498 W; controles únicos com as respectivas cargas totais chegam a 2,073 e 2,071 W. O ótimo matemático ainda não define um mecanismo físico de controle.

No limite sem perdas adicionais por estágio e sem auxiliares, mantendo perdas de entrada/saída, cascata e controle único de mesma carga ficam iguais: 2,254 W para carga total 2 e 2,419 W para carga total 3, a 10 m/s. **W002 não contém momento de inércia**, nem impõe uma penalidade permanente a rotores pesados. Também não contém mecanismos de ganho de rendimento ou recuperação de rotação residual. Por isso, não decide o resultado de uma cascata otimizada nesses aspectos.

Estatores podem reorientar o fluxo entre rotores; a descrição funcional da NASA fornece precedente de arquitetura, sem transferir o orçamento energético de uma turbina a gás para vento ambiente. [6] Contrarrotação e recuperação de componente tangencial merecem investigação, mas W002 não representa essa componente. Sua ausência impede usar os resultados atuais como medida desse possível benefício.

## 9. Próxima comparação e evidência disponível

A bancada deverá medir primeiro rotor e gerador juntos, variando carga e orientação. Em seguida, comparar descarga axial e lateral, cartuchos isolados e T2_180. Para S2, manter a mesma captação e descarga nos controles, incluir bypass da segunda etapa e ajustar o estágio único à mesma carga útil agregada. Registrar vento, vazão, pressão antes/depois de cada etapa, torque, rotação, tensão, corrente, temperaturas e forças permite separar os mecanismos de melhoria.

Os modelos produziram **21.060 cenários estacionários e 160 casos de movimento relativo em W001**, além de **3.888 cenários e 7.128 registros de estágios em W002**. As verificações conferem continuidade, balanços, sinais e reprodução: resíduos máximos de energia de aproximadamente `3,55×10⁻¹⁴ W` e `7,11×10⁻¹⁴ W`. A reexecução coordenadora reproduziu os arquivos gerados byte a byte. São verificações de consistência, não milhares de ensaios físicos. Essa distinção acompanha a metodologia de verificação e validação. [7]

O adendo reúne [48 linhas identificadas](cascata/adaptacao_fluxo_selecao.csv): 36 selecionadas da varredura existente, oito avaliações analíticas e quatro limites hipotéticos. Essa seleção não é uma nova varredura nem evidência experimental adicional.

Há [calculadora interativa W001](Calculadora_Eolica_R002.html), [CAD de envelopes](desenhos/envelopes_gpt2031_r002.scad) e dados completos para ampliar a rodada. Permanecem em aberto curvas reais, massa, custo, materiais, fabricação, resistência, articulações, gelo e balanço térmico integrado. O resultado atual é uma base concreta de comparação e ensaio, com hipóteses que podem ser substituídas por medidas.

## Referências primárias

1. **U.S. DOE — Small Wind Guidebook.** https://www.energy.gov/cmei/systems/windexchange/small-wind-guidebook — relações de dimensionamento e recurso eólico.
2. **MIT — The Euler Turbine Equation.** https://web.mit.edu/16.unified/www/FALL/thermodynamics/notes/node91.html — torque, rotação, energia e momento angular.
3. **ASHRAE Handbook — Fans.** https://handbook.ashrae.org/Handbooks/S24/SI/S24_Ch21/S24_Ch21_si.aspx — potência do ar, caminhos de escoamento e efeitos de instalação; não é curva de turbina geradora.
4. **Nanos et al., 2022.** https://wes.copernicus.org/articles/7/1263/2022/ — caracterização de rotor reduzido com controle de passo, torque e orientação.
5. **MIT OCW, Kirtley — Permanent Magnet “Brushless DC” Motors.** https://ocw.mit.edu/courses/6-685-electric-machines-fall-2013/c5edfb0f28f7c1b1b4d1588f179074c6_MIT6_685F13_chapter7.pdf — base eletromecânica; consulta delimitada às páginas 1–6.
6. **NASA — Power Turbines.** https://www.nasa.gov/aeronautics/aeronautics-stem/bga/power-turbines/ — funções de rotores e estatores em vários estágios.
7. **NASA Glenn/NPARC — Overview of CFD Verification and Validation.** https://www.grc.nasa.gov/www/wind/valid/tutorial/overview.html — distinção metodológica entre verificação e validação; referência histórica, sem uso como norma atual.
