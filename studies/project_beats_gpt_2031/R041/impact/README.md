# IMPACT v1 · Shell travel and assisted recovery

Synthetic regression for GPT.2031, C++20 CPU only. This is an independent fixture. No BODY output is required. All quantities are hypothetical. This model gives no injury limits, hardware dimensions for deployment, measured material properties or authorization to operate a robot.

## Replay

Run in a disposable copy of this directory. Existing output files are overwritten.

```sh
g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic main.cpp -o /tmp/gpt2031-impact
/tmp/gpt2031-impact
sha256sum raw.csv summary.json
```

A nonzero exit invalidates both outputs. The raw file contains 54 cases × (2 initial events + 65 compression samples + 1 terminal event + 6 independent review alternatives) = 3,996 rows. Decimal precision is 17 significant digits. Every case is retained including travel limits. The ODE solver uses eight internal RK4 substeps between recorded samples. Recompute substeps with the supplied code. No stochastic process is used.

## Load case and boundary

The BODY reference converts a vertical displacement to available gravitational energy. This separate **horizontal** test transfers all that hypothetical energy to an ideal lumped mass at the start of normal compression. The shell fixture has zero displacement and positive incoming speed. No gravity acts along the fixture axis during compression. It models a deliberately imposed energy input, without asserting that a particular loss of balance produces this load. No actual drop trajectory, friction, rotations, limb response, rebound, joint damage, contact area, plastic deformation or material fatigue are resolved.

| Frame, in summary order | Mass M (kg) | Center height h (m) | Input E (J) |
| --- | ---: | ---: | ---: |
| Initial, calves | 18 | (16 × 0.47 + 2 × 0.21)/18 | 42.56 |
| Adult, calves | 48 | (40 × 0.92 + 8 × 0.30)/48 | 290.28 |
| Adult, pelvis | 48 | (40 × 0.92 + 8 × 0.97)/48 | 342.84 |

For each frame, cross spring stiffness k ∈ {12,000, 40,000, 120,000} N/m, damping ratio ζ ∈ {0.10, 0.40, 0.65} in this order and available stroke L ∈ {0.06, 0.13} m. Compliance equals 1/k. Factors are synthetic. Each case starts from zero compression and v₀ = √(2E/M), where E = M × 9.80665 × (h − 0.20) J with SI inputs.

## Mechanics, events and oracle

For positive compression x and velocity v, the Kelvin–Voigt force is F = kx + cv, c = 2ζ√(Mk) N s/m. The fixture obeys Mx″ = −F. With ω = √(k/M), a = ζω and b = ω√(1−ζ²), all cases satisfy 0 < ζ < 1.

- x(t) = v₀ exp(−at) sin(bt)/b.
- v(t) = v₀ exp(−at) [cos(bt) − a sin(bt)/b].
- First unconstrained compression peak occurs at tₚ = arccos(ζ)/b. Let xₚ = x(tₚ).
- If xₚ ≥ L, stop at the first crossing x = L by 64 bisections on [0,tₚ]. Otherwise stop at tₚ. There is no extrapolation across an end stop.
- During compression F′ = (k − c²/M)v − ckx/M. If ζ ≥ 0.5 the maximum occurs at entry. Below this ratio, x/v increases monotonically up to tₚ, so there is one interior maximum or the recorded segment ends earlier. Bisection locates the zero of F′ or returns the endpoint. The force maximum is scoped to this segment. After bottoming out, the eventual peak is unknown.

Dissipation D(t) = E − Mv²/2 − kx²/2. An independent RK4 integration advances x′ = v, v′ = −F/M and D′ = cv². The solver must agree within 10⁻⁹ m, 10⁻⁸ m/s and 10⁻⁶ J. Its balance residual E − U − K − D must be smaller than 10⁻⁶ J in absolute value. Additional checks enforce monotone dissipation to 10⁻⁹ J, valid stroke and speed, endpoint conditions, positive and negative saturation fixtures, peak force versus sampled maximum within 0.1%, and all review outcomes. Sampled floating-point roundoff is retained. Both paths share model assumptions and the analytic terminal time.

Remaining kinetic energy at the stop still requires an explicit contact model. Elastic energy may drive rebound. A zero terminal velocity alone does not establish integrity or support.

## Event and recovery logic

1. Loss of balance revokes previous motion evidence and requests help. The CSV help flag means support remains required. A request has no implied acknowledgment.
2. During compression every motion permit is false. Saturation opens an unresolved end-stop event, even if later synthetic flags are positive. Preserve support, reassess the affected assembly and model the missing end-stop response before considering release.
3. Each terminal event forks into six **alternative** review records. The rows are a counterfactual truth table. No simulated collision automatically yields inspection, recovery or retest evidence.

| Record | Cumulative evidence supplied | Action for a case without saturation |
| --- | --- | --- |
| review_no_ack | None | Escalate missing acknowledgment |
| review_unknown | Help acknowledged | Retain support pending inspection |
| review_supported | Integrity inspection passed | Await assisted recovery |
| review_recovered | Assisted recovery completed | Await current equipment scope |
| review_reconfigured | Current scope supplied | Await fresh balance retest |
| review_passed | Fresh scoped retest passed | Allow only the scoped simulation |

Every permit requires all five evidence flags and absence of saturation. A helper can hand over support only with confirmed continuity. The real helper, communication loss and mutual handover dynamics are outside this fixture. A downstream simulator must supply those witnesses and confirm everyone's condition before declaring collective completion. Neither an injury nor a safe physical recovery is inferred here.

## Raw schema and results

The first 15 columns repeat the case ID, frame, mass, height, speed, energy input, k, ζ, c, stroke, free peak travel, segment duration, saturation, segment force peak and its time. The next 12 columns hold the sample index, seconds, exact x, v, F, elastic, kinetic and dissipated energies, numerical x, v, heat and signed balance residual. Empty sample fields are inapplicable event data. Final fields give record type, assessment, permit and support requirement. Count cases by case ID, compression by (case ID, index) and alternative reviews by (case ID, record).

The short stroke exhausted 13/27 cases, the longer 4/27. Counts by frame were 1, 7 and 9 out of 18 each. By increasing ζ they were 8, 6 and 3 out of 18 each. The 324 review branches produced 37 simulation-only permits. The largest remaining kinetic energy was 288.057 J. Maximum numerical balance discrepancy was 2.71 × 10⁻¹⁰ J.

At 48 kg with calf batteries, k = 40,000 N/m and L = 0.13 m, increasing ζ from 0.10 through 0.40 to 0.65 reduced maximum travel from 103.9 through 72.6 to 57.6 mm. Dissipation increased from 74.29 through 184.75 to 223.98 J while peak force moved from 4.24 through 4.16 to 6.26 kN. Increasing damping can therefore reduce travel while increasing entry force. Neither metric supplies a criterion of human safety.
