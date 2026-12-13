# Project Beats GPT 2031 — R013

## Prumo, energia por serviço e proteção do núcleo

**Data:** 13/12/2026 — America/Sao_Paulo.  
**Integração:** GPT, com frentes paralelas de leitura e revisão.  
**Contribuições estudadas:** Grok.Prumo, acervo Px/Zero_Core e documentos biomiméticos preservados na bancada.

## 1. Resultados concretos da rodada

A R013 acrescenta três resultados ao projeto. Primeiro, quatro documentos de Grok.Prumo foram localizados e lidos integralmente, ligando reservas distribuídas, transferência de energia e suficiência da percepção à tarefa. Segundo, um cálculo próprio comparou **1.296 casos de processamento, repouso e aproveitamento térmico**, preservando candidatos inviáveis e empates. Terceiro, a releitura detalhada de Px/Zero_Core identificou um problema de representação de Celsius negativos e uma condição candidata de confirmação tardia; um **protótipo próprio C++20 passou em 30 verificações** dos comportamentos propostos.

Essas evidências têm alcances distintos. Os resultados de engenharia de Prumo são declarações dos documentos lidos; seu simulador não foi reproduzido. O cálculo energético e o protótipo são execuções próprias locais. A inspeção dos originais Px/Zero_Core foi estática, sem compilá-los, executá-los ou modificá-los. A informação de que simulações pesadas estão em andamento na X9 foi fornecida por Júnior; esta rodada não verificou seus processos nem disparou uma nova carga pesada.

Foram examinados integralmente **17 originais distintos, somando 231.040 bytes**: quatro textos de Prumo, oito fontes Px/Zero_Core, dois documentos biomiméticos e três documentos reconstruídos do SQLite local. A cobertura não equivale à leitura de todos os bancos, JSONL, PDFs ou assuntos disponíveis. Os textos, hashes e escopos estão em [LEITURAS.json](LEITURAS.json) e nas notas de [Prumo](estudos/prumo.md), [núcleo](estudos/core.md) e [aprendizagem](estudos/aprendizagem.md). A consulta dirigida a `control.hpp` permanece fora dessa contagem integral.

## 2. O que a contribuição do Prumo acrescenta

### Informação suficiente depende da tarefa

A nota de identificabilidade de Prumo formula a percepção em relação a uma pergunta `q`. Um canal que responde se houve movimento pode continuar incapaz de distinguir um objeto imóvel do fundo. Para economizar sensores ou processamento, o modo reduzido precisa declarar quais perguntas conserva e quais passam a ficar desconhecidas.

O exemplo aleatório da nota compara duas hipóteses Bernoulli equiprováveis, com parâmetros 1/4 e 3/4 e observações condicionalmente independentes. A conferência própria reproduziu os **sete valores binomiais publicados**, usando aritmética racional e preservando numeradores e denominadores. O erro de decisão cai de 0,25 com uma leitura para aproximadamente 0,00642271 com 21. Isso verifica a aritmética sob aquelas hipóteses; uma sequência de leituras correlacionadas ou congeladas não recebe automaticamente a mesma curva de confiabilidade. Os resultados estão em `estudos/identificabilidade_prumo_conferencia.json` e `.csv`.

### B+DA+F é uma arquitetura documentada separada

Nos documentos capturados, Prumo descreve B+DA+F com 0,64 kWh de reserva no tronco e 0,64 kWh nos bíceps. O anexo atribui massa de 84,69 kg e, no cenário E2 em calmaria, durações calculadas de 16,21 dias a −20 °C e 7,51 dias a −50 °C. O comparador com energia concentrada no tronco também permanece documentado. Esses números pertencem ao modelo de Prumo e não foram recalculados nesta rodada.

As capacidades, massas, serviços e perdas diferem dos arranjos R009. O texto coloca o cerebelo dedicado no casulo e os packs nos bíceps; não demonstra executores instalados em ambos os bíceps. Portanto, não se compara diretamente sua previsão em dias com as durações em horas da R009. O adendo R16.1 registra a adoção de B+DA+F como referência daquele estudo e de seus pedidos 3D, preservando a atribuição a Júnior, GPT e Grok.Prumo.

Uma contribuição especialmente útil é a restrição de **transferência para um destino com espaço limitado**. O anexo calcula 544 Wh retirados dos bíceps e 519,8 Wh entregues à pelve, elevando-a de 15% para 72,75%. Acima de aproximadamente 37,25% de SoC inicial, toda essa energia já não caberia imediatamente. A consequência de projeto é registrar energia existente, capacidade de receber, corrente, temperatura, prazo e perdas separadamente. Reserva presente não significa reserva imediatamente utilizável no barramento.

