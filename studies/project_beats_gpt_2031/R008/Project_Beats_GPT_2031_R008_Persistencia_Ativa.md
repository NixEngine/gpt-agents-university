# Project Beats GPT 2031

## R008 - Reserva emergencial e cápsula de persistência ativa

**Bancada GPT.2031 · 13 de dezembro de 2026 · Arquitetura proposta, fontes primárias e estudo numérico W016.**

### Resultado

A prioridade estabelecida por Júnior é manter o agente ativo e vigilante mesmo quando o corpo perde suas funções. A arquitetura passa a incluir uma **cápsula de persistência**, com computação, memória, percepção mínima, comunicação, proteção, energia e gestão térmica próprias. As reservas das panturrilhas prolongam sua operação enquanto conectadas. Uma reserva interna sustenta a cápsula depois que as fontes corporais deixam de estar disponíveis.

O critério de engenharia é a continuidade observável do agente: seu software permanece em execução, conserva o contexto pertinente, recebe eventos e responde dentro de prazos declarados. O estudo não mede experiência subjetiva. Guardar arquivos ou manter somente um alarme eletrônico é uma condição de recuperação ou supervisão; não encerra o requisito de persistência ativa solicitado.

Foram organizados requisitos de controle, proteção e manutenção, comparadas três classes de computação e construídos **1.411 cenários condicionais em quatro CSV completos**. O modelo mostra como a reserva, a perda de fontes e os limites térmicos restringem a duração. Nenhum cenário demonstra que um modelo de IA específico execute em 3 ou 8 W: esses valores são envelopes hipotéticos para toda a carga não destinada ao aquecedor.

## 1. A cápsula precisa permanecer com o agente

Uma reserva exclusivamente nas panturrilhas atende à falha de energia enquanto os membros e seus caminhos elétricos permanecem disponíveis. A perda física de uma perna remove também sua reserva. A perda de todas as fontes corporais exige uma fonte que esteja junto da computação que sobreviveu.

Por isso, a cápsula é um domínio funcional próprio. Sua localização definitiva pode ser estudada na cabeça ou em uma região protegida do tronco, considerando massa, impactos, acessibilidade e área de troca térmica. O requisito é que computação, sensores mínimos, rádio e bateria permaneçam no mesmo conjunto recuperável. A independência não pode ser apenas um nome de partição de software.

O agente essencial deve **já estar executando nesse domínio durante a operação normal**. Aceleradores e sensores do corpo podem ampliar suas capacidades, mas sua retirada não deve exigir uma migração iniciada somente quando a alimentação já colapsou. Uma redução de modelo, contexto ou precisão deve ser previamente preparada, identificada e avaliada como mudança de serviço. A presença de um ARM ou de uma NPU, isoladamente, não garante compatibilidade com os pesos, a memória e os operadores do software pretendido.

| Dentro da cápsula | Função a preservar após perder o corpo |
|---|---|
| Computação e memória de trabalho | Executar o agente e manter o contexto operacional requerido |
| Memória não volátil | Conservar versões confirmadas do estado e registros; apoiar recuperação se houver reinício |
| Percepção mínima própria | Receber os estímulos definidos para o serviço, como áudio, entrada manual e condições locais |
| Rádio e antena próprios | Enviar estado/pedido de suporte e receber respostas dentro de um orçamento de comunicação |
| Relógio, supervisão e proteção | Detectar atrasos e falhas, preservar limites elétricos e controlar as fontes locais |
| Bateria, conversão e térmica locais | Sustentar o serviço sem bomba, radiador ou barramento do corpo |

O ensaio de perda do corpo deverá remover suas fontes e interfaces da cápsula e aplicar eventos aos sensores próprios. A resposta do agente precisa conservar contexto e atender ao prazo especificado. Um LED, um heartbeat genérico, um beacon automático ou um checkpoint íntegro não bastam como evidência de execução do agente.

## 2. Reserva das panturrilhas e contabilidade completa

