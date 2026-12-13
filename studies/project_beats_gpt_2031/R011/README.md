# Project Beats GPT 2031 — R011

## Reserva lógica em um executor e limites da proteção de serviço

**13 de dezembro de 2026.** Continuidade da R010, commit `8bf133d6cd838c4588a757b9249553a480789c6d`. Rodadas anteriores preservadas.

**Resultado central:** no modelo, um executor único com reserva lógica preservou as mesmas 300 tarefas rápidas de exploração que a partição em dois executores nas cargas 1,25× e 1,5×. A cessão de capacidade ociosa permitiu avançar mais trabalho cerebral. Em 2×, a própria reserva rápida tornou-se insuficiente, e ambas as políticas reservadas deixaram de cumprir todos os 300 prazos rápidos. A proteção observada depende da carga e da capacidade; não equivale à sobrevivência após perda de um processador físico.

Esta rodada responde à lacuna deixada pela comparação R010: quanto do benefício observado com a divisão de funções provém da reserva de capacidade, e quanto ainda exige demonstrar uma vantagem da separação física? Os dois agentes funcionais permanecem no desenho; a pergunta trata de como seus trabalhos utilizam os recursos.

## 1. Comparação executada

Foram simulados **12 cenários**: três políticas × quatro multiplicadores de trabalho. Cada cenário dura 10 segundos virtuais e libera 691 tarefas, totalizando **8.292 tarefas, 24.000 passos e 21.880 segmentos de execução**. Os modos, chegadas, períodos, prazos e cancelamento na troca de modo são os mesmos da R010.

| Política | Recursos abstratos | Regra principal |
|---|---|---|
| `SINGLE_EDF` | Um executor de 500 unidades/s | Escolhe o prazo absoluto mais próximo, conservando tarefas vencidas |
| `SPLIT_FIXED` | Canais de 360 e 140 unidades/s | Partições independentes para cérebro e função rápida, sem cessão |
| `SINGLE_RESERVED_BORROW` | Um executor serial de 500 unidades/s | Quotas por papel, seguidas de cessão de capacidade ociosa |

O orçamento total é **25 W hipotéticos em todos os casos**, convertido pela relação assumida de 20 unidades de trabalho por segundo por watt. Em 10 segundos, a energia computacional contábil é sempre **0,06944444 Wh**. A rodada não ajustou frequência, potência ou escalonador de nenhum dispositivo.

As cargas 1×, 1,25×, 1,5× e 2× multiplicam o trabalho de cada tarefa. As chegadas e os prazos permanecem iguais. Tarefas vencidas continuam na fila; o cancelamento ocorre na mudança de modo. Os resultados contam conclusões atrasadas, cancelamentos e pendências separadamente. Nenhuma tarefa interrompida recebe crédito de conclusão.

## 2. Como a nova política usa apenas um executor

Cada janela de 5 ms dispõe de **2,5 unidades de trabalho**. A política reserva até 0,7 unidade para a função rápida e até 1,8 unidade para o cérebro. Na taxa única de 500 unidades/s, isso corresponde a **1,4 ms + 3,6 ms**, totalizando os mesmos 5 ms disponíveis.

O serviço acontece em sequência: primeiro a quota rápida, depois a cerebral e, se houver capacidade não utilizada por um papel sem trabalho pendente elegível, essa sobra pode ser cedida ao outro. Cada etapa começa no instante em que a anterior termina. Não há crédito acumulado entre janelas nem execução simultânea dos dois papéis nesse controle.

O arquivo `segmentos_completos.csv` registra o recurso, a tarefa, início, fim, taxa, trabalho servido, classe de serviço e eventual doador. Isso permite verificar a serialidade diretamente nos registros, em vez de inferi-la a partir do nome da política. As quotas são permissões de serviço dentro do modelo, não reservas elétricas físicas.

## 3. Prazos por função

### Exploração: tarefas rápidas concluídas no prazo

