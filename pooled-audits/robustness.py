"""Paired sensitivity experiments. All responses and incident labels are simulated."""
from experiment import ci,write,check,top,frontier,choose,learn,generate,BASE_SEED,OUT
from audited import P,WEIGHTS,REPS
from route import Exchange,poly,pooled,bands,stratified,bound
from exact_tier import generated
import csv
import numpy as np
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import beta

def mixture(l,u,g,wmin,wmax):
    """Union of two sign-restricted polygons projected to q. Return all vertices."""
    if wmin==wmax:return poly(l,u,g,wmin)
    points=[]
    for a,b in [(wmin,wmax),(wmax,wmin)]:
        sign=1 if a<b else -1
        A=np.array([[1.,0.],[-1.,0.],[0.,1.],[0.,-1.],[1-a,a],[b-1,-b],[-sign,sign],[sign,-sign]])
        rhs=np.array([1.,0.,1.,0.,u,-l,g,0])
        for i in range(len(A)):
            for j in range(i):
                ix=[i,j]
                if abs(np.linalg.det(A[ix]))<1e-12:continue
                q=np.linalg.solve(A[ix],rhs[ix])
                if np.all(A@q<=rhs+1e-10):points.append(q.clip(0,1))
    return np.array(points)

def results(rep,stats):
    rows=[]
    for key,v in stats.items():
        one=dict(zip(['design','case','rule'],key))
        d=dict(zip(['gain','security','changed','harm','miss','floor','worse','cost'],np.mean(v,axis=0)))
        rows.append(one|dict(rep=rep,n=len(v))|d)
    return rows

def record(stats,key,b,x,true,a,score,c,M):
    check(b,x,c,M)
    h=true[x].sum()-true[b].sum()
    f=a[b].sum()-a[x].sum()
    g=h+f
    stats[key].append((g,h,float((x!=b).any()),float(g< -1e-6),float(g<score-1.e-6),score,float(h< -1e-6),f))

def pick(obj,lo,hi,d):
    v=obj.scores(lo,hi)
    return obj.choose(np.where(v-obj.cost_saving>=-d-1e-10,v,-np.inf))
