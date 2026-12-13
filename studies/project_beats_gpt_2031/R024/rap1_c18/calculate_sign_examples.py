#!/usr/bin/env python3
"""Six illustrative amplitudes; no geometry model or reproduction of C18."""
from pathlib import Path
import math, json, csv

def main():
    root=Path(__file__).resolve().parent
    rows=[]
    for a in [1.0,0.99,0.9,0.5,0.1,0.0]:
        g=20*math.log10(a) if a>0 else None
        loss=-g if g is not None else None
        rows.append({'amplitude_abs_s21':a,'matched_power_fraction':a*a,'transmission_db':g,'positive_loss_db':loss,'gain_db_reciprocal':1/g if g not in (None,0) else None,'loss_db_reciprocal':1/loss if loss not in (None,0) else None,'status':'ZERO_TRANSMISSION_LOG_LIMIT' if a==0 else 'UNITY_TRANSMISSION_RECIPROCAL_UNDEFINED' if a==1 else 'FINITE'})
    out={'kind':'mathematical illustration; no HBM geometry or paper reproduction','assumptions':['real positive matched reference impedances','power-wave S parameters','passive amplitude 0<=abs(S21)<=1','other ports matched','pointwise frequency, no band aggregation'],'rows':rows,'conclusions':{'min_transmission_db_selects_lower_transmission':True,'max_transmission_db_matches_min_positive_loss_db':True,'unity_reciprocal_undefined':True,'amplitude_is_not_power_fraction':True},'calculation_not_counted_as_new_independent_measurements':True}
    (root/'SIGN_EXAMPLES.json').write_text(json.dumps(out,indent=2)+'\n')
    with (root/'SIGN_EXAMPLES.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)

if __name__=='__main__':main()
