# R009 — funções cérebro/cerebelo, orçamentos e permanência em emergência

Data: 13 de dezembro de 2026. Escopo: simulação executada de escalonamento, contabilidade energética/térmica condicional e identificação de um pequeno modelo com dados sintéticos. Os arquivos desta nota estão em `../dual/`. Nenhuma inferência de LLM, leitura de sensores físicos, medição elétrica de hardware ou atuação da roupagem foi realizada nesta bancada.

## Resultado principal

A separação funcional permite atribuir ritmos e limites diferentes a planejamento e correção local. Ela não demonstrou, por si, superioridade de desempenho sobre um executor compartilhado com escalonamento adequado: **SINGLE_EDF, SPLIT_FIXED e SPLIT_DYNAMIC atenderam todas as 691 tarefas sem atraso**, enquanto a fila FIFO não preemptiva atrasou 255 tarefas rápidas. O benefício de consumo do orçamento dinâmico aparece somente sob a relação hipotética entre trabalho e potência adotada; requer medição para ser transferido a um SoC real.

Um preditor ARX de dois parâmetros foi efetivamente ajustado por mínimos quadrados recursivos. Essa execução fornece um ensaio reproduzível de aquisição e perda de calibração, separado do escalonador. Não constitui a execução de dois agentes de IA, de controle de equilíbrio ou de inferência neural nos braços.

## Configurações físicas e reservas

| Configuração | Energia nominal total | Reserva exclusiva de emergência | Localização dos módulos computacionais |
|---|---:|---:|---|
| BASE_CALVES / referência | 1.000 Wh | 2 × 100 Wh nas panturrilhas + cápsula central de 20 Wh | Central |
| BICEPS_REPLACE / substituição | 1.000 Wh | 2 × 100 Wh nos bíceps + cápsula central de 20 Wh | Cérebro direito, cerebelo esquerdo |
| BICEPS_ADD / adição | 1.200 Wh | 2 × 100 Wh nos bíceps + 2 × 100 Wh nas panturrilhas + cápsula central de 20 Wh | Cérebro direito, cerebelo esquerdo |

As três versões têm 780 Wh de energia de uso ordinário: 350 Wh em cada membro inferior principal e 80 Wh na pelve. A reserva permanece excluída da energia ordinária, inclusive na versão que adiciona os bíceps. A cápsula central de 20 Wh é adicional aos 20% de reserva original. A versão adicionada passa a ter 420/1.200 = 35% reservados; não foi artificialmente reduzida a 20%.

A comparação mecânica utiliza a mesma massa agregada de computação/apoio de 1,8 kg em todas as versões, incluindo supervisores locais e apoio/BMS, ainda sem lista de materiais validada: 0,9/0,9 kg ou distribuição assimétrica 1,2/0,6 kg. A hipótese de 200 Wh/kg acrescenta 1 kg de bateria na versão ADD. Nenhuma dessas massas é pesagem de protótipo. O modelo energético não usa os aproximadamente 2–3 W calculados pela outra bancada para alguns eixos como se fossem a potência de marcha total.

## Funções e contrato proposto

O cérebro deve planejar, interpretar objetivos, conservar contexto e solicitar trajetórias. O cerebelo deve prever a resposta do módulo, acompanhar o erro local e executar correções dentro de limites já admitidos. O auxiliar de emergência deve conservar autoridade sobre energia e integridade mesmo quando ambos estiverem indisponíveis. Essa é uma divisão de engenharia; a palavra “cérebro” não introduz uma conclusão sobre experiência subjetiva.

No ensaio, cada função foi representada por tarefas sintéticas. Planejamento é liberado a 5 Hz na marcha, 10 Hz na exploração, 1 Hz parado vigilante e 2 Hz em emergência. A função rápida é liberada a 100 Hz na marcha/exploração e 10 Hz nos dois modos parados. Em emergência, essas últimas tarefas representam verificações locais, não movimento autorizado. Exploração e promoção de política permanecem desabilitadas. As frequências são parâmetros de ensaio, sem medição de tempo de inferência ou certificação de controle.

