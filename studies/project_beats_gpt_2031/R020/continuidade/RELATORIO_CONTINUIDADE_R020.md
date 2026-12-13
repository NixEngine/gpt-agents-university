# GPT.2031 — Continuidade R020: Note20, CAS, X9 e novos estudos Prumo

## Resultado principal

**Há novidade documental útil: Prumo publicou R24/R25 e registrou a Variante D/R3 como referência funcional do difusor.** Foram lidos integralmente os corpos atuais de CONTINUIDADE, CASCATA e estudo R25. A leitura dirigida do código R25 também identificou uma aprovação de prazo que usa backlog como se fosse atraso de mensagem, além de limites nos ensaios sintéticos de sensor congelado/deriva.

As pendências instrumentais continuam: **CAS 0/5 corpos adquiridos e 0/5 verificados**, inventário instrumental Note20, novos campos C1 e retorno X9 instrumentado. Publicação de simulações e hashes de outros arquivos não encerra essas pendências.

Corte solicitado: **13/12/2026 às 12:50 UTC (09:50 BRT)**. Consultas de metadados observadas entre 18:13:28 e 18:14:40 UTC, ampliadas após orientação do root para leitura dos novos corpos. Verificação e leitura adicionais até aproximadamente 18:20 UTC. O registro final de encerramento está no ledger.

Esta frente fez leitura, aquisição e análise estática. **Nenhum script histórico foi executado; nenhum dispositivo foi operado; nenhuma escrita remota ou mensagem externa foi feita.**

## 1. Novidades R24/R25 confirmadas por metadados

