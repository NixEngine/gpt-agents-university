# R021 — revisão independente inicial do protótipo de idade

## Resultado

Os oráculos de fila, conservação de serviço e idade foram confirmados no protótipo: **20 de 24 verificações independentes passaram**. Quatro verificações falharam, correspondendo a **três problemas concretos** na admissão/tipagem e na ligação entre seleção e uso. Esses achados foram comunicados ao implementador. Este relatório registra o estado inicial, sem reclassificar falhas como sucesso após eventual correção.

Snapshot revisado: `message_age_review_snapshot.py`, SHA-256 `5ff4a12176d2ef6f104fae6598193ee6f9e70bd0b6941b0e9321d12fd8e7cae4`. O código novo foi importado para chamar suas funções no probe; seu procedimento principal de geração de resultados não foi executado por este revisor. O código histórico R25 continuou sem execução.

## Resultados matemáticos confirmados

- Aquisição em 5 ms: conclusão 7,07117 ms, espera 2 ms e idade 2,07117 ms.
- Aquisição em 6,6 ms: conclusão 8,20989 ms, idade 1,60989 ms, vencida.
- Aquisição em 6,7 ms: conclusão 8,28106 ms, idade 1,58106 ms, fresca no limite adotado.
- Workload em 7 ms, incluindo a chegada simultânea: 1,49457 ms de serviço, abaixo do prazo de 1,602 ms.
- Serviço iniciado em 4,95 ms: segmentos [4,95;5) e [7;7,05) ms; 0,10 ms de serviço ativo conservado e 2,10 ms de idade final.
- AoI de recepção em 7,071169 ms: 2,171169 ms. Em 7,071170 ms, após a entrega, 2,071170 ms.

Passaram também os casos de igualdade exata com o prazo, vencimento 1 ns depois, intervalo de relógio cruzando o prazo, interseção causal que preserva o intervalo original, recebimento de duplicata fora de ordem, conservação da primeira recepção, expiração posterior à seleção e heartbeat sem renovação do dado.

## Defeitos e lacuna de integração

### D1 — premissa causal aceita por truthiness

`temporal_gate(..., causal_arrival="false")` retorna qualificação temporal verdadeira no caso nominal. O texto não vazio é verdadeiro em Python. Uma premissa de tipo booleano precisa de verificação estrita, além de verificar seu valor. A correção deve impedir que valores textuais ou números ativem uma hipótese causal.

### D2 — admissão de sequência booleana altera a amostra válida

`EvidenceStore.receive` não valida o schema antes de usar a chave. Como `True == 1` em Python, uma observação com `seq=True` e payload diferente colide com a amostra válida `seq=1` e a coloca em quarentena. A porta temporal rejeita sequência booleana, mas isso ocorre tarde demais para impedir a mutação do armazenamento. A entrada inválida deve ser rejeitada antes de consultar ou modificar registros/quarentena. São duas verificações falhas sobre o mesmo defeito.

### D3 — observação já selecionada não vê quarentena posterior

Depois de selecionar uma observação, o armazenamento recebe um conteúdo conflitante com a mesma identidade e a coloca em quarentena. Novas seleções a excluem corretamente. Entretanto, chamar apenas `temporal_gate` sobre o objeto já selecionado ainda o qualifica, pois o objeto é um snapshot e a função não consulta o estado do armazenamento.

Isso não é um erro na aritmética da idade: é uma lacuna da composição proposta entre seleção e uso. Um recibo de uso que pretenda cobrir a admissibilidade deve conferir novamente a identidade/assinatura do registro atual, a quarentena e a idade. O probe marcou essa lacuna contra o requisito de integração; não atribui autoridade de atuação à porta temporal isolada.

## Limites que continuam explícitos

A curva publicada consultada apresentou pico amostrado de 2,170000 ms, enquanto o limite esquerdo analítico é 2,171170 ms. Os resultados pontuais da função estão corretos. Uma grade de 10 µs com valores após eventos não representa exatamente os dois lados das descontinuidades. É possível acrescentar pontos antes/depois ou nomear a saída como curva amostrada, mantendo o oráculo do pico separado.

A versão revisada recebe intervalos de aquisição como dados de entrada e não representa validade até uma data de um mapeamento de relógio. Sua qualificação é condicional à verdade desses limites. Uma integração com relógios reais deve fornecer/revalidar essa garantia; o protótipo não demonstra sincronização, deriva ou detecção de reinício físico.

O servidor FCFS é abstrato. As 17 mensagens vencidas são resultado do cenário determinístico, sem modelagem de protocolo CAN FD, validação física ou acionamento de atuadores.

## Proveniência da execução dos probes

A primeira tentativa do probe parou com `KeyError` porque o campo da curva havia sido renomeado pelo implementador entre a leitura inicial e a captura do snapshot. O adaptador do probe foi corrigido para o nome presente no snapshot, que permaneceu idêntico. Essa tentativa consta em `PROBE_EXECUCOES.json`; não foi contada como execução bem-sucedida do conjunto.

A segunda tentativa completou as 24 verificações e preservou os quatro resultados falhos em `RESULTADOS_PROBES_INICIAIS.json`. O script `probes_independentes.py` permite reproduzir a revisão do snapshot. Nenhum arquivo do implementador foi editado por este revisor e não houve escrita remota.
