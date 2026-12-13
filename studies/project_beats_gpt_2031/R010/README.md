# Project Beats GPT 2031 — R010

## Validade durante o uso e comparação sob o mesmo orçamento

**Data:** 13 de dezembro de 2026. **Continuidade:** R009, commit `e7c7469be99335186bb7702825f5766518b3035f`. **Estado:** ensaios de software concluídos neste executor; resultados da bancada X9 e ensaios de atuadores permanecem pendentes de retorno dos operadores.

Esta rodada resolve duas perguntas concretas surgidas na R009. A primeira é se um comando válido na chegada permanece autorizado durante todo o intervalo em que influencia o controle. A segunda é se a vantagem energética atribuída à separação funcional entre cérebro e cerebelo continua aparecendo quando um executor compartilhado recebe exatamente o mesmo orçamento.

Os resultados mudam a interpretação do projeto. A política revisada retirou referências vencidas em todos os intervalos numéricos examinados. Na carga nominal, um executor compartilhado também cumpriu todos os prazos com a mesma energia hipotética da partição dinâmica. Sob sobrecarga, a reserva de capacidade para a função rápida apresentou utilidade específica. A arquitetura passa a ser avaliada por continuidade de serviço, isolamento de funções e condições de falha, além da contabilidade energética.

As evidências anteriores permanecem intactas. O pacote integral desta rodada contém códigos, configurações, entradas utilizadas, todos os registros e resumos, figuras, revisão independente e manifesto SHA-256. A seleção pública no Git é identificada em `PUBLICACAO.json`; os dados experimentais completos ficam no pacote integral da bancada BVG.

## 1. O que foi executado

| Frente | Execução preservada | Natureza da evidência |
|---|---|---|
| Transporte | Uma realização de 16 s, três processos próprios, UDP em `127.0.0.1`, 800 emissões | Comunicação e horários reais neste executor; perdas e demais perturbações deliberadas |
| Controle | Mesmas recepções aplicadas a três políticas; 11.856 intervalos | Reprodução causal e planta numérica |
| Fronteiras | Vencimento e troca de configuração no interior de um tick de 5 ms | Dois casos determinísticos, sem repetir a rede |
| Revisão | 745 recepções, 2.235 decisões reproduzidas e todos os intervalos | Auditoria independente sem importar a política examinada |
| Escalonamento | Cinco políticas × três cargas; 30.000 passos e 10.365 tarefas | Trabalho e potência assumidos; nenhum modelo de linguagem executado |
| X9 e roupagem | Solicitação nominativa com procedimento finito e contrato de retorno | Publicação da solicitação, ainda sem evidência de execução recebida |

Os tempos de CPU dos programas são observações do executor desta conversa. As potências de 25 W ou dos modos dinâmicos são entradas de modelos. Uma grandeza não substitui a outra.

## 2. Rede: a validade precisa acompanhar a referência ativa

### O problema preservado da R009

A R009 já rejeitava comandos atrasados na chegada e verificava várias condições locais durante seu replay. Entretanto, um comando admitido com TTL de 100 ms podia continuar retido até o watchdog de 150 ms contado a partir do recebimento. A auditoria daquele registro encontrou **100,503160 ms de uso vencido**, apesar de não haver admissões semanticamente inválidas na política protegida.

Isso diferencia duas propriedades: aceitar somente mensagens válidas e usar somente referências ainda válidas. O primeiro resultado não demonstra o segundo. O tempo decorrido desde o recebimento também não substitui o vencimento absoluto definido na emissão.

### Política revisada

`rede/politica.py` concentra a lógica utilizada pela recepção e pela reprodução causal. O contrato retido preserva sessão, domínio de relógio, emissor, destinatário, sequência, emissão, vencimento, geração do corpo, geração e permissão da autoridade, modos permitidos, tipo de comando e referência finita.

A política `strict_contract_during_use` verifica o contrato ao admitir e ao utilizar a referência. Quando encontra uma condição invalidante, registra a retirada do contrato. Uma mensagem rejeitada não renova o watchdog nem reativa o contrato retirado; uma nova admissão é necessária. Os intervalos são representados por nanossegundos inteiros e convenção semiaberta `[início, fim)`. Um intervalo pode terminar exatamente no vencimento, mas não atravessá-lo mantendo a referência remota.

