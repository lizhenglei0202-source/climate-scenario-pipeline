#!/usr/bin/env python3
"""Debate on a paper where the two readings differ: one judging model reads the text of the paper and the two
records, shown as A and B without the names of the models that wrote them, and rules between them.
Usage: python3 judge.py MODEL items.jsonl out.jsonl [n_first] [threads]"""
import json,os,sys,time,threading,urllib.request,concurrent.futures as cf,re
# an OpenAI-compatible endpoint; set LLM_BASE_URL and LLM_API_KEY in the environment
BASE,KEY=os.environ['LLM_BASE_URL'].rstrip('/'),os.environ['LLM_API_KEY']
model,inp,outp=sys.argv[1:4]; N=int(sys.argv[4]) if len(sys.argv)>4 else 0; T=int(sys.argv[5]) if len(sys.argv)>5 else 6
SYS="""You are checking two independent extractions (A and B) of the same climate-research paper against the paper text.
Definitions:
- runs_forward_scenario = "yes" if the paper itself runs or analyses forward-looking climate/emission/socio-economic scenarios (e.g. RCPs, SSPs, SRES, warming levels, own future pathways) producing projections for future periods; "borderline" if it only uses scenario outputs marginally (e.g. one illustrative future case, scenarios only in a sensitivity check, uses projections produced by others without analysing scenarios); "no" if it does not (including reviews that only report other studies' scenarios); "unclear" if the text given is insufficient to decide.
- scenarios = the distinct scenarios the paper itself uses for its own results (not ones it merely cites).
Task: decide which extraction is more correct, using only the paper text.
Return ONLY a JSON object:
{"paper_verdict": "yes|borderline|no|unclear",
 "paper_side": "A|B|both|neither",          // whose runs_forward_scenario matches your verdict
 "scenario_side": "A|B|both|neither|na",     // whose scenario list is closer to the truth; na if verdict is no/unclear
 "correct_scenarios": ["short names of the scenarios the paper itself uses"],
 "quote": "one verbatim sentence from the paper text that supports your ruling",
 "reason": "one or two sentences"}"""
done=set()
if os.path.exists(outp):
    for l in open(outp):
        try: done.add(json.loads(l)['id'])
        except: pass
items=[json.loads(l) for l in open(inp)]
if N: items=items[:N]
items=[i for i in items if i['id'] not in done]
lock=threading.Lock()
def call(it):
    pack=open(os.path.join(os.path.dirname(inp),'packs',it['id']+'.txt'),errors='replace').read()[:40000]
    user=f"PAPER TEXT:\n{pack}\n\nEXTRACTION A:\n{json.dumps(it['A'],ensure_ascii=False)}\n\nEXTRACTION B:\n{json.dumps(it['B'],ensure_ascii=False)}"
    body=json.dumps({'model':model,'messages':[{'role':'system','content':SYS},{'role':'user','content':user}],'temperature':0}).encode()
    for att in range(4):
        try:
            req=urllib.request.Request(BASE+'/chat/completions',data=body,headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json'})
            r=json.load(urllib.request.urlopen(req,timeout=300))
            txt=r['choices'][0]['message']['content'] or ''
            m=re.search(r'\{.*\}',txt,re.S); j=json.loads(m.group(0)) if m else None
            qok=None
            if j and j.get('quote'):
                nz=lambda s:re.sub(r'[^a-z0-9]','',s.lower()); q=nz(j['quote']); qok=len(q)>10 and q in nz(pack)
            rec={'id':it['id'],'model':model,'ruling':j,'quote_found':qok,'usage':r.get('usage'),'raw':None if j else txt}
            with lock:
                with open(outp,'a') as w: w.write(json.dumps(rec,ensure_ascii=False)+'\n')
            return
        except Exception as e:
            err=str(e); time.sleep(5*(att+1))
    with lock:
        with open(outp,'a') as w: w.write(json.dumps({'id':it['id'],'model':model,'error':err})+'\n')
with cf.ThreadPoolExecutor(T) as ex: list(ex.map(call,items))
print('done',model,len(items))