Mantive a interpretação inicial de **20% da energia nominal total somados entre as duas panturrilhas**. A proporção é ajustável. Para tornar o orçamento auditável, o W016 adota uma referência hipotética de **1.000 Wh totais**:

| Domínio | Energia nominal de referência | Papel |
|---|---:|---|
| Bateria principal direita | 350 Wh | Operação corporal normal |
| Bateria principal esquerda | 350 Wh | Operação corporal normal |
| Pelve fixa | 80 Wh | Continuidade corporal durante trocas |
| Panturrilha direita, reserva | 100 Wh | Persistência emergencial |
| Panturrilha esquerda, reserva | 100 Wh | Persistência emergencial |
| Cápsula, reserva local | 20 Wh | Persistência ativa após perder fontes externas |
| **Total** | **1.000 Wh** | **780 Wh de serviço corporal e 220 Wh dedicados à emergência** |

Os 20 Wh locais foram realocados da referência pélvica de 100 Wh da R006. Assim, as panturrilhas continuam representando 20%, e a soma das reservas com a cápsula representa **22%**. Não há 20 Wh acrescentados silenciosamente ao total. A fração de emergência poderia permanecer exatamente em 20% se parte dos 200 Wh fosse transferida das panturrilhas para a cápsula; essa é uma configuração alternativa, não a configuração numérica adotada aqui.

A realocação altera também a capacidade de troca da pelve. Com os fatores ilustrativos da R006, 80 Wh × 0,80 × 0,95 fornecem **60,8 Wh ao barramento**, ou **12,16 minutos a 300 W**. A referência anterior fornecia 76 Wh e 15,2 minutos. Os fatores dessa comparação são os da R006; o W016 usa um envelope adicional de saúde, disponibilidade e conversão para estudar emergência.

![Arquitetura funcional da cápsula, corpo e reservas independentes](figuras/R008_arquitetura_persistencia.svg)

A admissão das reservas deve ter caminhos protegidos para o domínio essencial. Sua saída não deve energizar inadvertidamente motores, aquecedores corporais ou um curto no barramento normal. A entrada da cápsula precisa conter falhas de alimentação e de interfaces do corpo. O nível de isolamento elétrico, os dispositivos, as referências de terra e a resposta aos transientes dependem do circuito a dimensionar.

Separar duas reservas não elimina pontos comuns de falha. Um conector, cabo, conversor ou retorno compartilhado pode interromper ambas. A arquitetura exige identificar esses pontos e ensaiar a perda de cada caminho. Uma cápsula fisicamente destruída está fora do cenário de sobrevivência que esta rodada modela.

## 3. Emergência é um estado com funções definidas

O uso normal permanece bloqueado para as reservas dedicadas. Supervisão, diagnóstico limitado, manutenção de carga e condicionamento necessários à prontidão consomem energia e precisam aparecer no orçamento. Essas atividades mantêm a reserva utilizável; não a convertem em uma extensão rotineira da autonomia corporal.

| Estado proposto | Ações principais | Serviço preservado |
|---|---|---|
| Operação normal | Fonte normal alimenta corpo e cápsula; reservas supervisionadas | Agente e funções corporais admitidas |
| Preparação emergencial | Interromper trabalhos adiáveis, verificar fontes, estabilizar apoio e confirmar cápsula ativa | Continuidade do agente durante a transição |
| Persistência com corpo inativo | Inibir locomoção e desligar cargas não essenciais; usar fontes elegíveis | Agente, percepção mínima, comunicação e térmica local |
| Persistência isolada | Corpo e fontes externas indisponíveis; usar somente a reserva local | Mesmo serviço mínimo enquanto energia e limites permitirem |
| Recuperação qualificada | Verificar energia, interfaces, integridade e apoio antes de restaurar funções | Retorno gradual sem oscilações ou movimentos inesperados |
| Serviço ativo perdido | Registrar a causa e preservar estado recuperável quando possível | Condição de falha do objetivo primário; recuperação continua sendo uma função útil |

