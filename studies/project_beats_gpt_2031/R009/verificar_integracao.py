#!/usr/bin/env python3
"""Read-only reconciliation of independent R009 outputs; writes one review record."""
from pathlib import Path
from decimal import Decimal
import csv, hashlib, json, math

R = Path(__file__).resolve().parent
checks = []
def load(p):
    return json.loads((R / p).read_text())
def rows(p):
    with (R / p).open(newline='') as f:
        return list(csv.DictReader(f))
def record(name, ok, detail=None):
    checks.append({'name': name, 'passed': bool(ok), 'detail': detail})

mech = rows('mecanica/varredura_completa.csv')
nom = rows('mecanica/nominais.csv')
dual = rows('dual/energia_termica_completo.csv')
jobs = rows('dual/escalonamento_jobs_completos.csv')
record('mechanics complete grid has 3888 rows', len(mech) == 3888)
record('dual current grid has 5184 rows', len(dual) == 5184)
record('scheduler preserves 2764 jobs', len(jobs) == 2764)
record('mechanics mass and energy relation across full grid', all(abs(float(r['total_mass_kg']) - 40 - float(r['total_nominal_Wh']) / float(r['pack_Wh_kg']) - float(r['compute_total_kg'])) < 1e-10 for r in mech))
record('mechanics finite nominal outputs', all(math.isfinite(float(r[k])) for r in nom for k in ['total_mass_kg','static_com_z_m','peak_shoulder_torque_Nm','shaft_bus_mean_regen40_W']))
record('emergency pools and ordinary pools remain distinct', all(float(r['selected_pool_nominal_wh']) == float(r['reserve_nominal_wh'] if r['mode'] == 'emergency' else r['routine_nominal_wh']) for r in dual))
selected = [r for r in dual if r['fault']=='INTACT' and r['mode']=='emergency' and r['policy']=='SPLIT_DYNAMIC' and float(r['ambient_c'])==-40 and float(r['ua_scale'])==1]
for r in selected:
    expected = max(Decimal(0), Decimal(r['selected_pool_nominal_wh']) * Decimal('.8') * Decimal('.8') * Decimal('.7') * Decimal('.9') - Decimal(1))
    record('independent Decimal bus energy '+r['layout'], abs(Decimal(r['bus_energy_after_transition_wh'])-expected) < Decimal('1e-10'), str(expected))
    record('selected duration equals available energy divided by load '+r['layout'], abs(float(r['conditional_service_h'])-float(expected)/float(r['total_assumed_w'])) < 1e-10)
record('lost brain has no credited active agent duration', all(r['conditional_service_h']=='' and r['essential_executor_present']=='False' for r in dual if r['layout']!='BASE_CALVES' and r['fault']=='LOSS_RIGHT_ARM'))
record('unprovided heat rejection invalidates service', all(r['conditional_service_h']=='' for r in dual if float(r['required_extra_heat_rejection_w'])>1e-9))
record('no real agent service claimed by grid', all(r['real_agent_service_verified']=='False' for r in dual))
net = load('rede/execucao_01/resumo_rede.json')
record('datagram counts reconcile with inserted events', net['sent']-net['injected_drops']+net['duplicates_forwarded']==net['received_including_duplicates']==720)
record('admission comparison preserves both sides', net['policies']['sequence_only_hold']['accepted_semantic_violation_packets']==306 and net['policies']['gated_local_fallback']['accepted_semantic_violation_packets']==0)
record('all network checks passed under their declared scope', load('rede/execucao_01/verificacao.json')['failed']==0)
record('active validity limitation retained as separate audit', (R/'notas/revisao_validade_ativa.md').exists() and (R/'rede/auditoria_validade_ativa.json').exists())
record('earlier auxiliary version preserved', (R/'dual/desenvolvimento/v1_aux_centralizado/estudo_dual.py').exists())
sig=load('x9/validacao_sigterm_local_01/verificacao.json')
record('signal validation belongs to current collector', sig['collector_sha256']==hashlib.sha256((R/'x9/coletor_x9.py').read_bytes()).hexdigest())
record('owned hook actually terminated after collector SIGTERM', sig['failed']==0 and sig['collector_exit_code']==143 and sig['hook_process_group_absent'])

prior = {
 'Project_Beats_GPT_2031_R008_Completo.zip':'da46902d42ea650ce3a661e1efa2d73b1cd68954a19762dcb6c4c9f2e267b8c7',
 'Project_Beats_GPT_2031_R008A_Completo.zip':'5ef2b790d297267e8d2c76963195b1ea61f5a51b56a9a9a00f0961258b83a6c1',
 'Project_Beats_GPT_2031_R008B_Completo.zip':'484fc96692184cc11298b06491f73f3b5142df853ed862ff7be1977f95a22330'}
for name, expected in prior.items():
    p=R.parent/name
    actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
    record('prior archive unchanged '+name, actual==expected, actual)

result={'scope':'Independent integration reconciliation; not new physical or inference validation', 'checks':checks, 'passed':sum(c['passed'] for c in checks), 'failed':sum(not c['passed'] for c in checks), 'selected_emergency':selected}
(R/'VERIFICACAO_INTEGRACAO.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':result['passed'],'failed':result['failed']},indent=2))
assert result['failed']==0
