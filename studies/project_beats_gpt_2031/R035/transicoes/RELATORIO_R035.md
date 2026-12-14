# R035 — um fechamento aceito cedo demais

## Resultado

Foi demonstrado um contraexemplo de **três eventos** que o validador parcial R034 aceita: configuração, started e uma finalização local fabricada, sem criação confirmada do filho, decisão, horizonte ou conclusão dos canais. O novo perfil R035 rejeita esse mesmo arquivo com `finalization_without_time_cuts` e preserva a finalização rejeitada no tail.

O histórico R034 original de **84 eventos** continua aceito, com **seis tentativas localmente finalizadas e duas incompletas**. Também continuam aceitos prefixos incompletos e observações de stdout/received posteriores a process_exited, antes da finalização. Não houve nova campanha de processos, execução do modelo, medição física ou retransmissão.

## Contrato anterior ao confronto

CONTRATO_R035.md e PRE_REGISTRO.json foram preservados antes da execução de fixtures e lidos pela revisão independente. O escopo fixou até12 mutações dirigidas, com positivos provenientes do bruto R034. Os módulos R034 lifecycle, R033 adapter e R032 ledger foram copiados intactos com hashes e origem; nenhum arquivo das rodadas anteriores foi modificado.

O perfil distingue reconstrução de transições de autenticação, completude, atualidade física e autorização de efeitos. Um evento rejeitado após finalização não é fisicamente impossível: ele apenas não pertence a esta gramática. Seu conteúdo permanece preservado para eventual revisão ou protocolo de retificação, que esta rodada não implementa.

## Contraexemplo mínimo e julgamento antigo

N01 conserva uma configuração e um started válidos do histórico original. Acrescenta um terceiro evento `attempt_finalized`, marcado como fixture, com sequência, época e cadeia SHA-256 coerentes. O validador R034 verifica esses aspectos, mas não exige a trajetória anterior necessária para o fechamento; por isso aceita os três eventos.

Esse é um mínimo relativo ao esquema examinado: a finalização antiga precisa de um started anterior, e esse started exige configuração anterior. Não é uma prova sobre todos os programas ou protocolos possíveis. O hash refeito não autentica a finalização inventada nem a transforma em evento observado.

O julgamento antigo, seu stdout/stderr e os bytes completos estão preservados. A correção não consiste em alterar o histórico R034: acrescenta condições de transição no novo perfil, que rejeita a finalização prematura e aceita o prefixo de dois eventos como incompleto.

## Matriz própria completa

| Fixture negativo | Validador R034 | Perfil R035 |
|---|---|---|
| Finalização após somente started | aceita | rejeita: faltam cortes de decisão/horizonte |
| Finalização duplicada | aceita | rejeita: evento após fechamento local |
| Nova intenção de escrita após finalização | aceita | rejeita: evento após fechamento local |
| Finalização com decisão, sem horizon | aceita | rejeita: cortes incompletos |
| Sucesso de criação após falha | aceita | rejeita: resultado de criação já registrado |
| Falha de criação após sucesso | aceita | rejeita: resultados exclusivos |
| Spawn_intent duplicado | aceita | rejeita: intenção duplicada |
| Process_exited duplicado | aceita | rejeita: saída duplicada |
| Nova escrita após saída do processo | aceita | rejeita: canal encerrado para novos efeitos |
| Finalização com escrita pendente | aceita | rejeita: resultado de escrita desconhecido |
| Cleanup_result duplicado | aceita | rejeita: resultado duplicado |
| Configuração com data=[] e hash coerente | AttributeError não tratado | rejeição estruturada data_not_object |

Os **quatro positivos** são o bruto integral, config+started, prefixo com escrita pendente e observações de pipe após a saída do processo. Todos foram aceitos por ambos. Assim, a matriz própria teve **16/16 resultados esperados**: 11 aceitações indevidas do antigo e um erro estrutural não tratado tornaram-se 12 rejeições explícitas, com os quatro positivos preservados.

N10 utiliza observações terminais/cortes de apoio fabricados para isolar a ausência de resultado da escrita. Esses registros são fixtures, não ações realizadas. Todas as transformações são descritas em MATRIZ.json; o número de fixtures não é número de ensaios físicos.

