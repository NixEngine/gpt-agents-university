#!/usr/bin/env python3
"""Finite arithmetic demonstration on complex Fourier coefficients, not EEG data."""
import cmath
import datetime
import hashlib
import json
import math
import platform
from pathlib import Path


def summarize(x, y):
    assert len(x) == len(y) and len(x) > 1
    n = len(x)
    z = [a * b.conjugate() for a, b in zip(x, y)]
    assert all(abs(v) > 0 for v in z)
    cross = sum(z) / n
    power_x = sum(abs(v) ** 2 for v in x) / n
    power_y = sum(abs(v) ** 2 for v in y) / n
    coherency = cross / math.sqrt(power_x * power_y)
    imaginary_sum = sum(v.imag for v in z)
    imaginary_abs_sum = sum(abs(v.imag) for v in z)
    return {
        "plv": abs(sum(v / abs(v) for v in z) / n),
        "imcoh_signed": coherency.imag,
        "wpli": abs(imaginary_sum) / imaginary_abs_sum if imaginary_abs_sum else None,
        "wpli_denominator_sum": imaginary_abs_sum,
        "wpli_defined": imaginary_abs_sum != 0,
        "coherency_real": coherency.real,
        "coherency_imag": coherency.imag,
        "observations": n,
    }


def main():
    n = 32
    # Exact unit-modulus coefficients avoid trigonometric rounding in controls.
    u = [1 + 0j, 0 + 1j, -1 + 0j, 0 - 1j] * (n // 4)
    zero_lag_x, zero_lag_y = u, list(u)
    quadrature_x = list(u)
    quadrature_y = [-1j * v for v in quadrature_x]
    balance_z = [1j, -1j] * (n // 2)
    balance_x = [1 + 0j] * n
    balance_y = [v.conjugate() for v in balance_z]
    common_x = [1 * v for v in u]
    common_y = [-1j * v for v in u]
    cases = {
        "zero_lag": {"construction": "X=U; Y=U", "metrics": summarize(zero_lag_x, zero_lag_y)},
        "direct_quadrature_model": {"construction": "X=U; Y=(-i)*X; direct edge stipulated in this toy model", "metrics": summarize(quadrature_x, quadrature_y)},
        "balanced_phase_signs": {"construction": "X=1; X*conj(Y) alternates +i and -i equally", "metrics": summarize(balance_x, balance_y)},
        "common_source_filtered_model": {"construction": "X=Hx*U; Y=Hy*U; Hx=1, Hy=-i; no X-to-Y edge stipulated", "metrics": summarize(common_x, common_y)},
    }
    checks = {
        "zero_lag_plv_one": cases["zero_lag"]["metrics"]["plv"] == 1,
        "zero_lag_imcoh_zero": cases["zero_lag"]["metrics"]["imcoh_signed"] == 0,
        "zero_lag_wpli_undefined": cases["zero_lag"]["metrics"]["wpli"] is None,
        "quadrature_plv_imcoh_wpli_one": all(cases["direct_quadrature_model"]["metrics"][k] == 1 for k in ["plv", "imcoh_signed", "wpli"]),
        "balanced_metrics_zero": all(cases["balanced_phase_signs"]["metrics"][k] == 0 for k in ["plv", "imcoh_signed", "wpli"]),
        "observationally_identical_constructions": quadrature_x == common_x and quadrature_y == common_y,
        "identical_metrics_despite_distinct_stipulated_graphs": cases["direct_quadrature_model"]["metrics"] == cases["common_source_filtered_model"]["metrics"],
    }
    assert all(checks.values()), checks
    result = {
        "demo_id": "GA-PHASE-COEFFICIENTS-20261128-R1",
        "executed_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "python": platform.python_version(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "random_seed": None,
        "randomness": "none; deterministic exact coefficient fixtures",
        "frequency_label_hz": 10,
        "observation_axis": "32 coefficient observations at one frequency",
        "cross_spectrum_convention": "Z_k = X_k * conjugate(Y_k)",
        "input_scope": "synthetic complex Fourier coefficients; no time-series acquisition or spectral estimator",
        "real_people_data": False,
        "clinical_validation": False,
        "causality_inferred_by_metrics": False,
        "cases": cases,
        "checks": checks,
    }
    destination = Path(__file__).with_name("phase_metrics_results.json")
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"output": str(destination), "checks_passed": len(checks), "cases": cases}, ensure_ascii=False))


if __name__ == "__main__":
    main()
