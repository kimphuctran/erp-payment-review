import csv,json
from pathlib import Path
def rows(name,columns):
    rows=[]
    with open('results/'+name+'.csv') as f:
        for d in csv.DictReader(f):
            if d.get('setting','main')!='main':continue
            q={k:(d[k] if k in ('scenario','design','delta','method') else float(d[k])) for k in columns.split()}
            rows.append(q)
    return rows
t={'audit':rows('heterogeneity','scenario method gain gain_lo gain_hi changed harm'),'guard':rows('guard','design delta gain gain_lo gain_hi cost avoided changed security_harm'),'common':rows('common','design delta gain changed')}
page=Path('index.html').read_text(encoding='utf8')
start=page.index('const tables=')+len('const tables=')
end=page.index(';\nconst el=',start)
assert len(t['audit'])==18 and len(t['guard'])==8 and len(t['common'])==4
Path('index.html').write_text(page[:start]+json.dumps(t,separators=(',',':'))+page[end:],encoding='utf8')
