# Revisão independente R037 — reprodução

`REVISAO_R037.md` contém o parecer e a matriz completa. Os25inputs, payload binário próprio, expectativas anteriores à execução e stdout/stderr/códigos de saída estão preservados. São casos sintéticos offline; não executam os efeitos representados nos eventos.

Requisitos: Python3 com biblioteca padrão. A cópia do validador e do contrato executados está em `vendor/`; não há dependência de arquivo externo para repetir os julgamentos.

Para repetir em novo destino, a partir desta pasta:

```bash
python run_review.py --output run_reproduction
```

O destino deve ser novo: a revisão se recusa a sobrescrever resultados. O comando inicia subprocessos Python para a CLI do validador; não cria uma nova campanha de pipes, transmissão ou atuação. Cada input está identificado em `EXPECTED_PRE_EXECUTION.json`.

`build_review_fixtures.py` documenta como foram construídos os fixtures; não é necessário executá-lo para reproduzir a revisão e não deve ser usado para substituir os originais preservados. Os dados completos já estão em `fixtures/` e `payload_independente.bin`.

O contrato inicial foi preservado em `vendor/CONTRATO_R037.md`. A qualificação posterior sobre orçamento de `retry_permit` está no parecer e no adendo do produtor, sem mudança do código julgado. O manifesto desta pasta exclui somente a si próprio e bytecode reprodutível.
