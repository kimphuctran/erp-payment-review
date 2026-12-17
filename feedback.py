"""Independent audit experiment. Same hold-out draws as experiment.py.
An audit unit is an independently adjudicated positive case in a specified stratum.
"""
from experiment import OUT,BASE_SEED,R,N,D,K,M,GAMMA,SCENARIOS,learn,generate,top,frontier,choose,write,ci
import numpy as np
from collections import defaultdict

def run():
    rows=[]; contrasts=[]
    for rep in range(R):
        r=np.random.default_rng(BASE_SEED+rep)
        lr,cal,q=learn(r)
        X,H,C,L,A,P,Y,U=generate(r,N*D)
        phat=cal.predict_proba(lr.decision_function(X)[:,None])[:,1]
        ar=np.random.default_rng(76300+rep)
        draws=ar.random((256,2))
        outputs=defaultdict(list)
        for scen,rates in SCENARIOS.items():
            qs={k:((draws[:k]<np.array(rates)).sum(axis=0)+1)/(k+2) for k in (16,64,256)}
            qs[0]=q
            for k,estimate in qs.items():
                for j in range(D):
                    sl=slice(j*N,(j+1)*N)
                    ph,h,c,l,a,p,y,u=[t[sl] for t in (phat,H,C,L,A,P,Y,U)]
                    b=top(ph*l,K)
                    s=ph*estimate[h.astype(int)]
                    v=s*l-a;w=np.where(h,.25,.60)*np.minimum(s,1-s)*l
                    f=frontier(b,c,v,w)
                    qt=np.where(h,rates[1],rates[0])
                    true=p*l*qt-a
                    actual=(y&(u<qt))*l-a
                    for gamma in (0,GAMMA):
                        x=choose(b,f,gamma)
                        outputs[scen,k,gamma].append([true[x].sum()-true[b].sum(),actual[x].sum()-actual[b].sum(),
                                                       (x&~b).sum()])
        for (scen,k,gamma),vals in outputs.items():
            gain,actual,swaps=np.mean(vals,axis=0)
            rows.append(dict(rep=rep,scenario=scen,per_group=k,gamma=gamma,gain=gain,realised=actual,swaps=swaps,
                diff=gain-np.mean(outputs[scen,0,gamma],axis=0)[0]))
    write('audit_runs.csv',rows)
    for scen in SCENARIOS:
        for gamma in (0,1):
            for k in (0,16,64,256):
                records=[z for z in rows if z['scenario']==scen and z['gamma']==gamma and z['per_group']==k]
                row=dict(scenario=scen,per_group=k,gamma=gamma)
                for col in ['gain','diff','realised','swaps']:
                    for suffix,v in zip(['','_lo','_hi'],ci([z[col] for z in records])):row[col+suffix]=v
                contrasts.append(row)
                print(scen,gamma,k,*(round(row[col],2) for col in ('gain','gain_lo','gain_hi','diff','diff_lo','diff_hi','swaps')))
    write('audit_summary.csv',contrasts)
if __name__=='__main__':run()
