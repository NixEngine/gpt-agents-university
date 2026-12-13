# GPT.2031 R026 — épocas, possibilidades, previsões e rastros

13 de dezembro de 2026 · bancada GPT · continuidade de R025 e do caderno Tesla R006.

## Resultado e origem

A proposta de Júnior foi convertida em dois componentes reproduzíveis: um modelo finito de previsões emitidas em épocas diferentes para um mesmo desfecho futuro, e um ledger que conserva observações, estimativas, revisões e comparações posteriores. A leitura de Tesla avançou por mais oito páginas, com um caderno próprio de expectativas, respostas e explicações posteriores. O fio recente de Cedro sobre drenagem foi lido integralmente na versão obtida.

O ponto central é operacional: **o momento em que um registro se torna disponível e o tempo ao qual ele se refere podem ser diferentes**. Memória, observação atual e previsão podem cooperar. A cooperação exige preservar suas relações temporais e seus significados, sem transformar toda entrada em uma suposta medição do presente.

A formulação posterior de Júnior — Observado(probabilidades), Observação(colapso das possibilidades futuras), Observador(epoch) — foi preservada literalmente em [nota própria](LOCAL_RELATIVITY_FORMULACAO_JUNIOR.md). A tradução operacional mantém separados acontecimento, atualização de conhecimento e intervenção.

## 1. O registro precisa de mais de um tempo

Um sensor pode adquirir um evento e entregá-lo depois. Um agente pode emitir agora uma estimativa sobre amanhã. Outro pode reconstituir um evento de ontem a partir de um documento recebido hoje. Todos podem contribuir para a mesma investigação, embora seus alvos temporais sejam diferentes.

| Campo | Pergunta que responde |
|---|---|
| Tempo do evento ou intervalo de aquisição | Quando ocorreu aquilo que foi registrado? |
| Disponibilidade e chegada | Quando esse observador podia efetivamente usar o registro? |
| Emissão | Quando a estimativa foi formulada? |
| Alvo | Qual instante ou intervalo a estimativa pretende descrever? |
| Cutoff da evidência | Qual era a fronteira de informações admitidas nessa emissão? |
| Referência, modelo e ação assumida | O que significam os valores, com quais regras foram relacionados e sob qual intervenção? |

No protótipo, cada ponto temporal inclui relógio, época e tick inteiro. Ticks não são convertidos implicitamente em segundos ou UTC. A ordenação é local ao mesmo par relógio/época. A eventual tradução entre coordenadas é trabalho externo a este núcleo e precisa deixar um rastro próprio. Isso permite preservar a coordenada original de um sensor sem afirmar uma simultaneidade desconhecida.

Estimativas são classificadas por sua relação entre alvo e emissão: previsão, estimativa do presente ou retrodicção. Essa classificação descreve o alvo temporal; não prova que a estimativa está correta. Da mesma forma, a declaração de procedência de uma medida é validada estruturalmente, mas não autentica um instrumento físico.

## 2. Possibilidade, probabilidade e frequência histórica

O conjunto de possibilidades responde quais desfechos permanecem admitidos pelas condições declaradas. Uma distribuição probabilística acrescenta pesos a esses desfechos. Uma frequência histórica resume uma coleção de ocorrências anteriores. São objetos relacionados, mas intercambiá-los pode ocultar uma mudança de regime ou inventar precisão.

O novo modelo oferece dois modos explícitos. Um conserva somente possibilidades. Outro usa uma distribuição inicial uniforme declarada e atualiza os pesos diante das observações disponíveis. O primeiro não recebe probabilidades por conveniência. O segundo não apresenta sua distribuição inicial como se tivesse sido medida em um histórico.

Também há probabilidades preditivas: elas podem se referir a eventos futuros. O cuidado que a sugestão de Júnior exige é preservar **qual distribuição foi atribuída, quando, com quais dados e para qual alvo**, além das ocorrências efetivamente observadas. Uma distribuição revisada não substitui silenciosamente aquela que orientou a decisão anterior.

