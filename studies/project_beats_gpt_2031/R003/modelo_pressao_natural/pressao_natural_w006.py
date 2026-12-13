#!/usr/bin/env python3
"""W006: nine buoyancy-pressure hypotheses. Standard library; no flow/heat model."""
import csv
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def calculate(cfg, vertical_height_m, air_excess_K):
    t_ext = cfg["ambient_temperature_K"]
    rho_ext = cfg["external_air_density_assumed_kg_m3"]
    gravity = cfg["gravity_m_s2"]
    t_channel = t_ext + air_excess_K
    if vertical_height_m < 0 or min(t_ext, t_channel, rho_ext, gravity) <= 0:
        raise ValueError("Invalid absolute temperature, density, gravity or vertical height")
    rho_channel = rho_ext * t_ext / t_channel
    density_difference = rho_ext - rho_channel
    pressure = gravity * vertical_height_m * density_difference
    return {
        "vertical_height_m": vertical_height_m,
        "mean_channel_air_temperature_excess_K": air_excess_K,
        "ambient_temperature_C": cfg["ambient_temperature_C"],
        "ambient_temperature_K": t_ext,
        "mean_channel_air_temperature_K": t_channel,
        "external_air_density_assumed_kg_m3": rho_ext,
        "mean_channel_air_density_kg_m3": rho_channel,
        "external_minus_channel_density_kg_m3": density_difference,
        "gravity_m_s2": gravity,
        "buoyancy_pressure_available_Pa": pressure,
    }


def main():
    cfg = json.loads((HERE / "configuracao_w006.json").read_text(encoding="utf-8"))
    assert math.isclose(cfg["ambient_temperature_C"] + 273.15, cfg["ambient_temperature_K"], abs_tol=1e-12)
    rows = [{"case_id": i, **calculate(cfg, height, excess)}
            for i, (height, excess) in enumerate(itertools.product(
                cfg["vertical_heights_m"], cfg["mean_channel_air_temperature_excess_K"]), 1)]
    # Two physical zero limits; no extra scenario grid or empirical parameters.
    assert calculate(cfg, 0.5, 0.0)["buoyancy_pressure_available_Pa"] == 0.0
    assert calculate(cfg, 0.0, 20.0)["buoyancy_pressure_available_Pa"] == 0.0
    for row in rows:
        assert 0 < row["mean_channel_air_density_kg_m3"] < row["external_air_density_assumed_kg_m3"]
        assert 0 < row["buoyancy_pressure_available_Pa"] < cfg["gravity_m_s2"] * row["vertical_height_m"] * cfg["external_air_density_assumed_kg_m3"]
    with (HERE / "orcamento_pressao_w006.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)
    reference = next(row for row in rows if row["vertical_height_m"] == 0.5 and row["mean_channel_air_temperature_excess_K"] == 20)
    print(json.dumps({"cases": len(rows), "checks_passed": True,
                      "example_H_0_5m_air_excess_20K_Pa": reference["buoyancy_pressure_available_Pa"],
                      "airflow_or_heat_capacity_calculated": False}, indent=2))


if __name__ == "__main__":
    main()
