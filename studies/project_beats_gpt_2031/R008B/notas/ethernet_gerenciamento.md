# Ethernet e gerenciamento distribuído — GPT.2031 R008B

**13 de dezembro de 2026.** Estudo documental independente, sem alteração das rodadas R008/R008A, sem execução dos programas do acervo e sem configuração de equipamentos.

## Resultado

O acervo oferece três contribuições distintas: uma base RAG com origem por documento/página; documentação de comutação, segmentação e recuperação de enlaces; e um contrato de telemetria do X9 que distingue presença do adaptador, habilitação administrativa, portadora, velocidade e erros. A aplicação proposta à GPT.2031 é uma rede que coordena subsistemas e conserva evidência das falhas, enquanto as funções locais essenciais permanecem capazes de agir quando a comunicação desaparece.

Não foi demonstrada uma rede já instalada na roupagem. TSN, redundância física, prioridade de tráfego, alimentação por rede e isolamento de defeitos permanecem decisões de integração a verificar.

## 1. Corpus encontrado e alcance da leitura

O README e o relatório do RAG descrevem uma edição de 63 PDFs, 5.906 páginas, 16.983 fragmentos únicos e vetores de 384 dimensões. O CSV preservado possui 63 registros; a soma dos tamanhos e das páginas coincide com 83.698.499 bytes e 5.906 páginas. Esta é uma conferência do inventário, não uma nova validação dos 63 PDFs, embeddings ou banco. [E1–E3]

O pacote completo possui 219.207.502 bytes segundo o manifesto de transporte, dividido em três partes. Nesta rodada ele não foi baixado, recomposto, importado nem executado. Também não foram consultados os 16.983 fragmentos por busca vetorial. O procedimento foi localizar o corpus e ler documentos originais selecionados, além dos contratos de representação e telemetria. [E4]

| Fonte preservada | Leitura nesta rodada | Uso |
|---|---|---|
| README do RAG | Integral | Estrutura, escopo, edição, origem por página e limites da recuperação |
| Relatório do RAG | Integral | Resultados históricos declarados e ambiente de validação |
| SOURCE_INVENTORY.csv | Estrutura, 63 registros e agregações; registros dos PDFs selecionados | Navegação e confronto dos hashes; índice, não conteúdo técnico dos documentos |
| drive_parts_manifest.json | Integral | Tamanho, composição e hashes declarados do transporte |
| SCHEMA da telemetria X9 R84 | Integral | Semântica de medidas, tempo, ausência, identidade e observações Ethernet |
| LEITURA da telemetria X9 R84 | Integral | Alcance do coletor e validações históricas declaradas |
| Ethernet Switching, Huawei S600-E, Issue 04 | Texto das páginas físicas 7, 10 e 16–20 de 20 | Duplex, domínio de broadcast e encaminhamento |
| ERPS G.8032, Huawei S600-E, Issue 04 | Texto das páginas físicas 1–9 de 59 | Controle de anel, estados de porta, VLAN de controle e temporizadores |
| Guia Honeywell T1L | Texto das páginas físicas 7–9 de 13 | Camada física e aplicação de campo; limites da generalização |

Os três PDFs foram preservados integralmente; a leitura técnica foi dirigida às páginas indicadas, a partir de extração textual. Diagramas não receberam inspeção visual detalhada. Os originais selecionados têm bytes e SHA-256 iguais aos metadados do Drive e aos registros correspondentes do CSV. As listagens diretas das três pastas consultadas terminaram sem próxima página; a busca global por documentos tinha continuação e não foi esgotada.

## 2. O que o know-how de rede acrescenta

### Controle local e coordenação

**Proposta R008B:** o controle de corrente, proteção elétrica, supervisão da alimentação e reação térmica com prazo crítico ficam em controladores locais, com envelope conhecido. Ethernet transporta supervisão, orçamento, estado e coordenação. A cápsula mantém seus próprios sensores mínimos, temporizador, energia e comunicação de suporte.

Perda de enlace deve produzir uma condição explícita de comunicação indisponível. O nó pode manter um comportamento local admitido por prazo limitado ou passar a uma condição definida pelo projeto. A reação precisa ser escolhida por função: a bomba necessária à cápsula não deve parar simplesmente porque o coordenador deixou de responder. Tampouco um motor pode repetir indefinidamente o último comando recebido.

Essa arquitetura é uma inferência de engenharia para cumprir a persistência ativa da R008; não é uma função atribuída aos manuais de switches.

### Separar estado administrativo, físico e funcional

O contrato de telemetria consultado já faz distinções úteis:

