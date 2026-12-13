# R009 — ensaio UDP em loopback e controle local simulado

**13/12/2026.** Foram executados três processos próprios — emissor, proxy e receptor — usando sockets UDP reais em `127.0.0.1`, com portas alocadas pelo kernel. O ensaio durou 16 segundos de emissão e conservou todos os eventos. Os processos terminaram normalmente e os sockets foram fechados.

O ambiente é o executor desta sessão, não o X9. A inspeção coordenadora identificou ambiente virtual x86_64/AMD EPYC 9V74, com nove CPUs visíveis e sem medição de energia ou temperatura disponível. Outras frentes estavam computando simultaneamente; a carga não foi isolada. A tentativa mínima de criação e bind do socket está em `rede/tentativa_udp.json`.

## 1. O que foi medido e o que foi modelado

**Medido:** emissão e recepção de datagramas, filas do proxy, tempo monotônico, idade na chegada, ACK de aplicação, contagem de perdas deliberadas, encerramento dos processos e tempo de CPU dos processos próprios.

**Sintético:** atraso, perda, duplicação, reordenação, troca de geração, revogação de autoridade, emergência e recuperação. Essas condições foram inseridas em um proxy ou em um roteiro local explícito. A revogação/reautorização é uma fixture de teste; não se trata do Zero_Core real integrado.

**Simulado:** uma articulação torsional com inércia, mola, amortecimento, controle PD e limites de torque hipotéticos. Não houve movimento físico, inferência de modelo de IA, treinamento, medição de potência elétrica, tráfego pelo PHY Ethernet ou teste de TSN.

## 2. Configuração e comparação controlada

O emissor enviou a 50 Hz durante 16 s. A validade de chegada de 100 ms e o intervalo de 150 ms para fallback são parâmetros deste ensaio, sem qualificação para a roupagem. O relógio é `CLOCK_MONOTONIC` compartilhado pelos processos no mesmo host; sincronização entre máquinas não foi ensaiada.

A mesma sequência de recepções alimentou duas políticas:

- **Sequência apenas / mantém referência:** aceita uma sequência posterior à última aplicada, sem as demais verificações, e conserva o último setpoint de posição.
- **Validação com controle local:** verifica sessão/relógio, idade, geração corporal, autoridade e proibição de exploração em emergência. Diante de ausência, usa uma referência local predefinida de zero; sob revogação, o atuador numérico fica passivo; na emergência, usa essa referência com limite de torque menor.

Ambas as plantas possuem controle PD local. Portanto, esta comparação não é entre controle físico totalmente remoto e controle local; ela compara **admissão e manutenção de referências**, com políticas locais explícitas. O fallback não descobre sozinho uma postura segura: zero é uma referência hipotética do modelo.

| Intervalo | Condição inserida |
|---|---|
| 0–2 s | Operação nominal |
| 2–4 s | Atraso adicional de 180 ms |
| 4–6 s | Reordenação com atraso de 65 ms e duplicações |
| 6–8 s | Omissão de todas as novas transações; fila anterior conservada |
| 8–9,5 s | Mudança da geração corporal; emissor demora a atualizar |
| 9,5–11 s | Autoridade local revogada |
| 11–13 s | Emergência e solicitações de exploração recusadas |
| 13–16 s | Recuperação com reautorização explicitamente prevista no roteiro |

Uma mensagem adicional recebeu um domínio de relógio incompatível. O código contém apenas destinos localhost. O recebimento de um ACK é registrado como recepção/admissão, com `physical_confirmation=false`.

## 3. Resultados do transporte e da admissão

Foram **800 datagramas emitidos, 100 perdas deliberadas e 20 cópias adicionais**, resultando em **720 recepções**. Todas as transmissões do proxy foram reconciliadas com o receptor e todos os ACKs com o emissor; não houve perda adicional não explicada pelos registros desta execução.

| Resultado | Sequência apenas | Validação e controle local |
|---|---:|---:|
| Mensagens aceitas | 659 | 353 |
| Mensagens recusadas | 61 | 367 |
| Aceitas com alguma violação semântica | 306 | 0 |
| Aceitas após o prazo | 92 | 0 |
| Aceitas para geração corporal antiga | 38 | 0 |
| Aceitas sob autoridade revogada | 75 | 0 |
| Exploração aceita durante emergência | 100 | 0 |
| Aceitas com domínio de relógio incompatível | 1 | 0 |

O receptor com validação identificou 100 chegadas expiradas, 38 incompatibilidades de geração, 75 de autoridade, 100 solicitações de exploração em emergência e uma de relógio. Motivos de recusa podem coexistir; a soma de motivos não deve ser usada como número de datagramas únicos.

