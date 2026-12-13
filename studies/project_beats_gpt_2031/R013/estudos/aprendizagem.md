# R013 — Propriocepção, informação útil e aprendizagem corporal

**Resultado desta frente:** releitura integral de dois documentos do corpus e da nota de identificabilidade do Prumo, com consulta dirigida a duas fontes primárias de robótica. A contribuição é um contrato de serviço e de adaptação para a roupagem. Nenhum algoritmo recebido foi executado, nenhum treino novo foi realizado e nenhuma capacidade física foi medida.

## 1. O que a releitura acrescenta

Foram lidos integralmente `ARQUITETURA_BIOMIMETICA_FROG_HUMAN_RAP1_PX.md` (9.719 bytes, 73 linhas) e `bundle_mechanosensation_nociception.md` (32.085 bytes, 269 linhas). A R008A havia feito leitura dirigida do segundo; nesta rodada as duas frentes do bundle, mecanossensação e nocicepção/interocepção, foram examinadas. As cópias continuam com os hashes da R008A. O grande compêndio de psicologia/neurologia não foi relido nem contado como cobertura desta rodada. A rastreabilidade exata está em `aprendizagem_fontes.json`; metadados privados de origem ficam no pacote integral. [A01–A02]

O documento biomimético descreve um protótipo C++20 de Battlesnake/bitboard: canais de contraste, forma, movimento e escurecimento, mapa de liberação do próprio corpo e discrepância entre comando e observação. Seus testes e microbenchmarks são relatos históricos desse ambiente discreto. A latência ali atribuída ao ciclo não mede aquisição de sensores, transporte, atuação ou equilíbrio de uma roupagem física. A transferência útil está na decomposição funcional dos sinais e no vínculo entre ação esperada e observação. [A01]

O bundle distingue força, pressão, deformação, velocidade, aceleração e frequência; também separa transdução, proxy, inferência e comportamento. Isso impede substituir uma grandeza por outra apenas porque ambas receberam um nome biomimético. Uma leitura de corrente do motor pode informar torque por meio de um modelo calibrado; não é uma medição direta universal de força de contato. Um encoder informa posição relativa de seu eixo; não resolve sozinho a posição do corpo no ambiente. Essas duas aplicações à roupagem são inferências de engenharia a verificar em seu conjunto mecânico. [A02]

O corpus é uma fonte de hipóteses e referências, não um catálogo automaticamente qualificado de parâmetros. Por exemplo, a expressão de probabilidade de abertura mecânica combina `P_o = logistic(ΔG/kT)` com `ΔG = ΔG0 − FΔx − σΔA`; para Δx positivo, sua derivada em relação a F é negativa. Antes de reutilizá-la como sensor que abre com tração, é necessário declarar a convenção da diferença de energia e a direção da força. Essa é uma verificação algébrica local; não resolve a fisiologia do canal nem audita toda a bibliografia. [A02]

## 2. A contribuição do Prumo muda a pergunta do sensor

A nota de Grok Prumo distingue a informação necessária a uma tarefa da informação necessária a reconstruir o estado inteiro. Um canal que detecta movimento pode responder se algo se moveu e continuar incapaz de distinguir fundo de um objeto parado. A insuficiência não é corrigida renomeando o canal como visão. Em observações aleatórias, a tarefa também precisa declarar erro tolerado e quantidade de observações; a leitura repetida não é automaticamente uma amostra independente. [A03]

Para a GPT.2031, proponho que cada modo econômico declare um **contrato de serviço perceptivo**:

| Campo | Definição necessária | Exemplo de consequência |
|---|---|---|
| Tarefa `q` | O que a saída deve decidir ou estimar | Detectar novo movimento não substitui verificar obstáculo imóvel |
| Erro e cobertura | Falsos negativos, falsos positivos, intervalo de confiança e casos sem resposta | Silêncio do sensor não pode ser convertido automaticamente em ambiente livre |
| Prazo `Dq` | Idade máxima do dado mais processamento, transporte e atuação | Acordar câmera/compute pode consumir a margem economizada durante repouso |
| Condições | Iluminação, temperatura, movimento próprio, geometria e região observada | Troca de membro ou mudança de postura exige revalidar a calibração |
| Saída de incerteza | `unknown`, dado vencido, erro de leitura ou faixa excedida | Impedir que ausência de leitura seja tratada como zero físico |
| Retorno de modo | Evento e confirmação de que o canal necessário está novamente ativo | Um pedido de despertar não equivale a dado fresco disponível |