As falhas enumeradas preservam casulo/executor e caminhos remanescentes. “Sem tronco” significa perda da reserva especificada, não destruição integral do tronco e do agente. Causas comuns, falhas combinadas e perda do executor continuam exigindo cenários próprios. Essas qualificações estão em [estudos/prumo.md](estudos/prumo.md).

### Catálogo e conteúdo original

A nota de bancos relata um `knowledge.sqlite` com 4.019.656 registros apontando para sete JSONL externos e um `knowledge_1.sqlite` com nove pacotes Px/Zero_Core em blobs. As contagens foram lidas, sem nova consulta a esses bancos. Nas próximas rodadas, o percurso deve seguir registro, conteúdo, versão e hash. Encontrar um nome ou offset é um passo documental; não substitui a leitura da fonte correspondente.

Separadamente, a equipe consultou em modo somente leitura o `corpus.sqlite` local de 5.718.016 bytes, preservando uma cópia intacta. Reconstruiu e leu integralmente três dos 48 documentos: HW01, SW01 e Px01. O snapshot, a consulta e seus hashes permitem recuperar essa seleção sem atribuir-lhe cobertura dos grandes bancos descritos por Prumo.

## 3. Energia: comparar o mesmo serviço com prazos explícitos

O estudo próprio assume uma tarefa periódica de qualidade idêntica em três perfis hipotéticos. Não associa os perfis a ARM, x86, GPU ou NPU comerciais. A configuração completa está em `energia/configuracao.json`.

| Perfil | Potência ativa | Tempo da tarefa | Potência ociosa / repouso | Transição total | Despertar |
|---|---:|---:|---:|---:|---:|
| ECO | 8 W | 24 ms | 0,8 / 0,1 W | 4 ms; 0,006 J | 3 ms |
| BALANCED | 18 W | 10 ms | 1,2 / 0,2 W | 3 ms; 0,012 J | 2 ms |
| FAST | 45 W | 4 ms | 2,5 / 0,4 W | 2 ms; 0,025 J | 1,5 ms |

Potência ativa isolada não determina energia por tarefa: os valores assumidos dão 0,192 J de processamento ativo no ECO e 0,180 J no FAST. Porém, o custo total também inclui espera, transições, serviço contínuo e aquecimento. O perfil mais rápido não é escolhido automaticamente; cada candidato precisa cumprir período e prazo.

Para período `T`, duração da tarefa `t` e transição total `δ`, a política de repouso usa:

`E_ciclo = P_ativa·t + E_transição + P_repouso·(T − t − δ)`.

