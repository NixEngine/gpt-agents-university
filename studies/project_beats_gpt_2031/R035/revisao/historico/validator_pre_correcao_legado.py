"""Explicit local-transition profile; acceptance is not authenticity/completeness.

validate_event expects a previously accepted prefix. inspect_bytes is the public
entry for an untrusted byte stream and preserves the first invalid suffix.
"""
import argparse,json,re,hashlib
from pathlib import Path
from vendor.r034_lifecycle import validate_lifecycle

PROFILE='R035.local-transitions.v1'
KINDS={'config','started','spawn_intent','spawn_failed','process_started','request_written','write_intent','write_progress','write_failed','stdout_chunk','stderr_chunk','received','process_exited','child_ack','cleanup_intent','cleanup_result','termination_requested','cancelled','producer_error','decision','horizon','attempt_finalized'}

class ValidationError(ValueError):
    def __init__(self,code,message):self.code=code;super().__init__(message)

def reject(code,message):raise ValidationError(code,message)

def shape(e):
    required={'seq','kind','attempt_id','recorded_time','data','prev_hash','hash'}
    if not isinstance(e,dict):reject('event_not_object','Event must be a JSON object')
    if set(e)!=required:reject('event_fields','Envelope fields differ from this profile')
    if type(e['seq']) is not int or e['seq']<0:reject('sequence_type','seq must be a nonnegative integer')
    if not isinstance(e['kind'],str) or e['kind'] not in KINDS:reject('unsupported_kind','Kind is outside this profile')
    if not isinstance(e['data'],dict):reject('data_not_object','data must be a JSON object')
    if e['kind']!='config' and (not isinstance(e['attempt_id'],str) or not e['attempt_id']):reject('attempt_id_type','Attempt identity is required')
    for key in ['hash','prev_hash']:
        if not isinstance(e[key],str) or re.fullmatch('[0-9a-f]{64}',e[key]) is None:reject('hash_type','Hash must be lowercase SHA-256 hex')

def state(history,aid):
    s={'spawn_intent':False,'creation':None,'exit_seen':False,'returncode':None,'stdout_closed':False,'writes':{},'confirmed_offset':0,'write_channel_failed':False,'cleanup_methods':[],'cleanup_result':None,'decision':False,'horizon':False,'finalized':False}
    for e in history:
        if e['attempt_id']!=aid:continue
        k=e['kind'];d=e['data']
        if k=='spawn_intent':s['spawn_intent']=True
        elif k=='spawn_failed':s['creation']='failed'
        elif k=='process_started':s['creation']='obtained'
        elif k=='process_exited':s['exit_seen']=True;s['returncode']=d['returncode']
        elif k=='received':s['stdout_closed']=True
        elif k=='write_intent':s['writes'][d['write_id']]={'status':'pending','bytes':d['raw_bytes']}
        elif k in {'write_progress','write_failed'}:
            s['writes'][d['write_id']]['status']=k
            if k=='write_progress':s['confirmed_offset']+=d['accepted_bytes']
            else:s['write_channel_failed']=True
        elif k=='cleanup_intent':s['cleanup_methods'].append(d['method'])
        elif k=='cleanup_result':s['cleanup_result']=d
        elif k in {'decision','horizon','attempt_finalized'}:s['finalized' if k=='attempt_finalized' else k]=True
    return s