Nas versões de bíceps, o auxiliar de 0,6 W é repartido em **dois supervisores locais de 0,3 W**, um por braço, incluindo a parcela agregada de proteção/BMS. Sensores, rádio e rede do agente ficam contabilizados no braço direito. A cápsula central consome 0,1 W para sinalização/BMS/backup e não executa inferência. Na referência, o auxiliar de 0,6 W continua central. Essas potências são hipóteses, sem componente selecionado ou BOM validado.

Os comandos propostos deverão portar geração, identidade/modelo do módulo, validade temporal e limites de atuação. A falta de comunicação corporal suspende movimento coordenado e não transfere autoridade ao modelo aprendido. A função vital e as proteções não dependem de inferência ou aprendizagem. Nada aqui altera os estados e proibições existentes do Zero_Core; a inserção de um modelo local não autoriza inferência em um estado que a proíbe.

## Escalonamento executado

Foram simulados 10 segundos: marcha 0–3 s, exploração 3–6 s, vigilância parada 6–8 s e emergência 8–10 s. O passo é 5 ms; o serviço disponível corresponde a 20 unidades sintéticas de trabalho por segundo por watt assumido. A passagem entre modos é programada pelo ensaio, não desencadeada por tensão de bateria medida.

| Política | Organização | Atrasos na marcha | Atrasos na exploração | Atrasos parado/emergência |
|---|---|---:|---:|---:|
| SINGLE_FIFO | Canal de 25 W, FIFO não preemptivo | 45 | 210 | 0 |
| SINGLE_EDF | Canal de 25 W, prioridade ao prazo mais próximo | 0 | 0 | 0 |
| SPLIT_FIXED | Cérebro 18 W + cerebelo 7 W | 0 | 0 | 0 |
| SPLIT_DYNAMIC | Dois canais com orçamento atualizado a cada 50 ms | 0 | 0 | 0 |

Cada política liberou e concluiu 691 tarefas, sem cancelamentos ou pendências ao fim. A revisão do simulador corrigiu desperdício de capacidade restante dentro de um passo: depois de uma tarefa curta, a capacidade sobrante atende outra tarefa. Sem essa correção, a discretização penalizava injustamente o executor compartilhado.

O algoritmo dinâmico utiliza a demanda declarada do modo e a fila observada, com margem de 15%, pisos de 1,5/0,2 W e limites de 18/7 W. Não descobre automaticamente uma curva real de eficiência de hardware.

| Modo | Cérebro dinâmico | Cerebelo dinâmico | Soma computacional |
|---|---:|---:|---:|
| Marcha | 4,025 W | 2,875 W | 6,900 W |
| Exploração | 18,000 W | 5,175 W | 23,175 W |
| Parado vigilante | 1,500 W | 0,200 W | 1,700 W |
| Emergência | 1,500 W | 0,200 W | 1,700 W |

Os valores fixos somam 25 W em todos os modos. Integrando apenas a parcela computacional durante os 10 s, os casos fixos dão 0,06944 Wh e o dinâmico 0,02695 Wh. A diferença de 61,19% resulta dos pontos de potência escolhidos. Não é economia elétrica medida, nem inclui automaticamente custos não modelados de sincronização, memória, DVFS ou inferência. Não foi ensaiado SINGLE_EDF_DYNAMIC: a ausência desse controle impede atribuir a economia à separação física, pois o executor compartilhado também poderia reduzir seu orçamento conforme a carga. Cérebro/cerebelo em processadores separados exigirão comparação com dois processos no mesmo SoC usando energia efetivamente medida.

## Contabilidade de energia e calor

O orçamento de computação representa uma hipótese agregada para SoC, RAM e armazenamento associado. Há parcelas adicionais para auxiliar/BMS, sensores, rádio e rede, além de BMS de panturrilhas e apoio da cápsula conforme a topologia. Esses agrupamentos ainda precisam ser substituídos por medições por componente; não são uma lista de materiais fechada. Aquecimento resistivo é contado separadamente. Conversão é aplicada à energia disponível. Demanda corporal de marcha/exploração é um parâmetro externo: 100/150 W nominais, variado em 0,5×, 1× e 2×; não foi medida nem inferida dos cálculos parciais de articulações. Essa demanda corporal é igual entre os três layouts. Portanto, os ensaios de duração de rotina não incorporam o custo locomotor adicional da massa na versão SOMA/ADD e não demonstram seu ganho líquido de autonomia em marcha.

