#!/usr/bin/env python3
"""Isolated execution of version-pinned DeerFlow PR 9272 AST nodes.

This is NOT an application, SQLAlchemy, HTTP, or production integration test.
The route body, response models, batch projection and usage helpers are loaded
from archived upstream source. Only decorators/imports and database, auth,
pricing and wall-clock boundaries are replaced. All fixtures are synthetic.
Every route input, output and selection trace is retained without sampling.
"""
from __future__ import annotations

import ast
import asyncio
import copy
import hashlib
import importlib.metadata
import json
import logging
import math
import platform
import re
import sys
from datetime import UTC, datetime, time, timedelta, timezone as fixed_timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any, NamedTuple
from zoneinfo import TZPATH, ZoneInfo, ZoneInfoNotFoundError

from fastapi import HTTPException, Query, Request
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
HEAD = "4fb718b988a175a500bec8eb48261394ef0794e8"
BASE = "eae22eae8b594d29959230f1ca6dfeea2d1bcfb2"
ROUTER = Path("backend/app/gateway/routers/console.py")
BATCH = ROOT / "head/backend/packages/harness/deerflow/persistence/subagent_batches/sql.py"
TIME_HELPERS = ROOT / "head/backend/packages/harness/deerflow/utils/time.py"
OUT = ROOT / "ast_results"


def utc(value: str | datetime | None) -> datetime | None:
    if value is None:
        return None
    value = datetime.fromisoformat(value) if isinstance(value, str) else value
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


def serializable(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, SimpleNamespace):
        return vars(value)
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, set):
        return sorted(value)
    raise TypeError(type(value).__name__)


def dumps(value: Any, **kwargs: Any) -> str:
    return json.dumps(value, default=serializable, ensure_ascii=False, allow_nan=False, **kwargs)


class Predicate:
    def __init__(self, expr: "Expr", operator: str, value: Any):
        self.expr, self.operator, self.value = expr, operator, value

    def matches(self, row: dict[str, Any]) -> bool:
        lhs = row[self.expr.table].get(self.expr.key)
        rhs = self.value
        if isinstance(rhs, Expr):
            rhs = row[rhs.table].get(rhs.key)
        if self.operator == "is_not":
            return lhs is not rhs
        if self.operator == "eq":
            return lhs == rhs
        if lhs is None or rhs is None:
            return False  # SQL comparison with NULL is not true.
        if isinstance(lhs, datetime) and isinstance(rhs, datetime):
            lhs, rhs = utc(lhs), utc(rhs)
        if self.operator == "ge":
            return lhs >= rhs
        raise AssertionError(self.operator)

    def as_dict(self) -> dict[str, Any]:
        rhs = f"{self.value.table}.{self.value.key}" if isinstance(self.value, Expr) else self.value
        return {"field": f"{self.expr.table}.{self.expr.key}", "operator": self.operator, "value": rhs}


class Expr:
    def __init__(self, table: str, key: str):
        self.table, self.key = table, key

    def __eq__(self, other: Any) -> Predicate:
        return Predicate(self, "eq", other)

    def __ge__(self, other: Any) -> Predicate:
        return Predicate(self, "ge", other)

    def is_not(self, other: Any) -> Predicate:
        return Predicate(self, "is_not", other)


RunRow = type("RunRow", (), {key: Expr("run", key) for key in ("operation_kind", "created_at", "user_id")})
SubagentBatchItemRow = type("SubagentBatchItemRow", (), {key: Expr("item", key) for key in ("id", "batch_id", "model_name", "token_usage", "completed_at", "updated_at")})
SubagentBatchRow = type("SubagentBatchRow", (), {key: Expr("batch", key) for key in ("id", "user_id", "thread_id")})


