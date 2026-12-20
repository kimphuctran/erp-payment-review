"""Independent checks for the one-replacement bound and Table 7 contrasts.
Run from the replication folder after reproduce.py. No network is used.
"""
from experiment import OUT, ci, write
from continuous_limits import add_pairs
import numpy as np
from scipy.special import expit, log_expit
import csv

def directions(r,n,d):
    v=r.normal(size=(n,d))
    return v / np.linalg.norm(v,axis=1)[:,None] * r.uniform(size=(n,1))**(1/d)

def verify():
    rng=np.random.default_rng(907232)
    n=100000
    d=6
    zi,zj=rng.uniform(-9,6,(2,n))
    wi,wj=rng.normal(size=(2,n,d))
    u=directions(rng,n,d)
    shift=lambda w:np.sum(w*u,axis=1)
    actual=log_expit(zi+shift(wi))-log_expit(zj+shift(wj))
    contrast=expit(-zi)[:,None]*wi-expit(-zj)[:,None]*wj
    limit=log_expit(zi)-log_expit(zj)-np.linalg.norm(contrast,axis=1)-np.sum(wi*wi,axis=1)/8
    assert np.all(actual >= limit-1e-10)
    # Check the decision function against a direct evaluation of H and G for
    # interior parameter values and vertices of each route interval.
    passed=0
    for _ in range(250):
        z=rng.uniform(-7,1,24)
        W=rng.normal(scale=.25,size=(24,d))
        rad=np.linalg.norm(W,axis=1)
        b=np.arange(24)<5
        h=rng.integers(0,2,24).astype(bool)
        c=rng.random(24)<.25
        L=rng.uniform(100,30000,24)
        A=65+260*c+40*(~h)
        ql=rng.uniform(.25,.55,2)
        qu=ql+rng.uniform(.10,.40,2)
        x,m=add_pairs(b,b.copy(),0.,c,L,A,h,ql,qu,expit(z-rad),expit(z+rad),expit(z),W)
        if np.array_equal(b,x):
            assert m==0
            continue
        assert np.sum(b^x)==2 and sum(x)==sum(b) and sum(x&c)<=sum(b&c)
        v=directions(rng,256,d)
        p=expit(z[None,:]+v@W.T)
        q=rng.uniform(ql,qu,(256,2))
        q[:4]=[[a,e] for a in (ql[0],qu[0]) for e in (ql[1],qu[1])]
        delta=x.astype(int)-b
        H=(p*q[:,h.astype(int)])@(delta*L)
        assert np.min(H)>=-1e-8 and np.min(H-delta@A)>=m-1e-8
        passed+=1
    assert passed>0
    print('Random risk-ratio checks',n,'accepted lists checked',passed,'draws per accepted list',len(p))
    with (OUT/'score_worlds.csv').open(encoding='utf8') as f:
        records={(r['method'],int(r['rep'])):r for r in csv.DictReader(f)}
    v=lambda k,f:np.array([float(records[k,i][f]) for i in range(40)])
    m,lo,hi=ci(v('coupled','G')-v('full','G'))
    w=int(sum(v('coupled','changes')>0))
    assert round(m,2)==17.61 and w==30
    assert round(sum(v('bands5','worse'))*100)==477 and round(sum(v('bands5','changes'))*100)==1097
    assert round(sum(v('full','changes'))*100)==17 and round(sum(v('coupled','changes'))*100)==162
    assert not v('coupled','worse').any() and not v('coupled','miss').any()
    row=dict(difference=m,lower=lo,upper=hi,worlds_with_changes=w,
             ratio_checks=n,lists_checked=passed,draws_per_list=len(p))
    write('score_paired.csv',[row])
    print(row)
if __name__=='__main__':verify()
