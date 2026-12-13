#!/usr/bin/env python3
"""R006 W011-W015: finite, reproducible algebraic design comparisons.

All quantitative inputs in configuracao.json are hypotheses. Standard library
only. No battery chemistry, SOC transient, controller switching or robot gait.
"""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def save_csv(name, rows):
    with (ROOT/name).open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def current_for_constant_power(voltage, resistance, power):
    """Lower-current root of (V_oc-I*R)*I=P; stable algebraic evaluation."""
    if power==0:return 0.0
    if resistance==0:return power/voltage
    disc=voltage**2-4*resistance*power
    if disc<0:return None
    return 2*power/(voltage+math.sqrt(disc))

def electrical_rows(c):
    out=[]
    v,a,r=c['module_open_circuit_voltage_V'],c['module_capacity_Ah'],c['module_resistance_ohm']
    p,eta,p0=c['load_requested_W'],c['converter_efficiency_assumed'],c['converter_quiescent_input_W_assumed']
    for topo in c['topologies']:
        for availability in c['available_modules']:
            n=2 if availability=='both' else 0 if availability=='none' else 1
            in_series=topo.startswith('series')
            converters=0 if topo=='series_direct' else n if topo=='independent_converters' else (1 if n else 0)
            connected=n>0 and (not in_series or n==2 or topo=='series_bypass_regulated')
            voc=(n*v if in_series else v) if n else 0.0
            req=(n*r if in_series else r/n) if n else 0.0
            terminal_power=(p if converters==0 else p/eta+converters*p0) if connected else 0.0
            if topo=='independent_converters' and connected:
                module_i=current_for_constant_power(v,r,p/n/eta+p0)
                total_i=module_i*n if module_i is not None else None
                terminal_v=v-module_i*r if module_i is not None else None
            else:
                total_i=current_for_constant_power(voc,req,terminal_power) if connected else 0.0
                module_i=(total_i if in_series else total_i/n) if total_i is not None and n else (None if total_i is None else 0.0)
                terminal_v=voc-total_i*req if total_i is not None and connected else None
            feasible=connected and module_i is not None and module_i<=c['module_current_limit_A_assumed']
            if connected and terminal_v is not None:
                low,high=c['unregulated_bus_acceptance_V_assumed'] if converters==0 else c['converter_input_range_V_assumed']
                feasible=feasible and low<=terminal_v<=high
            bus_voltage=terminal_v if converters==0 and connected else c['bus_nominal_V'] if connected else None
            emf_power=n*v*module_i if connected and module_i is not None else 0.0
            heating=n*r*module_i**2 if connected and module_i is not None else 0.0
            conv_loss=terminal_power-p if connected else 0.0
            balance=emf_power-(p+heating+conv_loss) if connected and module_i is not None else None
            reason='point_within_assumed_limits' if feasible else 'series_path_open_no_bypass_assumed' if n==1 and in_series and topo!='series_bypass_regulated' else 'no_available_module' if n==0 else 'point_outside_assumed_limits'
            out.append({
                'topology':topo,'availability':availability,'modules_present':n,
                'electrochemically_complete_modules':True,'electrical_path_connected_assumed':connected,
                'nominal_energy_present_Wh':n*v*a,
                'nominal_energy_connected_Wh':n*v*a if connected else 0.0,
                'module_nominal_voltage_V':v,'module_nominal_capacity_Ah':a,
                'input_wiring':('separate_converter_inputs' if topo=='independent_converters' else 'series' if in_series else 'parallel'),
                'nominal_pack_voltage_V':None if topo=='independent_converters' else voc,
                'nominal_pack_capacity_Ah':None if topo=='independent_converters' else a if in_series and n else n*a,
                'requested_bus_power_W':p,'converter_count':converters if connected else 0,
                'converter_efficiency_assumed':eta if converters and connected else None,
                'module_current_requested_point_A':module_i,
                'total_or_summed_input_current_A':total_i,
                'input_current_basis':'sum_of_separate_inputs' if topo=='independent_converters' else 'physical_pack_current',
                'converter_input_or_pack_terminal_voltage_V':terminal_v,
                'module_terminal_voltage_at_requested_point_V':v-module_i*r if connected and module_i is not None else None,
                'bus_voltage_at_requested_point_V':bus_voltage,
                'bus_is_regulated_by_assumption':bool(converters and connected),
                'point_feasible_under_assumed_limits':bool(feasible),
                'reason':reason,'open_circuit_source_power_W':emf_power,
                'internal_resistance_heating_W':heating,'converter_loss_plus_standby_W':conv_loss,
                'power_balance_residual_W':balance,
                'constant_parameter_energy_duration_h':n*v*a/emf_power if feasible and emf_power>0 else None,
                'duration_is_mission_autonomy':False
            })
    return out

