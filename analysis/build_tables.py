"""Read the scenario records and build one table per paper (work/P.pkl) and one per scenario (work/S.pkl)."""
import os
os.makedirs("work",exist_ok=True)
import gzip,json
import pandas as pd
from scenario_names import family, generation, LEVEL
W='data/'
recs=[json.loads(l) for l in gzip.open(W+'scenario_records.jsonl.gz','rt')]
rows=[];srows=[]
for r in recs:
    k=r['key']; doi=(r.get('doi') or '').lower().strip(); y=r.get('year')
    dom=r.get('study_domain') or []
    fams=[family(s.get('name','')) for s in r['scenarios']]
    srcs=[s.get('scenario_source') if isinstance(s.get('scenario_source'),str) else None for s in r['scenarios']]
    row=dict(key=k,doi=doi,set=r['search'],verdict=r['runs_forward_scenario'],decided_by=r['decided_by'],year=y,
             domain=';'.join(dom),location=r.get('study_location') if isinstance(r.get('study_location'),str) else '',
             n_scen=len(fams),fams=';'.join(sorted(set(fams))),
             gens=';'.join(sorted({generation(f) for f in fams})),
             levels=';'.join(sorted({LEVEL[f] for f in fams if f in LEVEL})),
             n_std=sum(x=='standard' for x in srcs),n_mod=sum(x=='modified_standard' for x in srcs),n_own=sum(x=='own' for x in srcs),
             cmip=json.dumps(r.get('cmip_generation')) if r.get('cmip_generation') else '',
             bau=(r.get('high_emission_framing') or {}).get('wording','') if isinstance(r.get('high_emission_framing'),dict) else '',
             reason=(r.get('scenario_choice_reason') or {}).get('reason','') if isinstance(r.get('scenario_choice_reason'),dict) else '',
             bl=r.get('borderline_type') or '')
    rows.append(row)
    for s,f,src in zip(r['scenarios'],fams,srcs):
        g=lambda x: (s.get(x) or {}).get('value' if x!='net_zero' else 'year','') if isinstance(s.get(x),dict) else ''
        srows.append(dict(key=k,name=s.get('name',''),fam=f,gen=generation(f),level=LEVEL.get(f,''),src=src,
            warming=g('warming'),net_zero=g('net_zero'),budget=g('carbon_budget'),ar6=g('ar6_category'),
            n_out=len(s.get('outputs') or [])))
P=pd.DataFrame(rows);S=pd.DataFrame(srows)
P.to_pickle('work/P.pkl');S.to_pickle('work/S.pkl')
Y=P[P.verdict.isin(['yes','borderline'])]
print(len(P),len(Y),'year missing all',P.year.isna().sum(),'in Y',Y.year.isna().sum(), Y.groupby('set').year.apply(lambda x:x.isna().sum()))
print(Y.year.value_counts().sort_index().tail(30))
print(S.fam.value_counts().head(40)); print(S.gen.value_counts())
print(pd.crosstab(S.gen,S.src))
