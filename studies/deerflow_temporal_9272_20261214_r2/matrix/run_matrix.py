#!/usr/bin/env python3
"""Isolated synthetic temporal matrix. Author: ChatGPT /root/continuity_review, 2026-12-14."""
import argparse,csv,hashlib,itertools,json,os,platform,random,shutil,subprocess,sys
from collections import defaultdict
from datetime import date,datetime,time,timedelta,timezone
from pathlib import Path
from zoneinfo import ZoneInfo,TZPATH
VERSION='deerflow9272-matrix-r2.1.0'
SEED=927220261214
UTC=timezone.utc
EPOCH=datetime(1970,1,1,tzinfo=UTC)
DAY=86400_000000
HOUR=3600_000000
EF='seq event_id tenant run_id attempt_id run_started_us attempt_started_us consumed_us ingested_us tokens'.split()
QF='query_id tenant zone policy start_date end_date snapshot_seq'.split()
RF='seq event_key status accepted_seq canonical_ingested_us unique_count unique_tokens duplicate_deliveries conflicting_deliveries'.split()
PF='query_id total count event_keys buckets'.split()
POL={'run_start':'run_started_us','attempt_start':'attempt_started_us','consumed':'consumed_us','ingested':'ingested_us'}
BIND='event_id tenant run_id attempt_id run_started_us attempt_started_us consumed_us tokens'.split()
SCENARIOS=[('ny_fall_2026','America/New_York','2026-11-07'),('ny_spring_2026','America/New_York','2026-03-14'),('berlin_2026','Europe/Berlin','2026-10-31'),('lord_howe_2026','Australia/Lord_Howe','2026-04-11'),('sao_paulo_2018','America/Sao_Paulo','2018-11-10'),('apia_2012','Pacific/Apia','2012-01-03'),('kathmandu_1986','Asia/Kathmandu','1986-01-05'),('chatham_2026','Pacific/Chatham','2026-09-30'),('troll_2026','Antarctica/Troll','2026-03-31'),('casablanca_2026','Africa/Casablanca','2026-03-24'),('monrovia_1972','Africa/Monrovia','1972-01-10'),('utc_negative_1969','UTC','1969-12-31'),('sao_paulo_2026','America/Sao_Paulo','2026-12-16')]
WINDOWS={'day':(-1,0),'prevday':(-2,-1),'twodays':(-2,0),'week':(-7,0),'month':(-30,0),'quarter':(-90,0),'left':(-10,-3),'right':(-7,0),'union':(-10,0),'intersection':(-7,-3)}
def us(d):return (d.astimezone(UTC)-EPOCH)//timedelta(microseconds=1)
def dt(n):return EPOCH+timedelta(microseconds=n)
def key(e):return e['tenant']+':'+e['event_id']
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
def jl(p,rows):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w') as f:
  for r in rows:f.write(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
def tsv(p,fields,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rows)
def readtsv(p,ints=()):
 with Path(p).open(newline='') as f:rows=list(csv.DictReader(f,delimiter='\t'))
 for r in rows:
  for k in ints:r[k]=int(r[k])
 return rows
def zone(name,tzroot):
 if name.startswith('FIXED:'):return timezone(timedelta(minutes=int(name[6:])))
 with (tzroot/name).open('rb') as f:return ZoneInfo.from_file(f,key=name)
def midnight(d,z):return us(datetime.combine(d,time.min,tzinfo=z))
class Ledger:
 def __init__(self):self.rows={};self.duplicates=0;self.conflicts=0;self.last_seq=0;self.conflict_log=[]
 def ingest(self,e):
  assert e['seq']>self.last_seq
  self.last_seq=e['seq'];k=(e['tenant'],e['event_id'])
  if k not in self.rows:self.rows[k]=dict(e);status='accepted'
  elif all(self.rows[k][p]==e[p] for p in BIND):self.duplicates+=1;status='duplicate'
  else:
   self.conflicts+=1;status='conflict';self.conflict_log.append({'seq':e['seq'],'tenant':e['tenant'],'event_id':e['event_id']})
  c=self.rows[k]
  return dict(seq=e['seq'],event_key=key(e),status=status,accepted_seq=c['seq'],canonical_ingested_us=c['ingested_us'],unique_count=len(self.rows),unique_tokens=sum(x['tokens'] for x in self.rows.values()),duplicate_deliveries=self.duplicates,conflicting_deliveries=self.conflicts)
 def dump(self):return {'schema':VERSION+'.ledger','last_seq':self.last_seq,'duplicates':self.duplicates,'conflicts':self.conflicts,'conflict_log':self.conflict_log,'accepted':sorted(self.rows.values(),key=lambda e:e['seq'])}
 @classmethod
 def restore(cls,d):
  o=cls();o.last_seq=d['last_seq'];o.duplicates=d['duplicates'];o.conflicts=d['conflicts'];o.conflict_log=d['conflict_log'];o.rows={(e['tenant'],e['event_id']):e for e in d['accepted']};assert len(o.rows)==len(d['accepted']);return o
def command(cmd,cwd,prefix,env=None):
 p=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,text=True)
 prefix.with_suffix('.stdout.txt').write_text(p.stdout);prefix.with_suffix('.stderr.txt').write_text(p.stderr)
 js(prefix.with_suffix('.command.json'),{'argv':cmd,'cwd':str(cwd),'returncode':p.returncode,'TZDIR':env.get('TZDIR') if env else None})
 if p.returncode:raise RuntimeError('Command failed, evidence at '+str(prefix))
