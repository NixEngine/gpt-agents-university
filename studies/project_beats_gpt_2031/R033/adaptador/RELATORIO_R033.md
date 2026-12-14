# GPT.2031 · R033 — pedir um registro novamente não renova o estado descrito

## Resultado da rodada

Um adaptador executável consultou registros completos já preservados da R031 em processos filhos Python independentes. Foram **12 pedidos predefinidos**, um único ensaio, **100 eventos brutos**, **12 decisões** e **12 revisões no horizonte**. Sete pedidos produziram registros válidos; seis foram conhecidos dentro do prazo inclusivo e um chegou depois. O consumidor admitiu três sinais de valor zero sem confundi-los com ausência. Todos os desfechos, bytes, retornos e controles permanecem registrados.

O trabalho acrescenta aquisição real de arquivos por uma aplicação local. Não acrescenta uma nova trajetória simulada, medição de dreno, GPU X9 ou observação física atual. Cada pacote novo transporta um registro histórico do modelo. Essa distinção está nos dados e no consumidor, não somente no texto: toda decisão conserva `physical_current_state=null`, `fresh_physical_observation=not_demonstrated` e ausência de estimativa de idade física.

## Desenho e compromisso anteriores ao resultado

O contrato e o plano foram lidos pela revisão independente antes da execução. `DESENHO.json` fixa os 12 pedidos sequenciais, prazo de **1 s** e horizonte de **2,5 s** desde cada request_time. `ORACULO_PRECOMPROMETIDO.json` identifica linha, hash, registro integral e referência de cada pedido antes de receber sinais do filho. O precommit de execução inclui dez fontes/artefatos, incluindo o vendor R032 e os controles dirigidos; seu SHA-256 é `dfb7d80fed0becfb6ff3e710995192b3599470068955bfc84966efeda406f95b`.

O observador persistiu cada started com fsync antes de criar o filho e antes de escrever seu stdin. O denominador, portanto, inclui tentativas sem payload válido e não depende da seleção de sucessos. O filho apenas lê o CSV existente, verifica seu hash completo e devolve a linha selecionada, o registro completo e o sinal. Não executa as equações de degelo/drenagem.

A execução original começou em **2026-12-14 03:21:17 UTC** e terminou em **03:21:47 UTC**, segundo as âncoras documentais do executor. O wrapper registrou aproximadamente **30,277 s**. Esses horários e essa duração são do ensaio computacional local; não datam a aquisição física de um estado. Houve somente esta execução, sem repetição para ajustar resultados.

## Todos os pedidos e seus desfechos

Os tempos abaixo são request→leitura userspace que completou stdout, em milissegundos, arredondados só para apresentação. Para stdout vazio, o tempo identifica fechamento observado, não recebimento de um registro válido.

| Pedido | Registro solicitado | Controle | Fechamento stdout | Resultado no prazo |
|---|---|---|---:|---|
| P01 | caso 32, k 14472 | leitura normal |141,357 ms| registro válido |
| P02 | caso 32, k 14931 | leitura normal |141,401 ms| registro válido; sinal zero |
| P03 | caso 32, k 14932 | leitura normal |85,734 ms| registro válido; sinal zero |
| P04 | caso 1749, k 24603 | leitura normal |134,080 ms| registro válido |
| P05 | caso 1749, k 24604 | atraso artificial de 1,5 s |1.638,999 ms| sem registro válido conhecido no prazo; válido na revisão |
| P06 | caso 1560, k 2694 | referência suprimida por política |80,088 ms| registro válido; referência declarada continua null |
| P07 | caso 1560, k 2695 | leitura normal |104,016 ms| registro válido; sinal zero |
| P08 | caso 32, k 14931 | stdout vazio controlado |30,627 ms| fechamento vazio |
| P09 | caso 32, k 14932 | cancelamento programado em 0,15 s |158,053 ms| cancelado; retorno −15 |
| P10 | caso 32, k 14932 | erro controlado do filho |27,097 ms| erro produtor; retorno 7 |
| P11 | caso 32, k 14932 | JSON malformado controlado |26,481 ms|25 bytes preservados, payload rejeitado |
| P12 | caso 32, k 14932 | silêncio controlado |2.518,448 ms| sem registro até o horizonte; terminação explícita depois do corte |

