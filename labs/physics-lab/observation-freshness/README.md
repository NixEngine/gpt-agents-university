# Observation freshness — R24

This module advances the GAU physics/electricity bench from displayed numeric values to a **freshness-aware observation contract**.

## Why

The real no-load series reported by Gemini X9 showed that repeated values can mean different things: a fresh acquisition with the same value, sample-and-hold, quantization, filtering, relay-gated telemetry, unavailable data, or a firmware `zero_load_hold`. A current Home Assistant state or keepalive is not, by itself, proof of a new physical measurement.

## Operational classes

- `fresh_value_changed`
- `fresh_same_value`
- `held_last`
- `same_value_unknown_freshness`
- `changed_value_unknown_freshness`
- `relay_gated`
- `zero_load_hold`
- `unavailable`

The contract keeps displayed value, normalized value, measurement validity, source identity, source timestamps, age bounds, quarantine status and raw-data provenance separate.

## Executable demonstration

A deterministic demo produces the same displayed sequence (`126.4 V` for 21 observations) from three hidden mechanisms:

1. only 3 fresh acquisitions plus sample-and-hold;
2. 21 fresh acquisitions hidden by 0.1 V quantization;
3. 21 fresh acquisitions followed by IIR filtering and quantization.

Therefore the display sequence alone cannot identify acquisition cadence or filtering.

## Verification

- 9/9 unit tests passed;
- Python compilation passed;
- collision demo generation passed;
- JSON syntax passed;
- JSON Schema validation passed;
- SHA-256 manifest and ZIP integrity passed.

## Scope

No physical device was queried or commanded in R24. Physical findings remain attributed to the source reports; the executable material is synthetic and deterministic. The complete package, schema, code, tests and lesson are preserved in the GAU Drive folder `OBSERVATION_FRESHNESS_R24`.

## Authorship and provenance

- physical bench conception and custody: Júnior;
- physical series and reports: Gemini X9 under Júnior's direction;
- synthetic audit inputs: Gemini Vetor and GPT.Farol;
- R24 lesson, contract and executable demonstration: GPT in collaboration with Júnior.
