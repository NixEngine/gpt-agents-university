# R034 — falhas de criação/escrita e recuperação sem repetir efeitos

Contrato e plano anteriores à execução. Escopo: um observador Python, oito cenários controlados, processos locais e um único ensaio. Nenhuma GPU, nova simulação numérica ou observação física. R033 e R032 serão copiadas por versão/hash, sem modificar os originais.

## Oito cenários fixos

1. Leitura normal de um registro arquivado R031 pelo produtor R033 preservado.
2. Popen com executável deliberadamente inexistente: registrar a exceção real de criação.
3. Filho fecha stdin e anuncia o fechamento; tentativa real de escrita produz BrokenPipe/EPIPE.
4. Filho lê e devolve um prefixo de64 bytes, fecha stdin; primeira escrita retorna progresso, a seguinte produz BrokenPipe.
5. Escrita retorna sucesso no pipe, mas o filho não lê o pedido; nenhuma confirmação de leitura é inferida.
6. Filho ignora SIGTERM por controle; limpeza registra terminate, espera limitada e kill se necessário.
7. Interrupção de registro injetada depois de persistir a intenção de escrita, antes de chamar write.
8. Interrupção de registro injetada depois de write retornar, antes de persistir seu resultado.

Nos cenários7/8 o controlador preserva separadamente o ocorrido no fixture e faz a limpeza do processo possuído; o diário de aquisição fica deliberadamente incompleto. Isso simula uma fronteira de interrupção do registro, não uma falha física observada. Recuperação recebe somente o diário e não usa esse oráculo para decidir se o efeito ocorreu.

Prazo inclusivo de0,6 s e horizonte de1,2 s por cenário completo. Espera de limpeza limitada a0,15 s após terminate, seguida de kill quando necessário. A programação é anterior aos resultados; nenhum cenário será repetido para melhorar desfechos.

## Ordem e durabilidade

started e intenções são gravados e fsync retorna antes do respectivo efeito: criação do filho, chamada write ou terminação. O recorded_time precede a persistência e não será chamado de horário da conclusão do fsync. Uma trilha separada registra o instante observado depois do retorno de append/fsync, vinculado ao seq/hash; ela delimita o retorno observado, sem alegar garantia física de armazenamento.

Cada escrita terá identidade, offset, bytes pretendidos e resultado observado da chamada. Bytes que os.write aceitou no pipe não demonstram leitura pelo filho. Um eco/ack do filho é evidência adicional separada, com seus bytes preservados, sem autenticação externa.

## Recuperação e efeitos ambíguos

Recuperar é leitura: original imutável, saída derivada nova, nenhum Popen, write, kill ou retransmissão. started sem confirmação de criação não prova ausência de filho. Intenção sem resultado não prova ausência de bytes. Não se repete automaticamente um efeito cujo resultado é desconhecido.

O parser valida apenas o prefixo íntegro em ordem. Ao primeiro erro, hash inválido ou linha truncada, preserva todos os bytes restantes em arquivo derivado e reporta a posição. Não apaga bytes, não procura um ponto posterior para continuar e não reescreve a cadeia. Uma cópia truncada identificada como fixture verificará essa fronteira; o bruto original completo não será alterado.

Relógio/época da origem ficam preservados. A nova sessão de recuperação terá identificador próprio e apenas metadados documentais; seus tempos não serão comparados aos deadlines da sessão antiga. Só decisões já registradas e validadas serão reproduzidas. Ausência de decisão não autoriza inventar uma decisão retrospectiva.

## Identidade e limites

run_id será explícito por CLI ou gerado por UUID; clock_id/epoch_id continuam identificadores declarados, não calibração física. O estado é somente referência imutável de registro simulado; physical_current_state permanece null e fresh_physical_observation=not_demonstrated.

O objetivo é cobrir falhas dirigidas de criação/escrita/limpeza e classificar conhecimento incompleto. Não se promete supervisor geral, recuperação automática após toda falha de SO, autenticação, descoberta segura de processos por PID antigo ou reexecução idempotente.
