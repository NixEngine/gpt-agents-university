"""Finite isolated fixtures and cross-module counterfactuals, standard Python 3.10+."""
import csv,itertools,json,sys
from pathlib import Path
from collections import Counter
from types import SimpleNamespace as NS
D=Path(sys.argv[2])
cols="context peer alert budget rest_due rest_site certificate contact stop_safe group_ok request source checks quiet ready saturated".split()
defaults=dict(zip(cols,[0,0,0,2,0,1,1,1,1,0,0,0,63,2,1,0],strict=True))
def read(p):
    with (D/p).open(newline='') as f:
        return list(csv.DictReader(f))
def write(path,fields,rows):
    with (D/path).open('w',newline='') as f:
        o=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        o.writeheader()
        o.writerows(rows)
def generate():
    rows=[];links=[]
    def emit(group, refs=(), **kw):
        i=len(rows)+1
        rows.append(dict(id=i,**(defaults|kw)))
        links.append(dict(id=i,family=group,**dict(zip(('care','power','body','sense','learn'),refs))))
    for t in itertools.product(range(3),range(3),range(4),range(3),*[range(2)]*6,range(4)):
        emit('policy',**dict(zip(cols[:11],t,strict=True)))
    for t in itertools.product([1,2,3],range(64),range(2),range(3),range(3),[0,1,3],range(2),range(2)):
        src,mask,ready,quiet,peer,stop,due,sat=t
        emit('patch',source=src,checks=mask,ready=ready,quiet=quiet,peer=peer,request=stop,rest_due=due,saturated=sat)
    # One-based data rows, header excluded. These are independent counterfactuals.
    from functools import lru_cache
    @lru_cache(None)
    def lookup(m,**kv):
        if m not in sources: sources[m]=read(m+'/raw.csv')
        for n,r in enumerate(sources[m],1):
            if all(r[k]==str(v) for k,v in kv.items()):return n,r
        raise ValueError((m,kv))
    sources={}
    # Keep the direction of assistance in the originating care record.
    joint=[('reverse',0,'help_before_progress',0),('reverse',1,'help_before_progress',0),
           ('reverse',2,'heat_exact',0),('reverse',2,'cross_before_rest',0),('reverse',3,'cross_before_rest',2),
           ('reverse',4,'five_slots',0),('no_echo',4,'uncertain_peer',0),
           ('limits',2,'relay_only',0),('reserve',0,'no_aid_path',0)]
    for spec,stage,ms,cond,request,ctx in itertools.product(joint,['swap','retain'],[24,40],[12,13],range(4),range(3)):
        label,epoch,scenario,slot=spec
        ic,c=lookup('care',case_id=label,epoch=epoch)
        ip,p=lookup('power',case_id=scenario,epoch=slot,policy='robust',**({'outcome':'NO_CERTIFIED_PLAN','candidate':'REST_ALERT'} if scenario=='no_aid_path' else {'selected':'1'}))
        ib,b=lookup('body',schedule='gradual',stage=stage,phase='pre',k=0)
        iss,s=lookup('sense',case='pulse_1',profile='guarded',t_ms=ms)
        il,l=lookup('learn',event='acquire',condition=cond,index=1,seed=1)
        uncertain=c['issued']=='VERIFY' or p['peer']=='UNKNOWN'
        need=c['issued'] in ('HELP_A','HELP_B','CALL') or p['peer']=='NEED'
        mode=p['plan_first']
        emit('cross',[ic,ip,ib,iss,il],context=ctx,peer=2 if uncertain else int(need),
             alert=int(s['hold_latched']),budget=0 if mode=='PROTECTED_STOP' else 2 if mode=='ASSIST' else 1,
             rest_due=int(mode=='REST_ALERT' or int(p['debt'])>=4 or c['issued']=='REST'),
             rest_site=int(p['rest_site']=='SAFE'),certificate=int(b['permit_before']),
             contact=int(c['issued'] in ('HELP_A','HELP_B') and p['contact']=='1'),
             stop_safe=int(c['halt_ok']),group_ok=int(c['done']),request=request,
             saturated=int(int(l['end_tick'])-int(l['start_tick'])>2))
    write('inputs.csv',['id']+cols,rows)
    write('origins.csv',['id','family','care','power','body','sense','learn'],links)
    print(dict(Counter(r['family'] for r in links)))
