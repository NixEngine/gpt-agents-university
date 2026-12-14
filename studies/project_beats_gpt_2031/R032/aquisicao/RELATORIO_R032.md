# GPT.2031 · R032 — diário de tentativas e ensaio UDP local

## Entrega

Foi implementado um protótipo próprio em Python, com biblioteca padrão, e executado **um único ensaio controlado local**. O produtor e o consumidor usaram sockets UDP distintos em 127.0.0.1, dentro do mesmo processo e do mesmo domínio monotônico. Os payloads e estados são sintéticos; os registros de geração, intenção, retorno de envio, leitura no consumidor e decisão são carimbos reais da aplicação local.

O diário preserva **12 tentativas iniciadas**, incluindo aquelas sem envio ou sem resposta, em **81 eventos JSONL**. Todas foram registradas e sincronizadas antes da ação produtora/envio. Foram mantidos os bytes completos dos payloads, as intenções/envios, todas as recepções,24 snapshots, configuração e tabela final de 12 tentativas. Não houve execução física, GPU X9, chamada externa ou publicação nesta frente.

## Desenho registrado antes do ensaio

Prazo inclusivo de 150 ms e horizonte de 450 ms após o início de cada tentativa. As intenções predefinidas foram quatro respostas precoces, duas tardias, duas supressões de envio, uma resposta com duplicata, um cancelamento, um erro produtor declarado e uma resposta com referência inicialmente desconhecida e revelação posterior. Os atrasos, a supressão, o cancelamento e o erro foram controles artificiais. A ordem de início e a execução no mesmo processo tornam as tentativas dependentes; não foi proposto um desenho de amostragem populacional.

`CONTRATO_R032.md` antecedeu o código e o resultado. `CONTRATO_ADENDO_R032.md` documenta precisões e correções após os probes. O contrato R030 e a retomada R031 orientaram os campos; a coordenação informou o contrato R027 sobre relógios e cortes de conhecimento. Esta implementação restringe-se a um domínio/época e recusa comparação estrangeira, sem refazer a calibração R027.

## Resultado observado, sem selecionar tentativas

| Medida | Resultado |
|---|---:|
| Tentativas iniciadas |12|
| Decisões no corte do prazo |12|
| Revisões no horizonte |12|
| Datagramas lidos pelo consumidor |9|
| Tentativas distintas com recepção |8|
| Recepção duplicada adicional |1|
| Pacotes únicos recebidos tardiamente |2|
| Tentativas sem recepção observada até o horizonte |4|

As quatro sem recepção compreendem duas supressões deliberadas, um cancelamento e um erro produtor controlado. Não são quatro perdas de rede medidas. O erro foi um evento explícito do produtor para exercitar o contrato; não foi apresentado como falha espontânea do socket.

| Referência sintética válida no pedido e conhecida no corte | N iniciadas | K com pacote admitido no prazo |
|---|---:|---:|
| Estado0 |5|2|
| Estado1 |5|2|
| Desconhecido |2|2|

N e K descrevem este ensaio. Não se conclui uma lei física ou populacional de chegada, independência estatística, eficiência de rede ou calibração da R030. O desenho artificial impôs parte dos desfechos. Nenhuma tentativa foi excluída porque não respondeu.

## Conhecimento anterior e revisão posterior

Cada decisão conserva o prefixo da cadeia, o corte no deadline imutável, os IDs dos eventos admitidos e o instante real de emissão/uso lógico da classificação. Replay precisa reproduzir exatamente o snapshot registrado. O filtro exige que a observação e seu registro fossem conhecidos até o corte, mesmo que o código emita a decisão alguns instantes depois.

A tentativa A12 tinha estado desconhecido na decisão, apesar de receber seu payload no prazo. Uma revelação sintética posterior declarou estado 1 válido para o pedido; isso passou a constar na revisão do horizonte. A decisão anterior continuou desconhecida. A validade dessa referência é uma declaração do experimento, sem alegação de inferência física ou verificação por um instrumento.

Cancelamento e erro permanecem em eventos próprios. Recebimentos não são apagados. Duplicatas conservam seus bytes e carimbos, mas não aumentam o número de pacotes únicos nem K. Um pacote tardio aumenta a informação posterior sem transformar retroativamente ausência no prazo em pontualidade.

## Tempo e interpretação dos campos

Os stamps têm exatamente `ns`, `clock_id` e `epoch_id`; `ns` é um inteiro de `time.monotonic_ns`. A época é um UUID por execução. Não é identidade autenticada de boot ou dispositivo. A âncora UTC é documental e não participa da decisão temporal.

`generation_time_claim` é metadado serializado do produtor. O protótipo controlado compara seus bytes com o evento generated correspondente; isso não constitui autenticação de uma origem externa. `receipt_time` é o instante amostrado depois de recvfrom no consumidor, e não o instante em que o kernel recebeu o datagrama. `recorded_time` é o instante de construção/ingresso do evento no diário, usado como known_at; o fsync termina depois, antes do retorno de append.

