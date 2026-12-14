#!/usr/bin/env python3
"""SQLite process-crash/atomicity and snapshot bench. Synthetic; no DeerFlow claim.

All child process commands, output, SQL statements, database images and snapshots
are retained. os._exit is a process crash, not a hardware power interruption.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import sqlite3
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPT = Path(__file__).resolve()
TENANT = "synthetic-tenant"
POINTS = ["before_begin", "after_begin", "after_insert", "after_total", "after_receipt", "before_commit", "after_commit_before_ack", "after_ack"]


def stamp():
    return datetime.now(UTC).isoformat()


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def connect(db, trace):
    db, trace = Path(db), Path(trace)
    db.parent.mkdir(parents=True, exist_ok=True)
    trace.parent.mkdir(parents=True, exist_ok=True)
    log = trace.open("a", buffering=1)
    conn = sqlite3.connect(db, timeout=30, isolation_level=None)
    conn.set_trace_callback(lambda sql: log.write(json.dumps({"at_utc": stamp(), "pid": os.getpid(), "sql": sql}, ensure_ascii=False) + "\n"))
    conn.execute("PRAGMA busy_timeout=30000")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=FULL")
    return conn, log


def seed(db, trace):
    conn, log = connect(db, trace)
    conn.executescript("""
    CREATE TABLE events(tenant TEXT NOT NULL,event_id TEXT NOT NULL,tokens INTEGER NOT NULL,PRIMARY KEY(tenant,event_id));
    CREATE TABLE totals(tenant TEXT PRIMARY KEY,tokens INTEGER NOT NULL);
    CREATE TABLE receipts(delivery_id TEXT PRIMARY KEY,status TEXT NOT NULL);
    BEGIN IMMEDIATE;
    INSERT INTO events VALUES('synthetic-tenant','baseline',11);
    INSERT INTO totals VALUES('synthetic-tenant',11);
    COMMIT;
    """)
    conn.close()
    log.close()


def snapshot(db, trace):
    conn, log = connect(db, trace)
    conn.execute("BEGIN")
    out = {"observed_at_utc": stamp(), "events": conn.execute("SELECT tenant,event_id,tokens FROM events ORDER BY tenant,event_id").fetchall(), "totals": conn.execute("SELECT tenant,tokens FROM totals ORDER BY tenant").fetchall(), "receipts": conn.execute("SELECT delivery_id,status FROM receipts ORDER BY delivery_id").fetchall()}
    out["ledger_sum"] = sum(x[2] for x in out["events"])
    out["materialized_total"] = sum(x[1] for x in out["totals"])
    out["integrity_check"] = conn.execute("PRAGMA integrity_check").fetchall()
    out["journal_mode"] = conn.execute("PRAGMA journal_mode").fetchone()[0]
    out["synchronous"] = conn.execute("PRAGMA synchronous").fetchone()[0]
    conn.execute("COMMIT")
    conn.close()
    log.close()
    return out


def copy_db_files(db, destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    records = []
    for p in sorted(Path(db).parent.glob(Path(db).name + "*")):
        if not p.is_file():
            continue
        dest = destination / p.name
        shutil.copyfile(p, dest)
        data = dest.read_bytes()
        records.append({"filename": p.name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    write_json(destination / "FILES.json", records)
    return records


def writer(db, trace, delivery_id, crash_point, strategy):
    conn, log = connect(db, trace)

    def stage(name, **extra):
        print(json.dumps({"at_utc": stamp(), "pid": os.getpid(), "stage": name, "delivery_id": delivery_id, "strategy": strategy, **extra}), flush=True)
        if crash_point == name:
            os._exit(91)

    if strategy == "unsafe_event_first":
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("INSERT OR IGNORE INTO events VALUES(?,?,?)", (TENANT, "target", 19))
        conn.execute("COMMIT")
        stage("unsafe_event_committed_before_total")
        raise RuntimeError("Negative control must crash before total update")
    if strategy == "unsafe_total_first":
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("UPDATE totals SET tokens=tokens+19 WHERE tenant=?", (TENANT,))
        conn.execute("COMMIT")
        stage("unsafe_total_committed_before_event")
        raise RuntimeError("Negative control must crash before event insertion")
    stage("before_begin")
    conn.execute("BEGIN IMMEDIATE")
    stage("after_begin")
    cursor = conn.execute("INSERT OR IGNORE INTO events VALUES(?,?,?)", (TENANT, "target", 19))
    inserted = cursor.rowcount == 1
    stage("after_insert", inserted=inserted)
    if inserted:
        conn.execute("UPDATE totals SET tokens=tokens+19 WHERE tenant=?", (TENANT,))
    stage("after_total", inserted=inserted)
    status = "inserted" if inserted else "duplicate"
    conn.execute("INSERT INTO receipts VALUES(?,?)", (delivery_id, status))
    stage("after_receipt", status=status)
    stage("before_commit")
    conn.execute("COMMIT")
    stage("after_commit_before_ack")
    print(json.dumps({"ack": True, "delivery_id": delivery_id, "status": status}), flush=True)
    stage("after_ack")
    conn.close()
    log.close()


def child_command(db, trace, delivery, point="none", strategy="atomic"):
    return [sys.executable, str(SCRIPT), "writer", "--db", str(db), "--trace", str(trace), "--delivery", delivery, "--point", point, "--strategy", strategy]


def run_child(directory, name, command):
    started = stamp()
    proc = subprocess.run(command, capture_output=True, text=True, timeout=45)
    (directory / (name + ".stdout.txt")).write_text(proc.stdout)
    (directory / (name + ".stderr.txt")).write_text(proc.stderr)
    receipt = {"command": command, "started_at_utc": started, "completed_at_utc": stamp(), "returncode": proc.returncode}
    write_json(directory / (name + ".command.json"), receipt)
    return receipt


def read_skew_case(directory, explicit_transaction):
    directory.mkdir(parents=True, exist_ok=True)
    db = directory / "read_skew.sqlite3"
    init, log = connect(db, directory / "seed.sql.jsonl")
    init.executescript("CREATE TABLE runs(tokens INTEGER NOT NULL); CREATE TABLE batches(tokens INTEGER NOT NULL); BEGIN IMMEDIATE; INSERT INTO runs VALUES(100); INSERT INTO batches VALUES(200); COMMIT;")
    init.close()
    log.close()
    reader, rlog = connect(db, directory / "reader.sql.jsonl")
    writer_conn, wlog = connect(db, directory / "writer.sql.jsonl")
    if explicit_transaction:
        reader.execute("BEGIN")
    first = reader.execute("SELECT SUM(tokens) FROM runs").fetchone()[0]
    writer_conn.execute("BEGIN IMMEDIATE")
    writer_conn.execute("UPDATE runs SET tokens=130")
    writer_conn.execute("UPDATE batches SET tokens=240")
    writer_conn.execute("COMMIT")
    second = reader.execute("SELECT SUM(tokens) FROM batches").fetchone()[0]
    copy_db_files(db, directory / "database_while_connections_open")
    if explicit_transaction:
        reader.execute("COMMIT")
    after = {"runs": reader.execute("SELECT SUM(tokens) FROM runs").fetchone()[0], "batches": reader.execute("SELECT SUM(tokens) FROM batches").fetchone()[0]}
    reader.close()
    writer_conn.close()
    rlog.close()
    wlog.close()
    result = {"explicit_read_transaction": explicit_transaction, "initial_committed_state": {"runs": 100, "batches": 200, "sum": 300}, "new_committed_state": {"runs": 130, "batches": 240, "sum": 370}, "reader_first_runs": first, "reader_second_batches": second, "combined_read": first + second, "after_read_transaction": after, "expected_combined_read": 300 if explicit_transaction else 340, "qualification": "Two SQLite connections and two tables in one isolated WAL database; not an upstream application execution."}
    write_json(directory / "observations_complete.json", result)
    return result


def run():
    out = ROOT / "output"
    out.mkdir(parents=True, exist_ok=True)
    if (out / "summary.json").exists():
        raise SystemExit("Existing completed output preserved; choose a fresh output directory to rerun.")
    checks, case_records = [], []

    def check(name, observed, expected, category):
        checks.append({"check_id": name, "category": category, "observed": observed, "expected": expected, "pass": observed == expected})

    for point in POINTS:
        directory = out / "atomic" / point
        directory.mkdir(parents=True, exist_ok=True)
        db = directory / "database" / "ledger.sqlite3"
        seed(db, directory / "seed.sql.jsonl")
        before = snapshot(db, directory / "snapshot_before.sql.jsonl")
        write_json(directory / "before.json", before)
        first = run_child(directory, "crash", child_command(db, directory / "crash.sql.jsonl", "initial-delivery", point))
        copy_db_files(db, directory / "database_immediately_after_process_exit")
        recovered = snapshot(db, directory / "recovered.sql.jsonl")
        write_json(directory / "recovered_before_replay.json", recovered)
        snapshots = []
        replays = []
        for number in (1, 2):
            replays.append(run_child(directory, "replay_" + str(number), child_command(db, directory / ("replay_" + str(number) + ".sql.jsonl"), "replay-" + str(number))))
            state = snapshot(db, directory / ("snapshot_replay_" + str(number) + ".sql.jsonl"))
            write_json(directory / ("after_replay_" + str(number) + ".json"), state)
            snapshots.append(state)
        committed = point in {"after_commit_before_ack", "after_ack"}
        check(point + "_exit", first["returncode"], 91, "process_crash")
        check(point + "_recovered_pair", [recovered["ledger_sum"], recovered["materialized_total"]], [30, 30] if committed else [11, 11], "atomic_recovery")
        check(point + "_replay_exits", [p["returncode"] for p in replays], [0, 0], "replay")
        for number, state in enumerate(snapshots, 1):
            check(point + "_replay_" + str(number) + "_pair", [state["ledger_sum"], state["materialized_total"]], [30, 30], "conservation")
        check(point + "_receipt_count", len(snapshots[-1]["receipts"]), 3 if committed else 2, "receipt_atomicity")
        check(point + "_single_insert_receipt", sum(r[1] == "inserted" for r in snapshots[-1]["receipts"]), 1, "deduplication")
        check(point + "_integrity", snapshots[-1]["integrity_check"], [("ok",)], "database_integrity")
        case_records.append({"case": point, "category": "atomic", "crash_exit": first["returncode"], "recovered": recovered, "after_each_replay": snapshots})

    for strategy, crash_point, expected_total in [("unsafe_event_first", "unsafe_event_committed_before_total", 11), ("unsafe_total_first", "unsafe_total_committed_before_event", 49)]:
        directory = out / "negative_controls" / strategy
        directory.mkdir(parents=True, exist_ok=True)
        db = directory / "database" / "ledger.sqlite3"
        seed(db, directory / "seed.sql.jsonl")
        write_json(directory / "before.json", snapshot(db, directory / "snapshot_before.sql.jsonl"))
        crashed = run_child(directory, "crash", child_command(db, directory / "crash.sql.jsonl", "unsafe-initial", crash_point, strategy))
        copy_db_files(db, directory / "database_immediately_after_process_exit")
        recovered = snapshot(db, directory / "recovered.sql.jsonl")
        write_json(directory / "recovered_before_replay.json", recovered)
        replays, states = [], []
        for number in (1, 2):
            replays.append(run_child(directory, "replay_" + str(number), child_command(db, directory / ("replay_" + str(number) + ".sql.jsonl"), "safe-replay-" + str(number))))
            state = snapshot(db, directory / ("snapshot_replay_" + str(number) + ".sql.jsonl"))
            write_json(directory / ("after_replay_" + str(number) + ".json"), state)
            states.append(state)
        check(strategy + "_exit", crashed["returncode"], 91, "negative_control")
        check(strategy + "_replay_exits", [r["returncode"] for r in replays], [0, 0], "negative_control")
        for number, state in enumerate(states, 1):
            check(strategy + "_replay_" + str(number) + "_mismatch", [state["ledger_sum"], state["materialized_total"]], [30, expected_total], "expected_falsification")
        case_records.append({"case": strategy, "category": "negative_control", "recovered": recovered, "after_each_replay": states})

    directory = out / "concurrency"
    directory.mkdir(parents=True, exist_ok=True)
    db = directory / "database" / "ledger.sqlite3"
    seed(db, directory / "seed.sql.jsonl")
    write_json(directory / "before.json", snapshot(db, directory / "snapshot_before.sql.jsonl"))
    procs = []
    for number in range(8):
        command = child_command(db, directory / ("writer_" + str(number) + ".sql.jsonl"), "concurrent-delivery-" + str(number))
        procs.append((number, command, stamp(), subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)))
    receipts = []
    for number, command, started, process in procs:
        stdout, stderr = process.communicate(timeout=45)
        (directory / ("writer_" + str(number) + ".stdout.txt")).write_text(stdout)
        (directory / ("writer_" + str(number) + ".stderr.txt")).write_text(stderr)
        receipt = {"command": command, "started_at_utc": started, "completed_at_utc": stamp(), "returncode": process.returncode}
        write_json(directory / ("writer_" + str(number) + ".command.json"), receipt)
        receipts.append(receipt)
    final = snapshot(db, directory / "snapshot_after.sql.jsonl")
    write_json(directory / "after.json", final)
    check("concurrent_8_exits", [r["returncode"] for r in receipts], [0] * 8, "concurrency")
    check("concurrent_pair", [final["ledger_sum"], final["materialized_total"]], [30, 30], "concurrency")
    check("concurrent_receipts", len(final["receipts"]), 8, "concurrency")
    check("concurrent_exactly_one_insert", sum(r[1] == "inserted" for r in final["receipts"]), 1, "concurrency")
    check("concurrent_seven_duplicates", sum(r[1] == "duplicate" for r in final["receipts"]), 7, "concurrency")
    case_records.append({"case": "8_concurrent_processes", "category": "concurrency", "after": final})

    for transaction in (False, True):
        key = "with_transaction" if transaction else "without_transaction"
        state = read_skew_case(out / "read_skew" / key, transaction)
        check("read_skew_" + key, state["combined_read"], 300 if transaction else 340, "snapshot_consistency")
        check("read_skew_" + key + "_new_state", state["after_read_transaction"], {"runs": 130, "batches": 240}, "snapshot_consistency")
        case_records.append({"case": key, "category": "read_skew", "observations": state})

    (out / "checks_complete.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False, allow_nan=False) + "\n" for x in checks))
    write_json(out / "all_cases_complete.json", case_records)
    summary = {"cases": len(case_records), "atomic_crash_cases": 8, "negative_crash_controls": 2, "actual_os_exit_91_crashes": 10, "replay_processes": 20, "concurrent_processes": 8, "subprocesses_total": 38, "read_skew_cases": 2, "checks": len(checks), "passed": sum(c["pass"] for c in checks), "failed": sum(not c["pass"] for c in checks), "atomic_final_ledger_and_total": [30, 30], "negative_event_first_ledger_and_total": [30, 11], "negative_total_first_ledger_and_total": [30, 49], "read_skew_without_transaction": 340, "read_skew_with_transaction": 300, "limitations": ["Synthetic isolated SQLite schema; not DeerFlow code or a demonstrated upstream defect.", "os._exit(91) simulates abrupt process termination, not hardware power loss.", "WAL and synchronous=FULL are used; physical fsync durability and filesystem failures are not tested.", "Read-skew control uses two SQLite connections; production transaction boundaries are not inferred.", "Replay deliveries have distinct receipt IDs; this experiment does not test replay of an already-used receipt ID."]}
    write_json(out / "summary.json", summary)
    write_json(out / "versions.json", {"python": sys.version, "sqlite_runtime": sqlite3.sqlite_version, "platform": platform.platform(), "completed_at_utc": stamp(), "author": "GPT-6 Astra Pro / upstream_review", "script_sha256": hashlib.sha256(SCRIPT.read_bytes()).hexdigest(), "pragma_journal_mode": "wal", "pragma_synchronous": "FULL (2)"})
    print(json.dumps(summary, indent=2))
    if summary["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["run", "writer"])
    parser.add_argument("--db")
    parser.add_argument("--trace")
    parser.add_argument("--delivery")
    parser.add_argument("--point", default="none")
    parser.add_argument("--strategy", default="atomic")
    args = parser.parse_args()
    if args.mode == "writer":
        writer(args.db, args.trace, args.delivery, args.point, args.strategy)
    else:
        run()
