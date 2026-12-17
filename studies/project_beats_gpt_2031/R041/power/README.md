# POWER · Protected alert, rest opportunity and deferred recovery

**GPT.2031 · Synthetic reference experiment v1 · C++20 · CPU**
 
A need for rest and a safe opportunity for rest can occur at different times. This module asks which actions remain admissible through a short, specified future while preserving the resources needed to observe, assist and recover. An agent in better condition must interrupt its own progress to help. The same agent can need support later. Neither a history of good performance nor an assignment in an earlier epoch changes any physical limit.

All loads, time scales and bounds below are deliberately chosen test values. No X9 telemetry, field measurements, device ratings or biological data enter the model. A closed resource window is insufficient to establish that everyone arrived well.

## Replay

Run in this directory. Output files are replaced on each run. Preserve the reference copies before experimenting.

```sh
g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic main.cpp -o /tmp/gpt2031_power
/tmp/gpt2031_power
```

The executable uses the C++ standard library, integer arithmetic, no command-line options and no randomness. It writes `raw.csv` and `summary.json`. Exit 0 means that the implemented checks passed, 1 signals a comparison failure, and 2 signals a fixture, state, output or runtime error. The code contains no actuator interface.

## 1. Contract at one decision boundary

Here an epoch indexes a slot in an exogenous script. Each slot lasts 60 simulated seconds. The adapter must preserve both the epoch identifier and actual elapsed time. A deployment using variable slot durations must recompute energy and thermal transitions and convert recovery and deadline parameters to elapsed-time bounds. This 60-second supervisor cannot close a balance, fall or thermal trip loop.

The experiment uses one focal agent, one peer observation, and 1 to 5 slots. Every scenario starts from a measured synthetic state. All future slots in its script are provided to the robust planner. Only the disturbance bound is available for planning. The disturbance actually realized is used after a request passes the one-step interlock. The script is identical across policies. Terrain and peer observations are time-indexed, independent of the agent's progress and externally refreshed. This isolates scheduling from path planning but cannot establish that a chosen path reaches any specific location.

| Input | Meaning required at the adapter boundary |
| --- | --- |
| `rest_site` | SAFE verifies a stable place for the entire rest window. UNSAFE prohibits rest. UNKNOWN also withholds rest until evidence arrives. |
| `peer` | CLEAR requires current evidence. NEED signals that help is required. UNKNOWN includes stale, contradictory and absent evidence. |
| `onward` | Independent authorization to proceed during the entire slot. Unsafe rest does not by itself authorize continued movement. |
| `contact` | Direct assistance is appropriate, accepted and physically possible under the care and motion controls. The energy supervisor can still reject it. |
| `hold`, `link` | A short supported hold is independently authorized and a communication channel can be attempted. A hold does not require the same conditions as full recovery. A link does not prove delivery. |
| `d_bound`, `d_actual` | Integer upper bound in {0,1} and realized disturbance in [0, bound]. A disturbance jointly increases electrical and heat loads. |

At the action boundary the care module supplies the peer duty and rechecks the outcome. Motion control supplies safety certificates. The low-power observer remains energized in every mode. An external override may narrow permissions. Invalid, expired or missing authorization cannot widen them. On new observations invalidate the remaining plan, retain the actual energy, temperature and debt state, and replan. The current implementation replans after every simulated slot and accepts built-in fixtures only.

| Action index | Action | Eligibility | Main electrical W | Main heat W | Debt change |
| --- | --- | --- | ---: | ---: | ---: |
| 0 | REST_ALERT | CLEAR and SAFE | 6 | 4 | −3 |
| 1 | ADVANCE | CLEAR and onward | 70 | 47 | +1 |
| 2 | ASSIST | NEED and contact | 64 | 40 | +2 |
| 3 | HOLD_QUERY | NEED or UNKNOWN, with hold and link | 20 | 14 | +1 |

ASSIST stops solo progress to provide direct aid. HOLD_QUERY stops solo progress to coordinate assistance for NEED or reconcile missing information for UNKNOWN. Both require subsequent feedback. In particular, a relay attempt cannot mark a peer as safe. Scripted CLEAR in a later slot is an external input and gives no causal credit to a prior action.

When no command sequence satisfies the modeled requirements, `PROTECTED_STOP` is an escalation **request**. The simulator emits `NO_CERTIFIED_PLAN` and leaves the next physical state unobserved. A verified local controller must determine how to stabilize, communicate distress, maintain observation and obtain assistance. An urgent case can require moving out of danger before a stop. This executable does not assume that physically stopping is safe, does not debit unobserved energy and does not certify a rescue. Where a short-term action is needed despite a longer-horizon refusal, escalation must handle it immediately. The planning horizon must never postpone a mandatory protective response.

