# R013 — Px, Zero_Core, energia e confirmação de contenção

## Escopo da releitura

Foram relidos integralmente oito arquivos já preservados na R008A: **110.634 bytes e 2.091 linhas**, incluindo código C++ e contratos de duas gerações do Zero_Core. As cópias desta rodada são idênticas aos originais locais, com tamanho, número de linhas e SHA-256 em `fontes_core.json`. A leitura não executou, importou ou modificou código recebido e não fez nova consulta de atualidade no Drive. Portanto, descreve estes snapshots, sem afirmar que sejam as versões mais recentes existentes em todos os bancos.

Os identificadores C1–C8 abaixo citam arquivos concretos e seus hashes. As referências privadas de origem ficam no pacote integral, em `fontes_core/proveniencia_privada.json`. Declarações de compilações e testes anteriores permanecem atribuídas aos documentos de origem; não são resultados de execução R013.

## 1. Três planos que precisam continuar separados

Os materiais possuem mecanismos distintos de **alocação de esforço**, **autoridade para trabalhar** e **efeito sobre um executor**. No Px, SBE, homeostase, EWMA, PID, bandit e atores de redução de profundidade produzem decisões ou ajustam estruturas de configuração. No Zero_Core R3, uma camada independente pode fechar admissão e revogar tickets. O adaptador guarded ou o supervisor desktop é que acopla parte dessas decisões a processos próprios do sistema operacional. Um orçamento menor não demonstra cancelamento de trabalho já em voo; uma proposta de desligamento não demonstra corte elétrico. [C1, C2, C3, C7, C8]

Essa separação permite estudar repouso e reativação energeticamente sem transformar uma oportunidade de poupar bateria em autorização para reabrir uma sessão contida. A contraparte também vale: um circuito pode conservar energia, estado e telemetria sem ter permissão para executar inferência.

## 2. Máquinas de estados existentes: preservar as diferenças de versão

| Componente/snapshot | Estados e significado | Caminho de retorno observado na fonte |
|---|---|---|
| Supervisor de proteção Zero R3 | `STARTUP → NORMAL → DEGRADED → SHUTDOWN`; transições somente para a frente | Telemetria limpa pode retirar a pressão e evitar corte desnecessário, mas não devolve `DEGRADED` a `NORMAL` na mesma vida do supervisor |
| Coordenador adaptativo R3 | Orçamento numérico e histórico dependem do estado do observador; `MINIMUM/CONTAINED` congelam adaptação | Reset explícito exige reconhecimento e condições de recuperação; retorna a `MINIMUM`, apaga história adaptativa e preserva marcas de sequência/tempo |
| Zero Px v0.4, `Controller` | `BOOT_LOCKED → FULL → ISOLATED → CUT_LATCHED`, também monotônico | Não há API de reset. Recuperação offline usa nova instância provisionada localmente e não concede trabalho rico |
| Px desktop, execução controlada | `idle → admission → admitted → starting → running → [stop_requested] → finished` | É ciclo de vida de uma tarefa/processo; não equivale ao estado de confiança ou recuperação do Zero_Core |

Essas máquinas não são versões intercambiáveis de um único estado genérico “baixo consumo”. No R3, `SHUTDOWN` revoga inclusive a permissão de trabalho vital e mantém o pedido de encerramento travado. Na v0.4, `ISOLATED` deixa apenas o caminho vital definido pelo núcleo: `reserve()` nega `compute`, checkpoint, parsing, autenticação e efeitos externos porque todos exigem `admit_rich`. A presença de uma NPU eficiente ou de bateria novamente carregada não altera essa autorização. [C2, C3, C4, C5, C8]

Na v0.4, a construção com estado persistido `ISOLATED` ou `CUT_LATCHED` herda contenção terminal, em vez de restaurar `FULL`. O perfil `recovery_offline` também não libera computação rica. Isso deve acompanhar qualquer desenho de “membro sobressalente”: trocar hardware e restaurar um arquivo não restaura a autoridade anterior. [C4]

## 3. O que é observado e o que ainda precisa de um adaptador físico

O contrato de proteção R3 exige presença explícita de risco, incerteza, limite de crescimento e cargas de CPU, memória, fila, PRISMA, Aegis e Ethos. Integridade ausente não é integridade boa. Na v0.4, há sete coordenadas de recurso: essas seis cargas e uma coordenada **térmica**. Os sinais de núcleo, custódia, supervisor e saúde do isolador têm três valores: desconhecido, bom ou falho. Falha crítica local vence outros campos malformados. [C2, C4]