A energia de barramento é `max(0, E_nominal × 0,8 × 0,8 × 0,7 × 0,9 − 1 Wh)`. Os fatores representam hipóteses de saúde, janela de carga, disponibilidade e conversão herdadas para comparabilidade; a perda transitória de 1 Wh ocorre uma vez por cenário. Não há colheita eólica creditada, recarga ou regeneração gratuita.

Cada zona usa um balanço estacionário. Foram assumidos mínimo de 5 °C, máximo de 45 °C, aproveitamento local de 80% da dissipação eletrônica e condutâncias UA de 0,12 W/K no conjunto central, 0,06 por braço, 0,03 por panturrilha e 0,01 na cápsula auxiliar. Esses UA foram variados em 0,5×/1×/2×; ambiente em −20/−40/−60 °C. Aquecimento requerido é `max(0, UA × (5 − T_amb) − 0,8 P_eletrônica)`. Calor acima da capacidade passiva a 45 °C gera uma exigência adicional de rejeição; o modelo não inventa um radiador ou o custo elétrico para removê-lo.

### Emergência intacta, −40 °C, UA nominal, orçamento dinâmico

| Versão | Reserva nominal | Energia após fatores/transição | Eletrônica | Aquecimento | Total modelado | Tempo condicional |
|---|---:|---:|---:|---:|---:|---:|
| Referência | 220 Wh | 87,704 Wh | 2,90 W | 5,78 W | 8,68 W | 10,10 h |
| Substituição | 220 Wh | 87,704 Wh | 2,90 W | 3,53 W | 6,43 W | 13,64 h |
| Adição | 420 Wh | 168,344 Wh | 3,00 W | 6,15 W | 9,15 W | 18,40 h |

O ganho térmico da substituição é uma consequência da topologia e dos UA escolhidos: o calor computacional está junto às baterias dos braços e deixa de haver duas zonas de panturrilha para aquecer. Isso não demonstra que bíceps reais terão melhor isolamento. A versão adicionada aquece mais zonas e armazena mais energia. A conclusão física depende das superfícies, pontes térmicas, materiais e trajetos dos fluidos ainda não especificados.

O orçamento fixo de 25 W exige, nesses mesmos cenários, 10,68 W adicionais de rejeição térmica. Portanto o campo `conditional_service_h` fica vazio nesses casos. A divisão energia/potência continua registrada em `energy_only_h`, mas não deve ser apresentada como duração térmica viável.

Mesmo os tempos condicionais pressupõem estado térmico estacionário e dependências locais intactas. Não incluem partida a frio, gradientes internos, temperatura química admissível selecionada por célula, aquecimento das baterias principais, consumo de refrigeração ativa, disponibilidade real de inferência, falhas de contato ou danos estruturais. A parcela de calor não recuperada também precisa de trajeto físico. São envelopes para orientar requisitos e medições, não autonomias qualificadas.

## Perda de módulos e pontos únicos de falha

Há seis condições por topologia: intacta, perda do braço esquerdo, perda do direito, perda da perna esquerda, perda apenas da rede corporal e sobrevivência apenas do módulo que aloja o cérebro. Perda do braço direito nas versões de bíceps elimina o executor essencial; nenhuma energia remanescente é convertida em promessa de serviço. O supervisor de 0,3 W do braço esquerdo permanece junto ao cerebelo e a cápsula central mantém seus 0,1 W de apoio, mas nenhum deles é contabilizado como continuidade da inferência cerebral. O cerebelo não se transforma automaticamente em cérebro. A perda esquerda permite, no máximo, função reduzida do cérebro sob a hipótese de que memória, sensores e rádio próprios sobreviveram; movimento coordenado é invalidado.

Perder apenas a rede foi definido como perda de dados, com caminhos de energia ainda presentes. Não representa rompimento do mesmo cabo que também conduz alimentação. No caso extremo de módulo isolado, só a reserva fisicamente presente é creditada: 100 Wh no módulo cerebral de braço ou 20 Wh na cápsula central da referência. No caso BRAIN_MODULE_ONLY, permanece apenas o supervisor local de 0,3 W do braço cerebral, além do cérebro e seus sensores/rádio; o auxiliar do outro braço e a cápsula central não recebem crédito. A imagem de sistema, a memória persistente, a RAM em uso, a alimentação, o armazenamento, a antena e os sensores locais permanecem pontos de falha sem redundância demonstrada.

