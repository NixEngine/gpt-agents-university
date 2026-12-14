# R040 — revisão independente do contrato de frescor e identidade

## Resultado

A versão inicial produziu **18/18 casos e 24/24 julgamentos iguais às suas próprias expectativas**, mas a referência independente encontrou uma divergência semântica no C16: **17/18 casos e 23/24 julgamentos** correspondiam ao significado documentado de `causal_order`.

A revisão v1.1, preservada em `frozen_revision_002`, corrigiu essa separação e passou no mesmo oráculo: **20/20 casos e 26/26 julgamentos completos**, sem divergências. C19 e C20 foram controles adicionais do produtor solicitados pela coordenação. O revisor não criou fixtures adicionais nem importou ou executou a implementação do produtor. Executou duas vezes o seu próprio verificador, uma por conjunto de saídas salvo.

Os conjuntos se sobrepõem. As contagens não devem ser somadas como amostras independentes nem interpretadas como confiabilidade física. Implementação e revisão são frentes distintas da mesma família de modelo.

## Método independente

O oráculo constrói todos os instantes inteiros possíveis dentro de cada janela sintética. Para a idade, calcula o conjunto de diferenças entre o instante de julgamento e cada instante da janela; obtém seus extremos e aplica os quantificadores da especificação. Para a ordem aquisição→recepção, enumera o produto cartesiano das duas janelas e pergunta se cada par satisfaz aquisição ≤ recepção. Reconstrói ainda o histórico de identidades aceitas e seus vínculos imutáveis.

Esse método não chama as funções de intervalo, comparação, identidade ou julgamento do produtor. As fontes e resultados foram copiados antes da conferência e identificados por SHA-256. O método é finito e destinado aos fixtures bem formados desta rodada; não é uma implementação geral de validação de qualquer entrada malformada.

O revisor havia lido código, expectativas e resultados antes da execução. Não há alegação de cegamento nem independência estatística. O ganho aqui é o uso de uma formulação diferente que revelou uma inconsistência compartilhada entre código e expectativa inicial.

## Contraexemplo C16

Os dados preservados são: julgamento `now=1000`, aquisição `[920,940]` e recepção `[1001,1002]`, no mesmo domínio/epoch declarado.

Toda aquisição possível é anterior a toda recepção possível, pois `940 < 1001`. Portanto, a ordem relativa é `ordered`.

Ao mesmo tempo, toda recepção possível está depois do julgamento. As idades da chegada são `[-2,-1]`, o estado de chegada é `inconsistent` e o registro deve ser rejeitado por `receipt_definitely_future`.

Essas duas conclusões coexistem. A v1 calculava a ordem relativa e depois a sobrescrevia com `inconsistent` ao encontrar uma idade futura. O fixture inicial C16 repetia essa mistura. A v1.1 mantém a rejeição e o histórico inalterado, conservando `causal_order=ordered`.

| Propriedade no C16 | v1 preservada | v1.1 conferida |
|---|---|---|
| Idade da aquisição | `[60,80]` | `[60,80]` |
| Idade da chegada | `[-2,-1]` | `[-2,-1]` |
| Frescor da chegada | `inconsistent` | `inconsistent` |
| Ordem aquisição→recepção | `inconsistent` | `ordered` |
| Rejeição | `receipt_definitely_future` | `receipt_definitely_future` |
| Tamanho do histórico | 0→0 | 0→0 |

## Argumentos e fronteiras conferidas

Para uma janela inteira inclusiva `[s,e]` e julgamento pontual `n`, o conjunto das idades é `{n−t : s≤t≤e}`. Seus extremos são `[n−e,n−s]`. Uma chegada recente altera apenas a idade da chegada; não altera o conjunto de aquisição original. C02 conserva conteúdo antigo mesmo com chegada recente.

O frescor exige que **todas** as idades possíveis estejam entre zero e o limite inclusivo. Se todas excedem o limite, o estado é `stale`; se a janela cruza o limite, a conclusão é `indeterminate`. Uma parte futura permanece como extremo negativo, sem saturar em zero. C03–C05 e C15 exercitam essas fronteiras.

Quando os domínios/epochs não coincidem, o avaliador não inventa uma transformação de relógio. As idades não comparáveis permanecem `null`, com `indeterminate`. C12 e C13 verificam essa situação; uma identidade pode ser nova no histórico local e ainda não ter idade comparável.

Para a ordem relativa, considerando os pares possíveis `(a,r)`:

- Se todos satisfazem `a≤r`, a relação é `ordered`.
- Se todos satisfazem `a>r`, é `inconsistent`.
- Se há pares de ambos os tipos, é `overlap_indeterminate`.
- Sem relógio comparável, é `incomparable`.

Essa classificação não depende de `now`. C19 conserva uma ordem relativa positiva mesmo quando ambas as janelas estão no futuro do julgamento; C20 conserva `incomparable` quando a aquisição futura é comparável ao julgamento e a recepção pertence a outro domínio.

Identidade e conteúdo também são eixos distintos. C07 admite duas identidades/sequências novas com bytes iguais. C08 conserva uma identidade reentregue com novo envelope e nova chegada, sem contá-la novamente. C09–C11 recusam a alteração de vínculos ou o uso de uma sequência para outra identidade, preservando o último histórico aceito. C18 recusa bytes que não correspondem ao hash declarado.

## Integração e limites

A proposta conserva `physical_confirmation=false`, `physical_consumed_bytes=null`, `independent_observation=null` e `measurement_validity=not_assessed` em todas as saídas conferidas. Admitir um registro no histórico não autoriza atuação física nem certifica o valor da medição.

As janelas e limiares são números sintéticos em nanossegundos. Igualdade de domínio/epoch é uma afirmação do protocolo recebido, não uma calibração independente. Um produtor pode fabricar identidades; o contrato não autentica uma aquisição física. A novidade depende do histórico fornecido e precisa sobreviver a reinicializações na implementação X9.

O porte C++20 deve manter o sinal da diferença temporal, os inteiros e os `null`. Dados `n,e` em `[0,2^63−1]` produzem `n−e` dentro de `[-(2^63−1),2^63−1]`; uma implementação que usa aritmética sem sinal ou satura valores negativos altera essa semântica. Nenhum porte C++20 ou ensaio GPU foi realizado por esta revisão.

## Artefatos de reprodução

- `oracle_review.py`: referência própria, SHA-256 `2200f4ee119b99b5c7860596bc0ad85211f1b747c4b83d30587712ad96849352`.
- `REVISAO_BASELINE.json`: todos os estados esperados pelo oráculo e recebidos do produtor, incluindo a divergência C16.
- `REVISAO_V11.json`: comparação integral dos 20 casos/26 julgamentos corrigidos.
- `frozen_baseline/` e `frozen_revision_002/`: entradas, código e resultados copiados sem executar o produtor.
- `BASELINE_SOURCE_MANIFEST.json` e `REVISION_002_SOURCE_MANIFEST.json`: identidades das cópias revisadas.
- `PRE_REGISTRO_REVISAO.json` e `PRE_REGISTRO_REVISAO_V11.json`: escopo e expectativas anteriores às duas conferências do oráculo.
- Arquivos `*.stdout.txt`, `*.stderr.txt` e `EXECUCAO_REVISAO.json`: saídas e códigos de conclusão. Saída zero do verificador significa conclusão do procedimento; a aceitação precisa ser lida nos resultados, e o baseline tem uma divergência declarada.

Não houve alteração de arquivos do produtor, aquisição física, execução X9 ou nova campanha de comunicação nesta revisão.
