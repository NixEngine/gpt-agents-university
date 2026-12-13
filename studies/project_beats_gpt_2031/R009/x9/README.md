# GPT.2031 R009 — pacote local para operadores da X9

Destinatários da execução coordenada: **GPT.PONTE, GPT.CEDRO e Gemini Antigravity X9**. Este diretório contém o coletor e o contrato de retorno. A solicitação nominativa e a entrega do pacote são conduzidas pelo coordenador; criar estes arquivos não significa que a X9 já os recebeu ou executou.

## Escopo

`coletor_x9.py` registra leituras de CPU, memória, temperatura, energia e potência que o Linux expuser ao usuário atual. Consulta `nvidia-smi` quando já estiver instalado. Não instala pacotes, solicita privilégios, altera serviços, drivers, ventoinhas, limites de potência ou clocks. Não acessa rede nem comanda energia ou motores. Requer **Linux e Python 3.11 ou posterior**; usa somente a biblioteca padrão.

A duração de observação aceita é de **1 a 300 segundos**, com intervalo de 0,2 a 60 segundos e prazo de 0,1 a 5 segundos por consulta NVIDIA. São limites de aplicação: o encerramento acrescenta até 3 segundos de espera pelo processo próprio, além da consulta inicial e do trabalho de gravação. Não é um prazo de tempo real garantido pelo kernel. Leituras de drivers e criação de processos dependem do sistema operacional. O script não usa loops infinitos de `nvidia-smi`.

Nenhuma GPU, modelo, runner, NPU, instrumento de potência ou sensor é presumido. A ausência fica registrada. O nome `--label` é declaração do operador; o script não autentica fisicamente qual computador é a X9.

## 1. Coleta inicial sem carga criada pelo pacote

Na raiz `GPT2031_R009`, utilize um **nome de saída ainda inexistente**:

```bash
python3 x9/coletor_x9.py --output x9_resultados/telemetria_inicial_001 --label X9_operador_identificado --duration 20 --interval 1
```

O coletor recusa reutilizar diretórios. Ele observará a carga existente; não encerra outros processos para fabricar uma condição de repouso. O operador deve registrar atividades concorrentes e condições do equipamento no relatório de retorno.

## 2. UDP em localhost

O harness da frente de rede já está em `rede/ensaio_udp.py`. O comando seguinte cria uma execução independente de 16 segundos de emissão, com três processos e portas apenas em `127.0.0.1`:

```bash
python3 rede/ensaio_udp.py --output x9_resultados/udp_local_001
```

Ele usa atrasos, perdas, duplicações e mudanças de autoridade **sintéticos**. Mesmo executado na X9, localhost não mede o PHY, o cabo, o switch ou a rede Ethernet externa. Todos os eventos devem retornar. A comparação de políticas usa as mesmas recepções de datagramas.

`rede/replay_e_verificacao.py` desta edição aponta para a execução preservada `rede/execucao_01`. Não executá-lo esperando que analise automaticamente a nova pasta. Retornar os logs da X9 permite ao coordenador executar o replay causal na nova realização. As métricas de planta online do harness são diagnósticas; a limitação de causalidade temporal e a correção por replay estão em `notas/rede.md`.

## 3. Inferência somente quando houver runner e modelo confirmados

O operador pode fornecer um arquivo JSON com o **vetor de argumentos** de um runner local já instalado. O primeiro item deve ser o caminho absoluto do executável. O coletor usa `subprocess.Popen(..., shell=False)`; não interpreta uma linha de shell. O seguinte é apenas um esquema, com caminhos que precisam ser substituídos por opções reais do runner:

```json
["/caminho/absoluto/runner", "argumento_confirmado_1", "argumento_confirmado_2"]
```

Depois de preparar `comando_runner.json`, execute:

```bash
python3 x9/coletor_x9.py --output x9_resultados/inferencia_001 --label X9_runner_identificado --duration 30 --interval 1 --hook-argv-json comando_runner.json --hook-cwd /diretorio/existente/do/runner
```

