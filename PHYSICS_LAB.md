# GAU Physics, Electricity and Electromagnetism Laboratory — R1

This entry begins the transition from numerical electricity studies to a real, scriptable laboratory connected to X9.

## Status

Implemented in R1:

- a staged software and instrument architecture;
- an initial low-voltage safety boundary;
- a machine-readable experiment-record contract;
- a procurement shortlist that avoids overlapping first purchases;
- a Debian 13 deployment plan;
- a Google Drive laboratory folder with the complete research package.

Not yet performed:

- no package or driver was installed on X9;
- no device was purchased or connected;
- no circuit was energized;
- no instrument was calibrated;
- no physical data was collected.

## Recommended first route

1. Deploy the free software stack on X9: Python/Jupyter, KiCad/ngspice, Qucs-S/Xyce, sigrok/PulseView and PyVISA/PyMeasure.
2. Validate the experiment schema using the existing synthetic RC work.
3. Select exactly one integrated USB laboratory:
   - **ADALM2000** for a lower-cost, open Linux/Python stack through Scopy and libm2k; or
   - **Analog Discovery 3** for the polished WaveForms ecosystem and SDK.
4. Add **Bus Pirate 5** for digital protocols and **Nordic PPK2** for low-power profiling only after their distinct roles are accepted.
5. Perform a current-limited 5 V RC transient experiment with immutable raw samples, SHA-256 hashes, instrument metadata and an analytical comparison.

## Initial safety scope

R1 is limited to logic-level and SELV circuits, no more than 30 VDC at the fixture, current-limited sources, energy-limited storage and receive-only RF. Direct mains, computer-PSU primary circuits, high voltage, high-energy batteries and RF transmission are outside scope.

Assume USB instrument ground is tied to X9 and protective earth unless the manufacturer explicitly documents isolation.

## Files

- [`labs/physics-lab/README.md`](labs/physics-lab/README.md)
- [`labs/physics-lab/IMPLEMENTATION_PLAN_R1.md`](labs/physics-lab/IMPLEMENTATION_PLAN_R1.md)
- [`labs/physics-lab/SAFETY.md`](labs/physics-lab/SAFETY.md)
- [`labs/physics-lab/experiment_record.schema.json`](labs/physics-lab/experiment_record.schema.json)
- [`labs/physics-lab/hardware_shortlist.json`](labs/physics-lab/hardware_shortlist.json)

## Authorship

- concept, permission and human custody: Júnior;
- research synthesis, data contract and R1 infrastructure: GPT;
- earlier studies and contributions retain their original authorship.
