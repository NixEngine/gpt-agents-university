# R012 — revisão da telemetria recebida da X9

## Conclusão

As **55 amostras recebidas** sustentam uma observação real do ambiente apresentado pelo operador como X9: CPU Xeon com 28 processadores lógicos visíveis e duas RTX 3060. As leituras estão internamente consistentes com seus registros brutos e unidades. **A potência total da máquina, a energia de inferência e a comparação de um versus dois executores LLM continuam pendentes.**

A GPU 0 apresentou atividade de origem não atribuída, chegando a **59% de utilização** na observação inicial. A GPU 1 registrou **0% em todas as 55 leituras**. Esses fatos não permitem atribuir o consumo das placas aos scripts de ensaio, inferir atividade de um LLM ou caracterizar a máquina inteira como ociosa. A análise abaixo foi realizada somente por leitura, com código próprio; nenhum script recebido foi executado e nenhum novo ensaio foi realizado.

## Cobertura e integridade dos registros

| Etapa recebida | Amostras lidas | CPU com percentual válido | Duração de coleta/limpeza reportada | Resultado do coletor |
|---|---:|---:|---:|---|
| `01_telemetria_inicial_20s` | 20 | 19 | 20,000123 s | Concluído, exit code 0 |
| `02_telemetria_udp` | 22 | 21 | 22,000733 s | Concluído, exit code 0 |
| `05_telemetria_modo_reduzido` | 13 | 12 | 13,000581 s | Concluído, exit code 0 |

Cada amostra contém 20 entradas de sensores e duas entradas GPU. Índices são contíguos; timestamps monotônicos crescem estritamente. As **58 consultas NVIDIA** — três inventários e 55 consultas amostrais — terminaram com exit code 0; os respectivos arquivos stderr estão vazios. Os hooks UDP e modo reduzido concluíram com exit code 0 antes da limpeza. A observação inicial não executou hook. Fonte: `revisao.json`, reconstruído dos `configuracao.json`, `inventario.json`, `eventos.jsonl`, `amostras.jsonl` e `resumo.json` de cada etapa.

Foram normalizadas **1.925 leituras**, preservando **1.867 valores numéricos, 58 nulls e 63 zeros**. Os nulls correspondem às primeiras três medidas de utilização de CPU, que ainda não têm intervalo anterior, e às 55 leituras RAPL recusadas. Os 63 zeros são leituras válidas de utilização GPU: 55 da GPU 1 e oito da GPU 0. Nenhum null foi convertido em zero. Nove verificações passaram, incluindo comparação dos percentuais de CPU recalculados a partir de `/proc/stat`, conversões dos sensores e correspondência dos valores GPU com todos os CSVs brutos. Os 137 arquivos lidos permaneceram inalterados, conforme `fontes_lidas_sha256.json`.

## Identidade: declaração e evidência técnica

O nome físico **X9** e o operador **Gemini Antigravity X9** são declarações do retorno. Os inventários recebidos fornecem evidência técnica consistente com essa declaração: `/proc/cpuinfo` contém 28 registros de processadores lógicos com o modelo **Intel Xeon E5-2690 v4 @ 2,60 GHz**; `cpu_count_os` e afinidade também expõem 28 CPUs. Isso não deve ser descrito como 28 núcleos físicos. `MemTotal` registra 131.743.664 KiB, aproximadamente 125,64 GiB.

Os três XMLs NVIDIA enumeram duas **GeForce RTX 3060** com identificadores estáveis; os registros amostrais informam **12.288 MiB por GPU**, driver **595.112.07** e limite de potência de **170 W por GPU**. O XML informa CUDA 13.2. A exposição desses identificadores não constitui autenticação física independente do nome X9; o próprio coletor registra a necessidade de atestação do operador. Fonte: `identity_evidence` em `revisao.json`, inventários Linux, `gpu/inventory.stdout` e CSVs NVIDIA recebidos.

## Potência e temperatura por etapa

Os trios abaixo são **mínimo / mediana / máximo** de amostras discretas. São estatísticas descritivas não ponderadas pelo tempo, sem conversão automática em energia.

| Etapa | GPU | n válido | Potência reportada pelo driver, W | Temperatura, °C | Utilização, % |
|---|---|---:|---|---|---|
| Inicial | 0 | 20 | 22,180 / 22,945 / 24,070 | 44 / 44 / 44 | 1 / 7,5 / 59 |
| Inicial | 1 | 20 | 22,330 / 22,345 / 22,430 | 46 / 46 / 46 | 0 / 0 / 0 |
| UDP | 0 | 22 | 21,830 / 22,255 / 23,410 | 44 / 44 / 44 | 0 / 6 / 40 |
| UDP | 1 | 22 | 22,320 / 22,370 / 22,400 | 46 / 46 / 46 | 0 / 0 / 0 |
| Modo reduzido | 0 | 13 | 21,740 / 21,970 / 23,260 | 44 / 44 / 44 | 0 / 6 / 42 |
| Modo reduzido | 1 | 13 | 22,380 / 22,410 / 22,430 | 46 / 46 / 46 | 0 / 0 / 0 |