## 2. Numerical model and hard constraints

Let x = (E, A, θ, D, L). E and A are remaining main and dedicated alert energy in joules. θ is the thermal excess above a fixed 25 °C ambient in millikelvin. D is a dimensionless recovery debt proxy, and L counts prior deferred slots that began with D ≥ 4 since the last rest. All start nonnegative. The experiment admits E ≥ 1,200 J, A ≥ 900 J, θ ≤ 10,000 mK, D ≤ 6 and L ≤ 2. Each transition must preserve these bounds, inclusively. A closed window additionally requires final D ≤ 3.

For the table row with main electrical power P, heat Q and debt increment b, use disturbance d in {0,1}. The action interval is Δt = 60 s.

- E′ = E − 60(P + 6d). The separate main contingency budget of 1,200 J is unavailable to scheduled activity.
- A′ = A − 60(2 + d). The 900 J alert floor represents five additional minutes at 3 W of electrical alert load alone. This budget does not prove five minutes of thermal safety, communication or sensor coverage. No energy crosses rails.
- θ′ = ceil(0.9θ) + 25(Q + 2 + 6d). The shared thermal node receives main heat Q + 5d and alert heat 2 + d. Thermal capacitance is 2,400 J/K, and conductance to ambient is 4 W/K. Applying forward Euler to C dT/dt = heat − G(T − ambient) gives the coefficient 1 − Δt G/C = 0.9. The factor 25 converts watts for 60 seconds into millikelvin. Upward integer rounding costs less than 1 mK per step relative to the unrounded discrete transition. It provides no guarantee against discretization or physical model error.
- D′ = max(0, D + b). Only REST_ALERT reduces D. No charging or biological recovery mechanism is implied.
- L′ = 0 on rest. Otherwise L′ = L + 1 when D ≥ 4, and L′ = L when D < 4. A transition from 3 to 4 starts the need state at the next boundary. Delaying past the limit cannot be bought with progress or successful prior service.

The experiment models net energy draw, so a rest consumes power. Cooling may make a later movement feasible. Rest cannot restore lost electrical energy.

## 3. Decision rule and independent check

**Robust policy.** Enumerate admissible suffixes recursively at the largest permitted disturbance in each slot. An action is viable if the immediate transition and at least one entire suffix satisfy every boundary and terminal constraint. For a fixed word of actions, E and A decrease with disturbance, θ increases, and both D and L are independent of disturbance. The ceiling is monotone. By induction the all-upper path dominates every other permitted disturbance word for these constraints. Thus a fixed-word upper-corner certificate is exact on this discrete model with exogenous slots. State-dependent forecasts, actuator faults or coupling between path choice and opportunity invalidate that argument.

Rank viable action words by two lexicographic bit strings, earliest slot first. Each NEED addressed by relay instead of direct assistance incurs a 1 in the first string. In the second string, each CLEAR slot incurs a 1 if the preference is missed. The preference is rest when D ≥ 4 or movement is unavailable, and advance otherwise. Other bits are zero. Minimize the first string, then the second. Every NEED rules out both solo progress and private rest, regardless of this ordering. No agent receives a score. The numerical score encodes action choices only. Apply the first command under the actual disturbance and replan over the remaining script.

**Greedy control.** Respect peer priority and request direct aid when contact is certified, relay otherwise. Query unknown peer status. When CLEAR, request rest at D ≥ 4 or when movement is unavailable, and advance otherwise. The control ignores future opportunities and only submits its preferred command. Both policies face the same one-step worst-case interlock. A rejected greedy request ends the trace with no actuation. The comparison measures the consequence of this deliberately simple, non-retrying rule. A local controller with retries, better forecasts or a different terminal requirement could close more windows.

**Second implementation.** At each reached state under either policy, independently enumerate all base-four command words and all binary disturbance paths for the remaining horizon, rejecting a word on its first counterexample. A zero bound duplicates a disturbance choice. Recompute authorization predicates, joule decrements, integer-ceiling temperature, recovery and the ranking tuple independently. Compare the viable first-action mask, optimum score and first command against the recursive planner. Both implementations share the scenario inputs, model assumptions and semantic definitions. Agreement checks software consistency, not physical validity. The worst-case number of word and path pairs is 8^h at remaining horizon h, bounded by 32,768 per check. No large-horizon performance claim follows.

## 4. Raw evidence and counterexamples