Essas coordenadas normalizadas não são watts, joules, probabilidade de falha ou temperatura em graus. A v0.4 tampouco tem uma coordenada explícita de energia restante em Wh. São necessários coletores e mapeamentos cuja unidade, validade temporal, incerteza e limite sejam registrados. A existência do nome de um módulo não comprova sua implementação: o próprio guarded harness declara que risco e PRISMA/Aegis/Ethos continuam fixtures na integração descrita, enquanto CPU/memória do processo próprio são observadas. [C1, C2, C4]

O horizonte configurado deve abranger idade da observação, intervalo de amostragem e latências de decisão/atuação. Essa desigualdade é uma obrigação de integração, não uma medição automaticamente produzida pelo valor configurado. Na R012, o contador RAPL indisponível continua sendo uma lacuna de energia; ele não pode ser preenchido por uma coordenada normalizada de “carga” do Zero_Core. [C2; evidência R012 citada pelo relatório integrador]

## 4. Achados concretos da releitura

### 4.1 Temperatura negativa e proteção térmica não estão prontas nesse caminho Px

Em `control.cpp`, `Vitals::set_resources` converte `temp_c * 1000.0f` diretamente para `std::uint32_t`; a função também converte CPU, memória e bateria sem uma validação local de finitude/faixa antes dos casts. Um inteiro sem sinal não representa milésimos negativos de grau Celsius. Portanto, esse caminho não é uma representação adequada para transportar diretamente a temperatura polar negativa proposta para a roupagem. A observação é estática; não foi executada uma conversão fora do domínio nem medido seu comportamento no compilador da origem. [C7]

Além disso, `Homeostasis::within_envelope` usa latência p95, proporção de rotas profundas, CPU e memória. `batt_pct` e `temp_c` aparecem no snapshot, mas não entram nesse predicado nem nos atores térmicos/energéticos desta implementação. Isso não prova inexistência de proteção em outros arquivos do projeto; mostra exatamente o limite do componente relido. [C7]

**Refinamento proposto:** no adaptador da roupagem, temperatura deve ter representação com sinal e presença explícita; valor ausente, zero Celsius e valor negativo devem permanecer distintos. Preservar unidade, fonte, timestamp e incerteza. Validar a faixa física antes da normalização de carga; usar um campo derivado separado para o supervisor. A reserva de energia e os limites de bateria precisam de critérios próprios e não devem ser inferidos de CPU baixa.

### 4.2 A v0.4 já exige feedback por geração, mas o prazo precisa de verificação adicional

O código `survival_v04.hpp` contém um mecanismo diretamente útil à lacuna da R012: `isolation_feedback` acompanhado de `isolation_generation`. A confirmação só é considerada para a geração atual. Entrar em `ISOLATED` aumenta a geração, limpa a confirmação anterior e registra `sealed_at_`. `deadline()` solicita corte quando a confirmação ainda não chegou dentro de `actuator_latency`. [C4]

Há, porém, um **caso candidato de ordem temporal identificado por leitura estática**. Em `observe()`, o feedback recebido atualiza `isolation_ok_` antes da chamada a `deadline()`. Com os defaults `max_gap=2` e `actuator_latency=1`, a sequência abaixo parece admitida pelo código:

| Tick de chamada | Evento hipotético | Estado esperado pela leitura do código |
|---:|---|---|
| 1 | Primeira amostra completa e quieta, feedback da geração 1 | `BOOT_LOCKED`, uma amostra de aquecimento |
| 2 | Segunda amostra quieta, feedback da geração 1 | `FULL`, geração passa a 2 |
| 3 | Amostra completa com suspeita criptográfica, demais valores quietos | `ISOLATED`, geração 3, confirmação apagada, `sealed_at=3` |
| 4 | Nenhuma chamada a `poll()` ou `observe()` | O prazo configurado de um tick não é examinado nesta chamada inexistente |
| 5 | Amostra fresca, feedback bom da geração 3 | Gap de dois ticks é permitido; o feedback pode tornar `isolation_ok=true` antes de `deadline()` examinar o prazo |

