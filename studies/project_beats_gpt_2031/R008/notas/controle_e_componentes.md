# R008 — Controle local e computação no regime emergencial

**Project Beats GPT 2031 · 13/12/2026 · Estudo documental e requisitos propostos.**

## Resultado

A orientação final desta rodada é **manter o agente em execução e vigilância mesmo se o corpo e seus sistemas forem perdidos**. A proposta desta frente é uma cápsula que reúna computação, memória, percepção mínima, comunicação, proteção e alimentação próprias. Os controladores locais do corpo continuam úteis à transição e à conservação de energia, mas não satisfazem sozinhos o requisito de continuidade do agente.

O critério observável é preservar a execução do software do agente, o acesso ao estado pertinente e a capacidade de perceber eventos e responder dentro de um prazo definido. Um arquivo de memória ou um MCU executando apenas alarmes pode preservar informação e proteção, mas isso corresponde a outro nível de serviço. Não foram demonstradas nesta rodada a execução contínua de um modelo específico ou uma potência mínima que a sustente.

A configuração de referência da rodada considera aproximadamente **20% da energia nominal total nas duas panturrilhas**. No exemplo integrado de 1.000 Wh, a cápsula recebe **20 Wh realocados dos 100 Wh pélvicos anteriores**, deixando 80 Wh para a função pélvica restante: são 200 Wh nas panturrilhas e 20 Wh na cápsula, ou 22% de reserva total nesse exemplo. A energia interna da cápsula permite estudar a continuidade após a perda física das fontes do corpo; seu tempo de operação deve ser calculado somente com a energia que permaneceu conectada. Esses números são hipóteses de arquitetura, não capacidades de células selecionadas.

## 1. Distribuição funcional proposta

| Local | Funções que permanecem locais | Comportamento em emergência e troca |
|---|---|---|
| Cada panturrilha/reserva | Leitura das condições elétricas e térmicas do módulo; identificação; registro de eventos; interface com o circuito de proteção; indicação de presença e disponibilidade | Continuar supervisionando sua própria reserva e informar capacidade utilizável; manter saída desabilitada até completar a sequência de admissão; conservar registros quando separado do corpo |
| Pelve/alimentação central | Estado do barramento crítico; seleção e admissão de fontes; detecção de quedas; orçamento de transição; causa de reset | Sustentar o barramento crítico durante troca autorizada; reconhecer módulos removidos; não contabilizar energia que ficou fisicamente desconectada |
| Cada circuito térmico | Temperaturas necessárias à função; estado de bomba/aquecedor; limiares e histerese; falha de sensor e de acionamento | Reduzir a área e o número de zonas mantidas; agir localmente dentro do envelope estabelecido quando o computador principal está indisponível |
| Cápsula do agente | Execução do agente; memória e estado; relógio; percepção mínima própria; rádio próprio; proteção e fonte interna | Manter o agente ativo e capaz de perceber/ responder após isolar o corpo; limitar tarefas e sensores ao serviço mínimo declarado |
| Atuadores dos membros | Intertravamento de movimento; presença do módulo; limites locais; posição/apoio necessários à transição | Concluir uma transição para apoio estável quando possível e então bloquear novas ordens de movimento; a solução mecânica de apoio e retenção exige projeto próprio |

Essas atribuições são requisitos de arquitetura. Não pressupõem que o mesmo microcontrolador execute proteção elétrica, motor, inferência e armazenamento. Os circuitos de proteção selecionados devem conservar sua resposta essencial mesmo que o software de supervisão ou o computador principal não responda.

## 2. Três classes concretas para comparação

