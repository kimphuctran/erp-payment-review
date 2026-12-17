"""One-command reproduction of the synthetic study and paired contrasts."""
from pathlib import Path
import subprocess,sys,csv
from experiment import OUT,write,ci
import numpy as np
def data(path):
    with open(OUT/path,encoding='utf8') as f:return list(csv.DictReader(f))

def contrasts():
    runs=data('replications.csv')
    rows=[]
    for scenario in ['stable','flat','reversed']:
        rep={(r['policy'],int(r['rep'])):float(r['gain']) for r in runs if r['scenario']==scenario}
        for p,q in [('joint','nominal'),('joint','one'),('joint','box'),('unprotected','joint')]:
            z=[rep[p,i]-rep[q,i] for i in range(40)]
            a,b,c=ci(z)
            rows.append(dict(scenario=scenario,first=p,second=q,difference=a,low=b,high=c))
    write('contrasts.csv',rows)
    for x in data('audit_summary.csv'):
        if int(x['per_group'])==0:
            policy='nominal' if x['gamma']=='0' else 'joint'
            base=next(r for r in data('summary.csv') if r['scenario']==x['scenario'] and r['policy']==policy)
            assert abs(float(base['gain'])-float(x['gain']))<1e-6
    print('Paired contrasts saved. Frozen audit and primary estimates agree.')

if __name__=='__main__':
    for name in ('experiment.py','feedback.py','verify.py','figures.py'):
        subprocess.run([sys.executable,str(Path(__file__).with_name(name))],check=True)
    contrasts()

