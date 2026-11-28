#!/usr/bin/env python3
"""Synthetic algebra demonstration; no EEG, AI model or consciousness test.

Run: python phase_memory_demo.py
Dependencies: numpy; matplotlib for the optional figure (installed in this run).
All outputs are written beside this source. Raw wPLI, not debiased squared wPLI.
Cross-spectrum convention is X * conjugate(Y); changing order reverses iCoh sign.
"""
from pathlib import Path
import hashlib
import json
import platform
import numpy as np

ROOT = Path(__file__).resolve().parent
SEED = 20261128
N = 4096


def measures(x, y):
    cross = x * np.conjugate(y)
    mag = np.abs(cross)
    if np.any(mag == 0):
        raise ValueError("Zero magnitude coefficient is outside this demo.")
    imaginary = np.imag(cross)
    wpli_denom = float(np.mean(np.abs(imaginary)))
    # A purely real cross-spectrum makes ideal wPLI 0/0, not evidence of 0 or 1.
    wpli = None if wpli_denom < 1e-12 else float(abs(np.mean(imaginary)) / wpli_denom)
    return {
        "plv": float(abs(np.mean(cross / mag))),
        "imaginary_coherency": float(np.imag(np.mean(cross)) /
            np.sqrt(np.mean(np.abs(x) ** 2) * np.mean(np.abs(y) ** 2))),
        "wpli_raw": wpli,
        "wpli_denominator": wpli_denom,
        "n_complex_coefficients": len(x),
    }


def main():
    rng = np.random.default_rng(SEED)
    t = np.arange(2000) / 1000.0
    frequency = 10.0
    delay = 1 / (2 * frequency)
    one = np.sin(2 * np.pi * frequency * t)
    one_shifted = np.sin(2 * np.pi * frequency * (t + delay))
    mixed = one + 0.4 * np.sin(2 * np.pi * 2 * frequency * t)
    mixed_shifted = (np.sin(2 * np.pi * frequency * (t + delay)) +
                     0.4 * np.sin(2 * np.pi * 2 * frequency * (t + delay)))
    mono_error = float(np.max(np.abs(one_shifted + one)))
    mixed_rms_error = float(np.sqrt(np.mean((mixed_shifted + mixed) ** 2)))

    phi = rng.uniform(-np.pi, np.pi, N)
    base = np.exp(1j * phi)
    fixed = {
        label: measures(base, base * np.exp(1j * delta))
        for label, delta in [("zero", 0), ("quarter_cycle", np.pi / 2),
                             ("half_cycle", np.pi)]
    }
    noise_x = (rng.normal(size=N) + 1j * rng.normal(size=N)) * 0.1 / np.sqrt(2)
    noise_y = (rng.normal(size=N) + 1j * rng.normal(size=N)) * 0.1 / np.sqrt(2)
    # A single common source reaches Y 25 ms later at 10 Hz. There is no X -> Y edge.
    common_x = base + noise_x
    common_y = base * np.exp(-1j * 2 * np.pi * frequency * 0.025) + noise_y
    common = measures(common_x, common_y)
    independent_x = np.exp(1j * rng.uniform(-np.pi, np.pi, N))
    independent_y = np.exp(1j * rng.uniform(-np.pi, np.pi, N))
    independent = measures(independent_x, independent_y)

    assert mono_error < 1e-12
    assert abs(mixed_rms_error - 0.8 / np.sqrt(2)) < 1e-12
    assert all(abs(v["plv"] - 1) < 1e-12 for v in fixed.values())
    assert fixed["zero"]["wpli_raw"] is None
    assert fixed["half_cycle"]["wpli_raw"] is None
    assert common["plv"] > 0.95 and common["wpli_raw"] > 0.95
    assert common["imaginary_coherency"] > 0.95
    assert independent["plv"] < 0.03
    assert abs(independent["imaginary_coherency"]) < 0.03
    results = {
        "status": "executed_synthetic_demo_only",
        "seed": SEED,
        "numpy": np.__version__,
        "python": platform.python_version(),
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "waveforms": {
            "sample_rate_hz": 1000, "samples": len(t), "fundamental_hz": frequency,
            "second_harmonic_amplitude": 0.4,
            "half_period_s": delay,
            "monochromatic_sign_inversion_max_error": mono_error,
            "two_frequency_sign_inversion_rms_error": mixed_rms_error,
            "analytic_two_frequency_rms_error": float(0.8 / np.sqrt(2)),
        },
        "fixed_phase_cases": fixed,
        "common_delayed_driver": common,
        "independent_sources_control": independent,
        "definitions": {
            "cross": "X * conj(Y)",
            "plv": "abs(mean(cross/abs(cross)))",
            "imaginary_coherency": "imag(mean(cross))/sqrt(mean(abs(X)^2)*mean(abs(Y)^2))",
            "wpli_raw": "abs(mean(imag(cross)))/mean(abs(imag(cross)))",
            "wpli_undefined": "null when denominator below 1e-12 in these ideal cases",
        },
        "scope": "Complex coefficients are generated directly; no EEG filtering, epoching, LLM run, physiological or consciousness inference.",
    }
    (ROOT / "phase_memory_results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    np.savetxt(ROOT / "waveforms_synthetic.csv",
               np.column_stack((t, one, one_shifted, mixed, mixed_shifted, -mixed)),
               delimiter=",", header="t_s,single,single_shifted,mixed,mixed_shifted,negative_mixed",
               comments="")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    mask = t <= 0.2
    axes[0].plot(t[mask] * 1000, -mixed[mask], label="Inversão de sinal: −x(t)", linewidth=2)
    axes[0].plot(t[mask] * 1000, mixed_shifted[mask], "--", label="Deslocamento: x(t + 50 ms)", linewidth=2)
    axes[0].set(title="10 Hz + harmônico de 20 Hz", xlabel="Tempo (ms)", ylabel="Amplitude arbitrária")
    axes[0].legend(fontsize=9)
    axes[0].grid(alpha=0.2)
    xx = np.arange(3)
    axes[1].bar(xx - 0.18, [common["plv"], common["wpli_raw"], common["imaginary_coherency"]],
                width=0.36, label="Fonte comum com atraso")
    axes[1].bar(xx + 0.18, [independent["plv"], independent["wpli_raw"], independent["imaginary_coherency"]],
                width=0.36, label="Fontes independentes")
    axes[1].set_xticks(xx, ["PLV", "wPLI", "iCoh"])
    axes[1].set_ylim(-0.06, 1.1)
    axes[1].set(title="Associação alta sem ligação X → Y", ylabel="Estimativa nos coeficientes sintéticos")
    axes[1].legend(fontsize=9)
    axes[1].grid(axis="y", alpha=0.2)
    fig.suptitle("Demonstração matemática — não são dados EEG nem um teste de consciência", fontsize=12)
    fig.tight_layout()
    fig.savefig(ROOT / "phase_memory_demo.png", dpi=180)
    fig.savefig(ROOT / "phase_memory_demo.svg")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