def volume_rows(c):
    out=[]
    density=c['storage_portion_energy_density_Wh_L_assumed'];ref=c['reference_storage_fraction']
    for env in c['envelope_volume_L_per_side']:
        for fraction in c['storage_fraction_before_extra_services']:
            for extra in c['extra_service_volume_L_per_side']:
                volume=max(0,env*fraction-extra)
                energy=2*volume*density;reference=2*env*ref*density
                out.append({'envelope_L_per_side':env,'storage_fraction_before_extra':fraction,
                    'extra_service_L_per_side':extra,'storage_volume_L_per_side':volume,
                    'storage_density_Wh_L_assumed':density,'pair_energy_Wh':energy,
                    'reference_fraction':ref,'reference_pair_energy_Wh':reference,
                    'gain_vs_reference_Wh':energy-reference,'gain_vs_reference_pct':100*(energy/reference-1),
                    'fraction_of_total_pair_envelope_storage':volume/env,
                    'commercial_or_structural_battery_specification':False})
    return out

def ionic_rows(c):
    rows=[];k=c['conductivity_S_m_assumed'];a=c['cross_section_m2_assumed'];i=c['imposed_current_A_assumed']
    reference=c['ionic_path_lengths_m'][0]/(k*a)
    for length in c['ionic_path_lengths_m']:
        resistance=length/(k*a)
        rows.append({'ionic_path_length_m':length,'conductivity_S_m_assumed':k,'area_m2_assumed':a,
            'resistance_ohm':resistance,'ratio_to_shortest_path':resistance/reference,
            'imposed_current_A':i,'required_voltage_drop_at_imposed_current_V':i*resistance,
            'ohmic_loss_at_imposed_current_W':i*i*resistance,
            'scope':'uniform_ohmic_volume_only;not_a_flow_battery_model'})
    return rows

def inertia_rows(c):
    m=c['point_mass_kg_assumed'];reference=m*c['radii_m_from_same_axis'][0]**2
    return [{'point_mass_kg':m,'radius_from_axis_m':r,'moment_of_inertia_kg_m2':m*r*r,
        'ratio_to_first_radius':m*r*r/reference,'gait_energy_computed':False} for r in c['radii_m_from_same_axis']]

def pelvic_rows(c):
    energy=[];bridge=[];eta=c['dc_efficiency_assumed'];fraction=c['usable_nominal_energy_fraction_assumed']
    available=c['pelvic_reference_nominal_Wh_assumed']*eta*fraction
    for p in c['swap_power_W_assumed']:
        for minutes in c['swap_duration_min_assumed']:
            request=p*minutes/60
            energy.append({'swap_power_W_assumed':p,'swap_duration_min_assumed':minutes,
                'bus_energy_required_Wh':request,'dc_efficiency_assumed':eta,
                'usable_nominal_energy_fraction_assumed':fraction,
                'minimum_pelvic_nominal_energy_Wh':request/(eta*fraction),
                'pelvic_reference_nominal_Wh':c['pelvic_reference_nominal_Wh_assumed'],
                'reference_bus_energy_available_Wh':available,
                'reference_energy_margin_Wh':available-request,
                'reference_energy_sufficient':available>=request,
                'reference_energy_limited_duration_min':60*available/p,
                'instantaneous_power_qualification':'not_established',
                'seamless_transfer_demonstrated':False})
        for milliseconds in c['unpowered_bridge_duration_ms_assumed']:
            time=milliseconds/1000;v0=c['bus_initial_V_assumed'];vmin=c['bus_minimum_V_assumed']
            capacitance=2*p*time/(v0*v0-vmin*vmin)
            bridge.append({'load_power_W_assumed':p,'unpowered_gap_ms_assumed':milliseconds,
                'initial_bus_voltage_V':v0,'minimum_bus_voltage_V':vmin,
                'gap_energy_J':p*time,'minimum_ideal_capacitance_F':capacitance,
                'minimum_ideal_capacitance_mF':capacitance*1000,
                'initial_load_current_A':p/v0,'final_load_current_A':p/vmin,
                'energy_identity_residual_J':.5*capacitance*(v0*v0-vmin*vmin)-p*time,
                'ESR_ESL_inrush_current_limits_included':False,
                'component_selection_or_transfer_validation':False})
    return energy,bridge