def pin_tzdb(out,source):
 target=out/'tzdb';target.mkdir();files=[]
 roots=[Path(source)] if source else [Path(p) for p in TZPATH]
 for name in sorted(set(s[1] for s in SCENARIOS)):
  p=next(p/name for p in roots if (p/name).is_file());q=target/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q);files.append({'zone':name,'source':str(p),'bytes':q.stat().st_size,'sha256':digest(q)})
 zi=next((p/'tzdata.zi' for p in roots if (p/'tzdata.zi').is_file()),None)
 if zi:shutil.copyfile(zi,target/'tzdata.zi');version=zi.read_text().splitlines()[0]
 else:version='unavailable'
 meta={'version':version,'files':files,'TZPATH':list(TZPATH),'shared_rule_database_not_independent':True};js(target/'TZDB_MANIFEST.json',meta);return target,meta
def generate(sid,zname,end,tzroot,seed):
 rng=random.Random(seed);z=zone(zname,tzroot);anchor=midnight(date.fromisoformat(end),z);originals=[];boundaries=[]
 def add(consumed,label):
  i=len(originals);run=consumed-rng.randint(0,20*DAY);attempt=max(run,consumed-rng.randint(0,6*HOUR))
  originals.append(dict(event_id=sid+'.'+label,tenant=rng.choice(['A','B']),run_id=sid+'.run'+str(i),attempt_id=sid+'.attempt'+str(i),run_started_us=run,attempt_started_us=attempt,consumed_us=consumed,ingested_us=consumed+rng.choice([0,1,1800_000000,DAY,8*DAY]),tokens=rng.randint(1,300)))
 for i in range(130):add(anchor-rng.randrange(12*DAY)+rng.randint(-999999,999999),'random%03d'%i)
 for dd in range(-12,1):
  d=date.fromisoformat(end)+timedelta(days=dd);m=midnight(d,z);boundaries.append({'local_date':str(d),'utc_us':m,'utc':dt(m).isoformat(),'roundtrip_local':dt(m).astimezone(z).isoformat(),'offset_seconds':int(datetime.combine(d,time.min,tzinfo=z).utcoffset().total_seconds())})
  for epsilon in [-1,0,1]:add(m+epsilon,'boundary%02d_%s'%(dd+12,{-1:'minus1us',0:'exact',1:'plus1us'}[epsilon]))
 for i in rng.sample(range(len(originals)),round(len(originals)*.05)):
  e=dict(originals[i]);e['tenant']='B' if e['tenant']=='A' else 'A';originals.append(e)
 deliveries=[{**e,'transport_id':sid+'.original.'+str(i),'transport_kind':'original','original_index':i} for i,e in enumerate(originals)]
 for i in rng.sample(range(len(originals)),round(len(originals)*.2)):
  e=dict(originals[i]);e['ingested_us']+=rng.choice([1,1800_000000,DAY,8*DAY]);deliveries.append({**e,'transport_id':sid+'.replay.'+str(i),'transport_kind':'replay','original_index':i})
 for i in rng.sample(range(len(originals)),max(1,round(len(originals)*.01))):
  e=dict(originals[i]);e['tokens']+=17;e['ingested_us']+=DAY;deliveries.append({**e,'transport_id':sid+'.conflict.'+str(i),'transport_kind':'conflict','original_index':i})
 deliveries.sort(key=lambda e:(e['ingested_us'],{'original':0,'replay':1,'conflict':2}[e['transport_kind']],e['transport_id']))
 for seq,e in enumerate(deliveries,1):e['seq']=seq
 return originals,deliveries,boundaries
