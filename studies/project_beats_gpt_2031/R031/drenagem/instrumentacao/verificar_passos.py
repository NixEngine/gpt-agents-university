"""Verify all rows from passive JS export; no physical inference."""
from pathlib import Path
from decimal import Decimal as D
import csv, json
B=Path(__file__).resolve().parents[1]
original={r['id']:r for r in json.loads((B/'resultados/REPRODUCAO_CEDRO_JS.json').read_text())}
reports=[]
for case in (1749,32,1560):
    with (B/f'resultados/passos/case_{case}_steps.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==48000
    positive=[]; sum_increment=D(0); previous=D(0); max_delta_error=D(0); choke=[]
    for k,row in enumerate(rows):
        assert all(D(v).is_finite() for v in row.values())
        assert int(row['k'])==k and int(row['case_id'])==case
        assert abs(D(row['step_start_s'])-D(k)/20)<D('1e-12')
        assert abs(D(row['step_end_s'])-D(k+1)/20)<D('1e-12')
        dm,acc,op=map(D,[row['outlet_increment_kg'],row['collected_end_kg'],row['min_open_begin_geometry']])
        assert dm>=0 and acc>=previous and 0<=op<=1
        max_delta_error=max(max_delta_error,abs(acc-previous-dm))
        assert max_delta_error<D('1e-15')
        if dm>0: positive.append(k)
        if op<D('.05'):
            choke.append(k); assert dm==0
        previous=acc;sum_increment+=dm
    ref=original[case]
    assert len(positive)==ref['step_thresholds'][0]['count']
    assert positive[-1]==ref['step_thresholds'][0]['last_k']
    assert choke[0]==ref['first_choke_k'] and len(choke)==ref['total_choked_steps']
    assert abs(sum_increment-previous)<D('1e-12')
    assert float(previous)==ref['checks']['m_collected_kg']['reproduced']
    assert float(rows[-1]['ice_end_kg'])==ref['checks']['m_plug_drain_kg']['reproduced']
    reports.append({'case_id':case,'rows':len(rows),'positive_steps':len(positive),
        'last_positive_k':positive[-1],'last_positive_end_s':str(D(positive[-1]+1)/20),
        'first_choke_k':choke[0],'first_choke_begin_s':str(D(choke[0])/20),
        'choked_steps':len(choke),'all_choked_steps_zero_outlet':True,
        'sum_output_increment_kg':str(sum_increment),'collected_final_kg':str(previous),
        'max_cumulative_delta_error_kg':str(max_delta_error),
        'aggregation_error_kg':str(abs(sum_increment-previous)),
        'checks_passed':True})
result={'kind':'complete local simulation replay export validation','total_rows':sum(r['rows'] for r in reports),'cases':reports,'physical_telemetry':False}
(B/'resultados/VERIFICACAO_PASSOS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