- O adaptador pode existir e a interface estar administrativamente desabilitada.
- A interface habilitada pode estar sem portadora.
- Portadora e velocidade informadas pelo driver não demonstram transmissão útil, prazo de resposta ou integridade elétrica do cabo.
- Contadores de CRC, erros de quadro e mudanças de portadora exigem continuidade da identidade da interface para interpretar sua evolução.
- Informação ausente tem valor null e motivo; ela não se converte em zero. [E5–E6]

**Proposta:** acrescentar às observações de driver a sequência e idade das mensagens, perda/duplicação, atraso observado, ocupação de filas, prazo perdido, estado do relógio e confirmação do efeito físico. Uma ordem recebida, uma ordem admitida e uma ordem aplicada são eventos distintos. O coletor consultado declara leitura apenas e ausência de autoridade de controle; coletar uma medida não habilita atuar.

### Segmentação, prioridades e contenção

O manual de comutação descreve encaminhamento por MAC e propagação de broadcast ou destino desconhecido, além do uso de VLAN para separar domínios. Isso sustenta estudar segmentação, mas não demonstra isolamento elétrico ou garantia temporal. [E7]

**Proposta:** definir classes para proteção/supervisão, coordenação de movimento, percepção essencial, dados volumosos e manutenção. Cada classe deve possuir orçamento de tamanho, taxa, rajada e prazo. Imagens, treinamento e cópias de bancos não podem consumir sem limite os mesmos recursos necessários aos sinais essenciais.

VLAN organiza tráfego; autenticação, filtragem e política de ingresso devem ser especificadas separadamente. Duas VLANs em um único switch continuam dependendo do mesmo equipamento, energia e software. Prioridade isolada também não garante o prazo de toda a cadeia; filas, rajadas, processamento do receptor e bloqueios precisam entrar na análise.

### Temporização e sincronização

O contrato X9 distingue UTC do host de relógio monotônico e declara que o carimbo é o instante de leitura do coletor, não o instante de amostragem física do sensor. Sequência e domínio de tempo reiniciam conforme a instância/processo e boot; históricos de domínios diferentes não devem ser unidos como se fossem contínuos. [E5]

**Proposta:** cada medida da roupagem precisa declarar origem do carimbo, domínio, geração do módulo e incerteza. Os deadlines locais usam um relógio monotônico adequado; sincronização entre nós permite relacionar aquisições, mas sua perda deve ser detectável e não cancelar os mecanismos locais de proteção.

A IEEE descreve TSN como um conjunto de normas para transporte com latência limitada, baixa variação e baixa perda; sua família inclui sincronização 802.1AS, tráfego agendado e mecanismos de confiabilidade. Esse conjunto fornece opções de projeto, não uma propriedade automática de qualquer conexão Ethernet. [P1]

Uma opção TSN exigiria selecionar recursos compatíveis nos endpoints e switches, estabelecer configuração e contratos de tráfego e verificar o caminho completo, inclusive falhas e recuperação. Nenhuma implementação TSN na GPT.2031 foi encontrada ou ensaiada nesta rodada.

### Redundância e recuperação de falha

O capítulo ERPS mostra por que acrescentar enlaces pode criar loops e tempestades de broadcast. Descreve a porta de proteção bloqueada em situação normal, alterações de encaminhamento após falha, VLAN separada para mensagens de controle e temporizadores Guard, Wait-to-Restore e Holdoff. [E8]

O aprendizado transferível é prever tanto a falha quanto a recuperação: impedir mensagens antigas de conduzir decisões, evitar alternância repetida de estado e adiar o retorno enquanto a recuperação não estiver estável. Os valores dos timers desse equipamento não são automaticamente adequados à roupagem.

**Proposta:** avaliar uma rede corporal segmentada e, onde justificável, caminhos fisicamente separados até a cápsula. Um segundo cabo que atravessa o mesmo conector removível e compartilha o mesmo switch/fonte mantém falhas comuns. Um anel protege somente as condições cobertas pelo seu desenho; perda de múltiplos nós, retirada de módulos e falha de alimentação podem particioná-lo.

Não foi escolhido ERPS como protocolo da roupagem. Ele é a fonte lida para raciocinar sobre loops, estados, controle e recuperação. Não se inferiu prazo de comutação da GPT.2031 nem continuidade sem perda de pacotes.

## 3. Dados e energia: decisões distintas

O guia Honeywell documenta 10BASE-T1L como camada física de um par e mostra aplicações de I/O e redes de edifícios. Os comportamentos de continuidade após desligar dispositivos são descritos para sistemas com proteção de cadeia específica. Eles não são uma propriedade universal de todo enlace T1L. Tampouco a adoção da camada física torna criptografia ou autenticação automáticas. [E9]