def transitions(e,h):
    k=e['kind'];d=e['data'];aid=e['attempt_id']
    if k=='config':return
    s=state(h,aid)
    if s['finalized']:reject('event_after_local_finalization','No later event for this attempt belongs to this profile')
    if k=='spawn_intent' and s['spawn_intent']:reject('duplicate_spawn_intent','Only one creation intention per attempt')
    if k in {'spawn_failed','process_started'}:
        if not s['spawn_intent']:reject('creation_without_intent','Creation outcome requires intention')
        if s['creation'] is not None:reject('creation_outcome_already_recorded','Creation failure/success are exclusive and single')
    if k in {'request_written','write_intent'}:
        if s['creation']!='obtained':reject('write_without_process','Writing requires a process handle record')
        if s['exit_seen'] or s['cleanup_methods'] or s['write_channel_failed']:reject('new_write_after_channel_shutdown','No new write after exit, cleanup or failure in this profile')
        if any(w['status']=='pending' for w in s['writes'].values()):reject('new_write_with_pending_effect','Resolve recorded write intention before another')
        if k=='write_intent':
            if not isinstance(d.get('write_id'),str) or not d['write_id']:reject('write_id_type','Nonempty write identity required')
            if type(d.get('offset')) is not int or d['offset']!=s['confirmed_offset']:reject('write_offset','Offset must match confirmed call progress')
    if k=='process_exited':
        if s['exit_seen']:reject('duplicate_process_exit','Exit may be observed once in this profile')
        if type(d.get('returncode')) is not int:reject('returncode_type','Return code must be an integer')
        if s['cleanup_result'] is not None and d['returncode']!=s['cleanup_result']['returncode']:reject('inconsistent_cleanup_exit','Return codes disagree')
    if k=='stdout_chunk' and s['stdout_closed']:reject('stdout_after_completion','No stdout chunk after the recorded stdout completion')
    if k=='cleanup_intent':
        method=d.get('method')
        if method not in {'terminate','kill'}:reject('cleanup_method','Unsupported cleanup method')
        if s['exit_seen'] or s['cleanup_result'] is not None:reject('cleanup_after_terminal_result','No cleanup request after observed exit/result')
        if method in s['cleanup_methods']:reject('duplicate_cleanup_method','Cleanup method already recorded')
        if method=='kill' and 'terminate' not in s['cleanup_methods']:reject('kill_without_terminate','This profile requires terminate before kill')
    if k=='cleanup_result':
        if s['cleanup_result'] is not None:reject('duplicate_cleanup_result','Cleanup result is single')
        if type(d.get('returncode')) is not int or d.get('owned_process_reaped') is not True:reject('cleanup_result_schema','This profile records a confirmed owned-process wait result')
        if s['exit_seen'] and s['returncode']!=d['returncode']:reject('inconsistent_cleanup_exit','Return codes disagree')
    if k=='attempt_finalized':
        if not (s['decision'] and s['horizon']):reject('finalization_without_time_cuts','Local finalization requires recorded decision and horizon')
        if s['creation'] not in {'failed','obtained'}:reject('finalization_without_creation_outcome','Creation outcome is unknown')
        if any(w['status']=='pending' for w in s['writes'].values()):reject('finalization_with_pending_write','Write effect remains unknown')
        if s['creation']=='obtained':
            if not s['exit_seen'] or not s['stdout_closed']:reject('finalization_before_process_observation_complete','Need recorded process exit and stdout completion')
            if s['cleanup_methods'] and s['cleanup_result'] is None:reject('finalization_before_cleanup_result','Cleanup outcome is missing')

def validate_event(event,history):
    try:
        shape(event);transitions(event,history);validate_lifecycle(event,history)
    except ValidationError:raise
    except (ValueError,KeyError,TypeError,AttributeError,IndexError,OverflowError) as error:
        raise ValidationError('inherited_schema_rejection',type(error).__name__+': '+str(error)) from error
    return True

def inspect_bytes(raw):
    if not isinstance(raw,bytes):raise TypeError('inspect_bytes requires bytes')
    h=[];offset=0;failure=None
    for line_number,line in enumerate(raw.splitlines(keepends=True),1):
        try:
            if not line.endswith(b'\n'):reject('truncated_line','Incomplete JSONL line')
            def reject_constant(value):reject('nonfinite_json','Nonfinite JSON constant '+value)
            e=json.loads(line,parse_constant=reject_constant);validate_event(e,h)
        except (ValidationError,json.JSONDecodeError,UnicodeError) as error:
            failure={'code':getattr(error,'code','json_parse_error'),'message':str(error),'line_number':line_number,'byte_offset':offset};break
        h.append(e);offset+=len(line)
    tail=raw[offset:];closed=[e['attempt_id'] for e in h if e['kind']=='attempt_finalized'];started=[e['attempt_id'] for e in h if e['kind']=='started']
    return {'profile':PROFILE,'accepted':failure is None and bool(h),'verified_events':len(h),'verified_prefix_bytes':offset,'tail_bytes':len(tail),'source_sha256':hashlib.sha256(raw).hexdigest(),'tail_sha256':hashlib.sha256(tail).hexdigest(),'failure':failure if h or failure else {'code':'empty_stream','message':'No configuration/event recorded','line_number':1,'byte_offset':0},'locally_finalized_attempts':closed,'started_not_finalized':[a for a in started if a not in closed],'global_campaign_completion':'not_established_by_this_profile','authenticated':False,'physical_current_state':None,'effect_authorized_or_executed':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--output-dir',type=Path,required=True);a=p.parse_args();raw=a.source.read_bytes();r=inspect_bytes(raw);a.output_dir.mkdir(exist_ok=False)
    (a.output_dir/'JULGAMENTO.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');(a.output_dir/'PREFIXO_VERIFICADO.jsonl').write_bytes(raw[:r['verified_prefix_bytes']]);(a.output_dir/'TAIL_PRESERVADO.bin').write_bytes(raw[r['verified_prefix_bytes']:]);print(json.dumps(r,ensure_ascii=False,indent=2))
