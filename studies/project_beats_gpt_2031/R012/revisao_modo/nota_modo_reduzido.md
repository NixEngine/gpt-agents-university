# R012 — Revisão do modo reduzido recebido da X9

**Conclusão:** os arquivos recebidos são coerentes com a continuidade de um **serviço sintético de consultas de estado por UDP local**, enquanto dois trabalhadores sintéticos entram em pausa lógica e depois retomam trabalho. Constam **50 consultas verificadas de 50**, incluindo **25 durante o modo de contenção**, e retomada posterior. O resultado não demonstra persistência de inferência LLM, transferência de estado ou failover de modelo.

Esta revisão leu os registros e examinou estaticamente `scripts/ensaio_modo_reduzido.py`. Nenhum script recebido foi importado ou executado, nenhum ensaio foi repetido e nenhum dispositivo foi acessado. Um auditor próprio de leitura produziu `auditoria_modo_reduzido.json`; suas 19 verificações de consistência passaram. Os hashes dos 12 insumos examinados permaneceram iguais durante a análise.

## Consultas e recuperação

O arquivo `05_modo_reduzido/queries.jsonl` contém exatamente as sequências 0 a 49, únicas e ordenadas. As flags de pausa e o modo registrado correspondem à fase esperada. As contagens conciliam com `resumo_modo_reduzido.json`, `service_stats.json` e a saída do processo preservada em `hook.stdout`.

| Fase | Consultas registradas/verificadas | Faixa dos instantes de envio relativos | RTT mediano registrado | Maior RTT registrado |
|---|---:|---:|---:|---:|
| Nominal | 15/15 | 0,002390–2,800119 s | 0,443231 ms | 2,265187 ms |
| Contenção reduzida | 25/25 | 3,000240–7,800134 s | 0,393396 ms | 0,490452 ms |
| Recuperada | 10/10 | 8,000130–9,800120 s | 0,410567 ms | 0,494211 ms |

As 50 consultas apresentam RTT positivo e finito; a mediana geral é 0,4207025 ms. Esses valores descrevem os RTTs registrados nesta execução de loopback, sem estabelecer um limite de pior caso ou disponibilidade contínua entre as consultas. O período nominal entre consultas é de 200 ms.

O verificador recebido considera uma resposta válida quando o número de sequência retornado e as duas flags de pausa correspondem à consulta. O log preserva o resultado dessa verificação e alguns campos selecionados, **não a resposta integral nem os timestamps brutos de envio e recebimento**. Portanto, esta auditoria reconcilia os registros e a lógica do verificador, mas não pode revalidar independentemente cada eco de sequência ou recalcular cada RTT a partir de datagramas brutos.

## O que permaneceu disponível

A função `perception_service` atende em `127.0.0.1` e monta uma resposta com modo, flags de pausa e um pequeno objeto chamado `synthetic_perception`. O ângulo desse objeto é uma constante de 0 ou 0,15 rad conforme o modo; `heartbeat_ok` é fixado como verdadeiro. Nenhum sensor físico fornece esses valores.

Assim, o resultado sustenta que um processo de consulta permaneceu responsivo aos pedidos amostrados durante a retirada de trabalho sintético auxiliar. O nome “percepção” identifica a interface do teste; não significa percepção do ambiente, monitoramento efetivo de articulações ou funcionamento de um agente conversacional.

O código não carrega pesos, não chama um runner de LLM, não migra RAM ou estado cognitivo e não executa failover. O inventário recebido também registra a etapa de runner local como não executada. A presença do Gemini como operador dos ensaios não transforma esse serviço de teste em inferência LLM incorporada à roupagem.

## Pausa dos trabalhadores: evidência e lacuna

Os contadores recebidos são:

| Trabalhador | Antes da pausa | Durante a pausa, contador declarado | Após retomada |
|---|---:|---:|---:|
| Exploração sintética | 542 ciclos | 0 | 341 ciclos |
| Trabalho não essencial | 580 operações | 0 | 365 operações |

