"""Sensitivity to audit design, acquisition, exposure, cost and objective specification."""
from experiment import ci,write,check,top,frontier,choose
from route import Exchange,poly,pooled,bands,stratified,bound,balance
from audited import P,WEIGHTS,get_amounts
from exact_tier import model,generated
from milp_checks import brute,sample,parts
from robustness import pick
from scipy.stats import binom
from itertools import product
from time import perf_counter
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np

def joint_surface(b,L,t,h,c,lp,up,regions):
    prices=np.array(list(product(*zip(lp,up))))[:,t]
    R=[np.unique(r,axis=0) for r in regions]
    probs=np.array(list(product(*R)))[:,h.astype(int),c.astype(int)]
    return ((prices[:,None]*probs[None,:]).reshape(-1,len(L))*((1.-2*b)*L))

def record(data,name,b,x,y,a,floor=0.,time=0.):
    H=y[x].sum()-y[b].sum()
    F=a[b].sum()-a[x].sum();G=H+F
    data[name].append((float(np.any(x!=b)),G,F,H,float(H<-1.e-6),float(G<-1.e-6),float(G<floor-1e-6),floor,time))
def summary(rep,data):
    fields='revision G F H worse harm miss lower ms'.split()
    return [dict(rep=rep,name=key,n=len(vals))|dict(zip(fields,np.mean(vals,axis=0))) for key,vals in data.items()]

def run(rep):
    data=defaultdict(list)
    rng=np.random.default_rng(515109+rep)
    refs={}
    for size in (200,500):
        hits=rng.binomial(size,P)
        refs[size]=((hits+1)/(size+2),*bands(hits,size))
    for emp in [False,True]:
        for j,L,t,h,c,center,lower,upper,lo,hi,K,M,qdraw in generated(rep,emp):
            a=65.+260*c+40*(~h)
            b=top(center[t]*L,K)
            truth=P[t]*L*np.where(h,.9,.5)
            tree=Exchange(b,c,h,a,lower[t],upper[t],L,M)
            # Controlled intervention holding all labels, costs and capacities fixed.
            tag='public' if emp else 'generated'
            for label,d in [('fixed',100),('relative',.01*sum(center[t][b]*L[b]))]:
                x,s=pick(tree,lo,hi,d)
                record(data,tag+'_'+label,b,x,truth,a,s)
            if emp:
                for scale in [.8,1.2]:
                    A=scale*a
                    u=Exchange(b,c,h,A,lower[t],upper[t],L,M)
                    x,s=pick(u,lo,hi,100)
                    record(data,'public_fee'+str(scale),b,x,truth,A,s)
                for scale in [8500./np.median(np.concatenate(get_amounts())),1.]:
                    # Holding the ledger shape fixed, change its monetary scale.
                    l=L*scale
                    u=Exchange(b,c,h,a,lower[t],upper[t],l,M)
                    x,s=pick(u,lo,hi,100)
                    record(data,'public_scale'+str(round(scale,3)),b,x,truth*scale,a,s)
                continue
            if j==0:
                rate=(qdraw[:64]<[.5,.9]).sum(axis=0)
                ph=(rate+1)/66
                bl,bu=bands((qdraw[:64]<.70).sum(axis=0),64)
                polys={k:[poly(x,y,k) for x,y in zip(bl,bu)] for k in (.10,.20,.40,1.)}
                # Fix the number screened and keep exactly the same eligible positives for each analysis.
                count=rng.binomial(1625,float(P@WEIGHTS),2)
                crit=rng.binomial(count,.25)
                ng=np.stack([count-crit,crit],axis=1)
                audit={}
                for kind,q0,q1 in [('critical',.6,1.),('ordinary',.8,.4),('equal',.7,.7)]:
                    k=rng.binomial(ng,[q0,q1])
                    split=bands(k.ravel(),ng.ravel(),number=9)
                    pl,pu=bands(k.sum(axis=1),count)
                    audit[kind]=([poly(v,z,.4) for v,z in zip(pl,pu)],split,q0,q1)
            for label,(C,l,u) in refs.items():
                B=top(C[t]*L,K)
                tr=Exchange(B,c,h,a,l[t],u[t],L,M)
                for D in (0,np.inf):
                    x,s=pick(tr,lo,hi,D)
                    record(data,'ref'+str(label)+'_'+str(D),B,x,truth,a,s)
            for eta in (.20,.50):
                cash=a*np.where(b,1-eta,1+eta)
                # Constant for each side of a group, so the prefix algorithm remains exact.
                tr=Exchange(b,c,h,cash,lower[t],upper[t],L,M)
                for D in (0,np.inf):
                    x,s=pick(tr,lo,hi,D)
                    record(data,'cost'+str(eta)+'_'+str(D),b,x,truth,a,s)
            idx=h.astype(int);v=center[t]*ph[idx]
            se=L*np.sqrt((ph[idx]**2)*center[t]*(1-center[t])/5000+center[t]**2*ph[idx]*(1-ph[idx])/64)
            plan=frontier(b,c,v*L-a,1.96*se,M)
            for gamma in (1,2,4,8):
                x=choose(b,plan,gamma)
                record(data,'budget'+str(gamma),b,x,truth,a,bound(x,b,h,a,L,lower[t],upper[t],lo,hi))
            tr=Exchange(b,c,h,a,center[t],center[t],L,M)
            x,ngain=tr.choose(tr.scores(ph,ph))
            # Delta method for one selected proposal. Includes covariance from repeated use of parameters.
            coeff=L*(x.astype(float)-b)
            dp=np.bincount(t,weights=coeff*ph[idx],minlength=5)
            dq=np.bincount(idx,weights=coeff*center[t],minlength=2)
            vhat=(dp**2)@(center*(1-center)/5000)+(dq**2)@(ph*(1-ph)/64)
            lc=ngain-1.6448536269514722*np.sqrt(vhat)
            xc=x if lc>1e-8 else b
            record(data,'delta',b,xc,truth,a,max(0.,lc))
            record(data,'delta_stale',b,xc,P[t]*L*np.where(h,.5,.9),a,max(0.,lc))
            for kind,(Q,split,q0,q1) in audit.items():
                for typ,vals in [('pool',pooled(tree,Q)),('split',stratified(tree,*split))]:
                    x,s=tree.choose(vals)
                    record(data,kind+'_'+typ,b,x,P[t]*L*np.where(c,q1,q0),a,s)
            B=balance(tree).reshape(-1,2,2)
            z=.75*B[:,:,1]-.25*B[:,:,0]
            base=tree.scores(bl,bu)
            for gap,Q in polys.items():
                x,s=tree.choose(pooled(tree,Q))
                xx,ss=tree.choose(base-gap*abs(z).sum(axis=1))
                rec=float(np.any((bl<.75*gap)|(bu>1-.75*gap)))
                data['interior'+str(gap)].append([rec,s,ss,float((x!=xx).any()),float(np.any(x!=b)),float(np.any(xx!=b)),0.,0.,0.])
            if j<5:
                # A nested sample of five runs in each of 80 worlds for the coupled MILP.
                reg=polys[.40]
                p=joint_surface(b,L,t,h,c,lower,upper,reg)
                risk=P[t]*L*np.where(c,1.,.6)
                for D in (0,np.inf):
                    x,s=model(b,c,a,M,[p],D)
                    record(data,'pooled_tiers'+str(D),b,x,risk,a,s)
                    vals=pooled(tree,reg)
                    xx,ss=tree.choose(np.where(vals-tree.cost_saving>=-D-1e-8,vals,-np.inf))
                    assert s>=ss-1e-5
                    record(data,'pooled_box'+str(D),b,xx,risk,a,ss)
                fees=a+.003*L
                for eta in (0,.2):
                    cash=fees*np.where(b,1-eta,1+eta)
                    pt=perf_counter()
                    x,s=model(b,c,cash,M,parts(b,h,c,L,lower[t],upper[t],reg),np.inf)
                    record(data,'variable_fees'+str(eta),b,x,risk,fees,s,(perf_counter()-pt)*1000)
    return summary(rep,data)

