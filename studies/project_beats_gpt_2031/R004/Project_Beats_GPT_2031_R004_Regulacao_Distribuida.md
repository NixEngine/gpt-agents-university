# Project Beats GPT 2031 — R004

## Regulação distribuída e ciclo de degelo

**12/12/2026 · Bancada GPT.2031 · proposta de Júnior, desenvolvimento por GPT.** Rodada documental curta, posterior à R003. Define uma arquitetura de controle inspirada funcionalmente em mobilização e conservação/recuperação. Inclui um exemplo aritmético de fusão, sem acrescentar simulador, ensaio físico ou controlador integrado.

## 1. A proposta incorporada

A roupagem pode observar condições locais, distribuir calor por caminhos diferentes e modificar prioridades conforme atividade e ambiente. O calor de eletrônicos e perdas do powertrain pode atender regiões frias e participar da remoção de neve. O calor empregado no degelo passa a ser uma saída térmica útil: a mesma transferência retira calor da fonte e entrega calor à superfície. Sua quantidade é contabilizada uma vez, embora desempenhe essas duas funções.

Os nomes simpático e parassimpático são usados aqui como inspiração de organização, sem mapear literalmente circuitos biológicos para componentes. Os modos mobilização e conservação/recuperação são coordenáveis e podem coexistir em regiões diferentes. Uma bateria pode precisar de aquecimento enquanto um motor precisa rejeitar calor, em qualquer um dos modos.

| Propriedade desejada | Definição de projeto nesta rodada |
|---|---|
| Dinâmica | Revisar a ação a partir do estado e da evolução observada |
| Direcional | Selecionar fontes, destinos e ramos adequados |
| Reacional | Responder a mudanças locais com mecanismos físicos ou controle por realimentação |
| Distribuída | Dividir observação e autoridade entre regiões |
| Autônoma | Escolher entre ações autorizadas para preservar objetivos e limites, dentro de recursos definidos |

## 2. Três níveis complementares

**Resposta física local.** Dutos termorresponsivos, retenções flexíveis e interfaces térmicas podem reagir a temperatura ou pressão sem comando eletrônico a cada movimento. O mecanismo precisa ter resposta com o sinal adequado à função: esfriar uma bateria pode aumentar sua demanda de calor; esfriar o conjunto pode reduzir o encaminhamento ao radiador. A geometria do elemento deve realizar a resposta pretendida. A expansão simples de um material não determina, sozinha, a lógica do sistema.

**Controle regional.** Módulos de computação, baterias, atuação, superfície, colmeia e drenos acompanham suas próprias observações, posições e limites. Cada região pode solicitar calor, rejeitar uma ação incompatível e confirmar o resultado. Comando emitido e ação realizada são registros distintos. A manutenção de uma resposta local depende de fonte, circulação e observações que continuem disponíveis.

**Coordenação de recursos.** Um coordenador distribui reservas, decide prioridades e revê demandas concorrentes. Ele recebe capacidades e estados datados. As regiões continuam responsáveis por seus limites locais; a coordenação não os ultrapassa para cumprir uma tarefa.

Há precedentes de integração de transferência passiva e controle térmico: um memorando da NASA descreve ensaios com placas condutoras, trocador integrado e controle do fluxo em células a combustível [1]. A referência sustenta essa combinação de funções; seus ganhos e capacidades não foram transferidos à roupagem. Elementos térmicos por mudança de fase também fornecem exemplos de conversão de temperatura em movimento [2]. Os dutos propostos continuam sujeitos à caracterização de curso, força e histerese.

```mermaid
flowchart TD
    C["Coordenação de modos e recursos"]
    N["Controle local: núcleo e motores"]
    B["Controle local: baterias"]
    S["Controle local: superfície e drenagem"]
    R["Colmeia e rejeição ao ambiente"]
    C -->|"prioridades e reservas"| N
    C -->|"prioridades e reservas"| B
    C -->|"prioridades e reservas"| S
    N -->|"calor autorizado"| B
    N -->|"calor autorizado"| S
    N -->|"excedente"| R
    B -->|"estado e demanda"| C
    S -->|"estado e confirmação"| C
    R -->|"capacidade observada"| C
```

O diagrama reúne fluxos de informação e de calor, identificados nas setas. A resposta física existe em cada ramo; não depende de uma ordem digital para cada variação material. A separação espacial da colmeia em relação às turbinas, o isolamento e o circuito fechado da R003 permanecem como referência.

## 3. Mobilização e conservação/recuperação

| Modo | Prioridade | Exemplo de ações simultâneas |
|---|---|---|
| Mobilização | Sustentar a resposta e o trabalho solicitado dentro das reservas | Retirar calor do motor, aquecer bateria fria, liberar uma zona com neve e rejeitar o excedente |
| Conservação/recuperação | Preservar reservas e restabelecer condições | Reduzir atividade dispensável, conservar calor em regiões frias, completar drenagem e resfriar eletrônica ainda quente |

