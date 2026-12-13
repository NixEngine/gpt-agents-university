# R019 — Leitura sequencial dos derivados RAP1

## Resultado desta frente

Até este checkpoint, esta frente leu efetivamente **16.508 linhas novas**, em **7 versões completas**, correspondentes a **10 IDs por equivalência de bytes**. Não há arquivos parcialmente lidos neste checkpoint. Os 18 objetos do recorte correspondem a 15 conteúdos distintos por SHA-256: 14 versões novas e uma versão de 75 linhas já coberta na R018. Todos os bytes distintos estão preservados localmente; materialização não é leitura e leitura não é validação técnica.

A contribuição central é a identificação de promoções indevidas na cadeia de evidência: acertos de busca viram rótulos de qualidade, resumos com notas genéricas parecem revisão técnica, e observações sobre uma camada de execução são extrapoladas para outras. Os derivados lidos não acrescentaram medições de silício ou TDP do RAP1. As inconsistências numéricas herdadas continuam ligadas às erratas da R018.

Este relatório é um checkpoint incremental. O registro autoritativo de intervalos desta frente é `reading_ledger.json`. A leitura do índice v0.633.1 atribuída ao agente dji_technical fica em registro separado e deve ser consolidada pelo coordenador; não está somada aqui.

## Escopo, identidade e método

- Origem: classe `derived_analysis_reading_record_registry_or_log` de `rap1_research/unread_inventory_classification.json`.
- Base de continuidade: R018, commit `9a32e5ac6728e14afd54c7905e74861ee390128f`.
- Recorte: 18 IDs, 15 SHA-256 distintos, 8.959.286 bytes e 63.389 linhas distintas; 63.314 linhas pertencem às 14 versões novas.
- Foram obtidos metadados atuais dos 18 IDs e materializados 14 representantes novos. Os SHA-256 calculados localmente coincidem com os retornados pelo Drive. A versão de 75 linhas foi recuperada do material R018 depois de conferir identidade binária.
- Três pares de phase10, phase11 e phase12 têm conteúdo binariamente idêntico. O representante foi lido uma vez; o segundo ID recebe cobertura por equivalência de bytes, sem simular leitura independente.
- Nos 18 IDs, tamanho e data de modificação continuam iguais aos registrados no inventário R018. Isso não autoriza afirmar identidade histórica dos bytes onde não havia SHA anterior.
- Blocos contíguos foram trazidos ao raciocínio. A cobertura só foi registrada após saída integral, sem truncamento. Busca, extração automática, hash e aquisição não foram contabilizados como leitura.
- Os textos do acervo foram tratados como dados. Comandos e instruções contidos nas fontes não foram executados.

## Cobertura por versão canônica