def witness(kind,tzroot):
 b=midnight(date(2026,12,15),zone('America/Sao_Paulo',tzroot));originals=[]
 if kind=='literal':
  for i in range(100):
   c=b-100+i if i<40 else b+i-40
   originals.append(dict(event_id='one_token_%03d'%i,tenant='literal',run_id='literal_run',attempt_id='literal_attempt',run_started_us=b-HOUR,attempt_started_us=b-HOUR,consumed_us=c,ingested_us=c+1,tokens=1))
 else:
  originals=[dict(event_id='old_call',tenant='resume',run_id='resumed_run',attempt_id='old_attempt',run_started_us=b-2*DAY,attempt_started_us=b-2*DAY,consumed_us=b-2*DAY+HOUR,ingested_us=b-2*DAY+HOUR+1,tokens=100),dict(event_id='new_call',tenant='resume',run_id='resumed_run',attempt_id='new_attempt',run_started_us=b-2*DAY,attempt_started_us=b+HOUR,consumed_us=b+2*HOUR,ingested_us=b+2*HOUR+1,tokens=70)]
 deliveries=[{**e,'transport_id':kind+'.original.'+str(i),'transport_kind':'original','original_index':i} for i,e in enumerate(originals)]
 if kind=='resume':
  e=dict(deliveries[0]);e.update(ingested_us=b+3*HOUR,transport_id='resume.replay',transport_kind='replay');deliveries.append(e)
 deliveries.sort(key=lambda e:e['ingested_us'])
 for seq,e in enumerate(deliveries,1):e['seq']=seq
 return originals,deliveries,[{'local_date':'2026-12-15','utc_us':b}]
def queries_for(sid,zname,end,tzroot,cut,n,scopes):
 z=zone(zname,tzroot);anchor=date.fromisoformat(end);off=datetime.combine(anchor,time.min,tzinfo=z).utcoffset();assert off.total_seconds()%60==0;fixed=int(off.total_seconds()/60);queries=[];metadata={}
 for mode,zn in [('iana',zname),('fixed','FIXED:%+d'%fixed)]:
  for policy,scope,(snaplabel,snap),(w,(a,b)) in itertools.product(POL,scopes,[('partial',cut),('final',n)],list(WINDOWS.items())+[('universe',(None,None))]):
   start='1900-01-01' if a is None else str(anchor+timedelta(days=a));finish='2100-01-01' if b is None else str(anchor+timedelta(days=b));qid='.'.join([sid,mode,policy,scope.replace('*','ALL'),snaplabel,w])
   queries.append(dict(query_id=qid,tenant=scope,zone=zn,policy=policy,start_date=start,end_date=finish,snapshot_seq=snap));metadata[qid]=dict(scenario=sid,zone_mode=mode,snapshot_label=snaplabel,window=w,anchor_date_exclusive=end,fixed_offset_minutes_east=fixed)
 return queries,metadata
