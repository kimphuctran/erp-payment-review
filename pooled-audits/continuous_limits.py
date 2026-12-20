"""Independent likelihood calibration with a simultaneous score envelope. Python 3.12."""
from experiment import generate,learn,BASE_SEED,top,check,ci,write
from route import Exchange,bands
from robustness import pick
from scipy.special import expit
from scipy.optimize import brentq
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict

def design(X,interaction=True):
    return np.column_stack((np.ones(len(X)),X,X[:,1]*X[:,2])) if interaction else np.column_stack((np.ones(len(X)),X))

def fit(X,y):
    # Newton fit on the independent reference records. The envelope retains the residual gradient.
    beta=np.zeros(X.shape[1])
    for step in range(60):
        prob=expit(X@beta)
        gradient=X.T@(prob-y)
        information=(X.T*(prob*(1-prob)))@X
        if np.max(abs(gradient))<1e-8:return beta,information,gradient
        beta-=np.linalg.solve(information,gradient)
    raise RuntimeError("No reliable fit. Use vacuous limits.")

def envelope(X,y,pilot,T,error=.05*5/7):
    # Valid for a correctly specified fixed logistic feature map with independent outcomes.
    def loss(b):
        t=X@b
        return np.sum(np.logaddexp(0,t)-y*t)
    try:
        center,I,g=fit(X,y)
        inv=np.linalg.inv(I)
        norm=lambda x:np.sqrt(np.einsum('ij,ij->i',x@inv,x))
        a=max(norm(X));residual=np.sqrt(g@inv@g)
        c=loss(pilot)-loss(center)+np.log(1/error)
        f=lambda t:(np.expm1(-a*t)+a*t)/(a*a)-residual*t-c
        if a<=0 or c<=0 or f(1000)<=0:raise ValueError
        rad=brentq(f,0,1000)+1e-8
        delta=rad*norm(T)
        return expit(T@center-delta),expit(T@center+delta),rad,expit(T@center),rad*T@np.linalg.cholesky(inv)
    except (ValueError,np.linalg.LinAlgError,RuntimeError):
        return np.zeros(len(T)),np.ones(len(T)),np.inf,None,None

def add_pairs(b,x,margin,c,L,A,h,ql,qu,lo,hi,probs,W):
    # W rows are whitened features multiplied by the ellipsoid radius.
    i,j=np.where((~b)[:,None]&b[None,:]&(c[:,None]<=c[None,:]))
    if not len(i):return x,margin
    diff=(1-probs[i,None])*W[i]-(1-probs[j,None])*W[j]
    rho=probs[i]/probs[j]*np.exp(-np.linalg.norm(diff,axis=1)-np.sum(W[i]**2,axis=1)/8)
    def minscale(t,lb,ub):return np.where(t>=0,t*lb,t*ub)
    floor=np.full(len(i),np.inf)
    for r0 in (ql[0],qu[0]):
        for r1 in (ql[1],qu[1]):
            v=L*np.where(h,r1,r0)
            rect=v[i]*lo[i]-v[j]*hi[j]
            joint=minscale(v[i]*rho-v[j],lo[j],hi[j])
            floor=np.minimum(floor,np.maximum(rect,joint))
    net=floor+A[j]-A[i]
    best=np.argmax(np.where(floor>=0,net,-np.inf))
    if floor[best]>=0 and net[best]>margin+1e-8:
        x=b.copy();x[i[best]]=True;x[j[best]]=False
        return x,net[best]
    return x,margin


