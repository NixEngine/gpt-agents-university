#!/usr/bin/env python3
"""One bounded local SIGTERM test; no X9 or inference claim."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parent
OUT = BASE / "validacao_sigterm_local_01"
OUT.mkdir(exist_ok=False)
spec = importlib.util.spec_from_file_location("collector", BASE / "coletor_x9.py")
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)
hook_file = OUT / "hook_argv.json"
collector.dump(hook_file, [sys.executable, "-c", "import time; print('LOCAL_SIGNAL_TEST_NO_INFERENCE', flush=True); time.sleep(20)"])
argv = [sys.executable, str(BASE / "coletor_x9.py"), "--output", str(OUT / "coleta"),
        "--label", "executor_local_nao_X9_SIGTERM_sem_inferencia", "--duration", "10",
        "--interval", "0.25", "--hook-argv-json", str(hook_file)]
started, hook_pid, forced_cleanup, timed_out = time.monotonic(), None, [], False
with (OUT / "collector.stdout").open("wb") as out, (OUT / "collector.stderr").open("wb") as err:
    p = subprocess.Popen(argv, stdout=out, stderr=err, stdin=subprocess.DEVNULL,
                         shell=False, start_new_session=True)
    try:
        events_path = OUT / "coleta" / "eventos.jsonl"
        while time.monotonic() - started < 4:
            if events_path.exists():
                for line in events_path.read_text().splitlines():
                    try:
                        item = json.loads(line)
                    except ValueError:
                        continue
                    if item.get("kind") == "hook_start":
                        hook_pid = item["pid"]
            if hook_pid is not None or p.poll() is not None:
                break
            time.sleep(.02)
        if hook_pid is None:
            raise RuntimeError("No own hook start observed within bounded setup interval")
        before = collector.reading(f"/proc/{hook_pid}/stat")
        time.sleep(max(0, 2 - (time.monotonic() - started)))
        signal_sent_mono_ns = time.monotonic_ns()
        p.send_signal(signal.SIGTERM)
        try:
            exit_code = p.wait(timeout=6)
        except subprocess.TimeoutExpired:
            timed_out = True
            raise RuntimeError("Collector did not finish within six seconds after SIGTERM")
        after = collector.reading(f"/proc/{hook_pid}/stat")
        try:
            os.killpg(hook_pid, 0)
            group_absent = False
        except ProcessLookupError:
            group_absent = True
        result = json.loads((OUT / "coleta" / "resumo.json").read_text())
        manifest = json.loads((OUT / "coleta" / "manifesto_sha256.json").read_text())
        previous = {sig: signal.getsignal(sig) for sig in (signal.SIGTERM, signal.SIGHUP)}
        with collector.ShutdownSignals():
            installed = all(signal.getsignal(sig) != previous[sig] for sig in previous)
        restored = all(signal.getsignal(sig) == previous[sig] for sig in previous)
        fixture = OUT / "fixture_budget"
        fixture.mkdir()
        (fixture / "hook.stdout").write_bytes(b"ab")
        (fixture / "hook.stderr").write_bytes(b"cd")
        checks = {
            "hook_started": hook_pid is not None,
            "collector_SIGTERM_status_143": exit_code == 143,
            "summary_status_matches_process": result["collector_exit_code"] == exit_code,
            "summary_signal_reason": result["reason"] == "signal_SIGTERM",
            "signal_recorded": result["received_signals"][0]["number"] == signal.SIGTERM,
            "hook_reaped_with_SIGTERM": result["hook"]["exit_code"] == -15,
            "hook_no_proc_entry": after["raw"] is None,
            "hook_process_group_absent": group_absent,
            "stdout_preserved": (OUT / "coleta" / "hook.stdout").read_text() == "LOCAL_SIGNAL_TEST_NO_INFERENCE\n",
            "all_manifest_hashes_match": all(hashlib.sha256((OUT / "coleta" / row["path"]).read_bytes()).hexdigest() == row["sha256"] for row in manifest),
            "temporary_handlers_installed": installed,
            "previous_handlers_restored": restored,
            "budget_counts_both_files_without_PID_test": collector.hook_output_budget_exceeded(fixture, 3),
            "budget_equal_is_not_exceeded": not collector.hook_output_budget_exceeded(fixture, 4),
            "budget_exit_is_nonzero_2": collector.completion_exit_code("hook_output_budget_exceeded", []) == 2,
            "normal_exit_remains_0": collector.completion_exit_code("duration_complete", []) == 0,
        }
        record = {"scope": "One actual local SIGTERM plus small pure-function fixtures; not X9/inference",
                  "argv": argv, "signal_sent_mono_ns": signal_sent_mono_ns,
                  "elapsed_s": time.monotonic() - started, "collector_exit_code": exit_code,
                  "before_hook_proc": before, "after_hook_proc": after,
                  "hook_process_group_absent": group_absent, "checks": checks,
                  "passed": sum(checks.values()), "failed": sum(not v for v in checks.values()),
                  "collector_sha256": hashlib.sha256((BASE / "coletor_x9.py").read_bytes()).hexdigest()}
        collector.dump(OUT / "verificacao.json", record)
        print(json.dumps({"passed": record["passed"], "failed": record["failed"],
                          "elapsed_s": record["elapsed_s"], "collector_exit_code": exit_code,
                          "hook_process_group_absent": group_absent}))
        if not all(checks.values()):
            raise RuntimeError("A targeted signal verification failed")
    finally:
        if p.poll() is None:
            p.kill()
            p.wait(timeout=2)
            forced_cleanup.append("collector_killed_after_test_failure")
        if hook_pid is not None:
            try:
                os.killpg(hook_pid, signal.SIGKILL)
                forced_cleanup.append("own_hook_group_killed_after_test")
            except ProcessLookupError:
                pass
        collector.dump(OUT / "test_cleanup.json", {"forced_cleanup": forced_cleanup,
                                                    "collector_timeout": timed_out})