def trials(rep):
    stats=defaultdict(list)
    rare={};limited={}
    for factor in [.1,.01]:
        r=np.random.default_rng(152000+rep+int(factor*100000))
        k=r.binomial(5000,P*factor)
        rare[factor]=((k+1)/5002,*bands(k,5000))
        n=r.binomial(5000, float(P@WEIGHTS)*factor, size=2)
        limited[factor]=bands(r.binomial(n,[.50,.90]),n)
    def audit(qdraw,w):
        k=(qdraw[:64]<.70).sum(axis=0)
        out={}
        for num,l,u,g in [('exact',w,w,.40),('interval',max(0,w-.2),min(1,w+.2),.4),
                          ('unknown',0.,1.,.4),('equal',w,w,0.)]:
            out[num]=[mixture(low,high,g,l,u) for low,high in zip(*bands(k,64))]
        return out
    for j,L,t,h,c,center,lower,upper,lo,hi,K,M,qdraw in generated(rep,False):
        a=65.+260*c+40*(~h)
        if j==0:
            kk=(qdraw[:64]<[.5,.9]).sum(axis=0)
            qhat=(kk+1)/66
            k=np.rint(center*5002-1).astype(int)
            def confidence(n):
                return (*bands(k,5000,number=n),*bands(kk,64,number=n))
            intervals={'standard':(lower,upper,lo,hi),'unadjusted':confidence(1),
                      'sidak':confidence(.05/(1-.95**(1/7)))}
            regions={w:audit(qdraw,w) for w in [.25,.05]}
            z=np.random.default_rng(99800+rep).random((32,4))
            split={}
            for w in regions:
                gap=.4 if w==.25 else .30
                q=np.tile([.70-w*gap,.70+(1-w)*gap],2)
                assert np.all((0<=q)&(q<=1))
                split[w]=bands((z<q).sum(axis=0),32,number=9)
            # Fixed reference-sample sizes, unknown incident prevalence within a queue.
            # Coefficients and q draws track the original study.
        b=top(center[t]*L,K)
        rate=np.where(h,.9,.5)
        true=P[t]*L*rate
        obj=Exchange(b,c,h,a,lower[t],upper[t],L,M)
        for key,(ll,uu,lq,uq) in intervals.items():
            rr=Exchange(b,c,h,a,ll[t],uu[t],L,M)
            x,s=pick(rr,lq,uq,np.inf)
            record(stats,('intervals',key,'shared'),b,x,true,a,s,c,M)
        for w in [.25,.05]:
            crit=c if w==.25 else np.random.default_rng(900000+rep*50+j).random(len(t))<w
            fee=65+260.*crit+40*(~h)
            rr=obj if w==.25 else Exchange(b,crit,h,fee,lower[t],upper[t],L,M)
            risk=P[t]*L*(.7+(.4 if w==.25 else .30)*(crit-w))
            for name,R in regions[w].items():
                x,s=rr.choose(pooled(rr,R))
                record(stats,('mixture',str(w),name),b,x,risk,fee,s,crit,M)
            x,s=rr.choose(stratified(rr,*split[w]))
            record(stats,('mixture',str(w),'split'),b,x,risk,fee,s,crit,M)
        for factor,(c0,l0,u0) in rare.items():
            bi=top(c0[t]*L,K)
            rr=Exchange(bi,c,h,a,l0[t],u0[t],L,M)
            for D in (0,np.inf):
                x,s=pick(rr,lo,hi,D)
                record(stats,('refit',str(factor),str(D)),bi,x,factor*true,a,s,c,M)
                x,s=pick(rr,*limited[factor],D)
                record(stats,('limited',str(factor),str(D)),bi,x,factor*true,a,s,c,M)
        for premium in [0,65,130,260,520]:
            fees=65.+premium*c+40*(~h)
            for inc,score in [('exposure',center[t]*L),('fee',center[t]*L-fees),
                            ('informed',center[t]*L*qhat[h.astype(int)]-fees)]:
                bi=top(score,K);rr=Exchange(bi,c,h,fees,lower[t],upper[t],L,M)
                for d in [0,np.inf]:
                    x,s=pick(rr,lo,hi,d)
                    record(stats,('premium',inc+'_'+str(premium),str(d)),bi,x,true,fees,s,c,M)
        if rep>=40:
            prod=center[t]*qhat[h.astype(int)];nom=prod*L-a
            w=np.where(h,.25,.60)*L*np.minimum(prod,1-prod)
            bb=choose(b,frontier(b,c,nom,w,M),1.)
            pp=Exchange(b,c,h,a,center[t],center[t],L,M)
            xp,sp=pp.choose(pp.scores(qhat,qhat))
            candidates={'threshold':xp if sp>=436.73378834864513 else b,'point':xp,'budget':bb}
            for d in (0,25,100,np.inf):
                x,s=pick(obj,lo,hi,d)
                record(stats,('screen',str(d),'joint'),b,x,true,a,s,c,M)
                for name,cand in candidates.items():
                    v=bound(cand,b,h,a,L,lower[t],upper[t],lo,hi)
                    H=v-(a[b].sum()-a[cand].sum())
                    yes=v>1.e-8 and H>=-d-1e-10
                    record(stats,('screen',str(d),name),b,cand if yes else b,true,a,v if yes else 0.,c,M)
    return results(rep,stats)

