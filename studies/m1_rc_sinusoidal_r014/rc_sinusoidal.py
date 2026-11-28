#!/usr/bin/env python3
"""GAU R014: finite synthetic RC experiment. Standard library only, no network."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import platform
import sys
from datetime import datetime, timezone

R = 1000.0
C = 1e-6
TAU = R * C
VM = 5.0  # peak, not RMS
FREQUENCIES = (10.0, 100.0, 1.0 / (2.0 * math.pi * TAU), 1000.0)


def reference(t, frequency):
    omega = 2.0 * math.pi * frequency
    x = omega * TAU
    vs = VM * math.sin(omega * t)
    steady = VM / (1.0 + x*x) * (math.sin(omega*t) - x*math.cos(omega*t))
    transient = VM * x / (1.0 + x*x) * math.exp(-t/TAU)
    voltage = steady + transient
    derivative = VM / (1.0+x*x) * (omega*math.cos(omega*t) + x*omega*math.sin(omega*t) - x/TAU*math.exp(-t/TAU))
    return vs, voltage, steady, transient, C*derivative


def projection(values, times, frequency):
    """Fundamental projection on an equally spaced complete cycle, excluding its duplicate end."""
    omega = 2.0 * math.pi * frequency
    count = len(values)
    a = 2.0 / count * math.fsum(v*math.sin(omega*t) for v,t in zip(values,times))
    b = 2.0 / count * math.fsum(v*math.cos(omega*t) for v,t in zip(values,times))
    amplitude = math.hypot(a,b)
    phase = math.atan2(b,a)
    return {'sine_coefficient_V': a, 'cosine_coefficient_V': b,
            'amplitude_V': amplitude, 'gain': amplitude/VM,
            'phase_deg': math.degrees(phase),
            'rms_V': math.sqrt(math.fsum(v*v for v in values)/count),
            'mean_V': math.fsum(values)/count}


def simulate(frequency, refinement):
    period = 1.0 / frequency
    per_cycle = math.ceil(max(128, period/(0.1*TAU))) * refinement
    cycles = math.ceil(12.0*TAU/period) + 2
    h = period/per_cycle
    n = cycles*per_cycle
    a = h/TAU
    v = 0.0
    rows = []
    max_error = 0.0
    max_ode_residual = 0.0
    for k in range(n+1):
        t = k*h
        vs, exact, steady, transient, analytic_i = reference(t,frequency)
        i = (vs-v)/R
        rows.append([t,vs,v,exact,steady,transient,i,analytic_i])
        max_error = max(max_error,abs(v-exact))
        max_ode_residual = max(max_ode_residual,abs(R*analytic_i + exact-vs))
        if k < n:
            vs_next = VM*math.sin(2*math.pi*frequency*((k+1)*h))
            # Trapezoidal discretization of tau*v' + v = Vs(t): both source endpoints.
            v = ((1.0-a/2.0)*v + a/2.0*(vs+vs_next))/(1.0+a/2.0)
    late = rows[n-per_cycle:n]
    fit = projection([r[2] for r in late],[r[0] for r in late],frequency)
    exact_fit = projection([r[3] for r in late],[r[0] for r in late],frequency)
    x = 2.0*math.pi*frequency*TAU
    theory_gain = 1.0/math.sqrt(1.0+x*x)
    theory_phase = -math.degrees(math.atan(x))
    theory_i_peak = VM/R*x/math.sqrt(1+x*x)
    avg_source_power = math.fsum(r[1]*r[6] for r in late)/per_cycle
    avg_resistor_power = math.fsum(R*r[6]*r[6] for r in late)/per_cycle
    result = {'frequency_Hz':frequency,'refinement':refinement,'period_s':period,
              'step_s':h,'steps_per_cycle':per_cycle,'cycles':cycles,'total_steps':n,
              'fit_window_start_s':late[0][0], 'fit_window_end_exclusive_s':rows[n][0],
              'fit_window_start_over_tau':late[0][0]/TAU,'max_node_voltage_error_V':max_error,
              'analytic_ode_residual_max_V':max_ode_residual,
              'theory':{'gain':theory_gain,'capacitor_phase_vs_source_deg':theory_phase,
                        'capacitor_peak_V':VM*theory_gain,'capacitor_rms_V':VM*theory_gain/math.sqrt(2),
                        'current_peak_A':theory_i_peak,'current_rms_A':theory_i_peak/math.sqrt(2),
                        'current_phase_vs_source_deg':90+theory_phase,
                        'resistor_average_power_W':R*theory_i_peak**2/2},
              'numeric_late_cycle_projection':fit,'analytic_late_cycle_projection':exact_fit,
              'gain_error':fit['gain']-theory_gain,'phase_error_deg':fit['phase_deg']-theory_phase,
              'numeric_late_cycle_mean_source_power_W':avg_source_power,
              'numeric_late_cycle_mean_resistor_power_W':avg_resistor_power,
              'numeric_cycle_power_difference_W':avg_source_power-avg_resistor_power}
    return result,rows,per_cycle


def run(output):
    output.mkdir(parents=True,exist_ok=True)
    results=[]
    checks=[]
    for frequency in FREQUENCIES:
        runs=[]
        for refinement in (1,2):
            result,rows,per_cycle=simulate(frequency,refinement)
            results.append(result);runs.append(result)
            if refinement==2:
                # Samples for plots: numeric checks above always use every computed node.
                stride=max(1,math.ceil((len(rows)-1)/400))
                selected=sorted(set(range(0,len(rows),stride))|{len(rows)-1})
                filename='samples_'+format(frequency,'.9g').replace('.','p')+'Hz.csv'
                with (output/filename).open('w',newline='') as stream:
                    w=csv.writer(stream,lineterminator='\n')
                    w.writerow(['time_s','source_V','numerical_capacitor_V','analytic_capacitor_V','steady_capacitor_V','analytic_transient_V','numerical_current_A','analytic_current_A'])
                    w.writerows([[format(value,'.13g') for value in rows[k]] for k in selected])
                result['display_samples_file']=filename
                result['display_sample_count']=len(selected)
                result['display_sampling_stride']=stride
        checks.append({'name':'second_order_refinement_'+str(frequency),'passed':runs[1]['max_node_voltage_error_V']<0.27*runs[0]['max_node_voltage_error_V'],
                       'observed_error_ratio':runs[1]['max_node_voltage_error_V']/runs[0]['max_node_voltage_error_V']})
        checks.append({'name':'late_cycle_gain_phase_'+str(frequency),'passed':abs(runs[1]['gain_error'])<1e-4 and abs(runs[1]['phase_error_deg'])<0.01,
                       'gain_error':runs[1]['gain_error'],'phase_error_deg':runs[1]['phase_error_deg']})
    checks.append({'name':'analytic_initial_conditions','passed':all(abs(reference(0,f)[1])<1e-14 and abs(reference(0,f)[4])<1e-14 for f in FREQUENCIES)})
    residual=max(r['analytic_ode_residual_max_V'] for r in results)
    checks.append({'name':'analytic_ode_against_independent_current_derivative','passed':residual<2e-14,'max_residual_V':residual})
    checks.append({'name':'late_windows_after_12_tau','passed':all(r['fit_window_start_over_tau']>=12 for r in results)})
    frequency=1000.0
    result,rows,per_cycle=simulate(frequency,2)
    early=rows[:per_cycle]
    early_fit=projection([r[3] for r in early],[r[0] for r in early],frequency)
    short_window={'frequency_Hz':frequency,'uses':'analytic startup response, no numerical integration error',
                  'window_s':[0,1/frequency],'sample_count':per_cycle,'projection':early_fit,
                  'steady_gain':result['theory']['gain'],'steady_phase_deg':result['theory']['capacitor_phase_vs_source_deg'],
                  'gain_bias':early_fit['gain']-result['theory']['gain'],
                  'phase_bias_deg':early_fit['phase_deg']-result['theory']['capacitor_phase_vs_source_deg']}
    checks.append({'name':'first_cycle_projection_is_not_steady_state','passed':abs(short_window['phase_bias_deg'])>1,
                   'phase_bias_deg':short_window['phase_bias_deg']})
    checks.append({'name':'cutoff_gain_and_phase','passed':abs(results[4]['theory']['gain']-1/math.sqrt(2))<1e-14 and abs(results[4]['theory']['capacitor_phase_vs_source_deg']+45)<1e-12})
    assert all(c['passed'] for c in checks),checks
    summary={'experiment_id':'GAU-M1-RC-SINUSOIDAL-R014','model':{'R_ohm':R,'C_F':C,'tau_s':TAU,'source_peak_V':VM,'source_rms_V':VM/math.sqrt(2),'initial_capacitor_V':0,
             'source':'Vm*sin(2*pi*f*t), t>=0; zero before t=0','method':'trapezoidal with both source endpoints'},
             'cases':results,'short_window_control':short_window,'checks':checks,
             'scope':'Finite synthetic numerical experiment; no physical measurement or learner assessment.'}
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    execution={'created_at_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'platform':platform.platform(),
               'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'case_count':len(results),'check_count':len(checks),'all_checks_passed':True}
    (output/'execution.json').write_text(json.dumps(execution,indent=2)+'\n')
    return summary


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parent/'results')
    args=parser.parse_args();summary=run(args.output)
    print(json.dumps({'cases':len(summary['cases']),'checks':len(summary['checks']),'all_checks_passed':True,'short_window_control':summary['short_window_control']}))
