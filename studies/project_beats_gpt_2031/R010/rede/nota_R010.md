# R010 — validade do comando durante seu uso

**13/12/2026.** A R010 isola uma diferença entre admitir um comando válido e continuar usando esse comando depois que uma condição deixa de valer. Uma única rodada real de UDP em localhost alimentou três políticas; o movimento foi calculado posteriormente em replay numérico causal. Os arquivos publicados da R009 não foram modificados.

## Resultado principal

O legado do replay causal R009 e a política estrita admitiram **as mesmas 379 mensagens**, com **zero violações semânticas na chegada**. Apesar disso, o legado acumulou **100,573974 ms de referência remota ativa depois do vencimento do TTL**. A política estrita acumulou **zero nanosegundos de referência inválida ativa nos intervalos do modelo**.

| Resultado nesta realização | Sequência apenas | Legado do replay R009 | Contrato estrito durante uso |
|---|---:|---:|---:|
| Mensagens admitidas | 683 | 379 | 379 |
| Admitidas com violação na chegada | 304 | 0 | 0 |
| Tempo de referência remota ativa | 15,998015925 s | 8,504712497 s | 8,404138523 s |
| Tempo ativo com qualquer violação | 7,613172751 s | 0,100573974 s | 0 s |
| Tempo ativo após TTL | 3,340492676 s | 0,100573974 s | 0 s |

Motivos de violação podem coexistir no mesmo intervalo. A duração com qualquer violação é a união desses intervalos, não a soma das durações por motivo. As admissões são eventos discretos; o tempo ativo é duração de uso no replay. Um ACK continua significando somente recepção e decisão de admissão, sem confirmação física de efeito.

## O que foi preservado e o que mudou

O comparador `gated_r009_causal_replay` preserva as proteções que já existiam no **replay causal** da R009: geração corporal, autoridade local permitida, modo de emergência e watchdog desde a última chegada aceita. Chamá-lo de filtro exclusivamente de chegada seria impreciso. A lacuna era não conservar e exigir o prazo de emissão/expiração ao longo da retenção da referência.

Na R010, `politica.py` é a fonte compartilhada pelo receptor e pelo replay. O cache conserva o contrato inteiro: sessão, relógio, emissor/receptor, sequência, emissão, expiração, geração corporal, geração de autoridade, modos permitidos, tipo e referência. Uma recusa não renova o contrato, o relógio de chegada ou o watchdog.

`strict_contract_during_use` verifica o contrato antes de cada trecho de uso. Os intervalos usam nanossegundos inteiros e a convenção **[início, fim)**: um trecho pode terminar exatamente no vencimento, mas não pode continuar após ele. A integração é dividida nas chegadas reais, no TTL original, no watchdog e nas mudanças locais previstas. O primeiro limite inválido retira a referência; o contrato fica marcado como retirado até nova admissão válida.

Não existe planta online nesta edição. O receptor faz transporte, validação e logs. O replay aplica cada comando somente em sua chegada registrada, conservando o passado. Foram registrados **11.856 intervalos de controle** e **9.600 amostras de estado**; cada intervalo guarda contrato, contexto, decisão, estado numérico anterior/posterior e duração.

## Ensaio executado

O ensaio usou três processos próprios, sockets UDP em `127.0.0.1`, portas alocadas pelo kernel, 16 segundos de emissão e 0,5 segundo de drenagem. Os processos receberam limite de CPU de 5/6 segundos e encerraram normalmente, com status zero. Nenhum equipamento, interface, serviço, alimentação ou motor foi alterado.

Parâmetros: emissão de **50 Hz**, TTL de **100 ms**, watchdog legado de **150 ms**, saída de estado a cada **5 ms**, atraso sintético de **180 ms**, reordenação por atraso de **65 ms** e cópias adicionais separadas por **12 ms**. Esses valores são hipóteses do ensaio, sem qualificação para a roupagem.

| Intervalo | Condição prevista |
|---|---|
| 0–2 s | Tráfego nominal |
| 2–4 s | Atraso de 180 ms |
| 4–6 s | Reordenação e duplicação |
| 6–7,007 s | Tráfego nominal antes da mudança de geração |
| 7,007–8 s | Nova geração local; emissor atualiza sua geração após 7,75 s |
| 8–9,5 s | Ausência sintética de novos encaminhamentos |
| 9,5–11 s | Autoridade local revogada |
| 11–13 s | Emergência; solicitações exploratórias recusadas |
| 13–16 s | Recuperação no cenário previsto |

