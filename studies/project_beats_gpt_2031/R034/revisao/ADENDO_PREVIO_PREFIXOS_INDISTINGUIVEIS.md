# Prefixos indistinguíveis — critério anterior ao run

Orientação da coordenação: uma mesma evidência durável pode ser compatível com histórias de efeitos diferentes. Este é um argumento de desenho, não uma nova medição.

**Prefixo termina em started:** uma queda pode ter ocorrido antes de Popen; também pode ter ocorrido depois de criar o filho, antes de persistir process_started. Sem outra evidência, a recuperação não distingue essas histórias. Deve conservar criação/efeito como desconhecidos e não retransmitir.

**Prefixo não contém request_written:** isso pode representar nenhuma escrita, escrita parcial ou escrita concluída antes de persistir a confirmação. Ausência do evento não prova zero bytes nem ausência de leitura/efeito pelo filho.

Probes de recuperação devem exigir a mesma conclusão conservadora para o mesmo prefixo: ausência de prova de efeito não é prova de ausência de efeito. Somente observações adicionais qualificadas podem reduzir essa incerteza.