| Carga | EDF único | Partição fixa | Reserva lógica serial |
|---|---:|---:|---:|
| 1× | 300/300 | 300/300 | 300/300 |
| 1,25× | 152/300 | 300/300 | 300/300 |
| 1,5× | 22/300 | 300/300 | 300/300 |
| 2× | 11/300 | 0/300 | 0/300 |

Na carga nominal, todas as políticas também concluem as 30 tarefas cerebrais de exploração no prazo. Nas três sobrecargas, nenhuma conclui essas 30 tarefas cerebrais no prazo. Assim, preservar coordenação rápida não significa manter o planejamento dentro de sua exigência original.

### Contagem global, incluindo serviço interrompido

| Carga | Prazos não atendidos: EDF | Partição fixa | Reserva lógica |
|---|---:|---:|---:|
| 1× | 0/691 | 0/691 | 0/691 |
| 1,25× | 178/691 | 30/691 | 30/691 |
| 1,5× | 308/691 | 30/691 | 30/691 |
| 2× | 319/691 | 330/691 | 330/691 |

A contagem agregada é dominada pelo papel que libera tarefas com maior frequência. Os dados por papel são indispensáveis para interpretar o serviço. Na carga 2×, o EDF sem reserva preserva 11 prazos rápidos que as políticas reservadas perdem. Ao mesmo tempo, as políticas reservadas processam maior quantidade total de trabalho rápido, mas fora dos prazos. Trabalho executado e trabalho entregue a tempo precisam permanecer como métricas distintas.

## 4. Cessão melhora aproveitamento, sem corrigir todos os prazos

Durante exploração em 1,25×, a partição fixa entrega **1.080 unidades cerebrais**, concluindo 27 tarefas atrasadas e cancelando três na mudança de modo. A reserva lógica entrega **1.162,5 unidades cerebrais**, concluindo 29 atrasadas e cancelando uma. As **82,5 unidades adicionais** vêm da parcela rápida que ficou ociosa depois de atender às suas tarefas.

Na carga 1,5×, o serviço cerebral cresce de **1.080 para 1.095 unidades**. São 15 unidades adicionais, mas a contagem permanece em 22 conclusões atrasadas e oito cancelamentos. A melhora ocorreu no trabalho parcial; não apareceu como duas tarefas novas concluídas, nem restaurou seus prazos.

Em 2×, ambos os papéis mantêm demanda suficiente para ocupar suas quotas. Não há sobra na exploração que elimine a insuficiência da reserva rápida. O resultado desfavorável permanece integralmente nos arquivos.

## 5. A conta de capacidade explica a fronteira

O cálculo independente em `notas/capacidade_analitica.csv` usa `trabalho / período × multiplicador`. Na exploração nominal, o cérebro exige 32 unidades a cada 100 ms, e a função rápida exige 0,9 unidade a cada 10 ms.

| Carga | Cérebro, unidades/s | Função rápida, unidades/s | Total, unidades/s | Reserva rápida |
|---|---:|---:|---:|---:|
| 1× | 320 | 90 | 410 | 140 unidades/s |
| 1,25× | 400 | 112,5 | 512,5 | 140 unidades/s |
| 1,5× | 480 | 135 | 615 | 140 unidades/s |
| 2× | 640 | 180 | 820 | 140 unidades/s |

Em 1,25×, a demanda total já supera as 500 unidades/s disponíveis, mas a rápida ainda cabe nas 140 reservadas. Em 1,5×, restam somente 5 unidades/s de folga nessa reserva. Em 2×, a demanda rápida de 180 unidades/s excede sua parcela; com o cérebro também congestionado, não há sobra para suprir a diferença.

Essas são condições contínuas de capacidade. Sozinhas, não garantem cada prazo sob uma política discreta, preempção ou custos de implementação. A verificação de prazos vem dos segmentos e tarefas efetivamente simulados. O modelo não inclui overhead de troca de contexto, memória, comunicação entre processos, interrupções ou execução não preemptível de aceleradores.

## 6. O que muda na decisão arquitetural

O resultado amplia as alternativas de realização do projeto. É possível preservar dois papéis funcionais com recursos compartilhados e reservas explícitas, ou com recursos fisicamente distintos. Nesta carga sintética, a organização do serviço explica parte relevante da proteção antes observada na partição.