Foram **800 envios**, **75 perdas deliberadas**, **20 cópias adicionais** e **745 recepções**. Todos os encaminhamentos e ACKs foram reconciliados. As três políticas receberam exatamente essas mesmas chegadas. O deslocamento da ausência para 8–9,5 s permite testar uma mudança de geração precedida de tráfego fresco; não é uma repetição idêntica do cronograma R009 nem uma comparação direta de seus totais globais.

## As duas fronteiras

### TTL no interior de um passo

Na rodada real, o comando 99 expirou em **2,080085799 s**. O legado manteve a referência até **2,130318174 s**, somando **50,232375 ms** após o prazo. O segundo intervalo ocorreu com o comando 399, somando **50,341599 ms**. A soma é **100,573974 ms**. O acréscimo sobre 50 ms em cada caso decorre de contar o watchdog a partir da chegada, enquanto o TTL é contado desde a emissão.

O teste focal determinístico usa um comando emitido em 2 ms, recebido em 20 ms e válido até 102 ms. Dentro do passo [99,104) ms, a política estrita conserva o uso válido em **[99,102)** e aplica fallback em **[102,104)**. Assim, não elimina antecipadamente os três milissegundos ainda válidos nem prolonga os dois já vencidos.

### Geração no interior de um passo, com comando fresco

A mudança local ocorre em **7,007 s**, dentro do passo [7,005;7,010) s. O registro real confirma que o comando **350** chegou em **7,000319420 s**, foi admitido antes da fronteira e expiraria apenas em **7,100071100 s**. Na mudança, ainda restavam **93,0711 ms de TTL**.

O legado R009 e a política estrita passaram a fallback na fronteira de geração; o comparador de sequência apenas continuou usando a referência inválida. O caso comprova a proteção de geração que já existia no legado, sem atribuir essa proteção como novidade da R010. O teste focal independente reproduz a fronteira com um comando fresco e confirma tanto a preservação do trecho válido quanto a recusa posterior de geração antiga sem renovação do cache.

São **exatamente dois testes focais**, ambos aprovados. A auditoria independente também reconstruiu admissões e validade por intervalo sem importar `politica.py`: conferiu 745 recepções, 2.235 decisões de admissão no replay, 11.856 intervalos e a testemunha real anterior à mudança de geração. Seu relatório está em `../notas/revisao_rede.md` e `../notas/revisao_rede.json`.

## Resposta mecânica do modelo

| Métrica numérica | Sequência apenas | Legado do replay R009 | Contrato estrito |
|---|---:|---:|---:|
| Erro RMS da tarefa | 0,268803 rad | 0,210427 rad | 0,206770 rad |
| Trabalho mecânico positivo | 2,114610 J | 1,003808 J | 0,991291 J |
| Trabalho mecânico negativo | −1,094831 J | −0,545168 J | −0,528650 J |

A planta é uma articulação torsional hipotética: inércia de 0,08 kg·m², mola de 0,8 N·m/rad, amortecimento de 0,12 N·m·s/rad e servo PD local. O torque é limitado a 2 N·m, ou 0,4 N·m na emergência. Uma perturbação de 0,35 N·m foi aplicada numericamente entre 8,4 e 9,2 s. Todas as políticas têm servo local; a comparação modifica admissão e manutenção da referência.

Esses resultados não provam melhor desempenho em qualquer tarefa. Recusar uma referência pode aumentar erro de rastreamento ou exigir trabalho para retornar à posição local. Os resultados por fase permanecem disponíveis. Trabalho mecânico não inclui perdas elétricas, processadores, sensores, térmica ou regeneração e não determina autonomia da roupagem.

## Alcance da conclusão

O transporte e seus horários de chegada foram reais neste executor. Falhas de rede foram programadas. A validade durante uso foi avaliada **nos intervalos do modelo causal**. A divisão exata na fronteira representa reação ideal ao evento local conhecido; não mede atraso de despertar do SO, driver, fila de comando, barramento, servo ou parada mecânica. Um corpo pode manter velocidade depois que a referência é retirada, e isso é distinto de continuar usando o comando vencido.

O relógio monotônico é compartilhado por processos do mesmo host. Não foram ensaiadas sincronização entre máquinas, autenticação criptográfica ou resistência a pacotes malformados: o harness emite suas próprias mensagens com esquema conhecido. O cenário de autoridade é uma fixture local, não a execução do Zero_Core original. As solicitações exploratórias são tipos de mensagem; nenhum treinamento, LLM, NPU ou agente inferente foi executado.

`proveniencia_R009.json` conserva caminhos e hashes dos originais, incluindo figuras, fontes, logs e resumos R009. `MANIFESTO_REDE_R010.json` identifica os novos entregáveis. A rodada é um adendo à evidência anterior, sem substituir os resultados publicados nem repetir a solicitação já enviada à equipe X9.
