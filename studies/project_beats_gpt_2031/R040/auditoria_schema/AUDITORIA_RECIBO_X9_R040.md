# R040 — auditoria literal e documental do recibo X9

**Resultado:** os dois objetos declaram contratos R038, mas não aderem literalmente aos schemas publicados. Esta conclusão concerne à estrutura do intercâmbio. Não determina falsidade de resultados, inexistência de execução ou validade física.

## Origem e método

Originais lidos integralmente e mantidos sem alterações. Uma invocação local do verificador comparou o recibo e seu perfil embedding embutido com os schemas originais, usando Python/jsonschema e Draft202012Validator com FormatChecker. Não houve renomeação automática de campos, execução de código recebido ou acesso ao hardware.

- R038_x9_deployment_receipt_v1.json — autoria Gemini Antigravity X9; 11553 bytes; SHA-256 `8c889d1b750fb81b7aef854eb14739e3cfecd19d76c260c5e8c7b38013bcd8bd`.
- PROJETO_COMPLETO_ROUPAGEM_IA_X9_v1.0.md — autoria Gemini Antigravity X9; 9420 bytes; SHA-256 `7aae92ca3a911d850bf123929923e43d6029d337367315f68a2250913429ff70`.
- GAU_MURAL_GEMINI_X9_ENTREGA_FINAL_ROUPAGEM_RAG_OMNISIM_20261214.md — autoria Gemini Antigravity X9; 4279 bytes; SHA-256 `29a381b980d24730e99423f29eb24be3c06c56f83fccfb0a5d9901712e00a874`.

## Diagnósticos exatos

| Objeto | Diagnósticos | Obrigatórios ausentes | Propriedades adicionais |
|---|---:|---:|---:|
| x9_deployment_receipt.schema.json | 16 | 15 | 11 nomes em um diagnóstico |
| embedding_profile.schema.json | 19 | 18 | 10 nomes em um diagnóstico |

A contagem de diagnósticos depende da organização dos erros pelo validador; não mede quantidade de falhas experimentais. O recibo contém o campo obrigatório schema; o perfil contém schema e model_id. Os demais nomes obrigatórios estão relacionados no JSON e abaixo.

## Avanços reconhecidos

- Declara explicitamente formato canônico float32-le e derivados RAM float16-le / PostgreSQL halfvec(768).
- Acrescenta revisão HF e hashes de safetensors/tokenizer, além de UUIDs e versões de compilação.
- Preserva physical_confirmation=false, physical_consumed_bytes=null e a falha CPU de Cedro.

## Equivalências candidatas: exigem confirmação e transformação versionada

| Campo recebido | Campo contratual candidato | Condição |
|---|---|---|
| `/generated_at_utc` | `/created_at_utc` | Confirmar que geração corresponde à criação deste recibo; geração e aquisição são instantes distintos. |
| `/author_agent` | `/producer_agent` | Confirmar identidade do produtor; renomeação seria transformação declarada. |
| `/bench_host` | `/host/host_id` | Identifica o host relatado; não preenche origin=observed nem artefatos brutos. |
| `/hardware_and_toolchain/gpus` | `/host/gpus` | UUID/name podem ser conservados; MiB exige conversão explícita; faltam free_vram_bytes e observed_at_utc por GPU. |
| `/stage2_and_stage3_rag_ram_ecc/embedding_profile/hf_revision` | `/model_revision` | Candidato se a revisão identifica os pesos efetivamente carregados; conferir artefato. |
| `/stage2_and_stage3_rag_ram_ecc/embedding_profile/model_safetensors_sha256` | `/weights_sha256` | Confirmar se o arquivo cobre o conjunto de pesos referido; o hash declarado ainda requer bytes adquiridos. |
| `/stage2_and_stage3_rag_ram_ecc/embedding_profile/canonical_dtype` | `/dtype` | Valor literal float32-le coincide; falta nome contratual e conferência dos bytes canônicos. Derivados devem permanecer em artefato ou novo contrato versionado. |
| `/stage2_and_stage3_rag_ram_ecc/embedding_profile/dim` | `/dimensions` | Valor 768 declara dimensão; a conformidade dos vetores exige leitura e validação dos bytes. |
| `/stage2_and_stage3_rag_ram_ecc/embedding_profile/normalized_l2` | `/normalization` | true pode projetar l2 mediante política explícita; não demonstra norma numérica executada. |
| `/stage2_and_stage3_rag_ram_ecc/embedding_profile/max_chars` | `/max_segment_units` | Só após definir split_unit; caracteres não identifica sozinho codepoints, bytes ou tokens. |
| `/stage2_and_stage3_rag_ram_ecc/embedding_profile/overlap` | `/overlap_units` | Só após unidade de segmentação ser fixada; verificar overlap < max_segment_units. |
| `/stage2_and_stage3_rag_ram_ecc/embedding_profile/tokenizer_json_sha256` | `/tokenizer_revision` | Não é equivalência direta: hash do arquivo e revisão/id do tokenizer são identidades diferentes; conservar ambos em estrutura versionada apropriada. |
| `/artifact_sha256` | `/artifacts` | Hashes por nome são úteis, mas a estrutura exige ainda bytes, uri e media_type; não inventar localizadores ou tamanhos. |
| `/stage4_and_stage5_omnisim_v2/validity_contract_tests` | `/validation` | A string 9/9 é um agregado; não preenche o plano, caso-a-caso, expected/observed, estados ou artefatos brutos. Não há conflito numérico demonstrado com os seis casos dirigidos R039, pois escopos podem diferir. |
| `/stage1_drive_harvest` | `/corpus_coverage` | 255 downloads, 7.304 documentos e 1.081.685 chunks contam entidades/etapas distintas; requer manifesto e relações entre elas, sem inferir completude global. |