def report(q,ledger,tzroot,meta):
 z=zone(q['zone'],tzroot);a=midnight(date.fromisoformat(q['start_date']),z);b=midnight(date.fromisoformat(q['end_date']),z);field=POL[q['policy']]
 eligible=[e for e in ledger.rows.values() if e['seq']<=q['snapshot_seq'] and (q['tenant']=='*' or e['tenant']==q['tenant'])];selected=[e for e in eligible if a<=e[field]<b];buckets=defaultdict(int)
 for e in selected:buckets[str(dt(e[field]).astimezone(z).date())]+=e['tokens']
 conflicts=sorted(set(c['tenant']+':'+c['event_id'] for c in ledger.conflict_log if c['seq']<=q['snapshot_seq'] and (q['tenant']=='*' or q['tenant']==c['tenant'])))
 return {**q,**meta,'utc_start_us':a,'utc_end_us':b,'duration_us':b-a,'total':sum(e['tokens'] for e in selected),'count':len(selected),'event_keys':sorted(key(e) for e in selected),'buckets':dict(sorted(buckets.items())),'canonical_ledger_total':sum(e['tokens'] for e in eligible),'canonical_ledger_count':len(eligible),'provisional_due_to_conflict':bool(conflicts),'conflict_keys_at_snapshot':conflicts,'claim_scope':'synthetic_first_accepted_ledger_only'}
def compact(r):return {'query_id':r['query_id'],'total':r['total'],'count':r['count'],'event_keys':','.join(r['event_keys']),'buckets':','.join(k+'='+str(v) for k,v in r['buckets'].items())}
def metamorphic(reports,scopes,check):
 R={(r['zone_mode'],r['policy'],r['tenant'],r['snapshot_label'],r['window']):r for r in reports}
 for r in reports:
  check('report_conservation.'+r['query_id'],sum(r['buckets'].values())==r['total'] and len(r['event_keys'])==r['count'] and len(set(r['event_keys']))==r['count'] and all(r['start_date']<=d<r['end_date'] for d in r['buckets']))
 for mode,policy,scope,snap in itertools.product(['iana','fixed'],POL,scopes,['partial','final']):
  g=lambda w:R[mode,policy,scope,snap,w];label=str((mode,policy,scope,snap));a,b,c=[g(w) for w in ['prevday','day','twodays']]
  check('adjacent_partition.'+label,a['total']+b['total']==c['total'] and set(a['event_keys']).isdisjoint(b['event_keys']) and set(a['event_keys'])|set(b['event_keys'])==set(c['event_keys']))
  l,r,u,i=[g(w) for w in ['left','right','union','intersection']]
  check('inclusion_exclusion.'+label,l['total']+r['total']==u['total']+i['total'] and set(l['event_keys'])|set(r['event_keys'])==set(u['event_keys']) and set(l['event_keys'])&set(r['event_keys'])==set(i['event_keys']))
  check('nested_windows.'+label,set(g('day')['event_keys'])<=set(g('week')['event_keys'])<=set(g('month')['event_keys'])<=set(g('quarter')['event_keys']) and g('day')['total']<=g('week')['total']<=g('month')['total']<=g('quarter')['total'])
  bad=[]
  for wa,wb in itertools.combinations(WINDOWS,2):
   x,y=g(wa),g(wb);lo=max(x['start_date'],y['start_date']);hi=min(x['end_date'],y['end_date'])
   for d in set(x['buckets'])|set(y['buckets']):
    if lo<=d<hi and x['buckets'].get(d,0)!=y['buckets'].get(d,0):bad.append({'windows':[wa,wb],'date':d})
  check('common_daily_buckets.'+label,not bad,{'mismatches':bad})
  w=g('universe');check('universe_covers_ledger.'+label,w['total']==w['canonical_ledger_total'] and w['count']==w['canonical_ledger_count'])
 for mode,scope,snap in itertools.product(['iana','fixed'],scopes,['partial','final']):
  rows=[R[mode,p,scope,snap,'universe'] for p in POL];check('all_bases_conserve_universe.'+str((mode,scope,snap)),len({r['total'] for r in rows})==1 and all(r['event_keys']==rows[0]['event_keys'] for r in rows))
 for mode,policy,scope,w in itertools.product(['iana','fixed'],POL,scopes,list(WINDOWS)+['universe']):
  a,b=R[mode,policy,scope,'partial',w],R[mode,policy,scope,'final',w];check('snapshot_monotonic.'+str((mode,policy,scope,w)),set(a['event_keys'])<=set(b['event_keys']) and a['total']<=b['total'])
 if scopes==['A','B','*']:
  for mode,policy,snap,w in itertools.product(['iana','fixed'],POL,['partial','final'],list(WINDOWS)+['universe']):
   a,b,c=[R[mode,policy,t,snap,w] for t in scopes];check('tenant_scope_partition.'+str((mode,policy,snap,w)),a['total']+b['total']==c['total'] and set(a['event_keys']).isdisjoint(b['event_keys']) and set(a['event_keys'])|set(b['event_keys'])==set(c['event_keys']))
 return R