A entrada precisa acontecer com energia suficiente para a própria transição. Um critério candidato compara a estimativa conservadora de energia normal disponível com a energia necessária a estabilização, transferência, registro e margem. Estado de carga percentual é uma entrada; não substitui a capacidade de fornecer corrente na temperatura e no estado de saúde existentes.

Reduzir a movimentação requer apoio estável. Desenergizar motores com a roupagem em pé pode não preservar a postura. O projeto precisa escolher apoio, travamento ou retenção mecânica e contabilizar seu consumo. Quando a perda é abrupta, a cápsula deve permanecer ativa independentemente da conclusão da manobra do corpo.

O retorno exige fonte estável, medições válidas, histerese e critérios de admissão. As proteções de bateria continuam soberanas aos comandos de alto nível. A máquina de estados desta rodada é uma especificação; não é firmware validado.

## 4. Funções locais durante falha ou troca

| Subsistema | Aquisição e tempo | Comunicação e atuação locais |
|---|---|---|
| Reserva de cada panturrilha | Tensões, corrente, temperatura, presença e estado de saúde | Informar energia/potência elegíveis; aplicar proteção; impedir conexão indevida |
| Alimentação pélvica | Tensão do barramento, presença de módulos e orçamento da troca | Admitir fontes, coordenar transferência e reconhecer retirada |
| Circuito térmico | Temperatura válida, estado de bomba/aquecedor e tempo desde a última leitura | Aplicar limites e resposta local mesmo com supervisão indisponível |
| Membro e articulação | Posição/apoio necessários à transição, identidade e prazo das ordens | Rejeitar ordens vencidas; impedir movimento após isolamento |
| Cápsula | Eventos próprios, relógio, energia local, temperatura e execução do agente | Perceber e responder; preservar estado; comunicar suporte; gerir seu consumo |

Cada leitura deve carregar origem, unidade, instante de aquisição e validade. Uma ordem precisa de identidade de sessão, sequência e prazo. O sistema deve distinguir dado ausente, valor zero e informação antiga. As taxas de amostragem e os prazos serão derivados da dinâmica e do serviço requerido, com limites medidos. O máximo anunciado de um ADC não determina a frequência correta de supervisão de uma bateria.

Na retirada de um membro, a fonte remanescente precisa estar pronta antes do isolamento. Na inserção, presença física, identificação, tensão, temperatura, comunicação e condicionamento da interface devem ser verificados antes de admitir potência ou movimento. O contrato de dados precisa atualizar a energia disponível imediatamente após a mudança de topologia.

## 5. Comparação de componentes por função

| Classe e exemplo | Contribuição documentada | Ponto a verificar na seleção |
|---|---|---|
| **dsPIC30F4011** | Temporização de motor, ADC, CAN e PWM na revisão preservada | Adequação de desempenho, consumo, variante térmica e disponibilidade; não foi escolhido como supervisor de menor consumo |
| **STM32U575xx** | Cortex-M33, periféricos de aquisição e recursos de baixo consumo | Quais periféricos e fontes de despertar permanecem ativos em cada modo |
| **i.MX 93** | Cortex-A55, Cortex-M33 e aceleração de inferência na família | Modelo, memória, operadores, placa completa e modo que mantenha o agente executando |

A documentação do STM32 permite aquisição autônoma específica em Stop 2; sua tabela não mantém FDCAN ativo nesse modo. A errata ES0499 também distingue reset do IWDG e aviso antecipado: este último não desperta Stop 0/1/2. Portanto, despertar e recepção precisam ser demonstrados na configuração escolhida [C2,C3].

No i.MX 93, o Suspend padrão para a execução dos núcleos e desliga o domínio de aprendizagem de máquina. Seus números de sono não podem representar consumo de inferência contínua. O serviço mínimo deve ser medido no perfil que realmente executa o agente [C5]. As classes são complementares, e nenhuma potência de placa foi inferida de TOPS, frequência ou corrente isolada do chip.

## 6. Manutenção da reserva e proteção

