# W007–W009 — Fluidos especializados e circuitos acoplados por calor

**Project Beats GPT 2031 · R005 · cálculo original e reproduzível.**

Esta pasta contém três estudos complementares: W007 compara transporte e resistência hidráulica usando pontos publicados de propriedades; W008 calcula o potencial de um trocador entre circuitos; W009 resolve uma rede térmica hipotética no tempo. As três partes não constituem um simulador completo de um equipamento. W009 não extrapola os pontos comerciais de W007 para todo seu intervalo térmico e não usa sua potência de bomba calculada.

## Reproduzir

```sh
python estudo_multifluidos.py
python gerar_figuras.py
```

O primeiro comando usa somente a biblioteca padrão do Python. O segundo usa Matplotlib para figuras. `configuracao.json` é a entrada completa e suficiente para reproduzir os números. `criar_configuracao.py` preserva a etapa de seleção de pontos da pesquisa pública da rodada e só precisa ser executado se essa seleção for reconstruída; depende de `../fontes_publicas/fluidos_fichas.json` e não é exigido para a reprodução normal.

Saídas sem filtros: **36 linhas de W007**, **15 linhas de W008** e **34.576 linhas temporais de W009**. São oito cenários de quatro horas, cada um executado com passos de 10 e 5 segundos. Cada série inclui a condição inicial e todos os passos; não há remoção de resultados desfavoráveis. `W009_resumo_todos.csv` contém os 16 resumos, incluindo ambas as resoluções. `verificacao_numerica.json` registra verificações e limites.

## W007 — Vazão necessária e custo de circular

Para uma potência transportada de 100 W e elevação de temperatura de 5 K:

\[
\dot V=\frac{\dot Q}{\rho c_p\Delta T},\quad
v=\frac{4\dot V}{\pi D^2},\quad
Re=\frac{\rho vD}{\mu}.
\]

Em tubo circular reto, com fluido Newtoniano incompressível e escoamento laminar desenvolvido:

\[
\Delta p=\frac{128\mu L\dot V}{\pi D^4},\quad
P_{hid}=\Delta p\dot V,\quad P_{el}=P_{hid}/\eta.
\]

O comprimento é 2 m, os diâmetros internos são 4/6/8 mm e a eficiência de bomba assumida é 30%. A viscosidade dinâmica usa Pa·s; valores publicados em mPa·s foram divididos por 1.000. Mantêm-se densidade, calor específico e viscosidade no mesmo ponto de temperatura da fonte. Essa aproximação local não integra propriedades ao longo dos 5 K nem resolve um circuito inteiro.

A resistência exclui entradas, conexões, filtros, válvulas, trocadores, mangueiras deformáveis e alterações de rugosidade. A estimativa de comprimento de entrada `0,05 Re D` é publicada para examinar a hipótese de desenvolvimento; não corrige essas perdas. A eficiência é ilustrativa, sem curva de bomba ou consumo elétrico em repouso. O calor da própria bomba não foi somado novamente aos 100 W transportados nesta conta isolada.

Na condição XLT a 40 °C em 8 mm, a estimativa de entrada chega a 0,702 m, ou 35,1% dos 2 m. Portanto, estar no domínio de Reynolds laminar não torna automaticamente desprezível a entrada: a conta de pressão permanece uma referência de tubo já desenvolvido e requer correção ou ensaio para o caminho real.

Quando **Re ≥ 2.300**, o CSV mantém a linha, identifica `fora_do_modelo` e deixa pressão/potências sem valor. Isso ocorre em três casos: XLT a 20 °C em 4 mm e XLT a 40 °C em 4/6 mm. Não foi aplicado Poiseuille nesse domínio. Em equipamento real, transição também depende das perturbações e da geometria.

### Exemplo em tubo de 8 mm

