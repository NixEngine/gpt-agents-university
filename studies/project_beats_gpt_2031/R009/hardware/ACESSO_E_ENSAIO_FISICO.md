# Acesso e estado do ensaio físico — R009

## Resultado de acesso

O executor disponível informa arquitetura x86_64, modelo de processador AMD EPYC 9V74 e nove CPUs visíveis. Ele não foi identificado como o X9 de Júnior. A leitura de estatísticas de CPU/memória funcionou; a enumeração de interfaces por `socket.if_nameindex()` retornou EPERM. A criação e o bind de um socket UDP próprio em loopback funcionaram em teste separado.

Não foram encontrados dispositivos `/dev/ttyUSB*`, `/dev/ttyACM*` ou `/dev/nvidia*`. Os diretórios de sensores `powercap`, `thermal` e `hwmon` consultados estavam indisponíveis. Não foi encontrado um canal de atuação para motores, bateria, bomba ou relé da roupagem. Isso descreve o acesso desta sessão, sem afirmar que equipamentos não existam em outra bancada.

Assim, a rodada pode executar processamento e transporte de mensagens neste ambiente, testar contratos de telemetria com fixtures e simular a mecânica. Não pode produzir uma medição de potência elétrica, torque, equilíbrio ou temperatura da roupagem sem equipamento e instrumentação conectados. Foi solicitada ao usuário a identificação da bancada e do canal de acesso, sem interromper o trabalho independente.

## Trabalho efetivamente executado nesta frente

O adaptador experimental `adaptador_telemetria.py` processa temperatura assinada, conversões explícitas de unidades, ausência com motivo e proveniência. Os doze casos de `resultado_adaptador.json` são dados sintéticos em software. O código não adquire sensores, não atribui autoridade de controle, não foi instalado no X9 e não altera a fonte original do Project_Px.

## Condições para um ensaio físico interpretável

| Ensaio | Equipamento ou informação necessária | Medida principal |
|---|---|---|
| Telemetria real | Sensor/interface identificados, unidade, calibração e acesso de leitura | Valor, instante, validade e comparação com referência |
| Um atuador apoiado | Módulo, driver, limites de corrente/torque/posição/velocidade, suporte mecânico e reação local definidos | Comando aplicado e resposta física, com energia e tempo |
| Interrupção de rede | Caminho experimental separado, controle local e política de ausência definidos | Momento de perda, decisão local e efeito observado |
| Transferência de alimentação | Fontes, proteção e retorno elétrico identificados | Continuidade, queda de tensão, corrente e energia de transição |
| Comparação de posicionamento | Massas medidas, dimensões, fixações e mesma trajetória de referência | Torque, trabalho mecânico, energia elétrica e movimento do centro de massa |

A autorização do usuário para os ensaios foi recebida. A execução física permanece pendente de acesso e caracterização da montagem; não se solicitou nova autorização para os testes de software e modelos desta rodada.
