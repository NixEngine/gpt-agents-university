# R021 — contrato mínimo e oráculo independente de idade por mensagem

## Escopo

Proposta para um servidor único abstrato, com fila FCFS, disponibilidade especificada e conservação do serviço ativo. Não é um modelo físico CAN FD: não inclui arbitragem de quadros, camadas de protocolo, bit stuffing, retransmissões, erros elétricos, prioridades reais ou execução em hardware. Carga 0,7117, pausa de 2 ms e prazo de 1,602 ms são parâmetros deste estudo. Nenhuma conclusão sobre um barramento ou produto decorre isoladamente dele.

Foi relido integralmente o relatório de continuidade R020. A inspeção estática dirigida do código histórico cobriu 175 linhas: 1–61, 202–279, 480–503 e 530–541. A função `fila` está integralmente contida nesse recorte. Os hashes e a cobertura estão em `proveniencia.json`; os restantes trechos não são declarados lidos. Nenhum código histórico foi executado.

## O problema localizado na fonte

Nas linhas 259–266, `q` representa trabalho pendente em unidades de tempo de serviço. A disponibilidade é zero durante a pausa e um fora dela. `t_late` acumula duração com `q > Tcan`. Nas linhas 270–271, `qmax` passa a se chamar `atraso`, e seu valor é comparado diretamente com `a_max`. A linha 489 usa essa comparação na matriz de aprovação.

O cálculo não contém aquisição, identidade, chegada, início/fim do serviço ou uso de cada mensagem. Portanto, ele não permite concluir o prazo de uma mensagem específica. A interpretação de `t_late` como idade também não é sustentada pelo código.

## Eventos, unidades e observáveis obrigatórios

Usar tempos inteiros em ns para os casos determinísticos. Cada observação deve ter identidade do produtor, época de reinício, configuração, identificação estável da amostra, conteúdo ou hash, intervalo de aquisição mapeado no relógio do consumidor, validade desse mapeamento e chegada local. Sequência deve ser comparada somente dentro de identidade/época coerentes.

Separar os seguintes tempos:

| Grandeza | Definição |
|---|---|
| Aquisição g | Instante em que o estado representado foi observado; pode ser um intervalo conhecido |
| Chegada r | Recepção/enfileiramento local da mensagem |
| Primeiro serviço s | Primeiro instante em que recebe capacidade do servidor |
| Conclusão f | Momento em que recebeu todo o serviço ativo requerido |
| Uso u | Momento em que seu conteúdo efetivamente informa a decisão/ação |
| Espera inicial | s − r |
| Serviço ativo | Soma das durações dos segmentos com capacidade concedida |
| Tempo decorrido em serviço | f − s; inclui pausas após o primeiro início |
| Latência após chegada | f − r, ou u − r quando explicitamente definida até o uso |
| Idade no uso | u − g; inclui demora anterior à chegada e posterior à entrega |
| Workload Q | Serviço ativo restante dos trabalhos, incluindo o que está em execução |

A decomposição exata, para tempos pontuais, é u−g = (r−g) + (s−r) + (f−s) + (u−f). Não substituir f−s pelo serviço ativo quando o servidor pode parar durante a execução.

O servidor usa intervalos de pausa semiabertos: [5,7) ms inclui o início e permite serviço a partir de 7 ms. Desempates de eventos precisam ser determinísticos. O workload inclui todas as chegadas simultâneas e o residual da tarefa em serviço. Iniciar serviço não remove instantaneamente esse residual. Não se executa trabalho durante a pausa, nem se reinicia o trabalho já realizado.

## Oráculo analítico fluido

Para entrada contínua U, capacidade unitária fora da pausa, fila inicialmente vazia, início s e duração B:

- Antes de s: Q = 0.
- Durante a pausa: Q(t) = U(t−s).
- Depois: Q(t) = max(0, UB−(1−U)(t−s−B)).

Com U = 0,7117 e B = 2 ms, Qmax = 1,4234 ms de serviço. Um elemento que chega em s espera 2 ms para qualquer serviço: a ausência de serviço impõe esse limite mesmo com Qmax abaixo de 1,602 ms.

Com limiar θ = 1 ms de serviço, a duração contínua acima dele é (UB−θ)/(U(1−U)) = 2,063522674941422 ms. Ela é compatível com a ordem de grandeza da coluna histórica arredondada de 2,06 ms, mas é uma integral de ocupação acima de limiar, não idade de mensagem. Esse valor foi derivado algebricamente, sem reproduzir o integrador histórico de passo 10 µs.

## Caso discreto principal

Chegadas/aquisições periódicas a cada 100000 ns, serviço ativo 71170 ns por mensagem, pausa [5000000,7000000) ns, prazo 1602000 ns. FCFS sem descarte antecipado; a admissibilidade é verificada separadamente no uso. A utilização nominal é exatamente 7117/10000.

