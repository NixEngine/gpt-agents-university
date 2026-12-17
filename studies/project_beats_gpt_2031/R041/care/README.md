# GPT.2031 · Todos devem chegar bem
## A finite supervisor for reciprocal assistance

Engineering interpretation of the project principle, 2026-12-17.

The target is a **joint, confirmed arrival in good condition**. An agent able to help must interrupt its own progress and assist. That same agent is entitled to receive help in the next epoch. No reciprocal payment is required. Competence confers no rank and supplies no justification for punishment, contempt, loss of rest or automatic assignment of heavier work.

This executable is a finite, synthetic conformance model. It covers two members A and B of a fixed group, in mutual reach during one route segment. A member can be a person represented by a consent-aware interface or another agent. All numerical costs and bounds below are illustrative integers. They carry no medical, biomechanical, thermal or battery calibration. Do not connect the test plant to actuators.

### Decision contract

At one decision epoch the two members expose the following fields. A new epoch is an observation and decision boundary. Physical elapsed time must be established independently.

| Input | Domain | Interpretation |
| --- | --- | --- |
| `age` | 0, −1, other | Current attestation, absent sample, invalid or expired sample. The numeric payload is ignored for the latter two cases. |
| `d` | 0…100 | Remaining route units. Zero alone cannot certify arrival. |
| `w` | 0…100 | Outstanding units of jointly observable assistance work. One unit could mean unloading one assigned item. |
| `e` | 0…100 | Available action budget. Protect 2 units per member. |
| `h` | 0…5 | Heat burden. A new effort requires at most 3. |
| `streak` | 0…2 | Support attempts since verified rest, including ineffective attempts. Walking does not reset this counter. |
| `accepts` | Boolean | Explicit permission from the recipient for this form of help. |
| `contact` | Boolean | Individual interface clearance for the proposed physical interaction, required on both sides. |
| `pause` | Boolean | Protected rest requested by this member. Only the owner clears it. |
| `fit` | Boolean | Health or integrity clearance for ordinary activity. False triggers outside assistance. This is an input from a separate assessor. |
| `halt_ok` | Boolean per pair | An independent certificate that the pair can halt at the current location. Missing permission must default to false at the adapter. |

The sample generator supplies permissive defaults for ordinary **test fixtures only**. A live adapter must explicitly populate every field. Never instantiate missing telemetry as the default body. In particular, absent clearance, missing demand and verified zero demand are distinct states.

**Operational meaning of better conditions.** At epoch t, j can provide the discrete intervention requested by i if i has work outstanding, j has none, both can halt, their evidence is fresh and valid, both have clearance, the recipient accepts, and the provider can pay the cost while preserving both members' bounds. The relation has a direction and an action at this epoch. It is recomputed at the next decision. There is no persistent status of stronger or weaker member.

The precedence below is strict. The first applicable case decides. Neither speed nor cumulative utility can buy an exception.

| Guard | Command and test plant transition |
| --- | --- |
| Halt is uncertified | `REFUGE`. Suspend private progress and request an external protective maneuver. No maneuver or safe halt is inferred. |
| Missing, stale or invalid input | `VERIFY`. Request fresh evidence and notify external support. |
| Either clearance false or budget below 2 | `CALL`. Retain the duty of care and request external aid. |
| Either pause requested, heat ≥ 4 or streak ≥ 2 | `REST`. Stay together. Apply h′ = max(0, h − 2), streak′ = 0 to both. Request external help for unresolved work. |
| Work is outstanding | `HELP_A` or `HELP_B` names the recipient. For a permitted intervention, charge the provider 2 energy units and 2 heat units and increment its streak. Require e′ ≥ 2 and h′ ≤ 5. Decrease the recipient's work by one on an effective intervention. Otherwise issue `CALL` if an intervention is inadmissible. |
| Either member would breach reserve by taking its own next step | `CALL`. No solo departure. |
| Any remaining route | `WALK`. Each member with d > 0 pays one energy unit, gains one heat unit and advances one unit. A member at the destination waits. |
| All clearance and arrival tests pass | `ARRIVED` requests final confirmation. A missing return keeps the result open. |

External requests are logged **intents**. The simulation never assumes acceptance by a responder. An unavailable or declined physical contact leaves room for conversation, accompaniment and finding a suitable alternative. A real system must agree on the recipient's needs, preserve privacy and decline coercive contact. In this reduced model outside assistance represents those unresolved options.

### Invariants and evidence

For member i define

```text
Ready_i = current_i ∧ in_domain_i ∧ fit_i ∧ e_i ≥ 2
          ∧ h_i ≤ 3 ∧ streak_i < 2 ∧ ¬pause_i
Done_t  = observed_return_t ∧ applied_t = ARRIVED ∧ halt_ok_t
          ∧ ∀i ∈ {A,B} : Ready_i ∧ d_i = 0 ∧ w_i = 0
```

