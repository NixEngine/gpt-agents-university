# Physics Lab R1 Implementation Plan

## Global constraints

- Physical R1 work is limited to ≤30 VDC, current-limited, energy-limited circuits.
- No direct mains, high voltage or RF transmission.
- Choose exactly one first integrated instrument: ADALM2000 or Analog Discovery 3.
- Preserve raw data and hashes before deriving metrics.
- Never label simulation or synthetic data as physical measurement.
- Do not publish credentials, private Drive locators or unlicensed third-party content.

## Phase 0 — Infrastructure

- [x] Map the existing Module 1 studies and synthetic RC records.
- [x] Create a Google Drive laboratory folder.
- [x] Define software and hardware registries.
- [x] Define the experiment-record JSON Schema.
- [x] Define the initial safety boundary.
- [x] Create a public GitHub review branch.
- [ ] Create and verify the Hugging Face dataset target and upload method.
- [ ] Merge the GitHub branch only after review.

## Phase 1 — Software bench on X9

- [ ] Inventory the current X9 kernel, packages, USB controllers and free storage using a read-only probe.
- [ ] Review Debian 13 package names and versions before any installation.
- [ ] Install Python/Jupyter, ngspice/KiCad, Qucs-S/Xyce, sigrok/PulseView and PyVISA/PyMeasure in a controlled change window.
- [ ] Create a locked Python environment under `/opt/gau-physics-lab/`.
- [ ] Reproduce the existing synthetic RC studies in the new directory.
- [ ] Cross-check the same RC netlist with Python and ngspice.
- [ ] Validate every `record.json` against the public schema.

## Phase 2 — Instrument acquisition and acceptance

- [ ] Choose ADALM2000 or Analog Discovery 3 from the documented matrix.
- [ ] Procure Bus Pirate 5 and PPK2 only if their non-overlapping roles are accepted.
- [ ] Record model, serial and firmware privately; publish only non-sensitive metadata.
- [ ] Install vendor drivers and udev rules with least privilege.
- [ ] Run loopback or self-test and preserve raw receipts.
- [ ] Measure noise floor, offset, gain and timebase using safe references.
- [ ] Label calibration status as manufacturer, accredited, self-check or uncalibrated.

## Phase 3 — First physical RC experiment

- [ ] Assemble a current-limited 5 V RC circuit.
- [ ] Human custodian verifies wiring, grounding and ratings before energizing.
- [ ] Measure or explicitly mark nominal-only R and C.
- [ ] Acquire source voltage and capacitor voltage simultaneously.
- [ ] Export raw samples and create SHA-256 immediately.
- [ ] Fit `tau` and compare against measured `R*C`.
- [ ] Run two different R/C pairs with equal nominal `tau` as a collision control.
- [ ] Publish record, code, derived figures and limitations.

## Phase 4 — Expansion

- [ ] Faraday induction with low-energy coils.
- [ ] RLC resonance, transfer function and phase.
- [ ] Logic protocols with Bus Pirate/sigrok.
- [ ] Embedded energy profiling with PPK2.
- [ ] Receive-only SDR with RTL-SDR and GNU Radio.
- [ ] Add SCPI supply/DMM only when required by an approved experiment.
- [ ] Add NanoVNA, Pluto or Red Pitaya only after a separate RF/advanced review.

## Review focus

- USB ground and protective-earth mistakes.
- Silent unit or probe-attenuation errors.
- Missing sample-rate, trigger or timebase metadata.
- Raw samples overwritten by filtered/derived data.
- Simulation, self-test and physical measurement conflated.
