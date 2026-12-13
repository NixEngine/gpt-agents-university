# Project Beats GPT 2031 — R008A

## Project_Px, Zero_Core e aprendizagem da própria roupagem

**13 de dezembro de 2026 · Adendo de arquitetura e leitura técnica à R008.**

O Project_Px e o Zero_Core existentes oferecem uma base concreta para a redução de esforço, a contenção e o desligamento progressivo da GPT.2031. A contribuição desta rodada é localizar essa base, preservar suas versões e definir como poderá se conectar à cápsula de persistência ativa. O neurodesenvolvimento e a aprendizagem motora passam a constituir uma frente explícita do projeto: aprender a relação entre comandos, sensores e dinâmica do corpo real.

Esta entrega contém revisão estática e especificação proposta. Nenhum firmware foi instalado, nenhum processo externo foi encerrado e nenhum motor foi acionado. A R008, incluindo seus resultados numéricos W016, permanece preservada como uma rodada independente.

## 1. O que foi encontrado e efetivamente lido

Foram preservados **19 originais do acervo, somando 595.580 bytes**, com conferência individual de tamanho e SHA-256 contra os metadados obtidos. Dezessete receberam leitura integral; dois textos extensos receberam leitura dirigida, registrada na proveniência. A descoberta foi finita e não constitui um inventário completo de todas as cópias do Drive.

| Frente | Originais | Leitura | Resultado útil |
|---|---:|---|---|
| Project_Px | 7; 92.334 bytes | Integral: quatro arquivos C++/headers e três documentos | Governança de esforço, homeostase, admissão e interrupção de workers próprios |
| Zero_Core | 9; 88.848 bytes | Integral: documentação e controlador mínimo `survival.hpp` | Estados de contenção, revogação de permissões, supervisão vital e corte terminal |
| Sensoriomotricidade e neurodesenvolvimento | 3; 414.398 bytes | Arquitetura biomimética integral; mecanossensação e compêndio por seções | Currículo motor, identificação corporal, comparação entre previsão e medição |

A nota sobre mecanossensação foi lida nas linhas 1–119 de 269. No compêndio interdisciplinar foram lidas as linhas 2508–2705 de 5697, sobre cerebelo e aprendizagem motora e parte da bibliografia. O documento biomimético integral pertence a um protótipo computacional de jogo; seus resultados não são apresentados como desempenho de um humanoide. As notas por frente contêm a interpretação e os limites: [Project_Px](notas/project_px_publico.md), [Zero_Core](notas/zero_core_mapeamento_publico.md) e [aprendizagem motora](notas/neurodesenvolvimento_aprendizagem_motora.md).

## 2. Reaproveitar a implementação existente

### Project_Px: governar esforço e conter trabalho opcional

O código examinado já contém SBE, homeostase, orçamento por créditos, reflexos e detecção de mudança de regime. A homeostase usa suavização, histerese e PID com anti-windup para ajustar profundidade de rotas, busca, conselho e concorrência. O SBE pode devolver decisões de parada e rollback; uma decisão devolvida não comprova sozinha que todos os consumidores a apliquem.

O supervisor Windows/Qt concretiza admissão antes de criar o worker, limites de memória, monitoramento, pedido de parada, carência e encerramento do worker próprio. O worker de produção ainda não coopera com o pedido de parada durante operações síncronas, conforme o contrato e o código lidos. Portanto, a adaptação precisa considerar tanto a interrupção cooperativa quanto seu fallback restrito ao processo sob controle. [Fonte: nota Project_Px](notas/project_px_publico.md).

Na GPT.2031, o processo que mantém o agente essencial ativo deve ficar em um domínio protegido, fora do conjunto de workers opcionais descartáveis. Busca extensa, treino, simulação e planejamento pesado podem ser candidatos à interrupção. O serviço essencial precisa conservar também suas dependências: memória, aquisição mínima, temporização, comunicação e suporte energético/térmico.

### Zero_Core: preservar o significado das diferentes linhas

| Linha encontrada | Estados documentados | Evidência e limite |
|---|---|---|
| `0.3.0-candidate R3`, C++17/Windows | `STARTUP → NORMAL → DEGRADED → SHUTDOWN` | Contratos lidos integralmente. Supervisor puro emite decisões; harness descrito atua sobre subprocesso próprio |
| `ZERO_Core_v0.3.0`, base C++20 | `BOOT_LOCKED → OPERATIONAL → DEGRADED → HALT_LATCHED` | README integral. Base de laboratório com contenção e recuperação; não foi lida toda a implementação desta linha |
| `ZERO_Core_Px_v0.4.0-LAB` | `BOOT_LOCKED → FULL → ISOLATED → CUT_LATCHED` | Contrato e `survival.hpp` integrais. Controlador mínimo C++17 associado à base C++20 |

