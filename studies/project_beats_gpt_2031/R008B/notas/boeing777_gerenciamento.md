# GPT.2031 — R008B: gerenciamento inspirado no corpus B777

Data de referência: 13 de dezembro de 2026. Documento de arquitetura proposta, elaborado a partir de leitura documental e inspeção estática. Nenhuma simulação, script do acervo, controle físico ou teste de aeronave foi executado nesta rodada.

## 1. O que foi encontrado e qual conhecimento transfere

O núcleo localizado é um estudo numérico executável em Python sobre controle remoto de um substituto simplificado de rolamento de aeronave de grande porte. Há relatório, parâmetros, resultados históricos, gráficos e manifesto de hashes. O próprio estudo exclui equivalência com a dinâmica, aviônica e leis de controle exatas de um Boeing 777. Sua classificação adequada é **simulação técnica de pesquisa com uso didático**, não simulador integral de todos os sistemas do 777, software de voo ou material de homologação.

Dois documentos relacionados ampliam o alcance: uma ponte metodológica para uma bancada de lâmpadas e um estudo derivado de idade do comando e época da referência. Este último apresenta resultados históricos de cinco políticas. Foram lidos os documentos; o código e os resultados do derivado não foram reproduzidos. Alegações de reprodução anteriores permanecem atribuídas aos documentos históricos.

O ganho imediato para a roupagem é distinguir intenção, validade temporal, execução local e efeito observado. A busca finita examinou metadados de duas pastas e preservou cinco arquivos originais, totalizando 72.367 bytes. Foram lidos integralmente quatro textos; no Python de 976 linhas, a leitura direta cobriu as linhas 1–137 e 275–455, além de busca textual no arquivo completo. A proveniência privada registra cada arquivo, hash, escopo e ligação de origem. **Distribuição elétrica, térmica e hidráulica completas do 777 não foram encontradas no material examinado.** As propostas nessas áreas abaixo são extensões de engenharia, explicitamente identificadas.

## 2. Onde o simulador realmente coloca atraso e perda

No código original, a cada amostra o estado corrente e a referência programada são usados para calcular imediatamente um comando. A aplicação desse comando é agendada em uma fila por tempo de chegada, com o atraso amostrado somado ao instante da emissão. Assim, o atraso representa de forma agregada o caminho de realimentação; não existe execução real de rede nem separação explícita entre transporte da medição, processamento remoto e transporte da atuação.

| Elemento | Comportamento observado no código original | Consequência para a transferência |
|---|---|---|
| Referência | Função temporal acessível ao cálculo remoto e ao controlador local | O fallback conhece a referência corrente; sua disponibilidade local precisará ser projetada no robô |
| Medição | Estado da planta numérica lido no instante da amostra | Não é ensaio de sensor, ruído, falha, sincronização ou enlace de telemetria |
| Atraso | Comando calculado agora, aplicado após atraso agregado | Pode representar uma ação baseada em estado que já envelheceu, mas não localiza qual trecho atrasou |
| Perda | Transação descartada na emissão, por sorteio ou intervalo de outage | Não é uma pilha de transporte, retransmissão ou captura de pacotes real |
| Fila | Heap ordenada por chegada; somente sequência posterior à última aplicada é aceita | Ordenação protege contra regressão de sequência, mas não contra idade excessiva |
| Outage | Impede novas transações emitidas dentro do intervalo | Eventos já enfileirados não são apagados e podem chegar durante esse intervalo |
| Sem atualização | Mantém o último comando aceito, inicialmente zero | Manter comando não equivale a manter posição nem a estabilizar uma planta perturbada |
| Fallback | Opcional; usa estado e referência locais após 60 ms sem chegada remota aceita | É uma segunda política de controle, não uma consequência automática do filtro |

No original, uma chegada antiga mas com sequência nova ainda pode atualizar o comando e reiniciar o relógio de fallback. Não há teste de idade absoluta. No derivado descrito pelo README, entram filtros de idade máxima e de época da referência. Esse documento destaca que rejeitar dados antigos sem fornecer uma política local apenas converte atraso em ausência; o comportamento durante a ausência continua precisando de definição.

Os 20 ms do filtro e os 60 ms do fallback pertencem às hipóteses históricas desses estudos. Não são prazos adotados para membros, BMS, sensores, cápsula ou agente. Cada prazo futuro deve vir da dinâmica e do dano admissível do respectivo subsistema.

## 3. Contrato de comando proposto para Px e Zero_Core

