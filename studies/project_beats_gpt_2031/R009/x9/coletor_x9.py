#!/usr/bin/env python3
"""Finite, read-only Linux telemetry. Optional operator-owned foreground hook.

No installs, privilege changes, network access, hardware writes or service changes.
Only this collector's hook process group may receive termination signals.
"""
import argparse
import contextlib
import csv
import datetime as dt
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import resource
import shutil
import signal
import subprocess
import sys
import time

GPU_FIELDS = ["index", "uuid", "name", "driver_version", "temperature.gpu",
              "power.draw", "power.limit", "utilization.gpu", "memory.used",
              "memory.total", "clocks.current.sm"]
GPU_UNITS = {"temperature.gpu": "degC", "power.draw": "W", "power.limit": "W",
             "utilization.gpu": "%", "memory.used": "MiB", "memory.total": "MiB",
             "clocks.current.sm": "MHz"}
UNAVAILABLE = {"", "n/a", "[n/a]", "not supported", "[not supported]", "not available"}


class ShutdownRequested(BaseException):
    def __init__(self, signum):
        self.signum = signum


class ShutdownSignals:
    """One interruption enters finally; repeated signals cannot abort cleanup."""
    def __init__(self):
        self.received = []
        self.raise_enabled = True
        self.raised = False
        self.previous = {}

    def __enter__(self):
        for signum in (signal.SIGTERM, signal.SIGHUP):
            self.previous[signum] = signal.getsignal(signum)
            signal.signal(signum, self.handle)
        return self

    def handle(self, signum, frame):
        self.received.append({"number": signum, "name": signal.Signals(signum).name,
                              "mono_ns": time.monotonic_ns()})
        if self.raise_enabled:
            self.checkpoint()

    def checkpoint(self):
        if self.received and not self.raised:
            self.raised = True
            raise ShutdownRequested(self.received[0]["number"])

    @contextlib.contextmanager
    def defer(self):
        previous = self.raise_enabled
        self.raise_enabled = False
        try:
            yield
        finally:
            self.raise_enabled = previous

    def __exit__(self, exc_type, exc, traceback):
        for signum, previous in self.previous.items():
            signal.signal(signum, previous)


def hook_output_budget_exceeded(output, budget):
    """Count both files even after the direct child exits; its children may write."""
    return sum((output / name).stat().st_size for name in ("hook.stdout", "hook.stderr")) > budget


def completion_exit_code(reason, received_signals):
    if received_signals:
        return 128 + received_signals[0]["number"]
    if reason == "hook_output_budget_exceeded":
        return 2
    return 1 if reason == "collector_error" else 0