Os seis IDs citados nas duas notas existem na [pasta pública do projeto Prumo](https://drive.google.com/drive/folders/1PKMSFf7jy0iqcZy3deQh9Sze8w0QQ0rP), com criação/modificação entre **17:46:49 e 17:47:00 UTC**, posteriores ao corte. Os tamanhos e SHA-256 informados pelo Drive coincidem com os publicados nas notas.

| Arquivo | ID | Bytes | Cobertura nesta frente |
|---|---|---:|---|
| calc_r24_acervo_celular_bda_f.py | 1pJMwgi36puXsc5iDacbcAb_LSPAtSnug | 47.193 | Metadados |
| calc_r24_resultados.json | 19-M4WUKDZ4nQdJYQjgm-KzTOYlWK8E0a | 59.256 | Metadados |
| estudo_r24_acervo_celular_bda_f.md | 1F6xj42PD_zr7zrYdCVl104nknZrOlDPY | 38.891 | Metadados; resumo lido na nota CASCATA |
| calc_r25_simulacao_integrada_roupagem_bda_f.py | 1u-yMBUD6H1mALKwkuMXJvThSxnDrUbBk | 54.510 | Corpo adquirido, hash conferido; 178/565 linhas lidas em intervalos dirigidos |
| calc_r25_resultados.json | 1rBlRLx7LTfz80i5s16sjx1hWWksh60pm | 46.820 | Metadados |
| estudo_r25_simulacao_integrada_roupagem_bda_f.md | 1vZTNwv1Mx5DrWm18w3ZiqFzIwzFEem5C | 23.550 | Corpo integral, hash conferido, 362 linhas |

O catálogo R24 relata 35 arquivos do celular e classifica aplicações e rejeições. **Esses 35 originais não foram recuperados ou lidos nesta frente.** O registro supera a antiga afirmação de que R24 ainda aguardava o envio dos arquivos, mas não transfere a cobertura de leitura de Prumo para GPT.

### Geometria: o estado documental mudou

A [nota CASCATA atual](https://drive.google.com/file/d/1wTI8JqMdW4kZZNKcPx3oV9VwUncJURyL/view), adendo R24/R25, registra:

- Variante D/R3 como referência de contrato: L/D = 0,7267 e semiângulo 7,96°.
- Aba compacta Ohya como variante comparativa.
- Geometria C3a X9 descartada como referência por divergência de código.

O documento atribui a Júnior a orientação de que a escolha seja funcional; **a seleção específica de D/R3 é apresentada como conclusão de engenharia de Prumo**. Não é adequado reescrever isso como fala direta ou nova aprovação expressa de Júnior. Também não se verificou novo CFD ou ensaio demonstrando a alegação de melhor recuperação de pressão sem descolamento.

A pendência passa de “não localizei escolha registrada” para **reconciliar e incorporar a escolha documental, com variante/revisão e dimensões completas, nos contratos das bancadas**. Um número L/D sozinho não fixa toda a geometria nem valida suas consequências aerodinâmicas.

### Simulações e ensaios físicos

O [estudo R25](https://drive.google.com/file/d/1vZTNwv1Mx5DrWm18w3ZiqFzIwzFEem5C/view) declara explicitamente que “DADO” inclui valores congelados das rodadas anteriores. Assim, esse rótulo não significa medição física.

Ele relata simulações de pouso, falhas, CAN FD, missão de 48 h, térmica e EMI. Os **11 ensaios físicos são um plano priorizado de bancada**, não resultados executados. “100/100 pousos” é resultado de 100 casos sintéticos sob ruído, contato e dinâmica assumidos; não certifica sucesso universal nem desempenho físico.

## 2. Refinamentos sustentados pela leitura estática R25

### 2.1 Backlog da fila foi usado como atraso

No código, função `fila`, o serviço é suspenso por uma rajada. A variável `q` acumula trabalho e `qmax` é retornado. Depois, o código faz `atraso = qm` e aprova `atraso <= a_max`.

Com carga U = 0,7117 e pausa de 2 ms, isso produz backlog equivalente a aproximadamente 1,423 ms de serviço, abaixo de 1,602 ms. Entretanto, uma mensagem que chega no começo da pausa espera aproximadamente **2 ms antes de qualquer serviço**. Backlog medido em tempo de serviço não substitui a espera durante a indisponibilidade.

**Consequência:** o PASS publicado para “CAN FD sozinho sob rajada 2 ms” não demonstra o prazo fim a fim. A própria função não representa identidades de mensagens, instante de aquisição/chegada, expiração, prioridade ou momento de consumo.

A coluna de 2,06 ms tem outro significado: é duração acumulada em que `q > Tcan`, **não a idade de uma mensagem**. Essa distinção corrige a interpretação inicial desta revisão, comunicada ao root antes da inspeção do código.

Refinamento proposto: calcular serviço e idade por mensagem, ou usar limites analíticos que incluam explicitamente intervalo sem serviço, espera, transmissão, cálculo, atuação e incerteza do relógio. Expiração deve ser avaliada no instante de uso, mesmo quando a carga média é inferior a 100%.

### 2.2 Separar detecção e propagação de PROTECTION

O código fixa PROTECTION em `t_dsp + 0,020 ms = 0,37 ms`. Os 20 μs são premissas para RC da linha e ISR do driver. Esse valor não incorpora automaticamente a janela de detecção de qualquer falha.

O detector de piso de ruído levou **8,4–9,6 ms** nos cenários sintéticos, frente ao prazo de **1,602 ms** do balanço. Portanto, ele não pode sozinho sustentar proteção dentro desse prazo. Uma proteção mais rápida pode existir por comparação cruzada ou outra via, mas seu contrato deve identificar a classe de falha e o limite residual de erro até sua detecção.

O hot standby de duas amostras tem margem nominal de **0,052 ms**. Antes de tratá-la como robusta, faltam limites medidos de jitter, bloqueio, desalinhamento entre sensores, processamento e transição. O plano R25 já reconhece a necessidade de osciloscópio e injeção de falhas.

### 2.3 O ensaio de deriva não representa toda deriva física

A função geradora mantém ruído gaussiano no sensor vivo. Depois da falha, remove esse ruído e produz valor congelado acrescido de deriva determinística. O detector de variância opera somente no eixo 0.

Esse modelo demonstra detecção de **congelamento/deriva determinística com piso de ruído removido**. Não demonstra detectar viés que deriva enquanto o sensor mantém ruído normal, nem falha isolada em outro eixo. A nomenclatura “detector de deriva lenta” precisa dessa condição.

Além disso, o detector de falha usa janelas deslizantes; a contagem de falsos positivos usa janelas com passo 16. São políticas de observação diferentes. “Zero falsos positivos em 200 mil amostras” não estabelece a mesma taxa sob uma política que decide a cada amostra, e não dispensa limites de confiança ou ensaio físico.

Refinamento proposto: registrar eixo, janela, passo, distribuição e classe de falha; distinguir perda do piso de ruído de deriva de viés; testar ruído preservado, deriva térmica e falhas comuns entre canais.

### 2.4 Idade do filtro e custos incrementais

O “atraso de grupo” dos encoders foi calculado pelo erro no fim de uma rampa de velocidade. A idade usada no PASS é período de amostragem + esse atraso. Isso não fornece por si um limite temporal completo para todo espectro, transiente e caminho de controle. Acrescentar execução, fila e atuação exige compatibilizar o significado de `a_max` com o erro permitido da tarefa.

As marcações “0 W / 0 g” da R25 são **deltas assumidos no modelo**. Algoritmos, gaxetas EMI, conectores e isolamento não ganham custo físico nulo por receber esse rótulo. O consumo incremental e a massa devem permanecer não medidos quando não há contabilidade ou ensaio.

### 2.5 Proveniência e afirmações históricas

A nota CASCATA conserva a antiga R22 que desqualificava 205 GB/s. A CONTINUIDADE atual registra a correção: 205 GB/s por chip, com atribuição à carta Rivian na SEC. O root já leu a devolutiva que trata dessa correção. Não se deve escolher a versão antiga só porque permanece no documento cumulativo.

Da mesma forma, as descrições “sensores reais do Note20” conservam atribuições de peças sem novo recibo instrumental. Leitura adicional desses relatos não altera o estado do inventário.

## 3. Note20 e CAS

O [lowlevel Note20 conhecido](https://drive.google.com/file/d/183ajtF7PBMtfm7akBmXGiePKv7fOUx-K/view) mantém modificação em 14/07/2026, 201.850 bytes e SHA-256 `b571dafd2afd28b470b77970edce7ca906b11cc2faddf8ad3eb4cc5f981c4772`, iguais ao baseline R019. Não foi relido integralmente nesta passada.

A busca por títulos recentes Note20/Note 20/SM-N986B não localizou novo documento. A busca por texto integral conduziu às notas Prumo acima; elas não fornecem nova enumeração, calibração ou medição da unidade.

Os cinco CAS exatos do baseline permanecem sem corpo adquirido nesta frente:

| Objeto | Estado |
|---|---|
| rootless_fixed_sha256d_capability_manifest.json | Referência histórica; corpo não adquirido |
| rootless_fleet_dispatcher_v1.json | Corpo não adquirido |
| latest_run_5.json | Referência histórica; corpo não adquirido |
| rootless_fixed_sha256d_capability_manifest.schema.json | Corpo não adquirido |
| rootless_fleet_capability_snapshot.schema.json | Corpo não adquirido |

Os hashes esperados e tamanhos foram preservados em `CAS_OBJETOS_R020.json`. A busca nominal vazia não prova inexistência. Há limitação observada: `search` omitiu JSON/ZIP conhecidos da pasta X9, enquanto a listagem de pasta os mostrou. Não houve censo amplo para contornar essa limitação nem concessão de autoridade de execução.

## 4. X9 e escopo das pastas

A [pasta X9 R016/R017](https://drive.google.com/drive/folders/1E7t89MM1VqX024R82NTbifopTMxYIFff) continua com os quatro IDs conhecidos, modificados entre 08:22:32 e 08:23:29 UTC. Tamanhos e horários coincidem com R019; metadados individuais de SHA-256 foram registrados, inclusive do JSON e ZIP. Não houve novo corpo adquirido desses retornos nem nova execução.

A listagem paginada da [pasta GPT.2031 indicada](https://drive.google.com/drive/folders/1m49dqHPaa4GXJKxEwa1huu2PG4j5i5Lu) devolveu 25 filhos diretos, sem token de próxima página, todos anteriores ao corte. Isso não cobre mudanças recursivas: o horário da pasta não prova imutabilidade dos descendentes.

Os dois documentos Cedro encontrados nas buscas recentes não foram relidos porque o root já os cobre. Tampouco foi duplicada a leitura de R388 ou do retorno Prumo R017–R019. CONTINUIDADE e CASCATA foram lidos por orientação posterior explícita do root.

## 5. Cobertura, custódia e retomada

Leituras completas novas: **627 + 757 + 362 = 1.746 linhas originais**. Código R25: **178 de 565 linhas** em quatro intervalos, com lacunas explícitas no ledger. O corpo integral do código foi adquirido e seu hash confirmado, mas isso não significa leitura integral ou execução.

A primeira gravação dos três textos acrescentou uma linha vazia terminal; ela foi removida reconstruindo o texto exato recebido. Os SHA-256 das três representações UTF-8 coincidem com os metadados do Drive. A contagem final não inclui essa linha de apresentação.

`read_ledger.json` contém intervalos e lacunas; `findings.json`, os achados; `status.json`, o estado final; `read_receipts.json` e `body_receipts.json`, os recibos. O relatório preliminar foi mantido identificado como histórico, substituído por este.

Próximo passo útil: incorporar o contrato geométrico versionado de Prumo e revisar os PASS de tempo real a partir da classe de falha e da idade no uso. Para os fios instrumentais, a próxima evidência necessária continua sendo corpo CAS identificável, inventário Note20 e retorno X9 com identidade própria. **Não localizado nesta busca não significa inexistente.**

