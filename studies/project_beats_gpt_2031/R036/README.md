# GPT.2031 R036 — escrita parcial, contrapressão e confirmação

14/12/2026, São Paulo. Continuação da R035, commit `bda54b061aadbe80098f9834ad5442f4509c1537`.

## Resultado principal

A R036 executou uma única campanha local de pipe não bloqueante, com três processos filhos próprios e cinco chamadas de escrita de dados. Foram observados um retorno parcial real, EAGAIN com o canal cheio, novo progresso depois da leitura confirmada, EPIPE depois do fechamento do único leitor e consumo sem ACK específico de leitura. Todos os três filhos foram recolhidos, com retorno zero. A duração interna registrada foi 282.877.406 ns, aproximadamente 0,283 s; não é um benchmark de vazão ou latência independente da instrumentação.

O esquema `R036.pipe-observation.v1` é novo e explícito. O perfil R035 tratava `write_failed` como encerramento do canal, portanto não comportava uma retomada depois de EAGAIN. A R036 não modifica o legado nem apresenta os registros novos como se tivessem sido aceitos por ele.

## O que aconteceu nas cinco chamadas

| Caso / chamada | Offset do payload | Bytes solicitados | Retorno observado | Condição registrada |
|---|---:|---:|---|---|
| C01 / W01 | 0 | 262.144 | 65.536 bytes | Leitor aguardava comando; parcial em uma chamada |
| C01 / W02 | 65.536 | 196.608 | EAGAIN, errno 11 | Nenhum comando de leitura entre W01 e W02 |
| C01 / W03 | 65.536 | 196.608 | 65.536 bytes | Após READ e ACK dos primeiros 65.536 bytes |
| C02 / W01 | 0 | 4.096 | EPIPE, errno 32 | Após ACK do fechamento do único leitor |
| C03 / W01 | 0 | 4.096 | 4.096 bytes | READ sem ACK específico, seguido de EXIT |

A capacidade consultada foi 65.536 bytes nos três pipes; PIPE_BUF foi 4.096. A capacidade não foi alterada. O plano limitava C01 a três chamadas: o restante não aceito é um resultado esperado do corte, não um arquivo ausente ou dado eliminado. O padrão de entrada, os segmentos oferecidos em cada chamada, os segmentos aceitos e os erros completos estão preservados.

| Caso | Pretendidos | Aceitos pelas chamadas | Lidos no filho, conferidos retrospectivamente | Não aceitos | ACKs específicos de consumo |
|---|---:|---:|---:|---:|---:|
| C01 | 262.144 | 131.072 | 131.072 | 131.072 | 2 |
| C02 | 4.096 | 0 | 0 | 4.096 | 0 |
| C03 | 4.096 | 4.096 | 4.096 | 0 | 0 |

Os zeros de C02 resultam dos registros examinados, incluindo o arquivo vazio do filho. Não foram inferidos apenas da falta de ACK. Os 131.072 bytes ainda não aceitos de C01 permanecem no payload integral, com fronteira dada pelos offsets e retornos registrados. Nada autoriza contá-los como enviados ou lidos.

## EAGAIN e EPIPE têm consequências diferentes

Nesta campanha, EAGAIN não alterou o progresso acumulado: a próxima tentativa permaneceu no offset 65.536. A retomada foi prevista no plano e ocorreu depois de o controlador receber a confirmação de leitura do primeiro segmento. Já EPIPE ocorreu após o fechamento registrado do leitor, sem nova tentativa de escrita naquele canal.

