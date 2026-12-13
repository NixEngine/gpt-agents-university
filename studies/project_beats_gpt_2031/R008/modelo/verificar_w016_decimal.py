"""Independent fixed Decimal oracles for energy, heat, source loss and zero-load semantics."""
from decimal import Decimal, getcontext
import csv
import json
from pathlib import Path

getcontext().prec = 40
D = Decimal
HERE = Path(__file__).resolve().parent


def main():
    with (HERE / "W016_envelope_completo.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    oracles = [
        {"modules": 2, "p": "1", "ua": "0.3", "ambient": "-40", "bus": D("80.64"), "net": D("72.64"), "heater": D("12.7"), "total": D("13.7"), "duration": D("72.64") / D("13.7")},
        {"modules": 1, "p": "3", "ua": "0.3", "ambient": "-40", "bus": D("40.32"), "net": D("32.32"), "heater": D("11.1"), "total": D("14.1"), "duration": D("32.32") / D("14.1")},
        {"modules": 2, "p": "8", "ua": "0.1", "ambient": "-40", "bus": D("80.64"), "net": D("72.64"), "heater": D("0"), "total": D("8"), "duration": D("9.08")},
        {"modules": 2, "p": "15", "ua": "0.6", "ambient": "-60", "bus": D("80.64"), "net": D("72.64"), "heater": D("27"), "total": D("42"), "duration": D("72.64") / D("42")},
    ]
    mapping = {"bus": "usable_energy_at_bus_wh", "net": "energy_after_transition_wh", "heater": "heater_bus_power_w", "total": "total_bus_power_w", "duration": "conditional_duration_h"}
    checks = []
    for o in oracles:
        matching = [r for r in rows if int(r["connected_reserve_modules"]) == o["modules"]
                    and D(r["nonheating_bus_power_w"]) == D(o["p"])
                    and D(r["zone_thermal_conductance_w_per_k"]) == D(o["ua"])
                    and D(r["ambient_c"]) == D(o["ambient"])
                    and D(r["conditional_available_capacity_fraction"]) == D("0.7")]
        assert len(matching) == 1
        r = matching[0]
        for key, field in mapping.items():
            observed, expected = D(r[field]), o[key]
            residual = abs(observed - expected)
            assert residual < D("1e-10"), (r["case_id"], field, observed, expected)
            checks.append({"case_id": r["case_id"], "field": field, "observed": str(observed), "expected_decimal": str(expected), "abs_difference": str(residual), "passed": True})
    with (HERE / "W016_casos_limite.csv").open(encoding="utf-8", newline="") as f:
        edges = {r["case_id"]: r for r in csv.DictReader(f)}
    semantic = [
        ("no_source_zero_duration", edges["W016E01"]["status"] == "no_connected_reserve" and D(edges["W016E01"]["conditional_duration_h"]) == 0),
        ("zero_load_duration_unspecified", edges["W016E03"]["status"] == "zero_load_model_incomplete" and edges["W016E03"]["conditional_duration_h"] == ""),
        ("transition_can_exhaust_budget", edges["W016E06"]["status"] == "no_energy_after_transition" and D(edges["W016E06"]["conditional_duration_h"]) == 0),
        ("transition_can_fail", edges["W016E07"]["status"] == "transition_energy_insufficient" and D(edges["W016E07"]["transition_energy_deficit_wh"]) == D("6.5")),
    ]
    for name, ok in semantic:
        assert ok, name
    with (HERE / "W016_capsula_ativa_completo.csv").open(encoding="utf-8", newline="") as f:
        capsule = list(csv.DictReader(f))
    c = next(r for r in capsule if D(r["source_pool_nominal_wh"]) == 20
             and D(r["conditional_available_capacity_fraction"]) == D("0.7")
             and D(r["transition_and_checkpoint_energy_at_bus_wh"]) == 1
             and D(r["ambient_c"]) == -40 and D(r["zone_thermal_conductance_w_per_k"]) == D("0.03")
             and D(r["nonheating_bus_power_w"]) == 3)
    for field, expected in [("usable_energy_at_bus_wh", D("8.064")), ("energy_after_transition_wh", D("7.064")),
                            ("heater_bus_power_w", D("0")), ("total_bus_power_w", D("3")),
                            ("conditional_duration_h", D("7.064") / D("3"))]:
        residual = abs(D(c[field]) - expected)
        assert residual < D("1e-10")
        checks.append({"case_id": c["case_id"], "field": field, "observed": c[field], "expected_decimal": str(expected), "abs_difference": str(residual), "passed": True})
    failed = next(r for r in capsule if D(r["source_pool_nominal_wh"]) == 20
                  and D(r["conditional_available_capacity_fraction"]) == D("0.5")
                  and D(r["transition_and_checkpoint_energy_at_bus_wh"]) == 8)
    ok = failed["status"] == "transition_energy_insufficient" and abs(D(failed["transition_energy_deficit_wh"]) - D("2.24")) < D("1e-10")
    assert ok
    semantic.append(("local_capsule_transition_can_fail", ok))
    hot = next(r for r in capsule if D(r["source_pool_nominal_wh"]) == 20
               and D(r["conditional_available_capacity_fraction"]) == D("0.7")
               and D(r["transition_and_checkpoint_energy_at_bus_wh"]) == 1
               and D(r["ambient_c"]) == -40 and D(r["zone_thermal_conductance_w_per_k"]) == D("0.03")
               and D(r["nonheating_bus_power_w"]) == 8)
    for field, expected in [("stationary_equilibrium_c", -D("40") + D("6.4")/D("0.03")),
                            ("unmodeled_additional_heat_rejection_w", D("3.85")),
                            ("required_additional_conductance_at_maximum_w_per_k", D("6.4")/D("85")-D("0.03"))]:
        residual = abs(D(hot[field]) - expected)
        assert residual < D("1e-10")
        checks.append({"case_id": hot["case_id"], "field": field, "observed": hot[field], "expected_decimal": str(expected), "abs_difference": str(residual), "passed": True})
    ok = hot["thermal_status"] == "additional_heat_rejection_required" and hot["thermal_screened_duration_h"] == ""
    assert ok
    semantic.append(("unresolved_heat_rejection_blocks_thermal_duration", ok))
    result = {"schema": "GPT2031.W016.independent_decimal.v1", "arithmetic_checks": len(checks), "semantic_checks": len(semantic), "all_passed": True, "checks": checks, "semantic_results": [{"name": k, "passed": v} for k, v in semantic], "scope": "Six independent fixed-value oracles and six boundary semantics, including thermal upper-limit rejection; does not validate physical assumptions or a full source-code audit."}
    (HERE / "W016_verificacao_independente.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"arithmetic_checks": len(checks), "semantic_checks": len(semantic), "all_passed": True}))


if __name__ == "__main__":
    main()