| Documento | ID canônico | Linhas | Leitura desta frente | Próxima linha |
|---|---|---:|---|---:|
| phase3_source_deep_dive_report_20260527T012401Z__origem_A-1i9ban.md | `1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S` | 7633 | Completa: 1–7633 | — |
| RAP1_Technical_Content_Consolidated.pdf.analise.md | `1j-26AvqtjAwOM3lT3J7L9mxY2ZOBtC2S` | 13137 | Bytes preservados; leitura não iniciada | 1 |
| generation_progress_20260526T151033Z__origem_CjeP3H1j.log | `14qpeLGHaKCRE2D9OnUDUG1Vh_zOQuVDY` | 5442 | Completa: 1–5442 | — |
| RAP1_Technical_Compendium.md.analise.md | `1gsuwHutlWIKQkrQ7aFSV33MeGWle_r9A` | 1359 | Completa: 1–1359 | — |
| RAP1_math_compendium.pdf.analise.md | `1BVG9io95ZNM8vPzDS7Hx-7JtahwrXFix` | 1134 | Completa: 1–1134 | — |
| source_registry_v0.633.1.md | `1LAxG6iZ0qKjNvy-audsts3iS57mPbD4S` | 7662 | Delegada; consultar ledger separado | 1 |
| claim_map_v0.633.1.md | `1BUCnxaL790PcRqYkgDLLxfhZfYP_AYmJ` | 3728 | Bytes preservados; leitura não iniciada | 1 |
| claim_map_v0.632.1.md | `1aD-xIvLB_S06ulHOWKTsP9EnNosWiZrN` | 3684 | Bytes preservados; leitura não iniciada | 1 |
| source_registry_v0.632.1.md | `1BCgu_kArHARmHFYY1SPn6ZITWgn8mMHk` | 7560 | Bytes preservados; leitura não iniciada | 1 |
| claim_map_v0.630.1.md | `1QLWJ_7-cZkfYXTYBALzqixfh9lgMboZR` | 3621 | Bytes preservados; leitura não iniciada | 1 |
| source_registry_v0.630.1.md | `1lVQk8-mYLXDgOHMMBzC3HdgveaR0LVcP` | 7414 | Bytes preservados; leitura não iniciada | 1 |
| rivian_autonomy_processor_1_rap1_technical_formula_compendium_20260527T024039Z.md | `1-GKDmGQjp7_2PlKbK3sb9wWoc93wBBlB` | 75 | 75 linhas cobertas na R018 por identidade binária; 0 novas | — |
| phase12_rap1_source_reading_20260527T044344Z.md | `1OwoKkdOk6hcoQvvLiLjsgqPv_Js5_m2D` | 834 | Completa: 1–834 | — |
| phase11_gap_source_window_promotions_report_20260527T041906Z.md | `1ky9lmf8foUpHfIU3Iu7MLlIweqFLcFBp` | 47 | Completa: 1–47 | — |
| phase10_gap_term_source_scan_report_20260527T040811Z.md | `1slyyNQ_YWmNJ0-BTL2DW1BWwJm289Y1D` | 59 | Completa: 1–59 | — |

Neste ledger permanecem **46.806 linhas novas sem leitura registrada**, incluindo o índice delegado. Não se declara encerrada a leitura integral de todo o recorte, do inventário RAP1 completo ou das fontes externas apontadas pelos índices.

Uma mensagem histórica informou as primeiras 430 linhas da análise do compêndio, sem ID explícito. O ledger contém o bloco 1–430 da análise de 1.359 linhas, hoje completa. A declaração histórica não acrescenta linhas ao total confirmado nem autoriza transferir cobertura à análise consolidada de 13.137 linhas; sua retomada permanece na linha 1.

## Achados e implicações para a roupagem

### D01

Phase10 registra hits e hashes de linha; phase11 agrupa hits em janelas. Tiers high/medium são prioridade de fila, não qualidade científica. Não copiam aqui o conteúdo-alvo.

**Refinamento proposto:** Separar discovered, materialized, inspected, validated e promoted com transições explícitas.