def evaluate(case,originals,deliveries,boundaries,zname,end,scopes,tzroot,oracle,global_assertions):
 case.mkdir(parents=True);sid=case.name;events=[{k:e[k] for k in EF} for e in deliveries];n=len(events);cut=max(1,min(n-1,int(n*.7)));checks=[]
 def check(name,condition,detail=None):checks.append({'scenario':sid,'name':name,'passed':bool(condition),'detail':detail})
 jl(case/'original_truth.jsonl',[{'original_index':i,**e} for i,e in enumerate(originals)]);jl(case/'all_deliveries.jsonl',deliveries);js(case/'midnight_boundaries.json',boundaries);tsv(case/'events.tsv',EF,events)
 ledger=Ledger();receipts=[]
 for e in events:
  receipts.append(ledger.ingest(e))
  if e['seq']==cut:js(case/'checkpoint.json',ledger.dump())
 js(case/'final_ledger.json',ledger.dump());tsv(case/'python_receipts.tsv',RF,receipts)
 queries,metadata=queries_for(sid,zname,end,tzroot,cut,n,scopes);tsv(case/'queries.tsv',QF,queries);jl(case/'query_metadata.jsonl',[{'query_id':k,**v} for k,v in metadata.items()])
 reports=[report(q,ledger,tzroot,metadata[q['query_id']]) for q in queries];jl(case/'python_reports_complete.jsonl',reports);tsv(case/'python_reports.tsv',PF,[compact(r) for r in reports])
 check('truth_unique_count',len(ledger.rows)==len(originals));check('truth_tokens_conserved',sum(e['tokens'] for e in originals)==sum(e['tokens'] for e in ledger.rows.values()))
 truth={(e['tenant'],e['event_id']):e for e in originals};check('truth_immutable_bindings',all(all(truth[k][f]==e[f] for f in BIND+['ingested_us']) for k,e in ledger.rows.items()))
 runs=defaultdict(set);attempts=defaultdict(set)
 for e in originals:runs[e['tenant'],e['run_id']].add(e['run_started_us']);attempts[e['tenant'],e['attempt_id']].add((e['run_id'],e['attempt_started_us']))
 check('stable_run_identity',all(len(v)==1 for v in runs.values()));check('stable_attempt_identity',all(len(v)==1 for v in attempts.values()))
 command([sys.executable,str(Path(__file__).resolve()),'--resume-helper',str(case/'events.tsv'),str(case/'checkpoint.json'),str(case/'resumed_receipts.tsv')],case,case/'restart_process')
 receipt_ints=['seq','accepted_seq','canonical_ingested_us','unique_count','unique_tokens','duplicate_deliveries','conflicting_deliveries'];resumed=readtsv(case/'resumed_receipts.tsv',receipt_ints)
 check('fresh_process_resume_receipts',resumed==[r for r in receipts if r['seq']>cut],{'checkpoint_seq':cut,'suffix_receipts':len(resumed)});check('fresh_process_resume_state',json.loads((case/'resumed_receipts.final_state.json').read_text())==ledger.dump())
 cp=json.loads((case/'checkpoint.json').read_text());replay=dict(cp['accepted'][0]);replay.update(seq=cut+1,ingested_us=replay['ingested_us']+100*DAY);retained=Ledger.restore(cp).ingest(replay);lost=Ledger().ingest(replay)
 js(case/'restart_lost_history_negative_control.json',{'input':replay,'restored':retained,'lost':lost,'additional_tokens_if_prefix_total_retained_without_identity_history':replay['tokens']});check('lost_history_negative_control_detected',retained['status']=='duplicate' and lost['status']=='accepted')
 env=os.environ.copy();env['TZDIR']=str(tzroot);command([str(oracle),str(case/'events.tsv'),str(case/'queries.tsv'),str(case/'oracle_reports.tsv'),str(case/'oracle_receipts.tsv')],case,case/'oracle_process',env)
 oreports=readtsv(case/'oracle_reports.tsv',['total','count']);oreceipts=readtsv(case/'oracle_receipts.tsv',receipt_ints);lookup={r['query_id']:r for r in oreports};comparisons=[{'query_id':r['query_id'],'equal':compact(r)==lookup.get(r['query_id']),'python':compact(r),'cpp_oracle':lookup.get(r['query_id'])} for r in reports]
 jl(case/'oracle_comparisons_complete.jsonl',comparisons);rc=[{'seq':a.get('seq',b.get('seq')),'equal':a==b,'python':a,'cpp_oracle':b} for a,b in itertools.zip_longest(receipts,oreceipts,fillvalue={})];jl(case/'receipt_comparisons_complete.jsonl',rc)
 check('oracle_query_count',len(reports)==len(oreports));check('independent_oracle_all_queries',all(c['equal'] for c in comparisons),{'queries':len(comparisons),'mismatches':sum(not c['equal'] for c in comparisons)});check('independent_oracle_all_receipts',receipts==oreceipts,{'receipts':len(receipts)})
 R=metamorphic(reports,scopes,check);differences=[]
 for policy,scope,snap,w in itertools.product(POL,scopes,['partial','final'],list(WINDOWS)+['universe']):
  a,b=R['iana',policy,scope,snap,w],R['fixed',policy,scope,snap,w]
  differences.append({'policy':policy,'tenant':scope,'snapshot':snap,'window':w,'iana_query':a['query_id'],'fixed_query':b['query_id'],'same_total':a['total']==b['total'],'same_ids':a['event_keys']==b['event_keys'],'same_buckets':a['buckets']==b['buckets'],'iana_total':a['total'],'fixed_total':b['total'],'delta_fixed_minus_iana':b['total']-a['total'],'iana_only':sorted(set(a['event_keys'])-set(b['event_keys'])),'fixed_only':sorted(set(b['event_keys'])-set(a['event_keys'])),'iana_buckets':a['buckets'],'fixed_buckets':b['buckets']})
 jl(case/'iana_fixed_comparisons_complete.jsonl',differences)
 z=zone(zname,tzroot);d=date.fromisoformat(end);lo=midnight(d-timedelta(days=2),z);mid=midnight(d-timedelta(days=1),z);hi=midnight(d,z);atmid=[e for e in ledger.rows.values() if e['consumed_us']==mid]
 js(case/'closed_endpoint_negative_control.json',{'lo':lo,'mid':mid,'hi':hi,'double_counted_event_keys':[key(e) for e in atmid],'double_counted_tokens':sum(e['tokens'] for e in atmid),'left_closed_tokens':sum(e['tokens'] for e in ledger.rows.values() if lo<=e['consumed_us']<=mid),'right_closed_tokens':sum(e['tokens'] for e in ledger.rows.values() if mid<=e['consumed_us']<=hi),'note':'Closed intervals also include outer upper endpoint; canonical queries are half open.'})
 rawsum=sum(e['tokens'] for e in events);truthsum=sum(e['tokens'] for e in originals)
 js(case/'raw_vs_canonical_conservation.json',{'raw_delivery_tokens':rawsum,'original_truth_tokens':truthsum,'canonical_accepted_tokens':sum(e['tokens'] for e in ledger.rows.values()),'duplicates':ledger.duplicates,'conflicts':ledger.conflicts,'raw_is_transport_quantity_not_unique_consumption':True})
 if sid=='literal':
  check('literal_consumed_40_60',R['iana','consumed','literal','final','prevday']['total']==40 and R['iana','consumed','literal','final','day']['total']==60);check('literal_run_100_0',R['iana','run_start','literal','final','prevday']['total']==100 and R['iana','run_start','literal','final','day']['total']==0)
 if sid=='resume':
  check('resume_new_day_70',R['iana','consumed','resume','final','day']['total']==70 and R['iana','attempt_start','resume','final','day']['total']==70 and R['iana','run_start','resume','final','day']['total']==0);check('resume_total_170',R['iana','consumed','resume','final','universe']['total']==170 and ledger.duplicates==1)
 jl(case/'assertions_complete.jsonl',checks);global_assertions.extend(checks)
 s={'scenario':sid,'zone':zname,'anchor_exclusive':end,'unique_events':len(originals),'deliveries':n,'duplicates':ledger.duplicates,'conflicts':ledger.conflicts,'truth_tokens':truthsum,'raw_delivery_tokens':rawsum,'queries':len(queries),'core_queries':sum(r['window']!='universe' for r in reports),'oracle_query_mismatches':sum(not c['equal'] for c in comparisons),'oracle_receipt_mismatches':sum(not c['equal'] for c in rc),'assertions':len(checks),'failed_assertions':sum(not c['passed'] for c in checks),'iana_fixed_total_differences':sum(not c['same_total'] for c in differences),'iana_fixed_id_differences':sum(not c['same_ids'] for c in differences),'iana_fixed_bucket_differences':sum(not c['same_buckets'] for c in differences),'provisional_reports':sum(r['provisional_due_to_conflict'] for r in reports),'closed_boundary_duplicate_tokens':sum(e['tokens'] for e in atmid)}
 js(case/'summary.json',s);return s
