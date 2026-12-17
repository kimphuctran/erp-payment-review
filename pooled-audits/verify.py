"""Small cases, exhaustive feasible lists and independent value calculations."""
from experiment import cert,frontier,frontier_absolute,choose,stop,check
import numpy as np
from itertools import combinations

def verify():
    r=np.random.default_rng(8642); tests=0
    for it in range(160):
        n=int(r.integers(3,10)); k=int(r.integers(0,n+1))
        m=int(r.integers(0,5))
        b=np.arange(n)<k;c=r.random(n)<.45
        v=r.integers(-20,25,n).astype(float);w=r.integers(0,16,n).astype(float)
        lists=[]
        for ids in combinations(range(n),k):
            x=np.zeros(n,bool);x[list(ids)]=True
            if (c&x).sum()<=(c&b).sum() and (x&~b).sum()<=m:lists.append(x)
        f=frontier(b,c,v,w,m);fa=frontier_absolute(b,c,v,w,m)
        cut=stop(f)
        G=[0,.25,.5,1,1.3,1.95,2,2.5,4,8]
        if np.isfinite(cut):G.extend([cut,max(0,cut-1.e-4),cut+1.e-4])
        for gamma in G:
            x=choose(b,f,gamma);check(b,x,c,m)
            best=max(cert(b,l,v,w,gamma) for l in lists)
            assert abs(cert(b,x,v,w,gamma)-best)<1.e-7
            assert (best>1.e-7)==(gamma<cut-1.e-8)
            a=choose(b,fa,gamma)
            empty=np.zeros(n,bool)
            assert abs(cert(empty,a,v,w,gamma)-max(cert(empty,l,v,w,gamma) for l in lists))<1.e-7
            tests+=1
    # A joint move passes despite the absence of a defensible single replacement.
    b=np.array([1,1,0,0],bool);c=np.zeros(4,bool)
    v=np.array([20.,20.,27.,27.]);w=np.ones(4)*10
    f=frontier(b,c,v,w,2)
    assert np.array_equal(choose(b,frontier(b,c,v,w,1),1),b)
    assert cert(b,choose(b,f,1),v,w,1)==4 and abs(stop(f)-1.4)<1.e-9
    print('PASS:',tests,'exhaustive comparisons per objective plus the joint-replacement example.')
if __name__=='__main__':verify()