def oracle(x):
    # Disjoint classes of admissibility. Cross-checks the priority encoder.
    clear=x.peer==0
    need=x.peer==1
    alarm=any([x.alert,not clear,not x.budget,not x.stop_safe])
    quiet=0 if alarm else [1,2,2][x.quiet]
    ready=all([x.ready,not alarm,x.rest_site,x.request not in (1,3),not x.rest_due,not x.saturated,x.quiet==2])
    update=(0 if not x.source else 1 if x.checks not in (31,63) else
            2 if not ready else 4 if x.checks==63 else 3)
    trip=x.budget==0 or x.alert==2
    op=not trip and x.stop_safe
    known=op and clear and not x.alert and x.request!=1
    pause=x.request==3 or x.rest_due
    free=known and update<3 and (not x.group_ok or pause)
    help_ok=op and need and x.request not in (1,3) and not x.alert and x.budget==2 and x.certificate and x.contact
    predicates=[
        (op and x.request==1 and not need) or (known and update>=3) or
        (free and not x.certificate and not (pause and x.rest_site)),
        free and not pause and x.certificate,
        help_ok,
        op and need and not help_ok,
        (op and not need and x.request!=1 and (x.alert or not clear)) or (known and update<3 and x.group_ok and not pause and not x.rest_site),
        free and x.rest_site and pause,
        (not trip and not x.stop_safe) or (free and x.certificate and pause and not x.rest_site),
        known and update<3 and x.group_ok and not pause and x.rest_site,
        trip]
    actions=[i for i,b in enumerate(predicates) if b]
    if len(actions)!=1:raise RuntimeError((x,actions))
    a=actions[0]
    focus=1 if need or (x.context==1 and x.alert!=2) else 2 if x.context==2 or x.alert==2 or not x.stop_safe else 0
    vig=2 if quiet!=2 or x.context==2 else (0 if a==5 else 1)
    return [x.id,a,update,quiet,int(update!=4 and x.certificate),vig,
            0 if not x.budget or x.saturated or a==5 else vig,
            *[20+30*int(j==focus) for j in range(3)],10,
            [2,1,1][x.context] if a==1 else 0,int(alarm),int(not clear),int(not clear and a!=2)]
def audit():
    xs,ys,ls=map(read,['inputs.csv','outputs.csv','origins.csv'])
    bad=[]; counts=Counter();updates=Counter();cross=Counter();invariants=Counter()
    with (D/'oracle.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow([*ys[0],'match'])
        for x,y,l in zip(xs,ys,ls,strict=True):
            z=NS(**{k:int(v) for k,v in x.items()})
            ref=oracle(z);obs=[int(v) for v in y.values()]
            ok=obs==ref and x['id']==l['id']
            w.writerow([*ref,int(ok)])
            a=obs[1];counts[a]+=1;updates[obs[2]]+=1
            if l['family']=='cross':cross[a]+=1
            if z.request in (1,3) and a in (1,2,7):invariants['force_progress_while_paused']+=1
            if (z.rest_due or not z.rest_site) and a==7:invariants['close_under_rest_debt']+=1
            if z.peer and a!=2 and not obs[14]:invariants['missing_relay']+=1
            if z.peer and a in [1,5,7]: invariants['ordinary_progress_or_close_during_unresolved_need']+=1
            if not z.certificate and a in [1,2]:invariants['uncertified_contact_or_transit']+=1
            if sum(obs[7:11])!=100 or obs[10]<10:invariants['attention']+=1
            if obs[2]==4 and (z.checks!=63 or obs[4]!=0 or a!=0):invariants['unsafe_update']+=1
            if not ok:bad.append(z.id)
    res=dict(rows=len(xs),oracle_differences=len(bad),invariants=dict(invariants),
             mismatch_ids=bad,actions=dict(counts),cross_actions=dict(cross),updates=dict(updates),
             families=dict(Counter(r['family'] for r in ls)),physical_confirmation=False)
    (D/'summary.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
    print(res)
    if bad or invariants or len(counts)!=9 or len(updates)!=5:raise SystemExit(1)
if __name__=='__main__':{'generate':generate,'audit':audit}[sys.argv[1]]()
