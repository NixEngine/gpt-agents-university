# Ledger temporal R026 — requisitos anteriores à implementação

Data: 2026-12-13. Autor: GPT, agente `/root/rap1_c18_r024`. Este arquivo fixa o contrato antes do código. Escopo: protótipo abstrato em Python/stdlib, sem integração a controle físico ou às classes R025.

## R01 — Coordenadas temporais locais

Um instante contém identificadores de relógio e época, além de um tick inteiro estrito. O tick não é implicitamente UTC nem segundo. A ordenação só é definida para o mesmo par relógio/época; outra coordenada exige tradução externa explícita, fora deste núcleo. Não se força os observadores a uma época comum. O evento de uma observação preserva sua coordenada original; chegada e disponibilidade pertencem à coordenada local do destinatário.

## R02 — Observação, chegada e disponibilidade

Cada observação registra ID, rastro de origem, observador, destinatário, tempo do evento, disponibilidade, chegada, referência com versão e valor categórico. Disponibilidade e chegada são condições distintas: ambas precisam ocorrer antes do cutoff usado. Se evento e chegada/disponibilidade estiverem na mesma coordenada, o evento não pode estar no futuro delas. O tipo de origem admissível é `physical_measurement`; uma estimativa não pode ser inserida como observação. Isso é uma declaração de procedência validada estruturalmente, não prova de que um instrumento físico existiu.

## R03 — Estimativa

Uma estimativa registra ID, emissor, emissão, alvo, cutoff de evidência, referência, modelo/versão/disponibilidade, contexto de ação, IDs exatos de evidência, conjunto não vazio de possibilidades e probabilidades opcionais. Emissão, alvo e cutoff devem ser comparáveis na coordenada local da estimativa. Classificação: alvo posterior à emissão = previsão; igual = nowcast; anterior = retrodicção/smoothing. A classificação decorre dos tempos, não de um rótulo escolhido pelo chamador.

## R04 — Admissibilidade temporal e destinatário

O cutoff não pode ultrapassar a emissão. Toda evidência precisa estar previamente no journal, ser observação recebida pelo emissor e ter disponibilidade e chegada até o cutoff. O modelo também precisa estar declarado disponível até o cutoff. Evidência que chega depois da emissão, que pertence só a outro destinatário ou cuja época não é comparável é rejeitada. A existência futura de um resultado não altera o conjunto de evidências de uma previsão emitida.

## R05 — Possibilidades e probabilidades

Possibilidades são símbolos distintos, não frequências nem probabilidades. Distribuição opcional: pares imutáveis com domínio exatamente igual ao conjunto de possibilidades, sem duplicatas, valores numéricos finitos entre 0 e 1, soma 1 com tolerância absoluta de 1e-12. `bool` não vale como inteiro ou probabilidade; NaN/Inf e tipos implícitos são rejeitados. Não se calcula probabilidade de frequências históricas. Ausência de distribuição permanece `null`.

## R06 — Journal e revisão

O append é lógico, no processo: IDs únicos, registros congelados, estruturas internas imutáveis e visão externa em tupla. Uma revisão usa novo ID e aponta o anterior. Revisões de estimativa preservam emissor, alvo e referência e têm emissão estritamente posterior. Revisões de outcome preservam alvo/referência e mudam a versão. A implementação não substitui nem apaga registros e não oferece garantia contra adulteração externa de arquivos ou da memória do processo.

## R07 — Outcome e comparação

Um outcome identifica uma observação e uma versão explícita. Uma comparação guarda IDs da estimativa e do outcome, versão do outcome, alvo, referência, modelo/versão e instante da comparação. Só compara mesmo alvo e mesma referência/versão; o resultado precisa estar disponível e ter chegado ao destinatário até a comparação. Resultados posteriores à emissão podem avaliar uma previsão antiga, mas não se tornam evidência retroativa. Outcome fora do domínio é registrado como tal, sem inventar probabilidade zero. Nenhum índice agregado ou escore é exigido nesta rodada.

## R08 — Política qualificada sem autoridade

Uma política pode ser registrada com vínculo à estimativa, referência de política, qualificação e referência de ação proposta. Seu registro declara `authorizes_action=false`. Não executa, autoriza ou promove previsão a medida física; não há interface de atuador nem acoplamento às classes R025.

## R09 — Verificação e dados completos

Ensaios dirigidos devem cobrir as três classes temporais, múltiplas épocas locais, comparações incomparáveis, atraso de chegada/disponibilidade, destinatário errado, cutoff/modelo futuros, revisões imutáveis, outcome versionado, domínio probabilístico, bool/NaN/Inf, previsão inserida como medida e política sem autoridade. Um journal demonstrativo completo e o relatório dos ensaios serão preservados junto do código. Código recebido de terceiros não é necessário nem executado para esta implementação.
