# R009 — Auditoria da validade da referência durante o uso

**Achado:** o contraste de **306 contra 0 pacotes semanticamente inválidos admitidos** confirma a proteção na chegada. Ele não demonstra validade completa da referência durante sua permanência no controlador. Nos registros desta execução, a política `gated_local_fallback` manteve uma referência remota além de `expires_mono_ns` por **100,503160 ms**, somando dois episódios. A maior ultrapassagem individual foi **50,257484 ms**.

Esta auditoria somente leu os registros já existentes. Não reexecutou UDP, não abriu sockets, não reexecutou a planta e não alterou o receptor nem o replay. “Uso ativo” significa referência aplicada à planta numérica registrada, sem atuação física.

## Evidência e método

O auditor lê `receiver.jsonl`, `plant_causal_replay.jsonl`, `plant_simulated.jsonl` e a configuração da execução. Reconstrói os intervalos de validade com aritmética inteira em nanossegundos, usando as admissões efetivamente registradas, seus horários de chegada e as regras de seleção de modo do replay. Divide os intervalos também nos vencimentos do contrato, embora o controlador existente não use esse vencimento para mudar de modo.

Essa reconstrução independente conferiu **3.200 registros de modo e sequência aplicada por política**, totalizando 6.400 comparações: todas coincidiram com o replay causal existente. A duração de referência remota reconstruída no controle protegido foi 7,997367528 s, igual ao resumo anterior. Os hashes dos registros originais foram conferidos antes e depois da auditoria; nenhum mudou.

## Os dois episódios no controle protegido

| Sequência | Chegada ao receptor (s) | Vencimento declarado (s) | Fim do uso remoto (s) | Uso após vencimento (ms) |
|---|---:|---:|---:|---:|
| 99 | 1,980360719 | 2,080115043 | 2,130360719 | 50,245676 |
| 299 | 5,980355357 | 6,080097873 | 6,130355357 | 50,257484 |

Os horários são relativos ao início registrado do ensaio. A precisão numérica desses timestamps não implica garantia temporal de uma plataforma física.

A sequência 99 foi válida quando admitida. Depois dela, o cenário introduziu atraso de 180 ms nos novos datagramas, que passaram a ser rejeitados. A referência de 0,35 rad permaneceu em uso até completar 150 ms desde sua chegada, apesar do vencimento anterior. A sequência 299 teve comportamento equivalente no início da interrupção da rede, com referência de 0,55 rad.

Há **20 amostras existentes do replay** que exibem diretamente a permanência remota após vencimento, dez em cada episódio. Por exemplo:

| Tempo da amostra (s) | Sequência | Referência (rad) | Modo registrado | Torque numérico (N·m) |
|---|---:|---:|---|---:|
| 2,130 | 99 | 0,35 | `remote_reference_hold` | 0,247049 |
| 6,130 | 299 | 0,55 | `remote_reference_hold` | 0,388219 |

As amostras guardam o estado e o modo do subintervalo imediatamente anterior ao horário indicado. Elas mostram que não se trata apenas de um ponteiro antigo conservado no log: a referência vencida ainda participa do cálculo de torque da planta numérica.

## Por que ocorre

Na recepção, `expires_mono_ns` é comparado ao horário de chegada. Depois da admissão, a política protegida usa um watchdog de **150 ms desde a última chegada aceita**. O TTL declarado é de **100 ms desde a emissão**. O vencimento original não é conservado como condição de validade a cada uso.

Assim, na ausência de outra condição que interrompa o uso, o tempo possível após o vencimento é `150 ms − 100 ms + idade na chegada`. Nos dois episódios registrados, essa idade era aproximadamente 0,246 e 0,257 ms, correspondendo aos excessos observados. Uma futura execução com maior idade de chegada, ainda dentro do TTL, poderia produzir exposição maior; os 50,257484 ms não são um limite geral do projeto.