def rep_run(rep):
    rt=np.random.default_rng(BASE_SEED+rep)
    train,_,_,_,_,_,yt,_=generate(rt,16000)
    r=np.random.default_rng(BASE_SEED+rep)
    lr,cal,_=learn(r)
    X,h,c,L,A,p,_,_=generate(r,4800)
    pred=lambda z:cal.predict_proba(lr.decision_function(z)[:,None])[:,1]
    ph=pred(X)
    Xr,_,_,_,_,_,yr,_=generate(np.random.default_rng(815700+rep),25000)
    pr=pred(Xr)
    qdraw=np.random.default_rng(76300+rep).random((64,2))
    hits=(qdraw<[.5,.9]).sum(axis=0)
    ql,qu=bands(hits,64)
    tests={}
    for n in [5,10,20]:
        grid=np.array([.01,.025,.06,.15])
        if n>=10:grid=np.sort(np.r_[grid,[.005,.0175,.0425,.105,.30]])
        if n==20:grid=np.sort(np.r_[grid,[.0025,.0075,.01375,.02125,.03375,.05125,.0825,.1275,.225,.45]])
        ref=np.digitize(pr,grid);t=np.digitize(ph,grid)
        N=np.bincount(ref,minlength=n);k=np.bincount(ref[yr],minlength=n)
        # Keep the original Bonferroni design for all band counts.
        ll,uu=bands(k,N,number=n+2)
        tests['bands'+str(n)]=(ll[t],uu[t],*bands(hits,64,number=n+2),(k/np.maximum(N,1))[t],0.)
    for full in (False,True):
        pilot=fit(design(train,full),yt)[0]
        lo,hi,rad,probs,W=envelope(design(Xr,full),yr,pilot,design(X,full))
        tests['full' if full else 'omit']=(lo,hi,ql,qu,np.zeros(len(X)),rad)
    tests["coupled"]=tests["full"]
    rows=[]
    for name,(lo,hi,lq,uq,mean,radius) in tests.items():
        stats=[];ein=[];eout=[]
        for j in range(100):
            z=slice(j*48,(j+1)*48)
            b=top(ph[z]*L[z],8)
            tree=Exchange(b,c[z],h[z],A[z],lo[z],hi[z],L[z],4)
            x,margin=pick(tree,lq,uq,0)
            if name=='coupled' and W is not None:
                x,margin=add_pairs(b,x,margin,c[z],L[z],A[z],h[z],lq,uq,lo[z],hi[z],probs[z],W[z])
            check(b,x,c[z],4)
            add=x&~b;rem=b&~x
            d=x.astype(float)-b
            H=d@(L[z]*p[z]*np.where(h[z],.9,.5));G=H-d@A[z]
            stats.append([G,H,margin,np.any(add),H< -1e-7,G< -1e-7,G<margin-1e-7])
            if name.startswith('bands'):
                ein.extend((p[z]-mean[z])[add]);eout.extend((p[z]-mean[z])[rem])
        rows.append(dict(rep=rep,method=name,radius=radius,individual_coverage=np.mean((lo<=p)&(p<=hi)),n_swaps=len(ein),
                         entry_residual=sum(ein),exit_residual=sum(eout))|dict(zip(['G','H','lower','changes','worse','harm','miss'],np.mean(stats,axis=0))))
    return rows

def main():
    with ProcessPoolExecutor(4) as ex:rows=sum(ex.map(rep_run,range(40)),[])
    write('score_worlds.csv',rows)
    agg=[]
    for name in dict.fromkeys(r['method'] for r in rows):
        rr=[r for r in rows if r['method']==name]
        d=dict(method=name)
        for k in ('G','H','lower','individual_coverage'):
            for tag,v in zip(['','_lo','_hi'],ci([r[k] for r in rr])):d[k+tag]=v
        for k in ('changes','worse','harm','miss'):d[k]=round(100*sum(r[k] for r in rr))
        for k in ('entry_residual','exit_residual'):d[k]=sum(r[k] for r in rr)/max(sum(r['n_swaps'] for r in rr),1) if name.startswith('bands') else ''
        print(name,*[(k,round(v,5)) for k,v in d.items() if isinstance(v,(float,int)) and not k.endswith(('_lo','_hi'))])
        agg.append(d)
    write('score_limits.csv',agg)
if __name__=='__main__':main()