Os modos alteram prioridades e faixas de operação. Proteção local, disponibilidade térmica e observações válidas continuam condicionando ambos. Oito situações e suas respostas esperadas estão na [nota de arquitetura](notas/arquitetura_distribuida.md); são cenários propostos, não testes executados.

Manter regiões autônomas durante perda de comunicação requer reservas previamente atribuídas e não sobrepostas. Observações locais válidas podem permitir continuar uma função regional dentro dessa autorização. Perder uma observação crítica ou expirar uma reserva exige restringir as ações que dependem dela. Essa capacidade ainda não está implementada pelo supervisor demonstrativo W003.

## 4. O ciclo completo da neve

A sequência funcional proposta é: observar depósito ou obstrução, verificar a saída, reservar calor, aquecer a zona, acompanhar água ou fragmentos, confirmar passagem livre e retornar gradualmente. O percurso da água integra o controle térmico. A FAA documenta água que deixa uma superfície protegida e recongela adiante, inclusive formando obstruções [3]. Isso fundamenta tratar superfície e drenagem conjuntamente.

O líquido interno continua em circuito fechado. Água de degelo e neve permanecem do lado externo da barreira seca. A geometria dos drenos deve considerar postura, gravidade, vento e regiões em que a água poderia ficar retida. A proposta permite preparar a saída antes de iniciar a fusão que depende dela.

O objetivo de cada intervenção também pode variar. Fundir toda a massa é uma opção; aquecer a interface para liberar material ainda sólido é outra. A segunda depende de adesão e mecanismo de remoção. Nenhuma economia ou eficácia de desprendimento foi calculada para esta roupagem.

### Exemplo de energia

Para 0,100 kg de gelo a −20 °C, com calor específico constante assumido de 2.100 J/(kg·K) e calor de fusão arredondado de 333.500 J/kg:

\[
E=0{,}100\times2.100\times20+0{,}100\times333.500=37.550\ \mathrm{J}.
\]

São 4,20 kJ de aquecimento e 33,35 kJ de fusão, totalizando 37,55 kJ, ou aproximadamente 10,43 Wh térmicos. A 50 W líquidos constantes absorvidos por essa massa, o tempo calculado é 751 s, aproximadamente 12,5 minutos. A referência histórica do calor de fusão e a aproximação adotada estão discutidas na [nota de degelo](notas/degelo_e_drenagem.md), com fonte NBS/NIST [4].

Os 50 W já descontam as perdas até a fronteira da massa tratada. O exemplo não calcula aquecimento da estrutura, nova neve, manutenção dos drenos ou aquecimento da água acima de 0 °C. A massa definida não muda com a porosidade da neve, embora volume, contato e transporte mudem. A conta e a linha integral de resultados acompanham esta rodada.

## 5. Próxima especificação verificável

A próxima etapa definida é escolher um módulo de superfície com dreno e registrar: quais observações autorizam sua ação, quais são seus limites locais, quanto recurso pode reservar, como confirma a atuação e quando considera o caminho livre. Em paralelo, o ramo da bateria e o da rejeição devem demonstrar respostas térmicas coerentes com seus destinos. Histerese e tempos de observação são variáveis a caracterizar para evitar alternância excessiva; não se presume estabilidade do conjunto.

As regras de isolamento, orçamento, dados válidos, drenagem e retomada do W003 foram mantidas como base. Esta rodada acrescenta uma especificação de distribuição e coordenação; a implementação integrada, seus testes e a operação física permanecem etapas futuras. Os 101 arquivos descritos no manifesto da R003 foram conferidos e permaneceram inalterados.

## Fontes e alcance

1. NASA/TM-2012-217421, [Demonstration of Passive Fuel Cell Thermal Management Technology](https://ntrs.nasa.gov/citations/20120009189). Resumo institucional integral consultado; resultados específicos não extrapolados.
2. Vernatherm by Vernet, [Thermal Actuators](https://vernathermbyvernet.com/index.php/thermal-actuators-vernatherm-by-vernet/). Descrição do mecanismo de atuação por mudança de fase consultada; sem seleção de produto ou qualificação no frio.
3. FAA AC 20-73A, [Aircraft Ice Protection](https://www.faa.gov/documentlibrary/media/advisory_circular/ac_20-73a.pdf). Consulta dirigida de runback, drenagem e apêndice H; não se alega leitura integral ou aplicabilidade normativa à roupagem.
4. Osborne, 1939, [Heat of Fusion of Ice: A Revision](https://nvlpubs.nist.gov/nistpubs/jres/23/jresv23n6p643_A1b.pdf). Resumo e discussão inicial; unidade histórica e aproximações explicitadas na nota.
