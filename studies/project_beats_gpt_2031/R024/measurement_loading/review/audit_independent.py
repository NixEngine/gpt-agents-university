#!/usr/bin/env python3
"""Independent dimensionless audit; does not import or execute loading.py."""
from pathlib import Path
from decimal import Decimal as D, localcontext
import json, math, hashlib

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
rows=[json.loads(s) for s in (BASE/'results/all_impedance_cases.jsonl').read_text().splitlines()]
statics=[json.loads(s) for s in (BASE/'results/all_static_cases.jsonl').read_text().splitlines()]
PI=D('3.1415926535897932384626433832795028841971693993751058')
groups=[];detail=[]

def group(name,ok,description):
    groups.append(dict(name=name,passed=bool(ok),description=description))

def close(a,b):
    return math.isclose(float(a),float(b),rel_tol=1e-11,abs_tol=1e-12)

source_hash=hashlib.sha256((BASE/'loading.py').read_bytes()).hexdigest()
group('source_identity',source_hash==json.loads((BASE/'results/RESULTS.json').read_text())['source_code_sha256'],source_hash)
grid={(r['Cp_f'],str(r['Rp_ohm'])) for r in rows}
expected_grid={(cp,rp) for cp in (0,1e-11,1e-10,1e-9) for rp in ('infinity','1000000.0','100000.0')}
group('complete_case_grid',len(rows)==12 and grid==expected_grid and len(statics)==4,'12 RLC cases, 4 static cases; no sampled parameter points omitted.')
field_errors={}
with localcontext() as ctx:
    ctx.prec=50
    L=D('0.01');C0=D('1e-9');R0=D('1e5');I=D('1e-6')
    V0=I*R0; f0=1/(2*PI*(L*C0).sqrt()); Q0=R0*(C0/L).sqrt()
    for row in rows:
        r=1+D(str(row['Cp_f']))/C0
        k=D(0) if row['Rp_ohm']=='infinity' else R0/D(str(row['Rp_ohm']))
        g=1+k; beta=Q0*(r-1); denom=g*g+beta*beta
        vf=V0/denom.sqrt();vr=V0/g
        exp={'fixed_frequency_hz':f0,'retuned_frequency_hz':f0/r.sqrt(),
             'loaded_Q':Q0*r.sqrt()/g,
             'fixed_voltage_rms_v':vf,'retuned_voltage_rms_v':vr,
             'fixed_impedance_real_ohm':R0*g/denom,
             'fixed_impedance_imag_ohm':-R0*beta/denom,
             'retuned_impedance_real_ohm':R0/g,
             'retuned_impedance_imag_ohm':D(0),
             'fixed_phase_rad':-math.atan(float(beta/g)),'retuned_phase_rad':0,
             'fixed_source_power_w':I*vf*g/denom.sqrt(),
             'retuned_source_power_w':I*vr,
             'fixed_resistive_power_w':vf*vf*g/R0,
             'retuned_resistive_power_w':vr*vr*g/R0,
             'fixed_original_resistor_power_w':vf*vf/R0,
             'retuned_original_resistor_power_w':vr*vr/R0,
             'fixed_instrument_power_w':vf*vf*k/R0,
             'retuned_instrument_power_w':vr*vr*k/R0}
        failures=[]
        for field,val in exp.items():
            error=abs(float(row[field])-float(val))
            field_errors[field]=max(field_errors.get(field,0),error)
            # Resonant imaginary impedance can have tiny cancellation residuals
            # in producer floating point; scale its absolute tolerance by R0.
            ok=abs(float(row[field]))<1e-10*float(R0) if field=='retuned_impedance_imag_ohm' else close(row[field],val)
            if not ok: failures.append(field)
        detail.append(dict(Cp_f=row['Cp_f'],Rp_ohm=row['Rp_ohm'],r=str(r),g=str(g),
                           expected_voltage_fixed_v=str(vf),expected_voltage_retuned_v=str(vr),
                           expected_frequency_retuned_hz=str(f0/r.sqrt()),failures=failures))
    groups_fields=[('frequency_and_amplitudes',['fixed_frequency_hz','retuned_frequency_hz','fixed_voltage_rms_v','retuned_voltage_rms_v']),
                   ('impedance_and_phase',[f for f in exp if 'impedance' in f or 'phase' in f]),
                   ('loaded_quality_factor',['loaded_Q']),
                   ('all_power_terms',[f for f in exp if 'power' in f])]
    for name,fields in groups_fields:
        group(name,all(not set(x['failures'])&set(fields) for x in detail),
              {'formula_basis':'Dimensionless scalar closed forms; 50-digit Decimal except atan.',
               'max_absolute_field_errors':{f:field_errors[f] for f in fields}})
    static_bad=[]
    for row in statics:
        r=1+D(str(row['Cp_f']))/C0
        expected={'frequency_ratio':1/r.sqrt(),'voltage_ratio_fixed_energy':1/r.sqrt(),
                  'voltage_ratio_fixed_charge':1/r,'energy_ratio_fixed_voltage':r}
        static_bad += [dict(Cp=row['Cp_f'],field=f) for f,v in expected.items() if not close(row[f],v)]
    group('static_constraints',not static_bad,{'failures':static_bad,'basis':'E=CV_peak²/2; q=CV; ratios only; not a switching transient.'})
    group('retuning_restores_baseline_only_without_extra_conductance',
          all(close(row['retuned_voltage_rms_v'],V0) if row['Rp_ohm']=='infinity'
              else row['retuned_voltage_rms_v']<float(V0) for row in rows),
          'For this source and passive parallel load: Vretuned=I/G; added Cp changes frequency, added G changes peak.')
    group('declared_monotonicity',
          all(all(a['retuned_frequency_hz']>b['retuned_frequency_hz'] and a['fixed_voltage_rms_v']>b['fixed_voltage_rms_v']
                  for a,b in zip(s,s[1:]))
              for s in [[x for x in rows if x['Rp_ohm']==rp] for rp in ('infinity',1e6,1e5)]),
          'Increasing Cp at fixed positive G lowers tuned frequency and fixed-original-frequency amplitude.')
result=dict(review_kind='independent_dimensionless_loading_audit',producer_imported=False,
            producer_executed=False,source_sha256=source_hash,audit_groups=len(groups),
            audit_groups_passed=sum(x['passed'] for x in groups),groups=groups,cases=detail,
            physical_experiment=False,material_bugs_found=any(not x['passed'] for x in groups))
(HERE/'AUDIT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('audit_groups','audit_groups_passed','material_bugs_found')}))
assert not result['material_bugs_found']