| Fluido e ponto da ficha | Vazão para 100 W e 5 K | Re | Queda no tubo | Potência elétrica estimada |
|---|---:|---:|---:|---:|
| PG 50% vol., −30 °C | 0,338 L/min | 5,52 | 19,34 kPa | 0,363 W |
| PG 50% vol., −20 °C | 0,335 L/min | 12,90 | 8,10 kPa | 0,151 W |
| XLT, −20 °C | 0,793 L/min | 608,30 | 0,815 kPa | 0,0359 W |
| PG 50% vol., 40 °C | 0,322 L/min | 283,57 | 0,332 kPa | 0,00595 W |
| XLT, 40 °C | 0,793 L/min | 1.754,74 | 0,263 kPa | 0,01157 W |
| FECC 5 SYNTH, 50 °C | 0,744 L/min | 493,66 | 0,765 kPa | 0,03165 W |

Na comparação à mesma temperatura, o glicol exige menor volume transportado devido a sua capacidade térmica volumétrica maior. A −20 °C, sua viscosidade torna o custo do tubo maior. A 40 °C, a ordenação da potência se inverte no diâmetro de 8 mm. Isso sustenta a escolha por função e faixa de temperatura, sem estabelecer um fluido universalmente superior. O ponto de imersão a 50 °C não foi comparado como se fosse medido a −20 ou 40 °C.

## W008 — Trocador separa composição e compartilha calor

O cálculo de contracorrente usa taxas de capacidade térmica `C_fonte = m_dot c_p = 10 W/K` e `C_destino = 20 W/K`, ambas hipotéticas. Define-se `Cmin`, `Cmax`, `Cr = Cmin/Cmax` e `NTU = UA/Cmin`:

\[
\varepsilon=\frac{1-e^{-NTU(1-C_r)}}{1-C_re^{-NTU(1-C_r)}},\qquad
\dot Q=\varepsilon C_{min}(T_{fonte,in}-T_{destino,in}).
\]

Para `Cr=1`, usa-se o limite `epsilon=NTU/(1+NTU)`. A configuração supõe trocador monofásico, propriedades constantes, sem perdas para o ambiente, com entradas prescritas. As temperaturas de saída seguem o balanço de cada fluxo.

Com entrada quente a 35 °C e entrada fria a 10 °C:

| UA assumido | Efetividade | Capacidade de transferência com entradas mantidas |
|---:|---:|---:|
| 2 W/K | 0,174 | 43,45 W |
| 5 W/K | 0,362 | 90,57 W |
| 10 W/K | 0,565 | 141,18 W |
| 20 W/K | 0,775 | 193,65 W |
| 40 W/K | 0,927 | 231,86 W |

Esses watts descrevem o potencial de troca nas condições prescritas. Uma fonte que só repõe 80 W não sustenta indefinidamente uma retirada de 141 W; sua temperatura muda. W009 resolve justamente a evolução de temperaturas de reservatórios equivalentes. O parâmetro UA precisa vir da geometria, das películas de fluido, da parede e de ensaios; não foi demonstrado que uma peça específica forneça esses valores.

Os outros dez casos mantêm o destino a 10 °C e colocam a fonte a 8 ou 20 °C. A 8 °C, o potencial assinado é negativo; a rota de aquecimento fica isolada e entrega zero. Aumentar UA não converte essa fonte em aquecimento passivo da bateria mais quente.

## W009 — Rede térmica dinâmica

Quatro temperaturas médias representam banho de imersão, transporte, bateria e superfície/dreno seco. As capacidades são, respectivamente, 6.000/2.400/10.000/1.200 J/K. São hipóteses explícitas de inventário líquido e sólidos equivalentes. Não correspondem a equipamentos escolhidos. O ambiente está a −40 °C.

O banho troca calor com o transporte por `epsilon Cmin` do trocador (UA=10 W/K, taxas 10/20 W/K). A bateria recebe calor do transporte quando há gradiente favorável, com abertura proporcional ao desvio abaixo de 10 °C e teto de 20 W na configuração inicial. A superfície/dreno tem pedido de aquecimento, alvo de 5 °C e teto de 25 W. Ela é uma massa seca: não há neve, água, calor latente ou drenagem calculados.

