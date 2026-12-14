"""Conservative denominator qualification over preserved v1 prefix recovery."""
import argparse,json
from pathlib import Path
from recuperar import recover

def recover_v2(source,output):
    r=recover(source,output);prefix=Path(output)/'PREFIX_VERIFICADO.jsonl'
    first=next(iter(prefix.read_bytes().splitlines()),None)
    config=json.loads(first)['data'] if first is not None else {}
    planned=config.get('planned_attempts')
    confirmed={x['attempt_id'] for x in r['attempts']}
    covered=isinstance(planned,list) and set(planned)==confirmed
    r.update({'recovery_schema':'R034.recovery.v2','planned_attempts_if_recorded':planned,
              'all_planned_starts_confirmed_in_prefix':covered,
              'total_denominator_beyond_prefix_unknown':True,
              'confirmed_starts_are_lower_bound_only':True,
              'recorded_finalized_count':sum(x['finalization_recorded'] for x in r['attempts']),
              'campaign_closure_recorded':False,
              'campaign_completion_not_inferred_from_clean_EOF':True,
              'v1_correction':'Neither clean EOF nor equality with planned count establishes complete real denominator; this schema records no campaign closure'})
    (Path(output)/'RECUPERACAO.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');return r

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--output-dir',type=Path,required=True);a=p.parse_args();r=recover_v2(a.source,a.output_dir);print(json.dumps({k:v for k,v in r.items() if k!='attempts'},indent=2))