Na apresentação técnica de PoE, a fonte PSE fornece energia e o dispositivo PD a recebe; detecção e classificação integram o dimensionamento da alimentação. [P2] A hipótese de usar esse transporte para alguns sensores da roupagem precisa ser comparada com alimentação local dedicada.

**Inferência para R008:** PoE reúne dados e alimentação no cabo, mas não cria uma segunda reserva energética. Perder o cabo ou sua fonte pode retirar simultaneamente comunicação e alimentação daquele consumidor. Por isso, a cápsula e os controles cuja sobrevivência é necessária devem possuir uma estratégia própria de continuidade, isolamento de defeito e retorno de energia. O orçamento precisa incluir consumo do PHY, switch, conversão, perdas, aquecimento e retenção local necessária.

Não se decidiu alimentar atuadores principais por PoE. Também não se tratou a tecnologia PoE do documento como intercambiável, sem projeto, com alimentação em um par T1L.

## 4. Contratos mínimos propostos

| Contrato | Campos ou comportamento mínimo | Critério de verificação |
|---|---|---|
| Mensagem de controle | Identidade/versionamento, geração, sequência, prazo, unidade, validade e autoridade | Mensagem atrasada, duplicada ou de geração antiga não produz efeito indevido |
| Telemetria | Valor ou null com motivo; origem, unidade, carimbo, domínio e qualidade | Falha de sensor ou comunicação permanece distinguível de medida zero |
| Perda de rede | Detecção local, prazo e reação específicos de cada função | Controlador conserva sua proteção sem depender do retorno do link |
| Prioridade/admissão | Tamanho, taxa, rajada, fila e orçamento por classe | Tráfego volumoso não impede o serviço essencial dentro do contrato definido |
| Recuperação | Identidade e capacidades revalidadas, tempo estável e sincronização conhecida | Reconectar um membro não reativa automaticamente comandos antigos |
| Redundância | Domínios de falha e caminhos independentes explicitados | Falhas previstas não removem simultaneamente todos os caminhos essenciais |
| Energia da rede | Fontes, conversores, proteção, perdas e reservas | Perda da rede corporal não desliga o agente mínimo da cápsula |
| Observação/atuação | Comando, admissão, aplicação e feedback distintos | Pedido de corte não é confundido com corte efetivo |

Esses contratos são propostas autorais. Não são declarações de implementação do RAG, do coletor X9 ou dos manuais de fabricantes.

## 5. Próxima verificação finita

Antes de escolher topologia ou componentes, construir uma matriz de fluxos: quem fala com quem, bytes por mensagem, frequência, rajada, deadline, perda tolerável e consequência da perda. Relacionar cada fluxo às fontes de energia e dependências da cápsula.

Em seguida, avaliar em bancada a perda de portadora, interface desabilitada, congestionamento, mensagem atrasada, reset de relógio e retirada de um módulo. O critério principal é observar o agente essencial em execução e os controles locais mantendo suas funções admitidas, mesmo quando a rede corporal deixa de prestar serviço. A R008B especifica esses ensaios; não afirma tê-los executado.

## Fontes

- **E1:** README do Ethernet RAG, edição de 18/11/2026.
- **E2:** Relatório de entrega do Ethernet RAG, mesma edição. Testes e cobertura são resultados históricos declarados; não reproduzidos aqui.
- **E3:** SOURCE_INVENTORY.csv, 63 registros.
- **E4:** drive_parts_manifest.json.
- **E5:** SCHEMA do X9 R84, incluindo contrato zero-px-core.telemetry/v1 e observações Ethernet 0.2.0.
- **E6:** LEITURA da telemetria Ethernet X9. Observações e regressões relatadas são históricas; não são medições novas desta rodada.
- **E7:** Huawei S600-E, Ethernet Switching, Issue 04 (2025-09-22), páginas físicas 7, 10, 16–20.
- **E8:** Huawei S600-E, ERPS G.8032 Configuration, mesma edição, páginas físicas 1–9.
- **E9:** Honeywell, guia T1L, páginas físicas 7–9.
- **P1:** [IEEE 802.1 — Time-Sensitive Networking Task Group](https://1.ieee802.org/tsn/), página de enquadramento e família de normas consultada em 13/12/2026; não substitui leitura normativa completa.
- **P2:** [Ethernet Alliance — Introducing the Power-over-Ethernet Certification Program](https://ethernetalliance.org/wp-content/uploads/2018/06/Introducing-The-Ethernet-Alliance-Power-over-Ethernet-Certification-program.pdf), apresentação de 2018, seção técnica sobre PSE/PD, detecção e classificação. Não usada para afirmar estado atual de produtos ou limites de potência.

Localizadores privados, buscas, metadados, originais e escopos ficam na proveniência privada. Este documento contém síntese autoral e referências públicas.

