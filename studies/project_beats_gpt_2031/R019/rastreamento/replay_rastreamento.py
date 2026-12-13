"""Finite synthetic behavioral replay; preserves complete inputs and outputs."""
from __future__ import annotations
import copy
import json
from pathlib import Path
from contrato_rastreamento_v1 import TrackletContract, BOX_KEYS

SCOPE = dict(session_id='synthetic-session-1', provider='synthetic-provider',
             source_epoch='boot-1', camera_id='camera-front', stream_epoch='stream-1',
             model_version='synthetic-detector-1', clock_map='declared-map-1',
             image_geometry_id='normalized-front-crop-v1')
T = 10_000_000_000


def make_event(seq=1, now_ns=T, track_id='target-7', association='continuous'):
    e = dict(scope=copy.deepcopy(SCOPE), event_seq=seq, capture_seq=seq,
             capture_id=f'capture-{seq}', frame_id=f'frame-{seq}', track_id=track_id,
             target_class='person', association=association, confidence=0.999,
             continuity_evidence=True, capture_atomicity_evidence=True,
             clock_mapping_evidence=True, evidence_ref=f'synthetic-evidence-{seq}', components={})
    for key, value in zip(BOX_KEYS, (0.5, 0.5, 0.2, 0.3)):
        e['components'][key] = dict(
            component_id=SCOPE['camera_id']+':'+SCOPE['stream_epoch']+':bbox.'+key,
            epoch=SCOPE['source_epoch'], module_version=SCOPE['model_version'],
            frame='image_normalized', unit='1', target='bbox.'+key,
            clock_map=SCOPE['clock_map'], valid=True, envelope_verified=True,
            processing='filtered', processing_evidence=True,
            freshness_evidence='acquisition_counter', held_last_value=False,
            acquired_ns=now_ns-10_000_000, uncertainty_ns=1_000_000,
            acquisition_seq=seq, value=value, error_bound=0.001,
            derivative_bound=0.05, bounds_qualified=True,
            capture_id=e['capture_id'], frame_id=e['frame_id'])
    return e


class Scenario:
    def __init__(self, name):
        self.name=name; self.contract=TrackletContract(SCOPE)
        self.steps=[]; self.assertions=[]; self.last=None
    def call(self, method, *args):
        out=getattr(self.contract, method)(*args)
        self.steps.append(dict(method=method, inputs=copy.deepcopy(args), output=copy.deepcopy(out)))
        self.last=out
        self.expect(out, actuator_authority=False, identity_verified=False,
                    selection_request_authenticated=False,
                    physical_actuation_state='not_observed_by_this_contract')
        return out
    def expect(self, out, **fields):
        for k,v in fields.items():
            ok=out.get(k)==v
            self.assertions.append(dict(field=k, expected=v, actual=out.get(k), passed=ok))
            if not ok: raise AssertionError(f'{self.name}: {k}: {out.get(k)!r} != {v!r}')
    def selected(self):
        a=self.call('observe', make_event(), T)
        self.expect(a,state='SELECTION_PENDING',continuity_claim='none')
        b=self.call('confirm_candidate', a['candidate_token'], 'synthetic-choice-1', T)
        self.expect(b,state='TRACKING_CONDITIONALLY',selection_generation=1)
        return b
    def record(self):
        return dict(name=self.name, passed=True, steps=self.steps, assertions=self.assertions)


