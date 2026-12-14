# R027 — relógios, rastros e tradução entre referências

## Resultado da passada

Este componente acrescenta uma tradução explícita à fronteira que a R026 havia deixado aberta: seu ledger conservava relógios e épocas diferentes, mas rejeitava ordenação direta entre eles. A R027 recebe uma linha original do journal e acrescenta um recibo de tradução. O registro original continua intacto. O recibo carrega seu ID, hash dos bytes, contexto declarado da fonte, calibração completa com versão e hash, corte de conhecimento e intervalo na referência de destino.

A proposta de Júnior, motivada pela frase que atribuiu a Prumo — “é o que mede o quanto a epoch mudou” — orientou a pergunta: o que precisamos conservar para que uma mudança de estado possa servir de referência temporal? O programa examina um caso pequeno: contadores e mapeamentos afins. Não representa toda a ideia filosófica de epoch, nem mede experiência subjetiva de tempo.

## Modelo declarado

Um contador fornece uma leitura inteira `x`. Se for periódico, uma contagem explícita de ciclos `n` e o módulo `M` formam o contador desenrolado `u = x + n M`. Sem `n`, o recibo conserva a ambiguidade. O programa não inventa um número de voltas a partir da semelhança entre duas posições.

A tradução usa `t = a u + b`, com `a` estritamente positivo num intervalo racional declarado e `b` num intervalo racional declarado. Dentro da faixa de validade, uma calibração representa **um mesmo par desconhecido de parâmetros fixos**, compartilhado pelas leituras. Não há modelo de ruído independente em cada leitura, deriva variável, latência da sonda ou correlação probabilística estimada. Os intervalos representam conjuntos admissíveis sob hipóteses; não têm cobertura de 95% nem outra probabilidade implícita.

Os números são inteiros e `Fraction` exatos. Floats, NaN, infinito e booleanos não entram nos campos numéricos do contrato. Isso evita arredondamento silencioso na comparação de prazo. O uso de racionais facilita conferir este ensaio finito; não confere exatidão física aos parâmetros inventados.

Cada mapeamento declara fonte (`clock`, `epoch`, `generation`, unidade), referência (`clock`, `epoch`, unidade), intervalo de taxa e offset, faixa de contador desenrolado, módulo quando aplicável, origem declarada da calibração e instantes em que ela estava disponível e foi recebida. A `generation` representa uma configuração declarada do instrumento e fica separada da época usada como origem do relógio. Nenhum desses campos substitui a época-alvo de uma previsão.

O contexto que associa a observação à geração e ao número de ciclos tem sua própria origem, disponibilidade e chegada. Essas duas datas também precisam preceder ou coincidir com o corte. Assim, conhecer depois a contagem de voltas não permite usá-la silenciosamente numa consulta anterior.

Quando há número de ciclos, inclusive zero, esse contexto exige o ID e o SHA256 dos bytes da observação à qual pertence. Um rastro de ciclos de outro acontecimento é rejeitado. Um contexto genérico de geração e unidade, sem ciclos, pode ser compartilhado por diferentes observações.

## O que os exemplos mostram

### 1. A mesma fase pode representar acontecimentos diferentes

Um contador de módulo 16 retorna à fase 3. Com taxa de 2 ms por tick e offset zero, o registro de ciclo 0 corresponde a 6 ms; o registro de ciclo 1 corresponde a 38 ms. O estado visível é semelhante, mas a história conservada permite atribuir uma duração de **32 ms** entre os acontecimentos. Sem número de ciclos, a tradução e a avaliação de prazo permanecem indeterminadas.

O ensaio usa observações com IDs diferentes para os dois acontecimentos. Uma consulta adicional à primeira observação omite sua história de ciclos e recebe status `ambiguous_counter`. Essa consulta não cria uma medição nova.

### 2. Uma referência compartilhada muda a incerteza da diferença

Para `a ∈ [0,99; 1,01] ms/tick` e `b ∈ [-5; 5] ms`, as leituras 20 e 30 dão intervalos absolutos `[14,8; 25,2]` e `[24,7; 35,3]` ms. Sob **a mesma calibração**, a diferença é `a × (30 − 20)`: o offset compartilhado se cancela. A duração fica em **[9,9; 10,1] ms**.

Subtrair apenas os intervalos dos endpoints fornece **[-0,5; 20,5] ms**. Esse envelope conserva possibilidades que o modelo compartilhado já exclui. É uma operação conservadora quando a dependência não está declarada; não deve ser apresentada como uma demonstração de que o segundo evento ocorreu antes do primeiro. Quando os recibos vêm de calibrações diferentes, o método de cancelamento compartilhado rejeita a comparação. A subtração de endpoints permanece disponível se as referências de destino forem iguais.

O contraste mostra por que adicionar intervalos sem conservar suas dependências pode perder informação. Como referência metodológica, a seção 10.5 de **JCGM GUM-6:2020** trata de efeitos compartilhados e correlação: https://www.bipm.org/documents/20126/2071204/JCGM_GUM_6_2020.pdf. A rodada consultou PDF 43/página impressa 35. Essa fonte apoia a relevância de registrar dependências; não certifica o programa nem transforma seus conjuntos em probabilidades.

### 3. Um prazo pode permanecer sem decisão

Para o evento cujo intervalo é `[24,7; 35,3] ms`, o resultado depende do prazo especificado:

| Prazo | Resultado sob o modelo |
|---|---|
| 36 ms | Todo o intervalo está antes ou no prazo: `within_deadline`. |
| 24 ms | Todo o intervalo está estritamente depois: `late`. |
| 30 ms | O intervalo cruza o prazo: `indeterminate`. |

