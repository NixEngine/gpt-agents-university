# Candidate GAU physical-test-bench assets — R19 clarification

## Supersession notice

This file supersedes the R18 interpretation that mixed already-owned energy devices with the separate X9 operating chain.

Júnior clarified that the equipment below is available **exclusively as candidate material for a standalone GAU physical test bench**. The existing X9 electrical chain remains separate and is not part of this fixture.

See [`../BENCH_BOUNDARIES.md`](../BENCH_BOUNDARIES.md).

## X9 infrastructure — outside this bench

Recorded privately:

`existing Tapo P110 → existing Intelbras ATTIV SENO 700 VA BI → X9 + Deco M5`

This chain is not to be reused as the supply, measurement chain or switching path of the lamp bench. X9 may still host networked control, logging and analysis software.

## Candidate GAU test-bench inventory

| Candidate asset | Available quantity | Possible function | Decision status |
| --- | ---: | --- | --- |
| Lamp sockets | 2 | Physical loads/fixtures | Ratings and construction still to be verified |
| Xiaomi Mi Smart LED Bulb Essential (White and Color), MJDPL01YL | 2 | E27, 9 W each, 220–240 V AC at 50/60 Hz, 2.4 GHz Wi-Fi | Native digital brightness via Xiaomi Home / Mi Home; no external dimmer. Fixture, pairing and Hubitat compatibility unverified |
| Tongou TO-Q-SY1-JWT | 1 | DIN-rail comparative energy meter/switch | Optional; professional installation required |
| SONOFF POW Elite POWR320D | 1 | Total branch energy meter/switch | Optional; professional installation and upstream protection required |
| SONOFF S31 | 1 | Inventory only | Excluded from all powered trials in this plan |
| SONOFF DUALR3 | 2 | Per-channel measurement and/or switching | Exact full-versus-Lite variants pending confirmation |
| Hubitat Elevation C-8 | 1 | Candidate local orchestration hub | Optional controller; compatibility depends on bulbs/devices |
| Tapo T315 + H100 | 1 pair | Ambient temperature/humidity observation | Candidate environmental channel |
| SmartThings V3 hub | 1 | Candidate secondary controller/observer | Optional; avoid simultaneous control conflicts |
| Intelbras ATTIV SENO 700 VA BI | Allocation unverified | Candidate continuity source for control infrastructure | A separate physical unit must be confirmed; never reuse the X9 UPS |
| Panamax MR4300 | 1 | Candidate surge-protected distribution boundary | Not selected. The manufacturer lists 120 V; the 140 ± 4 V cutoff does not qualify 127 V. Keep out until the manufacturer confirms compatibility of the exact revision with the intended supply and a qualified electrician verifies installation |

## Selection rule

Availability does not imply installation. For each experiment, the GAU chooses the smallest sufficient set of roles:

1. supply and certified protection;
2. one primary measurement path;
3. one lamp-control path;
4. environmental observation when relevant;
5. orchestration and logging.

Other meters, relays and hubs enter later as comparison variables, one at a time.

## Initial likely study classes

- command level versus reported lamp state;
- branch power versus total power;
- repeatability and update cadence of consumer meters;
- energy integration over bounded runs;
- two-lamp independent and combined states;
- command, acknowledgement, reported-state and measured-power latency;
- ambient temperature/humidity response;
- controller and network recovery after bounded faults.

These are proposals only. The [Xiaomi specification](https://www.mi.com/br/product/mi-led-smart-bulb-essential-white-and-color/specs/) and [exact-model manual](https://user-guide2024.cnbj1.mi-fds.com/user-guide2024/Russia/N/Mi%20Smart%20LED%20Bulb%20Essential%20%28White%20and%20Color%29%20User%20Manual.pdf) establish the bulb ratings and native control path, not the safety of the installed fixture. Hubitat discovery is a separate network milestone; neither discovery nor app-account setup establishes bulb pairing or integration.

## Boundaries

- This is a utility-mains annex, separate from the initial ≤30 VDC bench.
- It is also electrically separate from the X9 infrastructure chain.
- DIN and inline devices require professional installation, enclosure and independent upstream protection.
- No consumer device is treated as a calibrated reference before comparison.
- No smart relay is used as a safety-rated emergency stop.
- No device is opened, probed internally or reflashed while energized.
- Private IP addresses, MAC addresses, serial numbers, account identifiers, cloud/local keys and household topology remain outside public files.

## Procurement consequence

Defer household smart plugs, inline energy switches and hubs in Phase 1 while the GAU measurement path is qualified. The excluded S31 and the operating X9 P110 do not count as available GAU instruments. The remaining high-value acquisition is a true low-voltage waveform instrument such as ADALM2000 or Analog Discovery 3, plus any missing safe construction materials.

## Authorship

- bench-only purpose, available-equipment disclosure and human custody: Júnior;
- classification, selection rule and supersession note: GPT.
