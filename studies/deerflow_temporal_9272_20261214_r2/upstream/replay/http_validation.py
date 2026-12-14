#!/usr/bin/env python3
"""Exercise merged route query validation in a fresh, isolated FastAPI app.

The actual extracted console_usage function is mounted with its new Query
annotations. SQL, user identity and prices remain the R1 synthetic boundaries;
the production router/middleware and real databases are NOT loaded.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI
from fastapi.testclient import TestClient

import ast_harness as harness

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "http_results"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    scope = harness.load_scope("head")
    scope["Annotated"] = Annotated
    scope["datetime"] = harness.FrozenDatetime
    harness.FrozenDatetime.instant = harness.utc("2026-11-06T12:00:00Z")
    rows = [harness.run_row("synthetic-dst", "2026-10-31T04:30:00Z", 1200)]
    factory = harness.SessionFactory(rows, [])
    scope["_session_factory_or_503"] = lambda: factory

    async def current_user(request):
        return "synthetic-user"

    scope["get_current_user"] = current_user
    app = FastAPI()
    app.get("/usage")(scope["console_usage"])
    cases = [
        ("iana", {"days": 7, "tz_offset_minutes": -300, "timezone": "America/New_York"}, 200, 1200),
        ("fixed_fallback", {"days": 7, "tz_offset_minutes": -300}, 200, 0),
        ("iana_overrides_conflicting_valid_offset", {"days": 7, "tz_offset_minutes": 480, "timezone": "America/New_York"}, 200, 1200),
        ("invalid_name", {"days": 7, "timezone": "Invalid/Zone"}, 422, None),
        ("length_128_invalid_name", {"timezone": "x" * 128}, 422, None),
        ("length_129", {"timezone": "x" * 129}, 422, None),
        ("invalid_days", {"days": 91, "timezone": "America/New_York"}, 422, None),
        ("invalid_offset_even_with_valid_iana", {"tz_offset_minutes": 841, "timezone": "America/New_York"}, 422, None),
    ]
    records, checks = [], []
    with TestClient(app) as client:
        for case_id, params, status, tokens in cases:
            factory.trace.clear()
            response = client.get("/usage", params=params)
            body = response.json()
            records.append({"case_id": case_id, "request": {"method": "GET", "path": "/usage", "query": params}, "status": response.status_code, "headers": dict(response.headers), "body_text": response.text, "body": body, "selection_trace": list(factory.trace), "fixture_runs": rows})
            checks.append({"check_id": case_id + "_status", "observed": response.status_code, "expected": status, "pass": response.status_code == status})
            if tokens is not None:
                checks.append({"check_id": case_id + "_tokens", "observed": body.get("total_tokens"), "expected": tokens, "pass": body.get("total_tokens") == tokens})
        schema = client.get("/openapi.json").json()
    by_case = {row["case_id"]: row for row in records}
    params = {p["name"]: p for p in schema["paths"]["/usage"]["get"]["parameters"]}
    zone_schema = params["timezone"]["schema"]
    string_branch = next(x for x in zone_schema["anyOf"] if x["type"] == "string")
    observed = string_branch.get("maxLength")
    checks.append({"check_id": "openapi_zone_max_length", "observed": observed, "expected": 128, "pass": observed == 128})
    observed = by_case["length_129"]["body"]["detail"][0]["loc"]
    checks.append({"check_id": "length_129_is_query_validation", "observed": observed, "expected": ["query", "timezone"], "pass": observed == ["query", "timezone"]})
    observed = by_case["length_128_invalid_name"]["body"]
    expected = {"detail": "Invalid time zone"}
    checks.append({"check_id": "length_128_passes_length_validator_reaches_zone_lookup", "observed": observed, "expected": expected, "pass": observed == expected})
    summary = {"http_calls": len(records), "checks": len(checks), "passed": sum(c["pass"] for c in checks), "failed": sum(not c["pass"] for c in checks), "source_commit": harness.HEAD, "qualification": "Isolated FastAPI mounting of exact AST-extracted handler with synthetic SQL/auth/pricing; not production application integration."}
    (OUT / "calls_complete.jsonl").write_text("".join(harness.dumps(x) + "\n" for x in records))
    (OUT / "checks_complete.jsonl").write_text("".join(harness.dumps(x) + "\n" for x in checks))
    (OUT / "openapi_complete.json").write_text(json.dumps(schema, indent=2, ensure_ascii=False) + "\n")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (OUT / "environment.json").write_text(json.dumps({"python": sys.version, "dependencies": {p: importlib.metadata.version(p) for p in ("fastapi", "pydantic", "starlette", "httpx")}, "executed_at_utc": datetime.now(UTC).isoformat(), "source_commit": harness.HEAD, "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    if summary["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