def run():
    records=[]
    def save(s): records.append(s.record())

    s=Scenario('explicit selection and unchanged bbox with fresh capture')
    first=s.selected(); out=s.call('observe',make_event(2,T+20_000_000),T+20_000_000)
    s.expect(out,state='TRACKING_CONDITIONALLY',selection_generation=1)
    assert out['selected']['tracklet_id']==first['selected']['tracklet_id']; save(s)

    s=Scenario('loss then same provider index requires a new tracklet')
    old=s.selected(); loss=make_event(2,T+20_000_000,association='lost')
    s.expect(s.call('observe',loss,T+20_000_000),state='SUSPENDED',continuity_claim='none')
    c=s.call('observe',make_event(3,T+40_000_000),T+40_000_000)
    s.expect(c,state='REASSOCIATION_PENDING',continuity_claim='none')
    n=s.call('confirm_candidate',c['candidate_token'],'synthetic-choice-2',T+40_000_000)
    s.expect(n,state='TRACKING_CONDITIONALLY',selection_generation=2)
    assert n['selected']['tracklet_id']!=old['selected']['tracklet_id']; save(s)

    for association in ('occluded','ambiguous'):
        s=Scenario(association+' invalidates continuity')
        s.selected(); e=make_event(2,T+20_000_000,association=association)
        s.expect(s.call('observe',e,T+20_000_000),state='SUSPENDED',continuity_claim='none'); save(s)

    s=Scenario('different index never inherits the prior selection')
    s.selected(); e=make_event(2,T+20_000_000,track_id='target-8')
    s.expect(s.call('observe',e,T+20_000_000),state='REASSOCIATION_PENDING',continuity_claim='none'); save(s)

    s=Scenario('fresh candidate replaces the exact confirmation token')
    a=s.call('observe',make_event(),T)
    b=s.call('observe',make_event(2,T+20_000_000),T+20_000_000)
    s.expect(s.call('confirm_candidate',a['candidate_token'],'old-click',T+20_000_000),
             state='SELECTION_PENDING',reason='candidate_token_not_current')
    s.expect(s.call('confirm_candidate',b['candidate_token'],'new-click',T+20_000_000),state='TRACKING_CONDITIONALLY'); save(s)

    s=Scenario('cancelled candidate and replayed confirmation')
    a=s.call('observe',make_event(),T); s.call('cancel',T)
    s.expect(s.call('confirm_candidate',a['candidate_token'],'old-click',T),state='UNSELECTED',reason='candidate_token_not_current')
    b=s.call('observe',make_event(2,T+10_000_000),T+10_000_000)
    c=s.call('confirm_candidate',b['candidate_token'],'new-click',T+10_000_000)
    gen=c['selection_generation']
    s.expect(s.call('confirm_candidate',b['candidate_token'],'replay',T+10_000_000),
             selection_generation=gen,reason='candidate_token_not_current'); save(s)

    s=Scenario('duplicate callback never extends acquisition deadline')
    first=s.selected(); deadline=first['valid_until_ns']
    s.expect(s.call('observe',make_event(),T+50_000_000),valid_until_ns=deadline,
             reason='duplicate_or_out_of_order_event_ignored')
    s.expect(s.call('snapshot',deadline),state='TRACKING_CONDITIONALLY')
    s.expect(s.call('snapshot',deadline+1),state='SUSPENDED',continuity_claim='none'); save(s)

    s=Scenario('old callback arriving after expiration cannot revive a track')
    first=s.selected()
    s.expect(s.call('observe',make_event(),first['valid_until_ns']+1),state='SUSPENDED',continuity_claim='none'); save(s)

    s=Scenario('out-of-order callback preserves only the newer finite lease')
    s.selected(); current=s.call('observe',make_event(3,T+30_000_000),T+30_000_000)
    out=s.call('observe',make_event(2,T+10_000_000),T+40_000_000)
    s.expect(out,valid_until_ns=current['valid_until_ns'],observation_ref=current['observation_ref'],
             reason='duplicate_or_out_of_order_event_ignored'); save(s)

    s=Scenario('delayed click after lease expiration')
    a=s.call('observe',make_event(),T)
    s.expect(s.call('confirm_candidate',a['candidate_token'],'late-click',a['valid_until_ns']+1),
             continuity_claim='none',reason='observation_expired'); save(s)

    mutations=[
        ('camera switched',lambda e:e['scope'].__setitem__('camera_id','rear'),'scope_mismatch_requires_new_session'),
        ('provider reboot',lambda e:e['scope'].__setitem__('source_epoch','boot-2'),'scope_mismatch_requires_new_session'),
        ('model changed',lambda e:e['scope'].__setitem__('model_version','v2'),'scope_mismatch_requires_new_session'),
        ('stream changed',lambda e:e['scope'].__setitem__('stream_epoch','stream-2'),'scope_mismatch_requires_new_session'),
        ('image crop changed',lambda e:e['scope'].__setitem__('image_geometry_id','crop-v2'),'scope_mismatch_requires_new_session'),
        ('no clock mapping evidence',lambda e:e.__setitem__('clock_mapping_evidence',False),'clock_mapping_unproven'),
        ('no atomic capture evidence',lambda e:e.__setitem__('capture_atomicity_evidence',False),'atomic_capture_unproven'),
        ('mixed frame ids',lambda e:e['components']['cy'].__setitem__('frame_id','other'),'mixed_capture_cy'),
        ('mixed acquisition times',lambda e:e['components']['cy'].__setitem__('acquired_ns',e['components']['cy']['acquired_ns']-1),'bbox_temporal_incoherence'),
        ('wrong component identity',lambda e:e['components']['cy'].__setitem__('component_id',e['components']['cx']['component_id']),'component_cy:mismatch_component_id'),
        ('arrival cannot establish acquisition',lambda e:e['components']['cx'].__setitem__('freshness_evidence','packet_timestamp'),'component_cx:packet_freshness_is_not_acquisition'),
        ('unknown held-value semantics',lambda e:e['components']['cx'].pop('held_last_value'),'component_cx:held_value_or_unknown_hold_semantics'),
        ('unqualified error bound',lambda e:e['components']['cx'].__setitem__('bounds_qualified',False),'component_cx:unqualified_bound'),
        ('boolean acquisition counter',lambda e:e['components']['cx'].__setitem__('acquisition_seq',True),'mixed_capture_sequence_cx'),
        ('empty bbox height',lambda e:e['components']['height'].__setitem__('value',0),'bbox_range'),
        ('NaN coordinate',lambda e:e['components']['cx'].__setitem__('value',float('nan')),'component_cx:nonfinite_or_missing_value'),
        ('isRunning alone',lambda e:(e.__setitem__('isRunning',True),e.pop('components')),'bbox_components_missing'),
        ('unknown association',lambda e:e.__setitem__('association',None),'association_state_unknown'),
        ('boolean event counter',lambda e:e.__setitem__('event_seq',True),'invalid_event_sequence'),
    ]
    for name,mutation,reason in mutations:
        s=Scenario(name); s.selected(); e=make_event(2,T+20_000_000); mutation(e)
        s.expect(s.call('observe',e,T+20_000_000),state='SUSPENDED',continuity_claim='none',reason=reason); save(s)

    for name,change in [
        ('high confidence without continuity evidence',lambda e:e.__setitem__('continuity_evidence',False)),
        ('changed class under same index',lambda e:e.__setitem__('target_class','vehicle')),
        ('provider candidate is not continuation',lambda e:e.__setitem__('association','candidate')),
    ]:
        s=Scenario(name); s.selected(); e=make_event(2,T+20_000_000); change(e)
        s.expect(s.call('observe',e,T+20_000_000),state='REASSOCIATION_PENDING',continuity_claim='none'); save(s)

    s=Scenario('fresh callback with an old acquisition')
    s.selected(); e=make_event(2,T+20_000_000)
    for c in e['components'].values(): c['acquired_ns']=T-500_000_000
    s.expect(s.call('observe',e,T+20_000_000),state='SUSPENDED',reason='component_cx:component_age_limit'); save(s)

    s=Scenario('repeated capture with a new event counter')
    s.selected(); e=make_event(2,T+20_000_000); e['capture_seq']=1
    s.expect(s.call('observe',e,T+20_000_000),state='SUSPENDED',reason='capture_sequence_not_advanced'); save(s)

    for name,now,reason in [('clock rollback',T-1,'decision_clock_rollback'),
                          ('boolean clock',True,'invalid_decision_time'),
                          ('extreme clock integer',10**400,'invalid_decision_time')]:
        s=Scenario(name); s.selected()
        s.expect(s.call('snapshot',now),state='SUSPENDED',continuity_claim='none',reason=reason); save(s)

    s=Scenario('input and output copies do not mutate stored candidate')
    e=make_event(); out=s.call('observe',e,T); token=out['candidate_token']
    e['components']['cx']['value']=0.9; out['candidate_token']='modified'
    selected=s.call('confirm_candidate',token,'choice-original-snapshot',T)
    selected['selected']['track_id']='modified'
    check=s.call('snapshot',T)
    s.expect(check,state='TRACKING_CONDITIONALLY'); assert check['selected']['track_id']=='target-7'; save(s)

    s=Scenario('missing explicit decision reference')
    a=s.call('observe',make_event(),T)
    s.expect(s.call('confirm_candidate',a['candidate_token'],' ',T),state='SELECTION_PENDING',reason='explicit_decision_reference_required'); save(s)

    s=Scenario('nonmapping event cannot confer continuity')
    s.selected(); s.expect(s.call('observe',None,T),state='SUSPENDED',reason='invalid_event'); save(s)

    s=Scenario('conflicting duplicate sequence quarantines prior continuity')
    s.selected(); e=make_event(association='lost')
    s.expect(s.call('observe',e,T+1),state='SUSPENDED',continuity_claim='none',reason='conflicting_payload_for_event_sequence'); save(s)

    s=Scenario('invalid UTF-8 identifier is rejected without retaining continuity')
    s.selected(); e=make_event(2,T+20_000_000); e['track_id']='\ud800'
    s.expect(s.call('observe',e,T+20_000_000),state='SUSPENDED',reason='missing_track_id'); save(s)

    s=Scenario('a token from a replaced local instance cannot confirm')
    a=s.call('observe',make_event(),T)
    s.contract=TrackletContract(SCOPE)
    b=s.call('observe',make_event(),T)
    assert a['candidate_token']!=b['candidate_token']
    s.expect(s.call('confirm_candidate',a['candidate_token'],'old-instance-click',T),
             state='SELECTION_PENDING',reason='candidate_token_not_current'); save(s)

    s=Scenario('negative control: hidden identity switch is unobservable')
    s.selected(); out=s.call('observe',make_event(2,T+20_000_000),T+20_000_000)
    s.expect(out,continuity_claim='conditional_tracklet',identity_verified=False)
    rec=s.record(); rec['independent_oracle']={'before':'object-A','after':'object-B',
        'oracle_provided_to_contract':False,'identity_switch_detected':False,
        'limitation_demonstrated':True}
    records.append(rec)
    return dict(schema='GPT2031-R019/tracklet-replay/v1',synthetic_only=True,
                physical_validation=False,actuator_authority=False,
                passed=len(records),total=len(records),scenarios=records)


def json_safe(value):
    if isinstance(value,str):
        try: value.encode('utf-8')
        except UnicodeError: return {'invalid_unicode_codepoints':[ord(c) for c in value]}
        return value
    if isinstance(value,float) and value!=value: return {'nonfinite_float':'NaN'}
    if isinstance(value,dict): return {k:json_safe(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)): return [json_safe(v) for v in value]
    return value


if __name__=='__main__':
    results=run()
    path=Path(__file__).with_name('RESULTADOS_RASTREAMENTO.json')
    path.write_text(json.dumps(json_safe(results),ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in results.items() if k!='scenarios'},ensure_ascii=False))
