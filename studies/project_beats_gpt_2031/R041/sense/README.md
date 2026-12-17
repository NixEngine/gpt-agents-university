# GPT.2031 · Sentinel sensing and evidence latency

**Question.** Can a sleeping high-resolution channel retain evidence of a short hazard, detect it in time and confirm its origin? These are three separate tests. A fourth output requests an immediate pause for an explicit call for help, even if no local hazard detector fires.

**Scope.** This is a deterministic, discrete-time test fixture. Every value is synthetic. The high-resolution channel is a binary abstraction of the output of a richer sensor pipeline. No physical device, pricing, GPU speed, recognition accuracy, safe reaction deadline or power consumption has been measured. The simulated horizon is 160 ms per run. An integer tick is a local sample time. It makes no claim about a shared clock or the duration of an agent's decision epoch.

## Run and reproduce

Run from this directory. Only the C++20 standard library is required.

```sh
g++ -std=c++20 -Wall -Wextra -Wpedantic -O2 main.cpp -o /tmp/gpt2031sense
/tmp/gpt2031sense
```

This regenerates `raw.csv` and `summary.json`. Exit code zero indicates that all simulation consistency checks passed, including the expected counterexamples. A failing check or output error returns a nonzero exit code. Treat partial files from a failed process as invalid. There is no randomness, clock read or device I/O. The case list and order are explicit in `main.cpp`.

## Sensor and timing contract

The low-cost design target is a threshold contact or simple comparator, a single retained bit and a heartbeat, with a richer sensor powered on demand. No continuous image stream or history of raw scenes is required for this simulated sentinel. Hardware procurement cost is unknown. The comparator and the periodic status packet are distinct. The low and high pins are independent plant inputs in this model, except where their common environmental stimulus or faults couple them.

A slot covers [t, t+1) ms. Event and fault intervals include their left endpoint only. At t, the plant presents its pins and availability, the controller reads any due packet, tests freshness, accepts a peer request, arbitrates wake-up, reads an available high frame and emits a pause request. Costs accrue over the entire slot. Sampling and processing within one slot have zero modeled delay. A submillisecond pulse can escape this model entirely.

| Profile | Low-power path | High-resolution path |
| --- | --- | --- |
| periodic | Read the current pin every 8 ms starting at t = 0. | Wake on positive packet or peer request. |
| guarded | OR the pin into a retained bit every millisecond, read and clear it on each successful 8 ms poll. A missed packet leaves the bit set. | Wake on positive packet, stale heartbeat, peer request or audit at 64 and 128 ms. |
| always_on | No low path. | Already active at t = 0. Excludes start-up cost before t = 0. Honors the peer pause path. |

For guarded sensing the heartbeat is stale if no packet has ever succeeded or the last valid packet is at least 16 ms old. A valid zero resets heartbeat age. It cannot certify that the sensing element is working. A peer request models a trusted independent input. Transport, authentication and the cost of delivering it are outside this fixture.

Let R be the first possible high-resolution read and S the exclusive stop. A cold wake at t sets R = t + B, where B is 6 ms or 34 ms in the slow-boot case. Each wake sets S = max(S, max(t,R) + 8). Another wake during warm-up does not restart boot. A valid positive high frame extends S through at least t + 8 exclusive. A missing expected frame requests a pause. It never counts as a negative measurement. No frame is expected during warm-up or while powered down.

### Output contract and cooperation

`reasons` is a bit mask. Values 1, 2, 4 and 8 respectively indicate a positive low packet, stale heartbeat, planned audit and explicit support request. Any of these requests wake-up. Values 16 and 32 respectively indicate a missing expected frame and positive high frame after wake arbitration. All bits except an audit alone require an immediate pause request. The supervisor retains that request for the rest of the run. All profiles use the same pause logic for observations they can access.

The latched request inhibits the agent's own discretionary progress and prompts an assessment of the affected party. It is neither a motor stop acknowledgement nor an instruction to cut support, cooling or balance control. A downstream controller must confirm that the pause was safely applied, obtain a response, coordinate support, reassess the condition of everyone involved and explicitly authorize resumption. Sensor silence cannot certify anyone's arrival. No automatic release, care completion, urgency ranking of agents, penalty for requesting help or actuator dynamics is modeled. The retained hold is deliberately conservative. A false alarm can block progress indefinitely without a separate recovery protocol.

At an integration boundary, send the local slot, clock domain, observation validity, requested wake, applied power state, high frame if valid, reasons, latched hold and interval energy. Preserve issue, execution and return times as distinct fields whenever hardware makes them available. A positive low packet plus a later negative frame leaves the original event unresolved. A positive high frame is also fallible. The real controller must not have access to event IDs, injection flags, invisible pins or source masks. Each observation remains local until clock alignment and source identity are established.

## Energy model

All costs are integers. At 1 ms, 1 µW contributes 1 nJ. Per-slot energy sums the components below. A poll costs energy even if transmission fails.

| Component | Synthetic cost |
| --- | ---: |
| Shared supervisor | 100 µW |
| Low path, when present | 70 µW |
| Guarded latch | 15 µW |
| Poll transaction | 160 nJ |
| Cold start | 50,000 nJ |
| High channel off / warming / active | 8 / 180,000 / 90,000 µW |

`slot_nJ` is an energy increment. `total_nJ` is the cumulative energy within one run. Summing the latter over time double counts consumption. These costs exclude locomotion, environmental illumination, communication outside the poll transaction, inference outside the high path and any downstream action. Divide a single run's terminal nJ by 160 ms for mean µW. One hot reference run costs exactly 14,416,000 nJ. Short tests overweight start-up and audit placement. These figures do not predict daily battery life.

