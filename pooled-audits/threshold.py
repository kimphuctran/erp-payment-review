"""Calibrate a point-estimate threshold on the first 40 simulations in each audit regime.
No incident or effectiveness outcomes from deployment are used to set the threshold.
"""
import csv
from collections import defaultdict
from experiment import OUT,write,ci
import numpy as np
def read(n):
    with (OUT/n).open() as f:return list(csv.DictReader(f))

def main():
    rows=read('policy_inputs.csv')
    data=defaultdict(list)
    for r in rows:data[r['scenario'],r['policy']].append(r)
    results=[];summary=[]
    for base,stress in [('stable','stale'),('equal','within')]:
        k=sum(int(x['change']) for x in data[base,'shared'] if int(x['rep'])<40)
        nominal=sorted([float(x['nominal']) for x in data[base,'plug'] if int(x['rep'])<40],reverse=True)
        cutoff=(nominal[k-1]+nominal[k])/2
        for sc in [base,stress]:
            for policy in ['plug','shared']:
                batch=data[sc,policy]
                test=[x for x in batch if int(x['rep'])>=40]
                assert len(test)==2000
                keep=np.array([float(x['nominal'])>=cutoff if policy=='plug' else int(x['change']) for x in test])
                d=dict(scenario=sc,policy=policy,cutoff=cutoff,train_changes=k)
                world={}
                for field in ('gain','harm','change','floor','recover','fees','loss_increase'):
                    world[field]=(np.array([float(x[field]) for x in test])*keep).reshape(40,50).mean(axis=1)
                    for tag,v in zip(['','_lo','_hi'],ci(world[field])):d[field+tag]=v
                for j in range(40):
                    results.append(dict(scenario=sc,policy=policy,rep=40+j)|{f:v[j] for f,v in world.items()})
                summary.append(d)
                print(sc,policy,*[round(d[x],4) for x in ('cutoff','train_changes','gain','gain_lo','gain_hi','harm','change','floor','recover','fees','loss_increase')])
    write('threshold.csv',summary);write('threshold_worlds.csv',results)
    g=read('guard.csv')
    a=read('audit_stats.csv')
    for s in g:
        assert abs(float(s['gain'])-float(s['cost'])-float(s['avoided']))<1e-7
        if s['setting']=='main' and s['delta']=='free':
            t=next(x for x in a if x['design']==s['design'] and x['audit']=='64' and x['policy']=='shared' and x['scenario']=='stable')
            assert abs(float(s['gain'])-float(t['gain']))<1e-7
    h=read('heterogeneity.csv')
    for z in ('0.0','0.1','0.2','0.4','1.0'):
        A,B,C=[float(t['gain']) for t in h if t['method']==z]
        assert abs(A-(B+C)/2)<1e-7
    print('PASS: independent scripts agree, linear effect identity and cost decomposition hold.')
if __name__=='__main__':main()
