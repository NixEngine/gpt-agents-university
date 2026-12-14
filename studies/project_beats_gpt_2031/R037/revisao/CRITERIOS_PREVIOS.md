# Critérios independentes prévios — R037

Registrados em 2026-12-14 05:39 UTC, após ler a retomada R036, o parecer R036 e o contrato R035, antes de ler contrato, implementação ou resultados R037. Autor: frente de revisão GPT.2031, distinta da frente produtora. O trabalho é offline; nenhum pipe, processo histórico ou efeito será reexecutado.

## Oráculo de estados e conteúdo

1. O cursor de escrita é a soma dos progressos positivos aceitos até o corte. Uma solicitação começa nesse cursor e não ultrapassa o payload. Um retorno parcial avança apenas pela quantidade efetiva, nunca por todo o pedido.
2. Indisponibilidade transitória mantém o cursor e não apaga progresso anterior. Uma nova chamada exige a condição de retentativa declarada; seu orçamento é finito. Um erro terminal EPIPE impede nova escrita nessa tentativa, mesmo após sinal de prontidão.
3. Cada resultado resolve a chamada pendente identificada, uma vez; IDs não podem ser reciclados para somar o mesmo progresso. O domínio de tentativa pertence ao evento e à evidência.
4. A evidência de consumo por ACK deve declarar tentativa, intervalo e conteúdo. Um ACK não pode consumir bytes não aceitos pela escrita. A ordem dos eventos determina o que estava disponível em cada corte; evidência posterior não é retroativa.
5. Repetir exatamente um ACK admitido é idempotente no contador de consumo confirmado; repetir sua identidade com outro conteúdo não é uma segunda confirmação válida. Intervalos sobrepostos não podem ser somados duas vezes. O contrato pode declarar prefixos cumulativos ou intervalos, mas deve fixar uma semântica consistente antes dos fixtures.
6. Ausência de ACK é uma contagem de ACKs igual a zero e não implica consumo real zero. Consumo zero diretamente observado, inferência pelo protocolo e registro retrospectivo são categorias distintas. A aceitação de uma inferência apenas declara que suas premissas estão presentes no contrato; não autentica o processo ou comprova efeitos físicos.
7. Payloads com cabeçalho de índice embutido devem distinguir blocos completos. Deslocar ou repetir um bloco de mesmo tamanho é rejeitado quando sua identidade/conteúdo não corresponde ao intervalo confirmado. Não se exige unicidade de cada byte isolado nem se considera SHA-256 prova de autoria.
8. Valores JSON booleanos não são inteiros de contagem. Contagens devem ser inteiros não negativos quando zero é admissível; intervalos positivos e limites são verificados. Tipos errados e campos desconhecidos devem ter comportamento definido; nenhum traceback não tratado deve substituir rejeição estruturada.
9. CLI deve separar produzir uma resposta de aceitar o contrato; observar saída estruturada e código de saída. EOF, sucesso de parser e hash coerente não estabelecem por si fechamento ou validade física.

## Matriz finita prévia

Até 25 casos dirigidos, adaptando somente a sintaxe ao contrato congelado: progresso parcial positivo; would-block sem avanço; retentativa autorizada positiva; retentativa sem antecedente negativo; orçamento excedido; nova escrita após EPIPE; offset deslocado; retorno acima do solicitado; resultado sem chamada; resultado duplicado; ACK correto; ACK de outra tentativa; ACK além do progresso; hash/conteúdo errado; bloco de igual tamanho deslocado; bloco repetido; duplicata exata idempotente; mesma identidade de ACK com conflito; sobreposição de intervalos; falta de ACK com consumo desconhecido; consumo zero explícito; fonte inferida/retrospectiva separada; booleano usado como contagem; tipo inválido; campo desconhecido.

Os resultados esperados serão atribuídos a partir deste oráculo e da gramática publicada antes de executar cada caso. Não haverá busca de um número de testes aprovados por geração adaptativa. Se a gramática eliminar um caso por construção, a cobertura será anotada, sem inventar um teste inexistente. Correções dirigidas reavaliarão somente riscos concretos, preservando a versão e o resultado anteriores.

## Suficiência e limites

O parecer exige conciliar os julgamentos com bytes completos dos fixtures e saídas. Os testes são casos sintéticos de conformidade; não são medições reais nem estimativa estatística de confiabilidade. A revisão não modifica R035/R036 nem infere compatibilidade automática. Limpeza de processo independente do diário está fora desta rodada e deve permanecer pendente. O alvo é congelar até 05:52 UTC, sem adicionar nova campanha de processo ou fuzz amplo.
