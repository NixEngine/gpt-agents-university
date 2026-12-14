"""Exact finite acquisition model. All probabilities/costs are declared.

Expected total loss is a NEW objective, not an extension called through the
R028 API. Signal and arrival are conditionally independent given theta.
"""
from dataclasses import dataclass, asdict
from fractions import Fraction as F
from itertools import product
import hashlib
import json


class ContractError(ValueError):
    pass


def rational(x,name):
    if type(x) not in (int,F):raise ContractError(name+': exact int/Fraction required')
    return F(x)


def probability(x,name):
    x=rational(x,name)
    if not 0<=x<=1:raise ContractError(name+': outside [0,1]')
    return x


def wire(x):
    if isinstance(x,F):return str(x)
    if hasattr(x,'__dataclass_fields__'):return wire(asdict(x))
    if isinstance(x,dict):return {k:wire(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [wire(v) for v in x]
    return x


def canonical(x):
    return json.dumps(wire(x),sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)


def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    p_theta_high: F
    signal_accuracy: F
    on_time_theta_low: F
    on_time_theta_high: F
    acquisition_cost: F
    request_tick: int = 0
    deadline_tick: int = 100
    on_time_tick: int = 90
    late_tick: int = 110
    reference_clock: str = 'synthetic-reference'
    reference_epoch: str = 'epoch-0'
    tick_unit: str = 'declared-tick'

    def __post_init__(self):
        for n in ('scenario_id','reference_clock','reference_epoch','tick_unit'):
            if type(getattr(self,n)) is not str or not getattr(self,n).strip():
                raise ContractError(n+': nonempty exact string required')
        for n in ('p_theta_high','signal_accuracy','on_time_theta_low','on_time_theta_high'):
            object.__setattr__(self,n,probability(getattr(self,n),n))
        object.__setattr__(self,'acquisition_cost',rational(self.acquisition_cost,'cost'))
        if self.acquisition_cost<0:raise ContractError('negative acquisition cost')
        for n in ('request_tick','deadline_tick','on_time_tick','late_tick'):
            if type(getattr(self,n)) is not int:raise ContractError(n+': exact integer required')
        if not self.request_tick<=self.on_time_tick<=self.deadline_tick<self.late_tick:
            raise ContractError('require request <= on-time arrival <= deadline < late arrival')


@dataclass(frozen=True)
class Policy:
    policy_id: str
    purchase: bool
    action_H: str
    action_L: str
    action_timeout: str
    tie_rank: int

    def __post_init__(self):
        if type(self.policy_id) is not str or not self.policy_id:raise ContractError('policy ID')
        if type(self.purchase) is not bool:raise ContractError('exact purchase bool required')
        if any(a not in ('A','M') or type(a) is not str for a in
               (self.action_H,self.action_L,self.action_timeout)):raise ContractError('action must be A/M')
        if type(self.tie_rank) is not int:raise ContractError('integer tie rank required')
        if not self.purchase and len({self.action_H,self.action_L,self.action_timeout})!=1:
            raise ContractError('no-purchase policy must be fixed across unavailable histories')

    def at(self,history):
        if history=='not_requested':
            if self.purchase:raise ContractError('purchased policy needs observed history')
            return self.action_timeout
        if not self.purchase:raise ContractError('unbought sensor cannot supply a signal/timeout')
        try:return {'H':self.action_H,'L':self.action_L,'timeout':self.action_timeout}[history]
        except (KeyError,TypeError) as e:raise ContractError('unknown history') from e


def all_policies():
    policies=[Policy('no_buy_A',False,'A','A','A',0),Policy('no_buy_M',False,'M','M','M',1)]
    for mask in range(8):
        actions=tuple('M' if mask&(1<<i) else 'A' for i in range(3))
        policies.append(Policy('buy_'+str(mask),True,*actions,2+mask))
    return tuple(policies)


POLICIES=all_policies()
TIE_BREAK='minimum expected total loss; then no purchase; then A before M for baseline, purchase mask ascending'


@dataclass(frozen=True)
class SignalReceipt:
    signal: str
    received_tick: int

    def __post_init__(self):
        if type(self.signal) is not str or self.signal not in ('H','L'):
            raise ContractError('signal must be H/L')
        if type(self.received_tick) is not int:raise ContractError('receipt tick must be integer')


@dataclass(frozen=True)
class Commitment:
    scenario_sha256: str
    policy: Policy
    payload_json: str


@dataclass(frozen=True)
class ActionRecord:
    commitment_sha256: str
    action_tick: int
    available_history: str
    posterior_theta_high: F | None
    selected_action: str
    paid_at_request: F
    history_reachable_under_declared_law: bool
    admitted_receipt: SignalReceipt | None
    external_action_performed: bool = False


@dataclass(frozen=True)
class LateReview:
    original_action_sha256: str
    original_action_preserved: ActionRecord
    review_tick: int
    late_receipt: SignalReceipt
    posterior_theta_high: F | None
    suggested_action_only_for_new_preparation: str | None
    changes_original_action: bool = False
    authorizes_external_action: bool = False


def raw_risk(action,theta_high):
    if type(theta_high) is not int or theta_high not in (0,1):raise ContractError('theta must be 0/1')
    if action=='A':return F(1,10)
    if action=='M':return F(11,100)-F(1,25)*theta_high
    raise ContractError('unknown action')


def joint_distribution(s):
    if type(s) is not Scenario:raise ContractError('exact Scenario required')
    rows=[]
    for theta,signal,arrival in product((0,1),('H','L'),('on_time','late')):
        prior=s.p_theta_high if theta else 1-s.p_theta_high
        correct=(signal=='H')==(theta==1)
        likelihood=s.signal_accuracy if correct else 1-s.signal_accuracy
        rho=s.on_time_theta_high if theta else s.on_time_theta_low
        arrival_probability=rho if arrival=='on_time' else 1-rho
        rows.append({'theta_high':theta,'t':F(1,50)*theta,'signal':signal,'arrival_class':arrival,
            'arrival_tick':s.on_time_tick if arrival=='on_time' else s.late_tick,
            'prior_mass':prior,'signal_given_theta':likelihood,'arrival_given_theta':arrival_probability,
            'joint_mass':prior*likelihood*arrival_probability,
            'history_at_deadline':signal if arrival=='on_time' else 'timeout'})
    return tuple(rows)


def posterior_table(s):
    joint=joint_distribution(s)
    rows=[]
    for history in ('H','L','timeout'):
        subset=[r for r in joint if r['history_at_deadline']==history]
        mass=sum((r['joint_mass'] for r in subset),F(0))
        high=sum((r['joint_mass'] for r in subset if r['theta_high']),F(0))
        posterior=None if mass==0 else high/mass
        costs=None if posterior is None else {'A':F(1,10),'M':F(11,100)-F(1,25)*posterior}
        best=None if costs is None else min(costs,key=lambda a:(costs[a],a))
        rows.append({'history':history,'mass':mass,'posterior_theta_high':posterior,
            'conditional_risks':costs,'best_action_A_on_tie':best,'reachable':mass>0,
            'conditioning':'signal AND arrived by cutoff' if history!='timeout' else 'no signal arrived by cutoff'})
    return tuple(rows)


def evaluate(s,policy):
    if type(policy) is not Policy:raise ContractError('exact Policy required')
    terms=[]
    for row in joint_distribution(s):
        history=row['history_at_deadline'] if policy.purchase else 'not_requested'
        action=policy.at(history)
        risk=raw_risk(action,row['theta_high'])
        paid=s.acquisition_cost if policy.purchase else F(0)
        terms.append({**row,'policy_id':policy.policy_id,'purchase':policy.purchase,
            'admissible_history':history,'selected_action':action,'conditional_error_risk':risk,
            'cost_paid':paid,'conditional_total_loss':risk+paid,
            'weighted_error_risk':row['joint_mass']*risk,
            'weighted_cost':row['joint_mass']*paid})
    raw=sum((x['weighted_error_risk'] for x in terms),F(0))
    paid=sum((x['weighted_cost'] for x in terms),F(0))
    return {'policy':policy,'raw_error_risk':raw,'expected_acquisition_cost':paid,
            'expected_total_loss':raw+paid,'terms':tuple(terms)}


def choose(evaluations):
    return min(evaluations,key=lambda e:(e['expected_total_loss'],e['policy'].purchase,e['policy'].tie_rank))


def solve(s):
    evaluations=tuple(evaluate(s,p) for p in POLICIES)
    baseline=choose(tuple(e for e in evaluations if not e['policy'].purchase))
    best_buy=choose(tuple(e for e in evaluations if e['policy'].purchase))
    chosen=choose(evaluations)
    prior_action=baseline['policy'].action_timeout
    naive=choose(tuple(e for e in evaluations if e['policy'].purchase and
                       e['policy'].action_timeout==prior_action))
    perfect=(1-s.p_theta_high)*F(1,10)+s.p_theta_high*F(7,100)
    return {'scenario':s,'scenario_sha256':digest(s),'joint':joint_distribution(s),
        'posteriors':posterior_table(s),'evaluations':evaluations,
        'baseline':baseline,'best_buy':best_buy,'selected':chosen,'prior_fallback_buy':naive,
        'perfect_theta_raw_risk_without_deadline':perfect,
        'perfect_information_maximum_gross_gain':baseline['raw_error_risk']-perfect,
        'buy_gross_gain':baseline['raw_error_risk']-best_buy['raw_error_risk'],
        'buy_net_gain':baseline['expected_total_loss']-best_buy['expected_total_loss'],
        'selected_net_gain':baseline['expected_total_loss']-chosen['expected_total_loss'],
        'tie_break':TIE_BREAK}


def prepare(solution,policy_id=None):
    s=solution['scenario']
    selected=solution['selected'] if policy_id is None else next(
        (e for e in solution['evaluations'] if e['policy'].policy_id==policy_id),None)
    if selected is None:raise ContractError('policy not in enumerated feasible set')
    payload={'stage':'prepare','scenario_id':s.scenario_id,'knowledge_cutoff':s.request_tick,
        'reference':{'clock':s.reference_clock,'epoch':s.reference_epoch,'unit':s.tick_unit},
        'declared_information':{'prior':s.p_theta_high,'signal_accuracy':s.signal_accuracy,
            'on_time_given_theta':{'0':s.on_time_theta_low,'1':s.on_time_theta_high},
            'signal_arrival_independence':'conditional on theta',
            'scenario_parameters_declared_available_at':s.request_tick},
        'cost':s.acquisition_cost,'cost_unit':'same units as expected symmetric 0-1 loss',
        'deadline_tick':s.deadline_tick,'loss':'symmetric 0-1','objective':'expected_total_loss',
        'policy':selected['policy'],'feasible_policies':POLICIES,'tie_break':TIE_BREAK,
        'expected_error_risk':selected['raw_error_risk'],'expected_cost':selected['expected_acquisition_cost'],
        'expected_total_loss':selected['expected_total_loss'],'scenario_sha256':solution['scenario_sha256'],
        'actual_theta_present':False,'actual_signal_present':False,'actual_arrival_present':False,
        'authorizes_external_action':False}
    return Commitment(solution['scenario_sha256'],selected['policy'],canonical(payload))


def action_at_deadline(solution,commitment,signal_received=None):
    s=solution['scenario']
    if type(commitment) is not Commitment or commitment.scenario_sha256!=digest(s):
        raise ContractError('commitment/scenario mismatch')
    p=commitment.policy
    if type(p) is not Policy:raise ContractError('exact committed Policy required')
    expected_commitment=prepare(solution,p.policy_id)
    if commitment!=expected_commitment:
        raise ContractError('commitment payload/scenario/objective/policy inconsistency')
    if signal_received is not None:
        if type(signal_received) is not SignalReceipt:raise ContractError('exact SignalReceipt required')
        if not s.request_tick<=signal_received.received_tick<=s.deadline_tick:
            raise ContractError('signal receipt outside request/deadline interval')
    if not p.purchase and signal_received is not None:raise ContractError('cannot receive unbought signal')
    history=('timeout' if signal_received is None else signal_received.signal) if p.purchase else 'not_requested'
    posterior=s.p_theta_high if not p.purchase else next(
        r['posterior_theta_high'] for r in posterior_table(s) if r['history']==history)
    return ActionRecord(digest(commitment),s.deadline_tick,history,posterior,p.at(history),
        s.acquisition_cost if p.purchase else F(0),posterior is not None,signal_received)


def review_late_signal(solution,commitment,original_action,late_receipt,review_tick=None):
    s=solution['scenario']
    if type(commitment) is not Commitment or commitment.scenario_sha256!=digest(s):
        raise ContractError('commitment/scenario mismatch')
    p=commitment.policy
    if type(original_action) is not ActionRecord:raise ContractError('exact ActionRecord required')
    if not p.purchase or original_action.available_history!='timeout':
        raise ContractError('late-signal review requires purchased instrument and prior timeout')
    if type(late_receipt) is not SignalReceipt or late_receipt.received_tick<=s.deadline_tick:
        raise ContractError('late-signal review requires receipt after deadline')
    at=s.late_tick if review_tick is None else review_tick
    if type(at) is not int or late_receipt.received_tick>at:
        raise ContractError('late receipt not yet available at review')
    if original_action.commitment_sha256!=digest(commitment):raise ContractError('wrong action commitment')
    reconstructed_action=action_at_deadline(solution,commitment,original_action.admitted_receipt)
    if original_action!=reconstructed_action:
        raise ContractError('original action inconsistent with commitment and admitted receipt/history')
    subset=[r for r in joint_distribution(s) if r['signal']==late_receipt.signal and r['arrival_class']=='late']
    mass=sum((r['joint_mass'] for r in subset),F(0))
    high=sum((r['joint_mass'] for r in subset if r['theta_high']),F(0))
    posterior=None if mass==0 else high/mass
    future_choice=None if posterior is None else ('A' if F(1,10)<=F(11,100)-F(1,25)*posterior else 'M')
    return LateReview(digest(original_action),original_action,at,late_receipt,posterior,future_choice)


def trajectories(solution,commitment):
    """Potential worlds are outside the action API; only available signal enters it."""
    result=[];p=commitment.policy
    for i,row in enumerate(solution['joint']):
        received=SignalReceipt(row['signal'],row['arrival_tick']) if p.purchase and row['arrival_class']=='on_time' else None
        action=action_at_deadline(solution,commitment,received)
        review=None
        if p.purchase and row['arrival_class']=='late':
            before=canonical(action)
            review=review_late_signal(solution,commitment,action,SignalReceipt(row['signal'],row['arrival_tick']))
            if canonical(action)!=before:raise AssertionError('late review mutated earlier action')
        result.append({'potential_world_index':i,'joint_mass':row['joint_mass'],
            'latent_theta_high_for_audit_only':row['theta_high'],
            'latent_signal_for_audit_only':row['signal'],'potential_arrival_class':row['arrival_class'],
            'reachable':row['joint_mass']>0,'action':action,'late_review':review,
            'conditional_error_risk_for_audit_only':raw_risk(action.selected_action,row['theta_high']),
            'not_a_realized_binary_error_sample':True})
    return tuple(result)