Separar hardware continua sendo uma hipótese importante para limitar domínios de falha, disponibilizar interfaces locais ou operar um controle independente. Essa hipótese precisa de sua própria evidência. Um único processador com duas quotas continua compartilhando processador, escalonador e dependências. A perda desse recurso elimina ambas as parcelas.

Também permanecem as obrigações da R010: uma tarefa possuir capacidade de execução não torna válido um comando vencido, uma configuração corporal antiga ou uma autoridade revogada. A rede e o escalonador foram ensaiados separadamente; não houve validação integrada de ponta a ponta entre inferência, contrato, driver e atuador.

O requisito de persistência do agente exige executor funcional, contexto e capacidade de perceber e responder. Esta simulação não executou inferência nem promoveu o cerebelo a substituto cerebral. A perda do módulo cerebral nas alternativas de bíceps da R009 continua sendo uma lacuna de disponibilidade.

Como referência primária distinta, o Linux documenta SCHED_DEADLINE com EDF e CBS, parâmetros de execução, período e prazo, e controle de admissão. O nosso modelo de quotas de 5 ms não implementa esse mecanismo e não herda suas garantias. Não houve configuração de SCHED_DEADLINE na X9. A [revisão dos limites](notas/limites_reservas.md) desenvolve essa distinção.

## 7. Evidência, reprodução e passagem para X9

As duas políticas anteriores reproduziram **4.146 tarefas e 12.000 passos** da R010 nas três cargas comuns, sem discrepância nos campos comparados. Os oito arquivos de entrada foram preservados com hashes. Quinze verificações internas cobrem capacidade, serviço, serialidade, quotas, cessão, ausência de crédito acumulado, energia e inclusão de tarefas interrompidas. O tempo de CPU observado dos laços foi **2,198034461 s**, sem equivaler a inferência ou consumo elétrico.

A revisão independente em `revisao/` terminou com **PASS**, reconstruindo trabalho, filas, quotas, cessão e prazos a partir dos registros completos. Não encontrou sobreposição acima da tolerância numérica de 1 ns, criação de capacidade, cessão indevida ou antecipação de chegada. Não importou nem executou a política examinada. Esses valores descrevem aritmética da simulação, não resolução temporal física. O recibo da entrega identifica os resultados e hashes publicados. A reprodução usa a biblioteca padrão para simular e matplotlib para figuras, em uma cópia de trabalho; os CSVs dessa cópia serão regenerados e os tempos de CPU mudarão.

O complemento à equipe da X9 pede manter três possibilidades na comparação real: executor compartilhado com política por prazo, compartilhado com reserva de serviço e execução separada por papel. A escolha de runner, modelo, contexto e mecanismo de isolamento deverá acompanhar as medições. Os 18/7 W do simulador não são uma instrução para configurar potência física.

O pacote integral conserva todos os cenários, inclusive a falha de proteção em 2×, e as linhas de segmentos, tarefas e passos. A seleção pública é declarada em `PUBLICACAO.json`; os dados integrais e os documentos de encaminhamento ficam preservados na bancada BVG. Não houve novo UDP, alteração térmica, teste físico, inferência ou medição da X9 nesta rodada.

### Fontes e antecedentes

- [R010: orçamento e validade](https://github.com/NixEngine/gpt-agents-university/blob/8bf133d6cd838c4588a757b9249553a480789c6d/studies/project_beats_gpt_2031/R010/README.md).
- [R009: bíceps, mecânica e dependências](https://github.com/NixEngine/gpt-agents-university/blob/e7c7469be99335186bb7702825f5766518b3035f/studies/project_beats_gpt_2031/R009/README.md).
- [Linux — Deadline Task Scheduling](https://docs.kernel.org/scheduler/sched-deadline.html), referência conceitual, não implementação ensaiada.
- `reserva/resumo_papeis.csv`, `reserva/resumo_cenarios.csv`, `reserva/resultado.json` e registros completos no pacote: fontes dos resultados quantitativos próprios.
