# GAU AC Power and Nonlinear Loads — R27

This package advances the GAU physics/electricity curriculum with a deterministic distinction between:

- RMS voltage/current;
- active and apparent power;
- nonactive and fundamental reactive power;
- total and displacement power factor;
- distortion factor;
- THD, crest factor and harmonic spectrum.

The executable collision shows that two different current spectra can share the same RMS, active power, apparent power, total PF, displacement PF, distortion factor and THD.

## Verification

- RED phase observed before implementation.
- 5/5 unit tests passed.
- Python compilation passed.
- deterministic demo generated;
- JSON syntax and JSON Schema validation passed;
- SHA-256 manifest and ZIP integrity passed.

No physical device was queried or commanded. The 24-hour zero-load baseline remains unchanged.
