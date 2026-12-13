#!/usr/bin/env python3
"""Synthetic coincidence experiment inspired by a question in Tesla1919.
Two binary detector outputs per decision window, no waveform or historical apparatus.
"""
from pathlib import Path
from fractions import Fraction
import numpy as np
import csv,json,hashlib

def probabilities(p,c):
    if not 0<=c<=p<=1 or c==1:raise ValueError("Require 0<=c<=p<1")
    r=(p-c)/(1-c)
    joint=c+(1-c)*r*r
    return r,joint

def run(out):
    out.mkdir(parents=True,exist_ok=True)
    n=100000;seed=20261213
    levels=[Fraction(0),Fraction(1,5),Fraction(1,2),Fraction(1)]
    rows=[];man=[]
    for state,p in [("noise_only",Fraction(1,100)),("signal_present",Fraction(9,10))]:
        for j,theta in enumerate(levels):
            c=theta*p;r,joint=probabilities(p,c)
            rng=np.random.default_rng(seed+(0 if state=="noise_only" else 1000)+j)
            common=rng.random(n)<float(c)
            ind_a=rng.random(n)<float(r);ind_b=rng.random(n)<float(r)
            a=common|ind_a;b=common|ind_b;both=a&b
            path=out/f"{state}_theta_{j}_complete.csv"
            with path.open("w",newline="") as f:
                w=csv.writer(f);w.writerow(["window","common_event","independent_a","independent_b","detector_a","detector_b","coincidence"])
                w.writerows(zip(range(n),common.astype(int),ind_a.astype(int),ind_b.astype(int),a.astype(int),b.astype(int),both.astype(int)))
            row={"condition":state,"theta":float(theta),"marginal_p":float(p),"shared_c":float(c),
                 "independent_r":float(r),"joint_exact_fraction":str(joint),"joint_expected":float(joint),
                 "expected_count":float(n*joint),"observed_a":int(a.sum()),"observed_b":int(b.sum()),
                 "observed_joint":int(both.sum()),"observed_joint_rate":float(both.mean()),
                 "binomial_sd_under_model":float(np.sqrt(n*float(joint)*(1-float(joint)))),
                 "seed":seed+(0 if state=="noise_only" else 1000)+j,"windows":n}
            assert joint>=0 and joint<=p
            assert (c+(1-c)*r)==p
            if theta==0:assert joint==p*p
            if theta==1:assert joint==p and np.array_equal(a,b)
            rows.append(row);man.append({"file":path.name,"rows":n,"bytes":path.stat().st_size,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    result={"kind":"synthetic_binary_coincidence_model","historical_apparatus_reproduction":False,
            "seed_base":seed,"numpy_bitgenerator":"PCG64","windows_per_condition":n,"total_windows":8*n,
            "model":"C~Bernoulli(c); A=C or I_A; B=C or I_B; I_A and I_B iid Bernoulli((p-c)/(1-c)); c=theta*p",
            "joint_formula":"c+(p-c)^2/(1-c)",
            "assumptions":["Independent windows and independent conditional I_A/I_B","Known condition and synthetic probabilities","Positive common activation only; no spectrum, phase, dynamics or hardware"],
            "interpretation":"Marginal activation is held fixed within each class. Shared activation changes joint false triggers and sensitivity. Monte Carlo approximates the exact model, not an observed real-world probability.",
            "conditions":rows,"data_files":man,
            "checks":["Exact rational marginal preserved","Exact independent endpoint p^2","Exact fully shared endpoint p","Joint bounded between0andp","Shared endpoint generated channels identical"],
            "limitations":["No inference of actual Tesla receiver performance","No measured ROC or calibrated detector probabilities","No proof of historical independence assumptions","No frequency or timing authentication"]} 
    (out/"RESULTS.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    with (out/"summary.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(10,4),layout="constrained")
    for a,condition,title in zip(ax,["noise_only","signal_present"],["Interferência: coincidência falsa","Sinal presente: coincidência detectada"]):
        rr=[r for r in rows if r["condition"]==condition]
        a.plot([r["theta"] for r in rr],[r["joint_expected"] for r in rr],"o-",label="Probabilidade exata do modelo")
        a.scatter([r["theta"] for r in rr],[r["observed_joint_rate"] for r in rr],marker="x",label="Frequência em100mil janelas")
        a.set_title(title);a.set_xlabel("Fração comum theta");a.set_ylabel("Probabilidade / frequência");a.grid(alpha=.25);a.legend(fontsize=8)
    ax[0].set_yscale("log")
    fig.suptitle("Modelo sintético: exigir dois detectores depende da origem comum")
    fig.savefig(out/"coincidencia.svg");fig.savefig(out/"coincidencia.png",dpi=170);plt.close(fig)
    print(json.dumps({"total_windows":8*n,"conditions":[{k:r[k] for k in ["condition","theta","joint_expected","observed_joint"]} for r in rows]}))
if __name__=="__main__":run(Path(__file__).parent/"results")

