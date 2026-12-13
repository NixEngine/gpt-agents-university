# R006 — Quantificação de baterias modulares e reserva pélvica

**Project Beats GPT 2031 · 12/12/2026 · Estudo algébrico com parâmetros hipotéticos.**

## 1. Resultado que orienta a arquitetura

A configuração prioritária contém **três baterias completas**: uma fixa na pelve, uma no membro inferior direito e uma no esquerdo. Cada uma mantém ambos os terminais e um caminho de potência controlável. A energia da pelve pode sustentar cargas selecionadas durante a substituição de uma perna. Para que isso resulte em continuidade, três requisitos devem ser atendidos conjuntamente: energia durante toda a troca, potência instantânea disponível e transferência elétrica sem queda além da tensão admitida pelas cargas.

O modelo quantifica os dois primeiros balanços de energia e a energia de um intervalo transitório ideal. A potência admissível dos componentes, o controle de transferência e o apoio mecânico durante a retirada do membro permanecem requisitos de projeto. Não foi feita simulação dinâmica de um controlador nem ensaio de substituição.

**Todos os valores numéricos de entrada são hipóteses.** O arquivo `../modelo/configuracao.json` registra parâmetros e unidades; os CSVs preservam todas as combinações. As fontes de teoria e de materiais são discutidas nas notas `eletroquimica_estrutural.md` e `modularidade_publica.md`. Nenhuma densidade ou resistência adotada aqui representa desempenho medido dessas fontes.

## 2. W015 — Quanto deve armazenar a pelve?

Para uma carga constante durante a troca:

\[
E_{\mathrm{pelve,nom}}\geq
\frac{P_{\mathrm{troca}}t_{\mathrm{troca}}}{\eta_{\mathrm{DC}} f_{\mathrm{utilizável}}}.
\]

Com tempo em horas, a expressão retorna Wh. Foram adotados rendimento de conversão de 0,95 e fração utilizável de energia nominal de 0,80. Essa fração pode representar uma janela reservada de operação, mas não constitui uma curva eletroquímica de estado de carga. A resistência interna da pelve e outros consumidores não incluídos na demanda não aparecem nessa equação.

### Energia nominal mínima da pelve, em Wh

| Demanda mantida durante a troca | 1 minuto | 5 minutos | 10 minutos |
|---|---:|---:|---:|
| 100 W | 2,19 | 10,96 | 21,93 |
| 300 W | 6,58 | 32,89 | 65,79 |
| 600 W | 13,16 | 65,79 | 131,58 |

Uma referência hipotética de **100 Wh nominais** entrega **76 Wh ao barramento** depois dos dois fatores adotados. Isso corresponde, em energia, a 45,6 minutos a 100 W; 15,2 minutos a 300 W; ou 7,6 minutos a 600 W. Dos nove cenários, oito cabem nessa referência em energia. O caso de 600 W por 10 minutos exige 100 Wh no barramento e não cabe.

Esses resultados não qualificam a potência de descarga da bateria. Uma bateria de 100 Wh pode ou não sustentar 600 W, conforme sua construção, temperatura, estado de carga e limites elétricos. Não foi atribuído um C-rate admissível. A reserva de troca também precisa incluir computação, sensores, controle, bombas e aquecimento que devam continuar ativos. Manter um sobressalente aquecido enquanto aguarda a troca consome energia, mesmo com sua participação na propulsão interrompida.

Arquivo completo: `../modelo/W015_reserva_pelve_completa.csv` — 9 casos.

## 3. W015 — Energia entre a saída de uma fonte e a entrada de outra

Um caminho pélvico que já está disponível e adequadamente controlado reduz a dependência de uma longa ponte sem fonte. Para mostrar a sensibilidade ao intervalo, calculou-se um capacitor ideal que sustenta potência constante enquanto o barramento desce de 48 V a 44 V:

\[
\frac12 C\left(V_{\mathrm{alto}}^2-V_{\mathrm{baixo}}^2\right)\geq P\Delta t,
\qquad
C\geq \frac{2P\Delta t}{48^2-44^2}.
\]

### Capacitância ideal mínima, em mF

| Demanda | Intervalo de 1 ms | Intervalo de 10 ms | Intervalo de 100 ms |
|---|---:|---:|---:|
| 100 W | 0,543 | 5,435 | 54,348 |
| 300 W | 1,630 | 16,304 | 163,043 |
| 600 W | 3,261 | 32,609 | 326,087 |

Por exemplo, 300 W durante 10 ms correspondem a 3 J. A expressão retorna 16,304 mF para a janela 48→44 V. Em potência constante, a corrente cresce conforme a tensão cai: nesse exemplo, vai de 6,25 A a 6,82 A.

Este é um balanço ideal de energia. Não inclui resistência e indutância parasitas, tolerância, envelhecimento, temperatura, corrente de ondulação, limitação de corrente ou corrente de conexão. Os valores não selecionam um capacitor nem provam que o processador ou os demais consumidores aceitam a queda de tensão adotada. O resultado orienta a definição do tempo de comutação e do caminho de reserva a serem testados.

