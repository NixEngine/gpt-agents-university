# BODY v1 · Learning with changing morphology

**GPT.2031 · Simulation study for X9 · C++20 · CPU · physical_confirmation = false**

**Question.** During assisted balance calibration, how do the schedule of body changes and the initial motor estimate interact? Does a previously verified action remain within the same limits after moving a battery? Which observed state justifies another attempt?

**Scope.** This is a synthetic sagittal balance fixture. Each trial begins in a specified state with a virtual support available. No gait, real deployment, unattended release, human injury threshold or biological developmental law is inferred. The participants in the comparison are parameter settings. A result belongs to a motion in its current context. It conveys no rank, merit, entitlement to care or imposed workload.

## 1. Reproduce

Run in a disposable copy of this directory. The binary overwrites the two outputs. Preserve the source bundle and its hashes.

```sh
g++ -std=c++20 -Wall -Wextra -Wpedantic -O2 main.cpp -o /tmp/gpt2031-body
/tmp/gpt2031-body
sha256sum raw.csv summary.json
```

The standard library suffices. A nonzero exit invalidates the output pair. Use the default floating-point environment without fast-math. Decimal results carry 17 significant digits. Repeating with the same toolchain is deterministic. Across different math libraries, compare keys, decisions and tolerances as well as hashes. The CSV is the unfiltered record of all simulated attempts. The JSON consists of derived slices that overlap. Do not sum slices.

## 2. Experimental design

Each schedule receives the same three initial velocity gains (0.21, 0.26 and 0.31 s), zero initial bias and three synthetic noise streams (seeds 1, 2 and 3). Every combination runs eight blocks with 24 trials each. Total = 3 schedules × 3 priors × 3 seeds × 8 blocks × 24 = **5,184**. The paired runs share probe order and teacher noise. The seeds provide replay controls rather than independent biological samples. No missing or failed attempt is dropped.

| Block | Fixed adult step | Gradual step | Abrupt step | Pack | Purpose |
| --- | ---: | ---: | ---: | --- | --- |
| 0 | 4 | 0 | 0 | Calves | First exposure |
| 1 | 4 | 1 | 0 | Calves | Adaptation |
| 2 | 4 | 2 | 4 | Calves | Abrupt change in one branch |
| 3 | 4 | 3 | 4 | Calves | Adaptation |
| 4 | 4 | 4 | 4 | Calves | First common adult frame |
| 5 | 4 | 4 | 4 | Calves | Adult baseline |
| 6 | 4 | 4 | 4 | Pelvis | Reposition the same mass |
| 7 | 4 | 4 | 4 | Pelvis | Replay and update |

Every block has three ordered phases, each with eight attempts. In **pre**, probe the incoming frozen controller. In **learn**, perform eight assisted updates. In **post**, test the updated frozen controller. Each group uses the Cartesian product of both signs of position and both signs of two speed magnitudes. The trial index within the phase is k = 0…7. Position is negative at even k, velocity is positive for k modulo 4 less than 2, and speed magnitude increases at k = 4.

| Phase | Absolute trunk displacement (m) | Absolute velocities (m/s) | Updates |
| --- | ---: | --- | ---: |
| pre, post | 0.020 | 0.110, 0.285 | 0 |
| learn | 0.022 | 0.180, 0.300 | 8 |

The timetable is a controlled experimental intervention. All transitions occur inside an assisted simulator even when evidence is insufficient. Post checks are fixed regression probes with no gradient updates. They cannot establish generalization to novel terrain. Block 7 pre replays the previous frozen controller without noise or time-dependent forgetting. Equal budgets guarantee equal counts of updates. Schedules differ in adult exposure, morphology, mass and height, so this protocol does not identify the separate causal effect of leg length.

## 3. Dynamics and units

Coordinates are sagittal. Positive x is forward. Height is measured from the ground. Set s = step / 4. Chassis mass is 16 + 24s kg and battery mass is 2 + 6s kg. Chassis height is 0.47 + 0.45s m. The battery is represented by one equivalent mass, at (0, 0.21 + 0.09s) m relative to the chassis horizontal reference and the ground until block 6. It then moves to (−0.21, 0.97) m. These are test parameters. They do not specify hardware.

