# R005 — domínios de fluidos e interfaces térmicas

## Arquitetura proposta

O projeto passa a comparar fluidos por função e por faixa de temperatura. A opção de referência contém um banho dielétrico local para a eletrônica compatível e um circuito distinto para transportar calor até baterias, superfícies de degelo e radiador. Um trocador conecta termicamente os dois domínios, mantendo suas massas separadas. Um eventual sistema hidráulico de atuação permanece separado, com interface térmica própria se houver benefício demonstrado.

Há precedente de separação por circuito em infraestrutura computacional. O Google descreve CDUs que isolam o circuito de líquido dos racks do circuito da instalação, utilizando bombas, trocadores e distribuição até placas frias [1]. Esse precedente sustenta a topologia geral; dimensões, fluidos, confiabilidade e resultados daquele ambiente não são parâmetros da roupagem.

| Domínio proposto | Função prioritária | Variáveis que precisam ser especificadas |
|---|---|---|
| Imersão local | Retirar calor dos componentes aprovados para contato com o líquido | Isolamento elétrico, temperatura, viscosidade, materiais molhados e estabilidade |
| Distribuição térmica | Transportar calor entre regiões do corpo | Capacidade térmica por volume, vazão, perda de pressão, faixa de fase e bombeabilidade |
| Bateria | Manter o conjunto na faixa admitida para o estado de carga/operação | Temperatura de entrada, gradiente, potência térmica disponível e consumo auxiliar |
| Degelo e drenagem | Fornecer calor à zona escolhida e manter a rota de saída | Temperatura da fonte, potência líquida, duração, destino da água e confirmação de liberação |
| Radiador estrutural | Rejeitar o calor remanescente | Condutância, vento, gelo, orientação e exposição ao ambiente |
| Atuação hidráulica, se existente | Converter pressão e vazão em trabalho | Pressão, lubricidade, viscosidade, vedações, eficiência e perdas térmicas |

## Consequências que o cálculo precisa representar

**O trocador é parte do orçamento.** O calor útil depende simultaneamente da vazão e do calor específico de cada corrente, das temperaturas de entrada e da condutância do trocador. A simulação deve conservar a energia dos dois lados e incluir o custo das bombas. Uma fonte com energia total suficiente pode permanecer em temperatura insuficiente para aquecer um destino.

**A fronteira hermética precisa de acomodação volumétrica.** A definição do módulo inclui volume de líquido, espaço ou elemento de expansão, limite de pressão e selos compatíveis. Um reservatório com diafragma pode permitir expansão sem abrir a massa de líquido para o ambiente; sua especificação depende da geometria, dos fluidos e da faixa térmica. Esta é uma opção de projeto ainda sem dimensionamento nesta nota.

**A compartimentação permite escolhas diferentes.** Não é necessário exigir do fluido que toca a placa as mesmas propriedades do fluido que alcança a superfície externa. O circuito externo pode ter requisitos de partida fria que o banho interno não precisa satisfazer durante funcionamento aquecido. A partida após permanência prolongada no frio continua sendo um caso próprio de cálculo; isolamento retarda a mudança térmica, sem garantir temperatura indefinidamente.

**A topologia é uma escolha explícita.** Ramos em paralelo podem atender destinos em temperaturas diferentes e preservar disponibilidade local. Elementos em série alteram a temperatura recebida pelo próximo elemento. O modelo deve identificar cada caminho, limite de vazão, retorno e troca entre regiões, em vez de usar uma única temperatura representativa de todo o corpo.

**O controlador coordena limites locais.** Recuperar calor, aquecer bateria, retirar calor do motor e liberar um dreno podem ocorrer simultaneamente. Prioridades precisam depender do estado e do orçamento real. A escolha de uma família de fluido não define por si só a política de controle.

## Seleção para a comparação inicial

A imersão monofásica é a primeira alternativa proposta ao modelo. Ela mantém a função de transporte por líquido e evita acrescentar, nesta etapa, equações de ebulição, condensação e inventário de vapor. A variante bifásica precisa de ensaio e modelo próprios; não é declarada inviável.

Água, misturas aquosas com glicol, silicones e hidrocarbonetos sintéticos são classes a comparar por dados de formulações concretas. Nenhum nome de classe garante propriedades elétricas, químicas ou térmicas para todo produto. As tabelas da R005 devem manter a identificação da formulação, condição de medição, unidade, referência e intervalo de interpolação junto a cada valor.

Os estudos temáticos consultados contribuem para organizar propriedades, interfaces e modelos. Os parâmetros quantitativos precisam ser rastreados às fontes técnicas primárias e os resultados numéricos permanecem condicionados à geometria e às hipóteses escolhidas. A aprovação para protótipo exige confrontar essas previsões com vazão, queda de pressão, temperatura e compatibilidade do conjunto construído.

## Referência pública

[1] Iyengar, M.; Huffman, A. Google Cloud, 29/04/2025. [AI infrastructure is hot. New power distribution and liquid cooling infrastructure can help](https://cloud.google.com/blog/topics/systems/enabling-1-mw-it-racks-and-liquid-cooling-at-ocp-emea-summit). Leitura do texto da página e da seção de refrigeração líquida. Referência de arquitetura; nenhuma alegação de escala ou desempenho foi transferida ao modelo.
