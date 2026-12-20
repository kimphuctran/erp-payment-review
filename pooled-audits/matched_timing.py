"""Paired timings. Both algorithms receive the same instances and precomputed polygons."""
from experiment import write
from exact_tier import model
from milp_checks import sample,parts
from route import Exchange,pooled,templates
from time import perf_counter_ns
import numpy as np
def main():
    raw=[];out=[]
    for n,m in [(48,2),(48,4),(48,6),(48,8),(48,10),(480,4),(4800,4),(48000,4)]:
        rng=np.random.default_rng(864098+n)
        templates(m);vec=[]
        for i in range(-3,25):
            b,h,c,L,l,u,R,a=sample(rng,n,2,m,n//4)
            def prefix():
                tree=Exchange(b,c,h.astype(bool),a,l,u,L,m)
                score=pooled(tree,R)
                return tree.choose(np.where(score-tree.cost_saving>=-1.e-8,score,-np.inf))[1]
            def mip():
                return model(b,c,a,m,parts(b,h,c,L,l,u,R),0)[1]
            algorithms=[prefix,mip] if n<=480 else [prefix]
            if i%2:algorithms=algorithms[::-1]
            d={};values=[]
            for fun in algorithms:
                start=perf_counter_ns()
                values.append(fun())
                d[fun.__name__]=(perf_counter_ns()-start)/1e6
            assert np.ptp(values)<1.e-5
            if i>=0:
                raw.append(dict(n=n,M=m,rep=i,prefix=d['prefix'],mip=d.get('mip','')))
                vec.append(d)
        row=dict(n=n,M=m)
        for f in ['prefix','mip']:
            for q in (50,95):
                row[f+str(q)]=np.percentile([r[f] for r in vec],q) if f in vec[0] else ''
        print(row);out.append(row)
    write('timing_pairs.csv',raw);write('timing_summary.csv',out)
if __name__=='__main__':main()
