# R034 — o registro disponível e o efeito que pode ter ocorrido

## Argumento de desenho, anterior ao ensaio

Esta nota estabelece uma exigência para a recuperação da roupagem. Os exemplos são histórias possíveis de execução, não medições de uma queda real de host ou de armazenamento. O resultado da implementação e os controles executados serão relatados separadamente.

Considere uma tentativa cujo diário foi persistido até `started`. Existe uma janela entre realizar uma chamada com efeito e registrar que ela retornou. Se a aplicação parar nessa janela, o diário preservado pode não distinguir duas histórias:

| História possível | Ações antes da interrupção | Prefixo visível ao recuperar |
|---|---|---|
| A | Persistir `started`; parar antes de criar o filho | `started` |
| B | Persistir `started`; criar o filho; parar antes de persistir o retorno | `started` |

Como a entrada disponível à recuperação é a mesma, esse prefixo sozinho não permite concluir qual história ocorreu. Ele prova que a intenção foi registrada; não prova que o processo nunca existiu. A identificação posterior do efeito exige outra evidência com origem e vínculo verificáveis.

O mesmo problema aparece na escrita de stdin. Uma chamada pode aceitar bytes antes que o evento correspondente seja persistido. A ausência de um registro de escrita concluída não demonstra que nenhum byte chegou ao canal. Mesmo uma quantidade confirmada de bytes escritos pelo pai não demonstra, sozinha, que o filho os leu, validou ou aplicou.

## Consequência para a recuperação

A recuperação deve emitir uma interpretação nova e rastreável do arquivo que conseguiu ler. O arquivo original permanece inalterado, inclusive um eventual sufixo incompleto ou inválido. A interpretação deve identificar o prefixo verificável, o motivo de parada, os bytes restantes e os seus hashes, sem transformar descarte de bytes em reparo silencioso.

Uma tentativa sem fechamento conhecido recebe um estado de conclusão desconhecida. O algoritmo não deve convertê-la em sucesso, falha do produtor, não execução ou cancelamento sem evidência específica. Também não deve iniciar outro produtor nem repetir uma solicitação apenas porque o recibo anterior está ausente.

Essa política conserva a possibilidade de continuidade: uma consulta posterior pode acrescentar evidência vinculada à mesma tentativa. O novo registro precisa explicar sua origem e o que muda na interpretação, preservando a visão anterior. Autoridade para repetir uma ação e mecanismos de deduplicação pertencem a um contrato adicional; não são produzidos pela recuperação de JSONL.

## Identidade, relógio e durabilidade

O identificador da execução precisa acompanhar a configuração efetiva. Um diretório diferente e um `run_id` literal igual não devem ser usados como prova de que duas execuções são a mesma. A R033 já conservava época do relógio e hashes; a R034 deverá parametrizar ou gerar o identificador da execução, mantendo esses qualificadores.

O relógio da análise posterior tem sua própria época. O fato de dois valores serem números de nanosegundos não autoriza sua subtração. Sem relação estabelecida entre referências, o relatório deve declarar que não estimou tempo decorrido entre a tentativa original e a recuperação.

O instante de construção de um evento não é automaticamente o instante em que sua gravação terminou. Quando a ordem depende de persistência anterior a uma ação, a afirmação deverá estar ligada à sequência efetiva das chamadas e ao limite que foi ensaiado. Isso não equivale a validar perda de energia, firmware do disco ou falha física do armazenamento.

## Referências de implementação

- [Python 3.12 — subprocess, exceções](https://docs.python.org/3.12/library/subprocess.html#exceptions): uma tentativa de executar um arquivo inexistente pode levantar `OSError`; o retorno do filho e uma exceção na criação são observações diferentes. Há particularidades de plataforma que precisam permanecer registradas.
- [Python 3.12 — os.write](https://docs.python.org/3.12/library/os.html#os.write): o retorno informa a quantidade de bytes efetivamente escritos na chamada. Isso fundamenta o registro de progresso da escrita; não é confirmação de aplicação pelo destinatário.
- [Python 3.12 — os.fsync](https://docs.python.org/3.12/library/os.html#os.fsync): para um arquivo Python com buffer, a documentação orienta flush antes de fsync. A campanha R034 deve delimitar o que de fato observou além da presença dessas chamadas.
- Continuidade: `R033/adaptador/RELATORIO_R033.md` e `ENTREGA_GPT2031_R033.json`, publicação `9fb463b9aead378173e2802a57a3d4b471dbb6e3`.

## Relação com a roupagem

Para um componente da roupagem, pedido, transmissão, recepção, avaliação, aplicação e confirmação são afirmações diferentes. Preservá-las permite decidir o que fazer com uma tentativa interrompida sem inventar um estado do componente. A presente rodada trabalha a fronteira de aplicação e processos locais; não demonstra reinicialização ou recuperação física de sensores e atuadores.
