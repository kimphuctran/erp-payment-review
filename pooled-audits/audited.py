"""Audit-based simulations. All incident labels and response effects are synthetic."""
from experiment import OUT,top,check,frontier,choose,ci,write
from route import Exchange,values,bound,tolerance,bands
import numpy as np
from pathlib import Path
import csv
from collections import defaultdict

P=np.array([.005,.015,.04,.10,.24])
WEIGHTS=np.array([.38,.26,.18,.12,.06])
SC={'stable':np.array([.5,.9]),'equal':np.array([.7,.7]),'reversal':np.array([.9,.5])}
REPS=80
ROOT=Path(__file__).parent
def get_amounts():
    v=defaultdict(list)
    with (ROOT/'amounts.csv').open() as f:
        for x in csv.DictReader(f):v[x['month']].append(float(x['net_gbp']))
    assert sum(map(len,v.values()))==219
    return [np.array(v[key]) for key in sorted(v)]

def run_rep(rep, empirical=False):
    r=np.random.default_rng((81500 if empirical else 71500)+rep)
    k=r.binomial(5000,P);center=(k+1)/5002
    lower,upper=bands(k,5000)
    qdraw=r.random((256,2))
    arr=[]
    samples=[(mon,len(mon)//6,min(4,len(mon)//12)) for mon in get_amounts()] if empirical else [(None,8,4)]*50
    for j,(payments,K,M) in enumerate(samples):
        n=48 if payments is None else len(payments)
        L=np.clip(8500*np.exp(.95*r.normal(size=n)),800,75000) if payments is None else payments
        t=r.choice(len(P),n,p=WEIGHTS)
        h,c=r.random((2,n))<np.array([.60,.25])[:,None]
        a=65.+260*c+40*(~h)
        p,ph,pl,pu=P[t],center[t],lower[t],upper[t]
        y=r.random(n)<p
        z=r.random(n)
        b=top(ph*L,K)
        rr=Exchange(b,c,h,a,pl,pu,L,M)
        pp=Exchange(b,c,h,a,ph,ph,L,M)
        oo=Exchange(b,c,h,a,p,p,L,M)
        for scen,rates in SC.items():
            n_values=(64,) if (empirical or scen!='stable') else (16,64,256)
            for nq in n_values:
                kq=(qdraw[:nq]<rates).sum(axis=0)
                qhat=(kq+1)/(nq+2)
                lo,hi=bands(kq,nq)
                covered=bool(((lower<=P)&(P<=upper)).all() and ((lo<=rates)&(rates<=hi)).all())
                raw=pp.choose(pp.scores(qhat,qhat))[0]
                joint=rr.scores(lo,hi)
                x,floor=rr.choose(joint)
                row,rowfloor=rr.choose(rr.scores(lo,hi,independent=True))
                entry=bound(raw,b,h,a,L,pl,pu,lo,hi)
                sel={'plug':(raw,entry),'gate':(raw if entry>1.e-8 else b,max(0,entry)),
                     'separate':(row,rowfloor),'shared':(x,floor)}
                if nq==64:
                    y1,y2=rr.choose(joint,1)
                    sel['one']=(y1,y2)
                    sel['oracle']=(oo.choose(oo.scores(rates,rates))[0],np.nan)
                    prod=ph*qhat[h.astype(int)]
                    w=np.where(h,.25,.60)*L*np.minimum(prod,1-prod)
                    old=choose(b,frontier(b,c,prod*L-a,w,M),1.)
                    sel['budget']=(old,bound(old,b,h,a,L,pl,pu,lo,hi))
                    sel['buffer05']=rr.choose(rr.scores(lo,hi,.05))
                    sel['buffer30']=rr.choose(rr.scores(lo,hi,.30))
                    sel['buffer10']=rr.choose(rr.scores(lo,hi,.10))
                tests=[(scen,rates[h.astype(int)])]
                if not empirical and nq==64 and scen=='equal':
                    tests.append(('within',np.where(c,1.,.60)))
                if not empirical and nq==64 and scen=='stable':
                    tests.append(('stale',SC['reversal'][h.astype(int)]))
                for label,trueq in tests:
                    truth=p*L*trueq-a
                    sim=(y&(z<trueq))*L-a
                    for name,(u,score) in sel.items():
                        if label in ('within','stale') and name=='oracle':continue
                        check(b,u,c,M)
                        actual=truth[u].sum()-truth[b].sum()
                        paid=sim[u].sum()-sim[b].sum()
                        swap=int((b&~u).sum())
                        violation=actual<score-1.e-7 if np.isfinite(score) else False
                        if covered and (label==scen or (label=='within' and name=='buffer30')):
                            assert not violation,(name,rep,j,score,actual)
                        e,f,fee=values(u,b,h,a,L,pl,pu)
                        benefit=((hi-lo)*np.minimum(e,f)).sum()
                        radius=tolerance(u,b,h,a,L,pl,pu,lo,hi)
                        arr.append(dict(rep=rep,batch=j,design='payments' if empirical else 'generated',scenario=label,
                            audit=nq,policy=name,gain=actual,paid=paid,change=int(swap>0),swaps=swap,harm=int(actual< -1.e-7),
                            miss=int(violation),cover=int(covered),floor=score,credit=benefit,
                            fragile=int(score>1e-8 and score<=benefit+1e-8),tolerance=radius,
                            loss_increase=int((p*L*trueq)[u].sum()-(p*L*trueq)[b].sum() < -1e-7),recover=(p*L*trueq)[u].sum()-(p*L*trueq)[b].sum(),fees=fee,
                            nominal=float((ph*L*qhat[h.astype(int)]-a)@(u.astype(int)-b.astype(int)))))
    return arr

def main():
    from concurrent.futures import ProcessPoolExecutor
    import itertools
    by=[];stats=[];changes=[];front=[];sample=[];decisions=[]
    metrics=['gain','paid','change','swaps','harm','miss','cover','floor','credit','fragile','recover','fees','loss_increase']
    with ProcessPoolExecutor(4) as pool:
        for emp in [False,True]:
            for rep,rows in enumerate(pool.map(run_rep,range(REPS),itertools.repeat(emp))):
                if rep==0:sample.extend(rows)
                decisions.extend(v for v in rows if not emp and v["audit"]==64 and v["policy"] in ("shared","plug") and v["scenario"] in ("stable","stale","equal","within"))
                groups=defaultdict(list)
                for row in rows:
                    groups[row['design'],row['scenario'],row['audit'],row['policy']].append(row)
                for (ds,sc,nq,pol),vals in groups.items():
                    info=dict(design=ds,scenario=sc,audit=nq,policy=pol,rep=rep)
                    z=dict(zip(metrics,np.mean([[r[k] for k in metrics] for r in vals],axis=0)))
                    by.append(info|z)
                    if pol=='shared':
                        changes.extend([info|{'batch':v['batch'],'tolerance':v['tolerance'],'gain':v['gain'],'credit':v['credit'],'floor':v['floor']} for v in vals if v['change']])
                    if pol=='plug':
                        # A retrospective score threshold matched on revision count only.
                        # The counterfactual shares the same batches but can pick different lists.
                        n=int(sum(v['change'] for v in groups[ds,sc,nq,'shared']))
                        pick=sorted(vals,key=lambda v:-v['nominal'])[:n]
                        by.append(info|{'policy':'matched'}|{m:sum(r[m] for r in pick)/len(vals) if m!='cover' else z[m] for m in metrics})
    write("policy_inputs.csv",decisions)
    write('audit_worlds.csv',by);write('selected_lists.csv',changes);write('example_world.csv',sample)
    groups=defaultdict(list)
    keys=['design','scenario','audit','policy']
    for row in by:groups[tuple(row[q] for q in keys)].append(row)
    for k,worlds in groups.items():
        row=dict(zip(keys,k))
        for m in metrics:
            x=[u[m] for u in worlds]
            for tag,y in zip(['','_lo','_hi'],ci(x)):row[m+tag]=y
        stats.append(row)
        if k[-1]!='shared':
            other=groups[k[:3]+('shared',)]
            assert all(f['rep']==g['rep'] for f,g in zip(other,worlds))
            diff=dict(zip(keys,k))
            for m in ['gain','harm','change','paid','floor']:
                for tag,y in zip(['','_lo','_hi'],ci([f[m]-g[m] for f,g in zip(other,worlds)])):
                    diff[m+tag]=y
            front.append(diff)
    write('audit_stats.csv',stats);write('audit_paired.csv',front)
    for z in stats:
        if z['policy'] in ['shared','gate','plug','one','budget','separate','oracle','buffer10','buffer30','matched']:
            print(z['design'],z['scenario'],z['audit'],z['policy'],*(round(z[m],4) for m in ('gain','gain_lo','gain_hi','change','harm','miss','cover','floor','credit','fragile')))
if __name__=='__main__':main()

