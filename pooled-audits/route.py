"""Exact route-aware revision. Indices 0/1 are verification channels.
A slot has additive cost, constant in each (channel, criticality) group.
"""
from functools import lru_cache
import numpy as np
from scipy.stats import beta

def bands(success,n,alpha=.05,number=7):
    """Bonferroni simultaneous two-sided Clopper-Pearson limits."""
    k=np.asarray(success)
    d=alpha/(2*number)
    return (np.where(k==0,0,beta.ppf(d,k,n-k+1)),
            np.where(k==n,1,beta.ppf(1-d,k+1,n-k)))

@lru_cache(None)
def compositions(k):
    return [(u,v,w,k-u-v-w) for u in range(k+1)
            for v in range(k+1-u) for w in range(k+1-u-v)]

@lru_cache(None)
def templates(m):
    return np.array([a+b for s in range(m+1) for a in compositions(s) for b in compositions(s)
                     if b[1]+b[3]<=a[1]+a[3]],int)

def worst(e,f,lo,hi,d=0.):
    """Minimize over a common q in each interval and clipped local deviations.
    e and f respectively hold added and removed exposure, by route.
    """
    assert 0<=d<=.5
    if d==0:return np.minimum((e-f)*lo,(e-f)*hi)
    # Convex piecewise linear minimum: q = d or 1-d projected to [lo,hi].
    z=np.clip(np.where(e>=f,d,1-d),lo,hi)
    return np.maximum(0,z-d)*e-np.minimum(1,z+d)*f

class Exchange:
    def __init__(self,b,c,h,cost,pl,pu,L,cap):
        self.b=b
        self.groups=b.astype(int)*0+(~b).astype(int)*4+2*h.astype(int)+c.astype(int)
        # Exits use the highest plausible exposure, entries the lowest.
        expo=L*np.where(b,pu,pl)
        group=[np.flatnonzero(self.groups==g) for g in range(8)]
        t=templates(cap)
        counts=t[(t<=np.array([len(x) for x in group])).all(axis=1)]
        self.counts=counts
        self.indices=[]
        amounts=[]; net=np.zeros(len(counts))
        for g,ix in enumerate(group):
            if len(ix):
                assert np.ptp(cost[ix])<1e-8, 'cost must be constant within each group'
                net+=(1 if g<4 else -1)*counts[:,g]*cost[ix[0]]
            order=ix[np.argsort((1 if g<4 else -1)*expo[ix],kind='stable')[:cap]]
            self.indices.append(order)
            amounts.append(np.r_[0,np.cumsum(expo[order])][counts[:,g]])
        self.cost_saving=net
        self.exits=np.column_stack(amounts[:4])
        self.entries=np.column_stack(amounts[4:])
        self.turn=counts[:,:4].sum(axis=1)
        self.f=np.column_stack([amounts[0]+amounts[1],amounts[2]+amounts[3]])
        self.e=np.column_stack([amounts[4]+amounts[5],amounts[6]+amounts[7]])

    def scores(self,lo,hi,d=0.,independent=False):
        if independent:
            value=self.e*np.maximum(0,lo-d)-self.f*np.minimum(1,hi+d)
        else:
            value=worst(self.e,self.f,lo,hi,d)
        return value.sum(axis=1)+self.cost_saving

    def choose(self,values,m=None):
        j=int(np.argmax(values if m is None else np.where(self.turn<=m,values,-np.inf)))
        if values[j]<1.e-8:j=0
        x=self.b.copy()
        for g,r in enumerate(self.counts[j]):
            x[self.indices[g][:r]]=g>=4
        return x, float(values[j])

def values(x,b,h,cost,L,pl,pu):
    e=np.bincount(h[~b&x].astype(int),weights=(pl*L)[~b&x],minlength=2)
    f=np.bincount(h[b&~x].astype(int),weights=(pu*L)[b&~x],minlength=2)
    return e,f,cost[b&~x].sum()-cost[~b&x].sum()

def bound(x,b,h,cost,L,pl,pu,lo,hi,d=0.):
    e,f,a=values(x,b,h,cost,L,pl,pu)
    return worst(e,f,lo,hi,d).sum()+a

def tolerance(x,b,h,cost,L,pl,pu,lo,hi):
    """Unclipped lower bound for allowable common maximum deviation."""
    e,f,a=values(x,b,h,cost,L,pl,pu)
    return (worst(e,f,lo,hi).sum()+a)/(e+f).sum() if np.any(b!=x) else np.nan


def poly(lo,hi,gap=1.,w=.25):
    """Vertices of the pooled rate region for ordinary and critical cases."""
    A=np.array([[1.,0.],[-1.,0.],[0.,1.],[0.,-1.],[1-w,w],[w-1,-w],[-1.,1.],[1.,-1.]])
    rhs=np.array([1.,0.,1.,0.,hi,-lo,gap,gap])
    corners=[]
    for i in range(len(A)):
        for j in range(i):
            det=A[i,0]*A[j,1]-A[i,1]*A[j,0]
            if abs(det)<1e-14:continue
            u=np.array([(rhs[i]*A[j,1]-rhs[j]*A[i,1])/det,
                        (A[i,0]*rhs[j]-A[j,0]*rhs[i])/det])
            if (A@u<=rhs+1e-11).all():corners.append(np.clip(u,0,1))
    return np.array(corners)

def balance(tree):
    return tree.entries-tree.exits

def pooled(tree,regions):
    B=balance(tree)
    return tree.cost_saving+sum(np.min(B[:,2*h:2*h+2]@regions[h].T,axis=1) for h in range(2))

def stratified(tree,lo,hi):
    B=balance(tree)
    return tree.cost_saving+np.minimum(B*lo,B*hi).sum(axis=1)
