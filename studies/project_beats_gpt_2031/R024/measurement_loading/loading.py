#!/usr/bin/env python3
"""Illustrative passive parallel-RLC observation load; no historical parameter fit."""
from pathlib import Path
import math,cmath,csv,json,hashlib

ROOT=Path(__file__).resolve().parent

def response(omega,L,C,G,I):
    z=1/complex(G,omega*C-1/(omega*L))
    v=I*z
    return {'impedance_real_ohm':z.real,'impedance_imag_ohm':z.imag,
            'voltage_rms_v':abs(v),'phase_rad':cmath.phase(v),
            'source_power_w':(v*complex(I).conjugate()).real,
            'resistive_power_w':abs(v)**2*G}

def main():
    out=ROOT/'results';out.mkdir(exist_ok=True)
    L=0.01;C0=1e-9;R0=1e5;I=1e-6;w0=1/math.sqrt(L*C0)
    rows=[];checks=[];statics=[]
    def check(name,passed,detail=None):checks.append({'name':name,'passed':bool(passed),'detail':detail})
    for cp in (0.0,1e-11,1e-10,1e-9):
        c=C0+cp;wr=1/math.sqrt(L*c)
        statics.append({'Cp_f':cp,'C_total_f':c,'frequency_ratio':math.sqrt(C0/c),
                        'voltage_ratio_fixed_energy':math.sqrt(C0/c),'voltage_ratio_fixed_charge':C0/c,
                        'energy_ratio_fixed_voltage':c/C0})
        for rp in (None,1e6,1e5):
            gp=0 if rp is None else 1/rp;g=1/R0+gp
            fixed=response(w0,L,c,g,I);tuned=response(wr,L,c,g,I)
            row={'Cp_f':cp,'Rp_ohm':'infinity' if rp is None else rp,'L_h':L,'C_total_f':c,'R0_ohm':R0,
                 'I_rms_a':I,'fixed_frequency_hz':w0/(2*math.pi),'retuned_frequency_hz':wr/(2*math.pi),
                 'loaded_Q':math.sqrt(c/L)/g,
                 **{'fixed_'+k:v for k,v in fixed.items()},**{'retuned_'+k:v for k,v in tuned.items()},
                 'fixed_original_resistor_power_w':fixed['voltage_rms_v']**2/R0,
                 'fixed_instrument_power_w':fixed['voltage_rms_v']**2*gp,
                 'retuned_original_resistor_power_w':tuned['voltage_rms_v']**2/R0,
                 'retuned_instrument_power_w':tuned['voltage_rms_v']**2*gp}
            rows.append(row);label=f'Cp={cp};Rp={rp}'
            check(label+':power_balance',all(math.isclose(q['source_power_w'],q['resistive_power_w'],rel_tol=2e-12,abs_tol=1e-24) for q in (fixed,tuned)))
            check(label+':retuned_voltage',math.isclose(tuned['voltage_rms_v'],I/g,rel_tol=2e-12))
            check(label+':retuning_not_lower_amplitude',tuned['voltage_rms_v']+1e-14>=fixed['voltage_rms_v'])
            check(label+':partition',all(math.isclose(row[prefix+'resistive_power_w'],row[prefix+'original_resistor_power_w']+row[prefix+'instrument_power_w'],rel_tol=2e-12,abs_tol=1e-24) for prefix in ('fixed_','retuned_')))
    check('baseline_voltage',math.isclose(rows[0]['fixed_voltage_rms_v'],0.1,rel_tol=1e-12))
    check('baseline_frequency',math.isclose(rows[0]['fixed_frequency_hz'],50329.212104487036,rel_tol=1e-12))
    check('pure_capacitive_load_can_be_retuned_under_ideal_current_source',all(math.isclose(r['retuned_voltage_rms_v'],0.1,rel_tol=1e-12) for r in rows if r['Rp_ohm']=='infinity'))
    check('energy_and_charge_constraints_differ',all(r['voltage_ratio_fixed_energy']>r['voltage_ratio_fixed_charge'] for r in statics if r['Cp_f']>0))
    for name,data in [('all_impedance_cases',rows),('all_static_cases',statics)]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
        (out/(name+'.jsonl')).write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in data))
    result={'status':'PASS' if all(r['passed'] for r in checks) else 'FAIL','checks_passed':sum(r['passed'] for r in checks),'checks_total':len(checks),'checks':checks,'impedance_cases':len(rows),'static_cases':len(statics),'empirical_fit':False,'physical_experiment':False,'source_code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (out/'RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    return 0 if result['status']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())
