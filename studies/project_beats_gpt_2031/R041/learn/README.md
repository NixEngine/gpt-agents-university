# GPT.2031 | Learning, retrieval and processing budget

**Scope.** This is a reproducible mathematical counterexample and a workload for the X9 simulator. It separates information accumulated, evidence used, retrieval cost, and a per-tick service budget. It does not model an animal, a full agent, a neural network, or a measured CPU/GPU. No result establishes an evolutionary cause, a biological age effect, or an exponential learning law.

**Project principle.** Everyone must arrive well. A slow update, a body change or a failed probe calls for support, extra time or alternative calibration. The controller should stop and assist a partner when better positioned to help. Roles may reverse in the next epoch. Test criteria below apply to calibration episodes only. No score assigns an agent a rank, a punishment, a heavier shift, or lower access to assistance. Even a run that misses the deadline completes every trial.

## Run

From this directory, using only the C++20 standard library:

```sh
g++ -std=c++20 -Wall -Wextra -Wpedantic -O2 main.cpp -o /tmp/gpt2031_learn
/tmp/gpt2031_learn
```

A successful run writes `raw.csv` and `summary.json` in the current directory. Each invocation overwrites these two outputs. Use a fresh directory to preserve earlier runs. A failed check, numeric exception reported by the checks or I/O error produces a nonzero exit. Treat both files as uncommitted until exit 0. JSON is a derived view. CSV contains the entire input bank and every trial and probe. No trials are excluded by result or confidence. Decimal metrics are printed to 12 significant digits. The raw coefficients and errors are exact integer ratios.

## Experimental questions

1. **Storage control.** Does increasing available history from 0 to 16 or 256 change a predictor when retrieval is bypassed? With fixed active access and no storage penalty in this fixture, any change breaks the control.
2. **Mobilization.** Does using 4 or 16 aligned records help relative to using 0, and does the answer change when their mapping is obsolete? Compare at equal trial count and again at equal tick.
3. **Retrieval path.** For a fixed ordered prefix of evidence, does reading extra records alter the resulting estimate? Distinguish extra time from a change in evidence.
4. **Service budget.** Compare 16 and 64 workload units per tick for every condition. Neither value denotes an age, a wattage or a hardware generation.
5. **Learning curve.** Can exponential decay of mean squared error forecast later trials better than linear, power-law or constant alternatives? This asks about error versus completed updates. A separate hypothesis about learning rate versus archive size needs more archive levels and independent measurements.
6. **Pause and transfer.** Can the fixture detect a state change during a passive pause, an extrapolation, or a change in the commanded actuator's response?

## Design and reproducibility

Eight paired streams, numbered 1 to 8, are reused for every condition. These are controlled deterministic replicates. The 304 runs are not 304 independent streams. There are 19 conditions per budget.

| Available prior records N | Active prefix K | Archived mapping | Access |
| --- | --- | --- | --- |
| 0 | 0 | empty | bypass |
| 16 or 256 | 0 | aligned, unused | bypass |
| 16 or 256 | 4 or 16 | aligned or legacy | direct or scan |

The archive for each stream and mapping has 256 records. A smaller bank consists of the first N. Aligned and legacy banks share inputs and additive noise. Only the true slope changes. The online stream is common to all conditions. N counts prior records only. After trial t the logical history contains N + t records; in this program all online examples are also retained to check the oracle. The estimator itself needs only their sufficient statistics.

The actuator response is an illustrative scalar in arbitrary units. Its command x is dimensionless. Each block of four commands is a cyclic permutation of `[-2,-1,1,2]`. Let i start at zero, h = seed × 2³² + archive_flag × 2²⁴. With the unsigned 64-bit mixing function in `main.cpp`, select the command at index (i + mix(h + floor(i / 4))) mod 4. Noise e = mix(h + 65536 + i) mod 7 − 3. Online and aligned archival observations obey y = 6 + 4x + e. Legacy observations obey y = 6 − 4x + e. The sign change is a deliberate stress case, not an estimate of the usual effect of replacing a battery. Training uses observed y. The clean target enters only the logs and error probes.

### Calibration step

Start from a zero predictor and no applied historical update. At each trial predict before observing y, update the live sufficient statistics, and add the selected K archive records to a temporary copy. Each selected record contributes once to the current fit. Its weight does not grow with the number of passes. The regularized least-squares objective is