Se `expires_mono_ns` for definido apenas como prazo de admissão, esse comportamento segue a política atual. Para o contrato solicitado de validade durante a atuação, o vencimento precisa também limitar a permanência da referência.

## Geração do corpo: diferença entre receptor e replay

O receptor original em `ensaio_udp.py` verifica a geração do corpo na admissão, mas não a conserva e revalida a cada passo de atuação. O replay em `replay_e_verificacao.py` **já contém uma verificação adicional por subpasso**, comparando a geração do comando em cache à geração atual. Portanto, os dois caminhos não implementam exatamente a mesma política de validade ativa.

Nesta execução, a política protegida apresentou **zero tempo de referência remota com geração obsoleta** no replay e zero amostras desse tipo no diagnóstico online. Isso é compatível com a checagem do replay. Também não expõe a lacuna do receptor original, porque uma interrupção de dois segundos antecedeu a troca de geração: o watchdog já havia retirado a referência remota antiga antes da mudança.

O teste que falta para esse ponto é receber uma referência válida da geração antiga imediatamente antes de uma troca do módulo, e verificar sua retirada no próprio instante da mudança, sem esperar o watchdog. Esse teste não foi executado nesta auditoria.

## Admissão e uso ativo medem propriedades diferentes

| Métrica observada | `sequence_only_hold` | `gated_local_fallback` |
|---|---:|---:|
| Pacotes admitidos | 659 | 353 |
| Pacotes admitidos com violação semântica | 306 | 0 |
| Tempo de referência remota após TTL (ms) | 3.843,026050 | 100,503160 |
| Tempo de referência remota com geração do corpo incompatível (ms) | 760,219961 | 0 |
| Tempo de referência remota com autoridade inválida (ms) | 1.500,333566 | 0 |
| Tempo de exploração remota durante emergência (ms) | 1.999,666434 | 0 |

Os tempos das diferentes violações podem se sobrepor; não devem ser somados como se fossem intervalos disjuntos. O comparador simples também mantém referências por longo tempo durante a interrupção. Sua maior ultrapassagem de TTL foi 1.922,682953 ms.

As 18 verificações anteriores continuam compatíveis com esses achados: elas verificam admissão, propriedades do replay e condições específicas, mas não exigem zero permanência remota após o TTL. A auditoria acrescenta a propriedade que faltava medir.

## Próximo requisito: validade a cada uso

Antes de extrapolar esse contrato para atuação em hardware, a próxima implementação deve:

1. Conservar o contrato completo do comando admitido, incluindo vencimento, sessão/domínio de relógio e gerações de corpo e autoridade.
2. Validar esse contrato antes de cada uso, inclusive permissões e tipo de comando no modo local atual. O relógio e suas incertezas precisam integrar a definição quando houver mais de um host.
3. Encerrar o uso remoto no primeiro entre vencimento, limite do watchdog, revogação, troca de geração ou mudança de modo que retire a permissão. O fallback local precisa ser explicitamente selecionado.
4. Considerar todo o próximo intervalo de atuação: um comando válido no começo de um tick pode vencer antes do seu fim. Pode-se dividir o intervalo no vencimento ou antecipar o fallback conforme a política estabelecida.
5. Verificar **zero tempo de uso remoto após invalidação**, além de zero admissões inválidas, usando os mesmos casos e um caso novo com comando fresco imediatamente antes da troca de módulo.

Isso é um requisito e um controle de verificação propostos. Um controlador estrito de validade a cada uso **não foi implementado nem alegado como ensaiado nesta rodada**.

## Reprodução

```bash
python GPT2031_R009/rede/auditoria_validade_ativa.py
```

O script escreve somente `auditoria_validade_ativa.json`. O JSON preserva hashes dos insumos e dos dois códigos examinados, intervalos, amostras comprobatórias, comparações com o replay e limites da interpretação. O diagnóstico online é mantido como material complementar; devido ao mecanismo anterior de compensação de atrasos do relógio de parede, o replay causal continua sendo a referência para durações da planta numérica.