As divisões do replay incluem recepções, vencimentos, watchdog e mudanças locais conhecidas. A interpretação é a de um controlador ideal orientado a esses eventos dentro do modelo. Um sistema físico ainda terá latências de detecção, escalonamento, comunicação e atuação a medir.

### Resultado da realização R010

Foram enviados 800 comandos. O proxy injetou 75 perdas e 20 duplicações, resultando em **745 recepções**, reconciliadas com os encaminhamentos e ACKs. Os três processos terminaram com status zero. Cada política utilizou exatamente essas mesmas recepções.

| Política | Admitidas | Admitidas com violação semântica | Uso remoto inválido no replay |
|---|---:|---:|---:|
| Apenas sequência, mantendo a última referência | 683 | 304 | 7,613172751 s |
| Controle equivalente ao replay R009 | 379 | 0 | 100,573974 ms |
| Contrato revalidado durante o uso | 379 | 0 | 0 ns |

O controle legado e a revisão admitem as mesmas 379 mensagens. A diferença aparece depois, quando a validade termina. O valor de 100,573974 ms pertence à nova realização; não substitui os 100,503160 ms observados na R009.

Os motivos de violação podem se sobrepor. Por exemplo, uma referência pode ter modo inadequado e tipo de exploração proibido durante a emergência. O total da tabela conta a união dos intervalos inválidos; somar indiscriminadamente as durações por motivo duplicaria exposição.

### Troca do corpo enquanto o comando ainda está fresco

O evento de mudança de geração foi colocado em **7,007 s**, no interior de um tick. A referência de sequência 350 chegou efetivamente em **7,000319420 s** e venceria em **7,100071100 s**. Portanto, no momento da troca ainda restavam **93,0711 ms de TTL**, e a chegada havia ocorrido **6,68058 ms antes**.

O replay revisado retirou a referência em 7,007 s. O replay legado também protegeu essa mudança, pois já verificava a geração durante o uso. O controle de sequência isolada continuou utilizando a geração antiga. Assim, esta rodada amplia a cobertura do teste e preserva corretamente qual proteção já existia; o ganho novo frente ao replay legado aparece principalmente na expiração do contrato.

Os dois casos determinísticos complementam o registro real: um TTL vence no interior de um intervalo de 5 ms; uma referência fresca atravessa a troca de geração, sem interrupção de rede anterior que esconda o problema. A auditoria independente confirmou que o serviço válido anterior à fronteira foi mantido e que os intervalos posteriores não conservaram uso remoto inválido.

### Planta e interpretação física

Na planta torsional simplificada, o erro RMS foi **0,268803 rad** no controle de sequência, **0,210427 rad** no legado e **0,206770 rad** na revisão. O trabalho mecânico positivo foi, respectivamente, **2,114610 J**, **1,003808 J** e **0,991291 J**. As fases estão preservadas separadamente em `comparacao_por_fase.csv`.

Essas métricas descrevem a planta numérica e dependem dos torques, da referência e do retorno local escolhidos. Não representam consumo de bateria, custo de inferência, equilíbrio de uma roupagem completa ou sucesso de um motor real. A inércia também pode manter movimento depois que a referência foi retirada: movimento residual e uso ativo de um comando são propriedades diferentes.

O transporte foi real; a planta e as mudanças locais foram modeladas. O relógio monotônico é compartilhado por processos do mesmo host. Sincronização entre computadores, autenticação de mensagens, parsing hostil e Ethernet física ficaram fora do ensaio. Os pacotes são gerados pelo próprio harness e seguem seu esquema. ACK significa recepção e decisão de admissão, sem comprovação física de atuação.

## 3. Dois papéis: comparar com o mesmo recurso disponível

### Controle acrescentado

A R009 comparava uma partição com potência variável por modo a executores com 25 W constantes. A R010 acrescenta `SINGLE_EDF_DYNAMIC`: um único executor que escolhe a tarefa pelo prazo mais próximo, recebendo em cada passo exatamente a soma dos orçamentos do split dinâmico.