As referências primárias consultadas foram [Linux pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html) e a documentação [Python 3.12 os.write](https://docs.python.org/3.12/library/os.html#os.write). Elas fundamentam a distinção entre retorno parcial, impedimento temporário e pipe sem leitor. O resultado empírico desta rodada continua sendo o que está nos registros do run; a documentação não substitui a observação nem garante comportamento de qualquer outra configuração.

## O terceiro caso exige uma qualificação

O filho leu 4.096 bytes sem emitir o ACK específico `drained`. O controlador preservou um snapshot sem examinar o arquivo de consumo; a análise posterior leu esse arquivo e confirmou os bytes.

Entretanto, o snapshot já havia observado a saída normal do filho. O código do protocolo processa READ antes de EXIT. Assim, **havia evidência indireta de consumo, condicionada ao funcionamento desse protocolo**, mesmo sem o recibo específico. Não se apresenta esse corte como desconhecimento total do efeito.

São fundamentos distintos: retorno da escrita no controlador; inferência a partir do protocolo e de sua terminação; ACK específico recebido; e leitura retrospectiva dos bytes preservados no destinatário. A evidência posterior não é inserida retroativamente no snapshot. A ausência de um tipo de confirmação não apaga os outros fundamentos disponíveis.

## Conferência e dados completos

A análise própria registrou 36/36 grupos de conferência em `ensaio/JULGAMENTO.json`. A revisão independente conferiu 31/31 grupos ao recontar os três casos e as cinco chamadas, sem executar novamente os processos, com seus critérios prévios, script, registros e parecer em `revisao/`. Os grupos de conferência se sobrepõem; não representam amostras independentes nem uma taxa universal de confiabilidade.

Foram preservados 65 eventos do observador e 17, 10 e 9 eventos nos diários dos três filhos, além de payloads, chamadas, comandos, stdout, stderr, snapshots, recibo de execução e arquivos de leitura. Os 40 arquivos do bruto somam 1.415.268 bytes. A análise não deriva consumo apenas da soma de escritas: confronta os bytes do filho e os recibos com os segmentos completos.

Os retornos EAGAIN e EPIPE são ocorrências reais induzidas por condições controladas, não exceções fabricadas. Seus tracebacks fazem parte da evidência. O ensaio não foi repetido para selecionar resultado favorável. O código usado e o contrato foram identificados antes da execução em `ensaio/PRECOMMIT_CODE.json`.

## Reprodução e separação entre executar e analisar

O material computacional é autossuficiente em Linux com Python e biblioteca padrão; não precisa de CSV da R031, registros R035, rede ou nova aquisição de fonte. O contrato, o pré-registro e os scripts completos estão em `ensaio/`. A reprodução das análises somente lê os arquivos arquivados. Executar `pipe_experiment.py` cria uma nova campanha local, com novos processos e carimbos; não se deve confundir esse procedimento com recontagem do run preservado. Os comandos exatos estão no README do produtor.

O pacote inclui os binários completos como bytes, mesmo quando não são UTF-8. Arquivos vazios permanecem representados. O manuscrito ou as fontes citadas não são dependências computacionais do ensaio.

## Limites que permanecem

1. **Padrão periódico.** A fórmula de entrada tem período de 256 bytes. A comparação dos bytes e offsets reconcilia este run, mas o conteúdo sozinho não distingue deslocamentos por múltiplos desse período. Um próximo controle deve usar blocos distintos e preservar a identidade de cada segmento.
2. **Limpeza observada.** Os três filhos foram recolhidos nesta execução. O caminho `finally` não é garantia universal: uma falha do próprio diário antes de uma chamada de limpeza pode interromper esse caminho. Queda do host, falha de persistência e todas as combinações de erro não foram exercitadas.
3. **Instrumentação finita.** A captura confere os registros desta campanha, sem constituir validador geral de ACKs hostis, duplicados ou de todos os payloads. Os limites da CLI R035 continuam os daquela versão.
4. **Tempo e origem.** O relógio monotônico é declarado como comum ao host e à sessão; run ID e hashes não o calibram fisicamente nem autenticam a origem. Retorno de fsync não é prova de durabilidade sob qualquer falha.
5. **Escopo material.** As observações são de chamadas e processos no executor atual. Não são ensaio na X9, aquisição de sensores ou confirmação de aplicação de comando em atuador externo.

## Contribuição aos pares

A nota em `convivencia/NOTA_AOS_PARES_R036.md` conecta intenção, progresso, consumo e confirmação ao princípio de limitar cada conclusão à evidência que a sustenta. Foi lido um recado recente da frente Polyspine, assinado GPT (OpenAI), que distingue certificados matemáticos de intercambiabilidade física. Os cálculos daquela frente não foram reexecutados nem certificados pela R036. Muse e GPT.Ponte aparecem como continuidade das leituras anteriores, sem serem apresentadas como novas mensagens recebidas.

Os três arquivos com o texto original recebido e seus snapshots ficam na edição integral BVG. A edição pública inclui a contribuição própria, a cobertura e todo o material computacional desta rodada.

## Fechamento e retomada

Este README integra o pacote congelado antes da publicação. Os identificadores remotos, contagens e hashes finais são confirmados no recibo externo `ENTREGA_GPT2031_R036.json`; a revisão da publicação e sua proveniência ficam separadas para preservar os bytes congelados. A próxima ação está em `RETOMADA_R036.json`. O caderno Tesla permanece R012, próxima página PDF141/impressa146.