def main():
    config=json.loads((ROOT/'configuracao.json').read_text())
    electrical=electrical_rows(config['W011']);volumes=volume_rows(config['W012']);ionic=ionic_rows(config['W013'])
    inertia=inertia_rows(config['W014']);pelvis,bridge=pelvic_rows(config['W015'])
    sets={'W011_topologias_completo.csv':electrical,'W012_volume_completo.csv':volumes,
          'W013_caminho_ionico_completo.csv':ionic,'W014_inercia_geometrica.csv':inertia,
          'W015_reserva_pelve_completa.csv':pelvis,'W015_ponte_capacitiva_completa.csv':bridge}
    for name,rows in sets.items():save_csv(name,rows)
    # Power conservation is a necessary, independent physical identity for each
    # feasible constant-power point. Other checks identify dimensional/accounting
    # errors; they are not battery or switching qualification.
    residual=max(abs(x['power_balance_residual_W']) for x in electrical if x['power_balance_residual_W'] is not None)
    both=[x for x in electrical if x['availability']=='both']
    series=next(x for x in both if x['topology']=='series_regulated')
    parallel=next(x for x in both if x['topology']=='parallel_shared_boost')
    match=abs(series['open_circuit_source_power_W']-parallel['open_circuit_source_power_W'])
    checks={
        'scope':'algebraic_consistency_only;no_physical_validation',
        'counts':{k:len(v) for k,v in sets.items()},
        'max_W011_power_balance_abs_W':residual,
        'same_module_energy_all_two_module_topologies_Wh':sorted(set(x['nominal_energy_present_Wh'] for x in both)),
        'same_eta_shared_converter_series_parallel_source_power_difference_W':match,
        'max_ideal_capacitor_energy_identity_abs_J':max(abs(x['energy_identity_residual_J']) for x in bridge),
        'reference_volume_zero_extra_zero_gain_cases':sum(x['storage_fraction_before_extra']==config['W012']['reference_storage_fraction'] and x['extra_service_L_per_side']==0 and abs(x['gain_vs_reference_Wh'])<1e-9 for x in volumes),
        'volume_gain_cases':sum(x['gain_vs_reference_Wh']>1e-9 for x in volumes),
        'volume_equal_cases':sum(abs(x['gain_vs_reference_Wh'])<=1e-9 for x in volumes),
        'volume_loss_cases':sum(x['gain_vs_reference_Wh']<-1e-9 for x in volumes),
        'pelvic_energy_insufficient_cases':sum(not x['reference_energy_sufficient'] for x in pelvis)
    }
    assert residual<1e-9 and match<1e-9
    expected_pair_energy=2*config['W011']['module_open_circuit_voltage_V']*config['W011']['module_capacity_Ah']
    assert checks['same_module_energy_all_two_module_topologies_Wh']==[expected_pair_energy]
    if config['W012']['reference_storage_fraction'] in config['W012']['storage_fraction_before_extra_services'] and 0 in config['W012']['extra_service_volume_L_per_side']:
        assert checks['reference_volume_zero_extra_zero_gain_cases']==len(config['W012']['envelope_volume_L_per_side'])
    assert checks['max_ideal_capacitor_energy_identity_abs_J']<1e-10
    (ROOT/'verificacao_algebrica.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(checks,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