O runner deve funcionar **em primeiro plano, no grupo de processos criado pelo coletor**, usando modelos e dados locais. Não utilizar wrappers que se desacoplem, invoquem serviços, alterem hardware ou façam downloads. O hook é código escolhido pelo operador, não um ambiente de contenção de comandos arbitrários. Tokens e credenciais não devem estar nos argumentos, que são conservados no registro.

Ao terminar o intervalo, o coletor encerra apenas o grupo que ele criou: primeiro SIGTERM, depois SIGKILL se necessário. O limite adicional de saída do hook é 256 MiB, observado a cada amostra e novamente após o encerramento, inclusive quando o PID principal já terminou e descendentes ainda puderem escrever. Uma escrita entre amostras pode ultrapassá-lo. Os bytes já gravados são preservados. Exceder o orçamento produz `reason=hook_output_budget_exceeded` e saída **2**, não sucesso. Um runner interrompido aparecerá como interrompido: isso não equivale a benchmark concluído. O `stdout` e o `stderr` são arquivos binários integrais, sem filtragem.

SIGTERM e SIGHUP recebidos pelo coletor entram no mesmo caminho de encerramento por `finally`, finalizando somente o grupo próprio do hook e fechando seus arquivos. A interrupção é adiada durante criação/atribuição do processo, para não deixar um filho criado sem referência para limpeza. Sinais repetidos são registrados durante a limpeza, sem abortá-la; os handlers anteriores são restaurados ao sair. O resumo conserva os sinais e o código de saída: **143 para SIGTERM; 129 para SIGHUP**. O teste real deste pacote exerceu SIGTERM; SIGHUP compartilha a implementação, sem ensaio separado nesta rodada.

**SIGKILL, falha abrupta do processo/kernel ou perda de energia não executam esse handler e não oferecem garantia de limpeza do hook nem conclusão dos registros.** A supervisão de processos externos e a alimentação da X9 continuam fora do escopo deste coletor.

Nenhum throughput de tokens, qualidade de modelo, latência de primeira resposta ou atividade cognitiva será deduzido de utilização de GPU/CPU. Essas métricas exigem os eventos do runner e a identificação do modelo, prompts, limites de saída, aquecimento e conclusão. O teste `hook_smoke_local.json` deste pacote apenas imprimiu uma identificação e aguardou; **não é inferência** e contém um caminho próprio do executor local, sem utilidade como comando para a X9.

## Unidades, valores ausentes e interpretação

| Origem | Registro e interpretação |
|---|---|
| `/proc/stat` | Texto integral e percentual calculado entre amostras. Exclui duplicação das colunas guest. A primeira amostra tem percentual `null`. São contadores expostos por `/proc`, possivelmente com escopo de host em um contêiner. |
| `/proc/<pid>/stat` | CPU em segundos e memória em bytes para o PID do coletor e do hook. Não soma descendentes. Mantém o texto original. |
| `getrusage` | CPU em segundos; máximo RSS em KiB no Linux. A classe de filhos inclui ferramentas NVIDIA e hook aguardados, sem atribuição exclusiva à inferência. |
| `hwmon` e `thermal_zone` | Caminho, driver e rótulo quando disponíveis; milésimos de °C convertidos para °C. Não presume que todo sensor seja de CPU ou de núcleo. |
| `hwmon` potência/energia | µW para W; µJ para J. Conserva origem e texto bruto. Valores de domínios diferentes não são somados automaticamente. |
| `powercap/energy_uj` | Contador em J e diferença/tempo em W entre leituras crescentes. Diminuição de contador deixa potência `null`, pois reset e rollover não foram distinguidos. Não resolve múltiplas voltas entre amostras. |
| NVIDIA | Temperatura em °C; potência em W; utilização em %; memória em MiB; clock SM em MHz. `power.limit` é limite informado, não consumo. `power.draw` tem o escopo e a janela de medição do dispositivo/driver, sem equivaler à tomada ou ao sistema inteiro. |

