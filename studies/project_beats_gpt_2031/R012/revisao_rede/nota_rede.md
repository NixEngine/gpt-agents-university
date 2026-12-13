# R012 — revisão focal dos ensaios de rede retornados pela X9

**Conclusão:** as admissões e as durações de violação do replay foram confirmadas independentemente. A trajetória online da cópia v2, porém, conserva uma falha de causalidade temporal: aplica referências recebidas recentemente a ticks simulados anteriores à recepção. Portanto, a afirmação de zero violações precisa identificar o replay causal e os critérios efetivamente auditados; não caracteriza integralmente o controlador online.

Esta revisão leu códigos e registros, sem executar ou importar scripts recebidos, abrir sockets, atuar no hardware ou reintegrar a planta RK4. O auditor próprio está em [auditor_leitura.py](auditor_leitura.py); resultados, hashes e exemplos estão em [conclusoes_rede.json](conclusoes_rede.json). Todos os arquivos de entrada permaneceram inalterados.

## 1. Contagens e duração de uso inválido

| Etapa e política | Admitidas | Inválidas na chegada | Uso após TTL no replay | Geração incompatível no replay |
|---|---:|---:|---:|---:|
| 02 original: sequência apenas | 658 | 305 | 3.840,914886 ms | 760,530962 ms |
| 02 original: `gated_local_fallback` | 353 | 0 | 100,885075 ms | 0 ms |
| 03 v2: sequência apenas | 665 | 305 | 3.700,841267 ms | 760,561260 ms |
| 03 v2: `gated_local_fallback_v1_orig` | **360** | **0** | **151,282289 ms** | **130,560301 ms** |
| 03 v2: `strict_valid_on_use` | **360** | **0** | **0 ms** | **0 ms** |

Na etapa 02, 800 envios, 100 perdas deliberadas e 20 duplicações produziram 720 recepções. Na etapa 03, foram 800 envios, 93 perdas deliberadas e 20 duplicações, produzindo 727 recepções. Encaminhamentos, mensagens enviadas/recebidas e ACKs reconciliaram; não houve divergência nas decisões de admissão reconstruídas.

Os dois motivos do legado v2 **não são durações disjuntas**. Há **50,436308 ms de sobreposição** entre TTL vencido e geração incompatível. A união de uso inválido é:

**151,282289 + 130,560301 − 50,436308 = 231,406282 ms.**

O replay estrito teve zero duração inválida nos critérios reconstruídos. Foram conferidas **5 × 3.200 = 16.000 amostras de modo e sequência**, sem divergências em relação à reconstrução pelas recepções. Isso confirma o encadeamento dos comandos e modos; não é uma nova verificação da integração numérica ou dos valores de trabalho mecânico.

Fontes: `02_udp_x9_original/{receiver.jsonl,plant_causal_replay.jsonl,auditoria_validade_ativa.json}` e `03_validade_ativa_corrigida/{receiver.jsonl,plant_causal_replay.jsonl,auditoria_valid_on_use_v2.json}`, sob o diretório recebido — `../recebido/extraido/GPT2031-X9-R009-20261213/` (no pacote integral).

## 2. Ressalva material: ticks online anteriores à recepção

Em ensaio_validade_ativa_v2.py — `../recebido/extraido/GPT2031-X9-R009-20261213/scripts/ensaio_validade_ativa_v2.py` (no pacote integral), `receiver()` primeiro esvazia as mensagens disponíveis e atualiza a referência; depois recupera ticks ainda pendentes. Não impede que o contrato recém-recebido seja usado em um tick cujo instante simulado precede sua chegada ou emissão.

Na etapa 03, **212 ticks de `strict_valid_on_use`** usaram referência antes da recepção registrada; esses mesmos 212 também precedem a emissão. A antecipação máxima relativamente à recepção foi **0,786252 ms**. Exemplo: sequência 462, tick 1848 em **9,240000000 s**, emissão em **9,240078331 s** e recepção em **9,240786252 s**. A retroatividade pertence à marca temporal da simulação; não significa que a rede recebeu fisicamente um pacote antes de ele ser enviado.

O legado v2 apresenta os mesmos 212 casos. Na etapa 02, foram 305 ticks antecipados na política gated, com máximo de 0,796582 ms. Os registros completos dessa checagem estão em ticks_online_antes_recepcao.jsonl — `ticks_online_antes_recepcao.jsonl` (no pacote integral).

A auditoria v2 recebida verifica TTL e geração dos ticks online, mas não verifica `arrival_ns <= tick_ns` nem `issued_mono_ns <= tick_ns`. Por isso, seus zeros para expiração/geração online coexistem com essa falha. O cache também conserva apenas um subconjunto do contrato original, sem `issued_mono_ns`, esquema ou identidade dos endpoints; “contrato completo” é uma descrição mais ampla que as verificações implementadas.

## 3. Antecipação deliberada de fallback é outro mecanismo

O controlador online exige `tick_ns + 5 ms <= expires_mono_ns`. Isso pode retirar a referência até 5 ms antes da expiração nominal, para não atravessá-la durante o tick. As duas retiradas por TTL registradas anteciparam **0,121892 ms** e **0,123906 ms**. Essa escolha conservadora é distinta da aplicação retroativa de novas mensagens.

Já `replay_and_audit()` usa chegadas registradas e divide a integração exatamente no vencimento. Portanto, controlador online com antecipação e replay contínuo são **duas implementações numéricas distintas**. O zero do replay não valida automaticamente a trajetória online nem mede latência de interrupção física.

## 4. Comando fresco antes da troca de geração

Houve sete admissões estritas na recuperação 7,85–8,00 s. A última, sequência **399**, foi emitida em **7,980123993 s**, recebida em **7,980560301 s** e expiraria em **8,080123993 s**. Na troca de geração em 8 s, ainda restavam **80,123993 ms de TTL**. A retirada estrita por geração em 8 s consta de `strict_reference_withdrawn` no receiver.

Esse caso foi exercitado de fato, mas **8 s coincide com a grade de 5 ms**. Não verifica uma mudança de geração no interior do tick. O código online antecipa especificamente o TTL; não estende esse olhar adiante a qualquer mudança futura de geração/autoridade/modo.

## 5. Relação com nossa R010 e devolutiva

A R010 usa mudança em **7,007 s**, intrapasso, conserva intervalos completos e não executa planta online. Seu comparador `gated_r009_causal_replay` já revalida geração. O legado v2 do peer replica a política **online original**, sem essa revalidação. Além dos horários e das perdas diferentes, os próprios comparadores diferem; os totais não são uma comparação direta de superioridade entre máquinas ou versões.

A devolutiva útil é preservar o replay como evidência, corrigir a fila causal do controlador online e registrar emissão, recepção, admissão e aplicação com semânticas distintas. Uma futura mudança de geração intrapasso fecharia a lacuna dessa fronteira. Nenhum desses novos ensaios foi executado nesta revisão. O retorno confirma trabalho real de software na máquina declarada pelo operador; não comprova Ethernet físico, atuação robótica ou inferência de agente.
