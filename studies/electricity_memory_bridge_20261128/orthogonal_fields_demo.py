#!/usr/bin/env python3
"""Ideal local two-component field: phase, geometry and measured association.

This algebraic, quasistatic model is not a Maxwell solver or hardware experiment.
The geometric basis vectors are orthogonal unless the collinear comparison
is explicitly used. No physiological or consciousness claim follows.
"""
from pathlib import Path
import csv
import hashlib
import json
import platform
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

OUT = Path(__file__).resolve().parent
N = 4096
B0_T = 1e-3
F_HZ = 50.0
EPS = 1e-12
theta = np.arange(N, dtype=float) * (2 * np.pi / N)
cycle = theta / (2 * np.pi)
t_s = cycle / F_HZ
cases = [
    ("in_phase", 0., "0° | oscilação em linha", "#9b4d08"),
    ("antiphase", np.pi, "180° | oscilação em linha", "#b2184b"),
    ("ccw_quadrature", -np.pi / 2, "−90° | giro anti-horário", "#146b9c"),
    ("cw_quadrature", np.pi / 2, "+90° | giro horário", "#6f43a7"),
    ("elliptic", -np.pi / 4, "−45° | giro elíptico", "#168174"),
]
results = []
samples = []
signals = {}
fig, axs = plt.subplots(2, 3, figsize=(12, 8.3), constrained_layout=True)
fig.suptitle("A fase precisa de geometria: dois campos locais ortogonais", fontsize=16, fontweight="bold")
for idx, (key, phi, title, color) in enumerate(cases):
    bx = np.cos(theta)
    by = np.cos(theta + phi)
    norm = np.hypot(bx, by)
    collinear = bx + by
    analytic_norm_sq = 1 + np.cos(phi) * np.cos(2 * theta + phi)
    area = 0.5 * np.sum(bx * np.roll(by, -1) - by * np.roll(bx, -1))
    area_expected = -np.pi * np.sin(phi)
    area_polygon_expected = -N / 2 * np.sin(2 * np.pi / N) * np.sin(phi)
    # Convention is X * conj(Y) with unit complex coefficients.
    zx, zy = np.exp(1j * theta), np.exp(1j * (theta + phi))
    cross = zx * np.conj(zy)
    plv = abs(np.mean(cross / np.abs(cross)))
    icoh = float(np.imag(np.mean(cross)) / np.sqrt(np.mean(abs(zx)**2) * np.mean(abs(zy)**2)))
    icoh = 0.0 if abs(icoh) < EPS else icoh
    imaginary = np.imag(cross)
    wpli_den = float(np.mean(abs(imaginary)))
    wpli = None if wpli_den < EPS else float(abs(np.mean(imaginary)) / wpli_den)
    orientation = "none_line" if abs(area) < EPS else ("counterclockwise" if area > 0 else "clockwise")
    norm_min_expected = np.sqrt(max(0., 1 - abs(np.cos(phi))))
    norm_max_expected = np.sqrt(1 + abs(np.cos(phi)))
    expected_collinear_rms = np.sqrt(max(0., 1 + np.cos(phi)))
    record = {
        "case": key, "phase_rad": float(phi), "phase_deg": float(np.rad2deg(phi)),
        "orientation_xy": orientation,
        "norm_min_B0": float(norm.min()), "norm_max_B0": float(norm.max()),
        "norm_min_expected_B0": float(norm_min_expected), "norm_max_expected_B0": float(norm_max_expected),
        "mean_squared_norm_B0_squared": float(np.mean(norm**2)),
        "signed_area_polygon_B0_squared": float(area),
        "signed_area_continuum_B0_squared": float(area_expected),
        "signed_area_polygon_formula_error": float(abs(area - area_polygon_expected)),
        "norm_squared_formula_max_error": float(np.max(abs(norm**2 - analytic_norm_sq))),
        "collinear_sum_rms_B0": float(np.sqrt(np.mean(collinear**2))),
        "collinear_sum_rms_expected_B0": float(expected_collinear_rms),
        "ideal_coefficient_PLV": float(plv), "ideal_coefficient_iCoh_signed": icoh,
        "ideal_coefficient_raw_wPLI": wpli,
        "wPLI_denominator_tolerance": EPS,
    }
    assert record["norm_squared_formula_max_error"] < 1e-12
    assert abs(record["mean_squared_norm_B0_squared"] - 1) < 1e-12
    assert record["signed_area_polygon_formula_error"] < 1e-11
    assert abs(record["norm_min_B0"] - norm_min_expected) < 1e-12
    assert abs(record["norm_max_B0"] - norm_max_expected) < 1e-12
    assert abs(record["collinear_sum_rms_B0"] - expected_collinear_rms) < 1e-12
    assert abs(plv - 1) < 1e-12
    results.append(record)
    signals[key] = (bx, by, norm, collinear)
    for j in range(N):
        samples.append((key, float(phi), float(t_s[j]), float(cycle[j]), float(bx[j]), float(by[j]), float(norm[j]), float(collinear[j])))
    ax = axs.flat[idx]
    ax.plot(bx, by, color=color, linewidth=2.2)
    ax.scatter([bx[0]], [by[0]], s=28, c="black", zorder=5, label="t = 0")
    for fraction in (.125, .625):
        j = int(fraction*N)
        k = (j+int(.025*N)) % N
        arrow = FancyArrowPatch((bx[j], by[j]), (bx[k], by[k]), arrowstyle="-|>", mutation_scale=15, color=color, linewidth=2)
        ax.add_patch(arrow)
    ax.axhline(0, color="#bac4cd", linewidth=.8)
    ax.axvline(0, color="#bac4cd", linewidth=.8)
    ax.set(xlim=(-1.22,1.22), ylim=(-1.22,1.22), xlabel="Bx / B₀", ylabel="By / B₀")
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.grid(alpha=.15)
    ax.text(.02,.02, f"PLV = 1; iCoh = {icoh:+.3f}".replace(".", ","), transform=ax.transAxes, fontsize=8,
            bbox={"facecolor":"white","edgecolor":"none","alpha":.85})
