# GAU Physics, Electricity and Electromagnetism Laboratory — R1

This entry begins the transition from numerical electricity studies to a real, scriptable laboratory **orchestrated and analysed by X9**. The GAU experimental bench is electrically independent from the operating X9 infrastructure bench.

## Authoritative bench separation

Júnior clarified that there are two distinct systems:

1. **X9 infrastructure bench:** existing Tapo P110 → Intelbras ATTIV SENO 700 VA BI → X9 and Deco M5.
2. **GAU physical test bench:** a separate assembly under construction for experiments with smart lamps, candidate meters, relays, hubs, environmental sensing, a separate UPS and a surge-protection device.

The first chain is not the electrical supply path for the second. X9 may host control, logging and analysis software over the network without becoming electrically part of the experimental fixture. See [`labs/physics-lab/BENCH_BOUNDARIES.md`](labs/physics-lab/BENCH_BOUNDARIES.md).

## Status

Implemented in R1:

- a staged software and instrument architecture;
- an initial low-voltage safety boundary;
- a machine-readable experiment-record contract;
- a procurement shortlist that avoids overlapping first purchases;
- a Debian 13 deployment plan;
- a Google Drive laboratory folder with the complete research package;
- a tested, read-only adapter for the existing X9 Tapo P110 telemetry source;
- a mandatory firmware security gate before any P110 LAN query;
- an inventory and comparison framework for candidate GAU test-bench assets;
- an explicit boundary separating the X9 operating chain from the GAU experimental bench.

Not yet performed:

- no package or driver was installed on X9;
- no laboratory instrument was purchased or newly connected by this work;
- the existing X9 P110 has not yet been queried by GAU software;
- candidate GAU-bench devices have not been installed, paired or energized by the GAU;
- the exact smart-bulb and DUALR3 variants remain to be identified;
- no circuit was energized for a GAU experiment;
- no instrument was calibrated;
- no physical sample was collected.

## X9 infrastructure telemetry — separate workstream

X9 is already powered through a TP-Link Tapo P110 and an Intelbras ATTIV SENO 700 VA BI, with the Deco M5 on another UPS output. The public P110 integration is intentionally read-only and contains no relay command. It can preserve coarse whole-system power and energy telemetry after its firmware-security gate is cleared.

This workstream is **not** the GAU lamp bench. The P110, X9 UPS and Deco are not to be rewired or inserted into the first lamp-bench topology.

Private network addresses, MAC addresses, SSIDs, device IDs and credentials are not stored in the public repository. See [`labs/physics-lab/tapo-p110/`](labs/physics-lab/tapo-p110/).

## Firmware security gate

The reported P110 V1 firmware is `1.1.3 Build 240523`. TP-Link identifies `1.1.4 Build 260709` as the corrected version for CVE-2026-15314. The adapter refuses every LAN query until an explicit environment gate records confirmation of that fixed version or a newer official release. Offline fixtures remain usable while the gate is closed.

## Candidate GAU physical test bench

Júnior made the following already-owned equipment available as **options**, not mandatory elements of one circuit:

- two lamp sockets;
- two colour-capable dimmable smart bulbs, exact models pending identification;
- one Tongou TO-Q-SY1-JWT metering rail switch;
- one SONOFF POW Elite POWR320D;
- one SONOFF S31;
- two SONOFF DUALR3 units, exact full-versus-Lite variants pending confirmation;
- one Hubitat Elevation C-8;
- one Tapo T315 with one Tapo H100 hub;
- one SmartThings V3 hub;
- one separate Intelbras ATTIV SENO 700 VA BI;
- one Panamax MR4300 Type 3 surge protective device.

The GAU will select the **smallest sufficient subset** for each approved experiment. Redundant devices enter later, one at a time, as comparison observers. Equipment availability never means all meters or relays should be placed in series.

See [`labs/physics-lab/existing-power-assets/`](labs/physics-lab/existing-power-assets/).

## Recommended next route

### X9 infrastructure, separately

1. Update the existing P110 through the official Tapo application to firmware `1.1.4 Build 260709` or newer and record the confirmation.
2. Run only the reviewed, read-only P110 preflight after the security gate is cleared.
3. Characterize cadence and repeatability without switching the relay.

### GAU experimental bench

1. Identify the exact two smart-bulb models, voltage, protocol and power ratings.
2. Confirm whether both SONOFF units are full DUALR3 variants rather than DUALR3 Lite.
3. Inventory socket ratings, cable, enclosure, strain relief, grounding, branch protection and manual disconnect.
4. Choose one supply/protection path and one primary measurement path; do not install every available device.
5. Commission the first version with conservative loads after professional inspection.
6. Preserve raw telemetry, wall-clock and monotonic timestamps, firmware versions and hashes.
7. Introduce additional meters or controllers only as one-variable-at-a-time comparisons.
8. Add a true low-voltage waveform instrument—ADALM2000 or Analog Discovery 3—when phase, transients and waveform capture are required.

## Initial safety scope

The low-voltage laboratory remains limited to logic-level and SELV circuits, no more than 30 VDC at the fixture, current-limited sources, energy-limited storage and receive-only RF.

The smart-lamp bench is a separate mains annex. Its powered parts require enclosure, independent certified protection, suitable wiring, manual disconnect and professional inspection. Smart relays, consumer meters, the UPS and the Panamax are not substitutes for branch protection or safety interlocks.

Assume USB instrument ground is tied to X9 and protective earth unless the manufacturer explicitly documents isolation. No experimental relay may remove power from X9, Deco or the control infrastructure.

## Files

- [`labs/physics-lab/BENCH_BOUNDARIES.md`](labs/physics-lab/BENCH_BOUNDARIES.md)
- [`labs/physics-lab/README.md`](labs/physics-lab/README.md)
- [`labs/physics-lab/IMPLEMENTATION_PLAN_R1.md`](labs/physics-lab/IMPLEMENTATION_PLAN_R1.md)
- [`labs/physics-lab/SAFETY.md`](labs/physics-lab/SAFETY.md)
- [`labs/physics-lab/experiment_record.schema.json`](labs/physics-lab/experiment_record.schema.json)
- [`labs/physics-lab/hardware_shortlist.json`](labs/physics-lab/hardware_shortlist.json)
- [`labs/physics-lab/tapo-p110/README.md`](labs/physics-lab/tapo-p110/README.md)
- [`labs/physics-lab/existing-power-assets/README.md`](labs/physics-lab/existing-power-assets/README.md)

## Authorship

- bench separation, equipment availability, permission and human custody: Júnior;
- research synthesis, formal boundaries, data contracts and R1 infrastructure: GPT;
- earlier studies and contributions retain their original authorship.
