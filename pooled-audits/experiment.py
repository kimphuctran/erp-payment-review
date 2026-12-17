"""Supplier-payment integrity. Fully synthetic, offline, defensive decision research."""
from pathlib import Path
import csv, json, os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
from itertools import combinations
from functools import lru_cache
import numpy as np
from scipy.special import expit
from scipy.stats import t
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,average_precision_score

OUT=Path(__file__).resolve().parent/'results'
N,K,M,R,D=48,8,4,40,100
GAMMA=1.
BASE_SEED=361600
SCENARIOS={'stable':(.50,.90),'flat':(.70,.70),'reversed':(.90,.50)}
GRID=[0,.25,.5,.75,1,1.25,1.5,2,2.5,3,4,6,8]

def write(file,rows):
    with open(OUT/file,'w',newline='',encoding='utf8') as f:
        c=csv.DictWriter(f,fieldnames=rows[0].keys()); c.writeheader();c.writerows(rows)

def top(x,k):
    b=np.zeros(len(x),bool);b[np.argsort(-x,kind='stable')[:k]]=True
    return b

@lru_cache(None)
def plans(m,protect=True):
    # Out ordinary, out critical, in ordinary, in critical. Zero plan comes first.
    return np.array([(s-j,j,s-h,h) for s in range(m+1) for j in range(s+1)
                     for h in range(s+1) if not protect or h<=j],int)

def frontier(b,c,v,w,m=M,protect=True):
    """For every threshold and exchange count, solve the nominal support subproblem."""
    lam=np.unique(np.r_[0.,w])
    penalty=np.maximum(w[None,:]-lam[:,None],0)
    counts=plans(m,protect)
    groups=[b&~c,b&c,~b&~c,~b&c]
    counts=counts[(counts<=np.array([g.sum() for g in groups])).all(axis=1)]
    order=[]; table=np.zeros((len(lam),len(counts)))
    for i,mask in enumerate(groups):
        ix=np.flatnonzero(mask)
        score=(1 if i>=2 else -1)*v[ix][None,:]-penalty[:,ix]
        rank=np.argsort(-score,axis=1,kind='stable')[:,:m]
        order.append(ix[rank])
        sums=np.c_[np.zeros(len(lam)),np.cumsum(np.take_along_axis(score,rank,axis=1),axis=1)]
        table+=sums[:,counts[:,i]]
    return lam,counts,table,order

def choose(b,f,gamma):
    lam,counts,table,order=f
    val=table-lam[:,None]*gamma
    # Ties at zero keep the incumbent. Plan counts ordered by turnover.
    j=int(np.argmax(val.max(axis=0))); u=int(val[:,j].argmax())
    x=b.copy()
    if val[u,j] > 1e-8:
        for i,k in enumerate(counts[j]):
            x[order[i][u,:k]]=i>=2
    return x

def stop(f):
    lam,_,table,_=f
    F=table.max(axis=1)
    if F[0]>1.e-8:return float('inf')
    return max(0.,max(F[1:]/lam[1:],default=0.))

def cert(b,x,v,w,gamma=GAMMA):
    change=b^x
    nominal=float(v[x&~b].sum()-v[b&~x].sum())
    a=np.sort(w[change])[::-1]; k=int(gamma)
    fee=float(a[:k].sum()+(gamma-k)*(a[k] if k<len(a) else 0))
    return nominal-fee

def generate(r,n):
    z=r.normal(size=n)
    a,d,h,c=r.random((4,n))<np.array([.22,.16,.60,.25])[:,None]
    u=r.normal(size=n)
    loss=np.clip(8500*np.exp(.95*u),800,75000)
    p=expit(-4.3+.95*z+1.25*a+1.1*d+.25*u+.75*a*d)
    y=r.random(n)<p
    obs=r.random(n)
    X=np.column_stack([z,a,d,u])
    cost=65+260*c+40*(~h)
    return X,h,c,loss,cost,p,y,obs

def learn(r):
    X,h,c,L,cost,p,y,o=generate(r,16000)
    lr=LogisticRegression(C=1.,tol=1.e-9,max_iter=500).fit(X,y)
    q=np.array([((o[y&(h==j)]<(.50,.90)[j]).sum()+1)/((y&(h==j)).sum()+2) for j in range(2)])
    X,_,_,_,_,_,y,_=generate(r,6000)
    cal=LogisticRegression(C=1e6,tol=1.e-9,max_iter=500).fit(lr.decision_function(X)[:,None],y)
    return lr,cal,q

