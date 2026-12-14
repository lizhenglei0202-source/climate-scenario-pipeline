"""Majority of the rulings of the three models that judge the debate; papers without a majority go to human readers.
Run in the folder that holds items.jsonl and the three full_<model>.jsonl files written by judge.py."""
import json,collections
M=['DeepSeek-V4.1-Flash','Qwen3.8-Flash','GLM-5.3-FlashX-D07']
items={}
for l in open('items.jsonl'): o=json.loads(l); items[o['id']]=o
R=collections.defaultdict(dict); bad=collections.Counter(); qbad=collections.Counter()
for m in M:
    for l in open(f'full_{m}.jsonl'):
        r=json.loads(l)
        if not r.get('ruling'): bad[m]+=1; continue
        if r.get('quote_found') is False: qbad[m]+=1; continue
        R[r['id']][m]=r['ruling']
def src(k,s): return {'A':items[k]['a_is'],'B':'gpt' if items[k]['a_is']=='claude' else 'claude'}.get(s,s)
out=[];C=collections.Counter();W=collections.Counter();unan=0
for k,it in items.items():
    v=R.get(k,{}); why=''
    vc=collections.Counter(x.get('paper_verdict') for x in v.values()).most_common()
    if not vc or vc[0][1]<2: why='no majority on verdict'
    verdict=vc[0][0] if vc and vc[0][1]>=2 else None
    side=None
    if verdict in('yes','borderline'):
        sc=collections.Counter(x.get('scenario_side') for x in v.values() if x.get('paper_verdict')==verdict).most_common()
        if not sc or sc[0][1]<2: why=why or 'no majority on scenarios'
        else:
            side=src(k,sc[0][0])
            if side=='neither': why='majority says both lists wrong'
    if len(v)==3 and len({x.get('paper_verdict') for x in v.values()})==1 and len({x.get('scenario_side') for x in v.values()})==1: unan+=1
    st='human' if why else 'resolved'; C[st]+=1
    if not why: W[side or ('verdict:'+str(verdict))]+=1
    out.append({'id':k,'set':it['set'],'reason':it['reason'],'status':st,'why_human':why,'verdict':verdict,'scenario_winner':side,'rulings':len(v)})
json.dump(out,open('rulings.json','w'),ensure_ascii=False)
print('papers',len(out),dict(C),'unanimous',unan); print('winner',dict(W)); print('why',collections.Counter(o['why_human'] for o in out if o['why_human']))
print('bad',dict(bad),'quote not found',dict(qbad))
print('verdict',collections.Counter(o['verdict'] for o in out))
