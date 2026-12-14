# Reprodução da revisão R031

A partir desta pasta, com a pasta irmã `../drenagem` íntegra, execute:

```bash
python review_dataset.py
python review_traces.py
python review_normalization.py
```

Os três scripts usam a biblioteca padrão Python e leem os artefatos preservados. Eles escrevem os respectivos JSONs de auditoria e a recontagem dos pares. A terceira auditoria espera o manifesto congelado do produtor e informa também diferenças lexicais que preservam valores decimais.

`cpp_harness.cpp` é o código do replay C++ local de três cenários. `CPP_REPLAY.csv` e `CPP_COMPARISON.json` preservam a saída e cada uma das 45 comparações, com referência, valor, diferença e tolerância. Esse harness inclui o modelo original compartilhado; não é uma implementação física independente.

`AUDIT_NORMALIZATION_FIRST_ATTEMPT.json` é histórico e não representa o estado final. `REVIEWER_CORRECTIONS.md` explica as duas correções do verificador.

A reprodução substitui derivados e, portanto, pode alterar hashes do manifesto da revisão. Preserve a edição recebida antes de executar.
