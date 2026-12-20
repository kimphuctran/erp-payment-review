"""Paired hold-out contrasts after applying identical evidence requirements."""
import csv
from experiment import OUT,ci,write
from collections import defaultdict

def run():
    means=defaultdict(dict)
    with (OUT/'robust_worlds.csv').open() as f:
        for r in csv.DictReader(f):
            if r['design']=='screen':
                means[r['case'],r['rule']][int(r['rep'])]=float(r['gain'])
    rows=[]
    for limit in ('0','25','100','inf'):
        for method in ('threshold','point','budget'):
            joint=means[limit,'joint']
            other=means[limit,method]
            assert set(joint)==set(other)==set(range(40,80))
            m,lo,hi=ci([joint[rep]-other[rep] for rep in sorted(joint)])
            rows.append(dict(limit=limit,comparator=method,difference=m,lower=lo,upper=hi))
    write('paired_limits.csv',rows)
if __name__=='__main__':run()
