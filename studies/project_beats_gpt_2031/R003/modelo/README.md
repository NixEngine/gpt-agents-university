# W003 — Degelo por zonas e supervisão adaptativa

**Project Beats GPT 2031 · R003 · estudo de orçamento, não desempenho medido.**

Este estudo transforma a proposta de degelo eletrônico em requisitos verificáveis de potência, energia, disponibilidade térmica e estados de operação. Usa uma cópia identificada dos resultados hipotéticos de W001. Não recalcula R002, não atribui ganho aerodinâmico a pás variáveis ou colmeias e não certifica operação no gelo.

## Resultado que orienta o projeto

Para seis zonas de 0,01 m², cada uma com 0,5 mm de gelo inicialmente a −10 °C, assumindo h=30 W/(m²·K), pulso de 180 s e entrega térmica de 90%, a sequência de uma zona exige **13,37 W** de aquecimento elétrico; aquecer as seis juntas exige **80,20 W**. A energia de aquecimento permanece **4,010 Wh por ciclo** em ambos. A diferença é quando a energia precisa estar disponível.

Com a referência H6 de W001 a 10 m/s, retenção hipotética de 75% da geração bruta durante a restrição do módulo e bateria limitada a 20 W no barramento, a sequência exige pico de **11,54 W da bateria**; as seis zonas simultâneas exigem **78,38 W**. A primeira satisfaz esse orçamento de pico, a segunda tem déficit de **58,38 W**. Mesmo na sequência, repetir o ciclo uma vez por hora produz saldo médio de **−1,56 W**. Uma bateria consegue sustentar um ciclo e ainda assim perder energia ao longo de ciclos sucessivos.

Os números são condicionais, não especificações de um aquecedor, sensor, bateria ou colmeia existente. `budget_feasible_under_assumptions=True` significa apenas que os limites explícitos de potência, energia e agenda são satisfeitos. A liberação física de gelo ainda exige verificação.

## 1. Fronteiras e origem dos parâmetros

Os 96 cenários combinam seis situações térmicas, duas agendas e oito situações de alimentação. São uma seleção finita para separar espessura, duração do pulso, exposição térmica, limite elétrico e recuperação de calor. Três linhas adicionais examinam o orçamento de supervisão/atuação no caso de referência. Os valores não constituem distribuição meteorológica nem probabilidade de congelamento.

| Parâmetro | Valor utilizado | Natureza |
|---|---:|---|
| Densidade do gelo | 917 kg/m³ | Aproximação de referência para gelo de água doce |
| Calor específico do gelo | 2.100 J/(kg·K) | Aproximação constante; a propriedade real depende da temperatura |
| Calor latente de fusão | 333.500 J/kg | Valor arredondado de referência |
| Área por zona / número de zonas | 0,01 m² / 6 | Hipóteses geométricas, sem desenho de substrato validado |
| Espessura inicial | 0,2; 0,5; 1 mm | Cenários, não taxa de acúmulo |
| Temperatura inicial/ambiente | −10 e −20 °C | Cenários |
| h | 10; 15; 30; 60 W/(m²·K) | Sensibilidade própria; não faixa validada de rotor girando |
| Entrega elétrica→zona | 90% | Hipótese de perdas no caminho de aquecimento |
| Limite do aquecedor por zona | 20 W | Limite de dimensionamento hipotético |
| Supervisão adicional | 0,2 / 0,5 / 1 W | Orçamento para eletrônica ainda não definida |
| Energia de atuação por evento | 5 / 20 / 100 J | Sensibilidade, não dado de motor/pitch/válvula |
| Duração de cada evento / eventos por ciclo | 2 s / 2 | Hipóteses para comparar potência e energia |
| Bateria | 20 ou 60 W; 10 Wh disponíveis no barramento | Limites de cenário; sem química, massa ou eficiência interna |
| Computação útil já em operação | 0 ou 10 W | Cenário, não consumo prometido de agente |
| Recuperação de calor da computação | 30%, se caminho quente confirmado | Hipótese de disponibilidade e transferência |

Os orçamentos de 0,2–1 W não são atribuídos a um sensor aeronáutico comercial; uma tecnologia de detecção escolhida posteriormente poderá superar esses valores. Carga de partida, motor de passo, servos, comunicação e sensores reais precisam substituir os parâmetros.

As seis zonas podem representar áreas de boca/colmeia fixa, bordos e drenos. A comparação não especifica que correspondem a seis módulos nem valida aquecimento assimétrico de pás. Para rotor, exige-se estacionamento ou uma estratégia simétrica previamente validada. Este orçamento se refere a um componente aliviado/isolado. Um rotor exposto pode apresentar h fora de toda a faixa ensaiada aqui.

## 2. Balanço térmico

Para a área A e espessura inicial δ de uma zona:

\[
m=\rho_i A\delta,\qquad E_{gelo}=m[c_i(0-T_i)+L_f].
\]

