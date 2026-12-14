from pathlib import Path
import json
p=Path(__file__).parent
integer={'type':'integer','minimum':0,'maximum':9223372036854775807,
 'description':'Semantic rule also requires an integer JSON token; decimal/exponent representations and booleans are rejected by the reference parser.'}
text={'type':'string','minLength':1}
clock={'clock_domain':text,'clock_epoch':text}
interval={'type':'object','additionalProperties':False,'required':['clock_domain','clock_epoch','start_ns','end_ns'],
 'properties':{**clock,'start_ns':integer,'end_ns':integer},'description':'Additional semantic constraint: start_ns <= end_ns.'}
sample_props={k:text for k in ['source_id','channel_id','acquisition_epoch','sample_id','envelope_id','object_id','object_revision']}
sample_props.update(sequence=integer,payload_encoding={'const':'utf-8'},payload={'type':'string'},
 payload_sha256={'type':'string','pattern':'^[0-9a-f]{64}$'},acquisition=interval,receipt=interval)
schema={'$schema':'https://json-schema.org/draft/2020-12/schema',
 '$id':'urn:gpt2031:R040:sample-evidence:input:1',
 'title':'R040.sample-evidence.v1 candidate input',
 'type':'object','additionalProperties':False,'required':['contract','ledger_context_id','judgment','policy','samples'],
 'properties':{'contract':{'const':'R040.sample-evidence.v1'},'ledger_context_id':text,
  'judgment':{'type':'object','additionalProperties':False,'required':['clock_domain','clock_epoch','now_ns'],
   'properties':{**clock,'now_ns':integer}},
  'policy':{'type':'object','additionalProperties':False,'required':['max_content_age_ns','max_arrival_age_ns'],
   'properties':{'max_content_age_ns':integer,'max_arrival_age_ns':integer}},
  'samples':{'type':'array','minItems':1,'items':{'type':'object','additionalProperties':False,
   'required':list(sample_props),'properties':sample_props}}},
 'description':'Schema validates structure only. Byte hashes, ordering, immutable bindings, integer-token syntax and transactional ledger behavior are semantic checks. Fixture envelopes additionally contain purpose and expected outputs; run_suite supplies their judgment/policy/samples to the reference evaluator.'}
contract={'schema':'GPT2031.R040.sample-evidence-contract.v1','status':'candidate_not_deployed',
 'input_schema':'INPUT_SCHEMA.json','specification':'CONTRATO_FRESCOR_R040.md','reference':'evaluator.py',
 'units':'integer nanoseconds, synthetic fixture values',
 'identity_key':['source_id','channel_id','acquisition_epoch','sample_id'],
 'sequence_key':['source_id','channel_id','acquisition_epoch','sequence'],
 'immutable_binding':['sequence','object_id','object_revision','payload_encoding','payload_sha256','acquisition'],
 'transport_excluded_from_binding':['envelope_id','receipt'],
 'clock_comparability':'Supplied equality of clock_domain and clock_epoch only; no transformation or independent clock verification.',
 'age_bounds':['now_ns - end_ns','now_ns - start_ns'],
 'thresholds':{'fresh':'0 <= lower <= upper <= limit','stale':'lower > limit',
 'indeterminate':'incomparable clocks; interval crossing threshold; or interval overlapping future',
 'inconsistent':'entire acquisition/receipt interval after judgment, or acquisition certainly after receipt'},
 'record_acceptance':'Identity-ledger admission only, not action authorization or sensor validity.',
 'identity_novelty_scope':'History provided to this evaluation; histories must be retained and identified on deployment.',
 'evidence_scope':'declared_metadata_and_local_ledger_only',
 'physical_confirmation':False,'physical_consumed_bytes':None,'independent_observation':None,
 'expected_port_owner':['GPT.Ponte','GPT.Cedro','Gemini Antigravity X9'],
 'deployment_status':'No C++20, GPU, acquisition hardware or X9 execution by this module.'}
(p/'INPUT_SCHEMA.json').write_text(json.dumps(schema,ensure_ascii=False,indent=2)+'\n')
(p/'CONTRACT.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2)+'\n')
print('Wrote input schema and candidate contract.')