Esse cenário está registrado em `ack_trace_estatico.json` e **não foi executado**. Ele não demonstra quando o isolador físico realmente atuou; o formato recebido não oferece esse timestamp. Ele identifica uma condição em que uma confirmação observada depois do prazo pode ser aceita se o supervisor não tiver sido chamado na fronteira. Um adaptador externo com outra cadência pode impedir essa sequência, mas essa garantia precisa ser demonstrada, não presumida.

**Refinamento proposto:** avaliar a expiração antes de admitir um ACK tardio, ou exigir um registro confiável do instante de conclusão acompanhado de uma política explícita de atraso de observação. Depois de travado o corte, um ACK atrasado não pode limpar o latch. Definir separadamente prazo físico de atuação, prazo de observação e latência de comunicação evita usar uma evidência tardia como se tivesse chegado no prazo. [C4, análise própria estática]

### 4.3 O cancelamento Px confirma por que um pedido de pausa não basta

O contrato e o código desktop separam `stop_requested` de `finished`. O supervisor escreve um pedido cooperativo e espera uma janela limitada, mas declara `builtin_worker_cooperative_support=false`: o worker de produção não tem um ponto geral de interrupção dentro de uma operação síncrona. Após a espera, o supervisor pode terminar apenas seu worker próprio. A fonte usa `QProcess::kill()`, enquanto o harness Zero R3 descreve outro mecanismo, por `TerminateJobObject`; não são a mesma implementação. [C1, C5, C6, C8]

Quando o resultado do processo não permite concluir o efeito, o recibo conserva `operation_outcome=unknown_no_automatic_replay`. Esse é um comportamento que a aprendizagem corporal deve herdar: ausência de confirmação de uma ação não autoriza repeti-la cegamente. Um comando motor pode já ter alterado posição ou contato antes de a resposta se perder. [C8; aplicação proposta ao corpo]

## 5. Contrato proposto para energia por serviço útil

O estudo de desempenho deve usar dois eixos independentes:

- **Autoridade:** o estado real da versão integrada, com seus tickets, gerações e latches preservados.
- **Operação energética:** ativo, repouso solicitado, quiescência confirmada, retenção e reativação, sempre subordinados à autoridade corrente.

Repouso voluntário dentro de `NORMAL/FULL` pode admitir uma reativação mediante nova validação de recursos e autorização fresca. Recuperação de energia em `DEGRADED/ISOLATED` não reabre inferência. `SHUTDOWN/CUT_LATCHED` continuam terminais na instância. Um monitor vital separado pode preservar condições e sinalização quando permitido; isso não deve receber o rótulo de agente inferencial persistente se o executor do modelo está proibido ou desligado. [C2, C4; arquitetura proposta]

Para cada janela, conservar contagem de trabalho oferecido, concluído, concluído dentro do prazo e rejeitado; idade máxima da observação; transições e latências reais; energia de cada domínio medido; energia indisponível; estado do modelo/memória; custo de reativação. O denominador de eficiência deve identificar o serviço cumprido, por exemplo joules por resposta válida dentro do prazo. Reduzir o serviço entregue pode reduzir joules, mas não estabelece ganho para o mesmo serviço.

A contabilização energética do desligamento deve começar no efeito confirmado, não no pedido. Até o ACK, permanece uma obrigação de energia para operações em voo. Uma forma de representar a obrigação, ainda como requisito de projeto, é:

`reserva necessária >= energia vital no horizonte + energia máxima até quiescência + energia de transição + margem de incerteza`.

Se a latência máxima ou uma parcela energética é desconhecida, a desigualdade não pode ser declarada satisfeita por substituição por zero. Se o calor da computação participa do aquecimento, sua redução muda a demanda de aquecimento auxiliar; o saldo elétrico precisa incluir ambos e as perdas de distribuição. Esta releitura não estimou esse saldo nem calibrará automaticamente os limites normalizados do supervisor.

## 6. Protocolo de confirmação que estende a R012

O pedido de contenção deve carregar `transition_id`, identidade de instância do trabalhador, geração de autoridade, geração corporal e relógio/domínio temporal. O trabalhador deve fechar novas admissões, registrar a última operação iniciada e concluída e emitir ACK apenas quando a condição definida de quiescência for satisfeita. O supervisor registra separadamente pedido, recepção do ACK e eventual efeito observado por outro canal.

