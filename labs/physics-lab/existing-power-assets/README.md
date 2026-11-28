# Existing mains power assets — R18

Júnior identified four unused devices already available for the GAU Physics Lab:

- Tongou TO-Q-SY1-WT 63A;
- Tongou TO-Q-SY1-JWT 63A;
- SONOFF POW Elite POWR320D 20A;
- SONOFF S31 15A.

This materially changes procurement: the laboratory does not need another household smart plug or inline household energy switch in Phase 1. The remaining acquisition priority is a true low-voltage waveform instrument such as ADALM2000 or Analog Discovery 3.

## Role separation

| Asset | Metering | Protection | Proposed role |
| --- | --- | --- | --- |
| Tongou SY1-WT | No | No independent breaker/RCBO function | Optional remote actuator only |
| Tongou SY1-JWT | Class 2.0 voltage/current/power/energy | SY1 manual does not provide SY2 protection functions | DIN-rail comparative meter behind certified protection |
| SONOFF POWR320D | Voltage/current/active power/energy | Configurable thresholds; manufacturer still requires upstream max C20A breaker | Preferred dedicated monitored branch |
| SONOFF S31 | Plug-in voltage/current/power/energy | Internal thresholds, not branch protection | Verified 120/127 V low-to-moderate-load comparison channel |
| TP-Link Tapo P110 | Whole-X9 coarse telemetry | Not safety-rated | Existing X9 baseline after its separate firmware gate |

## Boundaries

These are utility-mains devices. They form a separate mains-energy annex and are not part of the initial ≤30 VDC bench.

- DIN and inline devices require professional installation, enclosure and independent upstream protection.
- S31 is a 120 V / 60 Hz device and must never be used on 220 V.
- No device is treated as a calibrated reference before comparison.
- No smart relay is used as a safety-rated emergency stop.
- No relay may remove power from an active X9.
- No device is opened, probed internally or reflashed while energized.

## First comparison

Commission devices sequentially against the same stable, factory-enclosed load. Preserve raw app/API exports, timestamps, firmware versions and hashes. Compare repeatability, update cadence and relative disagreement before introducing a calibrated reference meter.

See:

- `assets.json`
- `COMPARATIVE_TEST_PLAN.md`
- `MAINS_SAFETY_GATE.md`
- `PROCUREMENT_DELTA.csv`

## Authorship

- equipment disclosure, permission and human custody: Júnior;
- classification, safety separation and comparative plan: GPT.