## Measurement and oracle

The batch oracle searches the raw history backward for the last valid poll, reconstructs each guarded observation over the corresponding window, and marks explicit future warm and active slots. It uses an independent interval construction and a separate cost lookup. It compares every output row against the online state machine. Both depend on the same synthetic plant and timing assumptions. This is an implementation cross-check, not independent physical validation.

For each true interval [a,b), the evaluator records the first attributed low report and the first valid high positive during the interval. Delays are relative to a. Attribution uses a hidden source mask only for scoring. A latch can merge several source events. Crediting each contribution is an upper bound on evidence captured, not proof of separate distinguishability.

- **Seen** means at least one source-attributed report or valid positive high frame was observed during the run, including a delayed low packet.
- **Timely** means first evidence at t with t < b and t − a ≤ 8 ms. The deadline is illustrative. A pre-existing hold or independent heartbeat alarm receives no detection credit.
- **Confirmed** counts events with a valid high positive while the event was present, including a late frame during a long event. This uses simulator truth. A deployed positive can be false.
- **Post only** counts first observations at or after b. **Missed** means no attributed evidence by the end of the run. Null delays remain null. No end-of-horizon extrapolation is applied.
- False low counts are packets without a true contribution. False high counts are positive frames outside a true interval. Each counter uses its own unit. Neither is an estimate of field false-alarm probability.

## Executed cases and results

There are 20 cases, three profiles, 60 runs and 9,600 complete slots. Each series starts fresh. Eight test pulses start at 32 + p ms, p = 0…7, and last 3 ms. A periodic poll overlaps exactly three of eight phases. The retained bit adds five late observations. It offers no advantage for timely detection at the same read frequency in this sweep. A 6 ms boot cannot yield a high frame within a 3 ms pulse after a cold trigger.

| Profile | Seen | Timely | Confirmed | Total energy for eight runs |
| --- | ---: | ---: | ---: | ---: |
| periodic | 3/8 | 3/8 | 0/8 | 5.803104 mJ |
| guarded | 8/8 | 3/8 | 0/8 | 45.029920 mJ |
| always_on | 8/8 | 8/8 | 8/8 | 115.328000 mJ |

The other 12 fixtures cover quiet operation and adverse inputs. All intervals are in ms. Results in the last column refer to guarded sensing.

| Case | Injection | Observed consequence |
| --- | --- | --- |
| quiet | No events | Audit energy included, 3.733856 mJ total. |
| persistent | Risk [37,75) | Low delay 3 ms, high delay 9 ms. |
| slow_boot | Risk [35,64), boot 34 ms | Timely low report, no confirming frame. |
| lost_heartbeat | Risk [28,55), link down [16,104) | Watchdog active 80 ms. Hold precedes onset. High delay 2 ms, low delay 76 ms. |
| stuck_long | Risk [52,80), low stuck at zero [16,104) | Valid heartbeat, audit finds event after 18 ms. |
| stuck_short | Risk [35,43), same stuck fault | No detection. A quiet trace is observationally compatible with a missed hazard. |
| nuisance | Nonhazard low contact [31,35) | Two false low packets, no high confirmation. |
| missing_high | Risk [37,61), high blind [28,96) | Positive low, missing expected frames, no confirmation. |
| false_high | High artifact [70,72) | Two false positive high frames during an audit. |
| peer_request | Peer call [34,35) | Pause at 34 ms despite no local event. No inference about successful aid. |
| coalesced | Risks [33,35), [38,40) | One packet at 40 ms merges both contributions. Both are late. |
| dual_fault | Risk [49,83), low stuck [16,104), high blind [42,105) | Missing audit frame prompts a hold. Hazard itself remains undetected. |

## Data contract

`raw.csv` contains the full timeline in case, profile and slot order. `NA` means no applicable measurement. A measured zero remains 0.

| Fields | Interpretation |
| --- | --- |
| case, profile, t_ms | Run key and zero-based time. |
| truth_id, nuisance, link_down, stuck_low, high_unavailable, high_artifact, peer_request, boot_ms | Synthetic plant and independent peer input. Event ID 0 means no true hazard. |
| low_pin, high_pin | Simulated physical signals before communication or power gates. Hidden from the decision path whenever unavailable. |
| poll, latch_pre_read, low_packet, packet_age_ms | Transaction request, retained bit after sampling before clearing, delivered bit, elapsed time since last success. |
| wake_request, cold_start, high_phase, high_frame | High request, cold transition, applied state 0 off / 1 warm / 2 active and returned frame. |
| reasons, pause_request, hold_latched | Decision trace and supervisor memory. |
| source_mask | Hidden attribution. Bit k maps to truth ID k + 1 in a positive low packet. |
| slot_nJ, total_nJ | Per-slot and cumulative energy. |

`summary.json` retains every run, all event delays including nulls, the eight-phase aggregates and the number of oracle slot matches. No case is filtered or imputed.

## Next X9 trials

Replay these fixed vectors first and check both numerical results and bytes under a recorded compiler and runtime. Before changing a duty cycle, measure actual quiescent power, start-up energy and readiness distributions, capture timestamps on separate clocks, quantify sensor cost and inject link outages. Compare edge-driven interrupt delivery, a timestamped FIFO, periodic reads and always-on operation under the same field traces. An urgent short event may require immediate independent interruption or a prepowered high channel. A retained bit alone fails this test. Stress the recovery path with stale alerts and demand explicit evidence of successful support before recording a completed mission.