`real_agent_service_verified` é falso em todos os 5.184 casos. Dos casos, 346 passam pelo filtro energético/térmico/funcional simplificado; isso não significa 346 ensaios de inferência real. Os demais preservam sua contabilidade bruta e o motivo implícito nos campos de presença, movimento e calor, evitando transformar disponibilidade energética em continuidade do agente.

## Aprendizagem executada, sem dados físicos

O ensaio ARX é `y[t+1] = a y[t] + b u[t] + ruído`, com semente 2031009. O modelo começa em 0,85/0,01; a planta sintética usa 0,96/0,04. Há 400 amostras de ajuste, 200 de avaliação sem ajuste; em seguida a planta muda para 0,90/0,06, com 200 amostras sem reajuste, 200 de recalibração e 200 de avaliação final sem ajuste. Cada predição é registrada antes da atualização, evitando avaliar uma amostra com parâmetros que acabaram de ser ajustados a ela.

| Avaliação fora do ajuste | RMSE do modelo aprendido | RMSE do modelo inicial fixo |
|---|---:|---:|
| Planta inicial | 0,0004803 | 0,0184284 |
| Planta alterada sem reajuste | 0,0124111 | 0,0288999 |
| Planta alterada após reajuste | 0,0041097 | 0,0288368 |

A mudança de módulo piora a previsão; a recalibração reduz o erro em cerca de 66,89%, mas não retorna ao erro inicial. Isso fundamenta exigir identificação atual antes de promover um controlador. Não demonstra controle de equilíbrio, segurança motora ou transferência para uma articulação real. O laço de identificação consumiu 4,551518 ms de CPU no executor disponível nessa execução única; esse tempo não é latência garantida nem medida energética de ARM/NPU.

## Reprodução e evidência preservada

Executar `python GPT2031_R009/dual/estudo_dual.py` a partir do diretório do projeto, com Python e matplotlib disponíveis. O cálculo é em biblioteca padrão; matplotlib gera os gráficos. Semente e parâmetros são persistidos. As séries numéricas determinísticas são reproduzíveis; os tempos de CPU/relógio variam entre execuções.

Foram preservados 8.000 passos do escalonador, 2.764 registros de tarefas, 5.184 cenários energéticos, 14.976 registros de zonas térmicas e 1.200 amostras do identificador. `resultado_dual.json` contém contagens, resultados e dez verificações concluídas: separação das reservas, igualdade da substituição, capacidade adicionada, executor perdido sem serviço, bloqueio térmico, emergência sem exploração/promoção, não negatividade, soma de potência e duas verificações de aprendizagem.

O gráfico `orcamento_aprendizagem.png` e sua versão SVG foram gerados e inspecionados. A verificação de ambiente foi limitada aos executáveis Ollama/llama-cli, importação de torch e pesos GGUF/safetensors no nível superior da pasta de trabalho: não foram encontrados. Não foi uma auditoria de todo o disco. Nenhuma inferência externa foi solicitada. Permanecem como próximos ensaios concretos medir energia/latência com memória e rede reais, executar dois processos com contratos de geração/validade, medir UA e transientes, selecionar química de bateria e testar as dependências locais sob falhas de alimentação e comunicação.

## Revisão dos auxiliares — versão 2

A revisão independente identificou uma ambiguidade na versão inicial: a parcela auxiliar de 0,6 W estava toda junto ao cérebro. A versão 2 distribui 0,3 W em cada bíceps, preservando supervisão local no braço que sobreviver. Código, configuração, JSON, CSV completos e nota anteriores foram preservados em `../dual/desenvolvimento/v1_aux_centralizado/`, antes da alteração. O estudo foi reexecutado uma vez após a correção. As dez verificações passaram; os tempos emergenciais intactos selecionados permaneceram 10,10/13,64/18,40 h. A distribuição de calor e as falhas mudaram; 346 cenários passam pelo filtro simplificado, contra 336 na versão anterior. Essa diferença não qualifica disponibilidade de inferência nem valida redundância física.