Cada nó perde calor por sua envoltória: condutâncias 0,2/0,1/0,15/0,3 W/K. O radiador no transporte abre proporcionalmente entre 15 e 25 °C até 3 W/K. Essa condutância é prescrita; não demonstra desempenho da colmeia nem existência de ventilação natural suficiente. O modelo de materiais local ainda não implementa a geometria de dutos termorresponsivos proposta em R003.

No caso de carga, entram 80 W da eletrônica, 25 W de perdas do motor, 2 W de calor da bateria e 2 W de dissipação de bombas: 109 W térmicos. Trabalho mecânico exportado não entra nesse balanço. Uma potência térmica disponível não foi contada duas vezes entre destinos. Para cada nó, a derivada de temperatura é a potência líquida dividida por sua capacidade; todo fluxo interno sai de um nó e entra no outro.

Integração: Runge–Kutta de quarta ordem; os acumuladores de energia usam as mesmas quadraturas dos estados térmicos. Eventos externos são aplicados em fronteiras temporais coincidentes com os passos. Os controles proporcionais saturados dependem do estado a cada estágio da integração.

### Resultados a quatro horas — resolução de 5 segundos

| Cenário | Banho final | Transporte final | Bateria final | Entrada térmica acumulada |
|---|---:|---:|---:|---:|
| S1 — carga | 31,21 °C | 19,48 °C | 6,71 °C | 436,00 Wh |
| S2 — carga + pedido de dreno entre 0,5 e 2 h | 31,19 °C | 19,47 °C | 6,65 °C | 436,00 Wh |
| S3 — conservação, inicialmente quente | 16,00 °C | 14,22 °C | 5,84 °C | 86,00 Wh |
| S4 — partida a −40 °C, ramo bateria ≤20 W | 22,03 °C | 15,69 °C | −16,36 °C | 293,46 Wh |
| S5 — bloqueio de radiador em 1 h, sem resposta | 105,91 °C | 104,08 °C | 9,62 °C | 436,00 Wh |
| S6 — bloqueio, redução de carga entre 55–65 °C | 62,41 °C | 60,99 °C | 9,33 °C | 322,42 Wh |
| S7 — partida, ramo bateria ≤60 W | 22,05 °C | 15,85 °C | 6,46 °C | 341,10 Wh |
| S8 — bloqueio, redução antecipada entre 45–55 °C | 52,71 °C | 51,30 °C | 9,16 °C | 293,61 Wh |

Entrada térmica inclui fontes efetivamente entregues aos quatro nós e bombas. Nos casos S4/S7, a eletrônica e o motor estão desligados; há aquecedores com potência máxima de 80 W no banho e 20 W no transporte, modulados por temperatura. Seus consumos explícitos são 285,46 e 333,10 Wh; bombas acrescentam 8 Wh em cada caso. Não foi resolvido se uma bateria inicialmente a −40 °C pode fornecê-los; a alimentação é uma condição de contorno externa ao modelo.

### Dois refinamentos efetivamente comparados

**Capacidade do ramo da bateria.** Em S4, o banho aquece enquanto a bateria continua negativa. Uma bateria equivalente de 10.000 J/K precisa de pelo menos 111,11 Wh líquidos para subir de −40 a 0 °C. Um ramo de 20 W entrega no máximo 80 Wh em quatro horas, mesmo sem perdas. O limite já antecipa a insuficiência. Em S7, ampliou-se o teto para 60 W e a condutância máxima de 0,8 para 2,4 W/K, mantendo todo o restante. A bateria terminou em 6,46 °C; os aquecedores gastaram mais 47,64 Wh porque a solicitação térmica permaneceu maior. Esse é um ganho de capacidade de aquecimento condicionado a energia e circulação, sem promessa de economia.