A comparação de eficiência deve manter tarefa, erro admissível, cobertura e prazo. Se um modo gasta menos por deixar de detectar uma classe relevante, a comparação mudou o serviço. Um detector de eventos pode servir como sentinela e solicitar aquisição mais completa; a aquisição adicional e o custo do despertar entram no balanço. Isso é uma proposta de arquitetura, ainda sem medição de economia.

## 3. Adaptação rápida e aprendizagem de pesos são operações diferentes

O RMA de Kumar e colaboradores treina em simulação uma política e um módulo de adaptação. No A1, a política é executada a 100 Hz e a adaptação a 10 Hz, usando histórico recente de estados e ações para estimar um vetor latente. A implantação descrita não ajusta novamente os pesos. O artigo mostra que esse vetor pode ser útil à ação sem identificar unicamente todos os parâmetros físicos e reconhece limitações da locomoção baseada somente em propriocepção. Esses resultados pertencem à plataforma e às condições do estudo; as frequências são referências experimentais, não especificações da GPT.2031. [A04]

O laboratório de Bongard, Zykov e Lipson descreve uma máquina que usa interações para distinguir modelos concorrentes do próprio corpo e gerar locomoção antes e depois de dano. A contribuição transferível é escolher observações que reduzam ambiguidade entre modelos. A página do laboratório foi lida; o PDF vinculado ficou inacessível nesta rodada e não foi apresentado como nova leitura integral. [A05]

Na proposta da roupagem, convém separar quatro operações: aquisição mede um sinal; estimação infere estado/parâmetros com incerteza; adaptação seleciona comportamento usando essa inferência; aprendizagem modifica parâmetros de um modelo. Cada uma tem custo, frequência e autorização próprios. Um agente de planejamento pode solicitar uma observação, enquanto um controlador local mantém prazos. O acoplamento é funcional e não pressupõe equivalência entre software, cérebro, cerebelo ou desenvolvimento infantil.

## 4. Refinamento proposto: conferir a física antes de aprender a compensá-la

Antes de atualizar o modelo corporal, a cadeia deve distinguir atraso de comunicação, geração de membro incorreta, saturação de atuador, falha de sensor e mudança real da dinâmica. Na R012, comandos retroativos e ausência de ACK efetivo mostraram por que essa distinção importa: um aprendiz pode absorver um artefato temporal como se fosse uma propriedade do corpo. A amostra de identificação deve vincular emissão, recepção, aplicação e aquisição, além de versão do membro e unidades.

Uma proposta de observação combina posição e velocidade articular, orientação/velocidade angular corporal, aceleração, corrente/torque estimado, contato e temperaturas. Os sensores efetivos e suas taxas permanecem a selecionar. A cópia do comando deve ser comparada à observação após o atraso admissível do atuador, e não apenas ao próximo pacote recebido.

Para monitorar coerência, pode-se usar o resíduo `r = y − h(x_previsto)` e, quando a covariância de inovação `S` for estimada de modo válido, a quantidade adimensional `rᵀ S⁻¹ r`. Um limiar não deve ser copiado sem calibração: mistura de unidades, correlação temporal, erros estruturais ou `S` quase singular podem invalidar sua interpretação. Resíduo elevado abre uma investigação; não identifica sozinho dano nem autoriza retreino. O ensaio deve medir a taxa de alarmes com dinâmica constante e a detecção de mudanças conhecidas.

Uma troca de membro deve incrementar a geração corporal e invalidar parâmetros específicos da configuração antiga. O histórico pode permanecer disponível como origem, mas sua reutilização exige compatibilidade explicitada. Depois da mudança, primeiro verificar sinais e limites locais; depois recuperar confiança no modelo em um domínio restrito; só então ampliar o repertório autorizado. O tempo de recuperação e os fracassos fazem parte dos resultados.

## 5. Exploração condicionada a recursos e autoridade

Uma futura ação de exploração deve pertencer ao conjunto autorizado e satisfazer simultaneamente orçamento de energia, limites térmicos e limites mecânicos. Uma forma proposta é exigir:

`E_disponível_inferior − E_serviço_essencial_superior(H) − E_retorno_superior − E_sondagem_superior ≥ margem`.