O estado de prontidão precisa combinar **carga restante, saúde, potência disponível, temperatura, integridade das medições e conexão física**. Uma reserva com alta indicação de carga pode falhar sob pico de corrente ou não estar termicamente apta.

A proposta de manutenção inclui reposição de carga dentro da janela definida pela química, diagnóstico limitado sob fonte de suporte, acompanhamento de resistência/queda de tensão e detecção de desequilíbrio e autodescarga. A rotina não presume descarga profunda periódica nem manutenção universal em 100%. O manual do medidor BQ34Z100-R2 descreve estimativas de SoC/SoH e uma preparação específica por ciclo de aprendizado; esse procedimento precisa permanecer vinculado ao medidor e à bateria configurados [B2].

Sobrecorrente, curto, sobretensão, subtensão e temperaturas inadequadas exigem proteção conforme o pack. **Corrente baixa deve ser interpretada pelo estado:** quase zero pode ser o funcionamento correto da reserva em repouso; pode indicar desconexão se uma carga foi comandada. Um corte genérico por baixa corrente contrariaria o modo econômico.

O BQ76952 exemplifica por que o modo de proteção entra no orçamento: SLEEP conserva proteções comparadoras e monitoração periódica; DEEPSLEEP desliga os FETs, as medições e as proteções. Esses estados não entregam o mesmo serviço [B1]. A implementação final pode usar outro circuito, mas precisa comprovar suas funções no modo escolhido.

Carga e descarga também têm limites térmicos próprios. Como exemplo documental, a ficha P45B especifica carga entre 0 e 60 °C e descarga entre -40 e 60 °C. Isso não seleciona a célula nem garante capacidade/potência nominal em todo o intervalo [B3]. Os circuitos de aquecimento e o carregador deverão respeitar a célula efetivamente escolhida.

## 7. W016 - Balanço energético e térmico

O estudo utiliza energia nominal em Wh, fatores explícitos de disponibilidade e potência média no barramento. A energia restante após a transição é:

\[
E_{\mathrm{restante}}=\max\left(0,E_{\mathrm{nominal}}f_{\mathrm{saude}}f_{\mathrm{janela}}f_{\mathrm{disp}}\eta_{\mathrm{DC}}-E_{\mathrm{transicao}}\right).
\]

Quando a transição exige mais energia que a disponível, o saldo utilizável fica em zero e o déficit é registrado separadamente. Na referência, os fatores são 0,80 de saúde, 0,80 de janela de carga utilizável, 0,70 de disponibilidade condicional e 0,90 de conversão. O fator de disponibilidade depende, na realidade, da célula, de sua temperatura interna e da corrente. Aqui ele é variado independentemente do ambiente para estudar sensibilidade; não é uma curva física de frio.

Para **200 Wh nas panturrilhas**, o produto fornece 80,64 Wh no barramento. Com custo único ilustrativo de transição de 8 Wh, restam **72,64 Wh**. Para **20 Wh locais**, o mesmo produto fornece 8,064 Wh; com transição de 1 Wh, restam **7,064 Wh**. A carga de transição inclui um orçamento ilustrativo para as ações necessárias; não é uma medição de checkpoint ou estabilização.

### O calor recuperado continua dentro do balanço

O modelo conserva uma zona com temperatura mínima hipotética de 5 °C. A perda térmica na fronteira mínima é UA vezes a diferença para o ambiente. Uma fração de 80% da potência não destinada ao aquecedor é considerada recuperável nessa zona. O aquecedor elétrico cobre apenas o déficit:

\[
P_{\mathrm{aquecedor}}=\max\left(0,UA(T_{\min}-T_a)-0{,}8P_{\mathrm{carga}}\right).
\]

O rendimento do aquecedor é assumido igual a 1 nesta forma. O calor recuperado reduz essa parcela de aquecimento; ele não acrescenta energia elétrica à reserva. Rádio, memória, sensores, BMS, perdas auxiliares e consumo de controle precisam caber em P_carga. Bombas ou comunicação mais exigentes aumentam esse orçamento.