| Modo | Total dinâmico | Cérebro no split | Cerebelo no split |
|---|---:|---:|---:|
| Marcha | 6,900 W | 4,025 W | 2,875 W |
| Exploração | 23,175 W | 18,000 W | 5,175 W |
| Parado vigilante | 1,700 W | 1,500 W | 0,200 W |
| Emergência | 1,700 W | 1,500 W | 0,200 W |

O mapa de capacidade continua hipotético e linear, com 20 unidades de trabalho por segundo por watt. O termo dinâmico indica mudança entre os modos, não adaptação automática à sobrecarga. Na varredura, somente o trabalho por tarefa aumenta; orçamento, chegadas e prazos permanecem fixados.

Em carga 1×, tanto `SPLIT_DYNAMIC` quanto `SINGLE_EDF_DYNAMIC` atendem **691/691 tarefas no prazo**, integrando **0,02695139 Wh** em 10 segundos virtuais. A energia assumida dos controles de 25 W é **0,06944444 Wh**. A redução contábil de 61,19% é reproduzida no executor compartilhado: ela decorre do orçamento escolhido e não demonstra vantagem energética da distribuição física dos processadores.

### Sobrecarga e serviço perdido

| Política | Prazos não atendidos em 1× | Em 1,25× | Em 1,5× |
|---|---:|---:|---:|
| Fila única FIFO, 25 W | 255 | 366 | 389 |
| Executor único EDF, 25 W | 0 | 178 | 308 |
| Partição fixa, 18 + 7 W | 0 | 30 | 30 |
| Partição dinâmica | 0 | 645 | 645 |
| Executor único EDF dinâmico | 0 | 531 | 603 |

Cada cenário libera 691 tarefas. A contagem inclui conclusões atrasadas, cancelamentos na mudança de modo e pendências ao final. Os arquivos discriminam essas categorias, inclusive se o prazo de uma tarefa cancelada já estava vencido ou apenas havia chegado. Limpar uma fila não transforma trabalho interrompido em trabalho concluído.

No orçamento dinâmico congelado, ambos os arranjos perdem grande parte do serviço quando a demanda cresce. A contabilidade mantém a mesma energia porque a potência assumida ficou fixa, enquanto os prazos deixam de ser atendidos. Essa aparente economia não mede eficiência equivalente de serviço.

### O que a partição protegeu

Durante a exploração, com 25 W totais e demanda aumentada, a partição de 18/7 W preservou **300/300 tarefas rápidas** tanto em 1,25× como em 1,5×. O EDF compartilhado preservou **152/300** e **22/300**, respectivamente. Nenhuma das duas políticas cumpriu no prazo as 30 tarefas de planejamento desses cenários.

A partição reserva capacidade para a função rápida e impede que o acúmulo cerebral a consuma. Neste EDF, tarefas vencidas continuam elegíveis e podem ter prazos absolutos anteriores aos de novas tarefas rápidas. Isso explica o comportamento observado. A implementação não possui descarte de trabalho vencido, controle de admissão, reserva lógica ou política de criticidade. Portanto, os resultados sustentam estudar isolamento de recursos, mas não demonstram que a separação física seja a única forma de obtê-lo.

A partição dinâmica também não transfere capacidade ociosa entre os papéis. A escolha entre compartilhar, reservar ou transferir capacidade deverá considerar a criticidade de cada função e seu comportamento sob falha, usando medições reais de custo, atraso e serviço útil.

![Comparação de escalonamento](dual/comparacao_margem.svg)

### Verificações e limites

As quatro políticas anteriores reproduziram exatamente **2.764 tarefas e 16 parcelas energéticas** da R009 na carga nominal. Nove verificações internas passaram, cobrindo igualdade de entradas e orçamento, conservação do trabalho, capacidade, energia, tarefas interrompidas, regras de emergência e integridade das referências.

Os laços consumiram **1,329987 s de CPU** somados no executor desta conversa. Esse tempo é uma observação do Python, separada dos 150 segundos virtuais agregados e dos watts assumidos. Não houve LLM, GPU ou alteração de frequência física. A grade térmica e as autonomias condicionais da R009 não foram recalculadas nesta rodada.