O contrato v0.4 distingue sua base C++20 da linha C++17 Windows. Elas não foram fundidas como uma única sequência de versões. Os testes mencionados pelos documentos são resultados históricos declarados, sem nova execução nesta rodada. [Fonte: nota Zero_Core](notas/zero_core_mapeamento_publico.md).

O Zero_Core já define redução de permissões e um estado terminal retido. A ligação de cada decisão a um conversor, motor, fonte ou barramento físico da roupagem ainda depende de adaptadores, confirmação de atuação e prazos medidos. A existência de um nome de estado não demonstra que o circuito correspondente já foi instalado.

## 3. Dois eixos: capacidade disponível e integridade operacional

O objetivo da R008 permanece **manter o agente ativo e vigilante enquanto o domínio sobrevivente puder sustentar esse serviço**. Operacionalmente, isso exige execução, contexto, percepção mínima e resposta observável. Armazenar dados para retomada posterior é uma função complementar.

A economia de energia e a contenção por perda de confiança precisam permanecer distinguíveis. O Zero_Core também trata pressão de recursos: separá-las conceitualmente não autoriza ignorar seus limiares, fornecer telemetria fictícia ou reclassificar inferência como supervisão vital.

| Condição | Comportamento proposto da roupagem | O que pode ser afirmado sobre o agente |
|---|---|---|
| Energia e integridade dentro dos limites | Operação admitida; exploração motora conforme orçamento e suporte | Serviço ativo normal, sujeito ao contrato medido |
| Energia corporal crítica, cápsula suficiente e permissões do núcleo válidas | Reduzir esforço, interromper trabalho opcional, estabilizar e desabilitar funções corporais dispensáveis | Serviço ativo reduzido, se as dependências essenciais continuarem operantes |
| Corpo perdido ou desconectado; cápsula íntegra | Usar computação, energia, sensores, rádio e controle térmico locais | Serviço ativo durante a autonomia efetivamente disponível |
| `ISOLATED` no contrato v0.4 | Interromper inferência e demais classes vedadas; manter a supervisão interna permitida | O objetivo de agente inferente ativo está interrompido nesse estado |
| `CUT_LATCHED` ou desligamento terminal correspondente | Solicitar corte e reter bloqueio segundo a arquitetura | Não há vigília ativa; a proteção e a recuperação posterior tornam-se objetivos distintos |

No v0.4, a contenção veda explicitamente inferência, RAG, conselho, simulação, indexação, captura visual, parsers e novas autenticações. O código termina com `vital_only=false` em `CUT_LATCHED`. A integração proposta conserva esse significado. Recarregar uma bateria não revoga um bloqueio de integridade; restaurar dados também não restaura automaticamente autoridade. [Fonte: contrato e código analisados na nota Zero_Core](notas/zero_core_mapeamento_publico.md).

A preservação de checkpoints deverá ocorrer enquanto a escrita estiver admitida. Um estado volátil produzido durante a contenção não deve substituir automaticamente a última referência aprovada. O regime de baixa energia com integridade preservada precisa de política explícita de registro, compatível com as permissões correntes.

## 4. Uma sequência de economia proposta para a integração

Esta é uma especificação de ligação ao corpo, ainda não uma sequência implementada de desligamento físico:

1. **Antecipar a pressão:** estimar energia elegível, consumo total e margem térmica, mantendo validade e incerteza das medidas.
2. **Recusar novas despesas opcionais:** suspender exploração motora e promoção de políticas; restringir treino, simulação e tarefas extensas.
3. **Reduzir consumidores já ativos:** usar a governança de esforço do Px e interromper workers opcionais com dependências conhecidas.
4. **Confirmar o domínio essencial:** observar agente, memória, sensores mínimos, comunicação, energia local e suporte térmico funcionando na cápsula.
5. **Conduzir o corpo a uma condição estável, se ainda houver capacidade:** a desenergização de motores precisa considerar apoio, travas e cargas. Desligar um atuador não garante imobilidade mecânica.
6. **Desabilitar os domínios dispensáveis e confirmar o resultado:** medir o retorno das habilitações, evitando tratar uma solicitação de corte como corte confirmado.
7. **Aguardar suporte com serviço ativo medido:** manter percepção e resposta no orçamento. Se as condições do núcleo deixarem de permitir esse serviço, aplicar a contenção e o limite terminal existentes.

Falhas críticas podem exigir uma ação imediata prevista pelo projeto, sem percorrer toda a sequência de economia. Os prazos e os valores de cada limiar ainda precisam ser definidos para a plataforma escolhida. Não foram inventados valores substitutos para fechar o documento.