**Zero permanece zero.** `N/A`, `[Not Supported]`, arquivo ausente ou leitura recusada produzem `null` e estado/erro explícito. Texto inválido e números não finitos não se tornam valores físicos. Um CSV com quantidade inesperada de colunas fica preservado e marcado. O sucesso da consulta NVIDIA deve ser avaliado junto aos valores; incompatibilidades de versão ou campos não suportados não autorizam fabricar métricas.

## Contrato de retorno

Retornar **cada pasta de execução completa**, sem selecionar apenas amostras favoráveis:

- `configuracao.json`, `inventario.json`, `amostras.jsonl`, `eventos.jsonl`, `resumo.json` e `manifesto_sha256.json`.
- Subdiretório `gpu/`, quando houver: XML inicial e stdout/stderr de cada consulta, incluindo falhas.
- `hook.stdout` e `hook.stderr`, quando houver hook, incluindo encerramentos por prazo ou erro.
- Pasta UDP completa, caso executada; manter transmissões, recepções, ACKs, configuração e resultados sem renomear campos.
- Nota do operador: identificação física da X9; sistema/driver; data e horário; alimentação; temperatura ambiente se medida; cargas concorrentes; quais sensores estavam disponíveis; comando exato; runner/modelo/quantização/contexto; se houve aquecimento prévio; conclusão ou interrupção; limites observados.

Sensores ausentes ou permissões recusadas também são resultado. Registrar o motivo e continuar a parte disponível, sem sudo, instalação de agentes ou alteração das condições do equipamento. Nenhuma autonomia da roupagem deve ser calculada a partir de telemetria parcial de um componente sem estabelecer o balanço de energia correspondente.

## Evidência local já disponível

`validacao_parser.json` contém verificações sobre `fixture_nvidia_stdout.csv`: dados **sintéticos** para zeros, unidades, valores indisponíveis, texto inválido, NaN/infinito e linha malformada. Não são leituras de GPU.

`validacao_local_01/` contém um ciclo real de coleta no executor desta conversa: 2 segundos solicitados, quatro amostras, nenhuma GPU/sensor exposto, hook de espera encerrado por SIGTERM no fim. `validacao_local_02/` contém o ciclo de 1 segundo daquela edição. Ambos são históricos anteriores à revisão dos handlers; o rótulo de edição final usado naquele momento é conservado no registro. `desenvolvimento/v1_sem_signal_handler.py` preserva exatamente a versão correspondente, inclusive o SHA-256 registrado na validação do parser. Os manifestos dessas execuções não foram reescritos para fingir que usavam a nova edição.

`validacao_sigterm_local_01/` registra o teste focal da edição corrigida. Foi enviado SIGTERM ao coletor aproximadamente 2 segundos depois do início, com hook próprio ativo. O coletor terminou com status **143**, o hook foi recolhido com status **−15**, sua entrada em `/proc` deixou de existir e seu grupo de processos estava ausente. A observação durou **2,016580 segundos**, sem limpeza forçada pelo teste. As **16 verificações** incluem integridade dos arquivos, restauração de handlers e fixtures pequenas para limite de saída e status; não foi necessário produzir 256 MiB. `validar_sigterm_local.py` conserva o procedimento finito e recusa sobrescrever a evidência existente.

Nenhum desses testes é ensaio da X9 ou inferência de IA. Os resultados da X9 só existirão depois de executados e retornados pelos operadores.

## Referências primárias das interfaces

- NVIDIA: [nvidia-smi](https://docs.nvidia.com/deploy/nvidia-smi/index.html).
- Linux: [hwmon sysfs](https://docs.kernel.org/hwmon/sysfs-interface.html), [powercap](https://docs.kernel.org/power/powercap/powercap.html) e [/proc](https://docs.kernel.org/filesystems/proc.html).
- Python: [subprocess](https://docs.python.org/3/library/subprocess.html).

O pacote não estabelece especificação de segurança física, acesso à rede externa ou qualificação de estabilidade mecânica.