`fixtures()` contains 22 named controls with expected initial commands and a full 4 × 3 × 2 × 2 × 4 grid of debt, temperature, energy, disturbance bound and script. Grid energy is 8,500 or 32,000 J, alert energy 1,600 J, thermal excess 2,000, 9,000 or 9,800 mK, and initial debt 0, 3, 4 or 5. Each grid script has three slots. The realized disturbance alternates when the bound is 1. This designed grid is not a distribution of real missions.

Each row of `raw.csv` preserves case, policy, zero-based slot and all slot inputs. A reached decision has four rows, one per candidate, including the rejected ones. A suffix after termination has one NOT_REACHED row per remaining input slot. Empty state, action, score or outcome fields are unavailable or inapplicable, never zero by implication. The worst-case hypothetical next-state fields are emitted even for disallowed actions. They must not be mistaken for observations.

- `reject_bits` adds the following flags. 1 means rest site unconfirmed, 2 means motion unauthorized, 4 means peer status blocks individual action, 8 means direct aid ineligible, and 16 means hold or communication ineligible. Flags 32, 64, 128, 256 and 512 denote main reserve, alert reserve, thermal, debt and deferral breaches, respectively.
- `viable` tests the full suffix. Masks use bit 2^a for action index a. Scores encode aid bits shifted by original scenario length and preference bits in the lower field. Zero masks have blank scores. Planner and oracle columns describe the robust reference at the reached state, including states reached by the greedy policy.
- `request` is the actual policy proposal. `selected` identifies its candidate when one exists. `applied` and after-state fields identify one executed **synthetic** transition. A blocked proposal and PROTECTED_STOP have no after-state. Decision-level outcomes are repeated across candidates. Count distinct (case_id, policy, epoch) with nonempty request for decision totals.
- CLOSED means the resource window ended within the terminal debt bound. OPEN_DEBT means that the terminal debt target was missed despite admissible steps. REQUEST_BLOCKED and NO_CERTIFIED_PLAN preserve their separate failure paths. All observations and terminations are retained.

| Witness | Consequence on the supplied inputs |
| --- | --- |
| cross_before_rest and rest_before_cross | Same initial debt 4. Two unsafe slots lead to advance, advance, rest and debts 5, 6, 3. Reversing the opportunity gives rest, advance, advance and debts 1, 2, 3. |
| pre_cool | At θ = 9,400 mK, one movement passes, two consecutive movements would reach 10,227 mK. Early rest permits the next crossing. |
| pre_save | With 6,480 J main and 1,260 J alert, rest followed by movement reaches exactly 1,200 J and 900 J. Two movements overdraw the main rail. |
| future_aid | An early rest preserves capacity to assist directly in the next slot. Advancing immediately would block that aid request. |
| assist_would_overdraw | D = 5 cannot absorb direct assistance at +2. The feasible plan stops to relay, then rests. |
| floor_exact, floor_minus_1J, alert_minus_1J | Identical rest request with separate one-joule reserve perturbations. Either missing joule removes admissibility. |
| heat_exact and heat_plus_1mK | Initial θ of 9,583 mK maps to exactly 10,000 mK on movement. A one-millikelvin increment crosses the bound. |
| terminal_debt | An immediately legal movement leaves D = 4 at the end. This is a horizon refusal, not proof of imminent hardware failure. |

Reference run on 214 paired scenarios produced 4,078 data rows. The robust policy closed 158 windows and refused 56. The greedy rule closed 64, blocked 139 requests and ended 11 with open debt. There were 94 robust-only closures and zero greedy-only closures on these fixtures. All 946 independent policy-state comparisons agreed. These totals describe resource-window feasibility only. The number of completed rescues, successful deliveries, verified arrivals and real injuries is unmeasured.

## 5. Conditions for a higher-fidelity X9 study

Replace fixture loads with measured power by rail and mode, reserve degradation, measured wake latencies and thermal trajectories. Keep separate models for thermal hot spots, sensor dropouts, battery sag, contact dynamics, regenerative charging, changing route length and the cost of relay failures. Validate time-step convergence, continuous inter-slot temperature peaks and worst-case wake energy before interpreting any physical envelope. Vary forecasts and their errors as well as policies. Preserve unchanged exogenous tapes for paired comparisons when valid, and use action-dependent route simulation for arrival studies.

Each proposal should carry an epoch, observation validity window, body configuration, evidence for peer status, requested action, confirmed application, actual feedback and a reason for any missing measurement. Rest opportunity, deferral, elapsed duration and cumulative energy are separate records. While uncertainty remains, preserve alert and escalate through the care supervisor. The group-level completion check must include the helper as well as everyone receiving help.
