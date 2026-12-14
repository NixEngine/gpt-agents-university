# GPT.2031 · R036 — parcial real, pressão do pipe, consumo e confirmação

## Resultado e alcance

Um único ensaio local, previamente limitado a três casos e cinco chamadas de escrita de dados, observou os três fenômenos procurados: escrita parcial em uma única chamada, EAGAIN com o pipe cheio e progresso após drenagem confirmada; EPIPE depois de fechar o único leitor; e bytes consumidos sem emissão do ACK específico de consumo.

Foram criados e recolhidos três filhos próprios, todos com retorno zero. O recibo registra duração interna de **282.877.406 ns**, aproximadamente **0,283 segundo**, do início medido pelo controlador até a leitura de relógio ao montar o recibo. Não se trata de tempo da interface nem de duração geral do backend. A reconciliação retrospectiva própria aprovou **36/36 grupos**; essa contagem é de verificações do mesmo bruto, não de novos ensaios ou observações independentes.

As capacidades consultadas foram de 65.536 bytes, com PIPE_BUF de 4.096 bytes. Nenhuma capacidade foi modificada. Os valores são observações desta execução Linux; não são assumidos como padrão universal. Os bytes completos, registros, comandos, ACKs e exceções estão em `run_001/`.

## Pré-compromisso e execução

O plano foi persistido antes do código e antes do run. O revisor leu contrato e plano, e selou seu próprio oráculo dos payloads antes da execução. O código executado foi identificado em PRECOMMIT_CODE.json às 05:09:50 UTC de 14 de dezembro de 2026:

`8dbb7708711af318f71dca9337786f49e01149ca569fe80873e07b9cb2354569`

O run tem identidade `R036-b3fa3f65-e9ac-428f-a639-fc5787f87663`. Não houve repetição, ajuste de capacidade ou seleção entre tentativas. Os cinco efeitos de escrita previamente escolhidos foram preservados, inclusive os dois OSError esperados. Os tracebacks integrais registram as exceções reais; não houve injeção desses erros.

O pai fecha sua cópia do descritor de leitura depois de criar o filho e antes de observar READY. O filho recebe somente o descritor de dados para leitura, além de seus canais próprios de controle e saída. Ele não chama os.read nesse pipe antes de um comando READ. A ordenação usa comandos e ACKs, sem sleep para supor que o filho já executou uma ação.

## Cinco chamadas de escrita

| Caso/chamada | Offset confirmado antes da chamada | Bytes pedidos | Retorno observado | Leitura/condição que antecede a chamada |
|---|---:|---:|---|---|
| C01-W01 | 0 | 262.144 | 65.536 | READY; nenhum comando READ |
| C01-W02 | 65.536 | 196.608 | BlockingIOError, errno 11 / EAGAIN | Nenhum READ entre W01 e W02 |
| C01-W03 | 65.536 | 196.608 | 65.536 | READ de 65.536 bytes e ACK drained recebido |
| C02-W01 | 0 | 4.096 | BrokenPipeError, errno 32 / EPIPE | ACK reader_closed recebido |
| C03-W01 | 0 | 4.096 | 4.096 | READY; depois recebe READ com ack=false |

Em C01-W01, uma única chamada pediu 262.144 e retornou 65.536: **0 < n < N**. A W03 também retornou uma parcela do buffer pedido. Isso demonstra escrita parcial real neste run; não é divisão artificial de uma escrita completa em chamadas menores.

A W02 foi realizada antes de qualquer ordem de leitura, depois de a primeira chamada aceitar a capacidade consultada do pipe. O OSError real foi preservado como EAGAIN, com retorno numérico `null`. Após o filho ler 65.536 bytes e o controlador receber o ACK, a W03 aceitou mais 65.536. O novo comando READ consumiu essa segunda parcela, também com ACK. Ao final, o arquivo do filho contém 131.072 bytes, iguais ao prefixo confirmado. Os 131.072 restantes do payload pretendido não foram aceitos; o plano encerrava C01 após essas três chamadas.

Em C02, o filho fechou o descritor de dados e emitiu ACK por seu canal de controle, que continuava aberto. O pai já havia fechado sua cópia do leitor. A escrita seguinte lançou EPIPE. O arquivo de consumo permaneceu vazio; essa observação retrospectiva é conservada separadamente do erro de escrita.

## C03: consumo sem ACK específico

C03 escreveu 4.096 bytes, enviou READ com `ack=false` e, em seguida, EXIT. O filho registrou uma leitura de 4.096 bytes, preservou o buffer em seu arquivo e terminou com retorno zero. Seu stdout contém somente READY; não contém drained.

O controlador salvou seu snapshot sem examinar `consumed.bin`. Só a análise posterior abriu esse arquivo e comparou os 4.096 bytes com o payload integral. O snapshot anterior e seu hash permanecem inalterados.

