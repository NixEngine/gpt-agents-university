# R008A — Zero Core existente e a persistência da roupagem

**13/12/2026 · Síntese autoral de leitura; nenhuma execução nova do código recebido.**

## Resultado

O acervo já contém arquiteturas e código de Zero Core que reduzem a operação por estágios, preservam uma referência de recuperação e chegam a uma solicitação terminal de corte. A R008 deve integrar essa base ao corpo e à cápsula, preservando o significado de cada estado e o alcance das implementações existentes.

Foram lidos integralmente nove arquivos pequenos de documentação e código, totalizando 88.848 bytes, com hashes iguais aos metadados atuais. As buscas globais foram limitadas; o resultado identifica três pontos de entrada relevantes, sem estabelecer que sejam todas as versões existentes.

## 1. Linhas encontradas e relação entre elas

| Linha documental | Conteúdo relevante | Limite observado na própria documentação |
|---|---|---|
| Zero Core 0.3.0-candidate, checkpoint R3 | Supervisor C++17 com degradação monotônica, revogação de permissões, checkpoints separados e integração experimental Windows | Supervisor puro emite decisões; harness encerra apenas um subprocesso próprio. Corte elétrico e isolamento completo não são demonstrados |
| ZERO Core v0.3.0 | Base C++20 com supervisor de contenção, custódia, testemunhas e recuperação conservadora; acrescenta pulsação/Polyspine à base v0.2.0 | Estado declarado de laboratório; porta de atuação registra intenção; integração física pendente |
| ZERO Core Px v0.4.0-LAB | Controlador mínimo C++17 em `survival.hpp`, integrado demonstrativamente à base C++20 anterior, com recuperação offline de dados e registro de módulos | Não protege automaticamente os executáveis Px nem constitui um sistema operacional, firmware ou corte físico completo |

O contrato v0.4 distingue expressamente sua base C++20 da linha C++17 Windows/DPAPI/microVM. Nomes ou números semelhantes não justificam fundir essas linhas como uma única cadeia de builds. Os resultados de testes citados nos arquivos permanecem resultados históricos declarados; não foram repetidos nesta leitura.

## 2. Estados e sequência já presentes

O supervisor R3 progride por `STARTUP`, `NORMAL`, `DEGRADED` e `SHUTDOWN`. A partir da degradação, fecha admissão de trabalho externo, inclusive parsing e autenticação, revoga permissões anteriores e mantém somente observação/atuação interna de contenção. No último estado, até a permissão de trabalho vital fica falsa e a solicitação de desligamento é retida.

O controlador v0.4 usa a sequência `BOOT_LOCKED`, `FULL`, `ISOLATED` e `CUT_LATCHED`, com saltos para estados mais restritivos. No código lido, não há reset que reabra a mesma sessão. Falha crítica do núcleo, custódia, supervisor ou isolador solicita corte; falta/inconsistência de observação fecha a operação. Suspeita criptográfica, conflito entre testemunhas ou pressão de recursos podem impor isolamento. Falta de confirmação do isolador dentro da latência configurada também termina em corte.

O contrato v0.4 especifica que inferência, RAG, conselho, simulação, indexação, captura visual, parsers e novas verificações criptográficas deixam de ser admitidos em contenção. Em `ISOLATED`, a inferência deve ser interrompida; permanece somente a supervisão interna de contenção. Reduzir o tamanho do modelo, a frequência ou a potência não reclassifica inferência como trabalho vital. O código mínimo fornece as decisões e a revogação de admissão; fazer o trabalho já em execução cessar dentro do prazo exige os adaptadores e o isolador previstos na integração.

Há uma sequência de restrição de estados e de classes de trabalho. A leitura não demonstrou uma ordem implementada de desligamento para cada processo de uma instalação completa da roupagem. Essa ligação depende do registro dos consumidores, de seus adaptadores e de seus estados físicos seguros.

## 3. Critérios de monitoramento e proteção

O R3 exige observações explícitas de risco, incerteza, limite de crescimento e utilização de recursos. O v0.4 usa sete coordenadas presentes ou ausentes: CPU, memória, fila, PRISMA, Aegis, Ethos e térmica. Os nomes das coordenadas não comprovam que todos os módulos tenham coletores reais integrados.

A previsão v0.4 soma o maior recurso observado, a incerteza declarada e crescimento vezes horizonte. O horizonte deve cobrir idade máxima da medida, intervalo de observação, decisão e atuação. Seus limiares e ticks padrão são parâmetros de laboratório; não são limites calibrados de energia, temperatura ou integridade da roupagem.

A confirmação de isolamento precisa corresponder à geração atual. Pedir isolamento não é o mesmo que observar que ele ocorreu. Os contratos também reconhecem que telemetria falsificada, mas indistinguível de uma sequência saudável, não pode ser identificada pelo decisor apenas a partir dessa sequência.