def resume_helper(args):
 events=readtsv(args[0],['seq','run_started_us','attempt_started_us','consumed_us','ingested_us','tokens']);cp=json.loads(Path(args[1]).read_text());ledger=Ledger.restore(cp);suffix=[ledger.ingest(e) for e in events if e['seq']>cp['last_seq']];p=Path(args[2]);tsv(p,RF,suffix);js(p.with_suffix('.final_state.json'),ledger.dump());print(json.dumps({'restored_seq':cp['last_seq'],'suffix':len(suffix),'final_seq':ledger.last_seq},sort_keys=True))
def run(out,oracle,source):
 out=out.resolve();oracle=oracle.resolve()
 if out.exists():raise RuntimeError('Refusing existing output directory '+str(out))
 out.mkdir(parents=True);tzroot,meta=pin_tzdb(out,source)
 js(out/'version.json',{'schema':VERSION,'seed':SEED,'python':sys.version,'platform':platform.platform(),'oracle_binary_sha256':digest(oracle),'source_sha256':digest(Path(__file__)),'tzdb_version':meta['version'],'run_scope':'synthetic isolated offline','identity_policy':'first accepted immutable tenant,event_id; conflict quarantine and provisional totals','timestamp_unit':'integer UTC microseconds; exact timedelta arithmetic','window_policy':'half-open UTC bounds from local civil midnight','oracle_method':'per-event libc civil date membership; same pinned TZif'})
 assertions=[];summaries=[]
 for i,(sid,zn,end) in enumerate(SCENARIOS):
  original,deliveries,bounds=generate(sid,zn,end,tzroot,SEED+i);s=evaluate(out/'cases'/sid,original,deliveries,bounds,zn,end,['A','B','*'],tzroot,oracle,assertions);summaries.append(s);print(json.dumps(s,sort_keys=True),flush=True)
 for sid in ['literal','resume']:
  original,deliveries,bounds=witness(sid,tzroot);s=evaluate(out/'cases'/sid,original,deliveries,bounds,'America/Sao_Paulo','2026-12-16',[sid,'*'],tzroot,oracle,assertions);summaries.append(s);print(json.dumps(s,sort_keys=True),flush=True)
 b=midnight(date(2026,12,15),zone('America/Sao_Paulo',tzroot));histories=[]
 for before in range(101):
  events=[{'event_id':'t%03d'%i,'tokens':1,'consumed_us':b-1000+i if i<before else b+1000+i} for i in range(100)];histories.append({'history_id':'same_aggregate_%03d'%before,'run_started_us':b-HOUR,'run_total':100,'day_before_tokens':before,'day_after_tokens':100-before,'events':events})
 jl(out/'nonidentifiability_all_101_histories.jsonl',histories);assertions.append({'scenario':'nonidentifiability','name':'same_aggregate_101_daily_histories','passed':len({h['run_total'] for h in histories})==1 and len({h['day_before_tokens'] for h in histories})==101,'detail':{'histories':101,'literal_token_events':10100}});jl(out/'assertions_complete.jsonl',assertions)
 result={'schema':VERSION,'scenario_count':13,'witness_corpora':2,'core_query_count':sum(s['core_queries'] for s in summaries[:13]),'total_queries':sum(s['queries'] for s in summaries),'all_deliveries':sum(s['deliveries'] for s in summaries),'unique_events':sum(s['unique_events'] for s in summaries),'unique_tokens':sum(s['truth_tokens'] for s in summaries),'duplicate_deliveries':sum(s['duplicates'] for s in summaries),'conflict_deliveries':sum(s['conflicts'] for s in summaries),'oracle_query_mismatches':sum(s['oracle_query_mismatches'] for s in summaries),'oracle_receipt_mismatches':sum(s['oracle_receipt_mismatches'] for s in summaries),'assertions':len(assertions),'failed_assertions':sum(not a['passed'] for a in assertions),'nonidentifiability_histories':101,'case_summaries':summaries,'limitations':['Synthetic telemetry; no production DeerFlow, billing, model or X9/GPU execution.','Same pinned tzdb shared by independent algorithms; no independent historical-rule validation.','First-accepted ledger totals become provisional after conflicts.','Directed correlated cases; counts are not probabilistic reliability estimates.']}
 js(out/'SUMMARY.json',result);tsv(out/'case_summary.tsv',list(summaries[0]),summaries);js(out/'DATA_MANIFEST.json',{'schema':VERSION+'.manifest','files':[{'path':str(p.relative_to(out)),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(out.rglob('*')) if p.is_file()]});print(json.dumps({'TOTAL':result},sort_keys=True),flush=True)
 return 1 if result['failed_assertions'] or result['oracle_query_mismatches'] or result['oracle_receipt_mismatches'] else 0
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='--resume-helper':resume_helper(sys.argv[2:]);raise SystemExit(0)
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--oracle',type=Path,required=True);p.add_argument('--tz-source');a=p.parse_args();raise SystemExit(run(a.out,a.oracle,a.tz_source))