## 5. Aprender a dinâmica do próprio corpo

O controlador inicial pode ter um repertório motor pequeno. Seu aprendizado pode ampliar a competência por meio de ações, medições e comparação entre o previsto e o observado. A mecânica construída fornece um modelo inicial; atrito, folga, atraso, calibração, deformação e variação de massa exigem identificação no sistema real.

Na pesquisa de Adolph e colaboradores, a locomoção infantil espontânea foi descrita como prática distribuída e variável. Nesta rodada foi conferido o resumo do artigo. A contribuição ao projeto é uma hipótese de currículo: introduzir experiências variadas e avaliar além de uma trajetória treinada, sem usar idades ou taxas de quedas humanas como metas para o robô. [Adolph et al., 2012](https://doi.org/10.1177/0956797612446346).

Bongard, Zykov e Lipson demonstraram, em um quadrúpede experimental, identificação de modelos do próprio corpo e adaptação após a retirada de parte de uma perna. Foram lidos resumo, métodos e resultados relevantes. Isso oferece uma base experimental para investigar a revisão do modelo corporal após troca ou perda de módulo; não comprova recuperação irrestrita de um humanoide. [Bongard et al., 2006](https://doi.org/10.1126/science.1133687).

### Currículo proposto

| Etapa | Experiência | Condição para ampliar a competência |
|---|---|---|
| Calibração | Identificar módulos, sinais, zeros, escalas, orientação e relógios, com corpo apoiado | Separar medidas válidas, ausência de sinal e falhas |
| Uma articulação | Pequenos movimentos admitidos, sob suporte | Prever direção, atraso e resposta em ações reservadas para avaliação |
| Esquema corporal | Relacionar encoders, IMU, contato e visão disponível | Conferir transformações, coerência e limites da estimativa |
| Primitivas | Alcançar, recolher, posicionar e recuar | Demonstrar precisão, consumo e prazo no domínio definido |
| Apoio e postura | Transferir carga e combinar articulações sob condições controladas | Detectar contatos e manter o apoio nos ensaios admitidos |
| Repertório | Combinar movimentos e variar gradualmente as condições | Reter desempenho e avaliar generalização fora das sequências de treino |
| Troca de módulo | Atualizar identidade, calibração, massa, inércia, geometria e resposta | Revalidar habilidades afetadas antes de liberá-las novamente |

A progressão depende de competência demonstrada. Um módulo nominalmente igual pode exigir recalibração. Um módulo maior ou com bateria diferente pode alterar distribuição de massa e dinâmica, mesmo que o encaixe elétrico e mecânico seja compatível. A troca precisa produzir uma nova versão da configuração corporal e invalidar apenas as habilidades dependentes que ainda não foram revalidadas.

### Contribuições médicas traduzidas em perguntas de engenharia

| Área de conhecimento | Contribuição proposta à GPT.2031 |
|---|---|
| Neurodesenvolvimento | Organizar aquisição progressiva, variedade de experiência e consolidação de capacidades |
| Propriocepção e integração sensorial | Estimar posição, movimento, contato e orientação usando sensores com incerteza e atraso conhecidos |
| Aprendizagem motora e estudos de modelos internos | Comparar previsão sensorial com resultado; atualizar o modelo corporal e a política candidata |
| Biomecânica | Relacionar geometria, massa, inércia, torque, apoio, atrito e energia às ações possíveis |
| Física médica e instrumentação | Calibrar medidas, avaliar ruído, deriva, resolução temporal, sincronização e grandezas inferidas |

Essas são aplicações propostas do conhecimento, e não equivalências anatômicas estabelecidas. A nota especializada registra quais partes do acervo foram efetivamente consultadas e quais referências primárias ainda precisarão ser aprofundadas antes da adoção de mecanismos específicos. [Nota de aprendizagem motora](notas/neurodesenvolvimento_aprendizagem_motora.md).

## 6. A proteção acompanha o aprendizado desde o começo

O aprendiz motor pode propor ações e versões candidatas de controle. A admissão considera energia, temperatura, integridade, apoio e limites de movimento. Proteções físicas independentes mantêm sua função quando o modelo aprendido erra, atrasa ou deixa de responder. Os limites não serão aprendidos por violação deliberada das especificações do hardware.

Cada episódio precisa distinguir **comando pretendido, comando admitido e comando efetivamente aplicado**. A telemetria deve preservar origem, unidade, instante, validade e configuração corporal. Uma recusa de proteção não pode ser registrada como execução; a ausência de leitura não pode se tornar zero. Ações recusadas, saturações, interrupções e resultados negativos fazem parte dos dados completos.

Durante a emergência, ficam suspensas a exploração motora e a promoção de políticas. A percepção mínima e o processamento necessário ao serviço essencial podem continuar enquanto admitidos. Esse desenho permite conservar o agente e seu conhecimento sem gastar a reserva tentando adquirir uma habilidade corporal nova durante a crise.

O [contrato documental de integração](contrato_integracao_R008A.json) registra os dois eixos, as dependências do serviço, os campos dos episódios, as condições de promoção e as lacunas de medição. Ele não é firmware nem um simulador executável.

## 7. Ajustes concretos encontrados no código Px

- **Temperaturas negativas:** `Vitals::set_resources` converte a temperatura multiplicada por mil para um inteiro sem sinal, também usado no armazenamento. Essa representação não comporta temperaturas negativas. A adaptação polar precisa de codificação adequada e validação da faixa antes da integração dos sensores.
- **Fração versus porcentagem:** a interface usa o nome `cpu_pct`, enquanto `cpu_max` tem padrão 0,80. Os chamadores não foram percorridos; o contrato da unidade precisa ser confirmado antes de concluir que existe um erro em execução.
- **Sensores presentes na interface, mas ausentes da decisão examinada:** bateria e temperatura chegam a `Vitals`, porém não entram nos caminhos `Homeostasis::tick` e `within_envelope` lidos. A proteção elétrica/térmica não está demonstrada por essa interface.
- **Atuação real:** `Reflex::OpenCircuit` aparece no enum, mas não é emitido pelos corpos de homeostase examinados. O nome não comprova abertura de circuito.
- **Plataforma:** os mecanismos Windows/Qt exigem backend e validação próprios para a cápsula ARM/MCU. A revisão não certifica integração já existente com ARM/NPU nem qualifica execução contínua de um modelo de linguagem nesse hardware.

Todos esses achados se referem à cópia e aos arquivos examinados. Nenhuma fonte foi alterada nesta rodada. [Evidência e escopo detalhados](notas/project_px_publico.md).

## 8. Ligação com a R008 e próxima integração verificável

A R008 já preserva a arquitetura da cápsula, os requisitos de proteção/controle e os **1.411 casos numéricos** do estudo W016. Seus consumos, fatores de disponibilidade e parâmetros térmicos são hipóteses de cálculo, sem benchmark físico de LLM. O conjunto inclui 14 cenários de ensaio de hardware planejados, ainda não executados. A R008A não acrescenta testes físicos nem altera esses resultados.

No exemplo energético da R008, as panturrilhas contêm 200 Wh de um total de 1.000 Wh; a cápsula contém mais 20 Wh realocados da reserva pélvica. Se o corpo inteiro se perder, somente as fontes que permanecerem fisicamente conectadas à cápsula poderão sustentar o serviço. A governança de software não altera essa contabilidade.

O próximo conjunto de integração fica delimitado por quatro entregas verificáveis:

1. Fixar a versão-base de Px/Zero_Core e um contrato de telemetria com unidades, temperaturas assinadas, ausência explícita e relógios identificados.
2. Vincular classes de trabalho a consumidores e dependências reais, preservando o agente essencial e confirmando cada atuação.
3. Medir o serviço mínimo do agente no hardware escolhido: consumo total, memória, percepção e latência de resposta, inclusive com perda do domínio corporal.
4. Produzir um episódio de uma articulação apoiada, com limites definidos, comando/medição/predição preservados e avaliação separada do ajuste.

Essas entregas permanecem pendentes de implementação e instrumentação. O resultado desta rodada é a base documental rastreável para realizá-las, atribuindo os mecanismos existentes aos projetos que já os contêm.

## Referências e rastreabilidade

- [Revisão do Project_Px](notas/project_px_publico.md): sete originais integrais; quatro hashes coincidem com a reentrada de setembro de 2026. Uma diferença de tamanho na listagem de um teste impede certificar toda a árvore como um único snapshot.
- [Revisão do Zero_Core](notas/zero_core_mapeamento_publico.md): nove originais integrais; linhas e contratos mantidos distintos.
- [Aprendizagem motora e fontes do acervo](notas/neurodesenvolvimento_aprendizagem_motora.md): escopos de leitura e propostas.
- [Referências científicas estruturadas](referencias_neuro.json): Adolph et al. (2012) e Bongard et al. (2006), com tipo de estudo e extensão da consulta.
- [Estado desta rodada](ESTADO_R008A.json) e [contrato proposto](contrato_integracao_R008A.json).

Os originais, consultas, localizadores e metadados completos estão no pacote privado da rodada. A edição pública contém a síntese autoral, as propostas e referências científicas públicas.