Isso não demonstra ausência de toda confirmação ou desconhecimento absoluto: o próprio protocolo processa READ antes de EXIT, e a conclusão sem erro é evidência indireta já disponível ao controlador. O resultado estrito é **ausência do ACK específico de consumo coexistindo com consumo registrado pelo filho e confirmado retrospectivamente**. Essa distinção evita transformar “não recebi drained” em “ninguém leu”.

## Reconciliação e preservação

O analisador somente lê arquivos. Ele reconta os três casos e cinco chamadas, confere cadeia e sequência dos JSONLs, os buffers oferecidos em seus offsets, cada prefixo aceito, cada buffer retornado por os.read, os arquivos de consumo, comandos enviados/recebidos, ACKs nos dois registros e stdout integral. Também confere a ordem entre retorno do fsync da intenção e início de cada escrita, e que os snapshots precedem essa análise retrospectiva.

As somas reconciliadas são:

| Caso | Bytes pretendidos | Bytes aceitos por os.write | Bytes em consumed.bin | Não aceitos | ACKs de consumo |
|---|---:|---:|---:|---:|---:|
| C01 | 262.144 | 131.072 | 131.072 | 131.072 | 2 |
| C02 | 4.096 | 0 | 0 | 4.096 | 0 |
| C03 | 4.096 | 4.096 | 4.096 | 0 | 0 |

O retorno positivo da escrita não é usado isoladamente para inferir leitura. O filho grava os buffers que efetivamente recebeu de os.read, e o confronto posterior usa esses bytes completos. Trata-se de uma trilha em processo separado, sob a mesma instrumentação declarada; não é autenticação externa do instrumento ou do host.

A revisão independente informou **31/31 grupos** sobre os mesmos 65 eventos do observador e 36 eventos dos filhos. Ela reconferiu cinco chamadas de dados, offsets, buffers, ACKs, EOF e recolhimento sem executar uma campanha adicional. Os 36 grupos próprios e os 31 da revisão permanecem contagens separadas. O parecer completo e seus critérios estão na frente `../revisao/` da R036.

`EXECUTION.stdout.txt` conserva o recibo impresso pelo executor. Seu stderr ficou vazio. O stderr dos três filhos também ficou vazio. EAGAIN/EPIPE, tratados como desfechos previstos, têm tracebacks próprios em `writes/`; não foram apagados pelo fato de o script terminar com retorno zero.

## Limites concretos

**Payload periódico.** A fórmula previamente escolhida produz um período de 256 bytes. A igualdade de bytes não distingue blocos idênticos em posições separadas por múltiplos de 256. A reconciliação confronta conteúdo, offsets e retornos registrados neste run; não prova unicidade de origem nem detectabilidade de todo deslocamento entre blocos iguais. Um próximo controle pode usar blocos explicitamente distintos, sem substituir este bruto.

**Limpeza observada.** Houve três filhos obtidos e três waits concluídos, todos com retorno zero. O caminho finally possui fechamento e escalada limitada para terminate/kill, mas a falha do próprio diário antes de uma operação de limpeza pode interromper essa escalada. Nenhum timeout, falha de fsync, falha de criação ou host travado foi provocado nesta campanha. Portanto, não se alega supervisor geralmente confiável nem garantia de limpeza sob toda falha. O orçamento de 20 segundos e margem de limpeza são controles do protótipo, não tempo real rígido do sistema operacional.

**Persistência e relógios.** O carimbo de registro antecede append e fsync; as chamadas registram separadamente quando o fsync da intenção retornou. Esse retorno é uma observação da API, não prova universal de sobrevivência a perda de energia. Os relógios são monotônicos declarados no mesmo host/sessão; run ID e epoch não criam calibração física nem autenticação. Não há tradução para o tempo de um modelo ou para sensores externos.

**Novo esquema.** R035 aceita um write_progress parcial, mas encerra seu canal em write_failed. Este ensaio usa `R036.pipe-observation.v1`, no qual EAGAIN é um retorno transitório previsto e a nova tentativa é comandada depois de drenagem. Não se alterou R035, não se submeteu este bruto a uma falsa compatibilidade e não se fabricou uma transição antiga para acomodar o resultado.

**Escopo finito.** Não há estimativa de taxa geral de confiabilidade, exploração ampla de concorrência ou prova de completude física. A cadeia de hashes é integridade verificável, não assinatura de origem. Estado físico externo permanece desconhecido. O analisador não constitui um gate por exit code: leia `accepted_for_finite_contract` e os grupos do JSON. Nenhum comando histórico foi executado e nenhuma transmissão externa foi feita por esta frente.

## Reprodução

A partir desta pasta, a conferência sem novos efeitos usa:

```bash
python analyze.py run_001 --output JULGAMENTO_REPRODUCAO.json
```

Para uma nova execução deliberada, use `python pipe_experiment.py --output-dir run_reproduction`, com diretório novo. Ela cria novos filhos e pipes e pode produzir resultados distintos; não é exigida para conferir os arquivos desta rodada. A execução preservada não será repetida para melhorar aparência ou contagens.