A proposta é anexar a cada solicitação: emissor e autoridade, sequência, instante de emissão, prazo, identidade do membro, versão do esquema corporal, época de operação, ação pedida, limites aplicáveis e política para ausência de atualização. A idade exige relógios e incerteza temporal conhecidos; um carimbo de tempo isolado não resolve sincronização.

O receptor avalia identidade, autoridade, sequência, idade, compatibilidade com o corpo atual e limites locais. Um comando autêntico pode continuar correto como registro histórico e já ser impróprio para atuação. Após substituir uma perna, comandos e modelos da configuração anterior devem perder autoridade sobre a nova configuração até identificação e calibração suficientes.

**Quem decide, quem atua e quem confirma são papéis distintos:**

| Papel | Responsável proposto | Evidência que pode produzir |
|---|---|---|
| Intenção e escolha da tarefa | Agente/Px | Objetivo, previsão, orçamento solicitado e motivo |
| Admissão da ação | Supervisor de modo e limites associado ao Zero_Core, com regras de proteção locais independentes do processamento deliberativo | Permissão limitada à configuração, ao tempo e ao orçamento vigentes |
| Execução | Controlador local do membro, driver, BMS, conversor ou controlador térmico, conforme o domínio | Comando aplicado, chave comandada, corrente ou velocidade solicitada |
| Confirmação física | Aquisição de estado e sensores apropriados, com diagnóstico de validade | Corrente, tensão, posição, contato, temperatura, pressão ou vazão observados |

Esses papéis separados não asseguram por si só independência física. Dois processos no mesmo chip, alimentados pelo mesmo regulador e lendo o mesmo sensor, continuam sujeitos a causas comuns. O projeto deverá explicitar a independência necessária em cada função. Um ACK da rede comprova recepção no ponto definido pelo protocolo; ele não comprova torque, chave aberta, vazão ou preservação do agente.

## 4. Distribuição de energia e isolamento: extensão proposta

A FAA documentou historicamente, para certos 777-200 e 777-300, modificações destinadas a permitir o corte de sistemas não essenciais diante de fumaça ou chamas. A contribuição é a capacidade concreta de retirar alimentação de cargas selecionadas; não se está copiando a distribuição elétrica nem a sequência de load shedding de uma aeronave [P1].

Para a GPT.2031, propõe-se registrar cada domínio com fonte, limites, dispositivo de isolamento, dependências, caminho de confirmação e condição de restauração. O conjunto prioritário é a cápsula ativa: processamento necessário ao serviço do agente, memória de trabalho, aquisição mínima, comunicação mínima, proteção e suporte térmico correspondente. Sua continuidade requer energia, componentes e caminhos que permaneçam fisicamente presentes; reservas em uma perna perdida não podem integrar a energia disponível da cápsula.

O desligamento progressivo de cargas é uma política proposta, dependente do estado:

1. Suspender exploração motora, treinamento, promoção de novas políticas e trabalho discricionário.
2. Reduzir sensores, comunicação e processamento adicionais conforme o serviço mínimo já definido.
3. Executar a transição motora necessária para uma condição mecanicamente sustentada, se possível e admitida pelo orçamento; então retirar a demanda motora dispensável.
4. Manter a cápsula ativa e os auxiliares indispensáveis durante a energia e a integridade remanescentes.

Não se presume que cortar potência instantaneamente deixe o corpo estável. Freios, apoios, postura, pressão residual e eventual energia de transição precisam ser considerados. O controlador local deve ter uma política específica por atuador: hold-last pode ser aceitável para uma indicação e inadequado para torque ou bombeamento.

Uma falha de curto, sobretemperatura ou isolamento em um ramo não deve tornar a desconexão desse ramo dependente de uma resposta do agente. A proteção local continua respeitando os limites do hardware, inclusive quando proteger o conjunto exige perder uma carga. Redundância nominal não resolve um curto compartilhado, um conversor comum ou a remoção física de toda a fonte.

## 5. Gerenciamento térmico e hidráulico: dependências visíveis

O corpus examinado não modela circuitos térmicos/hidráulicos do 777. A extensão proposta é representar relações entre domínios: desligar computação reduz demanda elétrica e também calor recuperável; desligar uma bomba pode interromper o suporte térmico de uma bateria ou da cápsula. Portanto, o supervisor precisa reavaliar energia, calor, fluxo e integridade em conjunto antes de declarar uma configuração disponível.

Os envelopes energéticos e térmicos anteriores permanecem hipóteses do projeto, sem novos cálculos nesta rodada. A indicação proposta distingue temperatura medida, previsão condicional, fluxo confirmado e estado desconhecido. Comando de bomba ligada não comprova fluxo; aquecedor desligado não comprova temperatura aceitável; pressão medida isoladamente não comprova ausência de bloqueio.