ax = axs.flat[5]
ax.plot(cycle, signals["in_phase"][2], label="0° ou 180°: ortogonal", color="#9b4d08", linewidth=2)
ax.plot(cycle, signals["ccw_quadrature"][2], label="±90°: ortogonal", color="#146b9c", linewidth=2)
ax.plot(cycle, signals["elliptic"][2], label="−45°: ortogonal", color="#168174", linewidth=2)
ax.plot(cycle, abs(signals["antiphase"][3]), label="180°: colinear (cancelamento)", color="#b2184b", linestyle="--", linewidth=2)
ax.set(xlabel="Tempo / período", ylabel="Módulo resultante / B₀", xlim=(0,1), ylim=(-.08,1.55))
ax.set_title("Módulo depende da geometria", fontsize=11, fontweight="bold")
ax.grid(alpha=.2)
ax.legend(fontsize=7.4, loc="lower right")
fig.supxlabel("Bx = B₀ cos(ωt); By = B₀ cos(ωt + φ). Modelo ideal local; não simula propagação nem um motor.", fontsize=9)
fig.savefig(OUT / "orthogonal_fields_demo.png", dpi=180)
fig.savefig(OUT / "orthogonal_fields_demo.svg")
plt.close(fig)

# Explicit conditioning edge: in-phase components at theta=pi/2 have true B=0.
# A tiny bounded measurement perturbation in either y direction gives opposite
# reported angles. At the zero vector, the exact direction is undefined.
noise_scale = 1e-9
perturbations = np.array([[0., noise_scale], [0., -noise_scale]])
reported_angles = np.rad2deg(np.arctan2(perturbations[:, 1], perturbations[:, 0]))
assert np.allclose(reported_angles, [90., -90.], atol=1e-12)
edge = {
    "true_field_normalized": [0., 0.],
    "interpretation": "At the exact zero vector, field direction is undefined; a small measurement perturbation can set any apparent direction.",
    "perturbations_normalized": perturbations.tolist(),
    "reported_angles_deg": reported_angles.tolist(),
    "perturbation_size_B0": noise_scale,
    "stochastic_noise_model": False,
    "conclusion": "Do not infer stable orientation from angle at near-zero magnitude; use signed area or explicitly reject low-magnitude samples.",
}
# A deliberately explicit logical encoding: read only x, with a guard interval.
# The same bit stream is produced despite distinct y traces and orientations.
# This is combinational decoding; no stored-state element is simulated.
margin = 0.1
decoded = {}
for key, (bx, by, norm, collinear) in signals.items():
    bits = np.where(bx > margin, 1, np.where(bx < -margin, 0, -1))
    decoded[key] = bits
