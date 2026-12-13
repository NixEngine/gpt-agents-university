#!/usr/bin/env python3
"""Own exact arithmetic review of P02; never imports or executes received code."""
from fractions import Fraction
from decimal import Decimal, localcontext
from math import comb, log
from pathlib import Path
import csv
import json

HERE=Path(__file__).resolve().parent
quoted={1:'0.2500',3:'0.15625',5:'0.1035',11:'3.43e-2',21:'6.42e-3',51:'5.91e-5',101:'3.26e-8'}
rows=[]
for n,value in quoted.items():
    err=Fraction(sum(comb(n,k)*3**(n-k) for k in range((n+1)//2,n+1)),4**n)
    with localcontext() as ctx:
        ctx.prec=100
        rounded=(Decimal(err.numerator)/Decimal(err.denominator)).quantize(Decimal(value))
    rows.append({'n':n,'error_numerator':err.numerator,'error_denominator':err.denominator,
                 'bayes_error_exact_float':float(err),'source_rounded_value':value,
                 'matches_declared_rounding':rounded==Decimal(value),
                 'absolute_rounding_difference':abs(float(err)-float(value)),
                 'negative_log_error_per_sample':-log(float(err))/n})
with (HERE/'identificabilidade_prumo_conferencia.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
out={'scope':'Own exact binomial calculation for two equiprobable hypotheses Bernoulli(1/4) and Bernoulli(3/4), n odd independent readings, majority decision. No measurement, physiological or robotics inference.',
     'source':'P02_NOTA_IDENTIFICABILIDADE_TAREFA_CANAL_ALEATORIO_20261213.md',
     'source_values_consistent_with_displayed_rounding':all(r['matches_declared_rounding'] for r in rows),
     'cher_noff_exponent':-log((3**.5)/2),'directed_KL':.5*log(3),'rows':rows,
     'assumptions':['Hypotheses equiprobable','Known stationary Bernoulli parameters','Conditionally independent readings','Odd n avoids ties'],
     'not_demonstrated':['Real sensor errors or correlations','Energy per sensor observation','Robotic service under emergency mode','General theorem for arbitrary measurable channels']}
(HERE/'identificabilidade_prumo_conferencia.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False,indent=2))