A segregação de circuitos e o gerenciamento local devem permitir isolar um membro sem depender da circulação por esse membro para sustentar a cápsula. Essa é uma exigência a demonstrar em um projeto futuro, não uma propriedade já verificada.

## 6. Indicação, alarme e checklist com confirmação

A orientação FAA sobre alertas distingue urgência de conhecimento e de resposta, trata falhas comuns ou em cascata do sistema e de sua indicação, e relaciona alertas às ações corretivas. A documentação Boeing descreve integração entre sistemas, indicações e checklists eletrônicos [P2, P3].

Aplicação proposta: apresentar a condição de maior consequência com a ação e o domínio afetado, sem apagar os eventos subordinados. Exemplo: “ramo da perna direita isolado; reserva desse ramo indisponível; movimento desse membro bloqueado; cápsula ainda alimentada por fonte local”. O painel separa **solicitado, autorizado, comandado, observado e desconhecido**, com idade e qualidade da observação.

O checklist da transição emergencial deve concluir itens pela evidência adequada: carga retirada confirmada por estado elétrico; membro imobilizado confirmado pelos sensores relevantes; cápsula ativa confirmada por seu serviço de processamento e resposta, não apenas por um LED ou por um MCU acordado. Alertas reconhecidos continuam rastreáveis enquanto a condição permanece. A falha de um sensor é tratada como informação insuficiente, sem inventar estado normal.

## 7. Degradação, retorno e aprendizagem motora

Perder comunicação remota deve levar a uma política local já definida, dentro dos recursos e do estado disponíveis. Retomar a comunicação não autoriza automaticamente comandos enfileirados, retomada de movimento ou retorno ao modo anterior. A restauração proposta exige observações recentes, identidade do corpo, autoridade atual, fontes conectadas, condições térmicas e capacidade de atuação.

O aprendizado motor progressivo da R008A se beneficia do mesmo contrato: registrar a intenção, a ação admitida, o comando efetivamente aplicado e a resposta medida. Tentativas bloqueadas pelo supervisor não podem ser rotuladas como se o atuador tivesse tentado executar a solicitação original. A política aprende sobre a planta real e sobre quais dados são válidos, sem receber poder de modificar suas próprias proteções.

Após troca de membro, a identificação e a calibração são recuperadas antes de ampliar habilidades. Em emergência, a exploração motora e a promoção de políticas ficam suspensas. O agente pode continuar recebendo observações, avaliando a situação e comunicando-se por sua cápsula ativa conforme o orçamento disponível. Movimentação, resposta de um microcontrolador e estado salvo não são demonstrações de continuidade subjetiva nem substituem o requisito funcional de manter o serviço do agente em execução.

## 8. Próxima evidência necessária

Esta rodada entrega requisitos e rastreabilidade, não validação de hardware. O próximo estudo poderá comparar comandos atrasados, perda, remoção de membro e falha de observação com as políticas de ausência claramente separadas. Deverá medir o que foi recebido, admitido, aplicado e observado; especificar o ponto exato de cada falha; e avaliar a restauração. Atraso de referência, atraso de medição e atraso de atuação merecem casos próprios, porque o simulador original os agrega.

## Referências públicas

- **[P1] FAA.** AD 2014-11-01, regra final histórica, resumo oficial sobre isolamento de cargas não essenciais em certos Boeing 777. [Cópia oficial disponibilizada pela EASA](https://ad.easa.europa.eu/blob/20141101.pdf/AD_US-2014-11-01_1). Consulta ao resumo histórico na página DOT; esta cópia oferece a referência documental. Não se oferece orientação de manutenção ou determinação de aplicabilidade atual.
- **[P2] FAA.** AC 25.1322-1, *Flightcrew Alerting*, especialmente §§7–10, integridade, prioridade, mensagens e integração com procedimentos. [PDF oficial](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_25.1322-1.pdf). Leitura direcionada; seus critérios aeronáuticos não constituem qualificação da roupagem.
- **[P3] Boeing.** *777 Design Highlights*, seção *Flight Deck*. [Página oficial](https://www.boeing.com/content/theboeingcompany/us/en/commercial/777/design-highlights.html). Usada apenas para a descrição geral de integração de indicações, sistemas e checklists.

As fontes privadas e os resultados históricos são identificados na proveniência de acesso restrito. Esta nota pública contém síntese autoral e propostas próprias; não inclui identificadores nem URLs privados.
