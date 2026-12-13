#!/usr/bin/env python3
"""Illustrative offline state machine: no physical actuator interface or certification."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATES = ("NORMAL", "SUSPECT", "ISOLATING", "DEICING", "DRAIN_VERIFY", "RESTART", "RESTRICTED", "LOAD_REJECTED")
DEFAULTS = dict(observations_valid_fresh=False,
                sensor_conflict=False, thermal_fault=False, imbalance=False,
                load_accepting=True, ice_suspected=False, ice_confirmed=False,
                clear_confirmed=False, isolation_confirmed=False,
                rotor_stationary=False, symmetric_heating_validated=False,
                energy_approved=False, pulse_finished=False,
                drain_confirmed=False, restart_checks_passed=False,
                reset_authorized=False, diagnostics_clear=False)


def step(state, observations):
    if state not in STATES:
        raise ValueError("Unknown state")
    o = {**DEFAULTS, **observations}
    heating_permitted = (o["isolation_confirmed"] and o["energy_approved"]
                         and (o["rotor_stationary"] or o["symmetric_heating_validated"]))
    # A contradictory report (ice and clear simultaneously) is also a conflict.
    conflict = o["sensor_conflict"] or (o["ice_confirmed"] and o["clear_confirmed"])
    if not o["observations_valid_fresh"]:
        next_state, reason = "RESTRICTED", "critical_observations_missing_or_expired"
    elif conflict or o["thermal_fault"] or o["imbalance"]:
        next_state, reason = "RESTRICTED", "contradiction_or_fault"
    elif not o["load_accepting"]:
        next_state, reason = "LOAD_REJECTED", "electrical_load_rejected"
    elif state == "DEICING" and not heating_permitted:
        next_state, reason = "RESTRICTED", "heating_interlock_withdrawn"
    elif state in ("RESTRICTED", "LOAD_REJECTED"):
        if o["reset_authorized"] and o["diagnostics_clear"]:
            next_state = "ISOLATING" if o["ice_confirmed"] else "DRAIN_VERIFY"
            reason = "reset_requires_reverification"
        else:
            next_state, reason = state, "latched_pending_diagnostics"
    elif state == "NORMAL":
        next_state = "SUSPECT" if o["ice_suspected"] or o["ice_confirmed"] else "NORMAL"
        reason = "monitor"
    elif state == "SUSPECT":
        next_state = "ISOLATING" if o["ice_confirmed"] else ("NORMAL" if o["clear_confirmed"] else "SUSPECT")
        reason = "confirm_before_heat"
    elif state == "ISOLATING":
        next_state = "DEICING" if heating_permitted and o["ice_confirmed"] else "ISOLATING"
        reason = "wait_for_isolation_and_budget"
    elif state == "DEICING":
        next_state = "DRAIN_VERIFY" if o["pulse_finished"] else "DEICING"
        reason = "pulse_does_not_prove_clearance"
    elif state == "DRAIN_VERIFY":
        next_state = "RESTART" if o["clear_confirmed"] and o["drain_confirmed"] else "DRAIN_VERIFY"
        reason = "verify_clearance_and_drainage"
    else:  # RESTART
        if o["ice_suspected"] or o["ice_confirmed"]:
            next_state = "ISOLATING"
        else:
            next_state = "NORMAL" if o["restart_checks_passed"] and o["clear_confirmed"] else "RESTART"
        reason = "controlled_restart"
    generation_mode = "normal" if next_state == "NORMAL" else ("ramp" if next_state == "RESTART" else "isolated")
    return {"next_state": next_state, "reason": reason,
            "generation_mode": generation_mode,
            "heater_enabled": next_state == "DEICING" and heating_permitted,
            "request_aerodynamic_relief": next_state not in ("NORMAL", "RESTART"),
            "request_independent_electrical_energy_path": not o["load_accepting"]}


def main():
    tests = []
    def check(name, state, obs, expected=None):
        result = step(state, obs)
        if expected is not None:
            assert result["next_state"] == expected, (name, result, expected)
        tests.append({"test": name, "from_state": state,
                      "observations_json": json.dumps(obs, sort_keys=True), **result, "passed": True})
        return result
    ready = dict(observations_valid_fresh=True, ice_confirmed=True,
                 isolation_confirmed=True, rotor_stationary=True, energy_approved=True)
    sequence = [
        ("suspicion", "NORMAL", {"ice_suspected": True}, "SUSPECT"),
        ("confirmation", "SUSPECT", {"ice_confirmed": True}, "ISOLATING"),
        ("missing_isolation", "ISOLATING", {"ice_confirmed": True, "energy_approved": True}, "ISOLATING"),
        ("budget_denied", "ISOLATING", {**ready, "energy_approved": False}, "ISOLATING"),
        ("interlocks_ready", "ISOLATING", ready, "DEICING"),
        ("pulse_end", "DEICING", {**ready, "pulse_finished": True}, "DRAIN_VERIFY"),
        ("dry_without_drain", "DRAIN_VERIFY", {"clear_confirmed": True}, "DRAIN_VERIFY"),
        ("drained_clear", "DRAIN_VERIFY", {"clear_confirmed": True, "drain_confirmed": True}, "RESTART"),
        ("restart_confirmed", "RESTART", {"clear_confirmed": True, "restart_checks_passed": True}, "NORMAL"),
        ("isolation_lost", "DEICING", {**ready, "isolation_confirmed": False}, "RESTRICTED"),
        ("energy_withdrawn", "DEICING", {**ready, "energy_approved": False}, "RESTRICTED"),
        ("contradictory_clearance", "DRAIN_VERIFY", {"ice_confirmed": True, "clear_confirmed": True}, "RESTRICTED"),
        ("fault_latched", "RESTRICTED", {}, "RESTRICTED"),
        ("reset_requires_check", "RESTRICTED", {"reset_authorized": True, "diagnostics_clear": True}, "DRAIN_VERIFY"),
    ]
    for name, state, obs, expected in sequence:
        check(name, state, {"observations_valid_fresh": True, **obs}, expected)
    for state in STATES:
        for name, obs in (("missing_observations", {}),
                          ("expired_observations", {**ready, "observations_valid_fresh": False})):
            r = check(f"{name}_from_{state}", state, obs, "RESTRICTED")
            assert not r["heater_enabled"] and r["generation_mode"] == "isolated"
        for flag in ("sensor_conflict", "thermal_fault", "imbalance"):
            r = check(f"{flag}_from_{state}", state, {**ready, flag: True}, "RESTRICTED")
            assert not r["heater_enabled"] and r["generation_mode"] == "isolated"
        r = check(f"load_rejected_from_{state}", state, {**ready, "load_accepting": False}, "LOAD_REJECTED")
        assert not r["heater_enabled"] and r["request_aerodynamic_relief"]
        assert r["request_independent_electrical_energy_path"]
    with (HERE / "transicoes_verificadas.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(tests[0]), lineterminator="\n")
        writer.writeheader(); writer.writerows(tests)
    report = {"verified_transition_cases": len(tests), "all_passed": True,
              "scope": "Software invariants only. Sensor thresholds, actuator timing and failure hardware not validated."}
    (HERE / "verificacoes_supervisor.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