For chassis mass C, pack mass B, chassis height H and pack coordinates (X,Z),

- M = C + B, h = (CH + BZ) / M, d = BX / M.
- Initial mass center x₀ = q + d, with observed trunk position q and initial velocity v.
- Constant gravity g = 9.80665 m/s², ω = √(g/h) in s⁻¹ and horizon T = 0.20 s.
- A support command u is limited to a fixed rail [−0.145, +0.145] m. The applied position is a = clip(u). Rail clipping always fails the test.

The fixture enforces a constant-height linear inverted pendulum, x″ = ω²(x − a), throughout one probe. Defining c = x + x′/ω gives c′ = ω(c − a). Consequently the terminal divergent component relative to the applied support is

```text
e(T) = (q + d + v / ω − a) exp(ωT)   [m]
```

The exact zero-residual command is c₀. A passing probe requires |e(T)| ≤ 0.020 m and no clipping. The 20 mm band is a chosen regression threshold. Even 1 mm of residual grows over a longer interval with constant support. A passing result only concerns T. No inference of asymptotic balance is permitted. A lower h increases ω and the amplification factor. Lowering the body can therefore reduce gravitational exposure while making a control error grow faster.

For a hypothetical vertical descent of the mass center to 0.20 m the available change in gravitational potential energy is E = Mg(h − 0.20 m) in joules. This counterfactual is computed on **every** trial, including passes. It measures neither observed falls nor dissipated impact energy. There is no contact model, structural deformation, protective motion, injury model or collision in this fixture. Averages cannot be interpreted as expected harm or accumulated battery consumption.

## 4. Transfer, self-calibration and evidence

A synthetic learner preserves two parameters between blocks, horizontal bias b in m and gain K in s. The emitted command is u = q + b + Kv. The learner receives no true height or battery coordinates as policy inputs. In learning trials only, an instrumented simulation teacher supplies y = c₀ + η after the attempt. The teacher has privileged state. Hardware would require a separately validated estimation channel.

Set z = v / (0.30 m/s), D = 0.52(y − u)/(1 + z²). Then b ← b + D and K ← K + Dz / (0.30 m/s). The update uses the emitted command even when the actual actuator clips. Clipping remains recorded. Each change increments the policy revision. For each training sample the unsigned 32-bit state becomes (1664525 × state + 1013904223) modulo 2³². Noise in metres is 0.003 × (2 × floor(state / 256) / 16777215 − 1). Each paired run resets the state to its seed.

**Confidence is scoped evidence.** Each action requires a matching body frame, unchanged controller revision and a complete frozen check with all eight probes passing. The scope here also fixes the motion family, sensor model, rail, T and tolerance. A change of step or pack resets the evidence before the next command. A parameter update clears the old evidence. These events preserve the learned b and K. A controller can thus reuse useful knowledge while withholding a claim that has lost its basis. No general score of the agent is computed. If the next action lies outside the box, prior coverage is inapplicable. The first seven successful probes cannot create a new permit.

For the idealized frozen model, the outer four probes are all corners of the rectangle |q| ≤ 0.020 m, |v| ≤ 0.285 m/s. The command is affine, so each interior value is a convex combination of its corner values. If the rail is respected at every corner it is respected throughout. The residual then also becomes affine, with extrema at corners. This proves coverage in real arithmetic for that rectangle under the fixture assumptions. The additional four lower-speed probes test implementation consistency. Floating-point arithmetic is checked numerically, without interval certification. Noise in deployment, restricted ground friction, unmodeled delay and changing kinematics invalidate this argument.

## 5. Oracles, failure modes and results

The executable also advances (x,v) using explicit fourth-order Runge–Kutta for 96 equal substeps. It computes the final residual from the state and requires an absolute difference ≤ 10⁻⁹ m from the analytic formula with identical pass/fail decisions on every attempt. Both solvers share the model and parameters, so agreement tests computation, not physical adequacy. Additional checks cover frame changes, stale permits, equal update counts, invalidation at the swap, nontrivial transfer error, improvement after correction and frozen replay. The last three are regression expectations for this numerical fixture. When changing constants for an experiment, report changes in these assertions separately from solver disagreements.