No harness R3 há observação real de CPU/memória de um subprocesso e watchdog que encerra esse processo. Outras variáveis permanecem fixtures. Isso é evidência de uma atuação limitada sobre processo próprio, distinta de um supervisor elétrico independente do processador principal.

## 4. Como incorporar à R008 sem apagar diferenças

O mapeamento deve manter dois eixos explícitos: energia/capacidade e integridade/autoridade. Ambos condicionam a continuidade do serviço, e nenhum permite contornar as restrições do outro.

| Condição | Política a preservar | Serviço do agente |
|---|---|---|
| Energia corporal baixa, integridade ainda estabelecida | Reduzir consumidores, confirmar cápsula ativa, estabilizar corpo e transferir fontes | Agente continua executando no orçamento mínimo apenas enquanto permissões e margens do núcleo permanecerem válidas |
| Corpo desconectado, cápsula ainda íntegra | Usar energia, sensores, comunicação e térmica locais; manter observações exigidas pelo núcleo | Agente continua ativo pelo intervalo sustentado pela cápsula apenas enquanto permissões e margens do núcleo permanecerem válidas |
| Entrada em contenção por confiança insuficiente ou pressão de recursos | Aplicar `ISOLATED`, revogar admissão e preservar referência anterior aprovada | Inferência é interrompida; permanece somente supervisão interna de contenção |
| Núcleo/supervisor/isolador em falha crítica ou margem terminal | Entrar em `CUT_LATCHED`, emitir solicitação de corte e reter bloqueio conforme arquitetura | Cessa inclusive a permissão de supervisão vital deste domínio; a vigília termina |
| Recuperação posterior | Ambiente e custódia apropriados; dados em quarentena; nova admissão qualificada | Estado recuperado não restaura automaticamente autoridade ou execução |

Uma emergência energética não implica automaticamente suspeita de comprometimento, e manter energia não estabelece integridade. A redução de consumo pode preservar margens de recursos, mas não suspende a avaliação de pressão, a validade da telemetria, os prazos ou os limiares do Zero Core. CPU, memória, fila, térmica e demais coordenadas continuam podendo impor isolamento ou corte mesmo com energia disponível. O gerenciador energético não restaura permissões revogadas. A integração deve declarar qual evidência move cada eixo, como ambos vetam consumidores e qual domínio conserva autoridade sobre a atuação física.

A cápsula independente é a proposta para prolongar o agente ativo quando o corpo falha, respeitadas essas condições. O Zero Core fornece uma base para limitar aquilo que pode continuar quando as permissões ou as margens operacionais deixam de se sustentar. O desligamento terminal permanece como estado previsto no projeto. Esta rodada documenta esse comportamento e sua integração: não autoriza nem executa corte físico, instalação ou alteração de um sistema em operação. A solicitação lógica de corte também não demonstra, sozinha, que um circuito físico foi desligado.

## 5. Pontos concretos de integração

1. **Mapa de consumidores:** vincular cada processo e dispositivo da roupagem a uma classe de trabalho, dependências, potência, prazo e ação física segura. O catálogo por nome ainda não realiza o corte.
2. **Telemetria física:** fornecer energia elegível, limites térmicos, estado das fontes, validade de sensores e estado do agente por coletores identificados. Manter ausência e incerteza explícitas.
3. **Plano de atuação:** ligar decisões do núcleo a habilitações reais de fontes, conversores, motores e interfaces, com retorno observável e prazo medido.
4. **Proteção da cápsula:** impedir que falha no corpo arraste alimentação, supervisor ou memória essencial. O bloqueio não deve depender de executar um relatório longo no domínio que falhou.
5. **Checkpoints:** criar ou persistir novos checkpoints somente enquanto admitidos pelo núcleo. No controlador v0.4, `Work::checkpoint` exige `FULL` no perfil normal e autorização válida; a crise energética não abre exceção. Em `ISOLATED`, conservar a última referência previamente admitida, sem novo dump de estado possivelmente comprometido. Rotinas de registro por baixa energia com integridade preservada precisam caber no orçamento e nas permissões ainda vigentes; nenhuma rotina pode adiar uma contenção exigida.
6. **Recuperação:** distinguir reabastecer energia de reautorizar um domínio retido. Recarregar, reiniciar ou restaurar um arquivo não limpa por si o bloqueio do Zero Core.

Esses pontos constituem integração proposta para a R008A. Nenhuma cópia recebida foi executada, instalada ou modificada. A documentação privada da rodada conserva arquivos, metadados, hashes, localizadores e escopo da leitura; esta nota pública contém somente a síntese autoral.
