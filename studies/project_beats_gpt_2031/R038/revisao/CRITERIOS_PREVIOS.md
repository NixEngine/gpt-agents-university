# Critérios prévios — revisão independente R038

Registrados antes da leitura do contrato, implementação ou resultados novos da R038, após leitura integral da retomada, contrato, adendo e parecer R037 e da retomada/parecer R036.

## Mudança a confrontar

A permissão de retentativa deve ser rejeitada quando faltar qualquer um dos dois orçamentos: chamadas gerais ou retentativas. Uma permissão aceita exige chamada ainda disponível naquele corte, sem prometer espaço no canal, progresso, conclusão, origem autêntica ou efeito físico. O contrato R037 anterior deve permanecer preservado; o contraexemplo de permissão pendente sem orçamento de chamada deve distinguir as versões sob seus respectivos schemas.

## Matriz semântica prévia

A suíte própria será finita (até 16 documentos R038, mais até quatro julgamentos dos mesmos documentos semanticamente compatíveis sob o schema R037 de referência). Os formatos concretos serão fixados depois de ler o contrato, antes de ler o novo código ou resultados.

1. ACK novo após bloqueio e ambos os orçamentos livres: permissão aceita; uma chamada posterior ainda sujeita a suas regras.
2. Orçamento de chamadas esgotado, retentativa disponível: rejeição na permissão. Controle R037 aceita a permissão no mesmo prefixo.
3. Orçamento de retentativas esgotado, chamada disponível: rejeição na permissão.
4. Ambos esgotados: rejeição sem mutação do estado. A prioridade da razão textual deve ser declarada antes da execução ou reportada sem escolher motivo a posteriori.
5. Permissão pendente com ambos disponíveis e nenhuma chamada seguinte: prefixo válido, não transmissão concluída.
6. Após chamada autorizada consumir a última capacidade de chamada, outra escrita não é permitida.
7. ACK novo em identidade mas sem cobertura nova não serve como fundamento de retentativa.
8. Duplicata de ACK anterior ao bloqueio não renova a evidência para autorizar nova tentativa.
9. Permissão e escrita após terminal EPIPE são rejeitadas, sem apagar prefixo aceito.
10. ACK tardio de bytes aceitos antes do EPIPE permanece admitido.
11. Escrita após bloqueio sem permissão é rejeitada.
12. Booleanos nos campos de orçamento não são inteiros válidos.
13. Schema R037 sem adaptação explícita não é automaticamente R038.
14. Inferência condicionada e confronto retrospectivo ficam em canais próprios; ausência de ACK não é consumo físico zero e evidência posterior não reescreve cortes anteriores.

Os cases concretos usarão payload próprio de blocos posicionais, gerado sem importar código do produtor. Aceitação/rejeição, cursor, chamadas, retentativas, cobertura e snapshots serão confrontados com valores predefinidos. Todas as entradas, stdout, stderr vazios ou não e códigos de saída permanecerão preservados.

## Se houver captura real do produtor

Não repetirei a campanha, não executarei comandos recuperados e não importarei o simulador/produtor para extrair seus resultados. Recontarei os arquivos completos da única execução: payload/offset/bytes aceitos, retornos parciais, exceções EAGAIN/EPIPE sem conversão em zero, leituras e ACKs pertinentes, PIDs e recolhimento. A condição de reader/drain deve estar registrada, não inferida só do nome de cenário. Blocos completos devem ser distinguíveis.

A limpeza sob falha de diário requer ligação entre falha injetada registrada por canal independente, caminho de finally e resultado de terminação/recolhimento. Uma intenção de limpeza ou uma anotação anterior não demonstra o recolhimento. Um ensaio com falha controlada do logger não prova durabilidade geral nem sobrevivência a falha do host. Registros faltantes após a falha ficam explicitamente ausentes; não serão preenchidos por imaginação.

Se não houver captura real pronta dentro da rodada, o parecer só abrange o contrato e registra a captura como pendente. Uma transcrição sintética do efeito não será chamada execução física.

## Independência e suficiência

Critérios anteriores ao código; expectativas concretas anteriores à execução; nenhum resultado é usado para ajustar a expectativa. Sem execução X9, GPU, sensores, rede externa ou adaptação ao RAG. Relatar separadamente testes dirigidos, grupos de recontagem, inferências estáticas e medições locais. Após resolver riscos concretos e registrar limites, congelar sem ampliar testes por contagem.
