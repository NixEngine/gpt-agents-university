"""Recalculations of selected expressions in Tesla's 1899 notes, 1978 edition.

This is arithmetic under stated assumptions, not a reproduction of the apparatus.
It does not import a producer or simulate electrical discharge, field or arc physics.
"""
from pathlib import Path
import hashlib
import json
import math


SOURCE_SHA256 = "b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5"
OUT = Path(__file__).resolve().parent


def main():
    jar_F = 0.0036e-6
    parallel_bank_F = 80 * jar_F
    primary_F = parallel_bank_F / 2
    source_omega = 3e5
    break_rate = 1200
    groups = []

    def add(name, pages, assumptions, quantities, qualification):
        groups.append({
            "group": name,
            "pdf_pages": pages,
            "assumptions": assumptions,
            "calculated": quantities,
            "qualification": qualification,
        })

    add("primary_capacitor_bank", [117],
        {"jars_per_parallel_bank": 80, "series_banks": 2, "one_jar_F": jar_F},
        {"parallel_bank_F": parallel_bank_F, "series_equivalent_F": primary_F,
         "series_equivalent_uF": primary_F * 1e6},
        "Equal jars and ideal interconnections. The source presents this as available capacity used in a rough estimate.")

    add("geometry_and_induced_emf", [117],
        {"primary_V": 30000, "turns_ratio": 35,
         "source_estimated_induced_ratio": 18, "source_rounded_secondary_V": 500000},
        {"ideal_turns_product_V": 35 * 30000,
         "source_estimated_ratio_product_V": 18 * 30000,
         "ratio_18_over_35": 18 / 35,
         "rounding_500k_relative_to_540k": 500000 / (18 * 30000) - 1},
        "The 18-fold ratio is an estimate referred to prior measurements with similar geometry; no new measurement series is supplied here. The 500 kV figure is explicitly approximate.")

    energy_J = primary_F * 18000**2 / 2
    add("energy_per_assumed_charging_event", [117],
        {"primary_F": primary_F, "charging_V": 18000,
         "events_per_s": break_rate, "source_HP_to_W_factor": 750},
        {"energy_J": energy_J, "energy_times_event_rate_W": energy_J * break_rate,
         "source_38_HP_in_W": 38 * 750,
         "source_current_estimate_A": 38 * 750 / 30000,
         "current_if_same_real_power_and_30kV_A": energy_J * break_rate / 30000},
        "Requires the assumed charge on every event and a specified accounting of delivered versus retained energy. Neither actual input power, real-power factor nor complete transfer efficiency is measured by this calculation.")

    cable_R = 160 / (1265 * 74)
    add("primary_resistance_and_gain_estimates", [117, 118],
        {"length_ft": 160, "ft_per_ohm_one_wire": 1265, "parallel_wires": 74,
         "source_rounded_R_ohm": 0.0017, "L_H": 70000e-9,
         "source_omega_rad_per_s": source_omega, "assumed_arc_R_ohm": 18,
         "assumed_charging_V": 18000},
        {"cable_R_ohm": cable_R,
         "omegaL_over_rounded_cable_R": 70000e-9 * source_omega / 0.0017,
         "omegaL_over_unrounded_cable_R": 70000e-9 * source_omega / cable_R,
         "source_voltage_divided_by_assumed_arc_R_A": 18000 / 18},
        "The cable expression is not an RF resistance measurement. The source explicitly says the large cable-only gain cannot be realized in practice. V/R is only the source's arithmetic estimate; this script does not establish an RLC current waveform or initial condition.")

    C_first = 30 / (15000 * source_omega)
    C_middle_printed = 30 / (45 * 10**7)
    cm_first = C_first * 9e11
    cm_next_printed = (3 * 9 * 10**11) / (45 * 10**7)
    add("secondary_capacitance_printed_chain", [118],
        {"source_rounded_current_A": 30, "source_rounded_voltage_per_turn_V": 15000,
         "source_omega_rad_per_s": source_omega,
         "source_historical_capacitance_cm_per_F": 9e11,
         "printed_prose_cm": 8000},
        {"first_expression_F": C_first, "first_expression_nF": C_first * 1e9,
         "middle_printed_expression_F": C_middle_printed,
         "middle_divided_by_first": C_middle_printed / C_first,
         "first_expression_in_historical_cm": cm_first,
         "following_printed_cgs_expression_cm": cm_next_printed,
         "printed_prose_minus_first_cm": 8000 - cm_first,
         "consistently_unrounded_current_A": 1000 / 35,
         "consistently_unrounded_voltage_V": 500000 / 35,
         "C_using_both_unrounded_values_F": (1000 / 35) / ((500000 / 35) * source_omega),
         "two_pi_times_50000_rad_per_s": 2 * math.pi * 50000,
         "C_if_exact_two_pi_frequency_F": 30 / (15000 * 2 * math.pi * 50000)},
        "Visual confirmation finds 30/(45×10^7), not the arithmetically equivalent 30/(45×10^8). The next printed term switches numerator to 3 and gives 6000 cm. Prose then says 8000 cm. Origin of discrepancies is undetermined. The cm/F conversion is the rounded convention used by this page, not a newly measured conversion.")

    jar_cm = jar_F * 9e11
    add("jar_choice_and_series_equivalent", [118],
        {"jar_historical_cm": jar_cm, "jars_per_component": 2,
         "source_series_divisor": 35, "source_reported_measured_total_cm": 3600,
         "candidate_requirements_cm": [6000, 8000]},
        {"two_jars_cm": 2 * jar_cm,
         "series_equivalent_cm": 2 * jar_cm / 35,
         "series_equivalent_over_reported_measured": (2 * jar_cm / 35) / 3600,
         "two_jars_margin_relative_to_6000": 2 * jar_cm / 6000 - 1,
         "two_jars_margin_relative_to_8000": 2 * jar_cm / 8000 - 1,
         "ideal_min_jars_if_6000_required": math.ceil(6000 / jar_cm),
         "ideal_min_jars_if_8000_required": math.ceil(8000 / jar_cm),
         "current_one_jar_under_rounded_conditions_A": 15000 * jar_F * source_omega,
         "current_two_jars_under_rounded_conditions_A": 15000 * 2 * jar_F * source_omega},
        "The two-versus-three jar count is an illustrative threshold under the hypothetical required capacitance, not a qualified hardware recommendation. A series-equivalent/previous-total ratio does not establish distributed modal behavior, loss or insulation margin.")

    add("surface_spark_length_allocation", [118],
        {"source_assumed_total_spark_ft": 12, "source_assumed_components": 36},
        {"average_length_in": 12 * 12 / 36},
        "Four inches is the arithmetic average proposed in the source. It is not a validated linear relation between spark length and voltage or a safe insulation specification. This paragraph uses 36 components; the preceding series-equivalent calculation uses 35.")

    add("energy_angular_rate_and_event_rate", [119, 117],
        {"source_relation": "W = c_s * E^2 * omega / 2",
         "stored_energy_definition": "U = c_s * E^2 / 2",
         "source_omega_rad_per_s": source_omega, "source_breaks_per_s": break_rate},
        {"omega_over_break_rate": source_omega / break_rate},
        "U*omega and U*event_rate differ by 250 for these nominal rates, if the same U is inserted. This comparison does not identify a terminal capacitance or a real output power. Mean real power requires a voltage-current phase/time integral and an energy accounting; equality of units is insufficient.")

    # Small independent arithmetic identities, not apparatus-validation tests.
    assert math.isclose(primary_F, 0.144e-6)
    assert math.isclose(energy_J * break_rate, 27993.6)
    assert math.isclose(C_middle_printed / C_first, 10)
    assert math.isclose(cm_next_printed, 6000)
    assert math.isclose((1000 / 35) / ((500000 / 35) * source_omega), C_first)
    assert math.ceil(6000 / jar_cm) == 2 and math.ceil(8000 / jar_cm) == 3
    assert math.isclose(12 * 12 / 36, 4)
    assert math.isclose(source_omega / break_rate, 250)

    result = {
        "round": "Tesla R010", "source_sha256": SOURCE_SHA256,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "conditional_arithmetic_only", "groups_count": len(groups),
        "physical_experiment": False, "apparatus_simulation": False,
        "units_note": "Historical cm means different quantities for inductance and capacitance. The inductance conversion 1 cm = 1 nH was checked in selected NBS/NIST passages by the root agent in R009. Capacitance uses this source's rounded 9e11 cm/F factor.",
        "groups": groups,
    }
    (OUT / "quantities_audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"groups": len(groups), "physical_experiment": False,
                      "apparatus_simulation": False, "output": str(OUT / "quantities_audit.json")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