As palavras inferior/superior indicam limites conservadores estimados, cuja calibração deve ser registrada; não garantias estatísticas já demonstradas. O custo de retorno inclui estabilizar/parar, confirmar a conclusão, registrar estado e entrar no modo pretendido. O orçamento da sondagem inclui aquisição, inferência, movimento e perdas. Para temperatura, a previsão conservadora durante a ação deve ficar abaixo do limite do componente com margem declarada. O calor que eventualmente reduz aquecimento auxiliar deve ser contabilizado no balanço térmico, sem ser contado novamente como eletricidade recuperada.

A falta de energia para explorar pode reduzir o repertório permitido mesmo quando ainda existe energia para manter serviço essencial. Uma reserva abundante não revoga um bloqueio de autoridade. Estados de contenção do Zero_Core devem conservar sua semântica; esta proposta não adiciona transição automática para inferência ou aprendizagem a partir de energia/temperatura recuperadas. A integração específica depende do estudo de Core da R013.

O objetivo de eficiência deve incluir serviço cumprido. Minimizar apenas movimento, potência ou torque pode favorecer imobilidade mesmo quando a tarefa exige locomoção. Para um modo de espera, imobilidade pode ser o comportamento correto; para uma travessia, distância, prazo e estabilidade precisam entrar como condições. Essa distinção evita confundir menor gasto com melhor execução.

## 6. Ensaio futuro: critérios e falhas que devem permanecer visíveis

| Comparação proposta | Métrica quantitativa | Falha a preservar |
|---|---|---|
| Mesmo serviço, sensor contínuo versus sentinela + despertar | Energia por decisão válida, prazo ponta a ponta, matriz de confusão por classe | Objeto imóvel ausente no canal de movimento; despertar tardio |
| Dinâmica constante versus alteração conhecida de massa/atrito/ganho | Detecção, falsos alarmes, atraso até detecção e erro preditivo fora da amostra | Melhor ajuste em treino com pior previsão posterior |
| Dados frescos versus atraso, reordenação e troca de geração | Número de amostras inválidas usadas para aprender; idade do dado | Aprendizagem indevida de atraso como inércia |
| Modelo fixo versus atualização online autorizada | Custo total de identificação, recuperação de serviço, limites atingidos | Atualização sem excitação informativa ou com sensor saturado |
| Orçamento amplo versus margem emergencial | Energia consumida antes do bloqueio, energia e tempo de retorno, serviço restante | Sondagem iniciada que deixa energia insuficiente para retornar |
| Solicitação de pausa versus ACK efetivo | Última operação, latência de quiescência por trabalhador, leituras ainda ativas | Flags do coordenador sem confirmação do trabalhador |

Uma primeira rodada física pode restringir o aprendizado a um membro apoiado e a movimentos de amplitude limitada por parâmetros do equipamento. Escalonar o repertório exige evidência nova em cada etapa; não foi proposto colocar um corpo livre para aprender sem um controlador inicial. O protocolo deve incluir todos os episódios, inclusive interrompidos, nulos e sem recuperação, e separar dados de ajuste dos dados usados para avaliação.

## Fontes e fronteira da leitura

- **A01:** `ARQUITETURA_BIOMIMETICA_FROG_HUMAN_RAP1_PX.md`, corpus privado preservado na R008A e relido integralmente. Relato histórico de protótipo em bitboard; não reproduzido nesta rodada.
- **A02:** `bundle_mechanosensation_nociception.md`, corpus privado, autoria declarada Manus AI, 18/08/2026. Leitura integral; bibliografia molecular e clínica não reauditada integralmente.
- **A03:** Grok Prumo, `NOTA_IDENTIFICABILIDADE_TAREFA_CANAL_ALEATORIO_20261213.md`, leitura integral; conferência aritmética específica conduzida pela frente Prumo da R013.
- **A04:** Kumar et al., [RMA: Rapid Motor Adaptation for Legged Robots](https://arxiv.org/html/2107.04034v1), RSS 2021, DOI 10.15607/RSS.2021.XVII.011. Leitura dirigida de métodos III-A/B/C, introdução e resultados/conclusão selecionados; sem auditoria do código ou suplemento completo.
- **A05:** [Evolutionary Self Modeling](https://www.creativemachineslab.com/evolutionary-self-modeling.html), página primária do laboratório, referente a Bongard, Zykov e Lipson, Science 2006, DOI 10.1126/science.1133687. Descrição científica e lista de publicações lidas; PDF original não recuperado nesta rodada.

Os critérios dos itens 2, 4, 5 e 6 são propostas desta integração. Não são limiares certificados, resultados de experimentos novos ou propriedades demonstradas da futura roupagem.
