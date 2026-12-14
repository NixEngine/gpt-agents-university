"""Conditional arithmetic of Tesla, Colorado Springs Notes, PDF101–108.

No new physical measurement, no simulation of the original apparatus.
The edition's quantities and alternatives are preserved separately.
"""
import json
import math
from fractions import Fraction as F
from pathlib import Path

OUT = Path(__file__).resolve().parent

def value(x):
    return {"fraction": str(x), "decimal": float(x)}

def resonance(l_h, c_f):
    t = 2 * math.pi * math.sqrt(float(l_h * c_f))
    return {"period_s": t, "frequency_Hz": 1/t}

rows=[]

# Historical cm of capacitance is converted with the rounded convention
# already used in the printed calculation (1 cm = 1/(9e11) F).
cp_exact=(16*F('0.00334') + 62*F('0.0036'))/2
cp_printed=F('0.1383')
ls=F(85,10**6)*(cp_printed/F(10**6))/(F(3600,9*10**11))
rows.append({"id":"A01","pdf_pages":[101],"kind":"conditional_arithmetic",
 "old_jar_uF":value(F('0.00334')),"new_jar_uF":value(F('0.0036')),
 "primary_uF_exact":value(cp_exact),"primary_uF_rounded_in_edition":value(cp_printed),
 "primary_L_H":value(F(85,10**6)),"resonance_rounded_C":resonance(F(85,10**6),cp_printed/F(10**6)),
 "resonance_exact_jar_sum":resonance(F(85,10**6),cp_exact/F(10**6)),
 "inferred_secondary_L_H":value(ls),"inferred_secondary_L_historical_cm":value(ls*10**9),
 "printed_secondary_L_historical_cm":2939000,
 "qualification":"Inductance inferred by matching LC periods; not independently measured. Tesla explicitly qualifies the principle."})

rows.append({"id":"A02","pdf_pages":[102],"kind":"printed_multiplication_check",
 "printed_expression":"4 × 2,939,000 = 11,765,000 cm",
 "product_of_printed_operand":4*2939000,"printed_result":11765000,
 "difference_printed_minus_product":11765000-4*2939000,
 "product_from_unrounded_A01":value(4*ls*10**9),
 "qualification":"Edition-level arithmetic discrepancy; manuscript not inspected, historical cause unknown."})

rows.append({"id":"A03","pdf_pages":[104,105],"kind":"timing_and_counts",
 "secondary_turns":160*32,"detector_rotations_per_min":24,
 "detector_rotation_period_s":value(F(60,24)),"breaks_per_s":72,
 "break_interval_s":value(F(1,72)),"wheel_teeth":180,
 "implied_wheel_rpm_if_one_event_per_tooth":value(F(72,180)*60),
 "breaks_per_detector_rotation_if_rates_exact":value(F(72)*F(60,24)),
 "qualification":"Rate reconciliation assuming one break event per tooth. The source rates are approximate; no phase or synchronization uncertainty is supplied."})

l0=F(28,10**5);c0=F('0.01336')/10**6
c1=16*F('0.00334')/10**6
rows.append({"id":"A04","pdf_pages":[105,106],"kind":"nominal_resonance",
 "turn_square_ratio_500_vs_260":value(F(500,260)**2),
 "rough_ratio_reported":4,"primary_L_H":value(l0),"primary_C_F":value(c0),
 "initial":resonance(l0,c0),"printed_frequency_Hz":82300,
 "corrected_16_jar_C_uF":value(c1*10**6),"printed_16_jar_C_uF":0.05284,
 "difference_uF_printed_minus_correct":value(F('0.05284')-c1*10**6),
 "same_L_corrected_fourfold_C":resonance(l0,c1),
 "same_L_printed_C":resonance(l0,F('0.05284')/10**6),
 "qualification":"The turn-square ratio is conditional on similar geometry. Nominal LC formula omits coupling, losses and spark-gap dynamics."})

rows.append({"id":"A05","pdf_pages":[106],"kind":"normalized_LC_counterexample",
 "initial":resonance(l0,c0),"after_C_times_4_L_divided_4":resonance(l0/4,4*c0),
 "period_ratio":value(F(1)),"impedance_sqrt_L_over_C_ratio":value(F(1,4)),
 "stored_energy_ratio_if_same_voltage":value(F(4)),
 "qualification":"Equal nominal period does not identify configuration, impedance or stored energy. The energy ratio assumes equal voltage; it is not a reproduced measurement of Tesla's input power."})

ratio=F(65,90)
rows.append({"id":"A06","pdf_pages":[107],"kind":"dielectric_inference_condition",
 "reported_capacitance_ratio":value(ratio),"thickness_ratio_reported":2,
 "permittivity_ratio_if_equal_effective_area":value(2*ratio),
 "general_relation":"epsilon_new/epsilon_old = (C_new/C_old)*(d_new/d_old)*(A_old/A_new)",
 "fill_heights_inch":{"new":10,"old":9},
 "qualification":"Effective areas and field geometry are not established by this excerpt. The 44.4% material inference requires additional assumptions; fill heights already differ. Thin planar relation is an illustrative approximation, not a model fitted to bottles."})

rows.append({"id":"A07","pdf_pages":[107],"kind":"tank_capacity_ratios",
 "old_count":16,"new_counts":[18,20,25],
 "ratios":[{"count":n,"capacity_ratio":value(ratio*F(n,16))} for n in (18,20,25)],
 "printed_future_energy_claims":["at least 60% more","best case 2.22 times"],
 "qualification":"Capacitance-count arithmetic is reproduced. Energy delivery also depends on operating voltage, topology, frequency and losses; the paragraph does not provide a complete comparison establishing the energy claims."})

rows.append({"id":"A08","pdf_pages":[108],"kind":"terminology_ambiguity",
 "phrase":"ball had reduced the period of the coil considerably",
 "nearby_phrase":"vibration ... still too fast for the primary",
 "conditional_LC_relation":"If L is fixed and C increases, period 2*pi*sqrt(L*C) increases.",
 "qualification":"Preserve literal period/frequency terminology. Adding a ball and wire can also change geometry; neither the text nor this calculation isolates all parameters."})

result={"round":"Tesla R008","source_pdf_pages":[101,108],"groups":len(rows),
 "physical_experiment":False,"apparatus_simulation":False,"arithmetic_rows":rows}
(OUT/'quantities_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({"groups":len(rows),"period_A01_s":rows[0]['resonance_rounded_C']['period_s'],
 "frequency_A04_Hz":rows[3]['initial']['frequency_Hz'],"same_period_A05":rows[4]['initial']['period_s']==rows[4]['after_C_times_4_L_divided_4']['period_s'],
 "correct_16_jar_uF":rows[3]['corrected_16_jar_C_uF']},ensure_ascii=False))
