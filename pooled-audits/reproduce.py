"""Run python reproduce.py from the extracted directory with Python 3.12 and packages in requirements.txt.
No network calls. All CSV files and plots are rebuilt locally. The first four scripts implement the continuous-risk benchmark.
Audit and guard results are indexed by independent world, then averaged. Execution times are machine-specific."""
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
    from time import perf_counter
    start=perf_counter()
    OUT.mkdir(exist_ok=True)
    for name in ('experiment.py','feedback.py','verify.py','figures.py','audited.py','heterogeneity.py','guard.py','check_route.py','threshold.py','common_tiers.py','contrasts_extra.py','plots.py','geometry_plot.py','milp_checks.py','robustness.py','exact_tier.py','paired_limits.py','continuous_limits.py','extended.py','matched_timing.py','workflow.py','check_pair.py'):
        subprocess.run([sys.executable,str(Path(__file__).with_name(name))],check=True)
    contrasts()

    print('Elapsed seconds',perf_counter()-start)