\[
L(b,w)=b^2+w^2+\sum_{i\in \mathrm{live}\cup\mathrm{prefix}}(b+w x_i-y_i)^2 .
\]

The unit penalties are fixed assumptions for this normalized fixture. With n = t + K and raw sums S, the exact solution is

\[
D=(n+1)(S_{xx}+1)-S_x^2,\quad
b=\frac{S_y(S_{xx}+1)-S_xS_{xy}}{D},\quad
w=\frac{(n+1)S_{xy}-S_xS_y}{D}.
\]

For the fixed ranges n ≤ 48, |x| ≤ 2 and |y| ≤ 17, signed 64-bit integer products in the solver and probes have ample margin. Changing those ranges requires a fresh overflow check. The independent oracle traverses original records, reconstructs residuals and checks both integer normal-equation gradients at the solution. It does not use the stored sums. A second oracle compares probe residual sums against their analytic expansion on symmetric commands. A cross-condition check requires the same integer coefficients for identical seed, K, archived slope and trial count, regardless of N, budget and access.

### Synthetic timing

Direct access touches K records. Scanning touches all N and incorporates precisely the same K. Bypass touches none. The cost assumptions are

\[
W=16+4K+\mathbf{1}_{\mathrm{scan}}N,\qquad
\Delta t=\lceil W/B\rceil .
\]

Sixteen units represent one online update, four units represent one archival incorporation, and the scan adds a unit per visited record. The serial scheduler rounds every update separately, with no unused capacity carried to the next tick. A trial's result becomes available at its end tick. A partial update has no effect at the tick-24 cutoff. The deadline comparison takes the latest completed update at or before tick 24. All 32 updates run to completion regardless of the cutoff. There are no concurrent tasks, acquisition bottlenecks, index construction costs, cache effects, storage contention or data loss. A real compiler could remove unused reads. `reads` counts logical accesses. Probe and diagnostic costs are excluded. The tick is dimensionless and local to this module, with no assumed conversion to a project epoch.

**Measured hardware fields stay null.** `wall_time_s` and `energy_J` require instrumented runs. A timing difference in this synthetic scheduler is an implication of an explicit premise. It does not validate that premise on the X9.

## Observables

- **Acquisition.** Each row gives the pre-update prediction and post-update fit. After trial t compute mean squared error against the noiseless current mapping on the four command values. This is a calibration probe on the trained support, not an independent sample of real-world generalization. The first streak ends when MSE ≤ 1 for three consecutive trials. A JSON null means no such streak within 32 updates. An early streak can reverse. Every subsequent result is preserved.
- **Retention.** After trial 32 pause for 10 synthetic ticks. No update, replay, decay or perturbation is enabled. Repeat the identical calibration probe. Equality is a required negative control. This design cannot estimate benefits of sleep or consolidation. The pause records the pre-existing loss, with no additional training data.
- **Transfer.** Probe unseen commands −3 and +3 with the original slope. Separately invert the response slope to −4 on the original support without retraining. Both probes use the same frozen state and have zero charged service time.
- **Curve comparison.** Fit the eight-stream mean acquisition MSE on trials 1–16. Hold out trials 17–32 in chronological order. The cold start is excluded by design and preserved in CSV. Estimate a + b z(t), with a,b ≥ 0, by comparing the interior least-squares solution against both boundary rays. Grids and search order are fixed in the source. Ties retain the earliest fit.

| Family | z(t) | Candidate p |
| --- | --- | --- |
| Constant | 0 | 0, unused |
| Clipped linear | max(0, 1 − (t − 1) / p) | 4, 8, 12, 16, 24, 32, 64 |
| Power | t raised to −p | 0.5, 1, 1.5, 2 |
| Exponential | p raised to t − 1 | 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 0.9375, 0.96875 |

Fit scores are squared forecast errors of an MSE curve, in response units to the fourth power. The model comparisons use one chronological split, five distinct evidence paths and a constrained family of decreasing curves. They are descriptive. They do not establish a universal shape. The program also recovers a known synthetic exponential as a positive control.

## Complete data contract

`raw.csv` has 15,344 data rows. There are 4,096 archive entries and 304 runs × 37 events per run. Each run contains one cold record, 32 acquisition attempts, one pause and three end probes. No warmup is discarded.