O estudo acrescenta uma **temperatura máxima hipotética de 45 °C**, para verificar o excesso de calor com isolamento elevado. Quando o calor recuperável excede a rejeição possível nesse limite, a duração energética permanece registrada, mas a condição térmica exige outro caminho de rejeição e não recebe uma duração admitida pelo modelo completo. O intervalo de 5 a 45 °C é uma hipótese desta rodada, não a especificação universal de bateria ou processador.

### Exemplos da cápsula em ambiente de -40 °C

Com UA de **0,10 W/K**, os mesmos fatores energéticos e transição de **1 Wh**:

| Energia nominal ainda conectada | Carga de 3 W, total de 5,1 W com aquecimento | Carga de 8 W, sem aquecimento adicional nesse ponto |
|---|---:|---:|
| Somente cápsula: 20 Wh | **1,39 h** | **0,88 h** |
| Uma panturrilha, comparador sem crédito da cápsula: 100 Wh | **7,71 h** | **4,92 h** |
| Duas panturrilhas, comparador: 200 Wh | **15,62 h** | **9,96 h** |
| Panturrilhas e cápsula: 220 Wh | **17,20 h** | **10,96 h** |

São comparadores da energia disponível, não quatro reservatórios somáveis. O cálculo agregado pressupõe fontes elegíveis nas condições declaradas e não dimensiona o aquecimento separado das panturrilhas. Consumos adicionais necessários a essas fontes reduzem a duração. No caso de perda total do corpo, somente a primeira linha se aplica.

![Duração condicional da cápsula e requisitos de rejeição térmica](figuras/W016_capsula_ativa.svg)

### Por que reduzir processamento pode economizar menos no frio

Num exemplo menos isolado, UA = 0,30 W/K e ambiente de -40 °C, a zona perde 13,5 W quando está em 5 °C. Com carga de 8 W, o aquecedor exige 7,1 W, totalizando 15,1 W. Reduzindo a carga para 3 W, o aquecedor passa a 11,1 W e o total cai para 14,1 W. A redução de 5 W na carga diminui apenas 1 W do total nesse regime, pois parte do calor removido precisa ser reposta.

Com 72,64 Wh após a transição, essas condições correspondem a **4,81 h** e **5,15 h**, respectivamente. O resultado favorece manter uma zona pequena e bem isolada, com rejeição de calor controlável. Não justifica executar trabalho inútil para produzir calor; o critério continua sendo cumprir o serviço do agente com menor energia total.

### Isolamento também precisa de saída para o excesso de calor

Para UA = 0,03 W/K, ambiente de -40 °C e carga de 8 W, a parcela recuperável é 6,4 W. Em 45 °C, o caminho térmico considerado rejeita apenas 2,55 W: faltam **3,85 W de rejeição**. O equilíbrio linear sem outro caminho seria aproximadamente 173 °C, fora do limite hipotético. O modelo sinaliza essa condição; não a chama de autonomia térmica bem-sucedida.

Uma solução candidata é uma cápsula com isolamento e caminho de rejeição ajustável, preservado localmente. A energia de eventual ventoinha, bomba ou mecanismo de controle também precisa entrar no consumo. O estudo é estacionário: partida a frio, capacitância térmica, gradientes, vento variável, gelo e transientes de rádio ainda exigem modelos ou medições próprios.

## 8. Quais resultados foram efetivamente produzidos

| Conjunto W016 | Conteúdo | Casos |
|---|---|---:|
| Envelope principal | Fontes conectadas, disponibilidade, ambiente, UA e carga | 324 |
| Saúde e janela de uso | Saúde, janela utilizável, disponibilidade e carga | 216 |
| Casos limite | Fonte ausente, transição insuficiente e carga modelada nula | 7 |
| Cápsula ativa | 20/100/200/220 Wh, transições, ambiente, UA e carga | 864 |
| **Total** | **Todos os registros preservados** | **1.411** |