class Select:
    def __init__(self, *columns: Any):
        self.columns, self.predicates = columns, []
        self.kind = "run" if columns == (RunRow,) else "batch"

    def where(self, *predicates: Predicate) -> "Select":
        self.predicates.extend(predicates)
        return self

    def join(self, table: Any, predicate: Predicate) -> "Select":
        self.predicates.append(predicate)
        return self


class Result:
    def __init__(self, rows: list[Any]):
        self.rows = rows

    def scalars(self) -> "Result":
        return self

    def all(self) -> list[Any]:
        return self.rows


class Session:
    def __init__(self, factory: "SessionFactory"):
        self.factory = factory

    async def __aenter__(self) -> "Session":
        return self

    async def __aexit__(self, *args: Any) -> None:
        return None

    async def execute(self, query: Select) -> Result:
        # The supplied data are one-row-per-primary-key snapshots. No real SQL
        # or transaction-isolation behavior is modeled by this small adapter.
        if query.kind == "run":
            wrapped = [{"run": x} for x in self.factory.runs]
        else:
            wrapped = [{"item": x, "batch": {"id": x["batch_id"], "user_id": x["user_id"], "thread_id": x["thread_id"]}} for x in self.factory.items]
        accepted = [x for x in wrapped if all(p.matches(x) for p in query.predicates)]
        self.factory.trace.append({"query_kind": query.kind, "predicates": [p.as_dict() for p in query.predicates], "candidate_count": len(wrapped), "accepted_count": len(accepted), "accepted_ids": [x["run"]["run_id"] if query.kind == "run" else x["item"]["id"] for x in accepted]})
        if query.kind == "run":
            return Result([SimpleNamespace(**x["run"]) for x in accepted])
        return Result([tuple(x[col.table][col.key] for col in query.columns) for x in accepted])


class SessionFactory:
    def __init__(self, runs: list[dict[str, Any]], items: list[dict[str, Any]]):
        self.runs, self.items, self.trace = runs, items, []
        assert len({r["run_id"] for r in runs}) == len(runs), "Run PK uniqueness required"
        assert len({r["id"] for r in items}) == len(items), "Item PK uniqueness required"

    def __call__(self) -> Session:
        return Session(self)


class FrozenDatetime(datetime):
    instant = datetime(2026, 12, 14, 12, tzinfo=UTC)

    @classmethod
    def now(cls, tz: Any = None) -> datetime:
        return cls.instant.replace(tzinfo=None) if tz is None else cls.instant.astimezone(tz)


EXTRACTIONS: list[dict[str, Any]] = []


def extracted(path: Path, names: set[str], methods: dict[str, set[str]] | None = None) -> ast.Module:
    content = path.read_text()
    body: list[ast.AST] = [ast.ImportFrom(module="__future__", names=[ast.alias(name="annotations")], level=0)]
    for node in ast.parse(content, filename=str(path)).body:
        node_names = set()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            node_names.add(node.name)
        elif isinstance(node, ast.Assign):
            node_names = {t.id for t in node.targets if isinstance(t, ast.Name)}
        if not node_names & names:
            continue
        record = {"path": str(path.relative_to(ROOT)), "names": sorted(node_names), "first_line": node.lineno, "last_line": node.end_lineno, "source_sha256": hashlib.sha256(ast.get_source_segment(content, node).encode()).hexdigest(), "removed_decorators": []}
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            record["removed_decorators"] = [ast.unparse(d) for d in node.decorator_list]
            node.decorator_list = []
        if isinstance(node, ast.ClassDef) and methods and node.name in methods:
            record["retained_methods"] = sorted(methods[node.name])
            node.body = [m for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name in methods[node.name]]
        EXTRACTIONS.append(record)
        body.append(node)
    return ast.fix_missing_locations(ast.Module(body=body, type_ignores=[]))