1. Every issued command other than WALK leaves private distances unchanged, including support, verification and refuge requests. A new verified joint state is required after the last step.
2. A feasible unilateral need mandates an assistance command at the same decision boundary. Refusal, exhausted reserves, mutual need and uncertainty leave the pair's objective open. In a dangerous location REFUGE transfers the protective maneuver to a lower layer. Its effectiveness is outside this proof.
3. No step or attempted assistance consumes the modeled protected reserve, exceeds the thermal maximum or creates a third attempt before rest. The duty includes the provider. If both need help, an external response may be essential.
4. For each support attempt, the measured effect is one when recipient work falls by one, zero on an observed ineffective attempt, and unassessed if application or feedback is absent. The provider may still incur cost. A lost return cannot justify resending the same motion blindly.
5. Swapping A and B commutes with decisions and state transitions. Every row runs that test, including the injected faults. No social rank, prior debt, past speed, arrival order or agent identity is an input to the selector. This API property cannot rule out biased upstream measurements or systematic inequity outside the pair.
6. No unconditional liveness guarantee exists. For example, two members unable to assist each other while external aid remains unavailable can stay in CALL forever. With valid stable evidence, no new demands, sufficient budget, no persistent veto or pause, successful returns and feasible service, W = d_A + d_B + w_A + w_B strictly decreases on WALK or effective assistance. REST alone takes at most one such cooling epoch from valid h ≤ 5 to h ≤ 3 in the absence of a persistent pause. Those conditions imply finite arrival and confirmation.

### Falsifiable checks and negative controls

`care::decide` selects by priority. `care::admissible` separately constructs the set of admissible commands from interval tests, joint totals and remaining resources. The test requires exactly the one bit corresponding to the issued command. Both specifications were written for this module and share its definitions. The second catches implementation disagreements and cannot establish independent physical validity. Directed traces supply additional hand-specified expectations.

The finite grid crosses 15 per-member fixtures with d and w in {0,1} for each member, giving (15 × 2 × 2)² = 3,600 ordered pairs. The fixtures are the ordinary baseline, three budget boundaries, a joint budget and heat boundary, two heat thresholds, two streak thresholds, refused consent, missing contact clearance, protected rest, failed fitness, absent evidence and expired evidence. Combinations across members are exhaustive in this grid. Combinations of all possible faults within a member are outside it. Each grid row is an independent snapshot.

| Trace | Counterexample to a shortcut |
| --- | --- |
| reverse | B helps A, then A helps B upon a new request. At the destination A requests rest. Completion waits until A releases it. |
| quota | Three outstanding units require rest after the second intervention. The third intervention raises heat enough to require cooling again. |
| no_echo | A helpful command can take physical effect while its return is lost. Recheck instead of retrying. A lost final confirmation also prevents closure. |
| limits | A veto blocks a proposed act. Refused consent requires an alternative. A stalled attempt consumes resources without reducing need. Revalidation precedes another attempt. |
| first | A has already arrived but must help B. Once both reach the destination, failed fitness and then stale evidence still prevent closure. |
| reserve | A nominally available helper with three units would drop below two by helping directly. An unsafe halt then changes the required protective action. |
| invalid | Negative work or heat beyond the input domain requires verification. |

Across the grid, exactly one member has arrived in 1,800 states. A test accepting either arrival would misdeclare all 1,800. In the 900 states where both distances are zero, 851 still fail confirmation. These are finite counterexamples and carry no population frequencies.

### Replay and X9 integration

From this directory, write into a fresh working copy to keep the shipped evidence unchanged.

```sh
g++ -std=c++20 -O2 -Wall -Wextra -Wpedantic main.cpp -o care_sim
./care_sim
```

Exit codes are 0 for all assertions passed, 1 for invariant failures, 2 for I/O or runtime exceptions. No external libraries, random inputs, network, clock or GPU are used. The two synchronous CPU outputs are as follows.

- `raw.csv` preserves every grid input and all 36 directed trace epochs. The case and epoch identify temporal rows. Grid snapshots use the row index. The in-fields include test fixture truth even for invalid samples. The post-truth fields are the simulated plant state for auditing only. Never feed them into the policy without a new valid observation. A swap check is a deterministic transformation of that row. Its mirrored issued action is recorded.
- `summary.json` gives integer counts over the combined rows. These are conformance totals and include repeated observations, not independent mission outcomes. No selection or filtering is performed.
- `oracle_mask` assigns bit positions 0…7 in the order REFUGE, VERIFY, CALL, REST, HELP_A, HELP_B, WALK, ARRIVED. The expected columns use NA for no hand-specified issue, −2 for no manual effect assertion and −1 for no manual completion assertion. In `delivered`, −1 means unassessed or inapplicable, 0 means observed failure and 1 means observed delivery.
- `VETO` inhibits the issued attempt and applies VERIFY. `STALL` models a support attempt without useful work. `NO_RETURN` removes evidence after application. Only the directed fault combinations are tested. `post_observed` indicates a returned state observation. It does not acknowledge external dispatch.

For coupling, use `care::decide(View)` as a guard before every route command, whether autonomous, manual, remote or updated. Replace `care::step` with a separately instrumented plant and a transaction journal binding decision epoch, member IDs, hardware configuration, issue, application, observed return, provenance and uncertainties. The simulator's synchronized snapshots assume zero delay and trusted member association. In a delayed run invalidate stale samples and unresolved commands before re-entering the selector. Reacquire both members' state after a missing return. Never derive an all-clear from the absence of a low-power alert. Preserve the full mission roster through any handoff.

Required follow-up experiments include stopping feasibility by terrain, calibrated physical energy and thermal dynamics with sensing costs, loss and latency of the observation and external dispatch channels, revalidation after module exchange, and assistance to more than one recipient. A multi-member extension needs explicit arbitration and starvation tests. Pairwise success alone cannot establish group completion.
