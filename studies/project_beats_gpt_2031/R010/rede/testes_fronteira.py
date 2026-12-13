"""Exactly two focused deterministic boundary tests; no transport or hardware."""
import json
from pathlib import Path
from politica import CFG, NS, NAMES, Policy, message


def test_ttl_inside_tick():
    session, epoch = "fixture_ttl", 0
    m = message(1, 2_000_000, session, epoch)
    arrival, lo, hi = 20_000_000, 99_000_000, 104_000_000
    p = Policy(NAMES[2], session, epoch)
    admitted = p.admit(m, arrival)
    rows = p.plan_interval(lo, hi)
    assert admitted["accepted"]
    assert [(r["start_ns"],r["end_ns"],r["remote_contract_active"]) for r in rows] == [
        (lo,102_000_000,True),(102_000_000,hi,False)]
    assert rows[0]["cache"]["cached_contract"] == m
    assert not any(r["active_contract_violations"] for r in rows)
    assert rows[1]["cache"]["retired_at_ns"] == m["expires_mono_ns"]
    legacy = Policy(NAMES[1], session, epoch)
    legacy.admit(m,arrival)
    old = legacy.plan_interval(lo,hi)
    assert all(r["remote_contract_active"] for r in old)
    assert sum(r["end_ns"]-r["start_ns"] for r in old if "expired" in r["active_contract_violations"]) == 2_000_000
    return {"name":"TTL expires inside a 5 ms tick", "evidence":"deterministic offline fixture",
            "arrival_ns":arrival,"contract":m,"strict_intervals":rows,"legacy_intervals":old,
            "strict_remote_duration_ns":3_000_000,"strict_invalid_active_ns":0,
            "legacy_invalid_active_ns":2_000_000,"passed":True}


def test_generation_inside_tick_with_fresh_command():
    session, epoch = "fixture_generation", 0
    m = message(1, 6_999_000_000, session, epoch)
    arrival, lo, hi = 7_000_000_000, 7_005_000_000, 7_010_000_000
    p = Policy(NAMES[2], session, epoch)
    admitted = p.admit(m,arrival)
    rows = p.plan_interval(lo,hi)
    assert admitted["accepted"] and arrival < CFG["generation_change_ns"] < m["expires_mono_ns"]
    assert [(r["start_ns"],r["end_ns"],r["remote_contract_active"]) for r in rows] == [
        (lo,7_007_000_000,True),(7_007_000_000,hi,False)]
    assert rows[0]["cache"]["cached_contract"] == m
    assert rows[1]["cache"]["retired_at_ns"] == CFG["generation_change_ns"]
    assert not any(r["active_contract_violations"] for r in rows)
    before = p.snapshot()
    rejected = p.admit(message(2,7_008_000_000,session,epoch),7_009_000_000)
    assert not rejected["accepted"] and p.snapshot() == before
    return {"name":"Fresh command crosses generation change inside a 5 ms tick",
            "evidence":"deterministic offline fixture; no preceding outage",
            "arrival_ns":arrival,"contract":m,"strict_intervals":rows,
            "subsequent_old_generation_rejection":rejected,
            "strict_invalid_active_ns":0,"passed":True}


if __name__ == "__main__":
    path = Path(__file__).resolve().parent / "testes_fronteira.json"
    if path.exists(): raise RuntimeError("Preserve previous test evidence")
    results = [test_ttl_inside_tick(),test_generation_inside_tick_with_fresh_command()]
    path.write_text(json.dumps({"tests":results,"passed":2,"failed":0},indent=2)+"\n")
    print(json.dumps({"boundary_tests_passed":2,"failed":0}))
