# R010 — margem sob orçamento fixado pelo modo

Data: 13 de dezembro de 2026. Este adendo acrescenta o controle **SINGLE_EDF_DYNAMIC** à comparação sintética de R009. Nenhum arquivo de R009 foi alterado; os cinco arquivos de entrada utilizados têm cópia e manifesto SHA-256 em `entrada_r009/`.

## Conclusão do ensaio

Em carga 1×, **um executor compartilhado com EDF e o mesmo orçamento variável por modo do split atende às mesmas 691 tarefas**, sem atraso, usando os mesmos **0,02695139 Wh hipotéticos**. Assim, a economia contábil observada antes pode ser reproduzida sem separar fisicamente cérebro e cerebelo. O ensaio atribui essa diferença ao orçamento escolhido, não demonstra economia elétrica real por DVFS nem vantagem energética da distribuição física.

Na sobrecarga, a forma de repartir capacidade altera quais funções perdem serviço. Com orçamento dinâmico congelado, o executor compartilhado atende mais prazos que o split. Com 25 W fixos, a partição de 18/7 W protege a função rápida enquanto o planejamento perde prazos. Esses resultados são específicos das políticas executadas e das curvas sintéticas; não estabelecem um vencedor universal.

## Comparação controlada

Foram executados **15 cenários**: cinco políticas × cargas 1×, 1,25× e 1,5×. Cada cenário contém 10 segundos virtuais e 691 tarefas. O passo é 5 ms. A taxa de processamento permanece linear e hipotética: **20 unidades de trabalho por segundo por watt**.

As cargas maiores multiplicam o trabalho de cada tarefa, preservando chegada, período e prazo. Não aumentam os orçamentos. O nome “dinâmico” indica aqui o orçamento que varia entre os modos herdados de R009; **ele não reage à sobrecarga**. Não há inferência de demanda, novo regulador, avaliação de GPU ou alteração de DVFS físico.

| Modo e intervalo | Orçamento compartilhado dinâmico | Cérebro no split dinâmico | Cerebelo no split dinâmico |
|---|---:|---:|---:|
| Marcha, 0–3 s | 6,900 W | 4,025 W | 2,875 W |
| Exploração, 3–6 s | 23,175 W | 18,000 W | 5,175 W |
| Parado vigilante, 6–8 s | 1,700 W | 1,500 W | 0,200 W |
| Emergência, 8–10 s | 1,700 W | 1,500 W | 0,200 W |

SINGLE_FIFO e SINGLE_EDF usam um canal de 25 W. SPLIT_FIXED possui canais de 18 e 7 W. O compartilhado dinâmico recebe, em **cada passo**, exatamente a soma das parcelas do split dinâmico. Seu maior orçamento neste traçado é 23,175 W; não sobe a 25 W para absorver a sobrecarga. O split não transfere capacidade ociosa entre canais. O compartilhado pode usar a capacidade restante na tarefa seguinte; não há desperdício artificial do restante de um passo depois que uma tarefa termina.

O EDF pode preemptar nos limites dos passos de 5 ms. Ele continua executando tarefas que já perderam seus prazos. Não há descarte imediato de jobs vencidos, controle de admissão, reserva lógica adicional, escalonador de criticidade ou política de degradação por papel. A vantagem observada de uma partição física não deve ser generalizada a toda política executada em um processador compartilhado: reservas lógicas poderiam modificar esse resultado, mas não foram ensaiadas.

## Prazos e interrupções de serviço

O denominador inclui todas as tarefas liberadas. Uma tarefa cancelada na mudança de modo não é registrada como concluída. As tarefas pendentes ao final também contam como prazos não atendidos. Além de `late_completed`, os arquivos preservam separadamente canceladas, pendentes, aquelas cujo prazo é devido no encerramento e aquelas já estritamente atrasadas nesse instante.

| Política | Carga | Concluídas no prazo | Concluídas atrasadas | Canceladas na mudança de modo | Pendentes no fim | Prazos não atendidos |
|---|---:|---:|---:|---:|---:|---:|
| SINGLE_FIFO | 1× | 436 | 255 | 0 | 0 | 255 |
| SINGLE_EDF | 1× | 691 | 0 | 0 | 0 | 0 |
| SPLIT_FIXED | 1× | 691 | 0 | 0 | 0 | 0 |
| SPLIT_DYNAMIC | 1× | 691 | 0 | 0 | 0 | 0 |
| SINGLE_EDF_DYNAMIC | 1× | 691 | 0 | 0 | 0 | 0 |
| SINGLE_FIFO | 1,25× | 325 | 355 | 11 | 0 | 366 |
| SINGLE_EDF | 1,25× | 513 | 176 | 2 | 0 | 178 |
| SPLIT_FIXED | 1,25× | 661 | 27 | 3 | 0 | 30 |
| SPLIT_DYNAMIC | 1,25× | 46 | 592 | 53 | 0 | 645 |
| SINGLE_EDF_DYNAMIC | 1,25× | 160 | 482 | 49 | 0 | 531 |
| SINGLE_FIFO | 1,5× | 302 | 323 | 66 | 0 | 389 |
| SINGLE_EDF | 1,5× | 383 | 251 | 57 | 0 | 308 |
| SPLIT_FIXED | 1,5× | 661 | 22 | 8 | 0 | 30 |
| SPLIT_DYNAMIC | 1,5× | 46 | 493 | 152 | 0 | 645 |
| SINGLE_EDF_DYNAMIC | 1,5× | 88 | 460 | 143 | 0 | 603 |

