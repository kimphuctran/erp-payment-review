"""Shared incident probabilities. All feasible lists solved by mixed integer programming."""
from experiment import top,check,ci,write
from audited import P,WEIGHTS,REPS,get_amounts
from route import Exchange,bands
from common_tiers import tier_floor
from itertools import product,combinations
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
from scipy.optimize import milp,Bounds,LinearConstraint
from collections import defaultdict
import warnings
import numpy as np
warnings.filterwarnings('ignore',message="Unrecognized options detected.*threads")
def model(b,c,a,m,parts,delta):
    # Binary variables indicate a change. The remaining variables are route supports.
    n=len(b); H=len(parts); s=1.-2*b
    r=3+sum(len(v) for v in parts)+1
    A=np.zeros((r,n+H)); A[0,:n]=s;A[1,:n]=~b;A[2,:n]=s*c
    hi=np.zeros(r);lo=np.full(r,-np.inf);hi[1]=m;lo[0]=0
    j=3
    for g,mat in enumerate(parts):
        idx=slice(j,j+len(mat));A[idx,:n]=-mat;A[idx,n+g]=1;j+=len(mat)
    A[-1,n:]=-1;hi[-1]=delta
    cost=np.r_[s*a,-np.ones(H)]
    res=milp(cost,integrality=np.r_[np.ones(n),np.zeros(H)],bounds=Bounds(
        np.r_[np.zeros(n),np.full(H,-np.inf)],np.r_[np.ones(n),np.full(H,np.inf)]),
        constraints=LinearConstraint(A,lo,hi),options={'mip_rel_gap':0.,'threads':1})
    if not res.success:raise RuntimeError(res.message)
    y=res.x[:n]>.5
    x=b^y
    security=sum((v@y).min() for v in parts)
    value=security-(s*a)@y
    assert abs(value+res.fun)<1e-4 and security>=-delta-1.e-5,(value,res.fun,security,delta)
    check(b,x,c,m)
    return (x,value) if value>1.e-7 else (b,0.)

def surface(b,L,t,h,lower,upper,lo,hi):
    Pvert=np.array(list(product(*zip(lower,upper))))[:,t]
    Qvert=np.array(list(product(*zip(lo,hi))))[:,h.astype(int)]
    return ((Pvert[:,None]*Qvert[None,:]).reshape(-1,len(L))*((1.-2*b)*L))

def generated(rep,emp=False):
    r=np.random.default_rng((81500 if emp else 71500)+rep)
    k=r.binomial(5000,P);center=(k+1)/5002
    lower,upper=bands(k,5000)
    qdraw=r.random((256,2));rate=np.array([.50,.90])
    lo,hi=bands((qdraw[:64]<rate).sum(axis=0),64)
    samples=[(mon,len(mon)//6,min(4,len(mon)//12)) for mon in get_amounts()] if emp else [(None,8,4)]*50
    for j,(payments,K,M) in enumerate(samples):
        n=48 if payments is None else len(payments)
        L=np.clip(8500*np.exp(.95*r.normal(size=n)),800,75000) if payments is None else payments
        t=r.choice(len(P),n,p=WEIGHTS)
        h,c=r.random((2,n))<np.array([.60,.25])[:,None]
        r.random((2,n))
        yield j,L,t,h,c,center,lower,upper,lo,hi,K,M,qdraw

def trial(i):
    emp=i>=REPS;rep=i%REPS
    out=[]
    for j,L,t,h,c,center,lower,upper,lo,hi,K,M,qdraw in generated(rep,emp):
        a=65.+260*c+40*(~h)
        b=top(center[t]*L,K)
        obj=Exchange(b,c,h,a,lower[t],upper[t],L,M)
        floors=tier_floor(obj,t,L,h,lower,upper,lo,hi)
        nominal=P[t]*L*np.where(h,.9,.5)
        for D in (0,np.inf):
            pre,prem=obj.choose(np.where(floors>=-D-1e-9,floors+obj.cost_saving,-np.inf))
            start=perf_counter()
            surf=surface(b,L,t,h,lower,upper,lo,hi)
            x,margin=model(b,c,a,M,[surf],D)
            ms=(perf_counter()-start)*1000
            assert margin>=prem-1e-5
            if margin<prem+1e-6:x=pre; margin=prem
            f=a[b].sum()-a[x].sum()
            H=nominal[x].sum()-nominal[b].sum()
            G=f+H
            assert G>=margin-1e-5 and H>=-D-1e-5
            out.append(dict(design='public' if emp else 'generated',rep=rep,batch=j,D=0 if D==0 else 'free',
                            prefix_gain=(nominal-a)[pre].sum()-(nominal-a)[b].sum(),prefix_floor=prem,
                            improved=int(margin>prem+1e-6),changed=int((b!=x).any()),gain=G,security=H,
                            harm=int(H< -1e-6),floor=margin,ms=ms))
    return out

def summary(rows):
    by=defaultdict(list)
    for r in rows:by[r['design'],r['D']].append(r)
    result=[]
    for (design,D),rr in by.items():
        w=defaultdict(list)
        for r in rr:w[r['rep']].append(r)
        z=dict(design=design,D=D,N=len(rr))
        for key in ['gain','security','floor','prefix_gain','prefix_floor','difference']:
            values=[np.mean([r[key] if key!='difference' else r['gain']-r['prefix_gain'] for r in rows]) for rows in w.values()]
            for tag,v in zip(['','_lo','_hi'],ci(values)):z[key+tag]=v
        for key in ['improved','changed','harm']:z[key]=sum(r[key] for r in rr)
        z['median_ms']=np.median([r['ms'] for r in rr])
        print(design,D,*(round(z[key],4) for key in ['gain','gain_lo','gain_hi','security','floor','prefix_gain','prefix_floor','difference','difference_lo','difference_hi','improved','changed','harm','median_ms']))
        result.append(z)
    write('exact_summary.csv',result)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:
        rows=sum(pool.map(trial,range(2*REPS)),[])
    write('exact_tier.csv',rows)
    summary(rows)