The recorded run had a maximum discrepancy of 5.20 × 10⁻¹² m. Counts below retain all pre, learn and post trials for blocks 0–3. Each prior contributes 288 probes per schedule. The final column covers the common adult frame at block 5 post only.

| Schedule | Outside, 0.21 s | Outside, 0.26 s | Outside, 0.31 s | Outside / 864 | Mean conditional E (J) | Adult outside / 72 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed adult | 24 | 0 | 0 | 24 | 290.277 | 0 |
| Gradual | 0 | 21 | 41 | 62 | 118.078 | 0 |
| Abrupt | 22 | 42 | 62 | 126 | 166.419 | 0 |

The ranking of **strategies** changes with the prior. The shortest gain favors gradual growth. At 0.31 s, the adult fixture begins near its target gain and the shorter body does not. A universal advantage of gradual growth is unsupported. Mean conditional energy follows the imposed geometry and mass. No claim of fewer real-world falls follows.

The battery shift at 48 kg changes h from 0.81667 to 0.92833 m and d from 0 to −0.035 m. All 27 incoming permits expire. Applying the old model in assisted probes fails 216/216 pre checks. After eight training updates per run, 0/216 post checks fail and all 27 scopes regain coverage. The replay has 216/216 previously covered probes. The learning trials remain visible, including all 27 rail clips in the full dataset. Excluding learning from a post-calibration claim cannot erase its cost.

## 6. Data contract

One record is identified by (schedule, initial_gain_s, seed, block, phase, k). The monotonic trial number is a serialization index. An unrelated run never inherits evidence, even if its revision integers match.

| Fields | Interpretation |
| --- | --- |
| trial, schedule, initial_gain_s, seed, block, stage, step, pack, frame_revision, phase, k | Order, paired run, current arrangement and experiment phase. Frame revisions start at 1 within each run. |
| mass_kg, h_m, d_m, conditional_drop_J | True fixture state and counterfactual potential difference. |
| q_m, v_m_s, rev_in, bias_in_m, gain_in_s, permit_before | Observed inputs and revision-specific scope at command time. Training is always assisted and out of scope. |
| command_m, applied_m, rail_clipped | Emitted and applied support position plus saturation flag. |
| xT_rk_m, vT_rk_m_s, error_m, error_rk_m, oracle_delta_m, pass | Observed numerical terminal state, analytic and numerical residuals, absolute discrepancy and individual decision. |
| teacher_noise_m, teacher_m | Simulated feedback. Empty for frozen evaluation, zero is a valid value. |
| rev_out, bias_out_m, gain_out_s, covered_count, permit_after | Next policy state. Coverage count is the number passing so far in this probe set, empty for learning. Permit refers to this frame, policy and rectangle only. |

Summary keys per schedule are all, acquire_all (blocks 0–3), adult_post (5 post), swap_pre (6 pre), swap_post (6 post) and swap_pre_replay (7 pre). Each provides sample count, violations, clips, already-covered probes, mean and peak absolute residual and mean conditional E. Remaining counters count full paired runs. None of the coverage counts estimates a population probability.

## 7. X9 integration and next falsifiers

Use this fixture as a low-cost regression before running articulated models. Do not issue live actuator commands from the permit flag. A downstream simulator should bind evidence to the full hardware and software configuration, sensor validity, assistance mode, body loading, surface, time horizon and controller identity. Missing or stale evidence triggers supported reassessment. A helper must be able to pause and exchange roles. A task remains open if anyone still needs support. Safe retreat, help, rest and further opportunities to learn remain available independent of the motion record.

