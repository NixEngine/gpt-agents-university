# R006 — Pelve e membros como módulos de energia

**Proposta de arquitetura para o Project Beats GPT 2031.** A atualização adota três armazenamentos completos e controláveis: bateria fixa da pelve, bateria do membro inferior direito e bateria do membro inferior esquerdo. A pelve mantém a alimentação selecionada durante a substituição de uma perna e pode participar dos transientes; as pernas integram armazenamento, estrutura e circuito térmico local. A construção, a química e a potência permanecem em estudo.

## 1. O que a modularidade entrega

A bateria da pelve oferece um caminho de continuidade que não depende de a perna removida permanecer conectada. Cada perna pode ter dimensão, capacidade e bomba apropriadas, com identificação eletrônica do modelo e dos seus limites. Isso permite estudar unidades sobressalentes e diferentes configurações físicas, mantendo uma interface comum.

A nomenclatura proposta usa **módulo completo**, com suas conexões positiva e negativa e suas células completas. Uma célula eletroquímica envolve condutores eletrônicos em contato com condutores iônicos; a separação de seus terminais externos e a separação dos seus eletrodos internos são construções diferentes. A definição da IUPAC fundamenta essa distinção. [IUPAC, electrochemical cell](https://goldbook.iupac.org/terms/view/09058).

O aumento de capacidade útil é uma hipótese de integração a medir. O volume liberado no tronco deve ser comparado com a massa e o volume acrescentados nas pernas por estrutura, proteção, conexões, isolamento, bomba e fluido. O critério de decisão é energia utilizável do conjunto, no ambiente e no regime de operação previstos.

## 2. Funções dos três módulos

| Módulo | Função proposta | Estados e limites necessários |
|---|---|---|
| Pelve fixa | Sustentar cargas selecionadas durante a troca e participar da entrega de potência transitória | Energia reservada, potência instantânea permitida, temperatura, corrente e condição de saúde |
| Perna direita | Armazenar energia em um conjunto estrutural substituível; manter seu próprio controle térmico | Capacidade, temperatura interna, limites elétricos, bomba, montagem e carga mecânica permitida |
| Perna esquerda | Mesmas funções, com identificação e controle independentes | Compatibilidade geométrica, elétrica, térmica e dinâmica com a configuração instalada |

Um BMS local deve informar os limites de cada bateria ao controle do corpo. A interface elétrica deve ser projetada para a corrente e os transientes de conexão, para isolar o módulo retirado e para impedir que diferenças entre fontes produzam correntes não comandadas. O estudo principal de R006 define a topologia de potência; esta nota fixa os requisitos de modularidade.

## 3. Independência térmica real

Cada perna pode incorporar um circuito selado com bomba, canais de troca térmica, sensores e volume de expansão apropriados. Isso permite adaptar o circuito à largura, ao comprimento e à capacidade do módulo. A bomba movimenta o fluido; o aquecimento e a rejeição de calor dependem das fontes e interfaces presentes no balanço térmico.

Para transferir calor do corpo ao membro, há duas opções iniciais de projeto:

| Interface | Benefício a investigar | Custo a quantificar |
|---|---|---|
| Circuito da perna permanentemente fechado, com acoplamento térmico ao corpo | Troca do membro sem abrir seu fluido | Resistência térmica de contato, área necessária, pressão de contato e repetibilidade após muitas trocas |
| Circuito da perna ligado ao transporte central por engates de fluido | Troca de calor por circulação entre regiões | Queda de pressão, vazamento, volume perdido, entrada de gás, compatibilidade e procedimento de reconexão |

O isolamento térmico e a energia do sobressalente precisam ser tratados fora do corpo. Uma perna desconectada já não recebe calor do tronco. O estudo deve acompanhar separadamente a energia elétrica disponível, a temperatura do módulo e o tempo em espera. Um sobressalente carregado pode precisar de condicionamento térmico antes de aceitar a carga prevista.

O modelo térmico anterior usava uma capacitância térmica hipotética de `10.000 J/K` para o nó bateria. Esse parâmetro mede quanta energia térmica altera sua temperatura; ele não representa capacidade eletroquímica em Ah ou Wh nem seleciona uma bateria comercial de 10 kg. A rodada atual requer novos parâmetros de módulo quando houver dados de hardware.

## 4. Reserva para a troca

Para dimensionar a pelve, devem ser especificados o tempo de troca e os consumidores que continuam operando: computação, sensores, comunicação, controle postural quando aplicável, bombas e condicionamento térmico. Uma primeira estimativa de energia requerida é:

\[
E_{\mathrm{troca}}=\int_0^{t_{\mathrm{troca}}} P_{\mathrm{selecionado}}(t)\,dt.
\]

Ela deve incluir perdas e margem. Em paralelo, a potência de pico exigida deve caber no limite instantâneo da bateria e do caminho de potência. Essas verificações são distintas: energia suficiente para alguns minutos não assegura corrente suficiente para um esforço breve. Temperatura, estado de carga e condição de saúde entram como variáveis medidas ou caracterizadas, sem pressupor que o desempenho permaneça igual no frio.

A troca pode manter o sistema de computação ativo e suspender a locomoção. O procedimento precisa de apoio mecânico adequado; alimentar um robô durante a retirada de uma perna não garante que ele se sustente sobre a outra.

## 5. Contrato de substituição

Uma interface de módulo precisa especificar, antes do protótipo:

1. Geometria de encaixe, cargas suportadas, travamento e confirmação de fixação.
2. Faixa elétrica admitida, identificação do módulo, limites de corrente e autorização de conexão.
3. Confirmação de isolamento do módulo antes da retirada; corrente de conexão controlada na instalação.
4. Estado do circuito térmico, condição de vedação e caminho de troca de calor disponível.
5. Massa, centro de massa e parâmetros que exigem atualização do controle de movimento.

O controle da troca deve transferir as cargas selecionadas para fontes remanescentes, isolar a perna a retirar, confirmar o estado seguro da interface, permitir a remoção, reconhecer o sobressalente e só então autorizar sua participação elétrica e mecânica. Os detalhes do circuito e da sequência serão definidos conforme os componentes escolhidos.

## 6. Próxima comparação de engenharia

O ensaio de decisão deve comparar configurações completas na mesma missão: uma referência com bateria concentrada, duas pernas integradas e pelve pequena, e variantes de capacidade/tamanho. As métricas propostas são energia utilizável, potência disponível no frio, massa total, consumo das bombas, tempo de condicionamento térmico, tempo de troca e custo energético de movimentar a massa distribuída.

Integrar o armazenamento à estrutura também pede caracterização mecânica e térmica do conjunto. Um estudo primário de células cilíndricas encontrou respostas distintas de falha conforme geometria e tipo de abuso, o que impede transferir uma resposta única entre construções. Isso fundamenta a necessidade de ensaio do módulo escolhido, sem estabelecer desempenho para esta roupagem. [Sharp et al., 2022, DOI 10.1149/1945-7111/ac4fef](https://iopscience.iop.org/article/10.1149/1945-7111/ac4fef/meta).

Nesta etapa, a arquitetura preserva a intenção de liberar espaço no corpo e permitir membros sobressalentes. O ganho líquido de energia e autonomia depende do fechamento dessas contas e da seleção de componentes reais.
