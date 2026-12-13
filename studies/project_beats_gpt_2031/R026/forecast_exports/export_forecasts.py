#!/usr/bin/env python3
"""Attach declared model/prior provenance to existing forecasts; no new forecasts."""
from pathlib import Path
from itertools import product
import json,hashlib

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'temporal_forecasts'
EXPECTED_CODE='58aaf7beebe544712f94d88e5f63360798413ea8d9a0e0f13f1d179e762ee5e8'
EXPECTED_REQUIREMENTS='9e00ec4b826103adac224733dc87fdd2137a0e41b5049d13e20beae98dfab8da'

def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')
def pretty(path,x):path.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n')

def main():
    code_sha=sha((SOURCE/'temporal_forecasts.py').read_bytes())
    requirements_sha=sha((SOURCE/'REQUIREMENTS.md').read_bytes())
    if (code_sha,requirements_sha)!=(EXPECTED_CODE,EXPECTED_REQUIREMENTS):
        raise ValueError('Frozen source identity mismatch; export stopped without creating forecasts')
    model={
        'id':'R026.temporal_forecasts.boolean_structural_model','version':'1',
        'version_scope':'Export identification of the already frozen R026 model, not a new predictive model',
        'variables_in_order':['R','P','Q','E'],
        'variable_domain':[0,1],
        'precursor_definition':{'A':{'operator':'AND','inputs':['P','Q']}},
        'outcome_definition':{'Y':{'operator':'AND','inputs':['R','A','E']}},
        'expanded_outcome':'Y = R AND (P AND Q) AND E',
        'outcome_epoch':4,
        'observation_availability_epochs':{'R':1,'A':2,'E':3},
        'observation_protocols':{'precursors_only':['R','A'],'innovation_sensor':['R','A','E']},
        'forecast_target':'Y before any intervention; observational forecast',
        'source_code_sha256':code_sha,
        'source_requirements_sha256':requirements_sha,
    }
    prior={
        'id':'R026.temporal_forecasts.uniform16_prior','version':'1',
        'variables_in_order':['R','P','Q','E'],
        'worlds':[{'state':list(w),'probability_numerator':1,'probability_denominator':16}
                  for w in product((0,1),repeat=4)],
        'conditioning_rule':'Keep worlds matching every available snapshot record and renormalize their declared weights',
        'empirically_fitted':False,
        'historical_frequency_used_to_construct_prior':False,
    }
    model_hash=sha(canonical(model));prior_hash=sha(canonical(prior))
    pretty(HERE/'MODEL_DEFINITION.json',model);pretty(HERE/'PRIOR_DEFINITION.json',prior)
    source_path=SOURCE/'results/forecasts_all.jsonl'
    original_bytes=source_path.read_bytes();original_lines=original_bytes.splitlines(keepends=True)
    envelopes=[]
    for line_number,raw in enumerate(original_lines,1):
        original=json.loads(raw)
        mode=original['mode']
        if mode not in ('probabilistic','possibilities_only'):raise ValueError('Unknown forecast mode')
        envelope={
            'schema_version':'R026.forecast_context_export.v1',
            'export_kind':'existing_forecast_with_context; not a new forecast or execution',
            'forecast_id':original['forecast_id'],
            'snapshot_sha256':original['snapshot_sha256'],
            'original_record':original,
            'original_jsonl_utf8':raw.decode('utf-8'),
            'original_jsonl_line_number':line_number,
            'original_jsonl_record_sha256':sha(raw),
            'original_jsonl_file_sha256':sha(original_bytes),
            'source_code_sha256':code_sha,
            'source_requirements_sha256':requirements_sha,
            'model':{'id':model['id'],'version':model['version'],
                     'definition_sha256':model_hash,'definition':model},
            'prior':{'id':prior['id'],'version':prior['version'],
                     'definition_sha256':prior_hash,'definition':prior}
                     if mode=='probabilistic' else None,
            'hash_convention':'SHA-256 of UTF-8 JSON, sorted keys, compact separators, ensure_ascii=false; envelope hash excludes only envelope_sha256',
            'timestamp_authentication':False,
        }
        envelope['envelope_sha256']=sha(canonical(envelope))
        envelopes.append(envelope)
    output=HERE/'forecast_envelopes_all.jsonl'
    output.write_bytes(b''.join(canonical(e)+b'\n' for e in envelopes))
    restored=[json.loads(x) for x in output.read_bytes().splitlines()]
    checks=[]
    def ck(name,value):checks.append({'name':name,'passed':bool(value)})
    ck('256_envelopes_256_unique_existing_IDs',len(restored)==256 and len({e['forecast_id'] for e in restored})==256)
    ck('raw_record_bytes_identical',all(e['original_jsonl_utf8'].encode('utf-8')==raw for e,raw in zip(restored,original_lines)))
    ck('parsed_record_content_identical',all(e['original_record']==json.loads(raw) for e,raw in zip(restored,original_lines)))
    ck('raw_record_hashes_match',all(e['original_jsonl_record_sha256']==sha(raw) for e,raw in zip(restored,original_lines)))
    ck('snapshot_hashes_recomputed',all(e['snapshot_sha256']==sha(canonical(e['original_record']['snapshot'])) for e in restored))
    ck('model_hashes_recomputed',all(e['model']['definition_sha256']==sha(canonical(e['model']['definition']))==model_hash for e in restored))
    prob=[e for e in restored if e['original_record']['mode']=='probabilistic']
    sets=[e for e in restored if e['original_record']['mode']=='possibilities_only']
    ck('128_probabilistic_envelopes_carry_declared_prior',len(prob)==128 and all(e['prior']['definition_sha256']==sha(canonical(e['prior']['definition']))==prior_hash for e in prob))
    ck('128_set_only_envelopes_have_prior_null',len(sets)==128 and all(e['prior'] is None for e in sets))
    ck('envelope_hashes_recomputed',all(e['envelope_sha256']==sha(canonical({k:v for k,v in e.items() if k!='envelope_sha256'})) for e in restored))
    ck('source_forecasts_unchanged',source_path.read_bytes()==original_bytes)
    result={'kind':'context_export_validation','new_forecasts_created':0,'new_model_executions':0,
            'exported_existing_forecasts':256,'probabilistic':128,'possibilities_only':128,
            'checks_passed':sum(c['passed'] for c in checks),'checks_total':len(checks),'checks':checks,
            'original_forecasts_file_sha256':sha(original_bytes),'model_definition_sha256':model_hash,
            'prior_definition_sha256':prior_hash,'envelopes_file_sha256':sha(output.read_bytes()),
            'producer_code_sha256':code_sha,'producer_requirements_sha256':requirements_sha,
            'timestamp_authentication':False}
    pretty(HERE/'RESULTS.json',result)
    print(json.dumps(result,ensure_ascii=False))
    assert all(c['passed'] for c in checks),'Export validation failed; existing producer data unchanged.'

if __name__=='__main__':main()