def dump(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def append_json(handle, obj):
    handle.write(json.dumps(obj, ensure_ascii=False, allow_nan=False) + "\n")
    handle.flush()


def reading(path):
    try:
        return {"path": str(path), "raw": Path(path).read_text(), "error": None}
    except (OSError, UnicodeError) as exc:
        return {"path": str(path), "raw": None, "error": f"{type(exc).__name__}: {exc}"}


def number(raw, unit, scale=1.0):
    result = {"raw": raw, "value": None, "unit": unit, "status": "unavailable"}
    if raw is None or str(raw).strip().lower() in UNAVAILABLE:
        return result
    try:
        value = float(str(raw).strip()) * scale
        if not math.isfinite(value):
            raise ValueError("non-finite")
        result.update(value=value, status="ok")
    except (TypeError, ValueError, OverflowError):
        result["status"] = "invalid_numeric_text"
    return result


def parse_gpu_stdout(text):
    rows = []
    for row in csv.reader(io.StringIO(text), skipinitialspace=True):
        if not row:
            continue
        item = {"raw_csv_fields": row, "status": "ok"}
        if len(row) != len(GPU_FIELDS):
            item.update(status="unexpected_column_count", expected_columns=len(GPU_FIELDS))
        else:
            values = dict(zip(GPU_FIELDS, (v.strip() for v in row)))
            item["identity"] = {key: values[key] for key in GPU_FIELDS[:4]}
            item["metrics"] = {key: number(values[key], unit) for key, unit in GPU_UNITS.items()}
        rows.append(item)
    return rows


def glob_record(base, pattern, errors):
    try:
        return sorted(Path(base).glob(pattern))
    except OSError as exc:
        errors.append({"base": str(base), "pattern": pattern, "error": repr(exc)})
        return []


def discover_sensors():
    sensors, errors, seen = [], [], set()

    def add(path, source, label, unit, scale, raw_unit):
        key = str(path.resolve())
        if key in seen:
            return
        seen.add(key)
        sensors.append({"path": str(path), "resolved_path": key, "source": source,
                        "label_record": label, "unit": unit, "scale": scale,
                        "raw_unit": raw_unit})

    for base in glob_record("/sys/class/hwmon", "hwmon*", errors):
        driver = reading(base / "name")
        for pattern, unit, scale, raw_unit in [
            ("temp*_input", "degC", 1e-3, "millidegC"),
            ("power*_input", "W", 1e-6, "uW"),
            ("power*_average", "W", 1e-6, "uW"),
            ("energy*_input", "J", 1e-6, "uJ"),
        ]:
            for path in glob_record(base, pattern, errors):
                label = reading(base / (path.name.split("_")[0] + "_label"))
                add(path, "hwmon", {"driver": driver, "label": label}, unit, scale, raw_unit)
    for base in glob_record("/sys/class/thermal", "thermal_zone*", errors):
        path = base / "temp"
        if path.exists():
            add(path, "thermal_zone", reading(base / "type"), "degC", 1e-3, "millidegC")
    # Restrict traversal to the kernel's powercap subtree; never scan devices or network.
    powercap = Path("/sys/devices/virtual/powercap")
    for path in glob_record(powercap, "**/energy_uj", errors):
        add(path, "powercap", reading(path.parent / "name"), "J", 1e-6, "uJ")
        sensors[-1]["max_energy_range_record"] = reading(path.parent / "max_energy_range_uj")
    return sensors, errors


def cpu_counters(raw):
    try:
        line = next(line for line in raw.splitlines() if line.startswith("cpu "))
        fields = [int(v) for v in line.split()[1:9]]
        # guest and guest_nice already belong to user/nice; exclude duplicate columns.
        return {"total_ticks": sum(fields), "idle_plus_iowait_ticks": fields[3] + fields[4]}
    except (AttributeError, StopIteration, IndexError, ValueError):
        return None


def process_observation(pid):
    record = reading(f"/proc/{pid}/stat")
    record["pid"] = pid
    if record["raw"] is not None:
        try:
            fields = record["raw"].rsplit(")", 1)[1].split()
            hz, page = os.sysconf("SC_CLK_TCK"), os.sysconf("SC_PAGE_SIZE")
            record["derived"] = {"cpu_user_s": int(fields[11]) / hz,
                                 "cpu_system_s": int(fields[12]) / hz,
                                 "rss_bytes": int(fields[21]) * page,
                                 "virtual_bytes": int(fields[20]),
                                 "scope": "this PID only; descendants not summed"}
        except (ValueError, IndexError, OSError) as exc:
            record["parse_error"] = repr(exc)
    return record


def usage(which):
    r = resource.getrusage(which)
    return {"user_s": r.ru_utime, "system_s": r.ru_stime,
            "max_rss_KiB_linux": r.ru_maxrss,
            "minor_faults": r.ru_minflt, "major_faults": r.ru_majflt,
            "voluntary_context_switches": r.ru_nvcsw, "involuntary_context_switches": r.ru_nivcsw}


def run_query(argv, stem, output, timeout_s, events):
    start = time.monotonic_ns()
    stdout_path, stderr_path = output / (stem + ".stdout"), output / (stem + ".stderr")
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    event = {"kind": "read_only_query", "argv": argv, "start_mono_ns": start,
             "stdout_file": str(stdout_path.relative_to(output)),
             "stderr_file": str(stderr_path.relative_to(output)), "timeout_s": timeout_s}
    with stdout_path.open("wb") as out, stderr_path.open("wb") as err:
        try:
            p = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                               shell=False, timeout=max(.05, timeout_s), check=False)
            event.update(status="finished", exit_code=p.returncode)
        except subprocess.TimeoutExpired:
            event.update(status="timeout", exit_code=None)
        except OSError as exc:
            event.update(status="spawn_failed", exit_code=None, error=repr(exc))
    event["end_mono_ns"] = time.monotonic_ns()
    event["elapsed_s"] = (event["end_mono_ns"] - start) / 1e9
    append_json(events, event)
    return event, stdout_path