def check(b,x,c,m=M):
    assert x.sum()==b.sum() and (x&~b).sum()<=m and (x&c).sum()<=(b&c).sum()

def evaluate(rep):
    r=np.random.default_rng(BASE_SEED+rep)
    lr,cal,q=learn(r)
    X,H,C,L,A,P,Y,U=generate(r,N*D)
    phat=cal.predict_proba(lr.decision_function(X)[:,None])[:,1]
    diagnostic=dict(rep=rep,prevalence=Y.mean(),roc=roc_auc_score(Y,phat),ap=average_precision_score(Y,phat),
        brier=np.mean((phat-Y)**2),q0=q[0],q1=q[1],mean_p=phat.mean(),
        intercept=float(lr.intercept_[0]),slope=float(cal.coef_[0,0]),shift=float(cal.intercept_[0]))
    diagnostic.update({'coef'+str(i):float(z) for i,z in enumerate(lr.coef_[0])})
    logs=[]; grid=[]; examples=[]
    for day in range(D):
        ph,h,c,l,a,p,y,u=[t[day*N:(day+1)*N] for t in (phat,H,C,L,A,P,Y,U)]
        prior=ph*l
        b=top(prior,K)
        s=ph*q[h.astype(int)]
        v=s*l-a
        w=np.where(h,.25,.60)*np.minimum(s,1-s)*l
        f=frontier(b,c,v,w)
        candidates={g:choose(b,f,g) for g in GRID}
        joint=candidates[GAMMA]
        threshold=stop(f)
        one=choose(b,frontier(b,c,v,w,1),GAMMA)
        uncon=choose(b,frontier(b,c,v,w,protect=False),GAMMA)
        # Compare absolute robust value of the list, ignoring shared incumbent terms.
        # For each lambda rank v-(w-lambda)+ and subtract Gamma*lambda.
        lam,counts,table,order=f
        absf=frontier_absolute(b,c,v,w)
        absolute=choose(b,absf,GAMMA)
        policies={'incumbent':b,'probability':choose(b,frontier(b,c,ph,np.zeros(N)),0),
                  'nominal':candidates[0],'joint':joint,'one':one,'box':candidates[8],
                  'absolute':absolute,'unprotected':uncon}
        for name,x in policies.items():
            if name!='unprotected':check(b,x,c)
        if rep==0:
            examples.append([dict(id=i+1,p=ph[i],q=q[int(h[i])],critical=bool(c[i]),loss=l[i],cost=int(a[i]),high=bool(h[i]),
                                  incumbent=bool(b[i]),value=v[i],width=w[i],joint=bool(joint[i]),nominal=bool(candidates[0][i])) for i in range(N)])
        for scen,rates in SCENARIOS.items():
            qtrue=np.where(h,rates[1],rates[0])
            truth=p*l*qtrue-a
            measured=(y&(u<qtrue))*l-a
            base_loss=p@l-truth[b].sum()
            base_real=y@l-measured[b].sum()
            oracle=choose(b,frontier(b,c,truth,np.zeros(N)),0)
            for name,x in {**policies,'oracle':oracle}.items():
                gain=truth[x].sum()-truth[b].sum()
                model=cert(b,x,v,w)
                real=measured[x].sum()-measured[b].sum()
                change=b^x
                resid=np.abs(truth[change]-v[change])/np.maximum(w[change],1e-14)
                cover=resid.sum()<=GAMMA+1e-10
                assert not cover or gain>=model-1.e-6
                logs.append(dict(rep=rep,batch=day,scenario=scen,policy=name,
                    cost=base_loss-gain,gain=gain,realised=real,real_cost=base_real-real,
                    cert=model,swaps=int((x&~b).sum()),critical=int((x&c).sum()),
                    missed=float((p*l).sum()-(p*qtrue*l)[x].sum()),burden=a[x].sum(),
                    harmful=int(gain< -1.e-7),changed=int(change.any()),negative=int(model< -1.e-7),
                    covered=int(cover),violated=int(gain<model-1.e-7),over=int((x&c).sum()>(b&c).sum()),
                    caught=int(y[x].sum()),total=int(y.sum())))
            if scen=='stable':
                for g,x in candidates.items():
                    val=cert(b,x,v,w,g)
                    assert val>=-1e-6 and abs(val-(table-lam[:,None]*g).max())<1.e-6
                    grid.append(dict(rep=rep,batch=day,gamma=g,gain=truth[x].sum()-truth[b].sum(),
                        cert=val,swaps=int((x&~b).sum()),changed=int((x!=b).any()),
                        joint_only=int((x!=b).any() and np.array_equal(one,b)) if g==GAMMA else 0,
                        finite=int(np.isfinite(threshold)),stop=threshold))
    return logs,grid,diagnostic,examples