**Intervenção após perda de rejeição.** S5 é um contrafactual de estresse, sem restrição automática, preservado para expor a falha. S6 reduz proporcionalmente a carga eletrônica e o calor de perdas do motor entre 55 e 65 °C; ainda ultrapassa o limiar diagnóstico hipotético de 60 °C. S8 antecipa a mesma regra para 45–55 °C e termina em 52,71 °C. A alteração não aumenta a capacidade do radiador: reduz a atividade solicitada. As energias eletrônicas são 320,00/236,31/215,08 Wh em S5/S6/S8; as perdas de motor são 100,00/70,11/62,53 Wh. A carga térmica total retirada por limitação é 0/113,58/142,39 Wh. Energia eletrônica é somente uma proxy de atividade admitida; não foi calculado throughput computacional ou trabalho útil preservado.

Temperaturas médias do banho não garantem temperaturas de junção, de célula ou de revestimentos. O limiar de 60 °C e as faixas de atuação são parâmetros de investigação, não especificações de hardware. O controlador ilustrativo não substitui as permissões, observações válidas e intertravas propostas em W003/R004.

## Verificação numérica

A solução analítica de dois corpos isolados em troca térmica foi comparada ao integrador. O erro máximo a 1.000 s diminuiu de aproximadamente 6,61×10⁻⁷ °C (passo 20 s) para 2,35×10⁻⁹ °C (5 s), com energia conservada. Nos oito cenários, o maior desvio entre trajetórias de 10 e 5 s foi 0,0001194 °C; o maior resíduo global de energia foi 5,24×10⁻⁹ J. Uma condição sem fontes e inicialmente à temperatura ambiente permaneceu em equilíbrio.

Essas verificações avaliam a implementação e o refinamento temporal da formulação. Não validam parâmetros, desempenho do robô ou resistência de materiais. Todos os estados e integradores foram mantidos nas saídas para que inconsistências possam ser reproduzidas.

## Fontes e fronteiras

- Dow, DOWFROST technical data sheet, p. 2: [propriedades típicas](https://www.dow.com/content/dam/internal/documents/180/180-01592-05-dowfrost-technical-data-sheet.pdf). Concentração de propilenoglicol por volume; não se confunde com percentagem do produto comercial concentrado.
- Dow, SYLTHERM XLT technical brochure, tabela 5, p. 14 impressa: [brochura primária hospedada pelo distribuidor](https://cms.chempoint.com/getmedia/27813f61-a6d3-4fa3-89d5-0999af23ce4a/SylthermXLTBrochure.pdf.aspx). Propriedades típicas de líquido saturado; aptidão como fluido de imersão eletrônica não demonstrada por essa fonte.
- FUCHS, brochura US de fluidos de imersão monofásica, p. 6: [ponto FECC 5 SYNTH a 50 °C](https://wwwfuchscom-94ba.kxcdn.com/fileadmin/us/product-data/Single-Phase-Immersion-Cooling-Fluids_Brochure_US.pdf). Não combinar com valores de versões regionais divergentes.
- MIT, [Couette & Poiseuille Flows](https://ocw.mit.edu/courses/2-25-advanced-fluid-mechanics-fall-2013/1a114d602956fa0dd328155f9b45f93d_MIT2_25F13_Couet_and_Pois.pdf), equação de tubo circular, fonte já consultada em R003.
- Lienhard e Lienhard, [A Heat Transfer Textbook, 6ª ed.](https://bpb-us-e1.wpmucdn.com/sites.mit.edu/dist/6/1810/files/2024/04/AHTTv600.pdf), seção de efetividade de trocadores: resultado indexado da equação consultado em R005; abertura integral falhou, sem alegação de leitura do livro completo. A equação utilizada está explicitada acima.

Hermeticidade, compatibilidade química, pressão interna, separação de fluidos, estoque de energia e propriedades de partida ficam como decisões de arquitetura e ensaio. W010 da rodada trata separadamente a expansão por densidade; não foi embutido no integrador térmico.

Uma revisão interna separada, por outro agente da mesma família, conferiu números por Darcy–Weisbach e LMTD e um balanço da bateria por integração trapezoidal das séries. A nota e os hashes estão em `notas/revisao_independente.md` e `notas/revisao_independente_calculos.json` na raiz de R005. Essa revisão não é validação experimental nem institucional independente.