def continuous(rep):
    stats=defaultdict(list)
    r=np.random.default_rng(BASE_SEED+rep)
    lr,cal,q=learn(r)
    X,H,C,L,A,truth,Y,U=generate(r,4800)
    pred=lambda X:cal.predict_proba(lr.decision_function(X)[:,None])[:,1]
    ph=pred(X)
    cut=[.01,.025,.06,.15]
    Xr,_,_,_,_,_,Yr,_=generate(np.random.default_rng(815700+rep),25000)
    t0=np.digitize(pred(Xr),cut)
    N=np.bincount(t0,minlength=5);k=np.bincount(t0[Yr],minlength=5)
    assert np.min(N)>0
    ll,uu=bands(k,N)
    qdraw=np.random.default_rng(76300+rep).random((64,2))
    lo,hi=bands((qdraw<[.50,.90]).sum(axis=0),64)
    for i in range(100):
        z=slice(i*48,(i+1)*48)
        l,h,c,a,p,P0=L[z],H[z],C[z],A[z],ph[z],truth[z]
        b=top(p*l,8);t=np.digitize(p,cut)
        rr=Exchange(b,c,h,a,ll[t],uu[t],l,4)
        for D in [0,np.inf]:
            x,s=pick(rr,lo,hi,D)
            for label,qt in [('stable',np.where(h,.90,.50)),('stale',np.where(h,.50,.90))]:
                record(stats,('continuous',label,str(D)),b,x,P0*l*qt,a,s,c,4)
        for eps in [.01,.03,.05,.10]:
            r2=Exchange(b,c,h,a,np.maximum(0,ll[t]-eps),np.minimum(1,uu[t]+eps),l,4)
            x,s=pick(r2,lo,hi,0.)
            record(stats,('padded',str(eps),'0'),b,x,P0*l*np.where(h,.90,.50),a,s,c,4)
    return results(rep,stats)
def summarize(rows):
    groups=defaultdict(list);out=[]
    for r in rows:groups[r['design'],r['case'],r['rule']].append(r)
    for (design,case,rule),rr in groups.items():
        z=dict(design=design,case=case,rule=rule,N=sum(r['n'] for r in rr))
        for key in ['gain','security','changed','harm','miss','floor','worse','cost']:
            vals=[r[key] for r in rr]
            for tag,v in zip(['','_lo','_hi'],ci(vals)):z[key+tag]=v
        out.append(z)
        print(design,case,rule,' '.join(str(round(z[k],3)) for k in ('gain','gain_lo','gain_hi','security','floor')),*(round(z[k]*z['N']) for k in ('changed','harm','miss','worse')))
    write('robustness.csv',out)
def cutoffs():
    with (OUT/'policy_inputs.csv').open() as f:raw=list(csv.DictReader(f))
    out=[]
    for base,stress in [('stable','stale'),('equal','within')]:
        blocks={}
        for sc in [base,stress]:
            for po in ['shared','plug']:
                rr=[r for r in raw if r['scenario']==sc and r['policy']==po]
                blocks[sc,po]={k:np.array([float(r[k]) for r in rr]).reshape(80,50) for k in ('nominal','change','gain','harm')}
        r=np.random.default_rng(70033)
        for rep in range(200):
            indices=r.permutation(80);a,b=indices[:40],indices[40:]
            n=int(blocks[base,'shared']['change'][a].sum())
            vals=np.sort(blocks[base,'plug']['nominal'][a].flatten())[::-1]
            t=(vals[n-1]+vals[n])/2
            for sc in [base,stress]:
                keep=blocks[sc,'plug']['nominal'][b]>=t
                diff=blocks[sc,'shared']['gain'][b].mean()-(blocks[sc,'plug']['gain'][b]*keep).mean()
                out.append(dict(split=rep,scenario=sc,threshold=t,difference=diff,threshold_harm=(blocks[sc,"plug"]["harm"][b]*keep).mean(),shared_harm=blocks[sc,"shared"]["harm"][b].mean()))
    write('repeated_cutoffs.csv',out)
    for sc in ['stable','stale','equal','within']:
        print(sc,*[np.quantile([v[k] for v in out if v['scenario']==sc],[.05,.5,.95]) for k in ['threshold','difference']])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        rows=sum(pool.map(trials,range(REPS)),[])+sum(pool.map(continuous,range(40)),[])
    write('robust_worlds.csv',rows)
    summarize(rows)
    cutoffs()