def end_hook(p, reason, events):
    if p is None:
        return None
    result = {"pid": p.pid, "reason": reason, "signals_to_own_process_group": [],
              "exit_before_cleanup": p.poll()}
    # The command is required to remain in its own foreground process group.
    # Terminate only the group created by this collector, including its children.
    try:
        os.killpg(p.pid, signal.SIGTERM)
        result["signals_to_own_process_group"].append("SIGTERM")
    except ProcessLookupError:
        pass
    except OSError as exc:
        result["term_error"] = repr(exc)
    try:
        p.wait(timeout=1.5)
    except subprocess.TimeoutExpired:
        pass
    # A foreground child may have exited while descendants remain in its group.
    try:
        os.killpg(p.pid, signal.SIGKILL)
        result["signals_to_own_process_group"].append("SIGKILL")
    except ProcessLookupError:
        pass
    except OSError as exc:
        result["kill_error"] = repr(exc)
    try:
        result["exit_code"] = p.wait(timeout=1.5)
    except subprocess.TimeoutExpired:
        result.update(exit_code=None, cleanup_status="did_not_exit_within_cleanup_budget")
    result["end_mono_ns"] = time.monotonic_ns()
    append_json(events, {"kind": "hook_end", **result})
    return result


def collect(signal_scope):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True, help="New directory; refuse reuse")
    ap.add_argument("--label", required=True, help="Operator identity of machine/run, not auto-verification")
    ap.add_argument("--duration", type=float, default=15.0, help="Observation seconds, 1..300")
    ap.add_argument("--interval", type=float, default=1.0, help="Requested period seconds, 0.2..60")
    ap.add_argument("--query-timeout", type=float, default=2.0, help="Per-query seconds, 0.1..5")
    ap.add_argument("--hook-argv-json", type=Path, help="Operator JSON array of argv; executable absolute")
    ap.add_argument("--hook-cwd", type=Path, help="Existing runner work directory")
    args = ap.parse_args()
    for value, low, high, label in [(args.duration, 1, 300, "duration"),
                                    (args.interval, .2, 60, "interval"),
                                    (args.query_timeout, .1, 5, "query-timeout")]:
        if not math.isfinite(value) or not low <= value <= high:
            ap.error(f"{label} must be within {low}..{high}")
    if platform.system() != "Linux":
        ap.error("This collector targets Linux; do not substitute platform units silently.")
    argv = None
    if args.hook_argv_json:
        try:
            argv = json.loads(args.hook_argv_json.read_text())
        except (OSError, ValueError) as exc:
            ap.error(f"Invalid hook JSON: {exc}")
        if not (isinstance(argv, list) and argv and all(isinstance(v, str) and v for v in argv)
                and Path(argv[0]).is_absolute()):
            ap.error("Hook must be a nonempty JSON array of strings with absolute executable path.")
        if args.hook_cwd and not args.hook_cwd.is_dir():
            ap.error("hook-cwd must be an existing directory")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    nvidia = shutil.which("nvidia-smi")
    sensors, discovery_errors = discover_sensors()
    config = vars(args).copy()
    config = {k: str(v) if isinstance(v, Path) else v for k, v in config.items()}
    config.update(schema="GPT2031_R009.telemetry.v1", hook_argv=argv,
                  label_is_operator_declaration=True, physical_X9_verified_by_collector=False,
                  nvidia_smi=nvidia, max_hook_output_bytes=256 * 1024 * 1024)
    dump(output / "configuracao.json", config)
    inventory = {"utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                 "platform": platform.uname()._asdict(), "python": sys.version,
                 "cpu_count_os": os.cpu_count(), "affinity": None,
                 "clock": vars(time.get_clock_info("monotonic")),
                 "sensors": sensors, "sensor_discovery_errors": discovery_errors,
                 "nvidia_smi": nvidia,
                 "raw": [reading(p) for p in ["/proc/cpuinfo", "/proc/meminfo",
                           "/sys/fs/cgroup/cpu.max", "/sys/fs/cgroup/memory.max"]]}
    try:
        inventory["affinity"] = sorted(os.sched_getaffinity(0))
    except (AttributeError, OSError) as exc:
        inventory["affinity_error"] = repr(exc)
    dump(output / "inventario.json", inventory)
    hook, hook_out, hook_err, hook_result, hook_start = None, None, None, None, None
    samples_count, prev_cpu, prev_energy = 0, None, {}
    reason, error = "duration_complete", None
    t0 = time.monotonic()
    with (output / "eventos.jsonl").open("w") as events, (output / "amostras.jsonl").open("w") as samples:
        if nvidia:
            run_query([nvidia, "-q", "-x"], "gpu/inventory", output, args.query_timeout, events)
        else:
            append_json(events, {"kind": "gpu_unavailable", "reason": "nvidia-smi not in PATH"})
        try:
            if argv:
                hook_out, hook_err = (output / "hook.stdout").open("wb"), (output / "hook.stderr").open("wb")
                hook_start = time.monotonic_ns()
                # Defer raising during spawn/assignment: a signal must not leave an
                # unassigned child outside cleanup. No OS signal mask is inherited.
                with signal_scope.defer():
                    hook = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=hook_out,
                                            stderr=hook_err, shell=False, start_new_session=True,
                                            cwd=str(args.hook_cwd.resolve()) if args.hook_cwd else str(output))
                    append_json(events, {"kind": "hook_start", "pid": hook.pid, "argv": argv,
                                         "start_mono_ns": hook_start, "scope": "operator foreground command"})
                signal_scope.checkpoint()
            t0 = time.monotonic()
            deadline, next_sample = t0 + args.duration, t0
            while time.monotonic() < deadline:
                now = time.monotonic()
                if now < next_sample:
                    time.sleep(min(next_sample - now, deadline - now))
                    continue
                stamp = time.monotonic_ns()
                sample = {"index": samples_count, "mono_ns": stamp,
                          "elapsed_s": stamp / 1e9 - t0,
                          "utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                          "scheduled_lateness_s": max(0, now - next_sample),
                          "proc_stat": reading("/proc/stat"), "meminfo": reading("/proc/meminfo"),
                          "loadavg": reading("/proc/loadavg"), "collector_process": process_observation(os.getpid()),
                          "hook_process": process_observation(hook.pid) if hook and hook.poll() is None else None,
                          "hook_exit_code": hook.poll() if hook else None,
                          "cpu_utilization_percent": None, "sensors": [], "gpu": []}
                counters = cpu_counters(sample["proc_stat"]["raw"])
                if prev_cpu and counters:
                    total = counters["total_ticks"] - prev_cpu["total_ticks"]
                    idle = counters["idle_plus_iowait_ticks"] - prev_cpu["idle_plus_iowait_ticks"]
                    if total > 0 and 0 <= idle <= total:
                        sample["cpu_utilization_percent"] = 100 * (total - idle) / total
                prev_cpu = counters
                for sensor in sensors:
                    r = reading(sensor["path"])
                    r["read_mono_ns"] = time.monotonic_ns()
                    r["parsed"] = number(r["raw"], sensor["unit"], sensor["scale"])
                    if sensor["source"] == "powercap" and r["parsed"]["status"] == "ok":
                        value = r["parsed"]["value"]
                        previous = prev_energy.get(sensor["path"])
                        r["derived_average_power_W"] = None
                        if previous:
                            delta = value - previous[0]
                            delta_s = (r["read_mono_ns"] - previous[1]) / 1e9
                            if delta >= 0 and delta_s > 0:
                                r["derived_average_power_W"] = delta / delta_s
                            else:
                                r["derivation_status"] = "counter_decrease_or_invalid_interval; wrap/reset unresolved"
                        prev_energy[sensor["path"]] = value, r["read_mono_ns"]
                    sample["sensors"].append(r)
                if nvidia and time.monotonic() < deadline:
                    event, stdout_path = run_query([nvidia, "--query-gpu=" + ",".join(GPU_FIELDS),
                                                   "--format=csv,noheader,nounits"],
                                                  f"gpu/sample_{samples_count:05d}", output,
                                                  min(args.query_timeout, deadline - time.monotonic()), events)
                    sample["gpu_query"] = event
                    # Preserve original bytes in file even if UTF-8 decoding needs replacement.
                    sample["gpu"] = parse_gpu_stdout(stdout_path.read_text(errors="replace"))
                    sample["gpu_query_success"] = event.get("exit_code") == 0
                sample["sample_end_mono_ns"] = time.monotonic_ns()
                append_json(samples, sample)
                samples_count += 1
                if hook is not None and hook_output_budget_exceeded(output, config["max_hook_output_bytes"]):
                    reason = "hook_output_budget_exceeded"
                    break
                # Skip missed periods instead of making a burst of catch-up queries.
                next_sample = t0 + (math.floor((time.monotonic() - t0) / args.interval) + 1) * args.interval
        except ShutdownRequested as exc:
            reason = "signal_" + signal.Signals(exc.signum).name
        except KeyboardInterrupt:
            reason = "operator_interrupt"
        except Exception as exc:
            reason, error = "collector_error", repr(exc)
            append_json(events, {"kind": "error", "error": error})
        finally:
            # Further TERM/HUP are recorded while the first cleanup completes.
            signal_scope.raise_enabled = False
            hook_result = end_hook(hook, reason, events)
            if hook_result is not None:
                hook_result["start_mono_ns"] = hook_start
                hook_result["elapsed_s"] = (hook_result["end_mono_ns"] - hook_start) / 1e9
                hook_result["completed_before_cleanup"] = hook_result["exit_before_cleanup"] is not None
            if hook_out:
                hook_out.close()
            if hook_err:
                hook_err.close()
        if signal_scope.received:
            reason = "signal_" + signal_scope.received[0]["name"]
            append_json(events, {"kind": "collector_signals", "received": signal_scope.received})
        elif hook is not None and hook_output_budget_exceeded(output, config["max_hook_output_bytes"]):
            reason = "hook_output_budget_exceeded"
        elapsed = time.monotonic() - t0
        summary = {"schema": "GPT2031_R009.telemetry.v1", "label": args.label,
                   "reason": reason, "error": error, "elapsed_collection_and_cleanup_s": elapsed,
                   "received_signals": signal_scope.received,
                   "collector_exit_code": completion_exit_code(reason, signal_scope.received),
                   "samples": samples_count, "sensor_count": len(sensors),
                   "gpu_tool_available": nvidia is not None, "hook": hook_result,
                   "resource_self": usage(resource.RUSAGE_SELF),
                   "resource_waited_children_including_query_tools": usage(resource.RUSAGE_CHILDREN),
                   "hardware_identity_requires_operator_attestation": True,
                   "no_inference_claim_without_operator_runner_and_model_evidence": True}
        dump(output / "resumo.json", summary)
    manifest = []
    for p in sorted(output.rglob("*")):
        if p.is_file():
            with p.open("rb") as handle:
                digest = hashlib.file_digest(handle, "sha256").hexdigest()
            manifest.append({"path": str(p.relative_to(output)), "bytes": p.stat().st_size,
                             "sha256": digest})
    dump(output / "manifesto_sha256.json", manifest)
    print(json.dumps(summary, ensure_ascii=False, allow_nan=False))
    return completion_exit_code(reason, signal_scope.received)


def main():
    with ShutdownSignals() as signal_scope:
        try:
            return collect(signal_scope)
        except ShutdownRequested as exc:
            # Signal during setup before any hook exists. The context restores
            # the caller's previous TERM/HUP handlers even on this early exit.
            return 128 + exc.signum


if __name__ == "__main__":
    sys.exit(main())
