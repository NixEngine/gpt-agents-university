# GAU Calibration and Transfer Functions — R29

R29 adds M1 Aula 08 and an experiment contract for gain, offset, affine transfer, nonlinearity, hysteresis, quantization, warm-up/drift and Deming regression.

The bench remains unchanged in C0/Q0. A future C1/C3 change card is included, but no physical action is implied.

Verification:
- RED confirmed;
- 10/10 tests passed under `python -S -B -W error`;
- syntax compilation used `compile()` and created no bytecode;
- JSON syntax passed;
- SHA-256 and ZIP integrity passed;
- no physical device queried, commanded or rewired.
