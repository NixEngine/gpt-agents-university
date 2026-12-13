# R004 — Regulação distribuída por função, região e recurso

**Project Beats GPT 2031 · proposta de arquitetura.** A inspiração simpático/parassimpático organiza dois modos funcionais: mobilização e conservação/recuperação. Eles mudam prioridades e disponibilidade de recursos; não correspondem automaticamente a aquecer ou resfriar. A mesma condição pode exigir retirar calor de um motor, aquecer uma bateria e preservar temperatura em outra região.

Propomos três níveis complementares, com autoridade limitada. Dinâmica significa revisar ações conforme o estado observado; direcional significa escolher destinos e caminhos; reacional significa responder a mudanças locais. Distribuição evita depender de uma única decisão central para cada ação. O desempenho físico dessas funções será avaliado na implementação e nos ensaios.

## 1. Três níveis de regulação

**Resposta física local.** Materiais, passagens e interfaces respondem diretamente a temperatura, pressão e deformação. Uma retenção flexível atua sobre refluxo; um elemento termorresponsivo pode modificar uma abertura. Seu comportamento deve permanecer dentro de limites caracterizados de pressão, temperatura, curso e retorno. Essa resposta não recebe autorização digital a cada movimento, mas também não conhece objetivos globais. A geometria deve preservar caminhos necessários de rejeição ou circulação mínima nas condições de falha previstas.

**Controle regional.** Cada região acompanha fontes, destinos, sensores e atuadores próximos. Confere validade das observações, limites dos componentes, disponibilidade térmica e elétrica, posição realizada e drenagem. Pode selecionar zonas e sequências dentro de uma autorização delimitada. Uma região recusa comandos incompatíveis com suas intertravas, mesmo quando o objetivo geral pede mais potência. O controle eletrônico supervisiona o mecanismo material sem presumir que um comando enviado tenha produzido o movimento esperado.

**Coordenação de objetivos e recursos.** O nível geral distribui reservas, programa atividades concorrentes e compara necessidades das regiões. Considera movimento, computação, estado energético, proteção e recuperação. Recebe demandas e capacidades datadas; não substitui medições locais. Sua decisão pode adiar um serviço, reduzir atividade ou mudar destino do calor, mas não ultrapassar limites de fonte, componente, drenagem ou validade dos dados.

## 2. Modos funcionais e autonomia delimitada

**Mobilização** prioriza tarefas que requerem resposta, trabalho mecânico ou processamento. Pode aumentar o calor gerado, exigir mais rejeição e simultaneamente aproveitar parte dele em regiões frias. Não autoriza aumento ilimitado de corrente, temperatura ou circulação.

**Conservação/recuperação** prioriza reservas, manutenção térmica, inspeção e recuperação de condições operacionais. Pode reduzir atividade e reter calor; também pode abrir um radiador se uma região continuar quente. Retornar desse modo requer condições observadas, não apenas mudança de intenção.

Automatismo material é uma resposta constitutiva do componente. Automação por realimentação compara observações com objetivos e modifica comandos. Autonomia operacional delimitada permite escolher entre ações previamente admitidas, por região e intervalo, preservando recursos e critérios de interrupção. A coordenação permanece sujeita a falhas e à verificação de suas decisões.

## 3. Um orçamento compartilhado, com limites locais

Cada fonte informa dissipação efetiva, temperatura, caminho disponível, validade da informação e parcela já comprometida. Trabalho mecânico exportado permanece separado do calor local. Uma parcela encaminhada à bateria deixa de estar disponível à colmeia; calor retido pela envoltória não é somado novamente à geração. Bombas, válvulas, sensores e aquecedores pertencem ao mesmo orçamento elétrico.

A transferência exige temperatura e capacidade de transporte adequadas. Potência térmica disponível não basta quando a fonte é fria demais para o destino. Rejeição, perdas de transporte, armazenamento efetivamente caracterizado e déficits continuam registrados. O sistema não deve esconder um déficit distribuindo o mesmo recurso entre controladores diferentes.

