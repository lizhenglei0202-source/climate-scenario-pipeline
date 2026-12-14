"""Write the scenario records of all mitigation studies as plain-text batches for labelling.
Run from the repository root after analysis/build_tables.py:  python target_labels/make_batches.py
Output: work/target_batches/bNN.txt (150 papers each) and data/target_labels/index.csv (scenario id -> paper key)."""
import gzip, json, os, re, sys
import pandas as pd
sys.path.insert(0, 'analysis')
from common import load

P, Y, S = load()
M = Y[Y.domain.str.contains('mitigation')]
keys = list(M[M.year >= 2016].key) + list(M[~(M.year >= 2016)].key)   # studies published from 2016 first
want = set(keys); recs = {}
for line in gzip.open('data/scenario_records.jsonl.gz', 'rt'):
    r = json.loads(line)
    if r['key'] in want: recs[r['key']] = r

def cut(x, n):
    return re.sub(r'\s+', ' ', str(x or '')).strip()[:n]

os.makedirs('work/target_batches', exist_ok=True); os.makedirs('data/target_labels', exist_ok=True)
index = []; SIZE = 150
for b in range(0, len(keys), SIZE):
    lines = []
    for n, k in enumerate(keys[b:b + SIZE], start=b):
        r = recs[k]
        lines.append(f"## P{n} | place: {cut(r.get('study_location'), 60)} | {cut(r.get('summary'), 220)}")
        for i, s in enumerate(r['scenarios']):
            outs = '; '.join(cut(o.get('variable'), 50) for o in (s.get('outputs') or []))[:260]
            nz = s.get('net_zero'); w = s.get('warming')
            nzt = f" | netzero: {cut(nz.get('year'), 20)} {cut(nz.get('gas'), 12)} {cut(nz.get('scope'), 30)}" if isinstance(nz, dict) and nz.get('year') else ''
            wt = f" | warming: {cut(w.get('value'), 30)}" if isinstance(w, dict) and w.get('value') else ''
            sid = f"P{n}.{i}"; index.append((sid, k, i))
            lines.append(f"{sid} | name: {cut(s.get('name'), 90)} | desc: {cut(s.get('description'), 230)} | quote: {cut(s.get('quote'), 200)}{nzt}{wt} | outputs: {outs}")
    open(f'work/target_batches/b{b // SIZE:02d}.txt', 'w').write('\n'.join(lines))
pd.DataFrame(index, columns=['sid', 'key', 'si']).to_csv('data/target_labels/index.csv', index=False)
print(len(keys), 'papers', len(index), 'scenarios')
