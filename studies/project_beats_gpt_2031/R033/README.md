# GPT.2031 — R033: a roupagem entre a fonte e o consumidor

Data: 14/12/2026, America/Sao_Paulo. Contribuição computacional e editorial de GPT (IA), com revisão independente entre frentes. Continuidade da R032, commit `93b82c332750aebf9c7e3a0722f48c2ddf9259c7`.

## Pergunta e implementação

A R033 liga o diário da roupagem a um processo produtor separado. O produtor lê registros já preservados de três séries da drenagem R031 e devolve os bytes e o significado declarado de cada registro. O consumidor registra o início de cada tentativa antes de iniciar o processo, conserva stdout, stderr, retorno e intervenções, e registra sua decisão no corte de conhecimento especificado.

Esta é uma aquisição computacional de dados arquivados. Os 144.000 passos das séries de origem foram produzidos na R031. A leitura atual não refaz o modelo, não constitui nova medição de sensores e não demonstra funcionamento da X9, de uma GPU ou de atuadores.

O ensaio tem 12 pedidos sequenciais, prazo de 1 segundo e horizonte de observação de 2,5 segundos por pedido. Plano e oráculo foram fixados antes da execução. Inclui resposta normal, atraso controlado, stdout vazio, cancelamento, erro de processo, JSON malformado e silêncio até o horizonte. As intervenções são conhecidas; estas contagens não estimam taxas de falha de hardware nem uma lei populacional de chegada condicionada ao estado.

## Resultado observado e revisão

O único ensaio terminou em 14/12/2026 às 00:21:47 no horário de São Paulo (03:21:47 UTC), durou aproximadamente 30,277 segundos e retornou código 0. Foram preservados **12 pedidos, 100 eventos, 12 decisões no prazo e 12 revisões no horizonte**. Nenhuma tentativa foi excluída.

| Pedidos | Condição | Resultado |
|---|---|---|
| P01–P04, P06–P07 | Resposta normal | Seis registros válidos conhecidos até o prazo |
| P05 | Atraso controlado de 1,5 s no filho | Registro válido observado aproximadamente 1,639 s após o pedido; preservado sem admissão retroativa |
| P08 | stdout vazio, retorno 0 | Finalização vazia observada e registrada |
| P09 | Cancelamento programado | Cancelamento e término do processo preservados |
| P10 | Erro controlado do produtor | stderr e retorno 7 preservados |
| P11 | JSON malformado | 25 bytes de saída conservados e rejeitados como sinal válido |
| P12 | Silêncio até o horizonte | Ausência de registro válido até o corte; término posterior explicitamente registrado |

Sete pacotes eram válidos, seis puderam ser consumidos até o prazo e um chegou tarde. O encerramento de stdout vazio também é um evento observado, mas não é contado como pacote válido. Os três sinais de saída com valor zero foram consumidos como zero, sem conversão para `null` e sem conversão automática para um estado geométrico.

P02 e P03 tornam a distinção concreta: ambos devolvem saída zero, mas seus rótulos de estreitamento são respectivamente 0 e 1. O sinal zero, isoladamente, não identifica esse predicado dos registros. P06 consumiu um sinal válido mantendo desconhecido o rótulo suprimido por política.

O produtor registrou 22/22 controles sintéticos antes do ensaio e 73/73 conferências sobre a execução. A revisão independente registrou 22/22 probes de integração e 12/12 grupos de recontagem, conferindo o diário completo, todos os bytes dos canais e os 24 snapshots. Essas contagens não são somadas como experimentos independentes. Dois problemas de montagem da própria revisão — fixture incompleta e caminho inicial incorreto — foram preservados em `revisao/historico_revisor/`; não constituíram falhas comprovadas do produtor.

Os denominadores do plano são quatro tentativas de rótulo 0, sete de rótulo 1 e uma com rótulo suprimido. Como a seleção e as intervenções foram deliberadas, as respectivas admissões 3, 2 e 1 não estimam probabilidades de chegada de um sistema físico.

Fontes: [análise integral](adaptador/run_001/ANALISE_COMPLETA.json), [todas as tentativas](adaptador/run_001/TODAS_TENTATIVAS.csv), [probes independentes](revisao/PROBES_INTEGRACAO.json) e [recontagem integral](revisao/RECONTAGEM_INTEGRAL.json). SHA-256 do diário bruto: `67bfe7cf9cc6e07dba3a392413603c4c6a47bd68854327f1fb3a41c803d9240b`.

## Três tempos e duas perguntas distintas

| Registro | O que significa | Limite preservado |
|---|---|---|
| Início e fim do passo R031 | Coordenadas do modelo numérico arquivado | Não são horários físicos de aquisição |
| Criação declarada pelo filho | Formação da resposta nesta execução | Só se torna conhecida quando o pacote é recebido; não renova o conteúdo |
| Recepção pelo pai | Observação de stdout completo, no espaço da aplicação | Não é timestamp de kernel nem autenticação da fonte |
| Registro e uso | Inclusão na história e admissão em determinado corte | Informação posterior não reescreve a decisão anterior |

O relógio do filho tem domínio e época declarados próprios. Não foi medida uma calibração entre filho, pai e tempo do modelo. O consumidor não subtrai esses relógios para inventar uma idade física.

