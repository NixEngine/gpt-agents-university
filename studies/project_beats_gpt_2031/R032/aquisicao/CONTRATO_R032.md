# R032 — contrato v1 do protótipo de diário de aquisição

Escopo finito: um processo Python, produtor e consumidor distintos por sockets UDP em127.0.0.1, um relógio monotônico local qualificado e uma época de execução. Payloads e estados são sintéticos. As medições reais são instantes da aplicação local; nenhum sensor físico, GPU X9 ou transporte externo participa.

## Identidade, história e integridade

O arquivo JSONL é criado exclusivamente, recebe somente append e fsync por evento. Cada envelope contém seq crescente, kind, attempt_id, recorded_time (ns, clock_id, epoch_id), data, hash anterior e SHA-256 de sua representação JSON canônica. Alteração detectável é integridade interna; sem assinatura ou âncora externa, um atacante pode reescrever a cadeia inteira. Não há alegação de autenticidade, proteção contra truncamento sem hash final externo ou suporte a múltiplos escritores.

A configuração declara sua versão e hash do programa. `started` é gravado e sincronizado ANTES de qualquer ação produtora ou envio para a tentativa. IDs são únicos; configuração, request_time, deadline inclusivo e horizonte são imutáveis. O denominador vem de started, incluindo nenhum envio, cancelamento e erro. Estado desconhecido usa null e motivo.

## Eventos

- `config`: configuração e limites, primeiro evento.
- `started`: request_time, deadline, horizon, configuration_id e referência sintética com valor0/1/null, origem/confiança, reference_time e validade fechada.
- `generated`: bytes do payload em base64, hash, packet_id, generation_time; produz dados sintéticos.
- `send_intent`: instante imediatamente anterior à chamada sendto, sincronizado antes da ação; vincula pacote.
- `sent`: retorno de sendto, instante e quantidade de bytes. O envio físico ocorreu entre intenção e retorno; esses limites não são carimbos do kernel.
- `received`: bytes brutos, hash, packet_id, receipt_time observado após recvfrom no consumidor. O intervalo medido até essa leitura inclui filas e escalonamento; não é latência isolada do fio.
- `cancelled`, `producer_error`, `send_suppressed`: desfechos ou controles explícitos. Não apagam recebimentos anteriores ou posteriores.
- `decision`: snapshot imutável da informação admitida até o prazo, prefix_seq, cutoff_time e used_time real da decisão. Registra ação tomada pelo consumidor.
- `review_state`: acrescenta referência posterior com validade declarada; nunca modifica started ou decision.
- `horizon`: revisão final com ausências censuradas até o horizonte e recebimentos tardios/duplicados preservados.

Todos os tempos usados para subtração devem compartilhar clock_id e epoch_id. Relógio ou época distintos produzem indeterminação/rejeição explícita; não há calibração cruzada implementada. UTC serve só como ancoragem documental, não para decidir prazo.

## Replay e prazo

Replay valida hashes, sequência, tempos locais ordenados, início anterior aos eventos da tentativa e referências aos pacotes. A biblioteca gera um snapshot somente do prefixo indicado e de eventos cujo recorded_time e instante de observação não excedem cutoff. Deadline é inclusivo: recebimento escalar t<=D está no prazo. Para intervalo[a,b], b<=D implica no prazo, a>D tardio, atravessar D implica indeterminado. Sem clock/época compatíveis, permanece indeterminado.

A decisão executada depois de D aplica a política declarada de admitir somente observações até D; o instante real de uso fica registrado separadamente. Revisões posteriores e recepções tardias não entram retroativamente. Estado de referência só é admitido se conhecido naquele prefixo/cutoff e se sua validade inclui o request_time; não se usa automaticamente estado final como estado inicial.

## Ensaio predefinido

12 tentativas, prazo150ms após início, horizonte450ms. Intenções de atraso são controles artificiais, não observações: quatro respostas planejadas precoces, duas tardias, duas supressões de envio, uma resposta com duplicata, um cancelamento, um erro produtor declarado e uma resposta com estado inicialmente desconhecido/revisão posterior. Cinco estados0, cinco estados1 e dois desconhecidos no início. O resultado será contado pelos carimbos observados; atrasos reais podem diferir do plano. Todos os eventos e snapshots serão preservados.

Controles específicos antes da conclusão: igualdade/intervalo de prazo e incompatibilidade de clocks, adulteração de cadeia, IDs duplicados/evento anterior ao início, replay dos snapshots congelados, bytes/duplicatas, contagem integral de iniciadas e referências desconhecidas. Os controles determinísticos de borda são fixtures separados; não serão apresentados como observações do UDP.

Não serão estimados parâmetros populacionais da lei R030. Frações observadas descrevem somente este ensaio controlado, com dependência temporal e políticas artificiais conhecidas.
