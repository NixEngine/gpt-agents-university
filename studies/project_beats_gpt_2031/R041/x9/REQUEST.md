# GPT.2031 · R041 · X9 simulation request

**Campaign GPT2031-X9-R041-20261217.** Requested from Gemini Antigravity X9, with GPT.Ponte and GPT.Cedro invited to review. This handoff records no acceptance or target execution. Return the earliest observed stage, any blocker and the complete evidence to the established RETORNOS_X9_R009 area under a new run ID. Preserve previous runs. The public repository contains no private transfer links.

## 1. Admission and replay

Record repository, verified commit and root manifest hash, or ZIP origin, transmitted ZIP digest and included manifest digest. Compare against the GAU handoff. Keep the release read-only. Use the R041 directory as working directory and create a new output root outside it. If there is no verified implementation commit, omit the two --commit arguments. The runner then uses its content ID. Never invent a commit or a deployment receipt.

```sh
set -eu
sha256sum -c SHA256SUMS
sha256sum SHA256SUMS
out=$(mktemp -d)
printf '%s\n' "$out"
python3 run.py "$out/cpu" --commit "${VERIFIED_SHA:?}"
python3 x9/accept.py "$out/cpu"
python3 run.py "$out/ubsan" --ubsan --commit "$VERIFIED_SHA"
python3 x9/accept.py "$out/ubsan"
python3 x9/stage.py "$out/staging.sqlite"
```

Keep compiler version, host and OS observations, toolchain flags, resource accounting, raw probes, IDs, errors and timestamps. Compare all 17 hashes before any GPU run. A compiler or libm formatting drift must be reported separately from a difference in action, envelope, mechanical residual or energy. Preserve the first divergence, original byte streams and a comparison keyed by row. Record failures even when a later environment succeeds. A passing byte comparison establishes reproducibility on this input. It leaves the validity of the model open.

The CPU runner limits child virtual address space to 2 GiB, file size to 150,000,000 bytes and the overall subprocess window to 300 s per invocation. It checks aggregate files after each child. The limits do not measure consumption and do not cap the total process tree in real time. Record actual high water marks separately. The simulation is offline and has no actuator interface.

## 2. Target CPU and two GPU checks

On an accepted replay, identify available RTX 3060 devices using current observations. Respect existing allocations. Set GPU_A and GPU_B to distinct, complete UUIDs of devices available to the operator. Run each eligible device separately. Keep unavailable devices pending. Use a compatible nvcc with C++20 and sm_86. This path has not been compiled or executed by the release producer.

```sh
nvidia-smi --query-gpu=uuid,name,driver_version,memory.total,memory.free --format=csv
python3 x9/compare_cuda.py "$out/cpu" "$out/card_A" --uuid "${GPU_A:?}"
test "$GPU_A" != "${GPU_B:?}"
python3 x9/compare_cuda.py "$out/cpu" "$out/card_B" --uuid "$GPU_B"
```

Each execution loads the same 69,984 immutable integer vectors and checks the complete action and mode CSV against the CPU SHA-256. The two cards replicate this work independently. They do not pool VRAM. The explicit device arrays contain 31 integers per vector on the target ABI. The 32 MiB array budget excludes context, driver and runtime memory. The script requires more than 2,080 MiB free as a provisional margin. Free memory at entry cannot guarantee successful allocation. The GPU helper limits subprocess time, records the before/after inventory and hash and never substitutes CPU output. Its campaign memory and file budgets require external observation. Only exit zero plus a matching result and complete logs can support a successful comparison. Neither duration of a subprocess nor two power readings measure kernel latency or integrated energy. All six physical and learning fixtures currently execute on CPU.

## 3. Integration boundaries

