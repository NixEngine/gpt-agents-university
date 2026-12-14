"""R009: conditional reconstructions, not a simulation or physical validation.

The source is Colorado Springs Notes, edition 1978, PDF109–116.
Units and assumptions remain explicit. No damaged source values are overwritten.
"""
from fractions import Fraction as F
from pathlib import Path
import math
import json

OUT=Path(__file__).resolve().parent
rows=[]
def q(x):return {'exact_fraction':str(x),'decimal':float(x)}

wave=F(186000,240000);half_ft=wave*F(5280,2)
rows.append({'id':'A01','pdf_pages':[111],'kind':'wavelength_and_winding_arithmetic',
 'assumed_speed_miles_per_second':186000,'frequency_Hz':240000,
 'wavelength_miles':q(wave),'half_wavelength_feet':q(half_ft),
 'turns_if_mean_length_exactly_4_5_inches':q(half_ft*12/F('4.5')),
 'actual_reported_turns':32*160,'mean_turn_inches_needed_for_reported_turn_count':q(half_ft*12/F(32*160)),
 'qualification':'The text says a little over4.5in, not exactly4.5in. Propagation speed and winding-mode equivalence are design assumptions, not validated by this arithmetic.'})

f=240000;cap=F('0.5')/10**6
needed_L=1/((2*math.pi*f)**2*float(cap))
printed_L_cm=9000
rows.append({'id':'A02','pdf_pages':[111],'kind':'LC_inverse_from_printed_parameters',
 'f_Hz':f,'C_F':q(cap),'required_L_H':needed_L,'required_L_historical_cm_using_1cm_equals_1nH':needed_L*10**9,
 'literal_expression_2_over_480pi_squared_H':2/(480*math.pi)**2,
 'printed_result_historical_cm':printed_L_cm,
 'ratio_printed_to_reconstructed':printed_L_cm/(needed_L*10**9),
 'frequency_if_L_equals_printed_9000cm_Hz':1/(2*math.pi*math.sqrt(printed_L_cm*1e-9*float(cap))),
 'qualification':'The printed inverse expression and declared frequency/capacitance agree with each other but not with9000cm. Historical cause of discrepancy unknown; no manuscript inspected.'})

spool=F('28.3')*2500/F('9.525')*F('1.257')
rows.append({'id':'A03','pdf_pages':[111],'kind':'literal_geometric_expression',
 'literal_expression':'(28.3*2500/9.525)*1.257','computed_result':q(spool),'printed_result':9358,
 'qualification':'Only literal printed arithmetic is checked. The coefficient1.257 and geometric inductance model are not independently validated.'})

old=F('0.00334');new=F('0.00367');right=3*16*new
capacities=[]
for count,printed in ((1,F('0.03424')),(2,F('0.04336')),(3,F('0.0498'))):
 left=16*(old+count*new)
 total=1/(2/left+2/right)
 capacities.append({'new_tanks_in_left_group':count,'left_group_uF':q(left),'right_group_uF':q(right),'computed_total_uF':q(total),'printed_total_uF':q(printed),'printed_minus_computed_uF':q(printed-total)})
rows.append({'id':'A04','pdf_pages':[112],'kind':'series_parallel_capacity_arithmetic',
 'old_jar_uF':q(old),'new_jar_uF':q(new),'rows':capacities,
 'qualification':'C1/C2 follow printed reciprocal equations. C3 extends the same topology after adding tank a as described and drawn; differences are small relative to unspecified measurement precision.'})

rows.append({'id':'A05','pdf_pages':[112],'kind':'reported_settled_voltage_changes',
 'initial_V':102,'rows':[{'settled_V':v,'ratio':q(F(v,102)),'increase_percent':q(100*F(v-102,102)),'transient_peak_V':None} for v in (122,126,130)],
 'qualification':'Source states a higher transient before settling. Peaks, duration, instrument bandwidth and sampled time series are not quantified;130V is not substituted for peak.'})