Essa é a referência de **aquecer e fundir integralmente o gelo considerado**. Não é um mínimo universal de degelo: romper adesão fundindo apenas uma interface pode exigir menos energia, mas adesão, desprendimento e ejeção não foram modelados.

As perdas convectivas assumidas durante o pulso são:

\[
\dot Q_{conv}=hA(0-T_{amb}),\qquad E_{zona}=E_{gelo}+\dot Q_{conv}t_p.
\]

A superfície a 0 °C durante todo o pulso é uma aproximação de orçamento, não uma solução de temperatura ao longo do tempo. Pode superestimar a convecção na fase de aquecimento inicial. Em sentido contrário, o modelo omite aquecimento do substrato, condução para a estrutura, radiação, evaporação, água adicional, recongelamento, canais bloqueados e perdas do dreno. Portanto o custo elétrico total não é apresentado como limite superior ou previsão de ensaio.

Com n zonas aquecidas simultaneamente e calor residual transferido P_rec:

\[
P_{aquecedor,req}=\frac{\max(0,nE_{zona}/t_p-P_{rec})}{\eta_h}.
\]

O calor residual é limitado pela energia da computação já contabilizada e pela demanda térmica do pulso. Ele vale zero se a computação estiver desligada ou se a temperatura/caminho térmico não estiverem confirmados. O booleano de caminho quente resume uma condição ainda a medir: capacidade de transferência na temperatura necessária, tubulação, contatos e ausência de outro consumidor prioritário. O modelo não presume calor gratuito proveniente de eletrônica desligada.

Sem recuperação, aquecer cada zona pelo mesmo tempo preserva a energia de fusão e de convecção por zona, seja sequencial ou simultâneo. A sequência reduz o pico e aumenta a duração da restrição. Reduzir o próprio tempo de pulso, por sua vez, diminui o termo convectivo, mas eleva a potência requerida e pode exceder o aquecedor.

## 3. Balanço elétrico e bateria

`fonte_W001_resumo_referencia.csv` é cópia integral do resumo original de R002. SHA-256:

`1a249d8c4d96718729d73e54dacbd4b800cc26ab1edcb0bf23360eba0178ee9c`

W001 já incluía consumos de módulos e supervisor. Aqui parte-se de sua potência **bruta**, subtraem-se esses consumos uma única vez e acrescentam-se supervisão de gelo, computação, atuação e aquecimento. Não se descontam duas vezes os mesmos auxiliares.

Durante o ciclo, os cenários mantêm 75% da geração bruta original ou interrompem toda a geração. O primeiro valor é uma fração de disponibilidade hipotética dos outros captadores, não um cálculo da área removida nem um ganho da nova colmeia. Todos os auxiliares originais são conservados, inclusive durante isolamento. Fora do ciclo, retorna-se à referência integral W001. Essas potências continuam sujeitas às hipóteses aerodinâmicas de W001 e não incorporam o efeito real do gelo no restante da roupagem.

O ciclo contém duas atuações, pulsos de aquecimento e intervalos de drenagem/verificação de 10 s por lote. O período de repetição é 3.600 s, escolhido para orçamento, sem inferir que o gelo realmente se acumule nesse ritmo. As fases são agregadas em quatro linhas por cenário; a energia e o pico de cada fase são preservados.

Para cada fase, o CSV conserva P_carga−P_vento com sinal. Potência solicitada acima do limite da bateria e energia solicitada acima da reserva aparecem como déficits. Os consumos calculados são demandas, mesmo quando impossíveis de fornecer: o modelo não transforma um cenário inviável em potência entregue. Sem orçamento aprovado, o supervisor demonstrativo não inicia o pulso.

O gasto positivo da bateria é somado **sem crédito por recarga entre fases**. O saldo líquido registra separadamente a energia eólica excedente potencial. Não há simulação de carga, estado de carga, conversores, envelhecimento, reserva da missão ou proteção química. Potência e energia de bateria são referidas ao barramento, portanto não representam energia interna de células.

`max_cycles_per_hour_energy_bound` é um teto algébrico sob vento constante, incluindo a geração perdida na restrição; não assegura potência instantânea nem retorno térmico suficiente. O teto por agenda é separado. Os dois são limites condicionais, não recomendações automáticas de frequência de degelo.

Computação de 10 W com transferência hipotética de 3 W reduz o aquecedor sequencial do caso base de 4,010 para 3,010 Wh/ciclo. Entretanto os 10 W continuam consumidos ao longo da hora. O aproveitamento de calor melhora o uso de uma carga útil existente; ligar computação apenas para obter calor não recebe crédito de energia gratuita.

## 4. Máquina de estados transparente

`supervisor_w003.py` é uma função demonstrativa sem conexão com hardware. A sequência normal é: NORMAL → SUSPECT → ISOLATING → DEICING → DRAIN_VERIFY → RESTART → NORMAL. Antes de aquecer, exige confirmação de gelo, isolamento, orçamento e rotor estacionado ou aquecimento simétrico validado.