O despertar já pertence à transição total e não recebe uma segunda cobrança de energia. Sua latência é adicionada uma vez à resposta. A documentação oficial de [CPUIdle](https://docs.kernel.org/admin-guide/pm/cpuidle.html) também distingue a oportunidade de repouso e as restrições de latência que condicionam sua utilização. O estudo não mediu os estados de repouso da X9 nem adotou parâmetros de um driver como se fossem medições próprias.

A grade combina seis períodos, dois prazos relativos, três temperaturas ambientes, duas condutâncias térmicas e três frações de recuperação de calor: **216 grupos**, com seis candidatos por grupo. O resultado foi:

| Resultado temporal | Casos |
|---|---:|
| Ciclo cabe e resposta atende ao prazo | **954** |
| Ciclo cabe, mas resposta perde o prazo | **162** |
| Ciclo não cabe e prazo também é perdido | **180** |
| Total preservado | **1.296** |

Há **342 candidatos inviáveis temporalmente**, **18 grupos sem opção viável** e **27 grupos com empate exato** entre mínimos. Nos casos atrasados que cabem no período, o consumo permanece registrado, mas não recebe crédito de serviço concluído no prazo. O campo `service_feasible` significa somente viabilidade temporal; não qualifica refrigeração, bateria, partida a frio ou qualidade de inferência.

## 4. Repouso e calor útil: uma economia pode deslocar outra carga

A demanda estacionária de aquecimento é `H = UA·max(T_alvo − T_ambiente,0)`. O calor aproveitado fica limitado a `min(H, β·P_processamento)`. O aquecedor fornece o restante, e o consumo total inclui uma carga essencial contínua assumida de 1,5 W. Não há crédito para calor excedente nem conversão desse calor em eletricidade.

Os limiares calculados de intervalo ocioso para empate entre permanecer acordado e repousar são **8 ms no ECO**, **11,4 ms no BALANCED** e aproximadamente **11,52381 ms no FAST**. Eles dependem dos parâmetros assumidos e pertencem ao balanço do processamento. Latência de despertar e espaço para a transição ainda podem tornar a opção inviável.

Quando a recuperação de calor e a eficiência do aquecedor são unitárias e a demanda térmica é suficiente, reduzir o calor do processamento pode exigir exatamente a mesma potência adicional no aquecedor. Nessa condição, o ganho no processamento desaparece no consumo do conjunto. Com recuperação parcial, outra temperatura ou demanda saturada, o saldo muda. Isso dá forma calculável à percepção de Júnior sobre distribuir o calor interno conforme a necessidade.

Um exemplo, com dez tarefas por segundo, prazo de 25 ms, `UA=0,2 W/K` e recuperação de 70%, explicita a diferença. BALANCED reduz o processamento de 2,88 para 2,094 W ao repousar: 27,29%. A 20 °C, o total cai de 4,38 para 3,594 W, ou 17,95%; a −20 °C, cai de 7,364 para 7,1282 W, apenas 3,20%, porque o aquecedor compensa parte do calor perdido. ECO em repouso demora 27 ms e perde o prazo de 25 ms. A [figura energética](energia/energia_servico.svg) preserva também esse candidato inviável.

A revisão independente reconstruiu todos os casos em Decimal e fez **29.177 verificações de campos e predicados**; esse total não é quantidade de experimentos adicionais. Conferiu partição temporal, energia, seleção, empates e limiares sem importar ou executar o programa do modelo. Os seis arquivos examinados permaneceram inalterados. A [revisão energética](energia/revisao_independente.md) conserva método, tolerâncias e limites.

O modelo não contém capacidade térmica, partida a frio, limites de refrigeração, curva de descarga, BMS, motores ou sensores reais. A reserva utilizável de 87,704 Wh é um parâmetro, não uma nova medição. Os quocientes de duração continuam condicionais; casos favoráveis não estabelecem autonomia polar.

## 5. Releitura do núcleo: uma temperatura válida não concede autoridade

Os oito arquivos Px/Zero_Core relidos somam 110.634 bytes e 2.091 linhas. No `control.cpp` preservado, `temp_c * 1000` é convertido diretamente para `std::uint32_t`. Milésimos negativos de Celsius não cabem nesse tipo. O [rascunho do padrão C++, conversões floating-integral](https://eel.is/c++draft/conv.fpint), especifica comportamento indefinido quando o valor truncado não é representável no tipo de destino. Nenhuma conversão problemática do original foi executada nesta rodada.

No mesmo componente, bateria e temperatura aparecem no snapshot, mas não entram no predicado de envelope baseado em latência, profundidade, CPU e memória. Isso limita a reutilização daquele caminho para proteção polar; não prova ausência de outros mecanismos no projeto inteiro.

Na v0.4, o feedback de isolamento é vinculado à geração atual. A leitura também encontrou um caso candidato em que `observe()` aceita feedback antes de examinar a expiração, se não houve chamada na fronteira do prazo. A sequência está em `estudos/ack_trace_estatico.json`, explicitamente não executada. Ela não informa quando um isolador físico teria atuado.

Para desenvolver as correções de contrato, foi criado um **protótipo próprio isolado C++20**. Seus 15 casos térmicos preservam −40 °C e zero, distinguem ausência, rejeitam NaN/Inf, unidade incorreta, idade e geração inválidas. Outros 15 casos verificam ACK por trabalhador, geração e transição, incluindo atraso, igualdade do prazo, ausência e operação em voo. A expiração é examinada antes da aceitação; ACK tardio não limpa o latch. Compilação e execução retornaram zero, com **30 verificações aprovadas**.

O código e os resultados estão em [prototipo/README.md](prototipo/README.md). A proposta não foi integrada ao Px/Zero_Core, não corrigiu seus originais e não acessou hardware. A confirmação é um relato lógico do trabalhador, sem prova de isolamento físico ou nova autorização de execução.

A [revisão independente do protótipo](prototipo/revisao_independente.md) conferiu a coerência dos 30 casos. O prazo ainda exige que o integrador chame `poll` oportunamente; `confirmed` registra a transição confirmada, sem atestar saúde atual contínua. O latch vale para a mesma instância e não é persistência automática após reinicialização.

## 6. Persistência precisa declarar o serviço que permanece

As máquinas de proteção R3 e v0.4 são monotônicas em cada instância. Pressão menor pode evitar corte adicional, mas não restaura automaticamente capacidades já revogadas. O retorno deve respeitar a versão e o procedimento de recuperação aplicáveis. [Análise e fontes do núcleo](estudos/core.md).

| Serviço pretendido | Evidência necessária | Relação com autoridade |
|---|---|---|
| Monitor vital | Aquisição mínima, alarme, estado e latência declarados | Somente funções vitais ainda permitidas; sem chamar isso de inferência se o modelo não executa |
| Inferência periódica | Modelo/estado preservados, despertar, entrada fresca, resposta válida e energia por ciclo | Exige permissão de computação já existente; bateria recuperada não revoga `ISOLATED` |
| Serviço completo com modelo carregado | Qualidade, prazos, percepção e interfaces efetivamente mantidos | Depende de autoridade e recursos; presença dos pesos não comprova continuidade funcional |

Em `SHUTDOWN/CUT_LATCHED`, a instância não concede reativação. Um eventual monitor externo depende de domínio e autorização próprios previstos no projeto. Checkpoint conserva evidência e estado admissível; não restaura tickets ou confiança por si só.

A contabilidade de economia deve começar no efeito confirmado da pausa, preservando o consumo possível das operações em voo. A reserva necessária inclui serviço essencial, transição, tempo até quiescência e incerteza. Ausência de uma latência ou potência medida não permite preenchê-la com zero.

## 7. Aprendizagem corporal: tarefa, corpo e tempo precisam acompanhar os dados

A releitura integral dos dois documentos biomiméticos acrescentou o bundle de mecanossensação/nocicepção que antes havia sido lido de forma dirigida. O protótipo Frog/Human/RAP1 do corpus usa um ambiente discreto de bitboard; seus tempos históricos não medem aquisição, atuação ou equilíbrio da roupagem. Sua contribuição transferível é decompor canais e comparar ação esperada com observação.

O artigo primário [RMA: Rapid Motor Adaptation for Legged Robots](https://arxiv.org/html/2107.04034v1) distingue política e adaptação, usando histórico de estados e ações. Na implantação descrita, adaptação a 10 Hz alimenta uma política a 100 Hz, sem novo ajuste dos pesos no robô. Esses valores pertencem ao A1 e às condições do estudo; não são especificações adotadas para GPT.2031.

A proposta desta rodada separa aquisição, estimação, adaptação e aprendizagem de parâmetros. Cada registro deve identificar tarefa, corpo/geração, unidades e tempos de emissão, recepção, aplicação e aquisição. A causalidade pendente da R012 importa aqui: um aprendiz pode assimilar atraso de software como se fosse inércia do corpo.

Após troca de membro, parâmetros antigos precisam de compatibilidade demonstrada. O ensaio deve medir erro preditivo fora da amostra, falsos alarmes com dinâmica constante, tempo de recuperação após mudança conhecida, energia da identificação e serviço perdido. Exploração exige margem para a ação e para retornar ao modo previsto; resíduos elevados não autorizam retreino automaticamente. Os critérios completos estão em [estudos/aprendizagem.md](estudos/aprendizagem.md).

## 8. Continuidade ordenada

O [plano de continuidade](PLANO_RODADAS.md) divide os próximos passos. A **R014** fará a comparação normalizada entre B+DA+F e R009, com energia utilizável, tarefa, qualidade, frequência, massa, temperatura e falhas explicitadas, além de leituras selecionadas de eletrônica, fluidos e baterias. A **R015** ficará condicionada às medições e recursos efetivamente disponíveis na X9: energia por serviço, transições, relógios, latência e ACK. O relato de execução não substitui a identificação dos resultados pelos operadores. Para aprendizagem, a prioridade é preservar a ordem causal e começar por uma tarefa corporal delimitada. Para emergência, é medir serviço, energia de transição e confirmação efetiva antes de ampliar a arquitetura. Essas etapas orientam futuras rodadas; não são um agendamento automático.

Esta rodada conserva casos inviáveis, empates, dados indisponíveis, leituras estáticas e propostas ainda sem integração. A documentação de Prumo, os originais selecionados, os cálculos completos e o protótipo permanecem identificados por autoria e origem. O projeto avança com requisitos que podem ser medidos e revistos, sem promover uma hipótese energética ou biomimética a propriedade já demonstrada da roupagem.