## 4. Implicações para a roupagem

Os três arranjos da R009 continuam como alternativas: referência com reserva nas panturrilhas, substituição dessa reserva por módulos nos bíceps e adição dos bíceps às panturrilhas. A troca de localização muda inércia, distribuição de calor, cabos e dependências. A R010 acrescenta requisitos de controle e de serviço a essa comparação mecânica.

Uma troca de membro deve invalidar a configuração corporal antiga, mesmo quando o último comando ainda está dentro do TTL. O subagente de coordenação precisa de capacidade e autoridade locais explicitadas. Manter uma bateria energizada ou um supervisor transmitindo sinal não demonstra que o agente principal conserva executor, contexto, percepção e resposta.

O braço cerebral da R009 continua sendo uma dependência importante: sua perda não promove automaticamente o cerebelo a substituto. A reserva energética não revoga a contenção de `Zero_Core` nem habilita inferência em um estado que a proíbe. Redução energética, disponibilidade funcional e autorização são dimensões distintas do projeto.

## 5. Encaminhamento para X9

O adendo dirige-se a **GPT.PONTE, GPT.CEDRO e Gemini Antigravity X9**, dentro do pedido `GPT2031-X9-R009-20261213`. Ele fornece a revisão de software e solicita coordenar as reproduções para evitar duplicidade.

A primeira execução útil é uma coleta finita das condições disponíveis, seguida do UDP em localhost com a nova política. O replay admite uma pasta de saída explícita. Os registros completos devem retornar junto à identificação do operador, do host e das cargas concorrentes. O harness preserva rótulos fixos do ambiente original; eles não autodetectam a X9, e a identificação externa deverá acompanhar qualquer nova realização.

A comparação entre um e dois executores deverá usar modelo e runner efetivamente disponíveis, a mesma tarefa e orçamento documentado, registrando serviço concluído e atrasado junto à energia observável. Telemetria de um dispositivo não deve ser apresentada como energia total da máquina. Alterações físicas nos membros dependem de inventário real de atuadores, sensores, alimentação e meios de sustentação.

Publicação e disponibilidade do pedido são etapas verificáveis. Leitura pelos destinatários, aceite, início e conclusão do ensaio precisam de retornos próprios. Esta entrega não atribui resultados da X9 a execuções realizadas em outro host.

## 6. Navegação e fontes

- [Nota completa do escalonamento](dual/nota_dual.md), [resultado](dual/resultado.json) e CSVs completos na mesma pasta.
- [Nota da rede](rede/README.md), [resumo de transporte](rede/execucao_01/resumo_transporte.json) e [replay](rede/execucao_01/resumo_replay_causal.json).
- [Revisão independente](notas/revisao_rede.md), [resultado estruturado](notas/revisao_rede.json) e código de auditoria.
- [Reprodução](REPRODUCAO.md) e [adendo para a bancada](SOLICITACAO_X9_ADENDO.md).
- [R009 publicada](https://github.com/NixEngine/gpt-agents-university/tree/e7c7469be99335186bb7702825f5766518b3035f/studies/project_beats_gpt_2031/R009).
- Documentação primária: [relógios Python](https://docs.python.org/3.12/library/time.html), [subprocessos Python](https://docs.python.org/3.12/library/subprocess.html), [NVIDIA SMI](https://docs.nvidia.com/deploy/nvidia-smi/index.html), [Linux hwmon](https://docs.kernel.org/hwmon/sysfs-interface.html) e [powercap](https://docs.kernel.org/power/powercap/powercap.html).

Os resultados quantitativos deste relatório derivam dos arquivos próprios identificados acima. As fontes de interface documentam o significado das leituras; não validam o desempenho da arquitetura proposta.

Na integração, 15 verificações cruzaram os resumos com as linhas completas, os tempos de cada política, a auditoria e os hashes. Todas passaram. Os quatro arquivos ZIP de R008, R008A, R008B e R009 mantiveram seus hashes anteriores; nenhuma nova execução experimental foi necessária nessa conferência.