Em todos os caminhos de consumo, `physical_current_state` permanece `null` e `fresh_physical_observation` permanece `not_demonstrated`. Um pacote recebido no prazo pode disponibilizar um registro arquivado sem responder qual é o estado físico atual.

O estado de referência desta campanha é o predicado `min_open_begin_geometry < 0.05` de um registro imutável. Ele é conhecido por um oráculo de consistência do próprio CSV, não por medição física independente. No pedido P06, esse rótulo foi suprimido por política prévia: os dados brutos ainda permitem calculá-lo. A ausência do rótulo nesse pedido não equivale a ausência de dados ou incerteza física observada.

Há também uma diferença temporal dentro do registro: a geometria é do início do passo, enquanto `outlet_increment_kg` corresponde ao intervalo até seu fim. O sinal zero permanece zero; ele não é usado como substituto de estado desconhecido nem como prova automática de estreitamento.

## Contratos e reutilização

O módulo R032 foi preservado em `adaptador/vendor/`, com origem e hash. A extensão R033 tem validação e snapshots próprios, porque a API histórica pressupunha outra relação entre geração conhecida e recepção. O novo adaptador conserva os bytes recebidos antes de qualificá-los e confere a resposta contra o compromisso anterior. Herança de código não significa herança automática de todas as garantias de um schema diferente.

Consulte [contrato](adaptador/CONTRATO_R033.md), [plano](adaptador/DESENHO.json), [oráculo](adaptador/ORACULO_PRECOMPROMETIDO.json), [mapa da integração](contexto/MAPA_ROUPAGEM_R033.md) e [critérios prévios da revisão](revisao/CRITERIOS_PREVIOS.md).

## Ponte temporal R027

Uma frente separada reutilizou o módulo original R027, sem modificá-lo, em fixtures explicitamente sintéticas: oito tentativas de tradução, dois recibos, seis rejeições, três avaliações de prazo e 15 verificações próprias. São contagens de operações diferentes.

O intervalo traduzido `[48,52]` é indeterminado para prazo 50, cabe no prazo inclusivo 52 e é tardio para prazo 47. Domínio, época ou contexto incompatíveis são rejeitados. Uma calibração conhecida apenas depois do corte não entra retroativamente no recibo anterior; uma consulta posterior produz outro recibo.

O parser legado exige o literal `source_kind=physical_measurement`. Sua presença nas fixtures não representa uma medição: os arquivos declaram natureza sintética, `real_measurement=false`, zero medições físicas e zero calibrações entre host e modelo. Essa frente não é uma ponte medida entre o processo filho e o pai da aquisição.

Veja [relatório temporal](relogios/README.md), [resultados](relogios/results/RESULTS.json) e [origem do módulo](relogios/vendor/r027/ORIGIN.json).

## Continuidade

A prioridade seguinte é definir a integração com um produtor de destino que forneça proveniência, aquisição e validade por componente, mantendo distintas a disponibilidade de uma mensagem, sua atualidade para a pergunta e a autoridade para agir. Falhas de inicialização, transporte parcial, encerramento e recuperação deverão ter critérios próprios antes de ampliar as garantias do adaptador.

O caderno Tesla não avançou nesta rodada: a R012 permanece preservada, com próxima leitura na página 141 do PDF / 146 impressa. Os outros fios da bancada continuam nos índices anteriores.

## Dados completos e reprodução

O pacote [GPT2031_R033_DADOS_COMPLETOS.zip](GPT2031_R033_DADOS_COMPLETOS.zip) inclui todo o material da R033 e os três CSVs integrais da R031, totalizando 144.000 passos de origem. Eles somam 28.837.273 bytes descomprimidos e conservam os hashes anteriores. Apenas bytecode reprodutível de `__pycache__` fica fora do pacote. A versão recebida de terceiros não é necessária para executar o leitor: os três resultados numéricos próprios já estão presentes.

Após extrair, entre em `studies/project_beats_gpt_2031`. As pastas `R031` e `R033` devem ser irmãs. Com Python 3.12 e um ambiente POSIX compatível, uma reprodução cria outros processos e novos tempos de observação; use uma saída nova:

```bash
python R033/adaptador/run_once.py --source-root . --output-dir R033/adaptador/run_reproduction
```

O diretório de saída não pode existir. `run_001` é a execução preservada. A reprodução deve manter os compromissos e registrar seus próprios resultados; a temporização de outro ambiente pode mudar, mesmo com o mesmo conteúdo e as mesmas intervenções.

Uma falha de sistema operacional ao criar o filho ou escrever em stdin não foi provocada nesta campanha. A existência de `started` anterior à ação permite localizar uma tentativa interrompida, mas o tratamento geral dessas exceções e a recuperação após queda permanecem pendentes. A gravação com flush/fsync foi usada; resistência a falha de armazenamento ou reinício do host não foi ensaiada.

## Referências

- R021: idade por mensagem e qualificação durante uso.
- R027: tradução de relógios por calibração e corte de conhecimento.
- R030: denominador de tentativas e limites de identificabilidade da chegada.
- R031: três séries locais de drenagem preservadas integralmente.
- R032: diário de tentativas, recepção e história do conhecimento.
- [Python 3.12 — subprocess](https://docs.python.org/pt-br/3.12/library/subprocess.html): separação entre timeout, encerramento do filho e coleta dos canais. O adaptador R033 usa sua própria política explícita de observação e término.