O estado publicado ao serviço essencial deve distinguir `pause_requested` de `pause_confirmed`. Um ACK antigo, de outra geração ou de uma instância anterior não confirma o trabalhador atual. Não se deve confundir geração de autoridade, geração corporal e identificador da transição energética. A expiração deve ser avaliada mesmo se nenhuma mensagem nova chegar. Um ACK posterior ao corte não reabre a sessão. [C2, C4, C8; especificação proposta]

Para um worker de software, contagem de operações e encerramento de processo podem demonstrar parte desse contrato. Para um atuador físico, ainda são necessários sinais apropriados de corrente, torque, movimento ou posição; sair de um processo não prova ausência de energia num conversor ou relaxamento de um mecanismo. O serviço essencial também deve declarar se preserva apenas alarme/telemetria, inferência periódica ou interação contínua.

Casos úteis para a integração: ACK correto no prazo; ACK ausente; ACK de geração anterior; ACK após o prazo com e sem polling na fronteira; operação que atravessa a solicitação; retomada de energia durante contenção; checkpoint parcial; relógio regressivo; Celsius negativo válido; temperatura ausente e zero distintos. Não foram executados no código recebido. Uma parte desses critérios foi exercitada em implementação própria isolada, conforme o complemento abaixo.

## 7. Fontes e hashes

| ID | Arquivo relido integralmente | Bytes / linhas | SHA-256 |
|---|---|---:|---|
| C1 | `GUARDED_RUNTIME_R3.md` | 6.005 / 91 | `aa29e207e9cd7e7cfbe21fb08125b896ba1168f3a4413e82187ff4f17c5d39ad` |
| C2 | `PROTECTION_CONTRACT_R3.md` | 13.810 / 244 | `8b419ab8bbbf2f14f228b9e0f91005dbcd5646f5b423f20d73b59b2e1448a45f` |
| C3 | `ADAPTIVE_CONTRACT_R3.md` | 12.882 / 225 | `e7897daef1b1cbaeb1ca07b5d5c39c27ac1c9932a85778a6602bf9cb1d56e508` |
| C4 | `survival_v04.hpp` | 10.993 / 209 | `6e5c8e98897e18bbd9d878dba77e06d4abc28d0de40e603df54a0aaeaeadaa4f` |
| C5 | `CONTROLLED_EXECUTION_LIMITS_CONTRACT_R1.md` | 7.879 / 161 | `1d8ea3f2b9a0e883b8f6f2228356baff3810f0ca2a4f8b0b7f54ae07705fb7f1` |
| C6 | `PX_CONTROLLED_EXECUTION_REENTRY_20260913.md` | 8.312 / 182 | `7be0e231ff425b78eae3881cc5af7814a4b09da60f2677bf61fb1b948859a0de` |
| C7 | `control.cpp` | 20.891 / 536 | `20093050b718089845fe8afdc2cddef9cfd8ad486e4bbb7f9621b4a915ebb20b` |
| C8 | `execution.cpp` | 29.862 / 443 | `ce3086de8caaaf91e6e3f0f5acf04926499e7fb8154136fe05ec1271658f99c9` |

O SHA-256 do `execution.cpp` relido coincide com a tabela de reentrada C6. Isso comprova identidade dos bytes desse snapshot com o arquivo declarado na tabela; não confirma novamente os resultados históricos de compilação, execução ou hardware.

## 8. Complemento executado: protótipo próprio C++20

Após a leitura, foi escrito um protótipo separado em `prototipo/observacao_quiescencia.cpp`, sem incluir ou executar os originais. Compilação com g++ 14.2 em C++20 e execução local retornaram código 0, com **30 verificações e zero falhas**. Quinze casos preservam a semântica da temperatura, presença, unidade, idade e geração; quinze casos verificam confirmação de pausa, identidade, expiração anterior à aceitação e latch.

O contrato desse protótipo adota recepção do ACK estritamente antes do prazo; igualdade já é timeout. O caso sem polling na fronteira é rejeitado na próxima chamada antes de processar o ACK. Esse resultado demonstra a política nova sob os vetores definidos, sem provar que o possível contraexemplo da fonte v0.4 ocorreu em execução. A confirmação continua um relato lógico do worker, sem atuação física, transporte autenticado ou concessão de autoridade. Arquivos completos, vetores, saída e limites estão em `prototipo/README.md`, `vetores.json`, `resultados.jsonl` e `execucao.json`.
