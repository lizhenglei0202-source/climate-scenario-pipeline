"""Check one batch of scenario labels: every scenario labelled once, valid codes, evidence found in the record.
Usage (from the repository root): python target_labels/check_labels.py b00"""
import sys,re
b=sys.argv[1];inp={}
for l in open(f'work/target_batches/{b}.txt'):
    m=re.match(r'(P\d+\.\d+) \|',l)
    if m: inp[m.group(1)]=l
LAB={'T15','T2','NZ','NDC','POL','LOWF','BASE','OTHER'};OUT=set('ENCJTHLRO')
seen={};bad=[]
try: lines=open(f'data/target_labels/{b}.tsv').read().split('\n')
except FileNotFoundError: print('no output file');sys.exit(1)
for l in lines:
    if not l.strip(): continue
    p=l.split('\t')
    if len(p)!=4: bad.append(('columns',l[:80]));continue
    sid,lab,out,ev=[x.strip() for x in p]
    if sid not in inp: bad.append(('unknown sid',sid));continue
    if sid in seen: bad.append(('duplicate',sid));continue
    seen[sid]=1;ls=set(lab.split(','))
    if not ls or ls-LAB: bad.append(('bad label',sid+' '+lab))
    if ({'BASE','OTHER'}&ls) and len(ls)>1: bad.append(('BASE/OTHER must be alone',sid))
    if out!='-' and set(out.split(','))-OUT: bad.append(('bad outcome',sid+' '+out))
    if ls&{'T15','T2','NZ','NDC','POL'}:
        n=lambda s:re.sub(r'\s+',' ',s).lower()
        if ev=='-' or len(ev.split())<3 or n(ev) not in n(inp[sid]): bad.append(('evidence not in line',sid+' :: '+ev[:70]))
miss=[s for s in inp if s not in seen]
if miss: bad.append(('missing',f'{len(miss)} e.g. {miss[:8]}'))
for x in bad[:60]: print(*x)
print('OK' if not bad else f'{len(bad)} problems', len(seen),'of',len(inp))
