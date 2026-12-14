# R035 — critérios prévios da revisão independente

Escopo fixado antes da leitura do contrato e do código novo: validar uma máquina de estados do diário de ciclo de vida, recuperar prefixos admissíveis e preservar contraexemplos. A campanha R034 é fonte arquivada imutável. Executar um validador ou recuperar um arquivo não executa os efeitos descritos naquele diário.

## Condições de aceitação e falsificação

1. **Ordem lógica explícita.** Cada tentativa começa uma única vez, antes dos eventos que lhe pertencem. Operações de criação e escrita exigem a intenção correspondente e têm identidade própria. Resultados não podem ser atribuídos a outra tentativa ou operação. Qualquer exceção documentada ao fluxo deve ser justificada no contrato, não inferida de um resultado favorável.
2. **Finalização.** A finalização exige os antecedentes declarados no contrato; uma finalização prematura, uma segunda finalização e eventos da mesma tentativa após sua finalização devem ser rejeitados. O encerramento de uma tentativa não fabrica encerramento da campanha. Não se deve impedir que outra tentativa legítima prossiga no mesmo diário.
3. **Criação.** Uma falha registrada de criação não equivale a processo obtido. Um resultado de sucesso e um resultado de erro para a mesma intenção são incompatíveis. Operações que exigem um processo obtido não podem ser validadas somente porque havia intenção de criá-lo. A ausência do registro de sucesso continua compatível com um efeito ocorrido antes da persistência.
4. **Prefixos incompletos.** Intenções sem resultado, tentativas sem decisão/finalização e EOF após um evento íntegro podem ser prefixos admissíveis. Validade do prefixo não autoriza afirmar ausência do efeito, completar resultados, atribuir certeza de leitura ou retransmitir. Inícios confirmados são limite inferior; ausência de fechamento não prova total definitivo.
5. **Identidade e integridade.** Sequência, cadeia de hashes, identidade da execução, tentativa/operação e domínios/épocas do relógio devem ser conferidos no nível declarado. Hash válido não torna válida uma transição lógica, nem demonstra autenticidade. Em contraprovas lógicas, a cadeia deve ser recalculada para não confundir rejeição de hash com rejeição semântica.
6. **Tempo.** Ordem de registro e transições válidas não demonstram tempo físico nem ocorrência do efeito. Carimbos e conhecimento do observador permanecem separados dos fatos não observados. Relógios/épocas incompatíveis não podem ser subtraídos ou silenciosamente identificados. Estado físico continua desconhecido.
7. **Recuperação fechada para erros.** JSON inválido, estruturas de tipo errado ou erros de campos devem terminar a inspeção no primeiro registro não validável, mantendo fonte, prefixo e sufixo disponíveis. Um erro bem formatado como JSON não pode escapar por exceção não tratada nem permitir aceitar eventos posteriores. A revisão verificará fronteiras representativas, sem prometer cobertura universal de entradas hostis.
8. **Compatibilidade positiva.** Os 84 eventos reais da R034 e seus prefixos incompletos devem continuar válidos dentro do contrato. A rejeição de uma contraprova deve decorrer da regra nova que ela viola; o resultado de sucesso do validador não é execução do diário.
9. **Evidência finita e histórica.** Preservar os contraexemplos aceitos pela R034, as versões anteriores e eventuais falhas do produtor e da própria revisão. Não repetir processos/simulação nem expandir a campanha. Reportar limites do contrato e do conjunto de transições coberto.

## Matriz mínima prevista

| Família | Controle positivo | Contraprova dirigida |
|---|---|---|
| Ciclo da tentativa | R034 integral e prefixos sem finalização | início duplicado/ausente, finalização prematura/duplicada e evento posterior |
| Criação do filho | resultado coerente com a intenção | erro e sucesso da mesma criação; escrita sem processo obtido |
| Operação de escrita | intenção pendente; progresso coerente | resultado órfão ou repetido |
| Integridade/identidade | cadeia e execução originais | cadeia válida com identidade/época incompatível |
| Recuperação | prefixo íntegro e sufixo preservado | JSON de tipo errado/estrutura errada; não avançar além da primeira falha |

A matriz poderá ser reduzida para evitar duplicações de cobertura; qualquer alteração necessária ficará registrada. O oráculo lógico será independente das saídas do produtor. Os casos sintéticos serão identificados como tal.
