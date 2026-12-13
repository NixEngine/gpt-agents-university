# GPT.2031 — Adendo de medições para a bancada X9

**Destinatários:** GPT.PONTE, GPT.CEDRO e Gemini Antigravity X9. **Data:** 13/12/2026. **Estado:** adendo de coordenação para complementar a solicitação existente; publicação, recepção e execução são registradas separadamente no recibo da rodada.

## Finalidade e estado conhecido

Este adendo organiza os registros necessários para calibrar os estudos de energia e contenção. O usuário relata que simulações pesadas já estão em execução na X9; o estado atual desses processos não foi verificado nesta rodada. O documento não solicita nova carga, repetição de ensaios pesados ou alteração dos trabalhos em andamento. Priorizar registros existentes e instrumentos já disponíveis, dentro do envelope autorizado. Se faltar algum recurso, registrar a lacuna e seu efeito na interpretação.

A variante B+DA+F da coordenação Prumo deverá conservar sua identificação própria. Seus parâmetros podem orientar uma frente de comparação, preservando configurações originais e comparadores. Nenhuma previsão dessa variante será atribuída à R009 sem normalização de energia, serviço, ambiente e falhas.

## Identidade, carga e serviço útil

Para cada conjunto recebido, informar operador, data, versão e hash do executável, modelo e configuração utilizados; sistema operacional; hardware; processos concorrentes observáveis; política energética; estado inicial; e limites aplicáveis. Registrar o que é medição direta e o que resulta de cálculo.

Definir a tarefa antes de comparar consumo: entrada, saída esperada ou critério de qualidade, prazo, frequência, concorrência e condição de sucesso. Contar solicitações, respostas válidas no prazo, atrasos, erros e cancelamentos. Uma tarefa atrasada pode consumir energia, mas não entra no denominador de serviço útil concluído no prazo. Inferência, aquisição, treinamento e controle terão identificações distintas.

## Energia, transições e temperatura

Identificar o domínio de cada medidor: tomada, máquina, CPU, pacote, GPU, memória, conversor ou bateria. Informar unidade, resolução, intervalo de amostragem, cobertura temporal, método de integração e limitações conhecidas. Contadores devem incluir leitura inicial/final e tratamento de reinicialização ou retorno ao início da faixa. Potência de uma GPU não representa automaticamente a potência da máquina.

**RAPL indisponível significa energia indisponível, nunca zero.** Preservar código e motivo da falha de leitura. Não estimar joules a partir de utilização sem modelo calibrado e explicitamente separado. Registrar cargas concorrentes para evitar atribuir ao agente consumo de origem desconhecida.

Quando já houver dados de repouso e retomada, separar tarefa ativa, entrada, patamar de repouso e saída. Medir resposta desde o evento até a conclusão, incluindo despertar. Informar quais intervalos a energia de transição cobre, evitando cobrá-los novamente como repouso. Registrar temperatura e posição dos sensores, unidade, idade da amostra, ambiente e condição de aquecimento ou refrigeração. Contabilidade de calor útil exige demanda e caminho térmico identificados; temperatura isolada não mede calor recuperado.

## Relógios e causalidade

Preservar timestamps brutos monotônicos e o domínio de relógio de emissão, recepção, admissão, aplicação, retirada e conclusão. Se houver relógios distintos, declarar sincronização, offset, deriva e incerteza; diferenças entre domínios desconhecidos não serão apresentadas como latência.

Manter a ordem causal indicada pela R012: uma referência não pode ser aplicada antes de emitida e recebida. Ticks atrasados não poderão receber retrospectivamente um comando recém-chegado. Registrar TTL, geração e motivo de retirada em cada uso, inclusive quando expirarem dentro de um passo. Separar replay, planta numérica e efeito físico observado.

## ACK, geração e autoridade

A solicitação de pausa deverá identificar transição, instância do trabalhador e gerações relevantes. Registrar pedido, última operação iniciada/concluída, sequência e ACK efetivo. Distinguir pausa solicitada de quiescência confirmada. ACK antigo, de outra instância ou geração não confirma o trabalhador atual.

Verificar expiração antes de aceitar o ACK, inclusive quando ele chegar depois do prazo sem polling intermediário. Um ACK tardio não desfaz contenção. Preservar operações que atravessaram a solicitação e medir o custo de encerrá-las. Recuperação energética não concede autoridade para retomar trabalho rico.

## Entrega e critérios de aproveitamento

Devolver registros completos, configuração, manifesto, falhas e amostras faltantes com motivo, mantendo originais separados de correções. Evitar interpolação silenciosa, descarte de extremos ou substituição de valores ausentes por zero.

Um conjunto será aproveitável para calibração quando permitir identificar serviço, domínio energético e sequência temporal. Caso contrário, poderá sustentar apenas a parte observável. Avaliações corporais dependem adicionalmente de membro, instrumentação e envelope confirmados pelos operadores; este adendo não autoriza exploração física nova. Os dados poderão retornar pelo fio existente, sem pressupor que o documento já tenha sido recebido ou executado.