Observações críticas ausentes ou expiradas direcionam a RESTRICTED. A entrada `observations_valid_fresh` assume **False** por padrão; todos os casos normais declaram explicitamente observações válidas e frescas. Marca temporal, limiar de expiração, calibração e integridade da aquisição são uma interface proposta, ainda sem implementação física. Assim, `step('NORMAL', {})` também restringe geração e aquecimento. Não há controle em tempo real implementado.

Contradição de sensores, falha térmica ou desequilíbrio também direcionam a RESTRICTED; não provam automaticamente presença de gelo. Rejeição de carga elétrica leva a LOAD_REJECTED e pede alívio aerodinâmico e um caminho elétrico independente para a energia. **Abrir o circuito do gerador não equivale a aliviar aerodinamicamente o rotor.** O código não inventa o dimensionamento desse caminho, o torque de frenagem ou um tempo garantido de resposta.

DEICING perde permissão imediatamente se o isolamento ou o orçamento forem retirados. Terminar o pulso leva à verificação: não declara sucesso de degelo. A retomada exige confirmação de drenagem e ausência de gelo, seguida de verificações graduais. Estados de falha permanecem retidos até reinício autorizado e diagnóstico, retornando por verificação, nunca diretamente para geração normal.

São verificados 62 casos de transição, incluindo cada estado diante de observações ausentes, observações expiradas, sensor contraditório, falha térmica, desequilíbrio e rejeição de carga. São invariantes de software. Os testes não demonstram integridade de sensores, comportamento mecânico, comunicação em falha ou segurança de implementação física.

## 5. Arquivos e reprodução

Execute no diretório deste estudo:

```sh
python estudo_degelo_w003.py
python supervisor_w003.py
python graficos_w003.py
```

Os dois primeiros scripts usam somente a biblioteca padrão. O terceiro usa Matplotlib apenas para renderizar a figura PNG/SVG. O cálculo não depende da biblioteca gráfica. A cópia de W001 é verificada por hash antes de calcular.

| Arquivo | Conteúdo |
|---|---|
| configuracao_w003.json | Parâmetros, limites e 96 combinações explícitas |
| cenarios_w003.csv | Todos os parâmetros e balanços dos 96 cenários |
| fases_orcamento_w003.csv | 384 fases com demandas, déficits e excedentes |
| sensibilidade_controle.csv | Três orçamentos hipotéticos de controle/atuação |
| resumo_w003.csv/json | Oito comparações de referência para integração |
| verificacoes_w003.json | Resíduos dos balanços e verificação da fonte |
| transicoes_verificadas.csv | Entradas e saídas dos 62 testes de estados |
| verificacoes_supervisor.json | Resultado e alcance da verificação |
| orcamento_degelo.png/svg | Figura de potência, energia e saldo |

Os cabeçalhos CSV incluem unidades; déficits são positivos, enquanto `signed_*` mantém o sinal. `thermal_cycle_Wh` é calor, `heater_electrical_cycle_Wh` é eletricidade para o aquecedor. Não somá-los como dois consumos elétricos. `used_waste_heat_cycle_Wh` é transferência interna de calor da carga de computação, já cobrada no balanço elétrico.

## 6. Fontes e alcance

1. **USACE, EM 1110-2-2610, 18/03/2025, seção 14–2:** propriedades de gelo, densidade e balanço de aquecimento/fusão. A aproximação constante aqui não pretende reproduzir sua função cp(T). [Documento oficial](https://www.publications.usace.army.mil/Portals/76/Publications/EngineerManuals/EM%201110-2-2610_FINAL_18Mar2025.pdf).
2. **Osborne, N. S., 1939, NBS Research Paper RP1260:** revisão experimental histórica do calor de fusão; o texto usa o joule internacional da época. W003 usa 333,5 kJ/kg como aproximação de engenharia, sem precisão metrológica histórica. [NIST](https://nvlpubs.nist.gov/nistpubs/jres/23/jresv23n6p643_A1b.pdf).
3. **ASHRAE Handbook, capítulo 19, tabela 2:** funções de densidade e calor específico do gelo demonstram dependência térmica; não fornecem o h da nossa geometria. [Tabela oficial](https://handbook.ashrae.org/handbooks/R18/SI/r18_ch19/r18_ch19_si.aspx).
4. **W001, R002:** fonte interna do cenário de geração eólica, preservada no arquivo de entrada com hash. Nenhuma medição de turbina real é inferida.

Não foram calculados: ganho de colmeia, autoridade de pás variáveis, escoamento transiente, aquecimento conjugado de rotor/estrutura, mínima energia para romper adesão, novos acúmulos entre zonas, capacidade de armazenamento no frio ou certificação. Estes itens são entradas futuras de ensaio, não benefícios ou falhas presumidos.
