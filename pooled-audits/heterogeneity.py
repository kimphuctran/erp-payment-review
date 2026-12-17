"""Partial identification and equal-count audit design in the same tiered worlds."""
from experiment import OUT,top,check,ci,write
from route import Exchange,poly,pooled,stratified,bands
from audited import P,WEIGHTS,REPS
import numpy as np
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

def one(rep):
    r=np.random.default_rng(71500+rep)
    k=r.binomial(5000,P);center=(k+1)/5002
    lower,upper=bands(k,5000)
    qdraw=r.random((256,2))
    lo,hi=bands((qdraw[:64]<.7).sum(axis=0),64)
    cols={g:[poly(l,u,g) for l,u in zip(lo,hi)] for g in (0.,.10,.20,.40,1.)}
    # Equal count of positives, different sampling scheme and allocation.
    rng=np.random.default_rng(99800+rep)
    split=rng.random((32,4))
    regimes={'same':np.full(4,.70),'critical':np.array([.60,1.,.60,1.]),'ordinary':np.array([.80,.40,.80,.40])}
    limits={s:bands((split<q).sum(axis=0),32,number=9) for s,q in regimes.items()}
    result=defaultdict(list)
    for j in range(50):
        L=np.clip(8500*np.exp(.95*r.normal(size=48)),800,75000)
        t=r.choice(len(P),48,p=WEIGHTS)
        h,c=r.random((2,48))<np.array([.60,.25])[:,None]
        a=65.+260*c+40*(~h)
        p,ph,pl,pu=P[t],center[t],lower[t],upper[t]
        y=r.random(48)<p; z=r.random(48)
        b=top(ph*L,8)
        rr=Exchange(b,c,h,a,pl,pu,L,4)
        scores={g:pooled(rr,R) for g,R in cols.items()}
        assert np.allclose(scores[0],rr.scores(lo,hi))
        assert np.all(np.diff(np.array(list(scores.values())),axis=0)<1.e-7)
        policies={str(g):rr.choose(v) for g,v in scores.items()}
        for s,q in regimes.items():
            low,high=limits[s]
            cut=stratified(rr,low,high)
            truth=p*L*q[2*h.astype(int)+c.astype(int)]-a
            observed=L*(y&(z<q[2*h.astype(int)+c.astype(int)]))-a
            for key,(x,score) in {**policies,'split':rr.choose(cut)}.items():
                check(b,x,c)
                delta=truth[x].sum()-truth[b].sum()
                actual=observed[x].sum()-observed[b].sum()
                if key=='split':covered=((low<=q)&(q<=high)).all()
                else:covered=((lo<=.7)&(.7<=hi)).all() and (s=='same' or float(key)>=.4)
                covered=bool(covered and ((lower<=P)&(P<=upper)).all())
                if covered:assert delta>=score-1.e-6
                result[s,key].append((delta,actual,(b!=x).any(),delta< -1.e-7,score,delta<score-1.e-7,covered,
                                      c[b].sum()-c[x].sum()))
    rows=[]
    for (s,key),data in result.items():
        stats=dict(zip(['gain','realised','changed','harm','margin','miss','covered','relief'],np.mean(data,axis=0)))
        rows.append(dict(rep=rep,scenario=s,method=key)|stats)
    return rows

def main():
    with ProcessPoolExecutor(4) as pool:
        rows=sum(pool.map(one,range(REPS)),[])
    write('heterogeneity_worlds.csv',rows)
    summary=[]
    for sc in ['same','critical','ordinary']:
        base=[r for r in rows if r['scenario']==sc and r['method']=='0.0']
        for k in ('0.0','0.1','0.2','0.4','1.0','split'):
            rr=[r for r in rows if r['scenario']==sc and r['method']==k]
            z=dict(scenario=sc,method=k)
            for name in ['gain','realised','changed','harm','margin','miss','covered','relief','paired']:
                vals=[x['gain']-y['gain'] for x,y in zip(rr,base)] if name=='paired' else [x[name] for x in rr]
                for tag,v in zip(['','_lo','_hi'],ci(vals)):z[name+tag]=v
            summary.append(z)
            print(sc,k,*(round(z[m],4) for m in ['gain','gain_lo','gain_hi','changed','harm','margin','miss','covered','relief','paired','paired_lo','paired_hi']))
    write('heterogeneity.csv',summary)
if __name__=='__main__':main()
