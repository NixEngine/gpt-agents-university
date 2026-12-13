"""Independent directed R019 probes. Local state machine only; no device IO."""
from __future__ import annotations
import copy, hashlib, inspect, json, sys, threading, traceback
from pathlib import Path
import contrato_rastreamento_v1 as module

BASE = Path(__file__).resolve().parent
N = 1_000_000_000
SCOPE = {
    'session_id':'review-session', 'provider':'fixture-provider',
    'source_epoch':'source-epoch-1', 'camera_id':'camera-A',
    'stream_epoch':'stream-epoch-1', 'model_version':'fixture-v1',
    'clock_map':'clock-map-qualified-1','image_geometry_id':'image-v1',
}
def frame(seq=1, acquired=N, target='person', track='17', association='candidate'):
    capture='capture-'+str(seq)
    fr='frame-'+str(seq)
    values={'cx':0.5,'cy':0.5,'width':0.2,'height':0.3}
    c={}
    for key,value in values.items():
        c[key]={
            'component_id':'camera-A:stream-epoch-1:bbox.'+key,
            'epoch':'source-epoch-1','module_version':'fixture-v1',
            'frame':'image_normalized','unit':'1','target':'bbox.'+key,
            'clock_map':'clock-map-qualified-1','image_geometry_id':'image-v1','valid':True,
            'envelope_verified':True,'processing':'model','processing_evidence':True,
            'freshness_evidence':'acquisition_counter','held_last_value':False,
            'acquisition_seq':seq,'acquired_ns':acquired,'uncertainty_ns':1,
            'value':value,'error_bound':0.01,'derivative_bound':0.0,
            'bounds_qualified':True,'capture_id':capture,'frame_id':fr,
        }
    return dict(scope=copy.deepcopy(SCOPE),event_seq=seq,capture_seq=seq,
                track_id=track,target_class=target,capture_id=capture,frame_id=fr,
                capture_atomicity_evidence=True,clock_mapping_evidence=True,
                evidence_ref='fixture-evidence-'+str(seq),confidence=1.0,
                association=association,continuity_evidence=True,components=c)

def contract():
    return module.TrackletContract(copy.deepcopy(SCOPE),100)
def selected():
    m=contract()
    p=m.observe(frame(),N)
    a=m.confirm_candidate(p['candidate_token'],'explicit-local-decision',N)
    assert a['state']=='TRACKING_CONDITIONALLY',a
    return m,p,a

