# Project Px — mecanismos existentes e aplicação à persistência ativa R008A

Data da revisão: 13 de dezembro de 2026. Escopo: leitura estática integral de sete arquivos preservados de uma cópia do acervo. Esta rodada não executou o código, não refez as regressões e não examinou todo o projeto.

## Resultado

O Project Px já fornece implementação concreta de governança do esforço computacional, recuo diante de falha, contenção de tarefas e registro das decisões. A R008 pode aproveitar esses mecanismos e contratos. A adaptação à cápsula física exige definir quais tarefas podem ser interrompidas e quais funções constituem o agente mínimo que deve continuar efetivamente ativo. Os arquivos lidos não demonstram, por si, a integração desse núcleo com alimentação, sensores, atuadores, plataforma ARM/NPU e isolamento da perda do corpo.

“Implementado” abaixo significa presença observada na implementação examinada; não significa qualificação da roupagem nem execução validada nesta rodada.

## O que existe

| Capacidade | Evidência examinada | Estado e utilidade para a R008 |
|---|---|---|
| Ajustar esforço conforme ganho e custo temporal | SBE em control.hpp e control.cpp | Implementação existente. Mantém histórico de ganho, amplia ou conserva orçamento e devolve decisões de parada/rollback. Um envelope violado para o agendador, que só volta mediante reset explícito. Pode governar tarefas expansíveis. |
| Reduzir carga sob pressão | Homeostasis::tick | Implementação existente. Usa EWMA, histerese e PID com anti-windup; reduz profundidade de rotas, esforço de busca, tamanho do conselho e concorrência. A implementação produz parâmetros/decisões; a aplicação em todos os consumidores do projeto não foi rastreada nesta rodada. |
| Reagir localmente | Homeostasis::reflex_check | Implementação existente. Erro ou latência alta devolve DegradeToFast; ambiguidade alta devolve PromoteToDeep. Em emergência energética, a promoção precisa respeitar o orçamento do núcleo. |
| Orçar subsistemas | TokenBucket | Implementação existente de crédito/reposição. Útil para limitar trabalho opcional; não equivale a um medidor de Wh. |
| Identificar mudança de regime | CusumDetector e DiscountedBandit | Implementação existente de detecção e adaptação de estimativas. Pode apoiar resposta contextual; não substitui limiares físicos independentes. |
| Rejeitar trabalho antes de iniciá-lo | ExecutionSupervisor e evaluateBeforeStart | Implementação existente para Windows/Qt. Verifica amostra válida, memória disponível e vagas por fila de admissão. |
| Conter recursos do worker | Job Object e evaluateAfterStart | Implementação existente: teto de memória, um processo por worker e monitoramento de memória disponível/consumida. Não é cota física de potência ou temperatura. |
| Escalonar a interrupção | stop, temporizador de carência e closeWorker | Implementação existente: registra pedido de parada, aguarda carência e encerra apenas o processo worker sob sua posse. |
| Preservar rastreabilidade | recibos, estados, hashes e observações | Implementação existente de registros. Guarda o que ocorreu sem converter hash em identidade, autoridade ou comprovação externa. |
| Saúde elétrica/térmica | Vitals recebe bateria e temperatura | Interface existente de telemetria. Os caminhos Homeostasis::within_envelope e tick examinados não usam bateria ou temperatura para decidir. Integração com BMS, sensores e proteção física permanece trabalho de adaptação no escopo lido. |
| Agente efetivamente ativo após perder o corpo | Não demonstrado pelos sete arquivos | Requisito de integração R008. Deve ser verificado com inferência, percepção mínima, memória de trabalho e comunicação operantes na cápsula. |

Fontes: [PX1]–[PX7], identificadas ao final.

## Desligamento progressivo e núcleo protegido

Há dois tipos de controle existentes que convém preservar: reduzir esforço de funções que ainda podem continuar e interromper tarefas que extrapolaram seu envelope. O SBE devolve uma decisão e mantém estado; esse retorno não executa sozinho um rollback físico ou restaura a memória de um agente. No supervisor desktop, a interrupção alcança um processo real sob sua posse.

A sequência de parada do supervisor tem uma limitação explicitamente declarada no próprio código e no contrato: o protocolo cooperativo está disponível, mas o worker de produção não consulta o pedido durante uma operação síncrona. A carência pode permitir a saída de workers cooperativos; depois dela, existe encerramento forçado do worker próprio. A existência desse fallback é concreta; não se deve descrevê-lo como cancelamento cooperativo já implementado no worker de produção.

Para a R008, o processo que realiza o agente mínimo e vigilante precisa ter domínio protegido. Ele não deve ser inserido indiscriminadamente no grupo de workers canceláveis. Encerrar buscas extensas, planejamento pesado, geração não essencial e trabalho de outros subsistemas pode conservar recursos do núcleo. Encerrar o próprio processo do agente e deixar apenas um registro para reiniciar depois atende a retomada, mas deixa de cumprir persistência ativa durante o intervalo.

Uma implementação futura deve identificar dependências que também são vitais: a percepção mínima, a memória necessária ao estado corrente, o temporizador, a comunicação e o controle térmico/energético da cápsula. A reserva de recursos precisa cobrir esse conjunto, e o supervisor de tarefas opcionais deve respeitar esse piso.