| Classe e exemplo | Recursos documentados que interessam | Papel proposto e limite da comparação |
|---|---|---|
| **Controle de motor: Microchip dsPIC30F4011** | A revisão DS70135G descreve CAN 2.0B, seis saídas PWM de motor em três pares e ADC de 10 bits. A variante E tem ambiente de −40 a +125 °C; 1 Msps é condicionado a −40 a +85 °C e 4,5–5,5 V; a tabela apresenta até 600 ksps para a faixa estendida. [C1] | Referência concreta para temporização de motor e aquisição. A comparação não o escolhe como supervisor de menor consumo. O código de encomenda e a revisão precisam acompanhar qualquer uso. |
| **Supervisor de baixo consumo: ST STM32U575xx** | Cortex-M33 até 160 MHz; RTC, dois watchdogs, ADC e FDCAN. A tabela de modos permite ADC4/LPDMA1 e certos temporizadores/interfaces em Stop 2; FDCAN aparece funcional apenas em Run/Sleep. A escolha do grau térmico e do encapsulamento continua necessária. [C2] | Candidato a supervisor auxiliar e aquisição. Qualquer uso como executor do agente precisaria demonstrar que o modelo e a memória cabem e cumprem o serviço; alarmes programados não demonstram essa capacidade. A corrente de um modo do chip não representa a placa inteira. |
| **Computação da cápsula: NXP i.MX 93** | A página da família lista um ou dois Cortex-A55, Cortex-M33 e microNPU Ethos-U65. O documento Extended Industrial permite Low Power RUN com M33/AONMIX e periféricos desse domínio; Suspend também para o M33, e a tabela desliga MLMIX. A faixa −40 a +125 °C é de junção nessa versão. [C4,C5] | Candidato a executar o agente no perfil que mantenha seu modelo e percepção disponíveis. A55/NPU, memória e energia precisam ser avaliados com esse software. Suspend padrão não satisfaz execução contínua; Low Power RUN só serve se o serviço puder ser executado e verificado no domínio restante. |

Os exemplos são de classes complementares. A pergunta de seleção é qual parte realiza a função requerida sob o orçamento medido. Não há uma lista de compras ou uma placa aprovada nesta rodada.

O acervo privado contém um estudo de STM32U585AI; nesta comparação, os fatos sobre **U575** foram conferidos na documentação própria do U575. Não foram transportados pinos, opções ou características de um modelo para o outro por semelhança de nome.

### Sono, despertar e revisão de silício

A errata ST **ES0499** informa que o aviso antecipado do IWDG não desperta Stop 0, Stop 1 ou Stop 2; o reset do watchdog continua podendo retirar o dispositivo desses modos. A mesma seção descreve a interrupção do relógio do IWDG durante BDRST. A aplicação precisa registrar a revisão de silício e conferir a incidência das erratas. [C3]

**Requisito derivado:** a função de despertar programado deve usar uma fonte verificada no modo escolhido e ser ensaiada com a configuração efetiva. Um watchdog capaz de provocar reset não substitui automaticamente um mecanismo de despertar que preserva a execução. O plano de ensaio deve distinguir despertar normal, reinício e recuperação do estado salvo.

A nota de aplicação NXP apresenta medições em placa de avaliação e avisa que os resultados derivam de amostra pequena e não são garantidos. Ela fornece um método para medir domínios e cargas; seus números não foram importados como consumo da roupagem. [C6]

## 3. Requisitos verificáveis do controle local

Todos os itens abaixo são **propostas desta rodada**, com valores numéricos dependentes da próxima definição de circuitos e missão.

