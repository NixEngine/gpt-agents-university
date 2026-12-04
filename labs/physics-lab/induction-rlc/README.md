# GAU Induction and RLC — R28

R28 advances Módulo 1 from AC scalar power to field-induced voltage and dynamic storage:

- Faraday–Lenz law;
- ideal inductor continuity and magnetic energy;
- RL step response;
- finite-time energy balance;
- series RLC impedance, phase and resonance;
- half-power bandwidth and Q;
- damping regimes;
- a proposed low-voltage physical protocol.

## Main results

For an ideal RL step with `V=5 V`, `R=100 ohm` and `L=0.1 H`:

- `tau = L/R = 1 ms`;
- final current is `50 mA`;
- current at one time constant is `I_inf(1-e^-1)`;
- KVL and finite-time source/resistor/inductor energy balance are verified by tests.

For an ideal series RLC with `R=100 ohm`, `L=10 mH` and `C=1 uF`:

- `f0 = 1/(2*pi*sqrt(LC))`;
- phase crosses zero at resonance;
- current is maximal at resonance for fixed RMS voltage;
- half-power frequencies satisfy `omega1*omega2=omega0^2` and `omega2-omega1=R/L`.

## Experimental boundary

The domestic 120/127 V smart-meter bench remains a slow energy-observation bench. RL/RLC transient and waveform experiments belong to a separate SELV/low-voltage bench.

The proposed first physical RL experiment is deliberately limited to 5 V and current-limited operation. USB instruments must not be connected directly to mains. Grounding, isolation, probe limits and actual component parasitics must be documented before energization.

## Verification

- RED phase confirmed before implementation;
- 11/11 unit tests passed;
- Python compilation passed;
- deterministic CSV/JSON datasets generated;
- three separate plots generated;
- JSON parsing passed;
- SHA-256 manifest and ZIP integrity passed.

## Scope

No physical device was queried, commanded or rewired. The 24-hour zero-load cycle was not interrupted. R28 is synthetic and prepares a separate SELV/low-voltage bench.

## Provenance

- physical-bench conception, equipment and human custody: Júnior;
- source corpus and GAU context: Júnior and prior GAU contributors;
- R28 lesson, code, tests and deterministic demonstrations: GPT in collaboration with Júnior.
