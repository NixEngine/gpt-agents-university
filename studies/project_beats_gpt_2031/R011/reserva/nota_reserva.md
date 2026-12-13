# R011 — reserva lógica serial com cessão de capacidade ociosa

## Resultado

**Neste ensaio, um único executor com reserva lógica reproduz a proteção temporal da função rápida obtida pela separação em dois canais**, para cargas 1×, 1,25× e 1,5×. A cessão da quota ociosa ainda aumenta o trabalho cerebral atendido. Isso mostra que o resultado anterior não exigia, por si, separação física. Não demonstra isolamento de falhas: processador, memória, alimentação e sistema operacional compartilhados continuam dependências comuns.

Em **2×**, a demanda rápida supera a própria reserva e não há quota ociosa disponível durante a exploração. Tanto SPLIT_FIXED quanto SINGLE_RESERVED_BORROW deixam de concluir qualquer uma das 300 tarefas rápidas no prazo. O limite foi preservado nos resultados, sem extrapolar uma garantia universal.

## Método e fontes

Foram executados exatamente **12 cenários**, com 10 segundos virtuais cada: três políticas × cargas 1×, 1,25×, 1,5× e 2×. Entradas, fases, chegadas e prazos provêm de R010, commit `8bf133d6cd838c4588a757b9249553a480789c6d`. Os oito arquivos utilizados estão copiados integralmente em `entrada_r010/`, incluindo código, nota, configuração e CSVs completos; o manifesto registra hashes e origem.

Todos os cenários usam **25 W assumidos**, correspondentes à taxa sintética linear de 500 unidades de trabalho por segundo. Não houve medição elétrica, inferência, rede, GPU, atuação física ou nova grade térmica.

| Política | Capacidade e ordem de serviço |
|---|---|
| SINGLE_EDF | Um executor de 500 unidades/s; EDF entre todas as tarefas |
| SPLIT_FIXED | Dois canais paralelos de 360 e 140 unidades/s; EDF dentro de cada papel |
| SINGLE_RESERVED_BORROW | Um executor de 500 unidades/s; quota rápida, quota cerebral e cessão ociosa, em sequência |

Na política nova, cada tick de 5 ms dispõe de **2,5 unidades totais**. Primeiro atende até 0,7 unidade da função rápida; depois até 1,8 unidade cerebral. O saldo de uma quota somente pode ser cedido quando seu dono não possui trabalho pendente elegível. Cada parcela atendida ocupa um subintervalo real do único eixo temporal virtual, a 500 unidades/s. Não há execução paralela, dupla contagem ou crédito transportado ao tick seguinte.

O serviço utiliza EDF dentro do papel. Tarefas vencidas continuam elegíveis: não foi introduzido descarte por prazo, controle de admissão ou outro escalonador. As tarefas inacabadas são canceladas na mudança de modo, como nas referências; motivo e instante ficam registrados. Essa regra não converte interrupção em conclusão. Não denominamos a política CBS ou SCHED_DEADLINE e não atribuímos garantia de tempo real à simulação.

## Prazos globais

Cada cenário libera 691 tarefas. As falhas abaixo incluem conclusão atrasada, cancelamento e pendência, sem excluir backlog das estatísticas.

| Carga | SINGLE_EDF: prazos não atendidos | SPLIT_FIXED | SINGLE_RESERVED_BORROW |
|---|---:|---:|---:|
| 1× | 0 | 0 | 0 |
| 1,25× | 178 | 30 | 30 |
| 1,5× | 308 | 30 | 30 |
| 2× | 319 | 330 | 330 |

O empate entre split e reserva em 1,25×/1,5× esconde uma diferença de serviço cerebral. A análise por papel é necessária porque a contagem agregada é dominada pelas tarefas rápidas, mais numerosas.

## Exploração: proteção rápida e trabalho cerebral

Durante os três segundos de exploração há 300 tarefas rápidas e 30 cerebrais. Em 1×, todas são concluídas no prazo nas três políticas. Nos demais casos, nenhuma tarefa cerebral termina no prazo; a tabela distingue o trabalho que ainda é executado.