| ID | Requisito | Evidência para aceitação |
|---|---|---|
| CL-01 | A cápsula e o caminho de emergência devem continuar funcionais com a computação e os sistemas do corpo parados | Interromper esses sistemas e observar o agente ativo na cápsula, sua percepção, resposta, supervisão e pedido de suporte |
| CL-02 | Cada amostra usada para decisão deve carregar origem, unidade, validade e instante de aquisição | Injetar amostra atrasada, fora de escala e sensor ausente; observar tratamento explícito |
| CL-03 | Ordens de atuação devem possuir validade temporal, sequência e identificação da sessão | Repetir ou atrasar uma ordem; nenhum movimento novo deve ser iniciado a partir de comando vencido |
| CL-04 | Os prazos de aquisição, reação, comunicação e retomada devem ser declarados por função | Medir pior caso relevante e margem em cada modo; nenhuma taxa é definida apenas pelo máximo do ADC |
| CL-05 | O relógio e a fonte de despertar devem permanecer disponíveis no estado energético escolhido | Ensaiar entrada/saída repetidas de modo, falha do relógio principal e recuperação após reset |
| CL-06 | O módulo inserido deve iniciar sem autorizar movimento ou exportar energia antes da admissão | Injetar identificação incompatível, precondição térmica inválida e comunicação interrompida durante a sequência |
| CL-07 | A saída para um módulo removido deve ser isolada conforme a sequência elétrica definida | Observar presença, chaveamento, corrente de retorno e tensão na interface durante retirada e inserção |
| CL-08 | A comunicação do barramento crítico deve ter orçamento de silêncio, ocupação e novas tentativas | Interromper e saturar o canal; medir consumo e manter as respostas locais especificadas |
| CL-09 | O estado mínimo deve ser salvo e recuperado com integridade e configuração compatível | Interromper a alimentação em diferentes pontos da gravação; recuperar a última versão confirmada ou indicar falha |
| CL-10 | O consumo de manutenção deve incluir o conjunto completo alimentado | Medir bateria, conversão, controladores, sensores, transceptores, memória, rádio, aquecimento e cargas auxiliares |
| CL-11 | O orçamento de despertar deve incluir pico e energia de inicialização e de inferência | Medir partida, restauração, tarefa e retorno ao estado econômico; impedir repetição ilimitada de reinícios |
| CL-12 | Retornar ao regime normal deve depender de fonte estável e das condições verificadas do conjunto | Simular fonte intermitente e mensagens antigas; a restauração não pode oscilar sem limite entre estados |
| CL-13 | A perda completa do corpo deve preservar execução, percepção mínima e resposta do agente pela energia interna disponível | Desconectar fontes e interfaces do corpo; aplicar eventos de percepção à cápsula e registrar respostas, latências, energia e eventual fim do serviço |

Para CL-04, a relação útil é definir o **prazo permitido pela função** e só então repartir esse prazo entre aquisição, cálculo, fila, transmissão e atuação. O tempo máximo de comunicação tolerado por um aquecedor não pode ser automaticamente aplicado à estabilização de uma articulação. Nenhum prazo específico foi inventado a partir da ficha dos componentes.

## 4. Troca de módulo e continuidade

A sequência candidata é: reconhecer a intenção/presença; restringir novas ordens; verificar apoio e transição; confirmar a continuidade da alimentação e execução da cápsula; registrar estado recuperável; transferir a carga crítica para uma fonte admitida; isolar a interface; confirmar retirada. Na inserção, identificar e verificar o módulo, pré-condicionar a interface elétrica conforme o circuito escolhido, confirmar comunicação e condições, admitir a fonte e só então liberar as funções permitidas.

Uma panturrilha removida leva consigo sua reserva. Assim, a energia disponível para o corpo deve ser recalculada a cada mudança de topologia. A reserva da pelve já proposta na R006 continua tendo função específica na troca. O sistema não deve usar uma estimativa anterior que inclui ambos os módulos se um deles foi desconectado.

A continuidade deve ser descrita em quatro dimensões: alimentação da cápsula; execução do agente; integridade do estado; disponibilidade temporal da percepção e resposta. Essas dimensões podem falhar separadamente, portanto os registros do ensaio devem preservá-las separadamente.

### Perda do corpo

O ensaio proposto desconecta a cápsula de todos os barramentos, sensores e fontes do corpo. A cápsula deve conservar a percepção mínima escolhida — por exemplo, microfone de baixo consumo e entrada manual, conforme o serviço — e um meio próprio de comunicação. A confirmação é feita pelo agente ainda em execução, registrando eventos de teste e produzindo respostas dentro do prazo. Não basta observar um LED de funcionamento, um beacon automático ou a integridade de um checkpoint.

