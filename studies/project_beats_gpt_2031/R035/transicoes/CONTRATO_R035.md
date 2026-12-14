# Perfil R035 — transições locais de históricos R034

Este contrato antecede os fixtures. O trabalho é somente validação/replay de bytes existentes e transformações declaradas. Não executa produtor, campanha de processos, modelo numérico, transmissão ou limpeza de PID. A cadeia R034/R033/R032 será vendorizada intacta e os84 eventos originais R034 serão o controle positivo.

## Estados e transições do perfil

Por tentativa, a sequência começa em started. Há uma única spawn_intent, seguida de no máximo um resultado: process_started OU spawn_failed. Falha e sucesso de criação são mutuamente exclusivos. Nenhum resultado de criação é inferido apenas por falta de evento.

Após process_started, novas intenções de escrita só podem ocorrer enquanto não há saída do processo registrada, limpeza iniciada, falha de escrita anterior ou outra escrita pendente. Cada intenção tem ID único e offset igual ao progresso de chamadas confirmado. Um resultado write_progress ou write_failed resolve exatamente uma intenção, uma vez. Um write_progress registra bytes aceitos pela chamada e não leitura pelo filho.

Process_exited pode ser registrado uma única vez. Observar saída do processo NÃO fecha os pipes: stdout_chunk, stderr_chunk e received podem aparecer depois desse evento, antes da finalização. Received fecha somente stdout no perfil legado; chunks stdout posteriores são rejeitados. Não existe marcador de EOF de stderr no esquema R034, portanto não se prova drenagem completa de stderr apenas pelo ledger.

A limpeza admite terminate e, se necessário, kill, sem repetir métodos. Cleanup_result resolve o conjunto de intenções de limpeza uma vez e deve concordar com o retorno process_exited quando ambos existirem. Um cleanup_result pode anteceder a observação process_exited, conforme o histórico positivo R034. Não há limpeza automática executada por este validador.

Decision e horizon continuam cortes imutáveis de conhecimento, com as regras temporais herdadas. Horizon não é fechamento nem proíbe dados/limpeza posteriores.

## Finalização local

Attempt_finalized exige decision e horizon anteriores, nenhuma escrita pendente e resultado de criação determinado. Com spawn_failed, não pode haver process_started ou eventos próprios de um processo obtido. Com process_started, exige process_exited, received (incluindo stdout vazio) e resultado de limpeza se houve intenções de limpeza.

Attempt_finalized pode aparecer uma única vez. Depois dele, nenhum evento adicional da mesma tentativa pertence a este perfil. Outros IDs podem prosseguir. Dados posteriores rejeitados permanecem no arquivo/tail; não são apagados nem declarados fisicamente impossíveis. Um futuro caminho explícito de retificação está fora deste perfil.

Isso é fechamento LOCAL de um histórico declarado. Não é fechamento global da campanha, autenticação, atualidade física, prova de completude de todos os registros, garantia de durabilidade física ou autorização para realizar/repetir efeitos. A aceitação do bruto de84 eventos permite seis tentativas finalizadas e duas incompletas; prefixos válidos incompletos devem ser aceitos como tais.

## Matriz finita previamente escolhida

Até12 mutações: finalização após somente started; duplicação de finalização; nova escrita após finalização; finalização sem horizon; sucesso de criação após falha; falha após sucesso; intenção de criação duplicada; saída de processo duplicada; nova escrita após saída; finalização com escrita pendente; resultado de limpeza duplicado; configuração com data=[] e hash coerente.

Positivos: bruto R034 completo; prefixo config+started; prefixo com escrita pendente; e observações de stdout/received depois de process_exited, antes de finalização. Os fixtures serão identificados como transformações, com bytes completos e cadeia refeita quando necessário. Refazer hash não autentica o evento fabricado.

Cada fixture será julgado primeiro pelo validador antigo, preservando accepted/rejected/erro não tratado e stdout/stderr. O novo validador deve rejeitar os negativos com erro estruturado e aceitar os positivos/prefixos. Nenhum contador de fixtures equivale a novas medições físicas.

## Parser e recuperação

Entradas JSON de tipo errado devem produzir rejeição estruturada, sem escape acidental de AttributeError. Replay aceita somente linhas completas com sequência/hash e domínio preservados. Ao primeiro erro, entrega posição, prefixo verificado e todos os bytes restantes, sem corrigir ou procurar trecho posterior. Não compara relógios entre sessões nem transforma EOF limpo em prova de fechamento global.

Este é um perfil explícito R034-compatible, não uma afirmação de que todo protocolo diferente seja inválido. Limites não exercitados e transições fora da gramática ficam declarados para rodada posterior; não haverá fuzz amplo ou nova campanha.