def load_scope(branch: str) -> dict[str, Any]:
    env: dict[str, Any] = {"__name__": "synthetic_" + branch, "asyncio": asyncio, "math": math, "re": re, "UTC": UTC, "datetime": datetime, "time": time, "timedelta": timedelta, "fixed_timezone": fixed_timezone, "ZoneInfo": ZoneInfo, "ZoneInfoNotFoundError": ZoneInfoNotFoundError, "NamedTuple": NamedTuple, "Any": Any, "BaseModel": BaseModel, "Field": Field, "HTTPException": HTTPException, "Query": Query, "Request": Request, "select": Select, "RunRow": RunRow, "SubagentBatchItemRow": SubagentBatchItemRow, "SubagentBatchRow": SubagentBatchRow}
    exec(compile(extracted(TIME_HELPERS, {"_UNIX_TIMESTAMP_PATTERN", "coerce_iso"}), str(TIME_HELPERS), "exec"), env)
    batch_names = {"_USAGE_COUNTERS", "_usage_count", "_accumulate_token_usage", "_item_usage_entries", "SubagentBatchRepository"}
    exec(compile(extracted(BATCH, batch_names, {"SubagentBatchRepository": {"__init__", "list_item_token_usage"}}), str(BATCH), "exec"), env)
    names = {"ConsoleUsageDay", "ConsoleUsageModelBreakdown", "ConsoleUsageResponse", "_ModelPricing", "_as_utc", "_pricing_currency", "_SNAPSHOT_SUFFIX", "_lookup_pricing", "_token_cost", "_token_count", "_usage_is_missing", "_has_missing_usage", "_run_cost", "console_usage"}
    source = ROOT / branch / ROUTER
    exec(compile(extracted(source, names), str(source), "exec"), env)
    # Extracted classes live in a synthetic module: explicitly resolve their
    # forward annotations using the same extracted globals.
    env["ConsoleUsageResponse"].model_rebuild(_types_namespace=env)
    env["_build_pricing_map"] = lambda: {}
    env["logger"] = logging.getLogger("isolated_ast")
    return env


def run_row(run_id: str, at: str | datetime, tokens: int, updated: str | datetime | None = None, model: str | None = "synthetic-model", usage: dict[str, Any] | None = None, **extra: Any) -> dict[str, Any]:
    return {"run_id": run_id, "thread_id": "synthetic-thread", "user_id": "synthetic-user", "operation_kind": "run", "created_at": utc(at), "updated_at": utc(updated or at), "status": "success", "total_tokens": tokens, "total_input_tokens": tokens, "total_output_tokens": 0, "model_name": model, "token_usage_by_model": {model: {"total_tokens": tokens, "input_tokens": tokens, "output_tokens": 0}} if usage is None and model else (usage or {}), **extra}


def batch_item(item_id: str, at: str | datetime, tokens: int, attempts: list[tuple[str, int]] | None = None, completed: bool = True, **extra: Any) -> dict[str, Any]:
    usage: dict[str, Any] = {"total_tokens": tokens, "input_tokens": tokens, "output_tokens": 0, "cache_read_tokens": 0}
    if attempts is not None:
        usage["attempts"] = [{"at": utc(t).isoformat(), "by_model": {"synthetic-model": {"total_tokens": n, "input_tokens": n, "output_tokens": 0}}} for t, n in attempts]
    return {"id": item_id, "batch_id": "synthetic-batch", "user_id": "synthetic-user", "thread_id": "synthetic-thread", "model_name": "synthetic-model", "token_usage": usage, "completed_at": utc(at) if completed else None, "updated_at": utc(at), **extra}


CALLS: list[dict[str, Any]] = []
CHECKS: list[dict[str, Any]] = []
SCOPES: dict[str, dict[str, Any]] = {}