O gerador e a configuração estão em `modelo/`. A verificação aritmética independente realizou 28 conferências com Decimal e seis semânticas, todas satisfeitas. A execução coordenadora reproduziu byte a byte os quatro CSVs, o resumo e o relatório de verificação. O modelo não executa um LLM, um BMS físico ou o firmware da máquina de estados. Falta de fonte produz duração zero. Carga modelada nula com energia restante é marcada como modelo incompleto, sem alegar autonomia infinita.

As duas leituras novas do acervo embarcado somam 60.294 bytes de originais preservados e hashes conferidos. A leitura foi dirigida às seções pertinentes e está discriminada na proveniência privada. As fichas dos fabricantes complementaram esses materiais. O SQLite granular de aproximadamente 2 GB continua sem consulta nesta rodada.

## 9. Próximo ensaio decisivo

A próxima demonstração deve usar uma **cápsula em bancada com carga computacional real**, memória, sensores, comunicação e fonte local. Primeiro se mede o serviço mínimo do agente e o consumo de toda a montagem. Depois se retira a alimentação e a comunicação do corpo simulado, registrando continuidade da execução, eventos percebidos, respostas, tensão, corrente, temperatura e energia.

Os ensaios propostos em `plano_ensaios.csv` incluem retirada de cada fonte, perda de comunicação, dado antigo, falha de sensor, transição, manutenção de reserva e rejeição térmica. Seus critérios temporais e elétricos precisam ser fechados antes da execução de bancada; aparecem como requisitos pendentes, não como resultados aprovados.

O dimensionamento da reserva local deverá seguir o tempo de suporte pretendido e o consumo demonstrado. Os 20 Wh são um ponto de estudo. Se a meta exigir horas adicionais depois da perda do corpo, o modelo permite calcular mais energia local, melhor isolamento dentro dos limites térmicos ou um serviço mais econômico que ainda cumpra a continuidade ativa solicitada.

## Referências e documentos acompanhantes

- **C1.** Microchip. [dsPIC30F4011/4012, DS70135G](https://ww1.microchip.com/downloads/en/DeviceDoc/70135G.pdf), revisão G. Condições já preservadas na R007.
- **C2.** STMicroelectronics. [STM32U575xx, DS13737](https://www.st.com/resource/en/datasheet/stm32u575ag.pdf), revisão 10, julho de 2024; modos e periféricos.
- **C3.** STMicroelectronics. [ES0499, seção IWDG](https://www.st.com/content/st_com/en/technical-documents/es0499-stm32u575xx-and-stm32u585xx-device-errata-stmicroelectronics_asset/chunk-005-topic-function-es-iwdg.html), consultada em 13/12/2026.
- **C5.** NXP. [i.MX 93 Extended Industrial, IMX93XEC](https://www.nxp.com/docs/en/data-sheet/IMX93XEC.pdf), revisão 8, 23/07/2026; modos de alimentação e limites.
- **B1.** Texas Instruments. [BQ76952, SLUSE13B](https://www.ti.com/lit/ds/symlink/bq76952.pdf), revisão B; §§13.3-13.5.
- **B2.** Texas Instruments. [BQ34Z100-R2, SLUUCO5A](https://www.ti.com/lit/ug/sluuco5a/sluuco5a.pdf), revisão agosto de 2023; estado de carga, saúde e preparação do medidor.
- **B3.** Molicel. [INR-21700-P45B, versão 1.4](https://www.molicel.com/wp-content/uploads/INR21700P45B_1.4_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf); exemplo de condições distintas de carga e descarga.
- [Controle e componentes](notas/controle_e_componentes.md), [reserva e proteção](notas/reserva_e_protecao.md), [metodologia W016](modelo/README.md), [contrato da cápsula](contrato_capsula.json) e [plano de ensaios](plano_ensaios.csv).

**Estado de engenharia:** arquitetura funcional e critérios propostos, cálculos condicionais executados, fontes e dados preservados. A demonstração de um agente específico continuamente ativo após perda do corpo permanece o próximo resultado experimental a produzir.
