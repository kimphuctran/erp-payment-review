"""Additional sensitivity test. Exact support over a shared tier parameter vector.
Optimization is restricted to the same prefix candidates as the main study.
"""
from experiment import OUT,top,check,ci,write
from audited import P,WEIGHTS,REPS,get_amounts
from route import Exchange,bands
from concurrent.futures import ProcessPoolExecutor
from itertools import product,repeat
import numpy as np
from collections import defaultdict

def tier_floor(tree,t,L,h,lower,upper,lo,hi):
    # For each fixed response endpoint pair, minimize in each tier separately.
    flow=np.zeros((len(tree.counts),2,len(lower)))
    for g,idx in enumerate(tree.indices):
        if not len(idx):continue
        z=np.zeros((len(idx)+1,len(lower)))
        z[np.arange(1,len(idx)+1),t[idx]]=L[idx]*(1 if g>=4 else -1)
        flow[:,(g%4)//2]+=z.cumsum(axis=0)[tree.counts[:,g]]
    values=[]
    for q,r in product((lo[0],hi[0]),(lo[1],hi[1])):
        x=q*flow[:,0]+r*flow[:,1]
        values.append(np.minimum(lower*x,upper*x).sum(axis=1))
    return np.min(values,axis=0)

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
        a=65.+260*c+40*(~h)
        p,ph,pl,pu=P[t],center[t],lower[t],upper[t]
        y=r.random(n)<p; z=r.random(n)
        b=top(ph*L,K)
        obj=Exchange(b,c,h,a,pl,pu,L,M)
        main=obj.scores(lo,hi)-obj.cost_saving
        common=tier_floor(obj,t,L,h,lower,upper,lo,hi)
        assert np.min(common-main)>-1e-6
        truth=p*L*rate[h.astype(int)]
        for delta in [0,1e20]:
            score=common+obj.cost_saving
            x,margin=obj.choose(np.where(common>=-delta-1e-9,score,-np.inf))
            check(b,x,c,M)
            recover=truth[x].sum()-truth[b].sum()
            fee=a[b].sum()-a[x].sum()
            if ((lower<=P)&(P<=upper)).all() and ((lo<=rate)&(rate<=hi)).all():
                assert recover>=-delta-1e-6 and recover+fee>=margin-1e-6
            assert margin>=np.max(np.where(main>=-delta-1e-9,main+obj.cost_saving,-np.inf))-1e-6
            if rep==0 and j<3:
                # Check the selected action by direct enumeration of all 128 vertices.
                d=x.astype(float)-b.astype(float)
                v=min(np.sum(d*L*np.array(pi)[t]*np.array(q)[h.astype(int)])
                    for pi in product(*zip(lower,upper)) for q in product(*zip(lo,hi)))
                assert abs(v+fee-margin)<1e-6
            result[delta].append([recover+fee,recover,fee,(x!=b).any(),recover< -1.e-7,margin])
    rows=[]
    for k,data in result.items():
        stats=dict(zip(['gain','avoided','cost','changed','security_harm','margin'],np.mean(data,axis=0)))
        rows.append(dict(rep=rep,design='payments' if emp else 'generated',delta=k if k<1e10 else 'free')|stats)
    return rows

def main():
    import csv
    rows=[];summary=[]
    with ProcessPoolExecutor(4) as pool:
        for emp in [False,True]:rows+=sum(pool.map(one,range(REPS),repeat(emp)),[])
    write('common_worlds.csv',rows)
    with (OUT/'guard_worlds.csv').open() as f:
        baseline={(x['design'],x['delta'],int(x['rep'])):float(x['gain']) for x in csv.DictReader(f) if x['setting']=='main'}
    groups=defaultdict(list)
    for r in rows:groups[r['design'],r['delta']].append(r)
    for (ds,d),rr in groups.items():
        z=dict(design=ds,delta=d)
        for name in ['gain','avoided','cost','changed','security_harm','margin','difference']:
            vals=[x['gain']-baseline[ds,str(d),x['rep']] for x in rr] if name=='difference' else [x[name] for x in rr]
            for tag,v in zip(['','_lo','_hi'],ci(vals)):z[name+tag]=v
        summary.append(z)
        print(ds,d,*(round(z[m],5) for m in ['gain','gain_lo','gain_hi','avoided','cost','changed','security_harm','margin','difference','difference_lo','difference_hi']))
    write('common.csv',summary)
if __name__=='__main__':main()