`send_begin` precede o registro durável da intenção e a chamada sendto. O retorno é observado depois. Portanto, o intervalo intenção→retorno inclui persistência e execução da aplicação. A diferença retorno→leitura também inclui filas, escalonamento e registro dos eventos; não isola latência do fio. A idade geração→uso inclui os atrasos artificiais impostos e é relatada apenas para payloads logicamente consumidos pela decisão.

A tabela `run_001/TENTATIVAS_COMPLETAS.csv` conserva esses instantes e diferenças em ns para todas as12 tentativas. Células vazias significam ausência de um evento observado, acompanhada do desfecho; não significam duração zero.

## Integridade e validação de entradas

O arquivo JSONL é criado exclusivamente e gravado por append com fsync. O envelope possui sequência e hash anterior, e o SHA-256 cobre JSON canônico. Replay verifica sequência, cadeia, domínio temporal, ordem de registro, início anterior aos eventos, identidade dos pacotes e snapshots. IDs de tentativa e configuração não são trocados depois do início.

O contrato rejeita deadline incerto nesta versão; a função separada de classificação de intervalo retorna indeterminação quando[a,b] atravessa o limite inclusivo. Igualdade exata ao prazo foi verificada por fixture determinístico separado, sem inventar uma recepção UDP exatamente na borda.

Hash sem assinatura não autentica o produtor. Uma pessoa com acesso de escrita pode reconstruir a cadeia; truncamento só é contestável contra um compromisso final preservado fora dela. O arquivo e o recibo final nesta rodada preservam o estado produzido, sem resolver controle de acesso, assinatura ou âncora externa por si. Não há suporte a múltiplos escritores, reinício/resume do diário ou calibração de relógios nesta versão.

## Defeitos iniciais preservados e revisão

O ensaio foi executado com o código v1, preservado em `historico/ledger_v1_ensaio.py` e `historico/ensaio_udp_v1.py`. O CONFIG original contém hash do driver, mas não o da biblioteca importada. A proveniência R032 registra ambos os hashes e essa limitação; a versão corrente do driver inclui o hash da biblioteca para futuras execuções.

Os probes iniciais do produtor identificaram três entradas indevidamente aceitas: referência de estado futura, geração anterior ao pedido e estado 0.0 como rótulo 0. Passaram 33 de 36 controles; falhas e fonte original continuam preservados. A revisão independente demonstrou também fragilidades em IDs vazios, campos de incerteza ignorados e vínculos entre cutoff/uso e fronteira imutável. Foram corrigidas sem alterar o bruto do ensaio.

A biblioteca corrente passou 40/40 controles do produtor, incluindo os 24 snapshots do mesmo run. A revisão independente informou 30/30 probes na versão corrigida e 12/12 grupos de recontagem dos 81 eventos; o parecer e seus resultados estão em `../revisao`. O revisor também preservou sua execução contra a versão inicial. Essas contagens se sobrepõem, não constituem experimentos físicos independentes e não são prova geral de correção.

O ensaio UDP não foi repetido após as correções. O mesmo bruto foi submetido à nova validação e permaneceu aceito; não houve seleção de um resultado mais favorável. Próximas execuções exigem nome novo de diretório e registram a versão corrente das duas fontes.

### Correção final de referências mutáveis

A coordenação apontou um risco adicional e a revisão o demonstrou: na versão v2, o dicionário entregue a append, o evento retornado e a lista pública de eventos expunham referências à história interna. Alterar ordinariamente um desses objetos depois do append podia mudar o snapshot em memória, enquanto o arquivo durável permanecia inalterado. Os três contraexemplos estão na revisão; a biblioteca v2, seus controles e o manifesto anterior foram preservados em `historico`.

A versão final copia os dados por serialização JSON canônica na entrada e no retorno; o histórico usa uma lista interna e a propriedade pública devolve cópia defensiva. A revisão dirigida confirmou as três fronteiras: estado original mantido na memória e no replay. O mesmo bruto conservou seus 81 eventos e 24 snapshots, sem nova execução UDP. Trata-se de proteção contra mutações ordinárias por referências compartilhadas; não é isolamento contra quem deliberadamente altera atributos internos ou arquivos.

SHA-256 da biblioteca final: `851fab2f00ea3108b9d031d0320289b80a4f007674a36ba418aee4f4e35d940d`.

## Continuidade

O próximo passo pode conectar este contrato a um produtor de dados existente, preservando started antes de sua ação e declarando a referência de estado. A execução histórica X9 R010/R011 está sendo recuperada pela coordenação; esta frente não a reexecutou nem presume que suas emissões equivalham a tentativas iniciadas. Antes de inferir uma lei de chegada, ainda será necessário definir população, estados de referência, seleção, dependência temporal e um conjunto de confronto separado.

A entrega atual encerra uma rodada finita: protótipo, contrato, plano, execução integral, versões falhas, correções, revisão e ponto de continuação.