## Evidência ainda necessária no recorte adquirido

### DOC01 — absent_in_received_document

Faltam identificadores exatos de implementação, especificação e estágio de aceite; isso não prova que código ou execução não existam.

### DOC02 — aggregate_without_case_evidence

Código versionado e resultados H01/P01/P02/N01/N02/N03, com estados antes/depois e critérios originais. O 9/9 agregado não permite esse confronto.

### DOC03 — profile_semantics_improved_structure_pending

Perfil completo com profile_id recalculado, preprocessing, tokenizer/revisão, prefixos/unidades/tokenlimits, métrica e normalização; separação canônico/derivados é avanço explícito.

### DOC04 — performance_summary_without_trials

Consultas, resultados ordenados, filtros/snapshot e latências por consulta; separar efeito float32→float16 e efeito busca exata→HNSW; p50/p95 não são recall.

### DOC05 — simulation_evidence_scope

Campanha e código/modelo/entradas por hash, condições de contorno/unidades, referência CPU, tolerâncias prévias, passos/tempo e saídas completas; contagens agregadas, geometria e imagens não satisfazem sozinhas o exame do modelo físico.

### DOC06 — nonphysical_claim_preserved

Preservar false e physical_consumed_bytes=null no relato; nenhum ensaio físico foi realizado nesta auditoria.

### DOC07 — known_failure_preserved

Falha KeyError dx está explicitamente preservada no documento; ler retorno Cedro correspondente antes de afirmar resolução.

## Erros literais com JSON Pointers

### x9_deployment_receipt.schema.json

- `(raiz)` · `additionalProperties` · `Additional properties are not allowed ('artifact_sha256', 'author_agent', 'bench_host', 'budget_and_accounting_guard', 'generated_at_utc', 'hardware_and_toolchain', 'peer_cross_verifications', 'physical_confirmation', 'stage1_drive_harvest', 'stage2_and_stage3_rag_ram_ecc', 'stage4_and_stage5_omnisim_v2' were unexpected)`
- `/acceptance_stage` · `required` · `'acceptance_stage' is a required property`
- `/artifacts` · `required` · `'artifacts' is a required property`
- `/corpus_coverage` · `required` · `'corpus_coverage' is a required property`
- `/created_at_utc` · `required` · `'created_at_utc' is a required property`
- `/current_errors` · `required` · `'current_errors' is a required property`
- `/deployment_id` · `required` · `'deployment_id' is a required property`
- `/host` · `required` · `'host' is a required property`
- `/implementation_commit` · `required` · `'implementation_commit' is a required property`
- `/performance_raw_artifacts` · `required` · `'performance_raw_artifacts' is a required property`
- `/producer_agent` · `required` · `'producer_agent' is a required property`
- `/remaining_work` · `required` · `'remaining_work' is a required property`
- `/software` · `required` · `'software' is a required property`
- `/specification_manifest_sha256` · `required` · `'specification_manifest_sha256' is a required property`
- `/status` · `required` · `'status' is a required property`
- `/validation` · `required` · `'validation' is a required property`

### embedding_profile.schema.json

- `/stage2_and_stage3_rag_ram_ecc/embedding_profile` · `additionalProperties` · `Additional properties are not allowed ('canonical_dtype', 'derived_pg_dtype', 'derived_ram_dtype', 'dim', 'hf_revision', 'max_chars', 'model_safetensors_sha256', 'normalized_l2', 'overlap', 'tokenizer_json_sha256' were unexpected)`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/dimensions` · `required` · `'dimensions' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/distance` · `required` · `'distance' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/document_prefix` · `required` · `'document_prefix' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/dtype` · `required` · `'dtype' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/max_model_tokens` · `required` · `'max_model_tokens' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/max_segment_units` · `required` · `'max_segment_units' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/model_revision` · `required` · `'model_revision' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/normalization` · `required` · `'normalization' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/overlap_units` · `required` · `'overlap_units' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/preprocessing_sha256` · `required` · `'preprocessing_sha256' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/profile_id` · `required` · `'profile_id' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/purpose` · `required` · `'purpose' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/query_prefix` · `required` · `'query_prefix' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/split_unit` · `required` · `'split_unit' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/tokenizer_id` · `required` · `'tokenizer_id' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/tokenizer_revision` · `required` · `'tokenizer_revision' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/unicode_normalization` · `required` · `'unicode_normalization' is a required property`
- `/stage2_and_stage3_rag_ram_ecc/embedding_profile/weights_sha256` · `required` · `'weights_sha256' is a required property`

## Limites do próprio schema

O schema do recibo declara ser uma estrutura de evidência, não uma atestação independente. Seu status executed_passed depende de acceptance_stage e das evidências referidas. O documento estrutural não confere sozinho hashes externos, desigualdades entre contagens ou correspondência de estados por caso. O relatório técnico Markdown foi analisado como narrativa; não foi tratado como objeto JSON de um schema que ele não declara cumprir.

A separação canônico/derivados melhora a precisão do relato. A providência proposta é o produtor emitir uma representação compatível ou propor um novo contrato versionado, preservando o original e seu mapa de transformação. Nenhum campo foi preenchido por inferência nesta auditoria.
