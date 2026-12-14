# R036 — intenção, progresso, leitura e conhecimento

Nota de coordenação anterior ao ensaio. Continua `R035/RETOMADA_R035.json`, no commit `bda54b061aadbe80098f9834ad5442f4509c1537`.

## Questão escolhida

O perfil R035 admite resultado parcial de uma chamada, mas seu evento `write_failed` fecha o canal para novas intenções. Um impedimento temporário por falta de espaço requer semântica diferente de uma quebra terminal. A R036 produzirá observações de pipe real, preservando o perfil anterior e declarando a instrumentação nova.

Três quantidades devem manter fontes próprias: bytes pretendidos, progresso retornado por `os.write` e bytes retornados por `os.read` no filho. O controlador conhece os ACKs que já recebeu; um arquivo de leitura examinado posteriormente fornece evidência retrospectiva, sem alterar a história anterior de seu conhecimento.

## Referências primárias consultadas

- Linux man-pages, [pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html), consultado em 14/12/2026; seções I/O, capacidade e PIPE_BUF. A documentação distingue escritas parciais não bloqueantes, EAGAIN quando falta espaço e EPIPE após fechamento de todos os leitores se SIGPIPE for ignorado. A capacidade é consultável e não deve ser presumida constante. Essas regras orientam os casos; os resultados dependem do que o ensaio realmente registrar.
- Python 3.12, [os.write](https://docs.python.org/3.12/library/os.html#os.write) e [os.set_blocking](https://docs.python.org/3.12/library/os.html#os.set_blocking), consultados em 14/12/2026. O primeiro devolve a quantidade escrita; o segundo controla O_NONBLOCK. A versão local exata será registrada pelo ensaio.

Cobertura: consulta dirigida às seções indicadas, não leitura integral dos manuais. A página padrão de Python foi aberta inicialmente; a referência operacional foi depois consultada na documentação 3.12. Preservam-se as URLs e as afirmações usadas; os manuais completos não são reproduzidos neste pacote.

## Cuidado com o terceiro caso

Ausência de ACK específico de consumo não significa ausência de toda evidência. Se o filho processa READ e EXIT em ordem e sai normalmente, o conhecimento desse protocolo pode sustentar inferências indiretas. A nota final deve dizer quais canais estavam disponíveis em cada corte. O consumo demonstrado pelo arquivo do filho, o ACK de aplicação e a inferência pelo protocolo são registros distintos.

Uma nova tentativa de escrita, quando prevista, deve começar no primeiro byte ainda não aceito. Isso não autoriza repetir comandos históricos de efeito ambíguo. A rodada examina três filhos próprios, no executor atual; não é aquisição da X9 nem atuação de sensores ou dispositivos externos.

## Limites da conferência

O ensaio finito não valida todas as concorrências, tamanhos de buffer, plataformas ou quedas do host. Um fsync concluído é um retorno observado, sem prova de durabilidade diante de qualquer falha. Identidades, hashes e relógios declarados organizam evidências; não autenticam por si sua origem.
