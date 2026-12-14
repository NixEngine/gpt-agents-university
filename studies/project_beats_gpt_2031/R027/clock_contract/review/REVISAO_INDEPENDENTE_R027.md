# Revisão independente — contrato de relógios R027

## Resultado

A versão final do contrato, SHA256 `e17989ccc8c33280ebfa85f0869b38f91215adb68f27d38d7fc98db77cdce29c`, passou nas **100 sondagens de 13 grupos** desta revisão. O revisor leu o código e o README, importou apenas o módulo do contrato e construiu entradas e expectativas próprias. **Não importou nem executou `run_study.py`** para obter os oráculos.

A primeira versão examinada, SHA256 `75ec4e85a9967d5f862469cecc0662f867918ab056f3a05af4af0c86e9879ace`, passou em **91 das 94 sondagens** então existentes. As três falhas correspondem a dois problemas semânticos: incompatibilidade causal explícita e vínculo ausente do número de ciclos com a observação. O produtor corrigiu o módulo; o revisor não o modificou.

As contagens não representam experimentos físicos ou amostras independentes de uma população. Os 13 grupos organizam verificações do contrato, e as sondagens incluem casos de fronteira e combinações finitas de parâmetros. As execuções inicial e final não são somadas como novas evidências independentes.

## Achados concretos e correções

### 1. Um evento físico traduzido podia ficar inteiramente depois de sua própria chegada

O mapa sintético `t = x + 20`, com leitura de fonte `x = 5`, produzia o intervalo pontual `[25,25]`. A observação declarava disponibilidade em 8 e chegada em 9 na mesma referência. O primeiro contrato aceitava o recibo e, para prazo 26, retornava `within_deadline`. O campo `authorizes_action` continuava falso; a falha estava na coerência temporal do registro aceito.

Uma segunda sonda manteve disponibilidade em 8 e chegada em 29. Também foi aceita inicialmente, isolando a incompatibilidade com a disponibilidade. A correção final rejeita quando o limite inferior do evento traduzido é maior que a primeira dessas duas marcas. Os dois casos agora são rejeitados.

Foi preservado um controle distinto: um intervalo `[5,25]` que cruza disponibilidade 8 e chegada 9 continua como envelope conservador, sem corte silencioso. Aplicar essas marcas como novas condições sobre os parâmetros compartilhados exigiria outro procedimento; esta revisão não atribui ao contrato uma solução global de calibração e consistência de múltiplos eventos.

O achado causal foi identificado em inspeções convergentes do agente principal e deste revisor. As contraprovas locais constam de `INITIAL_SEMANTIC_FINDINGS.json` e das sondagens iniciais.

### 2. A contagem de ciclos não estava vinculada aos bytes da observação

Na primeira versão, o mesmo `SourceContext` com `cycles=1` podia ser usado em dois eventos diferentes. Como a contagem desenrola a fase do contador, reutilizá-la por engano podia atribuir a um evento o histórico de outro.

O contrato final exige ID e SHA256 da observação quando existe contagem de ciclos, inclusive zero. A revisão confirmou rejeição do reuso em outro ID, hash incorreto, bytes diferentes com o mesmo conteúdo JSON e vínculos parciais. Um contexto genérico de geração e unidade, sem ciclos, continua compartilhável. Assim, a correção conserva a distinção entre atributos gerais do instrumento e história específica do acontecimento.

## Demais grupos examinados

| Grupo | Conteúdo conferido |
|---|---|
| Imagens afins | 27 combinações de taxa, offset e leitura; comparação com os quatro extremos dos coeficientes, incluindo leituras negativas e zero. |
| Parâmetros compartilhados | Cancelamento do offset para o mesmo mapa fixo; duração `[6,9]` e envelope de endpoints `[-96,111]` no exemplo declarado; rejeição de ordem invertida. |
| Mapas distintos | Offset independente preservado no intervalo `[104,311]`; cancelamento compartilhado recusado. |
| Identidade da fonte | Relógio, epoch, geração e unidade incompatíveis recusados. |
| Identidade da referência | Relógio, epoch e unidade do corte; referência aninhada no contexto. |
| Ciclos | Ambiguidade explícita sem contagem, desenrolamento com contagem, domínio da fase e rejeição de ciclos negativos ou incompatíveis. |
| Corte de conhecimento | Disponibilidade e chegada verificadas separadamente para calibração, contexto e observação. |
| Prazos | Intervalos antes, depois e cruzando o prazo; igualdade no limite; ausência de autorização de ação. |
| Recibos | Nova versão de calibração conserva recibo anterior; colisões de IDs recusadas; cópia não registrada recusada; referência aninhada imutável pela API normal. |
| Domínios numéricos | Booleanos, floats, NaN e infinitos recusados; taxa não positiva, intervalo invertido e módulo inválido. |
| Esquema | Chave JSON duplicada, identificação vazia, recibo de outra instância e leitura fora da validade. |

Os grupos de causalidade e vínculo de ciclos completam os 13 grupos. O resumo final registra cada sonda, resultado esperado, resultado observado ou exceção. Os modelos e entradas são sintéticos. Nenhum teste autentica a fonte física, a contagem real de ciclos, a taxa real de relógio ou o horário declarado.

## Reprodução e preservação

Neste diretório, a reprodução da revisão original usa:

```sh
python initial_review_clock_contract.py initial_clock_contract.py INITIAL_REPLAY
```

A reprodução da revisão final usa:

```sh
python review_clock_contract.py final_clock_contract.py FINAL_REPLAY
```

`INITIAL_PROBES.jsonl` e `INITIAL_SUMMARY.json` preservam as três falhas; `FINAL_PROBES.jsonl` e `FINAL_SUMMARY.json` preservam as 100 sondagens finais. O script inicial e os dois contratos foram copiados antes de alterações posteriores. `REVIEW_MANIFEST.json` vincula os arquivos aos seus hashes.