normalized_new=(F('20.66')/7)*F(167,164);old_per=F('19.7')/2
ratio=normalized_new/old_per
rows.append({'id':'A06','pdf_pages':[113],'kind':'per_bottle_voltage_normalization',
 'new_deflection_7_bottles':q(F('20.66')),'new_test_V':164,'old_deflection_2_bottles':q(F('19.7')),'old_test_V':167,
 'new_per_bottle_at_old_voltage':q(normalized_new),'old_per_bottle':q(old_per),'new_to_old_ratio':q(ratio),
 'ratio_rounded_in_source':q(F('0.3')),'new_tank_39_vs_old_16_ratio_using_rounded':q(F(39,16)*F('0.3')),
 'new_tank_ratio_using_unrounded':q(F(39,16)*ratio),
 'qualification':'Reproduces the source linear deflection/voltage normalization. Individual repeated readings are absent; only their reported averages are available.'})

area_old=F('4.5625')**2/4+F('4.5625')*(F('8.5')+F('1.5'))
area_new=F('3.125')**2/4+F('3.125')*(6+F(8,3))
area_ratio=area_old/area_new
rows.append({'id':'A07','pdf_pages':[113,114],'kind':'area_weight_thickness_and_dielectric_inference',
 'old_area_without_common_pi_square_inches':q(area_old),'new_area_without_common_pi_square_inches':q(area_new),
 'area_old_over_new':q(area_ratio),'mass_new_over_old':q(F(24,32)),
 'thickness_new_over_old_if_uniform_equal_density':q(F(24,32)*area_ratio),
 'thickness_ratio_reported_after_breaking_bottles':3,
 'epsilon_ratio_with_source_rounded_C_and_reported_thickness':q(F('0.3')*3*area_ratio),
 'epsilon_ratio_with_unrounded_C_and_reported_thickness':q(ratio*3*area_ratio),
 'qualification':'Average geometry and thickness remain approximations. Weight proxy assumes comparable density and uniform thickness; source specifically identifies uneven/heavy bottoms as confounder and revises using broken bottles.'})

rows.append({'id':'A08','pdf_pages':[114,115],'kind':'alternative_bottle_comparison',
 'Vichy_to_Maniton_deflection_same_voltage':q(F('4.3')/9),
 'surface_ratio_from_listed_cylinders':q(F('3.5')*F('6.5')/(F('3.125')*8)),
 'source_approx_surface_ratio':q(F(23,25)),
 'qualification':'A mechanically suitable thick wall can have insufficient capacitance for the chosen two-set topology. This is a source-specific suitability judgment, not a universal ranking of materials.'})

rows.append({'id':'A09','pdf_pages':[115],'kind':'failure_observation_not_probability_estimate',
 'sample_count_reported':7,'failures_reported_after_some_time_at_22500V':3,
 'test_frequency_Hz':144,'source_series_withstand_inference_V':30000,
 'failure_dependence_candidates':['electrical oscillation after a rupture','mechanical concussion after a rupture'],
 'empirical_failure_probability':None,'time_to_failure_distribution':None,
 'qualification':'Do not turn3/7 into an independent reliability estimate: exposure duration and dependence are unresolved; the144Hz test is not a240kHz qualification. The30000V series statement is a historical inference, not a reproduced rating.'})

rows.append({'id':'A10','pdf_pages':[109,110],'kind':'conditional_electrostatic_counterexample',
 'assumptions':['isolated spherical conductor approximation','electrostatic state','same assigned potential V'],
 'relations':['V=kQ/R','E_surface=kQ/R^2=V/R'],
 'radius_ratio':2,'same_potential_surface_field_ratio_small_to_large':2,
 'qualification':'Different surface fields can occur at the same potential. This does not model Tesla dynamic apparatus; high-frequency voltage differences along a real wire require separate evidence. Visible leakage alone does not identify voltage difference.'})

report={'round':'Tesla R009','source_pdf_pages':[109,116],'groups':len(rows),'physical_measurement':False,'apparatus_simulation':False,'rows':rows}
(OUT/'quantities_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'groups':len(rows),'required_L_H':needed_L,'printed_L_cm':printed_L_cm,'new_old_C_ratio':float(ratio),'thickness_proxy_ratio':float(F(24,32)*area_ratio),'epsilon_ratio_rounded_C':float(F('0.3')*3*area_ratio)},ensure_ascii=False))