| Columns | Meaning |
| --- | --- |
| event, condition, seed | Event type, deterministic condition ID, paired stream ID. The run key is (condition, seed). Archive rows are shared and omit condition. |
| archive, N, K, access, budget_units_per_tick | Bank name, visible prefix length, incorporated prefix length, retrieval strategy, B. |
| index | One-based archive index for archive rows, completed trial count for run events. The cold start is 0. |
| x, target, observed | Command, clean response and measured synthetic observation for archive and acquisition events. |
| start_tick, end_tick | Logical interval. Only acquisition and pause advance time. |
| reads, incorporated, work_units | Logical archival touches, evidence incorporated in this event and synthetic service cost. |
| pred_num, pred_den | Rational prediction on the new command before seeing the observation. |
| n, sum_x, sum_xx, sum_y, sum_xy | Unregularized active sample count and moments after the update. Frozen events preserve them. |
| b_num, w_num, den | Intercept and slope numerators with common positive denominator. |
| mse_num, mse_den | Rational post-event probe loss with its probe size included in the denominator. |

Empty CSV cells denote inapplicable fields. Zero means an actual zero. Every aligned or legacy event links to archive records by (archive, seed, index). For a given K, select archive indices 1 through K. `summary.json` retains condition IDs, acquisition and elapsed-time snapshots, retention and transfer means, first streak by seed, and every fitted candidate family's scores. Means give equal weight to all eight streams. Assertion counts include repeated invariants, not independent statistical trials.

## Reference observations

The following values are means over the paired streams. Smaller squared errors indicate a closer calibration on this fixture.

| Condition | N | K | Access | B | Updates by tick 24 | MSE at tick 24 | MSE at trial 32 |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 1, empty | 0 | 0 | bypass | 16 | 24 | 0.4037 | 0.2337 |
| 11, aligned | 256 | 0 | bypass | 16 | 24 | 0.4037 | 0.2337 |
| 12, aligned | 256 | 4 | direct | 16 | 12 | 0.4915 | 0.2108 |
| 13, aligned | 256 | 4 | scan | 16 | 1 | 2.5756 | 0.2108 |
| 16, aligned | 256 | 16 | direct | 16 | 4 | 0.2939 | 0.1515 |
| 18, legacy | 256 | 16 | direct | 16 | 4 | 98.7944 | 18.2103 |
| 31, aligned | 256 | 4 | direct | 64 | 24 | 0.3593 | 0.2108 |

In conditions 1 and 11, unused storage has no effect by construction. Comparing 11 and 12, the direction of the advantage reverses between the tick cutoff and the fixed trial count. Comparing 12 and 13, the same estimator changes its apparent progress when retrieval consumes time. Comparing 16 and 18, the mapping in the archive matters even with identical counts and budgets. In holdout forecasts the power curve fits best for K = 0 and aligned K = 4, clipped linear for aligned K = 16, and exponential for legacy K = 4 or 16. These are five distinct acquisition paths repeated under different budgets and access schemes.

## X9 extension

1. Bind each training example to a body revision, sensor calibration, causal command and observed return. Partition by mapping compatibility before retrieving records. Retain excluded records and reasons for later review. Never treat an absent response as zero.
2. Preserve paired commands, seeds, evidence order and an unchanged checkpoint. First vary storage N while holding K fixed. Then vary K, access policy and background load independently. Include index creation and maintenance as a separate cost. Preserve raw failures, missed deadlines and interrupted runs.
3. Record per-call monotonic start, data-ready and completion timestamps, worker placement, CPU and GPU model, memory traffic, synchronized device completion, thermal state and energy with sampling uncertainty. Report null for missing measurements. Measure elapsed time separately from update count. Do not equate one service tick with a control deadline.
4. Add randomized branches for passive pause, equal-duration active practice and offline replay with matched data exposure and an independently specified forgetting mechanism. Report immediate, delayed and transferred performance, actual energy and availability to assist peers. Preserve the passive branch as a control.
5. Predeclare a separate experiment to test any exponential dependence on accumulated load. Use many archive sizes, multiple nuisance workloads, independent data streams and a held-out range of sizes. Fit rates per update and per second separately, account for runs that never reach the criterion, and challenge exponential fits with queue saturation, piecewise-linear and power alternatives. Unchanged update efficiency with worse elapsed-time performance would favor a scheduling explanation in that environment.