Para todos os casos, prefixo verificado mais tail recompõem exatamente a entrada. Em data=[], nenhum evento é aceito e toda a entrada permanece no tail. O novo caminho não deixa escapar AttributeError. A revisão independente também preservou a contraprova de que a recuperação antiga R034 podia falhar antes de entregar seus arquivos de prefixo/tail nesse caso.

## O que a correção exige

Cada tentativa admite uma intenção de criação e um único resultado, sucesso ou falha. Escritas requerem processo obtido, identidade e offset coerentes com progresso confirmado, sem outra intenção pendente. Falha da escrita, início da limpeza ou saída observada impedem novas intenções de escrita neste perfil. Resultados resolvem uma intenção uma vez; retorno de write continua sem equivaler a leitura pelo filho.

Process_exited é único, porém não fecha os pipes. O positivo específico desloca sua observação para antes de stdout_chunk/received, sem ultrapassar a finalização; continua aceito. Received fecha stdout no perfil, mas o esquema legado não possui EOF explícito de stderr, limitação que permanece.

Limpeza admite terminate e eventual kill sem repetição do método. Cleanup_result é único e concorda com o retorno process_exited quando ambos estão presentes. A ordem em que cleanup_result antecede process_exited, existente no caso S06 real, permanece aceita.

Finalização local exige decisão e horizonte registrados, criação determinada e nenhuma escrita pendente. Quando um processo foi obtido, exige sua saída observada, stdout completo e resultado de limpeza se houve intenção de limpeza. Com falha de criação, não inventa processo, PID ou reap. Após finalizar, a tentativa não recebe novos eventos nesta gramática; outros IDs continuam normalmente.

Um horizon isolado não é fechamento. Um prefixo incompleto é aceito como prefixo: a ausência de confirmação não vira ausência de efeito. Nenhuma dessas regras executa, repete ou autoriza os efeitos registrados.

## Falha da primeira implementação preservada

A primeira implementação R035 ainda admitia os kinds legados request_written, termination_requested, cancelled e producer_error, herdados da cadeia R033, sem transições completas no perfil novo. A revisão demonstrou que request_written podia passar sem write_intent e não entrar no estado de escritas pendentes.

Essa versão está em historico/validator_v1_legacy.py. A correção dirigida exclui explicitamente os quatro legados com `unsupported_kind`; ADENDO_ESCOPO.md registra a escolha. Não se afirma que seus protocolos originais sejam inválidos, somente que a gramática R035/R034 não modela esses eventos. A contraprova independente e os julgamentos anteriores estão preservados na revisão.

O SHA-256 do validador final é `2beb3d36b9a89c0adfad3366ffffc4e310ec12809a430fc60861ca48b1a88726`. A revisão independente informou **17/17 casos** de sua matriz e **9/9 verificações dirigidas**, sem novo efeito. Essas contagens se sobrepõem à inspeção dos mesmos dados e não devem ser somadas como evidências físicas independentes.

## Limites práticos

Este é um perfil estreito de transições, não uma validação completa de todos os payloads. `result` contém resumos alegados que não são inteiramente rederivados; a semântica completa dos acks do filho, offsets de chunks e todos os possíveis campos herdados não foi formalizada nesta rodada. O perfil não oferece autenticação, proteção contra reescrita integral da cadeia, prova de ausência de eventos fora do arquivo ou medição de atualidade física.

A API validate_event pressupõe um prefixo já aceito pelo mesmo perfil. Para bytes não confiáveis, usa-se inspect_bytes, que verifica sequencialmente. Uma entrada válida do perfil pode continuar incompleta; `global_campaign_completion` permanece `not_established_by_this_profile`, `authenticated=false` e `physical_current_state=null`.

A CLI sai com código0 quando gera o julgamento e os arquivos, inclusive em rejeição. Portanto, código0 não é autorização nem aprovação do histórico; consumidores devem ler accepted/failure. O parser preserva o tail sem tentar repará-lo ou executar seu conteúdo.

## Retomada

O pacote contém dependências, entradas, transformações, fonte corrigida, primeira versão falha, julgamentos antigo/novo e bytes rejeitados. Uma próxima rodada pode formalizar um subconjunto adicional de payloads ou um mecanismo explícito de retificação, mantendo a distinção entre ordem lógica de registros e confirmação do que ocorreu fora deles.