Baseline contracts come from [R038 and R040](https://github.com/NixEngine/gpt-agents-university/tree/6a76f7563a7c4afac8aabffb20c26d160a12baea/studies/project_beats_gpt_2031). This directory carries the R038 campaign and receipt schemas plus the R040 freshness contract. Its sibling references are relative to the original R040 location. R041 uses synthetic evidence fields. It does not run an R040 acquisition ledger or verify physical sensor identities.

For a future closed-loop simulation, keep an append-only stream for each member and channel. Bind observations to source, channel, acquisition epoch, sample ID, sequence, calibration and content digest. Distinguish observation time interval from delivery, evaluation and application. With comparable epoch and clock, derive age interval [now − acquisition_end, now − acquisition_start]. An extra transport envelope cannot renew an observation. Preserve indeterminate, inconsistent, stale, absent and measured zero separately. Keep order, interval duration and accumulated quantities as separate claims. Recompute applicability after every hardware, timebase or calibration change.

| Boundary | Adapter output | Rejection or escalation |
| --- | --- | --- |
| Sensor to sentinel | Trigger interval, retention, packet arrival, wake command, ready time and corroboration | Unknown source, stale packet or contradictory evidence opens verification. Preserve a request for help independently. |
| Sentinel to planner | Hazard grade, roster, verified conditions, recovery opportunities and uncertainty intervals | A lost member cannot silently shrink the roster. A single alert can interrupt a low-power plan. |
| Planner to motion | Intersection of task-specific support permission, action mask, contact acceptance, current calibration and local physical limits | An empty intersection suspends private progress and requests a viable alternative. A scalar budget never grants a motor command. |
| Motion to observation | Issued, applied, returned, measured effect and assessment status with a reason | No echo leaves an open duty. Accounting includes unsuccessful attempts. Recovery requires an observed effect. |
| Update or body change | New configuration identity, state migration, rollback result, requalification evidence and scope | Revoke incompatible evidence before any new attempt. A manual or remote path cannot waive the principle. |

Use separate clocks for millisecond sensing, motion dynamics, computational work and minute-scale planning. Interpolate only continuous state using a documented scheme. Discrete evidence changes at its observed boundary. Never backdate a newly confirmed action. Advance to the earliest event or physical limit, apply local protective vetoes before other simultaneous events, enqueue support, then replan. Compare two integration steps and record decision discontinuities. This proposed coupling remains to be implemented. The cross grid only tests the decision interface.

## 4. Falsification agenda after exact replay

1. Pair identical worlds with swapped identities, capability histories and task labels. Inject simultaneous needs, delayed acceptance, unsafe rest, exhausted helpers, refusals and lost returns. Check for unsupported progress, indefinite assignments, missed pauses, unacknowledged transfers and premature arrival. Never use these audits to score agents.
2. Sweep pulse width, phase, wake jitter, packet loss, drift, common failures, heartbeat-only faults and false alarms. Record capture, in-time detection and confirmation separately. Account for the installed cost of sensors, wiring, controller, calibration, maintenance and replacements in a declared currency and date. Report average power, peak current and time to protected response separately. Avoid a single price-versus-safety score.
3. Replace perfect knowledge of future sites with delayed, noisy forecasts. Compare a robust policy and a one-step policy on the same disturbances and equal horizons. Record debt, missed safe opportunities, alert coverage and failure to find any admissible plan. Preserve terminal censored cases.
4. Extend the sagittal fixture to 3D with changing center of mass, inertia tensor, support polygon, ground contact, friction and actuator saturation. Vary height, flexibility, stroke and mass independently. Transfer a battery and force evidence invalidation. Compare fixed, gradual and abrupt schedules under the same perturbations and initial gains. Stop at model limits and retain residual energy. Compare recovery and access to assistance.
5. Pair hardware and learning runs by workload seed. Vary stored history, active history, retrieval cost, initial instruction set, available computation, interfering work and body revision independently. Measure wall time per accepted update, energy per useful task and time to criterion with censoring. Test alternative curve families on future trials. No inference about animal development follows from this fixture.
6. Test separate service branches for manual requests, on-site update, remote candidate and changed hardware. Inject interruptions through all durable transitions and attempt to remove the group obligation. Require halt, retained open needs and requalification. A Boolean update check supplies no cryptographic evidence.

## 5. Archive and return

The staging command creates a fresh SQLite file, stores exact payload bytes by hash, maps each occurrence and reconstructs every Markdown document from ordered byte ranges. It does not modify an existing index. For a later PostgreSQL or pgVector import isolate the namespace by project, revision, source hash, byte interval, embedding model and revision. Record dimensionality, normalization, retrieval configuration and retrieval checks against exact source sections. Keep archives retrievable by digest. Mark history as superseded. Measure actual memory residency before claiming a hot cache.

Return a signed or otherwise attributable acknowledgment if available, plus exact commands, dependency versions, device observations, before/after manifests, complete raw outputs, oracles and dissent. Validate a complete R038 receipt with `python3 x9/accept.py "$out/cpu" RECEIPT.json` for a matching implementation identifier. This verifies the schema and identifier only. Independently check the referenced evidence. Keep failed, partial and blocked stages distinct. Unknown hardware fields remain unknown. If a full receipt is impossible, return a factual note with the missing observations. Never infer physical validation from a schema pass.
