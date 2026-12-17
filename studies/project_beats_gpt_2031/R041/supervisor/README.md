# R041 · Decision and update contract v1.0

**Scope.** The C++20 function `r41::policy(Input)` computes a proposal from a snapshot. The public CSV is a batch of independent snapshots. It neither writes to a device nor grants control authority. The Python oracle uses a disjoint admissible set for action and a separate mapping for modes. It shares the requirements with the implementation. A match can coexist with a specification error, as the early tables demonstrate.

## 1. Objective and order

Let M be the fixed membership for the mission. Each member i exposes arrival, condition, observation age, unresolved needs and available means to assist. Keep historical observations. Recompute availability from current conditions. Treat each missing observation as unknown. When someone needs help, ordinary individual advancement is suspended. If direct support is not currently admissible, request help and retain the open need. A protective interruption must preserve the request. The strongest member can request a pause.

For a finite snapshot the stricter mission-level predicate is

$$
C(t)=S_{dest}(t)\wedge \bigwedge_{i\in M}
   [A_i(t)\wedge W_i(t)\wedge F_i(t)\wedge \neg U_i(t)].
$$

Here S is verified suitability of the destination for recovery, A is reached, W is within the applicable condition envelope, F is current, comparable and consistent evidence and U is outstanding care including missing return or requested rest. Use three-valued conjunction with FALSE dominant over UNKNOWN. Only TRUE permits terminal acknowledgment. With changing membership, require an explicit reconciled roster transition. Loss of the least visible member can never lower the denominator. Unknown or empty roster yields UNKNOWN. The executable care model implements the two-member reduction with its own narrower condition envelope. In the supervisor `group_ok` is the *candidate* result of a prior group check. The supervisor applies additional vetoes. Never turn arrival, termination of a planning horizon or a request for relay into confirmation of well-being.

Priority within a decision is lexicographic. First preserve the physical interlocks and the ability to raise the alarm. Then prevent abandonment and organize support, keeping rest and refusal available. Then choose among remaining admissible actions for recovery and progress. Performance, energy and time comparisons only apply within that admissible set. A large scalar reward cannot buy an exception. No input carries a worker score, generosity score, ranking, merit, debt owed to another agent or identity-based claim to preference. Long-term dispatch fairness requires a separate audit of repeated assignments.

The reference checks **safety predicates**, including no known need with private progress. It cannot establish unconditional eventual arrival. An unresponsive peer, actuator failure, refusal, or an exhausted pair with no external aid may leave the mission open indefinitely. A deployment must retain the cause, last confirmed contact, next escalation path and the observed result of escalation. Neither silent disappearance nor forced contact is a repair.

## 2. Input, command and return

CSV uses ASCII enum codes and integer fields. The replay parser accepts the exact header in `replay.cpp`, sequential row IDs 1…100000 and LF endings. Missing or out-of-domain data abort the batch. An adapter should map uncertain evidence explicitly before serialization.

| Field | Values and semantics |
| --- | --- |
| context | 0 terrain ahead, 1 companion or dependent care, 2 self-preservation under high exposure |
| peer | 0 clear, 1 known need, 2 unresolved observations or missing confirmation. If facts conflict upstream, retain each need, inhibit contact and escalate. |
| alert | 0 clear, 1 provisional trip, 2 protective trip, 3 degraded sensor |
| budget | Admissibility summary for this snapshot. 0 no admissible motion plan, 1 no direct support budget, 2 support budget available. Physical release must also check the exact action mask and horizon. |
| rest_due, rest_site | Soft recovery demand and confirmed opportunity for the full rest, respectively. Hard debt or heat excess instead revokes the plan. |
| certificate | Relevant body, load, estimator, task and controller all current. A sensor or motor reconfiguration potentially invalidates only the affected scope. |
| contact | Joint contact clearance including acceptance. Zero includes refusal. |
| stop_safe | Stable short hold admissible. Loss invokes external protection or a refuge request. This is distinct from suitability for extended rest. |
| group_ok | Joint candidate, independent of the added recovery, pause and hazard checks. |
| request | 0 autonomous selection, 1 manual stop, 2 manual forward request, 3 protected pause. The autonomy baseline advances when clear, so a forward request can have identical output. |
| source | 0 no modification, 1 on-site update, 2 remote update, 3 physical module change |
| checks | Bit mask 0…63, ordered from least significant bit as authority, integrity and freshness, compatibility, preserved principle, rollback readiness, self-test |
| quiet | Prior consecutive clear samples capped at two. Reset on alarm. |
| ready | Isolated, stationary service state verified independently |
| saturated | Optional cognitive work over budget. Protected control, sentinel and escalation have independent reservations in the design. These reservations remain to be measured. |