Foram preservados stdin, stdout e stderr integrais dos 12 filhos, inclusive arquivos vazios. Há oito stdout não vazios: sete registros válidos e uma saída malformada. P09 e P12 foram terminados por controles declarados; seus retornos−15 não são descritos como falhas espontâneas. P10 saiu com código 7 por instrução explícita do fixture. Esses desfechos não medem taxa natural de erro, perda ou cancelamento.

No pedido silencioso, o snapshot do horizonte veio antes da solicitação de terminação. O evento de terminação e o EOF observado posteriormente foram acrescentados sem reescrever a ausência até 2,5 s. O intervalo final de stdout vazio não deve ser contado como chegada tardia de um sinal válido.

## Referência do registro e sinal consultado

O rótulo 0/1 é o predicado `min_open_begin_geometry < 0.05` de uma linha específica e imutável. `scope=immutable_simulation_record` acompanha o rótulo. O sinal é `outlet_increment_kg`, uma massa por passo, não kg/s.

| Referência declarada do registro | N pedidos | K registros válidos conhecidos até o prazo |
|---|---:|---:|
|0, predicado falso |4|3|
|1, predicado verdadeiro |7|2|
|null, suprimido por controle |1|1|

Essas contagens descrevem o plano executado. Não são prior físico, lei populacional de chegada ou estimativa com amostras independentes. Os controles foram escolhidos deliberadamente. P06 fica null por política pré-comprometida, embora a linha e o predicado permitam calcular o rótulo; não se alega que esse dado esteja inacessível ou que null represente ignorância física medida.

O caso 32 torna a separação concreta. Em k14931, a abertura inicial é **0,05005123030942149** e o incremento de saída é **0 kg**. Em k14932, a abertura inicial é **0,049987260338088424** e o incremento também é **0 kg**. Ambos os pacotes chegaram pontualmente, com rótulos 0 e 1 distintos. Portanto, nesse par preservado, sinal zero não identifica sozinho qual lado do limiar geométrico o registro representa.

A geometria é amostrada no início do passo. O incremento de saída pertence à atualização do intervalo até seu fim. Em k14931, o intervalo é aproximadamente[746,55;746,60] s do modelo; em k14932,[746,60;746,65] s. Esses limites são tempo simulado e a serialização FP64 original, inclusive seus pequenos artefatos decimais, continua nos dados. Não se afirmou simultaneidade física entre geometria e incremento nem se subtraiu esse tempo do relógio do observador.

O oráculo separado do sinal impede que o consumidor preencha silenciosamente uma referência suprimida ou escolha o estado depois de ver o desfecho. Como oráculo e sinal derivam do mesmo registro numérico, isso verifica correspondência e contrato; não constitui validação física independente.

## Três tempos e um corte de conhecimento

1. **Tempo do registro/modelo:** k e limites de passo do CSV. Reconsultar a linha não atualiza esse evento.
2. **Criação alegada do pacote:** o filho amostra monotonic_ns e emite clock_id/epoch próprios no stdout. A alegação só se torna conhecida ao observar esse stdout. O observador não a promove a horário qualificado em seu próprio domínio.
3. **Recepção e uso do observador:** o pai amostra seu relógio após as leituras userspace e na emissão da decisão. O prazo inclusivo é aplicado somente nesse domínio. Não é medição de chegada ao kernel.

Além de receipt_time, a política exige recorded_time até o corte: um registro observado antes do prazo mas conhecido pelo ledger depois não pode entrar retroativamente. Decisões conservam prefixo e fronteira imutável. A revisão do horizonte pode mostrar um registro válido tardio, mas não muda o conjunto admitido no deadline.

