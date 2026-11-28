# GAU Physics, Electricity and Electromagnetism Laboratory — R1

This entry begins the transition from numerical electricity studies to a real, scriptable laboratory connected to X9.

## Status

Implemented in R1:

- a staged software and instrument architecture;
- an initial low-voltage safety boundary;
- a machine-readable experiment-record contract;
- a procurement shortlist that avoids overlapping first purchases;
- a Debian 13 deployment plan;
- a Google Drive laboratory folder with the complete research package;
- a tested, read-only adapter for an existing Tapo P110 whole-X9 power-telemetry source;
- a mandatory firmware security gate before any P110 LAN query;
- an R18 inventory and comparison plan for four additional already-owned mains power devices.

Not yet performed:

- no package or driver was installed on X9;
- no laboratory instrument was purchased or newly connected by this work;
- the existing P110 has not yet been queried by GAU software;
- the Tongou and SONOFF devices have not been installed, paired or energized by the GAU;
- no circuit was energized for a GAU experiment;
- no instrument was calibrated;
- no physical sample was collected.

## Existing low-cadence telemetry asset

Júnior identified that X9 is already powered through a TP-Link Tapo P110 energy-monitoring smart plug. The public integration is intentionally read-only and contains no relay command. It can preserve coarse whole-system power and energy telemetry, but it is not an oscilloscope, a power-quality analyser, a calibrated meter, a UPS or a safety-rated emergency stop.

Private network addresses, MAC addresses, SSIDs, device IDs and credentials are not stored in the public repository. See [`labs/physics-lab/tapo-p110/`](labs/physics-lab/tapo-p110/).

## Firmware security gate

The reported P110 V1 firmware is `1.1.3 Build 240523`. TP-Link identifies `1.1.4 Build 260709` as the corrected version for CVE-2026-15314. The adapter refuses every LAN query until an explicit environment gate records confirmation of that fixed version or a newer official release. Offline fixtures remain usable while the gate is closed.

## Additional existing power assets — R18

Júnior also identified four unused devices already available:

- Tongou TO-Q-SY1-WT 63A;
- Tongou TO-Q-SY1-JWT 63A;
- SONOFF POW Elite POWR320D 20A;
- SONOFF S31 15A.

Their functions remain separate:

- **Tongou WT:** remote switching only; no metering and no independent breaker/RCBO role.
- **Tongou JWT:** Class 2.0 voltage/current/power/energy telemetry; it still remains behind certified upstream protection.
- **POWR320D:** preferred existing candidate for a dedicated monitored branch; SONOFF requires upstream maximum C20A protection.
- **S31:** plug-in 120/127 V comparison channel; never use on 220 V.

These devices form a mains-energy annex, not the initial ≤30 VDC laboratory. They are not oscilloscopes, power-quality analysers or calibrated references. See [`labs/physics-lab/existing-power-assets/`](labs/physics-lab/existing-power-assets/).

## Recommended first route

1. Update the existing P110 through the official Tapo application to firmware `1.1.4 Build 260709` or newer and record the confirmation.
2. Privately inventory the Tongou/SONOFF serials, firmware state, physical condition and restoration behavior; obtain electrician review before any wired commissioning.
3. Deploy the free software stack on X9: Python/Jupyter, KiCad/ngspice, Qucs-S/Xyce, sigrok/PulseView and PyVISA/PyMeasure.
4. Run the Tapo P110 preflight in read-only mode and characterize its cadence and repeatability without switching the relay.
5. Commission existing energy meters sequentially against one conservative factory-enclosed load; preserve raw exports and do not treat any unit as an absolute reference.
6. Validate the experiment schema using the existing synthetic RC work.
7. Select exactly one integrated USB laboratory:
   - **ADALM2000** for a lower-cost, open Linux/Python stack through Scopy and libm2k; or
   - **Analog Discovery 3** for the polished WaveForms ecosystem and SDK.
8. Add **Bus Pirate 5** for digital protocols and **Nordic PPK2** for low-power profiling only after their distinct roles are accepted.
9. Perform a current-limited 5 V RC transient experiment with immutable raw samples, SHA-256 hashes, instrument metadata and an analytical comparison.

## Initial safety scope

R1 is limited to logic-level and SELV circuits, no more than 30 VDC at the fixture, current-limited sources, energy-limited storage and receive-only RF. Direct mains, computer-PSU primary circuits, high voltage, high-energy batteries and RF transmission are outside scope.

Assume USB instrument ground is tied to X9 and protective earth unless the manufacturer explicitly documents isolation.

The smart power products remain sealed commercial mains devices. They must not be opened or used as internal mains test points. DIN and inline units require professional installation, enclosure and independent upstream protection. No smart relay may cut power to a running X9.

## Files

- [`labs/physics-lab/README.md`](labs/physics-lab/README.md)
- [`labs/physics-lab/IMPLEMENTATION_PLAN_R1.md`](labs/physics-lab/IMPLEMENTATION_PLAN_R1.md)
- [`labs/physics-lab/SAFETY.md`](labs/physics-lab/SAFETY.md)
- [`labs/physics-lab/experiment_record.schema.json`](labs/physics-lab/experiment_record.schema.json)
- [`labs/physics-lab/hardware_shortlist.json`](labs/physics-lab/hardware_shortlist.json)
- [`labs/physics-lab/tapo-p110/README.md`](labs/physics-lab/tapo-p110/README.md)
- [`labs/physics-lab/existing-power-assets/README.md`](labs/physics-lab/existing-power-assets/README.md)

## Authorship

- concept, permission, existing-asset insights and human custody: Júnior;
- research synthesis, data contracts, read-only adapter and R1/R18 infrastructure: GPT;
- earlier studies and contributions retain their original authorship.