Uma chegada enfileirada antes da interrupção ainda ocorreu durante a fase de ausência, exercitando o caso em que perder comunicação não apaga comandos em trânsito.

Na fase nominal, a idade de aplicação observada teve mediana **0,255989 ms**, percentil 95 **0,433310 ms** e máximo **2,536819 ms**. Esses são valores desta execução local, com processos concorrentes e escrita de logs. Não constituem limite de latência, garantia de tempo real ou medida de um cabo Ethernet. Nas fases com atraso, a idade inclui o atraso artificial; os grupos são classificados pelo instante de recepção, de modo que uma cauda da fase anterior pode aparecer no grupo seguinte.

## 4. Resposta da planta numérica

Após a execução, foi feito um replay causal dos tempos reais de chegada: o integrador divide os intervalos nas chegadas, mudanças de modo e vencimentos do fallback. Assim, uma mensagem só modifica a referência a partir do instante em que foi recebida. Os registros da planta calculada durante o ensaio também foram preservados, mas não são usados como métricas principais: seu catch-up pelo relógio de parede podia deslocar a aplicação dentro do intervalo atrasado do escalonador.

O replay causal preserva **6.400 amostras**, 3.200 por política. Inércia 0,08 kg·m², mola 0,8 N·m/rad, amortecimento 0,12 N·m·s/rad, controle PD e torque máximo de 2 N·m são hipóteses. Na emergência o limite cai para 0,4 N·m. Uma perturbação de torque também foi simulada durante a ausência. Esses valores não dimensionam uma articulação da GPT.2031.

| Métrica do replay numérico | Sequência apenas | Validação e controle local |
|---|---:|---:|
| Erro RMS de rastreamento | 0,301060 rad | 0,207891 rad |
| Trabalho mecânico positivo | 2,102254 J | 0,861579 J |
| Trabalho mecânico negativo | −1,081888 J | −0,401020 J |
| Maior ângulo absoluto | 0,572188 rad | 0,524818 rad |

**O menor erro agregado não significa superioridade em todas as condições.** Durante o atraso de 180 ms, a política com validação abandona uma referência que não chega dentro do prazo e retorna ao zero local; isso piora o rastreamento da tarefa solicitada nessa fase. A contenção também pode trocar desempenho da tarefa por cumprimento do estado permitido. Os resultados por fase permanecem completos no CSV e no JSON.

O trabalho positivo é a integral dos trechos positivos de torque vezes deslocamento. Ele não é energia de bateria: perdas de transmissão, eletrônica, computação, sensores, aquecimento e regeneração não foram modelados nesta frente. Nenhuma autonomia da roupagem deve ser calculada diretamente a partir desses joules.

## 5. Verificação e limites

Dezoito verificações passaram, incluindo reconciliação de todos os datagramas e ACKs, recusa de comandos expirados/de geração antiga, autoridade revogada, exploração emergencial, domínio de relógio incompatível, comportamento passivo durante revogação, referência local durante emergência e encerramento dos processos. O arquivo de verificação registra cada condição.

O ensaio demonstra que o contrato pode ser exercitado por um harness executável e que a ordenação de sequência, sozinha, deixa passar os casos adversos inseridos. Não demonstra autenticação criptográfica, isolamento elétrico, estabilidade de marcha, proteção mecânica, orçamento de inferência ou continuidade do agente de IA. O campo de autoridade é confrontado com estado local predefinido; credenciais e protocolos criptográficos não foram implementados.

Os componentes fundamentais foram a interface de sockets e o relógio monotônico da biblioteca padrão Python. A documentação oficial registra o caráter monotônico e o uso dos timestamps, mas a resolução indicada pelo relógio não equivale à precisão de agendamento dos processos. [Python — time](https://docs.python.org/3/library/time.html) · [Python — socket](https://docs.python.org/3/library/socket.html).

## 6. Arquivos e reprodução

- `rede/ensaio_udp.py`: três processos locais, injeção e registros completos.
- `rede/replay_e_verificacao.py`: auditoria dos logs e replay causal da planta.
- `rede/figuras_rede.py`: gráfico e comparação tabular por fase.
- `rede/execucao_01/`: configuração, logs de emissor/proxy/receptor, planta online preservada, replay causal, resumos, verificação e estado dos processos.
- `rede/R009_rede_e_planta.png` e `.svg`: medições de chegada e resposta numérica identificadas separadamente.

Para uma nova reprodução, escolher diretório novo; o harness recusa sobrescrever JSONL existentes. A aplicação opera apenas em localhost e termina após o período finito configurado. Uma execução repetida terá tempos observados diferentes. O replay dos mesmos registros conserva a realização de rede e permite comparar as políticas sobre as mesmas chegadas.