O limite é inclusivo: ocorrer exatamente no prazo conta como dentro dele. Essa avaliação compara **a data do evento** com um prazo na mesma referência. Ela não afirma que uma resposta de controle foi enviada a tempo, que chegou a um atuador ou que uma proteção física existe.

A revisão independente identificou um caso que o primeiro produtor aceitava: todo o intervalo de um evento físico já estava depois de sua disponibilidade ou chegada declarada. O contrato corrigido rejeita esse caso, pois nenhuma data do envelope pode satisfazer a relação causal declarada. Se apenas parte do intervalo ultrapassa essas marcas, o envelope original continua registrado como conservador. Ele não é truncado silenciosamente: condicionar os parâmetros a novas restrições mudaria também suas dependências. O teste implementado exclui incompatibilidades locais manifestas; não resolve um problema global de calibração e consistência de todas as leituras.

### 4. Uma revisão melhora a tradução atual sem reescrever o passado

A calibração versão 2 só fica disponível em 105 ms e recebida em 106 ms. A consulta com corte 100 ms a rejeita; a consulta com corte 105 ms também a rejeita porque ainda não chegou. Uma consulta em 110 ms pode utilizá-la. O novo recibo conserva os mesmos bytes da observação, aponta outra versão de mapeamento e possui outro hash. O recibo produzido pela versão 1 não muda.

A implementação rejeita reutilizar o mesmo ID de observação com bytes diferentes dentro da instância. Permite traduzir novamente os bytes originais em um recibo novo. Calibrações e recibos tampouco podem ser substituídos por reutilização de ID/versão.

## Entrada concreta a partir da R026

`R026_SOURCE_ROW.jsonl` contém exatamente a linha da observação `obs-foreign-event` já publicada na R026. A linha situa o evento em `observer-B-clock`, época `B-origin-minus-500`, tick −50, e conserva sua disponibilidade e chegada na referência A.

Para testar a interface, a R027 declara uma calibração **sintética**, `t_A = 2 t_B + b`, `b ∈ [199; 201]`. Esse mapeamento não foi medido nem inferido do ensaio anterior. Ele fornece intervalo `[99; 101]` ticks de A. Um prazo no tick 100 recebe resultado indeterminado. As unidades continuam `R026-A-tick` e `R026-B-tick`; não são convertidas em segundos ou milissegundos.

O hash da linha original é `bbb4e94321533d0aaf6b75d193c54f0426970ccb28f651386ddaf996a9a68239`. O módulo R026 usado pelo produtor continua com hash `73d690c35cbefbd9f63217b247e1ccdd1556fad452e14d9611b376ee07c6de8c`. A R027 não modificou esse módulo nem o journal anterior.

## Conferência, dados completos e reprodução

O produtor final passou por **18 grupos de verificação**, com **13 recibos aceitos**, **40 tentativas rejeitadas** e **53 tentativas registradas**. Grupos e tentativas medem coisas diferentes; suas contagens não são somadas como evidências independentes.

`RECEIPTS.jsonl` conserva todos os recibos e seus hashes. `ATTEMPTS.jsonl` conserva aceites e rejeições, inclusive a razão e a quantidade de recibos antes/depois de cada rejeição. `RAW_SYNTHETIC_R026_JOURNAL.jsonl` conserva todas as observações sintéticas geradas pelo ledger R026 para os ensaios, inclusive as usadas em entradas posteriormente rejeitadas. `RECEIPTS.csv` é uma vista tabular; os JSONL preservam o conteúdo completo. `PRODUCER_CHECKS.json` registra as 18 verificações. A revisão independente é produzida separadamente.

O primeiro runner falhou com `UnboundLocalError` por uma atribuição local indevida à lista `summaries`. O script anterior e a descrição da falha estão em `initial_failure/`; a correção foi usar `extend`. O módulo de contrato não causou essa exceção. Antes do congelamento também foram acrescentadas as barreiras de disponibilidade do contexto e reutilização inconsistente de ID. As execuções intermediárias não contam como novas reproduções independentes.

O primeiro conjunto entregue à revisão tinha 16 grupos, 12 recibos e 36 rejeições. Essa versão completa permanece em `before_causal_fix/`. O revisor preservou as contraprovas de causalidade e de vínculo do número de ciclos em `review/`. O produtor corrigiu esses dois problemas e acrescentou sua cobertura dirigida; os resultados anteriores não foram reclassificados como se já contivessem as correções.

Reprodução a partir deste diretório:

```sh
python run_study.py
```

O runner usa a biblioteca padrão e importa `vendor/r026/temporal_ledger.py`. Esse módulo e o `JOURNAL_DEMO.jsonl` acompanhante são cópias byte a byte dos arquivos congelados da R026. `vendor/r026/ORIGIN.json` preserva o commit, os caminhos e hashes. O pacote pode, portanto, ser reproduzido sem procurar arquivos fora de seu diretório.

## Alcance e próximo experimento

A imutabilidade é lógica dentro da API e do processo. Os hashes verificam conteúdo, sem autenticar identidade física, aquisição, ciclo, relógio, geração ou data declarada de chegada. A instância supõe um espaço de IDs do journal; diferentes journals devem usar instâncias ou namespaces distintos. Uma mudança física que conserve indevidamente a geração declarada não é detectada pelo programa.

A próxima expansão útil é obter calibrações medidas e explicitar erro por leitura, deriva ao longo do intervalo e dependência entre instrumentos. Antes de ligar a saída a uma decisão, a função de perda e o prazo da própria decisão precisam ser declarados. Esta rodada não criou caminho para comandos de hardware; todos os recibos e avaliações conservam `authorizes_action=false`.
