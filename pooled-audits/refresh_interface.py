"""Embed validated CSV summaries into the self-contained ERP dashboard."""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name, columns):
    labels = {'scenario', 'design', 'delta', 'method', 'D'}
    with (HERE / 'results' / f'{name}.csv').open(encoding='utf-8', newline='') as f:
        return [{k: d[k] if k in labels else float(d[k]) for k in columns.split()}
                for d in csv.DictReader(f) if d.get('setting', 'main') == 'main']


def snapshot():
    data = {
        'audit': rows('heterogeneity', 'scenario method gain gain_lo gain_hi changed harm miss margin'),
        'guard': rows('guard', 'design delta gain gain_lo gain_hi cost avoided changed security_harm'),
        'common': rows('common', 'design delta gain changed'),
        'exact': rows('exact_summary', 'design D N gain gain_lo gain_hi prefix_gain changed'),
        'score': rows('score_limits', 'method changes worse harm miss lower G G_lo G_hi H'),
        'paired': rows('score_paired', 'difference lower upper worlds_with_changes'),
    }
    sizes = dict(audit=18, guard=8, common=4, exact=4, score=6, paired=1)
    if {k: len(v) for k, v in data.items()} != sizes:
        raise ValueError('Missing or duplicated result rows')
    models = {d['method']: d for d in data['score']}
    if set(models) != {'bands5', 'bands10', 'bands20', 'omit', 'full', 'coupled'}:
        raise ValueError('Unknown score model')
    for d in models.values():
        if not (0 <= d['changes'] <= 4000 and all(0 <= d[k] <= d['changes'] for k in ('worse', 'harm', 'miss'))):
            raise ValueError('Invalid event counts')
    if not math.isclose(models['coupled']['G'] - models['full']['G'], data['paired'][0]['difference'], abs_tol=1e-8):
        raise ValueError('Paired comparison is inconsistent with model means')
    return data


def main():
    page = HERE / 'index.html'
    html = page.read_text(encoding='utf-8')
    start = html.index('const tables=') + len('const tables=')
    end = html.index(';\nconst el=', start)
    payload = json.dumps(snapshot(), allow_nan=False, separators=(',', ':')).replace('<', r'\u003c')
    page.write_text(html[:start] + payload + html[end:], encoding='utf-8')
    print('Updated the embedded simulation results in index.html')


if __name__ == '__main__':
    main()