def tests():
    rng=np.random.default_rng(95226)
    for k in range(120):
        n=int(rng.integers(5,11));b,h,c,L,l,u,R,a=sample(rng,n,2,3,n//3)
        p=joint_surface(b,L,rng.integers(0,3,n),h,c,[.005,.03,.10],[.01,.07,.17],R)
        cash=(a+.003*L)*np.where(b,.8,1.2)
        for opts in ([p],parts(b,h,c,L,l,u,R)):
            D=0 if k%2 else np.inf
            x,s=model(b,c,cash,3,opts,D)
            assert abs(s-brute(b,c,cash,3,opts,D))<1e-5
    print('PASS 240 mixed-cost exhaustive checks')
    cover=1.
    for p,n in [(p,5000) for p in P]+[(.5,64),(.9,64)]:
        k=np.arange(n+1);l,u=bands(k,n)
        cover*=binom.pmf(k,n,p)[(l<=p)&(p<=u)].sum()
    print('Exact joint probability under independent samples',cover,cover**80)
    write('exact_coverage.csv',[{'coverage':cover,'all_80':cover**80}])
def main():
    tests()
    with ProcessPoolExecutor(5) as pool:rows=sum(pool.map(run,range(80)),[])
    def rename(row):
        if not row['name'].startswith('interior'):return row
        return dict(rep=row['rep'],name=row['name'],n=row['n'],failed_condition=row['revision'],polygon_bound=row['G'],
                    rectangle_bound=row['F'],changed_choice=row['H'],polygon_revisions=row['worse'],rectangle_revisions=row['harm'])
    for sub in [False,True]:
        part=[rename(row) for row in rows if row['name'].startswith('interior')==sub]
        file='clipping' if sub else 'extensions'
        write(file+'_worlds.csv',part)
        out=[]
        for key in dict.fromkeys(r['name'] for r in part):
            vals=[r for r in part if r['name']==key]
            result=dict(name=key,n=sum(r['n'] for r in vals))
            for field in list(vals[0])[3:]:
                for tag,v in zip(['','_lo','_hi'],ci([r[field] for r in vals])):result[field+tag]=v
            out.append(result)
            print(key,*[round(float(result[k]),4) for k in result if k not in ('name','n') and not k.endswith(('_lo','_hi'))])
        write(file+'.csv',out)
if __name__=='__main__':main()