def frontier_absolute(b,c,v,w,m=M):
    # Retained rows incur the uncertainty penalty. Removing an incumbent recovers its penalty.
    lam=np.unique(np.r_[0.,w])
    penalty=np.maximum(w[None,:]-lam[:,None],0)
    counts=plans(m)
    groups=[b&~c,b&c,~b&~c,~b&c]
    counts=counts[(counts<=np.array([g.sum() for g in groups])).all(axis=1)]
    order=[]; table=np.zeros((len(lam),len(counts)))
    for i,mask in enumerate(groups):
        ix=np.flatnonzero(mask)
        score=(1 if i>=2 else -1)*(v[ix][None,:]-penalty[:,ix])
        rank=np.argsort(-score,axis=1,kind='stable')[:,:m]
        order.append(ix[rank])
        sums=np.c_[np.zeros(len(lam)),np.cumsum(np.take_along_axis(score,rank,axis=1),axis=1)]
        table+=sums[:,counts[:,i]]
    # shift by a common constant to allow choose() to accept any winning list
    return lam,counts,table-penalty[:,b].sum(axis=1)[:,None]+w.sum()+1,order

def ci(z):
    z=np.asarray(z)
    half=t.ppf(.975,len(z)-1)*z.std(ddof=1)/np.sqrt(len(z))
    return z.mean(),z.mean()-half,z.mean()+half

def summarize(rows,keys,metrics):
    groups={}
    for row in rows:
        key=tuple(row[k] for k in keys)
        groups.setdefault(key,{}).setdefault(row['rep'],[]).append([row[m] for m in metrics])
    sums=[]; runs=[]
    for key,reps in groups.items():
        data=np.array([np.mean(val,axis=0) for val in reps.values()])
        sums.append(dict(zip(keys,key)))
        for rep,y in zip(reps,data):
            runs.append(dict(zip(keys,key))|{'rep':rep}|dict(zip(metrics,y)))
        for j,m in enumerate(metrics):
            for suf,val in zip(['','_lo','_hi'],ci(data[:,j])):
                sums[-1][m+suf]=float(val)
    return sums,runs

def main():
    OUT.mkdir(exist_ok=True)
    records=[]; grid=[]; diagnostics=[]
    for rep in range(R):
        log,g,d,e=evaluate(rep)
        if rep==0:
            (OUT/'example_batches.json').write_text(json.dumps(e,default=float,separators=(',',':')))
        records.extend(log);grid.extend(g);diagnostics.append(d)
    s,runs=summarize(records,['scenario','policy'],list(records[0])[4:])
    g,curves=summarize(grid,['gamma'],['gain','cert','swaps','changed','joint_only','finite'])
    write('summary.csv',s);write('replications.csv',runs)
    write('sensitivity.csv',g);write('curves_by_rep.csv',curves);write('diagnostics.csv',diagnostics)
    write('stopping.csv',[z for z in grid if z['gamma']==1.])
    print('Independent worlds:',R,'batches:',R*D)
    for z in s:
        print(z['scenario'],z['policy'],*(round(z[j],3) for j in ['cost','gain','gain_lo','gain_hi','realised','realised_lo','realised_hi','swaps','cert','harmful','negative','violated','covered','over']))
    for z in g:print(*(round(z[j],3) for j in ['gamma','gain','cert','swaps','changed','joint_only','finite']))
    print({k:np.mean([z[k] for z in diagnostics]) for k in diagnostics[0]})

if __name__=='__main__':main()
