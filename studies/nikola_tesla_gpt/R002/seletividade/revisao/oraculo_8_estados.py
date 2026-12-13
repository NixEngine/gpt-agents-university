from pathlib import Path
from fractions import Fraction
from itertools import product
import json,hashlib
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
SOURCE=ROOT/'coincidencia.py'
RESULTS=ROOT/'results/RESULTS.json'
source_bytes=SOURCE.read_bytes();result_bytes=RESULTS.read_bytes();producer=json.loads(result_bytes)
rows=[];checks=[]
def check(name,value):
 checks.append({'name':name,'passed':bool(value)})
 if not value:raise AssertionError(name)
for label,p in [('noise_only',Fraction(1,100)),('signal_present',Fraction(9,10))]:
 for theta in [Fraction(0),Fraction(1,5),Fraction(1,2),Fraction(1)]:
  c=theta*p;r=(p-c)/(1-c)
  states=[]
  for C,IA,IB in product([0,1],repeat=3):
   weight=(c if C else 1-c)*(r if IA else 1-r)*(r if IB else 1-r)
   A=int(bool(C or IA));B=int(bool(C or IB))
   states.append({'C':C,'I_A':IA,'I_B':IB,'A':A,'B':B,'both':int(bool(A and B)),'probability':str(weight)})
  total=sum(Fraction(x['probability']) for x in states)
  pa=sum(Fraction(x['probability'])*x['A'] for x in states)
  pb=sum(Fraction(x['probability'])*x['B'] for x in states)
  joint=sum(Fraction(x['probability'])*x['both'] for x in states)
  covariance=joint-p*p;correlation=covariance/(p*(1-p))
  matching=[x for x in producer['conditions'] if x['condition']==label and Fraction(str(x['theta']))==theta]
  check(label+'_'+str(theta)+'_unique_result',len(matching)==1);reported=matching[0]
  check(label+'_'+str(theta)+'_normalized',total==1)
  check(label+'_'+str(theta)+'_marginal_A',pa==p)
  check(label+'_'+str(theta)+'_marginal_B',pb==p)
  check(label+'_'+str(theta)+'_matches_reported_exact_joint',joint==Fraction(reported['joint_exact_fraction']))
  check(label+'_'+str(theta)+'_matches_closed_form',joint==c+(p-c)**2/(1-c))
  check(label+'_'+str(theta)+'_joint_bounds',p*p<=joint<=p)
  if theta==0:check(label+'_independent_endpoint',joint==p*p)
  if theta==1:
   check(label+'_shared_endpoint',joint==p)
   check(label+'_shared_outputs_equal_in_positive_mass_states',all(x['A']==x['B'] for x in states if Fraction(x['probability'])>0))
   check(label+'_reported_shared_counts_equal',reported['observed_a']==reported['observed_b']==reported['observed_joint'])
  rows.append({'condition':label,'p':str(p),'theta':str(theta),'c':str(c),'r':str(r),'probability_sum':str(total),'marginal_A':str(pa),'marginal_B':str(pb),'joint_enumerated':str(joint),'joint_percent':float(100*joint),'covariance':str(covariance),'correlation':str(correlation),'states':states})
check('both_signal_conditions_present',set(x['condition'] for x in rows)=={'noise_only','signal_present'})
check('explicit_nonhistorical_model',producer.get('historical_apparatus_reproduction') is False)
check('exactly_eight_parameter_conditions',len(producer['conditions'])==8)
output={'kind':'independent_exact_eight_state_enumeration','historical_code_or_apparatus_executed':False,'producer_program_imported_or_executed':False,'monte_carlo_rows_regenerated':0,'source_sha256':hashlib.sha256(source_bytes).hexdigest(),'producer_results_sha256':hashlib.sha256(result_bytes).hexdigest(),'parameter_conditions':len(rows),'states_per_condition':8,'weighted_states_enumerated':8*len(rows),'checks_passed':sum(x['passed'] for x in checks),'checks':checks,'conditions':rows,'limits':['Exact verification of the specified probability model only','No physical probabilities calibrated','No historical frequency formula validated','Original Monte Carlo CSV rows not audited or regenerated']}
(BASE/'ORACULO_RESULTADOS.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'checks_passed':output['checks_passed'],'conditions':len(rows),'states':8*len(rows),'source_sha256':output['source_sha256'],'summary':[{k:x[k] for k in ['condition','theta','joint_enumerated','joint_percent','correlation']} for x in rows]},ensure_ascii=False,indent=2))