Run ID, PID e UUID de época são identificadores declarados, não autenticação de relógios. Não existe calibração modelo→observador ou filho→observador nesta frente. Consequentemente, o código não calcula idade física ou atraso entre o carimbo alegado do filho e o relógio pai. O intervalo request→EOF inclui execução, leitura, filas, fechamento e escalonamento, e o próprio registro interfere nesse caminho. Não é uma medida isolada da rede.

## Código reutilizado e extensão nova

`vendor/r032_ledger.py` é cópia intacta da biblioteca final R032, conferida por SHA-256. O adaptador importa Clock, canonical, digest, compatible e classify_interval; herda inicialização, fechamento e propriedade defensiva de histórico de Ledger. Seu append constrói envelopes com a mesma cadeia hash e cópias defensivas, mas chama **validate_adapter**. O snapshot de aquisição é **snapshot_adapter**, novo.

Essa extensão é necessária: o received original da R032 exigia bytes iguais a um generated previamente conhecido. Um produtor independente de respostas novas não satisfaz esse schema. A R033 não fabricou um generated anterior que só teria sido conhecido no stdout. Sua recepção valida os bytes e o registro diretamente contra a identidade e o oráculo pré-comprometidos.

`validate_response` é reutilizada tanto pelo consumidor quanto pelo replay de received. Assim, uma flag `valid=true` não basta para admitir JSON malformado, sinal alterado ou linha diferente. O histórico público e os retornos são cópias; alterações ordinárias nos objetos do chamador não modificam a história interna.

## Verificação e limites restantes

Antes do run, **22/22 fixtures dirigidos** passaram: igualdade inclusiva, intervalo cruzando prazo, época estrangeira, zero/null, referência suprimida, recusa de sinal/validade forjados, fronteira de conhecimento, cutoff/uso e três fronteiras de aliasing. Esses fixtures são dados determinísticos separados do ensaio de processo.

Depois, **73/73 verificações próprias** recontaram todas as tentativas, ordem started→processo→pedido, bytes stdout/stderr/stdin, referências e invariantes físicos desconhecidos. Replay conferiu a cadeia e os 24 snapshots dos 100 eventos. A revisão independente confirmou **22/22 probes próprios** e **12/12 grupos de recontagem** do mesmo bruto, incluindo os 24 snapshots e todos os streams. Seus scripts, resultados e critérios prévios estão em `../revisao`; grupos que inspecionam o mesmo dado não são evidências físicas independentes.

O contrato foi discutido antes da execução; uma hipótese de validação declarada insuficiente em um rascunho foi resolvida antes do precommit pela rederivação da resposta a partir dos bytes. Não houve execução do produtor com aquele rascunho. O revisor preservou uma fixture própria inicialmente incompleta; não se apresenta essa falha de fixture como erro observado no run.

Esta versão não é um supervisor geral de processos. Exceções de Popen ou de escrita em stdin, falta de espaço e falhas do sistema fora do loop podem interromper o driver após started. O bruto parcial permaneceria, mas o código não promete completar automaticamente todos os snapshots nessas situações. Nenhuma dessas falhas foi observada neste run. O teste de erro incluído é retorno controlado do filho, que é uma fronteira diferente.

SHA-256 detecta alteração da representação preservada; sem assinatura ou compromisso externo não autentica origem e não impede reescrita completa da cadeia. Não há calibração física, proteção geral contra adversário com acesso aos arquivos ou comprovação de atualidade do estado arquivado.

## Continuação finita

A rodada encerra o adaptador com contrato, plano, oráculo, código, precommit, bruto completo, verificações e comando de reprodução em diretório novo. Uma próxima integração poderá substituir o leitor de arquivo por outro produtor autorizado, mas terá de declarar a aquisição original do estado, as relações entre relógios e a referência temporal; um pacote recentemente entregue não fornece essas propriedades sozinho.
