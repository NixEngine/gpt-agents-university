"""Independent rational reference for the finite R029 acquisition experiment.

No producer module is imported.  Reference policies are directly enumerated.
This file was prepared before receipt of the producer API.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv
import json

HERE = Path(__file__).resolve().parent
ACTIONS = ("A", "M")
OUTPUTS = ("H", "L", "timeout")
RISKS = {
    "low": {"A": F(1, 10), "M": F(11, 100)},
    "high": {"A": F(1, 10), "M": F(7, 100)},
}


def as_text(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {str(k): as_text(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [as_text(v) for v in value]
    return value


def reference(p, alpha, rho_low, rho_high, cost):
    """Arrival is independent of signal conditional on theta in this reference.

    rho_low/rho_high may differ: marginal independence is NOT presumed.
    The fixed charge is incurred whenever acquisition is purchased.
    """
    prior = {"low": 1-p, "high": p}
    rho = {"low": rho_low, "high": rho_high}
    probability_h = {"low": 1-alpha, "high": alpha}
    joint = {}
    for theta in ("low", "high"):
        joint[theta] = {
            "H": prior[theta] * rho[theta] * probability_h[theta],
            "L": prior[theta] * rho[theta] * (1-probability_h[theta]),
            "timeout": prior[theta] * (1-rho[theta]),
        }
    assert sum(sum(v.values()) for v in joint.values()) == 1
    output_marginal = {o: sum(joint[t][o] for t in joint) for o in OUTPUTS}
    posterior = {
        o: joint["high"][o] / output_marginal[o]
        if output_marginal[o] else None for o in OUTPUTS
    }
    baseline_risks = {
        a: sum(prior[t]*RISKS[t][a] for t in prior) for a in ACTIONS
    }
    baseline = min(baseline_risks.values())
    policies = []
    for actions in product(ACTIONS, repeat=3):
        mapping = dict(zip(OUTPUTS, actions))
        gross = sum(joint[t][o] * RISKS[t][mapping[o]]
                    for t in joint for o in OUTPUTS)
        policies.append({"actions": mapping, "gross": gross, "net": gross+cost})
    gross = min(x["gross"] for x in policies)
    net = gross+cost
    assert gross <= baseline  # ignoring the information is among the 8 maps
    value = baseline-gross
    return {
        "parameters": {"p": p, "alpha": alpha, "rho_low": rho_low,
                       "rho_high": rho_high, "cost": cost},
        "joint": joint,
        "marginal": output_marginal,
        "posterior_high": posterior,
        "baseline_risks": baseline_risks,
        "baseline": baseline,
        "policies": policies,
        "best_gross": gross,
        "best_net": net,
        "gross_value_of_information": value,
        "best_overall_risk": min(baseline, net),
        "acquisition_comparison": "strictly_better" if net < baseline
            else "strictly_worse" if net > baseline else "tie",
        "optimal_acquisition_maps": [x["actions"] for x in policies
                                     if x["gross"] == gross],
    }


CASES = {
    "arrival_complete": (F(1,2), F(9,10), F(1), F(1), F(1,1000)),
    "arrival_half_independent": (F(1,2), F(9,10), F(1,2), F(1,2), F(1,1000)),
    "arrival_never": (F(1,2), F(9,10), F(0), F(0), F(1,1000)),
    "arrival_only_high": (F(1,2), F(9,10), F(0), F(1), F(1,1000)),
    "arrival_only_low": (F(1,2), F(9,10), F(1), F(0), F(1,1000)),
    "arrival_correlated_interior": (F(1,2), F(9,10), F(1,5), F(9,10), F(1,1000)),
    "uninformative_signal": (F(1,2), F(1,2), F(1), F(1), F(1,1000)),
    "cost_at_value": (F(1,2), F(9,10), F(1), F(1), F(3,1000)),
    "signal_labels_reversed": (F(1,2), F(1,10), F(1), F(1), F(1,1000)),
    "perfect_signal": (F(1,2), F(1), F(1), F(1), F(1,1000)),
}


def main():
    outcomes = {name: reference(*parameters) for name, parameters in CASES.items()}
    expected_gross = {
        "arrival_complete": F(87,1000),
        "arrival_half_independent": F(177,2000),
        "arrival_never": F(9,100),
        "arrival_only_high": F(17,200),
        "arrival_only_low": F(17,200),
        "arrival_correlated_interior": F(7,80),
        "uninformative_signal": F(9,100),
        "cost_at_value": F(87,1000),
        "signal_labels_reversed": F(87,1000),
        "perfect_signal": F(17,200),
    }
    for name, expected in expected_gross.items():
        assert outcomes[name]["best_gross"] == expected, name
        assert outcomes[name]["baseline"] == F(9,100), name
    assert outcomes["arrival_only_high"]["posterior_high"]["timeout"] == 0
    assert outcomes["arrival_only_low"]["posterior_high"]["timeout"] == 1
    payload = {
        "role": "Independent expectations prepared before producer API review",
        "scope": "Finite hypothetical decision experiment; no physical predictions",
        "arithmetic": "fractions.Fraction; exact rational values",
        "conditional_arrival_assumption": "D independent of H/L given theta",
        "cost_assumption": "Fixed cost whenever purchased, including timeout",
        "cases": outcomes,
    }
    (HERE / "PRECOMMITTED_EXPECTATIONS.json").write_text(
        json.dumps(as_text(payload), ensure_ascii=False, indent=2)+"\n")
    with (HERE / "REFERENCE_POLICY_ROWS.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["case", "purchase", "H", "L", "timeout", "gross", "net"])
        for name, outcome in outcomes.items():
            for a, risk in outcome["baseline_risks"].items():
                writer.writerow([name, False, a, a, a, risk, risk])
            for row in outcome["policies"]:
                writer.writerow([name, True, *(row["actions"][o] for o in OUTPUTS),
                                 row["gross"], row["net"]])
    print(json.dumps({k: as_text({x:v for x,v in r.items() if x in (
        "baseline", "best_gross", "best_net", "acquisition_comparison")})
        for k,r in outcomes.items()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
