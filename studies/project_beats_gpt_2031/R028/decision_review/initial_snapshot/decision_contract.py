"""Finite R396 decision commitments and append-only review. Synthetic only.

No control/actuator API. Numerical certificates are conditional on declared
law, information, loss, objective and feasible fixed policies.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import json
from vendor.r027.clock_contract import (
    ContractError, RefInstant, Interval, rational, text, canonical, sha256, wire)

LAW = {
    "family": "R396", "truth_prior": "1/2", "loss_assumed": "symmetric_0_1",
    "t_domain": ["0", "1/50"], "risk_A": "1/10", "risk_M": "11/100-2*t",
    "risk_q": "1/10+q*(1/100-2*t)", "oracle": "min(1/10,11/100-2*t)",
    "policy_information": "fixed q cannot depend on unknown t or current observation word",
    "oracle_information": "knows true t", "origin": "Coordenacao GPT R395/R396; reproduced R027"
}
LAW_JSON = canonical(LAW)
LAW_SHA256 = sha256(LAW_JSON)
OBJECTIVES = ("worst_absolute_risk", "worst_oracle_excess")
LOSS_MATRIX = ((F(0), F(1)), (F(1), F(0)))  # rows truth, columns predicted label


def same_frame(*points):
    if any(type(p) is not RefInstant for p in points):
        raise ContractError("exact RefInstant required")
    if len({p.frame for p in points}) != 1:
        raise ContractError("reference clock/epoch/unit mismatch")


def bit(x):
    if type(x) is not int or x not in (0, 1):
        raise ContractError("exact bit required")


@dataclass(frozen=True)
class ModelSpec:
    model_id: str
    version: str
    definition_json: str
    available_at: RefInstant
    received_at: RefInstant
    source_trace: str

    def __post_init__(self):
        for n in ("model_id", "version", "definition_json", "source_trace"):
            text(getattr(self,n),n)
        same_frame(self.available_at,self.received_at)

    @property
    def digest(self):return sha256(canonical(self))


@dataclass(frozen=True)
class LossSpec:
    loss_id: str
    version: str
    matrix: tuple
    available_at: RefInstant
    received_at: RefInstant

    def __post_init__(self):
        text(self.loss_id,"loss ID");text(self.version,"loss version")
        same_frame(self.available_at,self.received_at)
        if type(self.matrix) is not tuple or len(self.matrix)!=2:
            raise ContractError("loss matrix must be exact 2x2 tuple")
        for row in self.matrix:
            if type(row) is not tuple or len(row)!=2:
                raise ContractError("loss matrix row must be exact 2-tuple")
            for x in row:
                if rational(x,"loss")<0:raise ContractError("negative loss")

    @property
    def digest(self):return sha256(canonical(self))


@dataclass(frozen=True)
class Policy:
    policy_id: str
    q_majority: F

    def __post_init__(self):
        text(self.policy_id,"policy ID")
        object.__setattr__(self,"q_majority",rational(self.q_majority,"q majority"))
        if not 0<=self.q_majority<=1:raise ContractError("q outside [0,1]")


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    context_id: str
    recipient_id: str
    kind: str
    event_time: RefInstant
    available_at: RefInstant
    received_at: RefInstant
    source_trace: str
    target_id: str | None = None
    parameter_t: F | None = None
    observation_word: tuple | None = None
    truth: int | None = None

    def __post_init__(self):
        for n in ("evidence_id","context_id","recipient_id","source_trace"):
            text(getattr(self,n),n)
        if self.kind not in ("parameter_disclosure","observation_word","outcome"):
            raise ContractError("unknown evidence kind")
        same_frame(self.event_time,self.available_at,self.received_at)
        if self.event_time.tick>min(self.available_at.tick,self.received_at.tick):
            raise ContractError("evidence predates its event")
        if self.kind=="parameter_disclosure":
            object.__setattr__(self,"parameter_t",rational(self.parameter_t,"disclosed t"))
            if self.observation_word is not None or self.truth is not None or self.target_id is not None:
                raise ContractError("parameter disclosure cannot smuggle an outcome or target word")
        else:
            text(self.target_id,"target ID")
            if self.parameter_t is not None:raise ContractError("event cannot infer model parameter implicitly")
            if self.kind=="observation_word":
                if type(self.observation_word) is not tuple or len(self.observation_word)!=3:
                    raise ContractError("exact three-bit observation word required")
                for x in self.observation_word:bit(x)
                if self.truth is not None:raise ContractError("observation word cannot include hidden truth")
            else:
                bit(self.truth)
                if self.observation_word is not None:raise ContractError("outcome is a separate record")

    @property
    def digest(self):return sha256(canonical(self))


@dataclass(frozen=True)
class Decision:
    decision_id: str
    observer_id: str
    context_id: str
    target_id: str
    issued_at: RefInstant
    evidence_cutoff: RefInstant
    action_deadline: RefInstant
    model: ModelSpec
    loss: LossSpec
    information: tuple
    admitted_t: Interval
    objective: str
    feasible_policies: tuple
    chosen_policy_id: str
    objective_values: tuple
    best_declared_value: F
    chosen_value: F
    ex_ante_suboptimality_gap: F
    certificate_scope: str = "conditional_on_declared_model_information_loss_objective_feasible_set"
    authorizes_action: bool = False

    @property
    def digest(self):return sha256(canonical(self))


@dataclass(frozen=True)
class ModelExecution:
    execution_id: str
    decision_id: str
    decision_sha256: str
    input_evidence: Evidence
    recorded_at: RefInstant
    predicted_label: int
    external_action_performed: bool = False

    @property
    def digest(self):return sha256(canonical(self))


@dataclass(frozen=True)
class Review:
    review_id: str
    decision_id: str
    decision_sha256: str
    recorded_at: RefInstant
    body_json: str

    @property
    def digest(self):return sha256(canonical(self))


def risk(policy,t):
    if type(policy) is not Policy:raise ContractError("exact Policy required")
    t=rational(t,"t")
    if not 0<=t<=F(1,50):raise ContractError("outside supported R396 model")
    return F(1,10)+policy.q_majority*(F(1,100)-2*t)


def oracle(t):
    t=rational(t,"t")
    if not 0<=t<=F(1,50):raise ContractError("outside supported R396 model")
    return min(F(1,10),F(11,100)-2*t)


def criterion(policy,domain,objective):
    if objective not in OBJECTIVES:raise ContractError("unknown objective")
    vals=[risk(policy,t) for t in (domain.low,domain.high)]
    if objective=="worst_oracle_excess":
        vals=[v-oracle(t) for v,t in zip(vals,(domain.low,domain.high))]
    # Fixed-policy risk is affine; oracle excess is convex piecewise affine.
    return max(vals)


def policy_set(policies):
    if type(policies) is not tuple or not policies or any(type(p) is not Policy for p in policies):
        raise ContractError("nonempty exact tuple of Policy required")
    if len({p.policy_id for p in policies})!=len(policies):raise ContractError("duplicate policy ID")


class DecisionBook:
    def __init__(self):
        self._records={}

    @property
    def records(self):return tuple(self._records.values())

    def _new(self,identifier):
        text(identifier,"record ID")
        if identifier in self._records:raise ContractError("record ID already exists; append new record")

    def _put(self,identifier,record):
        self._records[identifier]=record
        return record

    def get(self,identifier,cls):
        try:r=self._records[identifier]
        except (KeyError,TypeError) as e:raise ContractError("unknown record") from e
        if type(r) is not cls:raise ContractError("wrong referenced record kind")
        return r

    def add_evidence(self,e):
        if type(e) is not Evidence:raise ContractError("exact Evidence required")
        self._new(e.evidence_id)
        return self._put(e.evidence_id,e)

    def _evidence_at(self,identifier,observer,context,cutoff):
        e=self.get(identifier,Evidence)
        if e.recipient_id!=observer or e.context_id!=context:
            raise ContractError("evidence recipient/context mismatch")
        same_frame(e.available_at,e.received_at,cutoff)
        if max(e.available_at.tick,e.received_at.tick)>cutoff.tick:
            raise ContractError("evidence unavailable at cutoff")
        return e

    def commit(self,decision_id,observer_id,context_id,target_id,issued_at,evidence_cutoff,
               action_deadline,model,loss,evidence_ids,feasible_policies,chosen_policy_id,objective):
        self._new(decision_id)
        for n,v in (("observer",observer_id),("context",context_id),("target",target_id)):
            text(v,n)
        same_frame(issued_at,evidence_cutoff,action_deadline)
        if evidence_cutoff.tick>issued_at.tick:raise ContractError("cutoff after commitment")
        if issued_at.tick>action_deadline.tick:raise ContractError("commitment after action deadline")
        if type(model) is not ModelSpec or model.definition_json!=LAW_JSON:
            raise ContractError("unsupported/changed model definition")
        if type(loss) is not LossSpec or loss.matrix!=LOSS_MATRIX:
            raise ContractError("unsupported/changed loss; R396 risk curves require symmetric 0-1")
        for resource in (model,loss):
            same_frame(resource.available_at,resource.received_at,evidence_cutoff)
            if max(resource.available_at.tick,resource.received_at.tick)>evidence_cutoff.tick:
                raise ContractError("model/loss unavailable at cutoff")
        if type(evidence_ids) is not tuple or len(set(evidence_ids))!=len(evidence_ids):
            raise ContractError("unique evidence IDs in exact tuple required")
        info=tuple(self._evidence_at(x,observer_id,context_id,evidence_cutoff) for x in evidence_ids)
        if any(e.kind!="parameter_disclosure" for e in info):
            raise ContractError("fixed-policy commitment accepts declared model knowledge, not current-word/outcome leakage")
        values={e.parameter_t for e in info}
        if len(values)>1:raise ContractError("incompatible parameter disclosures")
        if values:
            t=next(iter(values))
            if not 0<=t<=F(1,50):raise ContractError("knowledge outside supported model; no certificate")
            domain=Interval(t,t)
        else:domain=Interval(0,F(1,50))
        policy_set(feasible_policies)
        chosen=next((p for p in feasible_policies if p.policy_id==chosen_policy_id),None)
        if chosen is None:raise ContractError("chosen policy not declared feasible")
        if objective not in OBJECTIVES:raise ContractError("unknown objective")
        scores=tuple((p.policy_id,criterion(p,domain,objective)) for p in feasible_policies)
        best=min(v for _,v in scores);chosen_value=dict(scores)[chosen_policy_id]
        d=Decision(decision_id,observer_id,context_id,target_id,issued_at,evidence_cutoff,
            action_deadline,model,loss,info,domain,objective,feasible_policies,chosen_policy_id,
            scores,best,chosen_value,chosen_value-best)
        return self._put(decision_id,d)

    def certificate(self,decision_id,expected_objective,expected_model_sha256,expected_loss_sha256):
        d=self.get(decision_id,Decision)
        if (d.objective,d.model.digest,d.loss.digest)!=(expected_objective,expected_model_sha256,expected_loss_sha256):
            raise ContractError("certificate objective/model/loss identity mismatch")
        return d

    def execute_in_model(self,execution_id,decision_id,word_evidence_id,recorded_at):
        self._new(execution_id);d=self.get(decision_id,Decision)
        same_frame(recorded_at,d.issued_at,d.action_deadline)
        if not d.issued_at.tick<=recorded_at.tick<=d.action_deadline.tick:
            raise ContractError("model execution outside commitment/deadline interval")
        e=self._evidence_at(word_evidence_id,d.observer_id,d.context_id,recorded_at)
        if e.kind!="observation_word" or e.target_id!=d.target_id:
            raise ContractError("execution input is not this target's observation word")
        p=next(p for p in d.feasible_policies if p.policy_id==d.chosen_policy_id)
        if p.q_majority not in (0,1):
            raise ContractError("randomized policy analyzed only; sampler/execution not implemented")
        predicted=e.observation_word[0] if p.q_majority==0 else int(sum(e.observation_word)>=2)
        return self._put(execution_id,ModelExecution(execution_id,d.decision_id,d.digest,e,recorded_at,predicted))

    def review(self,review_id,decision_id,recorded_at,evidence_ids=(),execution_id=None,
               evaluation_objective=None,expanded_feasible_policies=None):
        self._new(review_id);d=self.get(decision_id,Decision)
        same_frame(recorded_at,d.issued_at)
        if recorded_at.tick<d.issued_at.tick:raise ContractError("review before commitment")
        if type(evidence_ids) is not tuple or len(set(evidence_ids))!=len(evidence_ids):
            raise ContractError("review evidence IDs must be unique tuple")
        evidence=tuple(self._evidence_at(x,d.observer_id,d.context_id,recorded_at) for x in evidence_ids)
        chosen=next(p for p in d.feasible_policies if p.policy_id==d.chosen_policy_id)
        params=[e for e in evidence if e.kind=="parameter_disclosure"]
        outcomes=[e for e in evidence if e.kind=="outcome"]
        if any(e.kind=="observation_word" for e in evidence):
            raise ContractError("word belongs to execution; review uses outcome/model disclosure")
        if len(params)>1 or len(outcomes)>1:raise ContractError("review requires at most one parameter and outcome")
        status="conditional_original_scope"
        oracle_audit=None
        if params:
            t=params[0].parameter_t
            if not d.admitted_t.low<=t<=d.admitted_t.high:
                status="applicability_invalidated_by_declared_out_of_model_signal"
            else:
                oracle_audit={"t":t,"selected_policy_risk":risk(chosen,t),"oracle_risk":oracle(t),
                    "oracle_excess":risk(chosen,t)-oracle(t),
                    "comparator_information":"knows t; not the original policy's information set",
                    "is_ex_ante_suboptimality_gap":False}
        realized=None
        if execution_id is not None:
            x=self.get(execution_id,ModelExecution)
            if x.decision_id!=decision_id or x.decision_sha256!=d.digest:
                raise ContractError("execution belongs to another decision")
            same_frame(recorded_at,x.recorded_at)
            if x.recorded_at.tick>recorded_at.tick:raise ContractError("review before execution")
            if not outcomes:raise ContractError("realized loss requires outcome evidence")
            outcome=outcomes[0]
            if outcome.target_id!=d.target_id:raise ContractError("outcome target mismatch")
            realized={"execution_id":x.execution_id,"execution_sha256":x.digest,
                "predicted_label":x.predicted_label,"truth":outcome.truth,
                "realized_loss":d.loss.matrix[outcome.truth][x.predicted_label],
                "is_expected_risk":False}
        elif outcomes:
            raise ContractError("outcome review requires the frozen model execution")
        objective=d.objective if evaluation_objective is None else evaluation_objective
        if objective not in OBJECTIVES:raise ContractError("unknown evaluation objective")
        policies=d.feasible_policies if expanded_feasible_policies is None else expanded_feasible_policies
        policy_set(policies)
        original_by_id={p.policy_id:p for p in d.feasible_policies}
        supplied={p.policy_id:p for p in policies}
        if any(supplied.get(k)!=v for k,v in original_by_id.items()):
            raise ContractError("expanded feasible set must preserve original policies by identity")
        scores=tuple((p.policy_id,criterion(p,d.admitted_t,objective)) for p in policies)
        best=min(v for _,v in scores);selected=criterion(chosen,d.admitted_t,objective)
        body={"original_decision_sha256":d.digest,"original_objective":d.objective,
            "original_ex_ante_gap":d.ex_ante_suboptimality_gap,"original_scope":d.certificate_scope,
            "certificate_applicability":status,"new_evidence":evidence,"oracle_audit":oracle_audit,
            "realized_outcome_audit":realized,
            "objective_audit":{"objective":objective,"uses_frozen_information_set":True,
                "different_objective":objective!=d.objective,
                "expanded_feasible_set":policies!=d.feasible_policies,"feasible_policies":policies,
                "values":scores,"selected_value":selected,"best_value":best,"gap":selected-best,
                "scope":"conditional counterfactual audit; does not rewrite original certificate"},
            "authorizes_action":False}
        return self._put(review_id,Review(review_id,decision_id,d.digest,recorded_at,canonical(body)))

    def review_deadline(self,review_id,decision_id,recorded_at,clock_sidecar,completion_receipt):
        self._new(review_id);d=self.get(decision_id,Decision)
        same_frame(recorded_at,d.issued_at,completion_receipt.query_cutoff,d.action_deadline)
        if recorded_at.tick<max(d.issued_at.tick,completion_receipt.query_cutoff.tick):
            raise ContractError("deadline receipt unavailable at review time")
        raw=json.loads(completion_receipt.raw_observation)["record"]
        if raw.get("reference")!={"name":"decision-completion:"+d.decision_id,"version":d.digest}:
            raise ContractError("completion receipt not bound to this decision ID/hash")
        if raw.get("recipient_id")!=d.observer_id:
            raise ContractError("completion recipient mismatch")
        interval=completion_receipt.reference_interval
        if interval is not None and interval.high<d.issued_at.tick:
            raise ContractError("completion wholly before decision commitment")
        assessment=clock_sidecar.assess_deadline(completion_receipt,d.action_deadline)
        body={"assessment":assessment,"receipt_snapshot":completion_receipt,
            "temporal_role":"retrospective audit of completion event, not retroactive actuation",
            "original_information_unchanged":True,"authorizes_action":False}
        return self._put(review_id,Review(review_id,decision_id,d.digest,recorded_at,canonical(body)))

    def to_jsonl(self):
        return "".join(canonical({"sequence":i,"kind":type(r).__name__,"record":r,
                                   "record_sha256":r.digest})+"\n"
                       for i,r in enumerate(self.records,1))