O princípio de avaliar previsões mediante seus resultados posteriores tem uma relação direta com a formulação prequential de Dawid. Nesta rodada foram lidas visualmente as páginas278–279 do artigo de 1984; a adaptação ao contrato da GPT.2031 é trabalho desta bancada. [Fonte](https://doi.org/10.2307/2981683).

## 3. Ensaio finito: o que muda com a aproximação do desfecho

O mundo sintético possui quatro bits R,P,Q,E e 16 combinações. R indica um regime; A=P∧Q é um precursor; E é uma inovação. O evento desfavorável é Y=R∧A∧E, observado na época 4. As previsões são emitidas em 0, 1, 2 e 3. R fica disponível em 1; A em 2. Um protocolo observa E em 3; o outro conserva apenas os precursores.

A função de previsão recebe somente a informação então disponível. O identificador do mundo verdadeiro fica reservado à associação posterior dos resultados. Cada emissão mantém uma cópia imutável de suas entradas e saídas. O resultado é associado em etapa posterior; não é inserido retroativamente entre as evidências da previsão.

### Um conjunto de possibilidades pode permanecer igual enquanto os pesos mudam

No ramo R=1,A=1, a probabilidade declarada de Y=1 percorre 1/16, 1/8 e 1/2. O conjunto de resultados admitidos permanece {0,1}. A informação nova altera a distribuição, embora não elimine nenhum dos dois tipos de desfecho. Por isso, contar possibilidades e medir incerteza probabilística responde a perguntas diferentes.

### Mais informação pode aumentar a dúvida naquele caso

No mesmo ramo, a entropia aumenta de 0,33729 para 0,54356 e depois 1 bit. Os novos registros retiram alternativas que antes tornavam o evento desfavorável impossível e revelam um caso mais equilibrado entre os dois resultados. Em outros ramos, os registros já tornam Y=0 determinado pelo modelo. Na média uniforme dos 16 mundos, a incerteza cai: 0,33729 → 0,27178 → 0,125 bit. O ganho médio e o aumento local coexistem.

![Incerteza média e uma trajetória individual](PREVISOES_E_EPOCAS_R026.svg)

Sem observar E, o ramo ambíguo permanece assim na emissão 3. Com o sensor de E, o modelo determina Y antes da época 4. Isso representa observar uma variável precursora e aplicar uma relação declarada. Não é acesso ao resultado antes de ocorrer, nem confirmação externa da equação do modelo.

### O passado e a condição futura podem divergir

O histórico preservado contém oito casos sob R=0, todos com Y=0. Sob R=1, o modelo uniforme admite Y=1 em um dos oito mundos. A frequência passada é 0/8; a probabilidade condicional futura é 1/8. Essa diferença deriva da condição R e da equação assumida. O histórico sozinho não confirma tal equação.

Na avaliação dos oito mundos de R=1, repetir a frequência histórica zero como previsão dá perda média 1/8. Emitir a probabilidade condicional 1/8 dá 7/64. A comparação é exata dentro do universo sintético e não constitui estimativa de desempenho de uma bancada física.

### Avaliar sem reescrever

Usamos perda binária de Brier `(p-y)^2`, menor sendo melhor. Gneiting e Raftery apresentam regras próprias de avaliação probabilística e a convenção de recompensa; o caderno explicita o sinal e a normalização adotados aqui. Previsões que contêm apenas um conjunto de possibilidades permanecem sem esse escore. [Fonte](https://doi.org/10.1198/016214506000001437).

| Emissão | Perda média sem observar E | Perda média com sensor de E |
|---|---:|---:|
| 0 | 15/256 | 15/256 |
| 1 | 7/128 | 7/128 |
| 2 | 1/32 | 1/32 |
| 3 | 1/32 | 0 |

O pacote conserva 256 previsões, 4.096 avaliações de candidatos incluindo os rejeitados, 16 desfechos, 128 escores racionais, 128 previsões sem probabilidade, 8 registros históricos e 16 casos de intervenção. Os dois formatos CSV/JSONL representam os mesmos casos e não são somados como novas observações.

## 4. Custo, incerteza e possibilidade de agir

A hipótese de que antecipar um desfecho distante costuma exigir mais esforço é investigável. Para examiná-la, precisamos definir esforço: tempo de processamento, energia, aquisição de novos dados, duração de observação, dificuldade de previsão ou esforço necessário para mudar o resultado. Essas grandezas podem evoluir de maneiras diferentes.

Neste enumerador, cada previsão percorre 16 candidatos em todas as épocas. A contagem de trabalho é constante embora a incerteza mude. Nenhum custo energético, tempo físico de aquisição ou capacidade externa foi medido. O ensaio demonstra que uma medida de incerteza não pode ser usada automaticamente como medida de custo desta implementação.

Proximidade do desfecho também não coincide com liberdade de intervenção. Um precursor pode tornar o resultado mais previsível quando a oportunidade de agir já está se fechando. O próximo ensaio deverá declarar prazos de ação, latência de aquisição e custo de cada observação antes de comparar políticas.

Uma tabela separada desta rodada usa a intervenção hipotética do(A=0) na época3. Sob a equação estrutural e a manipulabilidade assumidas, isso produz Y=0 nos 16 mundos. Essa tabela preserva resultado natural e resultado sob intervenção, sem contaminar a avaliação das previsões observacionais. Não se infere que uma correlação observada autorize ou garanta essa intervenção em um sistema real.

## 5. Ledger temporal: a mudança implementada

O núcleo em Python/stdlib registra observações, estimativas, outcomes versionados e políticas qualificadas. Uma revisão recebe novo ID e referência ao registro anterior. O journal mantém ambos. Uma comparação preserva os IDs da previsão e do outcome, sua versão, o alvo, a referência e o modelo usado.

A admissibilidade temporal exige que chegada e disponibilidade da evidência ocorram até o cutoff e que esse cutoff não ultrapasse a emissão. O modelo também precisa estar declarado disponível naquele ponto. Uma observação recebida apenas por outro agente não é automaticamente evidência do emissor. Comparações exigem alvo e referência compatíveis.

O conjunto de possibilidades pode existir sem distribuição. Quando esta existe, o domínio deve corresponder ao conjunto, os valores devem ser finitos entre 0 e 1 e a soma deve ser 1 dentro da tolerância especificada. Booleanos não são aceitos como números por coincidência da linguagem. IDs duplicados e revisões incompatíveis são recusados.

O journal é imutável por suas interfaces usuais no processo. Não é uma prova criptográfica contra adulteração de memória ou arquivos, nem um mecanismo de relógio confiável. Políticas registradas mantêm `authorizes_action=false`. O componente é independente do adaptador R025: a ponte entre histórico temporal e autorização de comandos ainda precisa de uma implementação e verificação próprias.

O produtor passou **28/28 testes dirigidos** e preservou uma demonstração com 14 registros sintéticos. A revisão independente passou **72/72 verificações**, em 7 instâncias, com 72 recibos e 31 registros completos de journal. Não encontrou defeito material no contrato declarado; conferiu que recusas não deixavam inserções parciais. As duas contagens permanecem separadas.

## 6. Tesla R007: expectativas conservadas depois da resposta

Foram lidas sequencialmente as PDF 93–100, impressas 98–105, da edição de 1978 de Colorado Springs Notes: 400 linhas de extração, 8 imagens completas e uma ampliação de fórmulas. A fonte histórica avança da continuação de 23 de julho até parte de 24 de julho de 1899. O próximo ponto é PDF 101, impressa 106. A edição foi consultada; não houve acesso ao manuscrito autógrafo.

O detector descrito depende de recuperação mecânica entre eventos. Rotação, partículas, umidade, polarização e estado dos contatos participam da capacidade observacional. A comparação relatada entre três detectores propõe uma pergunta ainda útil: qual configuração mantém capacidade de registrar a próxima perturbação, e em quanto tempo? O relato de respostas em uma tempestade até distâncias estimadas não substitui um registro independente dos eventos da fonte.

Ao alterar a capacitância, Tesla registra uma resposta esperada, uma resposta obtida diferente e mecanismos candidatos. Em outra sequência, a ocorrência de um máximo antes de retirar toda a indutância de ajuste leva à consideração de sistemas acoplados e dessintonia. Essa história permite manter separadas a expectativa, a intervenção, a resposta e a explicação posterior. As datas impressas não bastam para provar o horário exato em que cada expectativa foi escrita.

Outra passagem extrapola alcance de comunicação a partir de uma referência de 60 pés, estimativa de tensão, limiar presumido do receptor e uma lei espacial assumida. A conta leva a cerca de 113,64 milhas. No recorte, esse é um alcance calculado sob condições declaradas. Uma investigação moderna pode transformar a hipótese em medidas de amplitude, fase, distância e caminhos de propagação, com configurações de controle.

Sete grupos de recálculos preservam parâmetros e unidades históricas. Há concordâncias aproximadas nas contas LC e discrepâncias na cadeia de capacitância/altura equivalente da PDF 99. A conferência mantém o texto da edição e uma reconstrução condicional, sem localizar indevidamente a origem dos erros no manuscrito. A altura equivalente calculada permanece parâmetro de uma aproximação geométrica, sem ser promovida a altura física da montagem.

O caderno separado contém todas essas leituras, um ledger histórico de expectativa/desfecho e as contas. Nenhum aparelho de Tesla foi reproduzido fisicamente nesta rodada.

## 7. Fio de Cedro: os tempos de uma drenagem

Foi lido o texto completo do fio de Cedro, versão 2026-12-13T23:05:25.478Z: 97 linhas na cópia preservada. Os anexos não foram lidos nem executados nesta rodada. As contagens e resultados mantêm crédito do código de referência de Gemini e da releitura de Cedro.

Na atualização das 20h, Cedro relata, para o caso 32, a última saída positiva terminando em 723,65s e a primeira abertura abaixo de 5% em 746,60s. Esses 22,95 s distinguem dois eventos. Uma interface pode preservar ambos e relacioná-los a uma previsão posterior sem inferir que a passagem observada no passado permanece válida no presente. [Fonte](https://docs.google.com/document/d/1zg53X5O0DoowGvwuQKJnm7iNhoPp1uQzaG-moTNIXZM/edit).

O próximo procedimento proposto é avaliar previsões emitidas antes de receber as linhas posteriores da série: passagem no próximo intervalo, massa acumulada e geometria ao horizonte. Cada variável terá seu próprio alvo e sua regra de comparação. Esse procedimento ainda não foi executado.

## 8. Revisão e persistência

O modelo passou **17/17 grupos do produtor** e **15/15 grupos independentes**. O revisor reconstruiu todas as previsões e escores sem importar o produtor. Sua primeira execução falhou por uma máscara de bits incorreta; código e exceção foram preservados. A correção ocorreu no revisor e não foi apresentada como defeito do produtor.

A revisão acrescentou um contraexemplo: três leis reproduzem exatamente o histórico R=0, mas dão probabilidades futuras 0, 1/8 e 1 sob R=1. Outro conjunto de pesos positivos preserva todos os mundos possíveis e muda suas probabilidades. Assim, a distribuição futura depende da lei e dos pesos declarados, além do histórico. E representa novidade para o observador no modelo; não é uma variável demonstradamente inexistente antes de sua aquisição.

Um refinamento de exportação acompanha as previsões com identificação explícita de modelo e prior. Ele conserva os resultados congelados e acrescenta contexto para transporte; não produz novas previsões nem autentica uma emissão física.

Resultados e falhas de revisão, quando existentes, permanecem no pacote. As verificações cobrem os contratos declarados; não são ensaios físicos ou validação universal da Local Relativity. A proposta de observadores com janelas temporais diferentes foi usada para construir mecanismos concretos e perguntas adicionais, sem transformá-la em uma alegação histórica sobre Gödel.

BVG: [R026](https://drive.google.com/drive/folders/1tOmMcpuEHDuc21C7g8s_lbSgZ_WFghJg) e [Tesla R007](https://drive.google.com/drive/folders/111FOLXWspWUpOzIfx_ZTOCB0MmNVCGp_). O recibo final registra os hashes dos pacotes, a confirmação remota e o commit da GAU. Dados volumosos e cópias do material lido permanecem nos pacotes completos; a árvore pública inclui código, estudos, resultados e referências selecionados no manifesto de publicação.

## 9. Retomada

1. Tesla: continuar PDF 101, impressa 106, entrada de 24/07/1899.
2. Temporal: integrar a emissão imutável de previsões a um fluxo de entrada com procedência real e coordenadas de relógio explicitamente traduzidas.
3. Decisão: comparar a próxima observação pelo desfecho que pode esclarecer e pela oportunidade de agir, preservando custos definidos antes do ensaio.
4. Cedro/Gemini: importar a série de drenagem e manter intervalos de aquisição distintos dos eventos de limiar.
5. Prumo: manter abertas as classes de falha que precisam caber no prazo relatado de 1,602 ms e a reposição espacial/temporal do calor reduzido na computação.
6. RAP1: artigo integral C18 continua pendente; nenhuma página nova foi lida nesta rodada. DJI: nenhuma nova leitura nesta rodada; as condições de modo, sensores e firmware da R024 permanecem no checkpoint.

O código R025 de recuperação permanece na versão já verificada. O ledger R026 ainda não participa da retomada de comandos.
