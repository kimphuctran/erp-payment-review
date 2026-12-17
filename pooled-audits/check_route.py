"""Independent checks against every feasible list on small random instances."""
from experiment import OUT,write,check,top
from route import Exchange,poly,pooled,bands,stratified,worst
from itertools import combinations
from scipy.optimize import linprog
from time import perf_counter
import numpy as np

def verify():
    r=np.random.default_rng(411003)
    comparisons=0;lpcount=0;lists=0
    for case in range(250):
        n=int(r.integers(3,10));K=int(r.integers(0,n+1));m=int(r.integers(0,5))
        h,c=r.random((2,n))<.5
        a=3.+7*c+4*h
        L=r.integers(1,201,n).astype(float)
        pl=r.random(n)*.4;pu=pl+r.random(n)*.55
        b=top(r.random(n),K)
        lo=r.random(2)*.6;hi=lo+r.random(2)*.4
        gap=r.choice([0.,.1,.4,1.]);w=.25
        d=r.choice([0.,.1,.3,.5])
        tree=Exchange(b,c,h,a,pl,pu,L,m)
        reg=[poly(l,u,gap) for l,u in zip(lo,hi)]
        # Separate linear-program check of the vertex enumeration.
        for g in range(2):
            B=r.normal(size=2)
            v=linprog(B,A_ub=[[1-w,w],[w-1,-w],[1,-1],[-1,1]],
                      b_ub=[hi[g],-lo[g],gap,gap],bounds=(0,1),method='highs')
            assert v.success and np.isclose(v.fun,np.min(reg[g]@B),atol=1.e-8)
            lpcount+=1
        Ls=np.array([.1,.2,.3,.4]);Us=Ls+.33
        s=tree.scores(lo,hi)
        scores=[s,tree.scores(lo,hi,independent=True),tree.scores(lo,hi,d),
            pooled(tree,reg),stratified(tree,Ls,Us),np.where(s-tree.cost_saving>=-1.e-8,s,-np.inf)]
        test=np.full(len(scores),-np.inf)
        for ids in combinations(range(n),K):
            x=np.zeros(n,bool);x[list(ids)]=True
            if (c&x).sum()>(c&b).sum() or (x&~b).sum()>m:continue
            lists+=1
            q0,q1,buffer,pool,st=0.,0.,0.,0.,0.
            delta=(x.astype(int)-b.astype(int))
            expo=delta*L*np.where(b,pu,pl)
            fees=-delta@a
            for g in range(2):
                v0=expo[h==g]
                q0+=min(v0.sum()*lo[g],v0.sum()*hi[g])
                q1+=np.minimum(v0*lo[g],v0*hi[g]).sum()
                candidates=[lo[g],hi[g]]+[y for y in [d,1-d] if lo[g]<y<hi[g]]
                buffer+=min(np.sum(np.where(v0<0,v0*min(1,q+d),v0*max(0,q-d))) for q in candidates)
                bal=np.array([expo[(h==g)&(c==z)].sum() for z in range(2)])
                pool+=min(reg[g]@bal)
                st+=np.minimum(bal*Ls[2*g:2*g+2],bal*Us[2*g:2*g+2]).sum()
            test=np.maximum(test,fees+np.array([q0,q1,buffer,pool,st,q0 if q0>=-1.e-8 else -np.inf]))
        for true,y in zip(test,scores):
            x,v=tree.choose(y)
            check(b,x,c,m)
            assert abs(v-true)<1.e-6
            comparisons+=1
    print(f'PASS: {comparisons} optimizer comparisons, {lists} feasible lists, {lpcount} independent LP vertex checks.')
    for n in (1,5,50):
        l,u=bands(np.array([0,n]),n)
        assert l[0]==0 and u[1]==1 and np.all(l<=u)
    print('PASS: boundary counts for simultaneous exact intervals.')
def timing():
    r=np.random.default_rng(28);out=[]
    for n in [48,480,4800,48000]:
        for m in [2,4,6]:
            h,c=r.random((2,n))<.5
            l=r.random(n)*10000
            b=top(l,n//6)
            a=65.+260*c+40*h
            p=r.random(n)*.1
            lo=np.array([.25,.78]);hi=np.array([.65,.96])
            regions=[poly(x,y,.4) for x,y in zip(lo,hi)]
            ms=[]
            for iteration in range(35):
                start=perf_counter()
                obj=Exchange(b,c,h,a,p,p+.025,l,m)
                score=pooled(obj,regions)
                q=obj.choose(np.where(score-obj.cost_saving>=-1.e-9,score,-np.inf))
                if iteration>=5:ms.append((perf_counter()-start)*1000)
            out.append(dict(n=n,m=m,count=len(score),median_ms=np.median(ms),p95_ms=np.percentile(ms,95)))
    write('timing.csv',out)
if __name__=='__main__':verify();timing()