async def query(label: str, *, branch: str = "head", now: str = "2026-12-14T12:00:00Z", days: int = 7, zone: str | None = "UTC", offset: int = 0, runs: list[dict[str, Any]] | None = None, items: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    scope = SCOPES[branch]
    sf = SessionFactory(copy.deepcopy(runs or []), copy.deepcopy(items or []))
    async def current_user(request: Any) -> str:
        return "synthetic-user"
    scope["_session_factory_or_503"] = lambda: sf
    scope["get_current_user"] = current_user
    scope["datetime"] = FrozenDatetime
    FrozenDatetime.instant = utc(now)
    params = {"request": None, "days": days, "tz_offset_minutes": offset}
    if branch == "head":
        params["timezone"] = zone
    record = {"case_id": label, "branch": branch, "source_commit": HEAD if branch == "head" else BASE, "input": {"now_utc": utc(now), "days": days, "timezone": zone if branch == "head" else None, "tz_offset_minutes": offset, "runs": sf.runs, "items": sf.items}, "boundary_replacements": {"database": "read-only in-memory predicate adapter, UTC-normalized datetime comparisons", "current_user": "synthetic-user", "pricing": "empty map", "clock": "frozen per fixture", "HTTP_decorators": "removed; no actual HTTP stack"}}
    try:
        response = await scope["console_usage"](**params)
        record["output"] = response.model_dump(mode="json")
        record["route_status"] = "return"
    except HTTPException as exc:
        record["output"] = {"status_code": exc.status_code, "detail": exc.detail}
        record["route_status"] = "HTTPException"
    record["selection_trace"] = sf.trace
    CALLS.append(record)
    return record["output"]


def expect(name: str, observed: Any, expected: Any, classification: str = "contract") -> None:
    CHECKS.append({"check_id": name, "observed": observed, "expected": expected, "pass": observed == expected, "classification": classification})


def nonzero(result: dict[str, Any]) -> dict[str, int]:
    return {d["date"]: d["total_tokens"] for d in result["days"] if d["total_tokens"]}


async def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    SCOPES.update({branch: load_scope(branch) for branch in ("base", "head")})
    for suffix, now, at, offset, day, in_week in [
        ("autumn", "2026-11-06T12:00:00Z", "2026-10-31T04:30:00Z", -300, "2026-10-31", True),
        ("spring", "2026-03-13T12:00:00Z", "2026-03-07T04:30:00Z", -240, "2026-03-06", False),
    ]:
        for with_batch in (False, True):
            rows = [run_row("dst-run", at, 1200)]
            items = [batch_item("dst-item", at, 50)] if with_batch else []
            total = 1250 if with_batch else 1200
            tag = suffix + ("_mixed" if with_batch else "_run")
            results = {}
            for branch, zone, policy in [("base", None, "base_fixed"), ("head", None, "head_fixed"), ("head", "America/New_York", "head_iana")]:
                for window in (7, 30):
                    r = await query(f"{tag}_{policy}_{window}", branch=branch, now=now, days=window, zone=zone, offset=offset, runs=rows, items=items)
                    results[(policy, window)] = r
            expect(tag + "_iana_7", results[("head_iana", 7)]["total_tokens"], total if in_week else 0, "DST correction")
            expect(tag + "_iana_30_date", nonzero(results[("head_iana", 30)]), {day: total}, "DST correction")
            for window in (7, 30):
                expect(tag + f"_legacy_unchanged_{window}", results[("head_fixed", window)], results[("base_fixed", window)], "backward compatibility")
            expect(tag + "_fixed_7", results[("base_fixed", 7)]["total_tokens"], 0 if in_week else total, "reproduced legacy calendar mismatch")

    # Offset changes need not be one hour and need not occur at 02:00.
    for label, zone, now, at, offset, expected_day, expected_week in [
        ("lord_howe_30_min", "Australia/Lord_Howe", "2026-04-11T12:00:00Z", "2026-04-04T13:10:00Z", 630, "2026-04-05", 200),
        ("berlin_autumn", "Europe/Berlin", "2026-10-31T12:00:00Z", "2026-10-24T22:30:00Z", 60, "2026-10-25", 200),
        ("sao_paulo_missing_midnight", "America/Sao_Paulo", "2018-11-10T12:00:00Z", "2018-11-04T02:30:00Z", -120, "2018-11-03", 0),
        ("apia_missing_day", "Pacific/Apia", "2012-01-05T12:00:00Z", "2011-12-29T10:30:00Z", 840, "2011-12-29", 0),
    ]:
        rows = [run_row(label, at, 200)]
        for branch, policy_zone, policy in [("base", None, "base_fixed"), ("head", zone, "head_iana")]:
            for days in (7, 30):
                out = await query(f"{label}_{policy}_{days}", branch=branch, now=now, days=days, zone=policy_zone, offset=offset, runs=rows)
                if policy == "head_iana":
                    if days == 7:
                        expect(label + "_iana_window", out["total_tokens"], expected_week, "historical/calendar edge")
                    else:
                        expect(label + "_iana_day", nonzero(out), {expected_day: 200}, "historical/calendar edge")

    # This models updates of one stored run, not the runtime's resume protocol.
    created = "2026-12-13T02:55:00Z"  # Sao Paulo: Dec 12 23:55.
    first, later = "2026-12-13T02:56:00Z", "2026-12-13T03:04:00Z"
    for tokens, stamp, label in [(100, first, "before_resume"), (300, later, "after_resume")]:
        rows = [run_row("persistent-run", created, tokens, updated=stamp)]
        for days in (1, 7):
            result = await query(f"same_run_{label}_{days}", now="2026-12-13T12:00:00Z", days=days, zone="America/Sao_Paulo", offset=-180, runs=rows)
            expect(f"same_run_{label}_{days}", nonzero(result), {} if days == 1 else {"2026-12-12": tokens}, "run-start attribution")
    attempts = [(first, 100), (later, 200)]
    item = batch_item("persistent-item", later, 300, attempts=attempts)
    for days in (1, 7):
        result = await query(f"batch_across_midnight_{days}", now="2026-12-13T12:00:00Z", days=days, zone="America/Sao_Paulo", offset=-180, items=[item])
        expect(f"batch_across_midnight_{days}", nonzero(result), {"2026-12-13": 200} if days == 1 else {"2026-12-12": 100, "2026-12-13": 200}, "attempt-write attribution")
        if days == 7:
            expect("batch_item_count_is_not_additive_across_days", {"sum_day_items": sum(d["batch_items"] for d in result["days"]), "window_unique_items": result["total_batch_items"]}, {"sum_day_items": 2, "window_unique_items": 1}, "distinct-count semantics, no duplicated tokens")
    # A no-consumption retry moves updated_at, while attempts keep their time.
    retry_at = "2026-12-14T12:00:00Z"
    retried = batch_item("persistent-item", retry_at, 300, attempts=attempts, completed=False)
    before = await query("batch_recorded_attempts_before_retry", days=7, zone="America/Sao_Paulo", items=[item])
    after = await query("batch_recorded_attempts_after_retry", days=7, zone="America/Sao_Paulo", items=[retried])
    expect("recorded_attempt_dates_survive_retry", after, before, "attempt timestamps retained")
    legacy_before = batch_item("legacy-item", first, 100)
    legacy_after = batch_item("legacy-item", retry_at, 100, completed=False)
    old = await query("batch_legacy_before_retry", days=7, zone="America/Sao_Paulo", items=[legacy_before])
    new = await query("batch_legacy_after_retry", days=7, zone="America/Sao_Paulo", items=[legacy_after])
    expect("legacy_before_retry_day", nonzero(old), {"2026-12-12": 100}, "legacy fallback")
    expect("legacy_after_retry_day_moves", nonzero(new), {"2026-12-14": 100}, "known limitation of mutable fallback, not introduced by PR")
    expect("legacy_retry_total_preserved", new["total_tokens"], old["total_tokens"], "conservation")

    folded = [run_row("fold0", "2026-11-01T05:30:00Z", 100), run_row("fold1", "2026-11-01T06:30:00Z", 200)]
    folded_result = await query("fold_both_distinct_instants", now="2026-11-01T15:00:00Z", days=1, zone="America/New_York", offset=-300, runs=folded)
    expect("fold_no_dedup_by_wall_clock", {"tokens": folded_result["total_tokens"], "runs": folded_result["total_runs"]}, {"tokens": 300, "runs": 2}, "fold conservation")

    # An upper UTC cutoff is not present; only date-bucket membership limits it.
    boundary = utc("2026-12-07T18:15:00Z")  # Kathmandu, Dec 8 00:00.
    end = utc("2026-12-14T18:15:00Z")  # Kathmandu, Dec 15 00:00.
    boundary_rows = [run_row("before_start", boundary - timedelta(microseconds=1), 11), run_row("at_start", boundary, 13), run_row("after_start", boundary + timedelta(microseconds=1), 17), run_row("before_end_future_today", end - timedelta(microseconds=1), 19), run_row("at_end", end, 23), run_row("after_end", end + timedelta(microseconds=1), 29)]
    result = await query("midnight_half_open_bucket_membership", zone="Asia/Kathmandu", offset=345, runs=boundary_rows)
    expect("midnight_membership_total", result["total_tokens"], 49, "start included/end date excluded")
    expect("same_day_future_accepted", nonzero(result), {"2026-12-08": 30, "2026-12-14": 19}, "synthetic future-data limitation")

    for invalid in ("Invalid/Zone", "", "+05:00", "../etc/passwd"):
        result = await query("invalid_zone_" + repr(invalid), zone=invalid)
        expect("invalid_zone_" + repr(invalid), result, {"status_code": 422, "detail": "Invalid time zone"}, "explicit invalid IANA name")
    precedence = await query("iana_precedes_conflicting_offset", now="2026-11-06T12:00:00Z", zone="America/New_York", offset=480, runs=[run_row("zone-precedence", "2026-10-31T04:30:00Z", 1200)])
    expect("iana_precedes_conflicting_offset", nonzero(precedence), {"2026-10-31": 1200}, "zone authority")

    # Malformed snapshot diagnostics. These show unvalidated invariants, not a
    # claim that the production writer creates these states.
    inconsistent = run_row("inconsistent-model-map", "2026-12-14T10:00:00Z", 300, usage={"synthetic-model": {"total_tokens": 250, "input_tokens": 250, "output_tokens": 0}})
    result = await query("inconsistent_model_snapshot", runs=[inconsistent])
    expect("model_sum_not_enforced_on_malformed_row", {"total": result["total_tokens"], "model_sum": sum(m["tokens"] for m in result["by_model"].values())}, {"total": 300, "model_sum": 250}, "adversarial malformed snapshot")
    duplicated = batch_item("duplicate-attempt-input", retry_at, 100, attempts=[(retry_at, 100), (retry_at, 100)])
    result = await query("duplicate_attempt_content_injected", items=[duplicated])
    expect("duplicate_attempt_content_not_detected_by_view", {"stored_total": duplicated["token_usage"]["total_tokens"], "view_total": result["total_tokens"], "items": result["total_batch_items"]}, {"stored_total": 100, "view_total": 200, "items": 1}, "adversarial malformed snapshot; no production duplicate claim")
    no_model = run_row("missing-model", "2026-12-14T10:00:00Z", 100, model=None)
    result = await query("legacy_run_missing_model", runs=[no_model])
    expect("missing_model_preserves_total_but_no_model_bucket", {"total": result["total_tokens"], "by_model": result["by_model"]}, {"total": 100, "by_model": {}}, "metadata gap")

    # Repeated reads are observational, not additive ledger events.
    baseline = await query("repeat_query_first", runs=[run_row("stable", "2026-12-14T10:00:00Z", 100)])
    repeat = await query("repeat_query_second", runs=[run_row("stable", "2026-12-14T10:00:00Z", 100)])
    expect("repeated_read_idempotent", repeat, baseline, "read idempotency")

    # All returned aggregates must conserve their own selected token sum.
    for record in CALLS:
        out = record["output"]
        if record["route_status"] == "return":
            expect(record["case_id"] + "_sum_days_equals_total", sum(d["total_tokens"] for d in out["days"]), out["total_tokens"], "internal conservation")

    # Synthetic tests of exact accumulation helper, including a no-usage retry.
    env = SCOPES["head"]
    env["datetime"] = datetime  # coerce_iso must see the real datetime class.
    accumulate = env["_accumulate_token_usage"]
    spent = {"input_tokens": 80, "output_tokens": 20, "total_tokens": 100}
    s1 = accumulate(None, spent, at=utc(first), model_name="synthetic-model")
    s2 = accumulate(s1, None, at=utc(later), model_name="synthetic-model")
    s3 = accumulate(s2, spent, at=utc(later), model_name="synthetic-model")
    helpers = {"first_write": {"stored": None, "attempt": spent, "at": first, "output": s1}, "no_usage_retry": {"stored": s1, "attempt": None, "at": later, "output": s2}, "second_report": {"stored": s2, "attempt": spent, "at": later, "output": s3}, "qualification": "The helper adds every nonempty report. Runtime lease ownership/idempotency is outside this extraction; two reports can be genuine attempts or duplicate deliveries."}
    expect("empty_retry_does_not_change_usage", s2, s1, "helper contract")
    expect("second_report_accumulates", s3["total_tokens"], 200, "helper contract")

    (OUT / "route_calls.jsonl").write_text("".join(dumps(c) + "\n" for c in CALLS))
    (OUT / "checks.jsonl").write_text("".join(dumps(c) + "\n" for c in CHECKS))
    (OUT / "helper_calls.json").write_text(dumps(helpers, indent=2) + "\n")
    (OUT / "extraction_manifest.json").write_text(dumps(EXTRACTIONS, indent=2) + "\n")
    versions = {"python": sys.version, "implementation": platform.python_implementation(), "platform": platform.platform(), "dependencies": {package: importlib.metadata.version(package) for package in ("fastapi", "pydantic", "starlette")}, "TZPATH": list(TZPATH), "head_commit": HEAD, "base_commit": BASE, "clock": "frozen per case; actual execution UTC below", "executed_at_utc": datetime.now(UTC).isoformat(), "integration_test": False}
    tz_files = []
    for root in TZPATH:
        p = Path(root) / "tzdata.zi"
        if p.exists():
            tz_files.append({"path": str(p), "first_line": p.read_text().splitlines()[0], "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    versions["tzdata_files"] = tz_files
    (OUT / "environment.json").write_text(dumps(versions, indent=2) + "\n")
    summary = {"route_calls": len(CALLS), "checks": len(CHECKS), "passed": sum(c["pass"] for c in CHECKS), "failed": sum(not c["pass"] for c in CHECKS), "head_commit": HEAD, "base_commit": BASE, "limitations": ["No real SQLAlchemy/SQLite/PostgreSQL or HTTP routing stack was executed.", "Source bodies are exact AST extraction; only named boundaries in each record were replaced.", "Database predicates are a minimal in-memory adapter with UTC interpretation for naive timestamps.", "No claim about actual runtime resumption/replay ownership; tests model stored snapshots and helpers.", "Future and inconsistent rows were deliberately injected and do not demonstrate occurrence in production.", "The batch helper comes from head for both branches; this PR does not change its file."]}
    (OUT / "summary.json").write_text(dumps(summary, indent=2) + "\n")
    print(dumps(summary, indent=2))
    if summary["failed"]:
        print(dumps([c for c in CHECKS if not c["pass"]], indent=2))
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
