"""Non-deterioration of expected incident loss. Same audited worlds and batches."""
from experiment import OUT,top,check,ci,write
from route import Exchange,poly,pooled,bands
from audited import P,WEIGHTS,REPS,get_amounts
import numpy as np
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat

def one(rep,emp=False):
    r=np.random.default_rng((81500 if emp else 71500)+rep)
    k=r.binomial(5000,P);center=(k+1)/5002
    lower,upper=bands(k,5000)
    qdraw=r.random((256,2));rate=np.array([.50,.90])
    lo,hi=bands((qdraw[:64]<rate).sum(axis=0),64)
    samples=[(mon,len(mon)//6,min(4,len(mon)//12)) for mon in get_amounts()] if emp else [(None,8,4)]*50
    result=defaultdict(list)
    for j,(payments,K,M) in enumerate(samples):
        n=48 if payments is None else len(payments)
        L=np.clip(8500*np.exp(.95*r.normal(size=n)),800,75000) if payments is None else payments
        t=r.choice(len(P),n,p=WEIGHTS)
        h,c=r.random((2,n))<np.array([.60,.25])[:,None]
        p,ph,pl,pu=P[t],center[t],lower[t],upper[t]
        y=r.random(n)<p; z=r.random(n)
        for setting in (['main','half','double','no_delay'] if emp else ['main','half','double','no_delay','k4','k12','rare']):
            a=65.+(0 if setting=='no_delay' else 260)*c+40*(~h)
            a*=dict(half=.5,double=2.).get(setting,1.)
            m,kk=(M,K) if setting not in ('k4','k12') else (M,int(setting[1:]))
            # Translate the incidence surface and its bounds by a known factor for the rare scenario.
            factor=.1 if setting=='rare' else 1.
            b=top(ph*L,kk)
            obj=Exchange(b,c,h,a,pl*factor,pu*factor,L,m)
            score=obj.scores(lo,hi);security=score-obj.cost_saving
            truth=p*factor*L*rate[h.astype(int)]
            for delta in [0,25,100,1.e20]:
                q=np.where(security>=-delta-1.e-9,score,-np.inf)
                x,margin=obj.choose(q)
                check(b,x,c,m)
                recover=truth[x].sum()-truth[b].sum()
                fee=a[b].sum()-a[x].sum()
                if ((lower<=P)&(P<=upper)).all() and ((lo<=rate)&(rate<=hi)).all():
                    assert recover>=-delta-1.e-6 and recover+fee>=margin-1.e-6
                result[setting,delta].append([recover+fee,recover,fee,(x!=b).any(),recover< -1.e-7,margin])
    rows=[]
    for (s,k),data in result.items():
        stats=dict(zip(['gain','avoided','cost','changed','security_harm','margin'],np.mean(data,axis=0)))
        rows.append(dict(rep=rep,design='payments' if emp else 'generated',setting=s,delta=k if k<1e10 else 'free')|stats)
    return rows

def main():
    rows=[];summary=[]
    with ProcessPoolExecutor(4) as pool:
        for emp in [False,True]:rows+=sum(pool.map(one,range(REPS),repeat(emp)),[])
    write('guard_worlds.csv',rows)
    groups=defaultdict(list)
    for r in rows:groups[r['design'],r['setting'],r['delta']].append(r)
    for (ds,sc,d),rr in groups.items():
        z=dict(design=ds,setting=sc,delta=d)
        for name in ['gain','avoided','cost','changed','security_harm','margin','difference']:
            vals=[x['gain']-y['gain'] for x,y in zip(rr,groups[ds,sc,'free'])] if name=='difference' else [x[name] for x in rr]
            for tag,v in zip(['','_lo','_hi'],ci(vals)):z[name+tag]=v
        summary.append(z)
        if sc=='main' or d in (0,'free'): print(ds,sc,d,*(round(z[m],4) for m in ['gain','avoided','cost','changed','security_harm','margin','difference','difference_lo','difference_hi']))
    write('guard.csv',summary)
if __name__=='__main__':main()