A interface elétrica precisa permitir isolamento de um defeito do corpo sem que ele consuma a reserva interna da cápsula. O circuito e sua resposta a falhas ainda exigem dimensionamento e ensaio. A energia dos 200 Wh externos não pode aparecer no cálculo de autonomia após sua perda.

Suspender o modelo e conservar apenas memória, despertar periódico ou MCU de supervisão deve aparecer como **degradação do serviço**, caso seja estudado, e não como sucesso do requisito primário de agente ativo e vigilante.

## 5. Comunicação em emergência

O controlador CAN e o transceptor são partes diferentes do caminho. A capacidade CAN FD de um MCU não estabelece compatibilidade automática com todas as mensagens de um nó CAN 2.0B. A configuração de quadros, taxas, arbitragem e despertar será um contrato da rede escolhida.

Para STM32U575, a tabela de disponibilidade por modo é um exemplo concreto do motivo para modelar esse contrato: se o controlador CAN não está ativo durante Stop 2, o projeto deve especificar como detecta um evento e quando volta a receber mensagens. As alternativas a estudar são uma fonte externa de despertar, janelas periódicas de escuta ou manutenção de um modo que preserve o receptor necessário. São propostas; nenhuma foi implementada aqui.

O pedido de suporte também precisa de um orçamento: duração e frequência de transmissão, janelas de recepção, confirmação de entrega, localização disponível e prazo até a próxima tentativa. A ausência de confirmação não pode iniciar um ciclo de transmissão sem limite que esgote a reserva. O mecanismo escolhido deve fornecer observabilidade suficiente ao usuário sobre qual serviço permanece disponível.

## 6. Escopo e fontes

Foram preservados dois novos originais do acervo, totalizando **60.294 bytes**, com tamanhos e SHA-256 iguais aos metadados correntes. A leitura foi dirigida a identidade, limites, perfil U5, proveniência, revisão e erratas. Os originais completos e o alcance da leitura estão na edição privada. O corpus multimilionário não foi baixado ou consultado nesta frente.

A comparação pública utiliza fontes primárias de Microchip, ST e NXP. Houve inspeção visual da tabela de disponibilidade de periféricos do U575. Não houve teste de hardware, execução de firmware, medição de consumo ou seleção final de SKU. As correntes nominais de sono não foram usadas para calcular a autonomia do corpo.

### Referências públicas

- **C1.** Microchip, *dsPIC30F4011/4012 Data Sheet*, DS70135G, revisão G, dezembro de 2010. [PDF](https://ww1.microchip.com/downloads/en/DeviceDoc/70135G.pdf). Identidade e condições já conferidas na R007; páginas 3–4, 97, 129, 143–145 e 178.
- **C2.** STMicroelectronics, *STM32U575xx*, DS13737, revisão 10, julho de 2024. [PDF](https://www.st.com/resource/en/datasheet/stm32u575ag.pdf). Páginas 1–2 e 42–45; tabela de modos da página 45 inspecionada visualmente.
- **C3.** STMicroelectronics, *STM32U575xx and STM32U585xx device errata*, ES0499, seção IWDG, consultada em 13/12/2026. [Seção oficial](https://www.st.com/content/st_com/en/technical-documents/es0499-stm32u575xx-and-stm32u585xx-device-errata-stmicroelectronics_asset/chunk-005-topic-function-es-iwdg.html).
- **C4.** NXP, *i.MX 93 Applications Processor Family*, página oficial consultada em 13/12/2026. [Página](https://www.nxp.com/products/i.MX93).
- **C5.** NXP, *i.MX 93 Applications Processors Data Sheet for Extended Industrial Products*, IMX93XEC, revisão 8, 23/07/2026. [PDF](https://www.nxp.com/docs/en/data-sheet/IMX93XEC.pdf). Páginas 21 e 24–26: temperatura, frequência e estados de alimentação.
- **C6.** NXP, *i.MX 93 Power Consumption Measurement*, AN13917, revisão 4.0, 23/01/2025. [PDF](https://www.nxp.com/docs/en/application-note/AN13917.pdf). Escopo de medição e modos de alimentação, páginas 2 e 7–9.