Arquivo completo: `../modelo/W015_ponte_capacitiva_completa.csv` — 9 casos.

## 4. W011 — O que muda ao ligar duas pernas em série ou em paralelo?

Cada módulo completo foi definido, somente para comparação, por tensão de circuito aberto de 24 V, capacidade de 20 Ah e resistência interna de 0,020 Ω. Cada um tem 480 Wh nominais; os dois somam **960 Wh** em qualquer topologia. O barramento regulado é de 48 V e a carga é de 400 W.

No comparador em série, os valores nominais são 48 V e 20 Ah. No paralelo, 24 V e 40 Ah. A mudança de Ah acompanha a mudança de tensão; a energia total não dobra ao escolher uma dessas ligações. Na arquitetura com conversores independentes, as entradas não formam um pack físico paralelo. Por isso, o CSV não atribui Ah agregados a esse pack inexistente.

Para incluir a queda resistiva, a corrente é obtida de:

\[
P_{\mathrm{terminal}}=(V_{\mathrm{oc}}-IR)I,
\qquad
I=\frac{2P_{\mathrm{terminal}}}
{V_{\mathrm{oc}}+\sqrt{V_{\mathrm{oc}}^2-4RP_{\mathrm{terminal}}}}.
\]

Usa-se a raiz de menor corrente. A forma escrita evita subtrair dois números quase iguais. Nos caminhos com conversão, a entrada exigida é a potência de saída dividida por 0,95, acrescida de 1 W de consumo fixo por conversor ativo. Rendimento e consumo fixo são hipóteses iguais entre comparadores.

### Dois módulos presentes, carga de 400 W

| Topologia | Corrente por módulo | Tensão entregue ao barramento | Calor nas resistências dos dois módulos | Potência extraída das fontes ideais equivalentes |
|---|---:|---:|---:|---:|
| Série direta | 8,392 A | 47,664 V, sem regulação | 2,817 W | 402,817 W |
| Série com conversor regulador | 8,858 A | 48 V, por hipótese | 3,139 W | 425,191 W |
| Série com bypass e conversor | 8,858 A | 48 V, por hipótese | 3,139 W | 425,191 W |
| Paralelo com conversor compartilhado | 8,858 A | 48 V, por hipótese | 3,139 W | 425,191 W |
| Conversor independente por módulo | 8,879 A | 48 V, por hipótese | 3,154 W | 426,206 W |

Sob os mesmos rendimentos e o mesmo consumo fixo, série regulada e paralelo regulado extraem a mesma potência das mesmas baterias neste modelo. A corrente total de entrada do conversor compartilhado é diferente; a corrente em cada módulo é igual. O pequeno acréscimo na arquitetura de dois conversores vem do segundo consumo fixo de 1 W e da perda resistiva decorrente, que são hipóteses explicitadas, sem pretensão de ranquear componentes reais.

### Uma perna retirada ou isolada

Uma série simples perde seu caminho quando um módulo é removido. A bateria remanescente ainda contém 480 Wh nominais, mas essa energia não chega à carga por aquele caminho aberto. O comparador com bypass só permanece conectado porque esse caminho adicional e uma conversão adequada para um único módulo foram explicitamente assumidos.

Com um único módulo alimentando 400 W por conversão, o ponto calculado exige **17,851 A**, apresenta tensão terminal de **23,643 V** e dissipa **6,373 W** na resistência interna assumida. A potência da fonte ideal equivalente é 428,426 W. Esse ponto atende ao limite ilustrativo de 20 A e à janela de entrada de 20–60 V registrados no JSON; não qualifica hardware. O conversor e os condutores ainda precisam suportar a demanda efetiva.

Os quatro estados — ambos presentes, só esquerdo, só direito e nenhum — são conservados para cada uma das cinco topologias. Retirada significa **ramo já isolado**; curto-circuito, desconexão sob corrente, diferenças de tensão entre baterias e sequência de transferência não são simulados. A arquitetura prioritária acrescenta a bateria pélvica tratada em W015; este comparador de duas baterias permanece para tornar os efeitos da ligação explícitos.

Os tempos calculados em W011 são quocientes entre energia nominal e potência constante na fonte ideal equivalente. Não incluem curva de descarga, queda de capacidade por temperatura, carga variável, auxiliares adicionais ou marcha e, portanto, não representam autonomia da roupagem.

Arquivo completo: `../modelo/W011_topologias_completo.csv` — 20 casos.

## 5. W012 — Integração espacial pode ganhar ou perder capacidade

O estudo compara envelopes hipotéticos de 3, 5 e 7 L por lado. A parcela destinada ao armazenamento pode ocupar 40%, 55% ou 70% desse envelope antes de descontar um volume adicional de serviço de 0, 0,25 ou 0,50 L por lado. Esse desconto representa espaço incremental para bomba, trocador, conexão ou acesso, além do que a fração escolhida já exclui; evita-se contabilizar o mesmo item duas vezes.

