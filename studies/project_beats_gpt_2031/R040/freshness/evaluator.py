"""R040.sample-evidence.v1 candidate: declared-clock intervals and local identity.

No sensors, physical confirmation, clock synchronization, GPU or network access.
This reference implementation does not change R038/R039.
"""
from __future__ import annotations
import hashlib
import json
import re

MAX_I64=(1 << 63)-1
INTERVAL_KEYS={'clock_domain','clock_epoch','start_ns','end_ns'}
SAMPLE_KEYS={'source_id','channel_id','acquisition_epoch','sample_id','sequence','envelope_id',
             'object_id','object_revision','payload_encoding','payload','payload_sha256','acquisition','receipt'}
TEXT_KEYS={'source_id','channel_id','acquisition_epoch','sample_id','envelope_id','object_id','object_revision'}

def integer(v):
    return type(v) is int and 0 <= v <= MAX_I64

def nonempty(v):
    return isinstance(v,str) and bool(v)

def valid_interval(x):
    return (isinstance(x,dict) and set(x)==INTERVAL_KEYS and
            nonempty(x['clock_domain']) and nonempty(x['clock_epoch']) and
            integer(x['start_ns']) and integer(x['end_ns']) and x['start_ns'] <= x['end_ns'])

def comparable(a,b):
    return a['clock_domain']==b['clock_domain'] and a['clock_epoch']==b['clock_epoch']

def validate(sample,judgment,policy):
    if not isinstance(sample,dict) or set(sample)!=SAMPLE_KEYS:return False
    if not all(nonempty(sample[k]) for k in TEXT_KEYS):return False
    if not integer(sample['sequence']):return False
    if sample['payload_encoding']!='utf-8' or not isinstance(sample['payload'],str):return False
    if not isinstance(sample['payload_sha256'],str) or not re.fullmatch('[0-9a-f]{64}',sample['payload_sha256']):return False
    if not valid_interval(sample['acquisition']) or not valid_interval(sample['receipt']):return False
    if not isinstance(judgment,dict) or set(judgment)!={'clock_domain','clock_epoch','now_ns'}:return False
    if not all(nonempty(judgment[k]) for k in ['clock_domain','clock_epoch']) or not integer(judgment['now_ns']):return False
    if not isinstance(policy,dict) or set(policy)!={'max_content_age_ns','max_arrival_age_ns'}:return False
    if not all(integer(v) for v in policy.values()):return False
    try:sample['payload'].encode('utf-8')
    except UnicodeEncodeError:return False
    return True

def identity(sample):
    return tuple(sample[k] for k in ['source_id','channel_id','acquisition_epoch','sample_id'])

def sequence_identity(sample):
    return tuple(sample[k] for k in ['source_id','channel_id','acquisition_epoch','sequence'])

def binding(sample):
    # Transport envelope and receipt are deliberately excluded. Every immutable
    # sample binding is preserved, including acquisition interval and object.
    keys=['sequence','object_id','object_revision','payload_encoding','payload_sha256','acquisition']
    return json.dumps({k:sample[k] for k in keys},sort_keys=True,separators=(',',':'),ensure_ascii=False)

def age(interval,judgment,limit):
    if not comparable(interval,judgment):return None,'indeterminate'
    bounds=[judgment['now_ns']-interval['end_ns'],judgment['now_ns']-interval['start_ns']]
    if bounds[1] < 0:return bounds,'inconsistent'
    if bounds[0] < 0:return bounds,'indeterminate'
    if bounds[1] <= limit:return bounds,'fresh'
    if bounds[0] > limit:return bounds,'stale'
    return bounds,'indeterminate'

def causal_order(acquisition,receipt):
    if not comparable(acquisition,receipt):return 'incomparable'
    if acquisition['start_ns'] > receipt['end_ns']:return 'inconsistent'
    if acquisition['end_ns'] <= receipt['start_ns']:return 'ordered'
    return 'overlap_indeterminate'

def new_ledger():return {'by_id':{},'by_sequence':{}}

def empty_result(n):
    return {'record_accepted':False,'rejection':None,'identity_status':'not_committed',
      'counts_as_new_reported_sample':False,'content_freshness':'not_evaluated','arrival_freshness':'not_evaluated',
      'causal_order':'not_evaluated','content_age_ns':None,'arrival_age_ns':None,
      'ledger_entries_before':n,'ledger_entries_after':n,'physical_confirmation':False,
      'physical_consumed_bytes':None,'independent_observation':None,'measurement_validity':'not_assessed',
      'claim_scope':'declared_metadata_and_local_ledger_only'}

def evaluate_sample(sample,judgment,policy,ledger):
    result=empty_result(len(ledger['by_id']))
    if not validate(sample,judgment,policy):
        result['rejection']='invalid_shape';return result
    if hashlib.sha256(sample['payload'].encode('utf-8')).hexdigest()!=sample['payload_sha256']:
        result['rejection']='payload_hash_mismatch';return result
    key=identity(sample);seq=sequence_identity(sample);bound=binding(sample)
    previous=ledger['by_id'].get(key)
    if previous is not None and previous!=bound:
        result['rejection']='identity_binding_conflict';return result
    if seq in ledger['by_sequence'] and ledger['by_sequence'][seq]!=key:
        result['rejection']='sequence_identity_conflict';return result
    ca,cf=age(sample['acquisition'],judgment,policy['max_content_age_ns'])
    ra,rf=age(sample['receipt'],judgment,policy['max_arrival_age_ns'])
    order=causal_order(sample['acquisition'],sample['receipt'])
    result.update(content_age_ns=ca,content_freshness=cf,arrival_age_ns=ra,arrival_freshness=rf,causal_order=order)
    if cf=='inconsistent':
        result.update(rejection='acquisition_definitely_future',causal_order='inconsistent');return result
    if rf=='inconsistent':
        result.update(rejection='receipt_definitely_future',causal_order='inconsistent');return result
    if order=='inconsistent':
        result['rejection']='acquisition_after_receipt';return result
    # Commit only after all reject conditions. Age uncertainty and staleness
    # remain recorded, but are not by themselves reasons to erase a record.
    status='new_reported_identity' if previous is None else 'repeated_reported_identity'
    ledger['by_id'][key]=bound;ledger['by_sequence'][seq]=key
    result.update(record_accepted=True,identity_status=status,
      counts_as_new_reported_sample=previous is None,ledger_entries_after=len(ledger['by_id']))
    return result

def evaluate_case(case):
    ledger=new_ledger()
    return [evaluate_sample(s,case['judgment'],case['policy'],ledger) for s in case['samples']]
