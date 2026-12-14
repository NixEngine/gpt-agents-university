# R034 — critérios prévios para exceções de criação/escrita e recuperação

Fixados antes de ler contrato, código, fixtures ou run R034. Continuidade da limitação explícita de R033: criação do processo e escrita de stdin ainda não tinham recuperação por tentativa.

1. **Identidade antes de efeitos.** A execução tem identidade única, distinta de época de relógio e de nome de pasta. Tentativa é identificada dentro da execução; configuração/fonte e intenção são duráveis antes de Popen ou escrita. Repetição acidental não pode criar uma segunda ação silenciosa com a mesma identidade.
2. **Origem versus efeito.** Registrar operação tentada, exceção, origem real controlada ou injetada e o que foi efetivamente observado. Falha de criação comprovada não equivale a falha posterior de um filho já existente. Uma exceção lançada depois de algum efeito não demonstra ausência desse efeito.
3. **Bytes e incerteza.** Separar bytes solicitados, bytes aceitos por chamadas de escrita e recepção/leitura comprovada pelo filho. Retorno de write não é confirmação de consumo. BrokenPipe pode ocorrer após escrita parcial; não preencher contagem desconhecida com zero nem inferir que o filho recebeu tudo. Preservar payload completo, progresso comprovado e stderr/stdout disponíveis.
4. **Denominador completo.** Toda tentativa iniciada permanece no diário e na recontagem, incluindo criação falha, erro de escrita, saída vazia, cancelamento e tentativa sem fechamento. Recepção, validade do sinal e execução de efeito são eixos diferentes.
5. **Recuperação sem repetir efeitos ambíguos.** Ao recuperar um started incompleto ou fronteira de operação sem confirmação, preservar a incerteza. Não relançar filho, reenviar bytes nem reconstruir sucesso por ausência de erro. Uma nova tentativa, se futuramente escolhida, exige identidade nova e decisão explícita; não é consequência automática da leitura do diário.
6. **Original truncado intacto.** Preservar todos os bytes, hash e tamanho do arquivo original, inclusive sufixo truncado/inválido. Identificar prefixo verificável, ponto de parada e bytes não interpretados. Não completar JSON por suposição, fabricar sequência, inserir fechamento no passado ou apresentar descarte do sufixo como original íntegro.
7. **História da recuperação separada.** A inspeção/revisão atual tem recibo próprio e tempo de conhecimento atual. Não altera decisões antigas. Se houver novo diário, sua execução/época são distintas; não se subtraem carimbos de épocas incompatíveis. UUID ou run_id não calibra relógios nem autentica host.
8. **Recuperação conservadora diante de corrupções.** Diferenciar truncamento final de linha, envelope inválido, cadeia quebrada e arquivo vazio. Um prefixo válido não certifica eventos além do ponto de falha. Integridade relativa não prova autenticidade, completude externa ou ausência de efeitos no mundo.
9. **Estado físico desconhecido.** Resposta, erro, stdout, hash ou recuperação não tornam o arquivo simulado uma aquisição física atual. Manter física desconhecida, referência do registro arquivado e clocks/model_event_time separados.
10. **Qualificação dos controles.** Distinguir falha real provocada por um arranjo local (por exemplo, executável ausente ou pipe efetivamente fechado) de exceção injetada/mocking. Indicar se houve processo real, bytes enviados e qualquer efeito observável. Nenhum controle artificial estima taxa espontânea de falha.
11. **Poucos probes novos.** Verificar fronteiras necessárias: criação sem filho; falha após início/progresso de escrita; started sem confirmação de efeitos; truncamento com prefixo válido; corrupção de cadeia; isolamento de épocas/run IDs; recuperação não executa produtor. Recontar uma execução/coleção finita completa, sem repetir R032/R033.
12. **Falhas e versões preservadas.** Erros do produtor e do revisor, fontes e resultados anteriores permanecem identificados. Nenhuma alteração será feita pelo revisor nos originais R033 ou no código/dados do produtor. Encerrar após confronto suficiente e correções dirigidas, sem campanha adicional.

## Expectativas iniciais

- Popen que falha antes de criar filho: tentativa preservada e falha de criação explícita; PID/retorno de filho não são inventados.
- Escrita parcial seguida de BrokenPipe: bytes comprovadamente aceitos são preservados, restante e consumo do filho não são inferidos.
- Exceção injetada depois de efeito possível: origem injetada explícita e efeito indeterminado até evidência adicional.
- Started ou intenção sem desfecho: a recuperação informa incompletude; não transforma isso automaticamente em cancelamento, erro, sucesso ou retransmissão.
- Última linha truncada: prefixo verificado separado do sufixo bruto; arquivo original imutável.
- Novo recibo de recuperação: tempo de observação atual separado da época antiga, sem duração calculada entre ambas.