Em todas as canceladas deste ensaio, o prazo já era devido; parte estava exatamente no prazo de encerramento e parte já o ultrapassara. Por exemplo, o split dinâmico cancela 53 tarefas em 1,25×, das quais 49 já estavam estritamente atrasadas; em 1,5× cancela 152, das quais 148 já atrasadas. O compartilhado dinâmico cancela 49/143, das quais 45/139 já atrasadas. Isso impede a falsa impressão de cumprimento obtida simplesmente descartando o backlog. Cancelar uma tarefa por mudança de modo, inclusive quando necessário para proteção, é uma regra de interrupção de serviço distinta de concluir seu trabalho.

## Resultados por função

A contagem agregada é dominada pela função rápida, que libera mais tarefas; não representa uma medida de valor cognitivo ou qualidade de planejamento. Os arquivos `resumo_papeis.csv` e `tarefas_completas.csv` preservam os papéis individualmente.

### Mesmo orçamento dinâmico total

| Carga | Política | Marcha: planejamento no prazo / 15 | Marcha: função rápida no prazo / 300 | Exploração: planejamento no prazo / 30 | Exploração: função rápida no prazo / 300 |
|---|---|---:|---:|---:|---:|
| 1× | SPLIT_DYNAMIC | 15 | 300 | 30 | 300 |
| 1× | SINGLE_EDF_DYNAMIC | 15 | 300 | 30 | 300 |
| 1,25× | SPLIT_DYNAMIC | 0 | 0 | 0 | 0 |
| 1,25× | SINGLE_EDF_DYNAMIC | 0 | 70 | 0 | 44 |
| 1,5× | SPLIT_DYNAMIC | 0 | 0 | 0 | 0 |
| 1,5× | SINGLE_EDF_DYNAMIC | 0 | 25 | 0 | 17 |

No split, cada canal perde sua margem ao crescer a tarefa sem aumentar o orçamento. O compartilhado aproveita a mesma capacidade total com outra distribuição temporal e conclui algumas tarefas rápidas no prazo. Isso não o torna adequado à sobrecarga: ambos perdem a maior parte do serviço exigido. As 46 tarefas dos modos parado/emergência são atendidas em todas essas situações.

### Orçamento fixo total de 25 W, durante exploração

| Carga | Política | Planejamento no prazo / 30 | Função rápida no prazo / 300 | Planejamento atrasado/cancelado | Função rápida atrasada/cancelada |
|---|---|---:|---:|---:|---:|
| 1,25× | SINGLE_EDF | 0 | 152 | 29 / 1 | 147 / 1 |
| 1,25× | SPLIT_FIXED | 0 | 300 | 27 / 3 | 0 / 0 |
| 1,5× | SINGLE_EDF | 0 | 22 | 24 / 6 | 227 / 51 |
| 1,5× | SPLIT_FIXED | 0 | 300 | 22 / 8 | 0 / 0 |

A partição fixa mantém capacidade suficiente para o cerebelo e impede que a fila cerebral a consuma. O EDF compartilhado continua servindo trabalho vencido, que pode ter prazo absoluto anterior ao de uma tarefa rápida recém-chegada. Por isso a proteção da função rápida se perde nesta implementação de EDF. Uma reserva lógica ou aborto de trabalho vencido mudaria a política; não foi testada aqui e não é lícito concluir que exige separação física.

## Energia: o que esta contabilidade permite afirmar

Os três controles fixos integram **0,06944444 Wh** em cada cenário de 10 s. Ambos os controles dinâmicos integram **0,02695139 Wh**. As cargas 1,25× e 1,5× conservam esses valores porque os pontos de potência ficaram congelados, embora deixem de atender ao serviço. Portanto energia menor na sobrecarga não é prova de eficiência: o resultado deve ser lido junto aos prazos e ao trabalho não concluído.

A diferença de 61,19% entre orçamentos fixo e dinâmico em 1×, já observada em R009, também ocorre no executor compartilhado dinâmico. Ela é consequência de assumir os respectivos watts ao longo do tempo. Não houve medição de corrente, energia, clock, memória, cache, IPC, overhead de preempção ou inferência. O mapa linear entre watts e capacidade não é uma curva medida de um processador.

Este adendo trata somente da parcela computacional. As parcelas de supervisores, sensores, rádio e rede são preservadas nos passos para rastreabilidade, mas não são usadas para inferir uma nova autonomia. Não foi refeita a grade térmica, nem acrescentada energia de marcha, aquecimento, massa dos módulos ou reserva de baterias. Nenhuma alteração é proposta nos estados de proteção do Zero_Core.

## Evidência e reprodução

Executar `python GPT2031_R010/dual/margem_orcamento.py` a partir do diretório do projeto. O código usa biblioteca padrão para a simulação e matplotlib para a figura. Não usa rede, subprocessos, modelos de IA ou acesso a GPU.

Foram preservados **30.000 passos e 10.365 tarefas**, 15 resumos de cenário, 60 resumos por modo e 120 por papel. A comparação da referência reproduziu **2.764 tarefas e 16 parcelas energéticas** de R009 sem diferença. Nove verificações foram aprovadas: baseline, igualdade dos orçamentos por passo, entradas iguais, capacidade, conservação de trabalho, energia, inclusão de tarefas interrompidas, proibições em emergência e integridade das entradas. Os hashes dos originais presentes continuaram idênticos.

Os laços de simulação consumiram **1,329987 s de CPU** somados nos 15 cenários da execução preservada. `tempos_executor.csv` registra CPU e relógio por cenário, excluindo geração de CSV e figura. É tempo do Python no executor desta conversa, não latência de inferência, potência de chip, duração virtual ou benchmark da X9. Reexecutar conserva os resultados determinísticos e modifica os tempos medidos.

`comparacao_margem.png` e sua versão SVG mostram os prazos não atendidos, incluindo cancelamentos. Não há extrapolação de segurança física, equilíbrio ou desempenho motor a partir desse escalonamento abstrato.
