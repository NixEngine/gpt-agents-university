"""Recompute printed arithmetic; not a reproduction of Tesla's apparatus."""
import json
import math
from pathlib import Path

out = Path(__file__).resolve().parent
rows = []
def record(key, page, expression, result, printed, interpretation):
    rows.append(dict(id=key, pdf_page=page, printed_page=page+5,
                     expression=expression, recalculated=result,
                     printed=printed, interpretation=interpretation))

record('wire_resistance',71,'5280/9.7',5280/9.7,544,'ohm; approximate match')
record('turn_ratio_voltage',72,'40000*36; then *0.6',{'ideal_V':40000*36,'scaled_V':40000*36*.6},
       {'first_product':1440000,'next_printed_multiplicand':1444000,'scaled':864000},
       'Visible intermediate1444000 differs from initial multiplication. No attribution to autograph.')
record('charge_and_event_rate',72,'864000*480/(9e11); result*87000',
       {'charge_C':864000*480/(9e11),'charge_per_second_A':864000*480*87000/(9e11)},
       {'reduced_expression':'86*87*48/(9e4)','value_from_reduced_expression':86*87*48/(9e4),'reported_A':4},
       'Earlier expression40.0896 differs from reduced3.9904 by aboutfactor10. Historical conversion as printed. Not RMS current.')
record('power_current_loss',72,'37500/864000; (37500/864000)^2*544',
       {'I_A':37500/864000,'resistive_loss_W':(37500/864000)**2*544},
       {'I_A':.043,'loss_W':1},'Arithmetic of a separate ideal case; waveform/power factor not supplied.')
record('coil_inductance',72,'12.57*260^2*2922/180/1e9',12.57*260**2*2922/180/1e9,.013925,
       'H; displayed factors yield0.013794. Edition reports0.013925, then rounds0.0139.')
record('ideal_capacitance',73,'9e6/142336; 1/((2*pi*160000)^2*.0139)*9e11',
       {'printed_fraction_cm':9e6/142336,'f_L_recomputed_cm':1/((2*math.pi*160000)**2*.0139)*9e11},63.2,
       'Printed fraction yields63.2307 historicalcm. Direct f,L yields64.0661cm; intermediate approximations differ.')
record('magnification_arithmetic',73,'14000/1.56',14000/1.56,8910,
       'Rounded printed ratio equals8974.36, not8910. This does not validate an actual voltage gain.')
record('turns_from_empirical_coefficient',78,'747e9/(1488e3*13e4)*sqrt(5*5.254/.254)',
       747e9/(1488e3*13e4)*math.sqrt(5*5.254/.254),39.24,
       'With printed intermediates39.2724; author compares with40 turns. Calibration/test datasets not separable in excerpt.')
record('interruptions',79,'180*20/60',180*20/60,60,'interruptions/s; exact arithmetic')
record('LC_for_60_Hz',79,'1/(0.5e-6*(2*pi*60)^2)',1/(.5e-6*(2*math.pi*60)**2),14,
       'H; ideal LC model14.0724 rounds to14. Display includes approximate long division.')
record('oscillatory_R_bound',79,'sqrt(4*1/(0.5e-6))',math.sqrt(4/.5e-6),3000,
       'ohm; exact boundary2828.427 under the stated series-RLC inequality.3000 is a loose historical approximation.')

(out/'quantities_audit.json').write_text(json.dumps({'kind':'arithmetic_reconstruction_from_printed_source',
 'units_note':'Historical centimetre-to-farad factors are used exactly as printed where applicable; no modern exact conversion substituted.',
 'physical_experiment':False,'calculations':rows},ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'calculations':len(rows),'raw_charge_rate_A':rows[2]['recalculated']['charge_per_second_A']}))