For a subsequent articulated run, separate height, mass and stiffness interventions. Compare both equal total update counts and equal adult exposure. Introduce physical foot shapes, friction, reversible joint compliance, allowed torque, sensor delay, breakfall maneuvers and controlled recovery in simulation. Measure first contact, peak loads, recovery time and support needs separately. Hold out unobserved payloads and terrains before broadening the validity domain. Evidence-driven progression in that stage should require repeatable safe stopping and recovery with assistance available. These tests are proposed and have not been executed here.

### Optional independent audit

The following Python 3 standard-library script checks every numerical state against the hyperbolic solution, verifies command continuity and common noise, and recomputes the aggregate slices from the CSV. It is optional for C++ execution. Run from this directory with assertions enabled.

```python
from pathlib import Path
import csv,json,math
from collections import defaultdict
data=list(csv.DictReader(Path('raw.csv').open()))
assert len(data)==5184 and all(len(x)==37 and None not in x for x in data)
grouped=defaultdict(list)
for i,r in enumerate(data):
 assert int(r['trial'])==i+1
 w=math.sqrt(9.80665/float(r['h_m']))
 x=float(r["q_m"])+float(r["d_m"])
 u=float(r["applied_m"])
 v=float(r["v_m_s"])
 x2=u+(x-u)*math.cosh(w*.2)+(v/w)*math.sinh(w*.2)
 v2=w*(x-u)*math.sinh(w*.2)+v*math.cosh(w*.2)
 assert abs(x2-float(r["xT_rk_m"]))<1e-10
 assert abs(v2-float(r["vT_rk_m_s"]))<1e-10
 assert float(r['pass'])==int((abs(x2+v2/w-u)<=.02) and (r['rail_clipped']=='0'))
 assert (r['teacher_m']=='')==(r['phase']!='learn') and (r['teacher_noise_m']=='')==(r['phase']!='learn')
 grouped[(r['schedule'],r['initial_gain_s'],r['seed'])].append(r)
assert len(grouped)==27
for (s,prior,rep),rows in grouped.items():
 assert len(rows)==192
 assert [r['teacher_noise_m'] for r in rows]==[r['teacher_noise_m'] for r in grouped[('fixed_adult',prior,rep)]]
 assert all(left['rev_out']==right['rev_in'] and left['bias_out_m']==right['bias_in_m'] and left['gain_out_s']==right['gain_in_s'] for left,right in zip(rows,rows[1:]))
 assert all(r["permit_before"]=="0" for r in rows if r["block"]=="6" and r["phase"]=="pre")
 assert all(r["permit_before"]=="1" for r in rows if r["block"]=="7" and r["phase"]=="pre")
summary=json.loads(Path("summary.json").read_text())
for s in summary['schedules']:
 for key,f in [('all',lambda r: True), ('acquire_all',lambda r: int(r['block'])<4), ('adult_post',lambda r: r['block']=='5' and r['phase']=='post'), ('swap_pre',lambda r: r['block']=='6' and r['phase']=='pre'), ('swap_post',lambda r: r['block']=='6' and r['phase']=='post'), ('swap_pre_replay',lambda r: r['block']=='7' and r['phase']=='pre')]:
  rows=[r for r in data if r['schedule']==s and f(r)]
  entry=summary['schedules'][s][key]
  assert len(rows)==entry['n']
  assert sum(r["pass"]=='0' for r in rows)==entry['outside_envelope']
  assert sum(r["rail_clipped"]=='1' for r in rows)==entry['rail_clips']
  assert sum(r["permit_before"]=='1' for r in rows)==entry['covered_on_entry']
  assert math.isclose(sum(abs(float(r['error_m'])) for r in rows)/len(rows),entry['mean_abs_error_m'],abs_tol=1e-14)
  assert math.isclose(sum(float(r['conditional_drop_J']) for r in rows)/len(rows),entry['mean_conditional_drop_J'],abs_tol=1e-10)
print('5,184 individual states, 27 runs, all summary slices independently verified')
for s in summary['schedules']:
 for prior in [.21,.26,.31]:
  rows=[r for r in data if r['schedule']==s and float(r['initial_gain_s'])==prior and int(r['block'])<4]
  print(s,prior,sum(r["pass"]=='0' for r in rows),len(rows))
```