## Mapeamento proposto para o regime emergencial

| Etapa funcional R008 | Reaproveitamento Px | Integração necessária |
|---|---|---|
| Operação normal | SBE e homeostase ajustam profundidade e concorrência | Receber orçamento energético e envelope térmico verificados. |
| Pressão energética crescente | Reduzir trabalho opcional; rejeitar novas tarefas caras | Distinguir tarefas vitais de opcionais e preservar recursos mínimos do agente. |
| Emergência declarada | Supervisor interrompe workers opcionais; telemetria registra a decisão | Ordem de desligamento por dependências, confirmação de alimentação e política que impeça promoções custosas acima do piso disponível. |
| Perda do corpo | Conservar governança local no domínio sobrevivente | Computação, sensores mínimos, memória, rádio, energia e controle térmico próprios na cápsula. |
| Aguardar suporte | Responder e perceber dentro do envelope mínimo | Medir latência e consumo reais do agente/modelo escolhido. Uma tarefa observacional finita ou um watchdog isolado não demonstra vigilância contínua do agente. |
| Recuperar capacidade | SBE exige reset explícito após parada; registros ajudam a reentrada | Retorno gradual, checagem de energia/temperatura, autenticação dos módulos e restauração das funções necessárias sem apagar a distinção entre atividade contínua e retomada. |

Essa ordem é proposta de integração. Os arquivos lidos não implementam a sequência física completa de desligamento dos membros, barramentos e reservas da R008.

## Pontos concretos a resolver antes da ligação com a roupagem

1. **Temperatura negativa:** Vitals::set_resources converte temperatura multiplicada por mil para uint32_t, e o campo atômico é sem sinal. Essa representação não comporta valores negativos. A interface de sensores para ambiente polar precisa de representação assinada ou outra codificação explícita, limites e validação. Não se deve pressupor que passar diretamente −40 °C já produza telemetria válida.
2. **Unidades de CPU:** o parâmetro se chama cpu_pct, enquanto cpu_max tem padrão 0,80. É necessário fixar se a origem entrega fração ou porcentagem. A revisão não percorreu os chamadores e, por isso, não conclui que haja erro em execução.
3. **Telemetria e decisão:** receber bateria/temperatura não implica usá-las para proteção. A política examinada toma decisões por latência, profundidade, CPU, memória, erro e ambiguidade. Os limites físicos, validade da amostra, perda do sensor e reação independente devem ser integrados explicitamente.
4. **Portabilidade:** o supervisor lido usa APIs Windows e Qt. Reutilizar contratos e lógica em outra plataforma exige backend e validação equivalentes; copiar o código não demonstra portabilidade para MCU ou SoC ARM.
5. **Atividade contínua:** o README dessa cópia identifica execução GPU/VR/ARM/TPU/Axion como ainda não integrada. Isso restringe o que este snapshot comprova; não afirma inexistência de implementações em outras cópias ou versões.
6. **Critério de aceitação:** nenhuma duração de sobrevivência foi inferida de nomes de estados ou de hashes. A continuidade deve ser demonstrada com o agente em execução, estímulos externos, respostas, orçamento térmico/energético e falhas simuladas do domínio corporal.

## Versão e confiança da evidência

A reentrada de 13 de setembro de 2026 declara que o checkout não tinha metadados Git na raiz e usa tamanhos/SHA-256 como referência de versão. Quatro arquivos recuperados nesta rodada coincidem com os hashes da reentrada: execution.cpp, execution.hpp, README e o contrato de limites. O documento de reentrada relata três regressões aprovadas em 40,12 s. Esse resultado é histórico declarado pelo documento; não foi reproduzido aqui.

O tamanho atual listado de test_execution.cpp difere do tamanho registrado nessa reentrada. O teste não foi baixado nem lido nesta rodada. Por isso, a concordância dos quatro originais não é usada para certificar que toda a árvore atual corresponde ao mesmo snapshot histórico.

Foram preservados sete originais, com conferência individual de tamanho e SHA-256 contra os metadados do acervo. As leituras foram integrais nesses sete arquivos. A descoberta global e algumas listagens de pastas foram parciais; não há conclusão de exaustividade sobre todas as cópias do Project Px.

## Fontes examinadas

- [PX1] control.hpp — interface do SBE, sensores Vitals, Homeostasis, TokenBucket, estados e configurações.
- [PX2] control.cpp — implementação integral dos controladores, sensores, decisões e serialização.
- [PX3] execution.hpp — interface do supervisor, políticas, estados e observações.
- [PX4] execution.cpp — implementação integral do supervisor desktop e contenção dos workers.
- [PX5] CONTROLLED_EXECUTION_LIMITS_CONTRACT_R1.md — contrato implementado e limites declarados.
- [PX6] PX_CONTROLLED_EXECUTION_REENTRY_20260913.md — estado histórico, hashes e regressões declaradas.
- [PX7] README.md — escopo e situação de integração da cópia examinada.

Os originais e seus localizadores permanecem no conjunto privado de evidências. Esta nota contém síntese autoral, sem identificadores privados.

