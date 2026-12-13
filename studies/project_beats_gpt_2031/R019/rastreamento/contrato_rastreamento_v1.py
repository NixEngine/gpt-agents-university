"""GPT.2031 R019: local, conditional tracklet continuity; no actuator IO.

This state machine does not identify people, stop aircraft, authenticate an
operator, or verify physical declarations. A token binds a candidate snapshot;
its SHA256 is not an authentication mechanism. Provider state is not authority.
Call snapshot(now_ns) before consuming a claim and honor valid_until_ns.
"""
from __future__ import annotations

import copy
import hashlib
import json
import secrets
import threading
from collections import OrderedDict
from collections.abc import Mapping
from functools import wraps

from contrato_observacao_r018 import qualify_component, finite_number

MAX_NS = (1 << 63) - 1
SCOPE_KEYS = ('session_id', 'provider', 'source_epoch', 'camera_id',
              'stream_epoch', 'model_version', 'clock_map', 'image_geometry_id')
BOX_KEYS = ('cx', 'cy', 'width', 'height')


def identifier(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 256:
        return False
    try:
        value.encode('utf-8')
    except UnicodeError:
        return False
    return True


def bounded_int(value):
    return type(value) is int and 0 <= value <= MAX_NS


def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True,
                     separators=(',', ':'), allow_nan=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def synchronized(method):
    @wraps(method)
    def invoke(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)
    return invoke


def event_fingerprint(event):
    """Fingerprint relevant data, not callback arrival or arbitrary extras.

    Nonfinite inputs are fingerprinted only to detect a conflicting sequence;
    they still fail component validation. This fingerprint authenticates nothing.
    """
    keys = ('scope', 'event_seq', 'capture_seq', 'capture_id', 'frame_id',
            'track_id', 'target_class', 'association', 'confidence',
            'continuity_evidence', 'capture_atomicity_evidence',
            'clock_mapping_evidence', 'evidence_ref', 'components')
    try:
        raw = json.dumps({k: event.get(k) for k in keys}, sort_keys=True,
                         ensure_ascii=True, separators=(',', ':'), allow_nan=True)
        return hashlib.sha256(raw.encode('ascii')).hexdigest()
    except (TypeError, ValueError, RecursionError, OverflowError):
        return None


class TrackletContract:
    """One provider/camera/stream scope and one explicit selected tracklet.

    A changed scope requires a new instance/session. Observation times have
    already been mapped to the decision clock; their uncertainty and mapping
    evidence are externally qualified inputs, not inferred from equal names.
    Four bbox components must be declared to originate in one atomic capture.
    """

    def __init__(self, scope, max_age_ns=200_000_000):
        if not isinstance(scope, Mapping) or set(scope) != set(SCOPE_KEYS):
            raise ValueError('scope_keys')
        if any(not identifier(scope[k]) for k in SCOPE_KEYS):
            raise ValueError('scope_identifiers')
        if not bounded_int(max_age_ns) or max_age_ns == 0:
            raise ValueError('max_age_ns')
        self.scope = dict(scope)
        self._lock = threading.RLock()
        self.local_instance_id = secrets.token_hex(16)
        self._event_fingerprints = OrderedDict()
        self.max_age_ns = max_age_ns
        self.state = 'UNSELECTED'
        self.selection_generation = 0
        self.candidate_serial = 0
        self.selected = None
        self.pending = None
        self.latest = None
        self.valid_until_ns = None
        self.last_now_ns = None
        self.last_event_seq = None
        self.last_capture_seq = None

    def _suspend(self):
        self.state = 'SUSPENDED' if self.selected else 'UNSELECTED'
        self.pending = self.latest = None
        self.valid_until_ns = None

    def _advance(self, now_ns):
        if not bounded_int(now_ns):
            self._suspend()
            return 'invalid_decision_time'
        if self.last_now_ns is not None and now_ns < self.last_now_ns:
            self._suspend()
            return 'decision_clock_rollback'
        self.last_now_ns = now_ns
        if self.valid_until_ns is not None and now_ns > self.valid_until_ns:
            self._suspend()
            return 'observation_expired'
        return None

    def _output(self, reason):
        active = self.state == 'TRACKING_CONDITIONALLY'
        return copy.deepcopy({
            'state': self.state, 'reason': reason,
            'continuity_claim': 'conditional_tracklet' if active else 'none',
            'selection_generation': self.selection_generation,
            'local_instance_id': self.local_instance_id,
            'selected': self.selected,
            'candidate_token': self.pending['token'] if self.pending else None,
            'candidate_ref': self.pending['frame']['ref'] if self.pending else None,
            'observation_ref': self.latest['ref'] if active and self.latest else None,
            'valid_until_ns': self.valid_until_ns,
            'checked_at_ns': self.last_now_ns,
            'identity_verified': False,
            'selection_request_authenticated': False,
            'actuator_authority': False,
            'physical_actuation_state': 'not_observed_by_this_contract',
        })

    @synchronized
    def snapshot(self, now_ns):
        issue = self._advance(now_ns)
        return self._output(issue or 'current_local_state')

    @synchronized
    def cancel(self, now_ns):
        issue = self._advance(now_ns)
        self.selected = None
        self.selection_generation += 1
        self._suspend()
        return self._output(issue or 'selection_cancelled_locally')

    def _validate_frame(self, event, now_ns):
        for name in ('track_id', 'target_class', 'capture_id', 'frame_id'):
            if not identifier(event.get(name)):
                return None, 'missing_' + name
        seq = event.get('capture_seq')
        if not bounded_int(seq):
            return None, 'invalid_capture_sequence'
        if self.last_capture_seq is not None and seq <= self.last_capture_seq:
            return None, 'capture_sequence_not_advanced'
        if event.get('capture_atomicity_evidence') is not True:
            return None, 'atomic_capture_unproven'
        if event.get('clock_mapping_evidence') is not True:
            return None, 'clock_mapping_unproven'
        if not identifier(event.get('evidence_ref')):
            return None, 'missing_evidence_reference'
        confidence = event.get('confidence')
        if confidence is not None and (not finite_number(confidence) or not 0 <= confidence <= 1):
            return None, 'invalid_confidence'
        components = event.get('components')
        if not isinstance(components, Mapping) or set(components) != set(BOX_KEYS):
            return None, 'bbox_components_missing'
        times, values, qualified = [], {}, {}
        for key in BOX_KEYS:
            part = components[key]
            if not isinstance(part, Mapping):
                return None, 'invalid_component_' + key
            if part.get('capture_id') != event['capture_id'] or part.get('frame_id') != event['frame_id']:
                return None, 'mixed_capture_' + key
            if not bounded_int(part.get('acquisition_seq')) or part.get('acquisition_seq') != seq:
                return None, 'mixed_capture_sequence_' + key
            expected = {
                'component_id': self.scope['camera_id'] + ':' + self.scope['stream_epoch'] + ':bbox.' + key,
                'epoch': self.scope['source_epoch'], 'module_version': self.scope['model_version'],
                'frame': 'image_normalized', 'unit': '1', 'target': 'bbox.' + key,
                'clock_map': self.scope['clock_map'], 'max_age_ns': self.max_age_ns,
            }
            item = dict(part)
            item['previous_acquisition_seq'] = self.last_capture_seq
            q = qualify_component(item, expected, now_ns)
            if q['status'] != 'qualified_conditionally':
                return None, 'component_' + key + ':' + q['reason']
            if not bounded_int(item['acquired_ns']) or not bounded_int(item['uncertainty_ns']):
                return None, 'component_clock_range'
            times.append((item['acquired_ns'], item['uncertainty_ns']))
            values[key] = q['value']
            qualified[key] = q
        if len(set(times)) != 1:
            return None, 'bbox_temporal_incoherence'
        cx, cy, width, height = (values[k] for k in BOX_KEYS)
        if not (0 <= cx <= 1 and 0 <= cy <= 1 and 0 < width <= 1 and 0 < height <= 1):
            return None, 'bbox_range'
        if cx - width / 2 < 0 or cx + width / 2 > 1 or cy - height / 2 < 0 or cy + height / 2 > 1:
            return None, 'bbox_outside_image'
        acquired, uncertainty = times[0]
        deadline = acquired - uncertainty + self.max_age_ns
        if not bounded_int(deadline) or deadline < now_ns:
            return None, 'bbox_deadline_invalid'
        frame = {
            'scope': self.scope, 'track_id': event['track_id'], 'target_class': event['target_class'],
            'capture_id': event['capture_id'], 'frame_id': event['frame_id'], 'capture_seq': seq,
            'event_seq': event['event_seq'], 'acquired_ns': acquired, 'uncertainty_ns': uncertainty,
            'valid_until_ns': deadline, 'values': values, 'qualified': qualified,
            'evidence_ref': event['evidence_ref'],
            'association': event['association'],
            'continuity_evidence': event.get('continuity_evidence') is True,
        }
        frame['ref'] = digest(frame)
        return frame, None

    @synchronized
    def observe(self, event, now_ns):
        issue = self._advance(now_ns)
        if issue in ('invalid_decision_time', 'decision_clock_rollback'):
            return self._output(issue)
        if not isinstance(event, Mapping):
            self._suspend()
            return self._output('invalid_event')
        if event.get('scope') != self.scope:
            self._suspend()
            return self._output('scope_mismatch_requires_new_session')
        seq = event.get('event_seq')
        if not bounded_int(seq):
            self._suspend()
            return self._output('invalid_event_sequence')
        fingerprint = event_fingerprint(event)
        if fingerprint is None:
            self._suspend()
            return self._output('event_not_serializable')
        if self.last_event_seq is not None and seq <= self.last_event_seq:
            previous = self._event_fingerprints.get(seq)
            if previous is not None and fingerprint != previous:
                self._suspend()
                return self._output('conflicting_payload_for_event_sequence')
            # A delayed callback is ignored; it never renews the old lease.
            return self._output('duplicate_or_out_of_order_event_ignored')
        self.last_event_seq = seq
        self._event_fingerprints[seq] = fingerprint
        if len(self._event_fingerprints) > 128:
            self._event_fingerprints.popitem(last=False)
        association = event.get('association')
        if association in ('lost', 'occluded', 'ambiguous'):
            self._suspend()
            return self._output('provider_' + association)
        if association not in ('candidate', 'continuous'):
            self._suspend()
            return self._output('association_state_unknown')
        frame, error = self._validate_frame(event, now_ns)
        if error:
            self._suspend()
            return self._output(error)
        self.last_capture_seq = frame['capture_seq']
        can_continue = (
            self.state == 'TRACKING_CONDITIONALLY' and self.selected is not None
            and frame['track_id'] == self.selected['track_id']
            and frame['target_class'] == self.selected['target_class']
            and association == 'continuous' and frame['continuity_evidence']
        )
        self.latest = frame
        self.valid_until_ns = frame['valid_until_ns']
        if can_continue:
            self.pending = None
            return self._output('same_tracklet_conditionally_continues')
        self.candidate_serial += 1
        token = digest({'scope': self.scope, 'local_instance_id': self.local_instance_id,
                        'generation': self.selection_generation,
                        'serial': self.candidate_serial, 'candidate_ref': frame['ref']})
        self.pending = {'token': token, 'frame': frame}
        self.state = 'REASSOCIATION_PENDING' if self.selected else 'SELECTION_PENDING'
        return self._output('explicit_new_selection_required')

    @synchronized
    def confirm_candidate(self, token, decision_ref, now_ns):
        issue = self._advance(now_ns)
        if issue:
            return self._output(issue)
        if self.pending is None or not identifier(token) or token != self.pending['token']:
            return self._output('candidate_token_not_current')
        if not identifier(decision_ref):
            return self._output('explicit_decision_reference_required')
        frame = self.pending['frame']
        self.selection_generation += 1
        self.selected = {
            'track_id': frame['track_id'], 'target_class': frame['target_class'],
            'generation': self.selection_generation, 'decision_ref': decision_ref,
            'initial_observation_ref': frame['ref'],
            'tracklet_id': digest({'scope': self.scope, 'local_instance_id': self.local_instance_id,
                                  'generation': self.selection_generation,
                                  'initial_observation_ref': frame['ref']}),
        }
        self.latest = frame
        self.pending = None
        self.state = 'TRACKING_CONDITIONALLY'
        return self._output('new_tracklet_explicitly_selected')