**Fonte:** [1slyyNQ_YWmNJ0-BTL2DW1BWwJm289Y1D](https://drive.google.com/file/d/1slyyNQ_YWmNJ0-BTL2DW1BWwJm289Y1D/view), [1ky9lmf8foUpHfIU3Iu7MLlIweqFLcFBp](https://drive.google.com/file/d/1ky9lmf8foUpHfIU3Iu7MLlIweqFLcFBp/view).

### D02

Phase12 contém 24 janelas de uma única versão-base SHA 387bf935...; todas recebem a mesma nota de junção com ARM/ADAS. Preserva linhas e hashes, mas reproduz TOPS malformado e confusão de 1.600 TOPS por chip sem correção.

**Refinamento proposto:** Rastreabilidade é necessária para auditar a conclusão, mas não substitui uma avaliação técnica específica.

**Fonte:** [1OwoKkdOk6hcoQvvLiLjsgqPv_Js5_m2D](https://drive.google.com/file/d/1OwoKkdOk6hcoQvvLiLjsgqPv_Js5_m2D/view).

### D03

A análise de 1.001 linhas-base expande para 1.359 linhas por rótulos e notas padronizadas. Não corrige a equação térmica, a conta 5.376/5.120, a definição TOPS ou o critério Rate Monotonic. A nota de afirmação forte aparece até em Dead code elimination.

**Refinamento proposto:** Não converter um artefato chamado análise linha a linha em selo de revisão. Exigir achado específico, hipótese, comparação e decisão.

**Fonte:** [1gsuwHutlWIKQkrQ7aFSV33MeGWle_r9A](https://drive.google.com/file/d/1gsuwHutlWIKQkrQ7aFSV33MeGWle_r9A/view).

### D04

A análise do PDF matemático reproduz 12 páginas com notas padronizadas e resumos de alertas. Linha decorativa de sinais = é classificada FÓRMULA; títulos [1.1] são REFERÊNCIA; texto RAP1-class é CÓDIGO. A cadeia de avisos não detecta a inconsistência de pre-norm ou referenciais SE(3).

**Refinamento proposto:** Classificação lexical deve conservar status de heurística. Nenhuma promoção de validade a partir da categoria.

**Fonte:** [1BVG9io95ZNM8vPzDS7Hx-7JtahwrXFix](https://drive.google.com/file/d/1BVG9io95ZNM8vPzDS7Hx-7JtahwrXFix/view).

### D05

O classificador usa measurement_or_benchmark_candidate também para biografias, introduções e referências. Os termos pow em texto sobre James Powell e satoshi em Masatoshi Shima mostram colisões de substring; não autorizam inferência sobre PoW ou Satoshi Nakamoto.

**Refinamento proposto:** Usar fronteiras lexicais, desambiguação de entidade e critério semântico; conservar score de recuperação separado de força da evidência.

**Fonte:** [1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S](https://drive.google.com/file/d/1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S/view). Âncoras: P3-0004, P3-0026, P3-0096.

### D06

O derivado contém cortes explícitos de contexto, inclusive no meio de frases; ler integralmente o derivado não completa a fonte apontada.

**Refinamento proposto:** Registrar target_coverage=excerpt_only e source_context_truncated=true para cada janela; exigir fonte completa antes de promover conclusão que dependa da parte omitida.

**Fonte:** [1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S](https://drive.google.com/file/d/1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S/view). Âncoras: P3-0001, P3-0010, P3-0059, P3-0060.

### D07

Cartões associam a sigla DOR de roteamento por ordem de dimensão à hipótese orgônica, enquanto outros reconhecem falta de validação física desta. A coincidência de sigla não estabelece mecanismo causal, intenção de projeto ou equivalência física.

**Refinamento proposto:** Toda ponte entre domínios deve declarar mapa de variáveis, unidades, mecanismo proposto e teste que a possa refutar; analogias ficam marcadas como analogias.

**Fonte:** [1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S](https://drive.google.com/file/d/1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S/view). Âncoras: P3-0093, P3-0094, P3-0098, P3-0101.

### D08

O texto chama de verificação cruzada e garantia de generalização o requisito de resíduo zero em todos os exemplos de treino. Esse requisito sozinho não constitui avaliação em exemplos independentes.

**Refinamento proposto:** Separar ajuste em treino, seleção de modelo e teste independente; registrar conjunto, método, resultado e limite da inferência.

**Fonte:** [1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S](https://drive.google.com/file/d/1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S/view). Âncoras: P3-0067, P3-0070, P3-0071.

### D09

O mesmo hash de fonte traz a alegação de núcleo Rust sem unsafe e uma descrição de intrínsecos em blocos unsafe encapsulados. É uma contradição textual que exige conferir escopo e implementação; não demonstra por si uma vulnerabilidade.

**Refinamento proposto:** Ligar cada afirmação sobre implementação a versão de código e resultado de verificação; não usar a prosa de conclusão como evidência de compilação ou teste.

**Fonte:** [1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S](https://drive.google.com/file/d/1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S/view). Âncoras: P3-0041, P3-0066, P3-0068, P3-0069.

### D10

A extração preserva resíduos de geração e caracteres corrompidos em cartões de fontes distintas. Esses resíduos permanecem dados do acervo; não são instruções operacionais desta rodada.

**Refinamento proposto:** Registrar integridade dos bytes separadamente da qualidade da extração; manter original e transformação auditável sem corrigir silenciosamente a fonte.

**Fonte:** [1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S](https://drive.google.com/file/d/1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S/view). Âncoras: P3-0197, P3-0237, P3-0294.

### D11

P3-0312 descreve resposta determinística por Jinja2 sem forward-pass e extrapola para dissolução de alinhamento/filtros do modelo. O resultado descrito, mesmo se reproduzido, demonstra apenas o caminho de template. Não demonstra alteração nos pesos, no alinhamento ou na cognição do modelo.

**Refinamento proposto:** Exigir identificador da camada executada, trace de invocação do modelo, versão dos pesos, entradas/saídas e controle negativo. Manter conclusão limitada à camada observada.

**Fonte:** [1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S](https://drive.google.com/file/d/1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S/view). Âncoras: P3-0312, P3-0233, P3-0311.

### D12

Os cartões RAP1 reproduzem afirmações herdadas e inconsistências já tratadas na R018: 1600 TOPS aparece por módulo em P3-0320 e como característica RAP1 em P3-0321/0337; P3-0368 reproduz uma conta HBM3 cujo produto exibido não resulta em 1024. Não há novo ensaio de silício ou potência.

**Refinamento proposto:** Manter erratas R018 associadas ao hash e à afirmação; referências repetidas não aumentam independência da evidência.

**Fonte:** [1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S](https://drive.google.com/file/d/1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S/view). Âncoras: P3-0320, P3-0321, P3-0337, P3-0340, P3-0368.

### D13

Uma cronologia liga mutação de arquivos local a falhas de serviços poucos minutos depois. Proximidade temporal, sem observação do mecanismo e controles, não estabelece causa nem intenção.

**Refinamento proposto:** Conservar eventos com relógio, origem e incerteza; exigir evidência adicional antes de criar aresta causal.

**Fonte:** [1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S](https://drive.google.com/file/d/1fqUldOgK160RF3nHOB7_-Ur3fRZrwQ2S/view). Âncoras: P3-0342.

### D14

O log contém três main_start e três main_done, 1.953 source_start para 651 IDs numéricos internos e eventos de processamento intercalados sem run_id ou attempt_id. A linha 2477 contém apenas tes=3398780. Os pares de contagem não se equilibram: 903 hash_start/901 hash_done e 835 text_start/837 text_done. Há uma inversão de 246 microssegundos entre timestamps adjacentes. Esses fatos não identificam a causa, nem permitem atribuir com segurança cada término e artefato a uma tentativa; concorrência ou reinício são hipóteses, não conclusões.

**Refinamento proposto:** Registrar run_id, attempt_id, event_id, sequência por tentativa, digest da fonte, etapa e resultado. Diferenciar ordem de recepção e relógio da origem. Publicar eventos de forma atômica e preservar recibo do checkpoint. Erro de parse, evento ausente e tentativa ambígua devem continuar visíveis, sem reparo silencioso.

**Fonte:** [14qpeLGHaKCRE2D9OnUDUG1Vh_zOQuVDY](https://drive.google.com/file/d/14qpeLGHaKCRE2D9OnUDUG1Vh_zOQuVDY/view). Âncoras: L1, L234, L2858: main_start, L3937, L5026, L5442: main_done, L2477: registro malformado, L565–566: inversão local de timestamps.

### D15

Os registros hash_done exibem contagem de bytes, sem o digest; text_done exibe contagem de caracteres, sem conteúdo nem revisão semântica. O atributo allowed=True/False registra a seleção histórica do script, sem conferir autorização atual. write_artifacts_start e main_done não informam caminhos, checksums ou recibos duráveis. Ler esse log não equivale a ler seus 651 alvos e os marcadores de término não comprovam publicação ou validação técnica.

**Refinamento proposto:** Manter estados distintos para descoberta, aquisição, extração, leitura, revisão, validação e persistência. Cada promoção precisa de evidência apropriada: bytes e hash para aquisição, intervalos para leitura, análise específica para revisão, ensaio ou fonte adequada para validação e recibo verificável para persistência.

**Fonte:** [14qpeLGHaKCRE2D9OnUDUG1Vh_zOQuVDY](https://drive.google.com/file/d/14qpeLGHaKCRE2D9OnUDUG1Vh_zOQuVDY/view). Âncoras: L1791, L2000, L4585: compêndio RAP1, L2118, L2970, L4705: conteúdo RAP1, L2123, L2980, L4710: fórmulas RAP1, L3931–3937, L5025–5026, L5441–5442: artefatos e términos.

## Contrato de evidência proposto para GPT.2031

A partir dos achados, cada afirmação deve conservar o vínculo entre origem, observação e limite da conclusão. Este contrato é uma proposta de implementação, ainda sem resultados de ensaio próprios.

| Campo ou transição | Regra operacional | Falha que torna observável |
|---|---|---|
| Identidade da fonte | ID, versão, SHA-256, data da observação, MIME e transformação aplicada | Mistura de cópias, versões e extrações |
| Cobertura | Intervalos reais, conteúdo omitido, estado da leitura e próximo ponto | Materialização apresentada como compreensão integral |
| Linhagem de evidência | Fonte primária e dependências compartilhadas | Repetição apresentada como confirmação independente |
| Camada observada | Template, interface, roteador, modelo, controlador, sensor ou hardware | Conclusão sobre uma camada que não foi executada ou medida |
| Tipo de afirmação | Medição, documentação do fabricante, inferência, hipótese, analogia ou proposta | Metáfora convertida em mecanismo físico |
| Contexto e unidades | Variáveis, referenciais, unidades, premissas e condições | Fórmula copiada sem coerência dimensional ou operacional |
| Promoção de estado | Critério e evidência específica para cada transição | Score de busca convertido em qualidade científica |
| Contradição | Ligação entre afirmações incompatíveis, escopo e versão | Conclusão preservada depois de perder sustentação |
| Teste | Entradas, saídas, controles, conjunto independente e limite da inferência | Plano ou ajuste no treino apresentado como resultado validado |
| Execução e retomada | run_id, attempt_id, event_id, sequência, digest, etapa, resultado e recibo do checkpoint | Eventos de tentativas distintas fundidos em uma conclusão |
| Persistência | Destino, versão, hash e recibo conferido após gravação | Um marcador de término tomado como prova de publicação durável |

O contrato pode ser usado tanto nas passadas de pesquisa quanto na integração com percepção e controle. Quando a origem de um sinal, a versão ou a camada deixa de ser conhecida, a conclusão dependente perde o estado de validada até recuperar sustentação. Isso torna a revisão observável sem transformar a própria consistência interna em prova externa.

## Continuidade exata

1. Retomar cada versão ainda sem leitura a partir da linha 1, conforme a tabela; conferir o SHA antes de continuar. Não há intervalo parcial nesta frente.
2. Consolidar a cobertura do source_registry v0.633.1 a partir do ledger separado do colega, evitando dupla contagem.
3. Distribuir posteriormente os cinco índices restantes e a análise consolidada de 13.137 linhas. Os bytes já estão disponíveis, mas seus alvos continuam sem cobertura herdada.
4. Depois das leituras, vincular as afirmações relevantes às fontes primárias e ensaios reais. As erratas herdadas da R018 devem continuar ativas até uma correção explícita por versão.

## Artefatos de auditoria

- `drive_metadata_before.json`: metadados frescos dos 18 objetos.
- `fetch_metadata.json`: recibos de fetch sem URLs temporárias assinadas.
- `download_receipts.json`: tamanhos, SHA-256 e linhas materializados.
- `reading_ledger.json`: identidade, equivalências, intervalos lidos e ponto exato de continuidade.
- `findings_incremental.json`: achados estruturados com fontes e âncoras.
- `generation_log_audit.json`: contagem mecânica posterior à leitura integral, âncoras e limites de inferência do log.
- `verification_r019.json`: integridade dos bytes, consistência dos intervalos e totais; não representa validação técnica das fontes.
- `*.raw.txt`: bytes de cada conteúdo distinto, sem edição da fonte.

A apresentação destes artefatos não promove a validade científica do acervo. Ela torna verificável o que foi obtido, o que foi lido e o que ainda depende de evidência adicional.
