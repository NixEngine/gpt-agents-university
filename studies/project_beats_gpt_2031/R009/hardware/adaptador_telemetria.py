"""SIL-only telemetry adapter. No sensor I/O and no actuation authority."""
from __future__ import annotations
from copy import deepcopy
import json
import math
from pathlib import Path

def adapt(sample: dict, target: str) -> dict:
    out = {
        'schema':'GPT2031.telemetry_adapter.experimental.v1',
        'metric_id':sample.get('metric_id'),
        'source_id':sample.get('source_id'),
        'generation':sample.get('generation'),
        'clock_domain':sample.get('clock_domain'),
        'sample_time_ns':sample.get('sample_time_ns'),
        'input_status':sample.get('status'),
        'input_unit':sample.get('unit'),
        'unit':target,
        'value':None,
        'status':'unavailable',
        'read_only':True,
        'control_authority':False,
    }
    if sample.get('control_authority', False) is not False:
        out['status']='unexpected_authority';return out
    if sample.get('status')!='ok':
        out['status']=sample.get('status') or 'missing_status';return out
    if any(sample.get(k) is None for k in ['source_id','generation','clock_domain','sample_time_ns']):
        out['status']='missing_provenance';return out
    value=sample.get('value')
    if isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value):
        out['status']='invalid_value';return out
    source=sample.get('unit');kind=sample.get('kind')
    if kind=='temperature' and target=='degC':
        if source=='degC':converted=float(value)
        elif source=='mdegC':converted=float(value)/1000.0
        else:out['status']='unsupported_unit';return out
    elif kind=='cpu_utilization' and target in ['fraction','percent']:
        if source not in ['fraction','percent']:
            out['status']='unsupported_unit';return out
        maximum=1.0 if source=='fraction' else 100.0
        if not 0<=value<=maximum:
            out['status']='invalid_value';return out
        fraction=float(value) if source=='fraction' else float(value)/100.0
        converted=fraction if target=='fraction' else 100.0*fraction
    else:
        out['status']='unsupported_contract';return out
    out.update(status='ok',value=converted)
    return out

def main():
    base={'metric_id':'example','source_id':'synthetic_fixture','generation':'g1',
          'clock_domain':'fixture_clock','sample_time_ns':123456789,
          'status':'ok','control_authority':False,'kind':'temperature','unit':'degC','value':-40.0}
    cases=[
      ('negative_celsius',{},'degC','ok',-40.0),
      ('negative_millidegrees',{'unit':'mdegC','value':-40000},'degC','ok',-40.0),
      ('legitimate_zero',{'value':0.0},'degC','ok',0.0),
      ('missing_value',{'value':None},'degC','invalid_value',None),
      ('sensor_unavailable',{'status':'sensor_missing','value':0.0},'degC','sensor_missing',None),
      ('nonfinite',{'value':float('nan')},'degC','invalid_value',None),
      ('unknown_units',{'unit':'unknown'},'degC','unsupported_unit',None),
      ('cpu_percent_to_fraction',{'kind':'cpu_utilization','unit':'percent','value':80.0},'fraction','ok',0.8),
      ('cpu_fraction_to_percent',{'kind':'cpu_utilization','unit':'fraction','value':0.8},'percent','ok',80.0),
      ('cpu_outside_contract',{'kind':'cpu_utilization','unit':'percent','value':101.0},'fraction','invalid_value',None),
      ('missing_generation',{'generation':None},'degC','missing_provenance',None),
      ('unexpected_actuation_authority',{'control_authority':True},'degC','unexpected_authority',None)
    ]
    records=[]
    for name,changes,target,status,value in cases:
        sample=deepcopy(base);sample.update(changes);out=adapt(sample,target)
        passed=(out['status']==status and out['value']==value and out['read_only'] and not out['control_authority'])
        # Serialize nonfinite input explicitly as a fixture marker, not JSON NaN.
        safe_input=deepcopy(sample)
        if isinstance(safe_input.get('value'),float) and not math.isfinite(safe_input['value']):safe_input['value']='NaN_fixture'
        records.append({'case':name,'input':safe_input,'target':target,'expected_status':status,'expected_value':value,'actual':out,'passed':passed})
    result={'scope':'Software-in-the-loop synthetic telemetry; no physical sensor was sampled','cases':records,
            'passed':sum(r['passed'] for r in records),'total':len(records),
            'legacy_px_source_modified':False,'physical_hardware_qualified':False}
    dest=Path(__file__).resolve().parent/'resultado_adaptador.json'
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    assert result['passed']==result['total']
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