reference_bits = decoded["in_phase"]
assert all(np.array_equal(reference_bits, b) for b in decoded.values())
encoding = {
    "rule": "bit=1 if Bx/B0>0.1; bit=0 if Bx/B0<-0.1; undefined otherwise",
    "guard_interval_normalized": [-margin, margin],
    "all_five_sequences_identical": True,
    "undefined_samples_per_cycle": int(np.sum(reference_bits == -1)),
    "one_samples_per_cycle": int(np.sum(reference_bits == 1)),
    "zero_samples_per_cycle": int(np.sum(reference_bits == 0)),
    "scope": "Chosen combinational decoding only; no latch, memory, cognitive state or semantic equivalence beyond this decoding contract is established.",
}
payload = {
    "study_id": "GAU-ELECTRICITY-BRIDGE-20261128",
    "model": "Prescribed ideal local orthogonal components, not a field solver or hardware validation.",
    "definitions": {
        "Bx": "B0*cos(2*pi*f*t)", "By": "B0*cos(2*pi*f*t+phi)",
        "geometry": "orthogonal unit basis ex, ey; separate collinear comparison is (Bx+By)*ex",
        "orientation": "x right, y up; positive signed area = counterclockwise",
        "signed_area_continuum": "-pi*B0**2*sin(phi)",
        "norm_squared": "B0**2*(1+cos(phi)*cos(2*theta+phi))",
        "iCoh": "imaginary part of coherency using X*conj(Y), unit complex coefficients exp(i*theta), exp(i*(theta+phi))",
        "raw_wPLI": "abs(mean(imag(cross)))/mean(abs(imag(cross))); null below denominator tolerance",
        "coefficient_warning": "Ideal coefficient identities; not an EEG pipeline or spectral estimator applied to raw waveforms.",
    },
    "parameters": {"B0_tesla": B0_T, "frequency_hz": F_HZ, "samples_per_cycle": N, "endpoint_included": False},
    "runtime": {"python": platform.python_version(), "numpy": np.__version__, "matplotlib": matplotlib.__version__},
    "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "cases": results,
    "near_zero_direction_edge": edge,
    "logical_encoding_example": encoding,
    "verified": {
        "norm_formula": True, "mean_squared_norm": True, "extrema": True,
        "signed_polygon_area_formula": True, "collinear_rms": True,
        "PLV_all_cases_one": True,
        "bounded_perturbation_angles": True,
        "chosen_decoding_all_cases_equal": True,
    },
    "scope": "Algebraic demonstration of phase/geometry/association. No claim about subjective experience, physiology, or a built Tesla motor."
}
(OUT/"orthogonal_fields_results.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
with (OUT/"orthogonal_fields_samples.csv").open("w", newline="", encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["case","phase_rad","time_s","time_over_period","Bx_over_B0","By_over_B0","norm_over_B0","collinear_sum_over_B0"])
    w.writerows(samples)
print(json.dumps({"case_count":len(results),"sample_rows":len(samples),"checks":payload["verified"],"code_sha256":payload["code_sha256"]}, ensure_ascii=False))