O calor pode fundir neve ou gelo nas superfícies escolhidas. A ação depende da massa presente, do caminho térmico e da saída da água. Derreter junto de uma região que recongela ou de um dreno bloqueado pode apenas deslocar a obstrução. A arquitetura propõe verificar drenagem, limitar cada intervenção e confirmar o estado posterior; o fim de um pulso não comprova limpeza.

## 4. Cenários de projeto — comportamentos esperados

**Esta tabela especifica situações para avaliação futura; não contém testes executados.**

| Situação | Modo funcional | Comportamento esperado e condição |
|---|---|---|
| Movimento intenso, motor quente e bateria fria | Mobilização | Retirar calor do motor; encaminhar somente a parcela útil à bateria. Dissipar o restante em outra região, respeitando temperaturas, vazão e reservas. |
| Pausa, eletrônica ainda quente e extremidade fria | Conservação/recuperação | Reduzir atividade dispensável, preservar a região fria e manter rejeição na região quente. Não fechar todos os radiadores por haver demanda de aquecimento. |
| Neve na admissão e saída de água fria | Qualquer modo | Confirmar condição e drenagem, isolar o módulo quando necessário e tratar zonas autorizadas. Outras regiões podem continuar rejeitando calor durante esse aquecimento. |
| Fonte com calor em quantidade, mas temperatura insuficiente | Qualquer modo | Recusar a transferência incompatível, procurar outra fonte autorizada ou adiar a demanda. Registrar o déficit sem transformar watts disponíveis em temperatura inexistente. |
| Coordenação indisponível; dados locais ainda válidos | Modo regional previamente admitido | Continuar somente dentro de limites e reservas previamente atribuídos, não sobrepostos e ainda válidos. Não redistribuir recursos de outras regiões; restringir novas ações quando a autorização expirar. |
| Observação crítica vencida ou contraditória | Qualquer modo | Restringir o módulo e impedir pulsos elétricos dependentes dessa observação. Preservar respostas físicas de proteção projetadas; solicitar diagnóstico e verificação antes da retomada. |
| Desequilíbrio mecânico durante tratamento | Qualquer modo | Restringir geração e aquecimento do módulo afetado; não concluir automaticamente que o problema é gelo. Manter funções independentes das demais regiões dentro de seus limites. |
| Rejeição da carga elétrica do gerador | Qualquer modo | Solicitar alívio aerodinâmico e caminho elétrico independente compatível. Abrir o circuito do gerador não é, por si, alívio do rotor nem garantia de dissipação. |

## 5. Continuidade com W003

Preservamos as regras existentes: observações críticas ausentes ou expiradas restringem o módulo; aquecimento exige isolamento, orçamento e rotor estacionado ou estratégia simétrica validada. Retirar uma permissão interrompe o pulso. Depois dele vêm drenagem, verificação e retomada gradual. Falhas permanecem retidas até diagnóstico e reinício autorizado, sem retorno direto à geração normal.[1][2]

Perder a coordenação geral não equivale necessariamente a perder sensores locais. A continuação regional exige comprovar que suas próprias observações e autorizações continuam válidas. Essa capacidade distribuída é uma proposta nova; não está implementada pelo supervisor demonstrativo de W003.

A próxima especificação deve fixar responsáveis por cada intertrava, observações críticas, validade das reservas, confirmação de atuação e estados permitidos sem comunicação. A escolha dessas condições precede programação e ensaio integrado. Esta nota não adiciona simulador nem altera os estudos anteriores.

## Base documental lida

[1] [Supervisor demonstrativo W003](https://github.com/NixEngine/gpt-agents-university/blob/fe840de43cd1473a8be021b26cc5a8e8f4821282/studies/project_beats_gpt_2031/R003/modelo/supervisor_w003.py). Regras de observação, isolamento, orçamento e retomada; função sem conexão com hardware.

[2] [README de W003](https://github.com/NixEngine/gpt-agents-university/blob/fe840de43cd1473a8be021b26cc5a8e8f4821282/studies/project_beats_gpt_2031/R003/modelo/README.md). Fronteiras térmicas/elétricas, drenagem e alcance das verificações existentes.