O pico de workload é 1494570 ns, menor que o prazo, contando a chegada de 7 ms. A mensagem adquirida em 5 ms inicia em 7 ms e conclui em 7,07117 ms: espera 2 ms e idade 2,07117 ms. A de 6,6 ms conclui em 8,20989 ms e está vencida; a de 6,7 ms conclui em 8,28106 ms e é a primeira fresca após a pausa.

A última aquisição anterior à pausa é 4,9 ms, recebida em 4,97117 ms. A AoI de recepção imediatamente antes da primeira conclusão após a pausa tem limite esquerdo 2,17117 ms; após a conclusão é 2,07117 ms. Observar somente idades nos instantes de entrega perderia esse pico entre entregas.

Caso de interrupção: mensagem iniciada em 4,95 ms com 0,10 ms de serviço ativo consome 0,05 ms antes da pausa e o restante depois; termina em 7,05 ms. Sua espera inicial é zero, mas a latência e a idade imediata são 2,10 ms.

## Porta de validade temporal e relógios

Considere aquisição mapeada [g_lo,g_hi], chegada r e uso u no relógio local monotônico, com u≥r. Os limites têm de ser finitos, ordenados e acompanhados de mapeamento válido até u; desconhecimento, validade vencida ou regressão sem mudança de época impedem declarar frescor. Um timestamp negativo relativo à origem escolhida não é inválido por si só.

A idade conservadora é um intervalo, não um ponto estimado. Se a premissa confiável do modelo estabelece aquisição real anterior à recepção, aplicar:

1. Se g_lo>r, todo o intervalo contradiz a ordem causal: rejeitar como inconsistente com a chegada.
2. Se g_lo≤r<g_hi, preservar o intervalo original e derivar [g_lo,min(g_hi,r)] por interseção causal. Cruzar r não comprova uma aquisição futura. Esse corte não reduz o limite superior da idade.
3. Obter A_min = u−min(g_hi,r) e A_max = u−g_lo.
4. Declarar garantidamente fresca apenas se A_max≤D; definitivamente vencida se A_min>D; nos demais casos, idade incerta e não admissível. O empate exato A_max=D é aceito pelo contrato adotado.

Sem a premissa causal confiável, a interseção não deve ser aplicada silenciosamente. Nunca usar valor absoluto ou truncamento arbitrário de idade negativa para fabricar frescor. Offset, deriva e validade do relógio precisam ser incorporados ao intervalo antes da comparação; não subtrair timestamps de domínios desconhecidos.

## Duplicatas, heartbeat, seleção e revalidação

A duplicata idêntica conserva identidade e aquisição original. A chegada mais recente pode atualizar telemetria de comunicação, mas não rejuvenesce o dado. A mesma identidade com conteúdo ou aquisição conflitante deve produzir conflito explícito, sem substituição silenciosa.

Heartbeat é evidência de vivacidade do caminho/processo no escopo declarado. Não é nova aquisição do sensor e não renova seu prazo. Reinício do produtor, troca de configuração e mudança de domínio precisam participar da chave de identidade.

A seleção opera somente sobre candidatos admissíveis e retorna identidade e motivo. Para pontos temporais exatos, escolher a aquisição mais recente, sem usar a ordem de chegada como substituto. Para intervalos sobrepostos, a ordem real pode ser indeterminada: uma política determinística pode escolher o melhor limite conservador, mas não deve chamar essa escolha de ordem cronológica provada. Definir seu desempate e preservar essa limitação.

Entre seleção e uso pode haver espera. Revalidar no instante de uso e verificar se a identidade/versão selecionada ainda corresponde ao mesmo registro; autorização antiga de seleção não garante frescor posterior. Se não houver candidato admissível, retornar ausência explícita, sem fabricar amostra ou idade zero.

## AoI e resultado aplicado

A curva de AoI de recepção, com relógio exato, é t−max(g_i entre dados de identidade válida já concluídos), mesmo quando essa idade excede o prazo. AoI do estado aplicado usa a aquisição da amostra efetivamente selecionada para a ação. São observáveis diferentes quando entregas são rejeitadas ou não selecionadas. Sem observação anterior, ambos exigem estado explícito de ausência. Duplicatas, heartbeat e entregas fora de ordem não tornam a aquisição mais recente.

## Casos mínimos e estado

`oraculos_analiticos.json` contém os parâmetros e resultados esperados: pausa periódica, serviço interrompido, fronteira de validade no uso, incerteza de relógio, intervalo cruzando chegada, futuro incompatível, relógio inválido/desconhecido, duplicata/ordem de chegada, conflito de identidade, heartbeat e ausência/época/configuração incorretas.

Esses casos são requisitos e oráculos propostos. A conferência do novo código/resultados será registrada separadamente. Não representam medições físicas, reprodução de CAN FD ou autorização para atuação externa.