Os contadores de trabalho antes e depois da pausa demonstram a atividade reportada nas duas fases. O código contém um ramo explícito que, em estado `paused`, dorme por 20 ms e executa `continue`, pulando a carga matemática. Isso é coerente com a intenção de suspensão lógica.

Entretanto, os contadores `ticks_while_paused` e `ops_while_paused` ficam **zero por construção do fluxo do programa**: o ramo de pausa sai da iteração antes de chegar ao trecho que poderia incrementá-los. Eles não são uma medida independente de ausência de trabalho após o instante exato em que o coordenador envia o sinal.

Se o evento de pausa chegar enquanto uma operação matemática já estiver em andamento, o trabalhador só o observará na próxima iteração; aquela operação permanece classificada na fase anterior. Não há log dos intervalos de execução nem horário de reconhecimento da pausa que permita medir essa cauda.

Além disso, as flags `exploration_paused` e `nonessential_paused` da resposta UDP são calculadas diretamente dos eventos de pausa/retomada do coordenador. **Elas não dependem de uma confirmação dos próprios trabalhadores.** O registro comprova a fase comandada e a continuidade das consultas, mas não garante que ambos já estivessem quiescentes antes da primeira resposta em modo reduzido.

## Encerramento dos processos

O script cria três filhos: exploração, trabalho não essencial e serviço de consultas. O resumo registra `all_own_processes_exit_zero=true`; a leitura estática mostra que esse campo é calculado sobre os códigos de saída dos três filhos após `join`. Não foram fornecidos registros individuais de PID e código de saída para cada filho, de modo que a evidência é agregada.

Há confirmação adicional nos registros do coletor: o processo principal do ensaio terminou com **código 0**, o coletor também terminou com **código 0**, não foram enviados sinais de limpeza ao grupo e o processo já havia concluído antes da limpeza. `hook.stderr` está vazio.

O coletor guardou 13 amostras ao longo de aproximadamente 13 s. Isso é a janela de observação e limpeza do coletor; as consultas do serviço cobrem aproximadamente 0–9,8 s. Não se deve converter os 13 s em uma demonstração de 13 s de atendimento contínuo.

## Limites físicos e próxima evidência útil

O inventário declara `ttyACM0` presente, mas não sondado/aberto. Declara ausência de motores, encoders, IMU, sensores de torque, packs de bateria, fonte controlada e carga eletrônica conectados para o ensaio. Não há resultado físico de movimento, equilíbrio, interrupção de torque, duração de bateria ou sobrevivência elétrica derivável deste modo reduzido. A interface serial enumerada, por si só, não identifica nem valida um controlador de robótica.

Também não foi demonstrada economia de energia atribuível ao modo reduzido: a tarefa revisada comprova um contrato de serviço, e os tempos de CPU agregados não substituem uma medição de energia por fase.

Para fortalecer a propriedade de suspensão em uma rodada posterior, a evidência faltante é concreta: reconhecimento de pausa e retomada por trabalhador com relógio monotônico, horário de início/fim do último trabalho, flags do serviço condicionadas a esses reconhecimentos, respostas UDP completas e registro individual de encerramento. Isso permitiria medir a latência de quiescência e diferenciar “pausa solicitada” de “pausa efetiva”. Nenhuma dessas mudanças foi executada nesta revisão.

## Reprodução da auditoria

```bash
python GPT2031_R012/revisao_modo/auditar_modo_reduzido.py
```

O auditor próprio somente lê arquivos e analisa a árvore sintática do script recebido. Escreve apenas o JSON da revisão, sem importar o script externo, abrir sockets ou repetir cargas. O estado final é `CONSISTENT_WITH_DECLARED_SYNTHETIC_SERVICE_SCOPE`, acompanhado das contagens e das lacunas acima; não é uma qualificação de persistência de LLM nem de segurança física.
