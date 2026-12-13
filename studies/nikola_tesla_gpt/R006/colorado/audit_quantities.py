"""Reconstruct the printed calibration and the ideal drawn resistor network.
This is not a new galvanometer measurement; raw historical text is unchanged.
"""
from fractions import Fraction as F
from pathlib import Path
import json

out=Path(__file__).resolve().parent
E=F(143,100);Rg=F(2530);Rs=F(10000)
rows=[]
for shunt,deflection in [(F(100),F(27,2)),(F(1000),F(98))]:
    total=E/(Rs+Rg*shunt/(Rg+shunt))
    branch=total*shunt/(Rg+shunt)
    printed_rule=total*shunt/Rg
    rows.append({'shunt_ohm':float(shunt),'recorded_scale_deflection':float(deflection),
      'total_current_A':float(total),'network_galvanometer_current_A':float(branch),
      'printed_rule_current_A':float(printed_rule),'printed_rule_vs_network':float(printed_rule/branch),
      'network_current_per_scale_unit_A':float(branch/deflection),
      'printed_rule_current_per_scale_unit_A':float(printed_rule/deflection),
      'exact_network_current_fraction_A':str(branch)})
network_ratio=F(rows[1]['exact_network_current_fraction_A'])/F(rows[0]['exact_network_current_fraction_A'])
deflection_ratio=F(98)/F(27,2)
result={'source_pdf_page':88,'printed_page':93,'note_date':'1899-07-20',
 'kind':'conditional circuit reconstruction and printed arithmetic audit',
 'assumptions':['Ideal1.43V source','Exact displayed resistor values10000 and2530 ohms for arithmetic','Shunt100 or1000 ohms parallel to galvanometer','No source internal resistance or additional branches in model','Scale units not identified with geometric angle'],
 'attribution':'Possible total-versus-branch current mismatch in examined edition; no autograph consulted',
 'printed_literal_first_current_A':float(F(37609,100)/F(67179090)),
 'printed_literal_K_A_per_scale_unit':float(F(37609,100)/F(67179090)/F(27,2)),
 'printed_reciprocal_K_A_per_scale_unit':1/2411438,
 'cases':rows,'network_current_ratio_second_first':float(network_ratio),
 'printed_rule_current_ratio_second_first':rows[1]['printed_rule_current_A']/rows[0]['printed_rule_current_A'],
 'recorded_deflection_ratio_second_first':float(deflection_ratio),
 'deflection_ratio_over_network_ratio_minus1_percent':float((deflection_ratio/network_ratio-1)*100),
 'printed_current_ratio_first_second':10716.7/100961.9,
 'physical_experiment':False,'uncertainty_budget_available':False,
 'interpretation':'3.42% is discrepancy conditional on ideal circuit, not an isolated empirical nonlinearity estimate.'}
(out/'quantities_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'network_I_uA':[r['network_galvanometer_current_A']*1e6 for r in rows],'ratio':float(network_ratio),'relative_ratio_difference_percent':result['deflection_ratio_over_network_ratio_minus1_percent']}))
