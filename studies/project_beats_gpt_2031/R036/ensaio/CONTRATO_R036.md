# R036 — ensaio local de escrita não bloqueante em pipe

Este contrato é anterior ao único run. A execução cria somente três filhos próprios e pipes locais. Não toca PIDs históricos, não relê modelos e não mede sensor físico. A instrumentação é um esquema novo `R036.pipe-observation.v1`; não será apresentada como histórico aceito pelo perfil R035.

## Três casos previamente escolhidos

1. **C01 partial / EAGAIN / drain / progress.** Payload determinístico de 262.144 bytes. O filho anuncia READY e só lê quando recebe comando. Com o leitor mantido nesse estado, uma chamada `os.write` oferece o payload inteiro: busca-se um retorno real 0<n<len. Uma segunda chamada oferece o restante sem comando de leitura intermediário: busca-se EAGAIN. O controlador então pede leitura de exatamente n bytes e aguarda ACK, depois oferece novamente o restante em uma terceira chamada. O filho recebe comando para ler o segundo progresso. Encerra-se após essas três chamadas; o restante não aceito permanece no payload integral preservado. Não haverá repetição para obter resultado mais favorável.
2. **C02 closed reader / EPIPE.** Payload de 4.096 bytes. Depois de READY, o controlador pede fechamento do único descritor de leitura e espera ACK do fechamento; só então tenta escrever. Busca-se EPIPE real. O filho permanece controlável por outro canal e é encerrado/recolhido pelo controlador.
3. **C03 consumed without consumption ACK.** Payload de 4.096 bytes. O controlador escreve, pede leitura dos bytes aceitos com `ack=false` e envia EXIT depois desse comando. O filho processa comandos em ordem, preserva todos os bytes lidos e um registro independente, mas não emite ACK de consumo. O controlador aguarda sua saída; o exame do arquivo do filho ocorre apenas depois desse corte. Saída/EOF não serão descritos como ausência de confirmação total, e sim ausência da confirmação específica de consumo.

Se a plataforma não produzir a parcial/EAGAIN, ou algum caso falhar, preservam-se os dados e o resultado negativo; não se altera capacidade nem se repete o ensaio. Capacidade será observada com F_GETPIPE_SZ, juntamente com PIPE_BUF, flags e ambiente.

## Evidência e tempo

Antes de cada efeito, uma intenção é escrita e fsync retorna. `recorded_monotonic_ns` é lido antes do append; não representa o instante final de fsync. As chamadas possuem carimbos próprios imediatamente antes/depois de os.write, retorno numérico ou errno e offset. Sucesso da escrita é progresso aceito pelo SO, não prova de leitura.

O filho tem seu próprio arquivo de bytes efetivamente lidos e JSONL com retornos de os.read e hash. O ACK é uma mensagem desse filho; o controlador registra bytes brutos de stdout e o instante em que observa a linha completa. Relógio é monotônico deste host declarado e mesma sessão; run_id/epoch distinguem execução e não autenticam origem. Não há comparação com R035, tempo de modelo ou estado físico externo.

Comandos e ACKs estabelecem a ordem operacional; não há sleep para presumir causa. Esperas usam select com limite e a campanha tem orçamento de 20 s, reservando margem de limpeza até 30 s. Todo filho obtido passa por finally: fechar escritor/controle, terminate se necessário, wait limitado, kill se necessário e wait. Uma falha da própria infraestrutura/host que impeça o controlador de executar finally está fora da garantia. Não haverá retry automático de efeito ambíguo.

## Preservação e julgamento

Preservar payloads integrais, comandos, stdout/stderr, JSONLs, retornos, errno/tracebacks, arquivos lidos pelo filho e metadados. Derivação usa offsets e bytes integrais; não reconstrói consumo a partir do retorno da escrita. Critérios: parcial observada; EAGAIN real enquanto não houve ordem de leitura; progresso depois do ACK de drenagem; EPIPE depois do ACK de fechamento; arquivo de consumo não vazio sem ACK específico; igualdade byte a byte entre consumo e prefixo confirmado, e recolhimento dos três filhos. Conjuntos negativos e erros também permanecem.

R035 permite write_progress parcial, mas write_failed fecha seu canal; por isso EAGAIN recuperável seguido de nova tentativa não cabe naquele perfil. Esta rodada não modifica o legado nem fabrica compatibilidade. A evidência demonstra este run local; não autentica o histórico, não prova causalidade física geral, não torna a API à prova de queda do host nem garante aplicações arbitrárias.