The alert condition combines nonzero alert, unresolved/needed support, zero motion budget or loss of short hold. The next quiet counter is 0 on alarm and min(2,q+1) otherwise. This counter is a **sample count**, never an implicit elapsed duration. Vigilance is high on alarm, incomplete quiet count or self-preservation context, low for other rest and normal otherwise. Optional compute goes to standby during rest, saturation or absent budget. Priority shares for terrain, companion, self and background are integer percentages. The selected focus gets 50, the other two get 20 each and background retains 10. Known demand or dependent care without a protective trip selects companion subject to the exact precedence in `policy.hpp`. A critical interlock always runs outside these shares. Traction is 0 inhibited, 1 nominal forward profile, 2 terrain-specific forward profile. The reference does not select a transfer case or calculate friction. A deployment still needs terrain prediction, slip and stability limits.

| Action code | Meaning and downstream restriction |
| --- | --- |
| 0 HOLD | No ordinary movement. Retain obligations. |
| 1 PROCEED | Forward proposal, requires live motion envelope and planner concurrence. |
| 2 SUPPORT | Stop personal progress and deliver the specific consented support through a separately guarded controller. Need remains open until a verified return. |
| 3 SEEK_HELP | Escalate without physical contact, including pauses and insufficient headroom. |
| 4 VERIFY | Hold, reacquire evidence and seek contact when peer state is unresolved. |
| 5 REST | Recovery with the sentinel still active. |
| 6 REFUGE | Request a safe alternative from the protective layer. Never a permission to move without a certificate. |
| 7 END | Group check and local vetoes passed. A subsequent loss of evidence reopens the obligation. |
| 8 PROTECT | Critical condition. No ordinary motion grant. Preserve alert and relay. |

The state `help_open` persists for every nonzero peer input. `relay` means request, never delivery. Code, proposal, applied command, return and assessed effect must travel on separate fields. The care traces model actual application in a synthetic plant, including veto, lost return and stall. Frozen supervisor vectors end at proposal. A physical adapter must form the intersection of current power viability, body certificate, intent, contact permission, freshness, task guard, controller time budget and local veto. An empty intersection emits an unresolved escalation. No control is issued from this software.

## 3. Local and remote change control

Each candidate carries a target device family, source and target revision, compatible calibration identities, monotone sequence and expiry, content digest, authority evidence, immutable principle test suite, rollback image and self-test report. Record first receipt separately from activation. The six Boolean checks are injected test evidence. No signature verifier, remote channel, secure boot or actual rollback is implemented here. Isolation of the principle checker and protected controller must be demonstrated independently of the updater.

1. Missing any of bits 0…4 rejects the attempt. A verified candidate waits for readiness, no alarm, suitable resting site, no requested stop or pause, no recovery due, unsaturated computation and two previous clear samples.
2. During isolated trial, a failed bit 5 yields REVERT and HOLD. The old certificate is retained only in this transaction model where the original configuration is unchanged. If a physical swap cannot be reversed, force a new configuration ID, revoke affected evidence and require recovery with assistance.
3. Successful COMMIT yields HOLD and clears the relevant certificate. Persist the transaction, verify actual installed identity and rerun scoped calibration. Replaying an old certificate is forbidden. No local or remote source bypasses the principle.
4. Once a new need arises, abandon service staging for protected response. Future interruption tests must cut power independently before and after each durable write, test stale manual commands, partial swaps, decomposed updates and rollback failure. Those faults are not verified by a Boolean mask.

## 4. Matrix and lineage

- Policy grid, 27,648 rows. Three contexts × three peer states × four alerts × three budgets × six binary dimensions × four requests, with no update.
- Update grid, 41,472 rows. Three update paths × 64 masks × two readiness states × three quiet counts × three peer states × three requests (auto, stop, pause) × two debt flags × two saturation levels. Other fields follow the explicit defaults. A full product across all policy and service states is not claimed.
- Cross-module set, 864 rows. Nine witnessed care/power combinations × two battery-calibration states × two sentinel times × two learning costs × four requests × three contexts. `origins.csv` gives one-based source rows excluding headers for each input. No time synchronization across models is asserted. The impact module has its own stand-alone mechanical contract.
- Guards use `issued` for aid direction and `done` for arrival in care. A missing echo maps through the corresponding subsequent VERIFY case. Energy availability comes from the chosen robust branch. For a no-plan outcome, the REST_ALERT candidate carries the shared context without being selected. In the body trace the same gradual specimen is sampled before and after recalibration. A learned model with no permit cannot restore contact. The guarded sensor is sampled at 24 and 40 ms. Learning conditions 12 and 13 vary retrieval method. More than two synthetic ticks for the first update marks overload. None of these joins proves coupled dynamics.
- These tests cover exact snapshots. A next distributed trial should increase roster size, test conflict and multiple simultaneous needs, model communication delay and load transfer, and inject starvation and role reversals without a central observer. Keep refusal and unknown separate from zero. Stop or escalate on an unbounded wait. Never silently remove a participant.
