"""Paired comparisons in the article. The number of worlds is the sample size."""
from experiment import OUT,write,ci
import csv
import numpy as np
def data(n):
    with (OUT/n).open() as f:return list(csv.DictReader(f))

def series(rows,**conditions):
    group={int(r['rep']):float(r['gain']) for r in rows if all(r[k]==str(v) for k,v in conditions.items())}
    return np.array([group[i] for i in sorted(group)])
def main():
    a=data('audit_worlds.csv');t=data('threshold_worlds.csv')
    rows=[]
    def add(key,x):
        avg,lo,hi=ci(x)
        rows.append(dict(comparison=key,n=len(x),mean=avg,lower=lo,upper=hi))
    def shared(m,sc='stable'):return series(a,design='generated',scenario=sc,audit=m,policy='shared')
    for sc in ('stable','stale','equal','within'):
        add('Held out shared minus threshold '+sc,series(t,scenario=sc,policy='shared')-series(t,scenario=sc,policy='plug'))
    for i,j in [(16,64),(64,256)]:
        add('Break-even cost per added positive '+str(i)+' to '+str(j),50*(shared(j)-shared(i))/(2*(j-i)))
    add('Break-even cost per fresh positive after reversal',50*(shared(64,'reversal')-shared(64,'stale'))/128)
    write('extra_contrasts.csv',rows)
    for t0,expected in [(-.4,580.),(0,190.),(.4,-200.)]:
        q0=.7-.25*t0;q1=.7+.75*t0
        assert abs(900*q0-1000*q1+260-expected)<1e-8
        assert abs(190-975*t0-expected)<1e-8
    print('PASS: worked example and paired policy contrasts.')
if __name__=='__main__':main()