| Carga | Política | Rápidas no prazo / 300 | Cerebrais concluídas atrasadas | Cerebrais canceladas | Trabalho cerebral servido |
|---|---|---:|---:|---:|---:|
| 1,25× | SINGLE_EDF | 152 | 29 | 1 | 1.163,625 unidades |
| 1,25× | SPLIT_FIXED | 300 | 27 | 3 | 1.080,000 unidades |
| 1,25× | SINGLE_RESERVED_BORROW | 300 | 29 | 1 | 1.162,500 unidades |
| 1,5× | SINGLE_EDF | 22 | 24 | 6 | 1.163,850 unidades |
| 1,5× | SPLIT_FIXED | 300 | 22 | 8 | 1.080,000 unidades |
| 1,5× | SINGLE_RESERVED_BORROW | 300 | 22 | 8 | 1.095,000 unidades |
| 2× | SINGLE_EDF | 11 | 18 | 12 | 1.159,800 unidades |
| 2× | SPLIT_FIXED | 0 | 16 | 14 | 1.080,000 unidades |
| 2× | SINGLE_RESERVED_BORROW | 0 | 16 | 14 | 1.080,000 unidades |

Em 1,25×, a reserva lógica cede **82,5 unidades** rápidas ociosas ao cérebro durante exploração. Isso permite concluir duas tarefas cerebrais adicionais, embora atrasadas, reduzindo cancelamentos de três para um. Em 1,5×, a cessão é de **15 unidades**: aumenta trabalho atendido, mas não cruza o limiar necessário para terminar outra tarefa cerebral. A coluna de trabalho inclui serviço parcial em tarefas depois canceladas; não é contada como conclusão útil no prazo.

Em 2×, a função rápida solicita 180 unidades/s e sua reserva é de 140 unidades/s. A função cerebral também está sobrecarregada; não há quota ociosa a ceder na exploração. As duas políticas com reserva concluem 233 tarefas rápidas atrasadas e cancelam 67, além de perder todos os seus prazos. SINGLE_EDF conclui 11 rápidas no prazo, 178 atrasadas e cancela 111. Nenhuma dessas configurações atende ao serviço requerido nessa condição.

## Energia e interpretação física

Todas as políticas integram os mesmos **0,06944444 Wh computacionais assumidos** em 10 segundos, inclusive quando o executor fica ocioso. Essa igualdade é uma condição do experimento, não uma medição de processadores equivalentes. A comparação não estima cache, IPC, custo de preempção, acesso à memória, escalabilidade de núcleos ou consumo por tarefa.

O ganho da reserva é de distribuição temporal do serviço dentro deste modelo. A proteção rápida não implica que duas funções em um único chip tolerem falhas físicas como módulos separados. Tampouco o aproveitamento de quota ociosa prova portabilidade de modelos ou isolamento entre agentes. Esses mecanismos precisariam ser implementados e medidos no hardware e no runtime escolhidos.

## Rastreabilidade e verificação

Os dados preservam **24.000 ticks, 8.292 tarefas e 21.880 segmentos de execução**, além dos resumos por cenário, modo e papel. Os segmentos identificam recurso, papel, tarefa, classe de serviço, instante inicial/final, trabalho e taxa. Nos dois controles compartilhados há um único recurso; no split a sobreposição entre recursos diferentes é esperada.

Quinze verificações locais passaram, incluindo ausência de sobreposição dentro de cada recurso, capacidade máxima, conservação de trabalho, quotas e cessão, ausência de crédito e contabilização de cancelamentos. A reprodução das referências confrontou **4.146 jobs e 12.000 ticks** de R010 sem divergência. Todos os hashes das fontes originais presentes continuaram iguais. Uma auditoria independente lê os registros sem importar nem reexecutar a política; seu relatório integra o adendo coordenado separadamente.

Os laços de simulação e registro de segmentos consumiram **2,198034461 s de CPU** nesta execução. Esse tempo local, preservado em `tempos_executor.csv`, não é energia elétrica, latência de inferência, duração virtual ou resultado da X9.

O código da execução é `ensaio_reserva.py`. A figura final é gerada por `figuras.py`, que lê os CSVs preservados sem repetir cenários. Seu painel esquerdo mostra tarefas rápidas no prazo; o direito, trabalho cerebral servido, incluindo serviço parcial e atrasado. `figura_origem.json` identifica por hash a entrada do gráfico. A reprodução completa e o esquema dos registros estão no README e em `ESQUEMA_DADOS.md`.
