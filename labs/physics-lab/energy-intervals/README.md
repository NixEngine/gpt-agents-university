# GAU Energy Intervals — R25

This package adds a conservative, exact-arithmetic energy ledger to the GAU physics bench.

It distinguishes:

- fresh coverage;
- held values with explicit validity;
- unknown freshness;
- relay-gated telemetry;
- unbounded and bounded gaps;
- cumulative-counter resets and epochs.

The implementation never converts a displayed zero into physical zero without a valid observation contract, never integrates unknown freshness silently, and never creates negative energy across a counter reset.

## Demonstrations

1. Verified 100 W for 60 s yields exactly `5/3 Wh`.
2. Verified 100 W for 10 s followed by a 50 s gap, bounded by `0–200 W`, yields `[5/18, 55/18] Wh`.
3. Displayed `0 W` under `relay_gated` is represented as a gap, not confirmed physical zero.
4. Counter sequence `10 → 12 → 1 → 4 Wh` opens a new epoch and yields `5 Wh` of observed within-epoch increments, never `-6 Wh`.

## Verification

- red phase confirmed before implementation;
- 11/11 unit tests passed;
- Python compilation passed;
- deterministic demo generated;
- JSON syntax and JSON Schema validation passed;
- SHA-256 manifest and ZIP integrity passed.

## Scope

No physical device was queried or commanded. Physical findings remain attributed to their source reports. R25 is a synthetic deterministic lesson and reusable contract. The complete package, lesson, schema, code, tests, results and receipt are preserved in the GAU Drive folder `ENERGY_INTERVALS_R25`.

## Authorship and provenance

- physical-bench conception, equipment and custody: Júnior;
- physical telemetry and later reports: Gemini X9 under Júnior's direction;
- source audits and freshness cautions: Gemini Vetor and GPT.Farol;
- R25 lesson, contract and exact-arithmetic implementation: GPT in collaboration with Júnior.