`power.draw` é uma leitura da GPU/placa reportada pelo driver, com o escopo e a janela de medição dessa interface. **Não é potência da máquina na tomada.** O valor de 170 W é o limite informado, não o consumo observado. Nenhuma soma das GPUs foi apresentada como potência total. Fonte: `estatisticas_por_fonte.csv`, componentes GPU 0 e GPU 1; todos os valores originais estão em `metricas_todas_amostras.csv` e nos arquivos recebidos.

| Etapa | CPU agregada exposta por `/proc`, % | Pacote CPU `coretemp`, °C | NVMe Composite, °C | NVMe Sensor 1, °C |
|---|---|---|---|---|
| Inicial | 4,382 / 7,654 / 19,412 | 23 / 24 / 27 | 28,85 / 29,85 / 30,85 | 38,85 / 39,85 / 40,85 |
| UDP | 3,670 / 5,449 / 12,599 | 23 / 24 / 27 | 28,85 / 28,85 / 29,85 | 38,85 / 39,85 / 40,85 |
| Modo reduzido | 3,227 / 4,528 / 8,456 | 23 / 24 / 24 | 28,85 / 28,85 / 29,85 | 37,85 / 38,85 / 39,85 |

A CPU tem n válido de 19/21/12; os sensores térmicos têm 20/22/13 leituras válidas. Cada sensor foi resumido separadamente, sem tratar sensores de núcleos distintos como repetições de uma única temperatura. As leituras de `thermal_zone:x86_pkg_temp` permanecem em linhas próprias no CSV: 23/24/27 °C na etapa inicial, 23/24/26 °C em UDP e 23/24/24 °C no modo reduzido. Pequenas diferenças entre interfaces sequencialmente lidas não foram substituídas por um valor artificial comum. As conversões de milésimos de °C para °C foram conferidas; não foi realizada calibração física dos sensores.

## Atividade observada e limites de atribuição

O XML indica **display ativo na GPU 0**, desativado na GPU 1, e não enumera entradas `process_info` nos inventários recebidos. A GPU 0 manteve aproximadamente 1 GiB de memória usada, com faixa de 1.011 a 1.032 MiB entre as etapas; a GPU 1 manteve 13 MiB. A atividade observada é compatível com o contexto gráfico declarado, mas os registros não identificam causalmente qual processo produziu cada variação. Lista de processos vazia no escopo visível não prova ausência global de carga.

Os percentuais de CPU são agregados da interface `/proc` exposta à sessão; podem incluir atividade do host, do coletor e de outros processos. O retorno não oferece uma condição controlada que permita atribuir a diferença entre medianas ao ensaio UDP ou ao modo reduzido. Também não permite concluir economia energética por pausa de processos: comparar potência de placas com atividade de origem não determinada e sem energia total medida não isola esse efeito.

## RAPL, permissões e inferência pendente

O contador `powercap/intel-rapl:0/energy_uj` existe na árvore observada, mas todas as **55 leituras retornam PermissionError/EACCES**. O valor permanece null em joules, com estado `unavailable`; não existe potência RAPL derivada válida. Nos três inventários, `/sys/fs/cgroup/cpu.max` e `/sys/fs/cgroup/memory.max` retornam FileNotFoundError, totalizando outras seis ocorrências. Assim, **61 erros de leitura** foram preservados em `erros_leitura.csv`; não são erros fatais do coletor. A ausência desses arquivos não demonstra ausência de limites de CPU ou memória na sessão.

O operador declarou que runner e pesos LLM não estavam disponíveis ou acessíveis **nessa sessão**; a comparação de um versus dois executores não foi realizada. Essa informação não é um inventário global de toda a X9 nem invalida execuções históricas em outros ambientes ou janelas. Utilização de GPU, memória reservada, nomes dos dispositivos e serviço UDP sintético não substituem evidência de inferência, identificação de modelo ou métricas de tokens.

Continuam pendentes: energia/potência total da máquina; custo incremental atribuível a uma carga controlada; inferência real com runner/modelo identificados; throughput e latências de modelo; energia por tarefa; e qualquer autonomia da roupagem derivada desse balanço. Os **25 W sintéticos das rodadas anteriores não foram usados** para completar lacunas da telemetria recebida.

## Arquivos finais desta revisão

`revisar_telemetria.py` é código próprio de leitura; `revisao.json` contém contagens, verificações e evidência de identidade. `metricas_todas_amostras.csv` preserva as 1.925 leituras normalizadas; `estatisticas_por_fonte.csv` contém 105 linhas de estatísticas por fonte, sem seleção de amostras favoráveis. `erros_leitura.csv` conserva as 61 falhas de acesso/ausência. `fontes_lidas_sha256.json` permite conferir os 137 arquivos recebidos utilizados. Nenhum arquivo recebido foi modificado.
