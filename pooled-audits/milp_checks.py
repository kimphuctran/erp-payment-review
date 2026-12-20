"""Independent enumeration, linear programming and route-count benchmarks."""
from exact_tier import model,surface
from route import Exchange,poly,pooled
from robustness import mixture
from experiment import top,write
from time import perf_counter
from scipy.optimize import linprog
from itertools import combinations
import numpy as np
def parts(b,h,c,L,pl,pu,reg):
    v=L*np.where(b,-pu,pl)
    return [V[:,c.astype(int)]*(h==j)*v for j,V in enumerate(reg)]
def sample(r,n,H,m,K):
    h=r.integers(0,H,n)
    c=r.random(n)<.25
    a=65.+260*c+40*(h%2==0)
    L=np.clip(8500*np.exp(.95*r.normal(size=n)),800,75000)
    p=r.choice([.005,.015,.04,.10,.24],n)
    l,u=p*.85,p*1.15
    lo=np.where(np.arange(H)%2==0,.37,.76)
    reg=[poly(x,x+.17,.20) for x in lo]
    b=top(p*L,K)
    return b,h,c,L,l,u,reg,a
def brute(b,c,a,m,P,D):
    best=0.
    for ix in combinations(range(len(b)),int(b.sum())):
        x=np.zeros(len(b),bool);x[list(ix)]=True
        if sum(x&~b)>m or sum(x&c)>sum(b&c):continue
        w=sum(np.min(p@(b^x)) for p in P)
        if w>=-D-1e-8:best=max(best,w+sum(a[b])-sum(a[x]))
    return best
def main():
    r=np.random.default_rng(86409)
    for k in range(120):
        n=int(r.integers(4,11));K=int(r.integers(1,n));M=int(r.integers(1,5));H=2+k%3
        b,h,c,L,l,u,reg,a=sample(r,n,H,M,K)
        t=r.integers(0,3,n)
        surf=surface(b,L,t,h,np.array([.03,.10,.20]),np.array([.07,.15,.25]),np.linspace(.2,.8,H),np.linspace(.3,.9,H))
        for pp in [parts(b,h,c,L,l,u,reg),[surf]]:
            for D in (0,np.inf):
                x,v=model(b,c,a,M,pp,D)
                assert abs(v-brute(b,c,a,M,pp,D))<1e-5
        w,v=sorted(r.random(2));l,u=sorted(r.random(2));gap=r.random()
        pts=mixture(l,u,gap,w,v)
        for objective in r.normal(size=(4,2)):
            best=np.inf
            for sign in [1,-1]:
                a,b=(w,v) if sign==1 else (v,w)
                lp=linprog(objective,A_ub=[[1-a,a],[b-1,-b],[-sign,sign],[sign,-sign]],b_ub=[u,-l,gap,0],bounds=(0,1))
                if lp.success:best=min(best,lp.fun)
            assert abs(best-(pts@objective).min())<1.e-7
    print('PASS 480 global optimization checks and 480 independent uncertain-mixture LP checks')
    measurements=[]
    for n,H,M in [(48,2,4),(48,4,4),(48,8,4),(96,4,8),(96,8,8),(192,8,12)]:
        lat=[]
        for j in range(23):
            b,h,c,L,l,u,reg,a=sample(r,n,H,M,n//6)
            tic=perf_counter()
            _,v=model(b,c,a,M,parts(b,h,c,L,l,u,reg),0)
            elapsed=1000*(perf_counter()-tic)
            if j>=3:lat.append(elapsed)
            if H==2:
                rr=Exchange(b,c,h.astype(bool),a,l,u,L,M)
                vs=pooled(rr,reg)
                assert abs(v-np.max(np.where(vs-rr.cost_saving>=-1.e-8,vs,-np.inf)))<1.e-5
        measurements.append(dict(n=n,H=H,M=M,median_ms=np.median(lat),p95_ms=np.percentile(lat,95)))
        print(measurements[-1])
    write('milp_runtime.csv',measurements)
if __name__=='__main__':main()
