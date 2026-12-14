# R030 — protocolo proposto para observar a lei de chegada

Este é um desenho de coleta a adaptar e validar. Não é um coletor já instalado, uma medição executada ou um contrato integrado à API da R029.

## Unidade de análise

Uma tentativa iniciada e identificada, com configuração e prazo definidos antes de avaliar sua entrega. O universo inclui tentativas sem resposta até o prazo; manter somente os pacotes recebidos elimina o denominador necessário para estimar disponibilidade.

| Campo | Finalidade e regra |
|---|---|
| `attempt_id`, sequência, origem | Relacionar solicitação, produção, transporte, decisão e revisão; detectar duplicação e lacunas |
| `configuration_id`, versão, modo | Separar imagem disponível, função habilitada, sensor configurado e alterações de política |
| `request_time`, `deadline` | Registrar início e prazo na escala declarada, com regra explícita para igualdade |
| `generation_time`, `receipt_time` | Separar idade da informação de atraso de transporte; ausência de um instante é `null` com motivo |
| `clock_id`, `epoch_id`, unidade | Evitar subtrações entre relógios ou reinícios não relacionados |
| transformação e incerteza dos relógios | Preservar parâmetros, validade da calibração e intervalos de tempo; não atribuir probabilidade ao intervalo sem distribuição |
| estado de referência, origem e confiança | Identificar estado por referência com cobertura conhecida, inclusive nas tentativas sem entrega; desconhecido permanece desconhecido |
| `state_reference_time`, intervalo de validade | Dizer a que instante ou intervalo o estado se refere: pedido, geração ou outro evento definido. O estado medido na revisão pode ser diferente do estado da tentativa |
| sinal e qualidade | Preservar o valor original, transformações e validação; registrar também recepções tardias |
| resultado da tentativa | No prazo, tardio, cancelado, erro declarado ou ainda sem evento até o horizonte de acompanhamento |
| informação admitida e ação tomada | Preservar o que estava disponível no instante da decisão |
| revisão posterior | Acrescentar o que se soube depois sem reescrever a decisão anterior |

Esses campos não asseguram autenticidade por si. A evidência de origem, a integridade do caminho e a validação do instrumento têm controles próprios. O modelo R030 trata um estado por tentativa; transferir o cálculo para estados que mudam durante aquisição exige definir a referência temporal e revisar a lei conjunta. Não se rotula retrospectivamente o estado passado com uma medição posterior de validade temporal desconhecida.

## Classificação temporal

Em um mesmo relógio qualificado e com deadline escalar D, um intervalo de recebimento [a,b] está certamente dentro de um prazo inclusivo se b <= D; está certamente depois se a > D. Se atravessa o prazo, a classificação permanece indeterminada. Um deadline incerto também exige propagação da incerteza. O protocolo não atribui 50% a um intervalo que cruza o limite.

“Ausente até D” é uma observação no prazo. Não é sinônimo de perda definitiva. A chegada após D acrescenta informação para a revisão. Se a observação termina antes de resolver a chegada, conservar o horizonte de acompanhamento e a condição de censura, em vez de substituir o tempo desconhecido por zero, pelo prazo ou por infinito.

## Estimativa sob um desenho declarado

Para um estrato de configuração e uma população de tentativas definidos, registrar N0 e N1 com estados de referência válidos, e K0 e K1 que chegaram no prazo. As razões K0/N0 e K1/N1 estimam as probabilidades de chegada somente sob as condições de seleção, estabilidade e referência declaradas. O prior amostral N1/(N0+N1) também depende da população amostrada. Estados desconhecidos devem aparecer em uma contagem separada.

Não combinar silenciosamente épocas distintas, cargas diferentes, políticas adaptativas ou tentativas escolhidas porque responderam. Se o desenho condiciona a inclusão à chegada, ele pode não estimar o prior da população de interesse. Se as tentativas forem dependentes no tempo, uma contagem nominal de N não estabelece N amostras independentes.

## Confronto das premissas

1. Separar dados usados para escolher a lei dos usados para avaliar previsões. Preservar ordem temporal e versões quando houver adaptação.
2. Comparar chegada por estado e configuração; distinguir incompatibilidade do modelo de simples ruído amostral com um método estatístico escolhido antes da avaliação.
3. Verificar a relação sinal–chegada dentro de cada estado. Receber somente sinais no prazo pode impedir essa comparação; uma via de recuperação posterior ou referência adicional pode ser necessária.
4. Quantificar a cobertura de estados conhecidos, ausências, sinais recuperados e relógios qualificados. Não avaliar apenas os casos em que todos os campos estão convenientes.
5. Propagar a incerteza admitida para a decisão. Registrar separadamente o critério: perda esperada sob uma lei, pior perda em um conjunto ou pior arrependimento.
6. Preservar todas as tentativas e exclusões justificadas. A R030 não fixa um tamanho amostral nem declara calibração concluída.

## Critério de encerramento de uma rodada de coleta

Entregar entradas completas, dicionário de campos, configuração versionada, quantidade e razões de exclusão, parâmetros estimados com seu método, resultados no conjunto de confronto e uma conclusão delimitada. A execução termina com um ponto de continuação. A rodada seguinte pode revisar o modelo, sem transformar a revisão em conhecimento disponível na decisão anterior.