\[
V_{\mathrm{armazenamento,lado}}=\max(0,\phi V_{\mathrm{envelope,lado}}-V_{\mathrm{serviço,extra}}),
\qquad
E_{\mathrm{par}}=2V_{\mathrm{armazenamento,lado}}\rho_{E,V}.
\]

Adota-se **250 Wh/L para a porção de armazenamento em todos os arranjos**. Isso isola a organização espacial: não atribui essa densidade a uma bateria estrutural nova nem à perna completa. A referência ocupa 55% e não tem penalidade extra.

Para um envelope de 5 L por lado, a referência resulta em 1.375 Wh por par. A ocupação de 70% com desconto adicional de 0,25 L por lado resulta em 1.625 Wh: ganho de 250 Wh, ou 18,18%. A ocupação de 40% com desconto de 0,50 L resulta em 750 Wh: perda de 625 Wh, ou 45,45%.

Há também uma inversão útil no envelope de 3 L: mesmo a ocupação de 70%, quando precisa descontar 0,50 L adicional por lado, resulta em 800 Wh contra 825 Wh da referência. A integração perde 25 Wh nessa combinação. Na grade completa, são **8 ganhos, 3 empates e 16 perdas**. Essa contagem descreve apenas a grade escolhida e não é probabilidade de sucesso de uma arquitetura.

A química é mantida igual como hipótese. Não houve medição de capacidade, cálculo de resistência estrutural ou determinação de largura anatômica. Materiais multifuncionais podem modificar tanto a densidade quanto a massa resistente necessária; isso exige uma comparação futura com dados próprios, mantendo a mesma função mecânica e o mesmo orçamento de auxiliares.

Arquivo completo: `../modelo/W012_volume_completo.csv` — 27 casos.

## 6. W013 — Sensibilidade de um caminho iônico uniforme

A hipótese literal de eletrodos distantes exige definir também o caminho iônico. Para um volume uniforme de condutividade constante e seção constante:

\[
R=\frac{L}{\kappa A},\quad \Delta V=IR,\quad P_{\mathrm{perda}}=I^2R.
\]

Foram fixados, por hipótese, condutividade de 1 S/m, área de condução de 0,1 m² e corrente imposta de 10 A:

| Comprimento | Resistência | Razão em relação ao menor caminho | Queda requerida a 10 A | Perda a 10 A |
|---|---:|---:|---:|---:|
| 25 µm | 0,00025 Ω | 1 | 0,0025 V | 0,025 W |
| 1 mm | 0,010 Ω | 40 | 0,10 V | 1 W |
| 0,5 m | 5 Ω | 20.000 | 50 V | 500 W |

O último ponto informa a tensão e a potência necessárias para impor 10 A nesse volume hipotético; não afirma que uma bateria comum conseguiria fornecê-las. A área é a seção do caminho iônico, não a área externa aparente de uma perna. Porosidade, tortuosidade, concentrações, interfaces e temperatura não foram modeladas.

A razão é válida mantendo a mesma área e condutividade. Mudar esses parâmetros ou organizar vários caminhos locais altera a comparação. O modelo não descreve todas as baterias de fluxo: reservatórios distantes podem conduzir fluidos a um stack com membranas e reações locais. Não se deve atribuir a essas membranas o comprimento da tubulação.

Arquivo completo: `../modelo/W013_caminho_ionico_completo.csv` — 3 casos.

## 7. W014 — Massa distal e inércia geométrica

Para uma massa pontual hipotética de 2 kg em relação ao mesmo eixo, a expressão \(J=mr^2\) fornece 0,08 kg·m² a 0,20 m e 0,72 kg·m² a 0,60 m. A contribuição para a inércia aumenta nove vezes.

Esse controle mostra por que capacidade volumétrica e localização da massa devem ser avaliadas juntas. Ele não fornece torque de articulação, energia de marcha, benefício de centro de massa baixo ou consumo de um robô. Esses resultados exigiriam geometria, distribuição real de massa e trajetória de movimento.

Arquivo completo: `../modelo/W014_inercia_geometrica.csv` — 2 casos.

## 8. Reprodutibilidade e verificação

O script `../modelo/estudo_membros_bateria.py` usa somente a biblioteca padrão do Python. A execução regenera os seis CSVs, com **70 casos**, a partir do registro de hipóteses. Não interpola especificações comerciais e não usa dados ocultos.

Foram verificadas a conservação de potência nos pontos de W011, a igualdade de energia dos módulos entre topologias, a equivalência série/paralelo quando rendimento e consumo fixo são iguais, a identidade de energia do capacitor ideal e a reprodução da referência volumétrica. O maior resíduo de balanço de potência foi 5,69 × 10⁻¹⁴ W, compatível com arredondamento numérico. Esses controles identificam erros de unidade ou contabilidade; não validam as hipóteses físicas.

As próximas medições necessárias são energia e potência utilizáveis de cada módulo no regime térmico previsto, perda dos caminhos de conversão, consumo dos auxiliares, volume efetivo de integração, corrente de transferência, transiente real do barramento e comportamento mecânico do conjunto. A reserva pélvica pode então ser redimensionada com uma demanda e um tempo de troca observados.
