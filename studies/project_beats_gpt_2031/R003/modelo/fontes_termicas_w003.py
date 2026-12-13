#!/usr/bin/env python3
"""Two instantaneous source/allocation hypotheses; preserves the 96-case study."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = [
    dict(id="F1", electronics_actual_W=30.0, powertrain_actual_electrical_W=80.0,
         powertrain_mechanical_efficiency=0.85, electronics_source_C=35.0,
         powertrain_source_C=20.0, pump_valve_actual_W=1.5, battery_heat_request_W=5.0),
    dict(id="F2", electronics_actual_W=80.0, powertrain_actual_electrical_W=250.0,
         powertrain_mechanical_efficiency=0.90, electronics_source_C=35.0,
         powertrain_source_C=8.0, pump_valve_actual_W=3.0, battery_heat_request_W=15.0),
]
SETTINGS = dict(electronics_heat_fraction=1.0, electronics_path_fraction=0.6,
                powertrain_path_fraction=0.4, minimum_temperature_approach_K=5.0,
                deicing_target_C=0.0, battery_target_C=10.0,
                heater_delivery_efficiency=0.9, icing_supervisor_W=0.5,
                remaining_wind_gross_fraction=0.75, layout="H9", wind_m_s=15)


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)


def main():
    with (HERE / "cenarios_w003.csv").open() as f:
        base = next(r for r in csv.DictReader(f) if r["thermal_case"] == "T2_base"
                    and r["schedule"] == "sequencial_1" and r["power_case"] == "P2_H6_V10")
    deice_request = float(base["thermal_with_convection_per_zone_Wh"]) * 3600 / float(base["pulse_per_batch_s"])
    with (HERE / "fonte_W001_resumo_referencia.csv").open() as f:
        wind = next(r for r in csv.DictReader(f) if r["layout"] == SETTINGS["layout"]
                    and float(r["wind_speed_m_s"]) == SETTINGS["wind_m_s"])
    results, allocations = [], []
    for c in CASES:
        mech = c["powertrain_actual_electrical_W"] * c["powertrain_mechanical_efficiency"]
        drivetrain_loss = c["powertrain_actual_electrical_W"] - mech
        electronic_heat = c["electronics_actual_W"] * SETTINGS["electronics_heat_fraction"]
        sources = [
            dict(source="electronics", heat_W=electronic_heat, temperature_C=c["electronics_source_C"],
                 recoverable_W=electronic_heat * SETTINGS["electronics_path_fraction"]),
            dict(source="powertrain_losses", heat_W=drivetrain_loss, temperature_C=c["powertrain_source_C"],
                 recoverable_W=drivetrain_loss * SETTINGS["powertrain_path_fraction"]),
        ]
        remaining = {s["source"]: s["recoverable_W"] for s in sources}
        delivered = {}
        # Explicit illustrative priority, not a universally safe vehicle policy.
        for dest, request, target in (
            ("deicing_zone", deice_request, SETTINGS["deicing_target_C"]),
            ("battery", c["battery_heat_request_W"], SETTINGS["battery_target_C"]),
        ):
            unmet = request
            for source in sources:
                eligible = source["temperature_C"] >= target + SETTINGS["minimum_temperature_approach_K"]
                assigned = min(remaining[source["source"]], unmet) if eligible else 0.0
                remaining[source["source"]] -= assigned
                unmet -= assigned
                allocations.append({"case": c["id"], "source": source["source"], "destination": dest,
                                    "source_temperature_C": source["temperature_C"], "target_temperature_C": target,
                                    "temperature_gate_passed": eligible, "allocated_thermal_W": assigned})
            delivered[dest] = request - unmet
        recoverable = sum(s["recoverable_W"] for s in sources)
        recovered_unused = sum(remaining.values())
        unrecovered = sum(s["heat_W"] - s["recoverable_W"] for s in sources)
        radiator_requirement = recovered_unused + unrecovered + c["pump_valve_actual_W"]
        deice_unmet = max(0.0, deice_request - delivered["deicing_zone"])
        heater_electrical = deice_unmet / SETTINGS["heater_delivery_efficiency"]
        wind_gross = float(wind["electrical_gross_bus_W"]) * SETTINGS["remaining_wind_gross_fraction"]
        load = (c["electronics_actual_W"] + c["powertrain_actual_electrical_W"] + c["pump_valve_actual_W"]
                + SETTINGS["icing_supervisor_W"] + float(wind["total_aux_budget_W"]) + heater_electrical)
        thermal_residual = (c["electronics_actual_W"] + c["powertrain_actual_electrical_W"]
                            + c["pump_valve_actual_W"] - mech - delivered["deicing_zone"]
                            - delivered["battery"] - radiator_requirement)
        assert abs(thermal_residual) < 1e-10
        assert delivered["deicing_zone"] + delivered["battery"] <= recoverable + 1e-10
        assert all(x >= -1e-10 for x in remaining.values())
        results.append({**c, "deicing_request_W": deice_request,
                        "exported_mechanical_power_W": mech, "electronics_heat_W": electronic_heat,
                        "powertrain_heat_loss_W": drivetrain_loss, "recoverable_heat_offer_W": recoverable,
                        "deicing_recovered_heat_W": delivered["deicing_zone"],
                        "battery_recovered_heat_W": delivered["battery"],
                        "battery_thermal_shortfall_W": c["battery_heat_request_W"] - delivered["battery"],
                        "remaining_recoverable_heat_W": recovered_unused,
                        "unrecovered_source_heat_W": unrecovered,
                        "total_heat_rejection_requirement_W": radiator_requirement,
                        "extra_deicing_heater_required_W": heater_electrical,
                        "wind_gross_during_cycle_W": wind_gross, "total_electrical_requested_W": load,
                        "signed_wind_minus_electrical_load_W": wind_gross - load,
                        "battery_or_external_supply_required_W": max(0.0, load - wind_gross),
                        "component_thermal_energy_residual_W": thermal_residual})
    write_csv(HERE / "sensibilidade_fontes_termicas.csv", results)
    write_csv(HERE / "alocacao_fontes_termicas.csv", allocations)
    (HERE / "configuracao_fontes_termicas.json").write_text(json.dumps({"settings": SETTINGS, "cases": CASES}, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
