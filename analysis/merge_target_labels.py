# merge the scenario labels of the mitigation studies -> work/TAG.pkl (one row per scenario of a mitigation study)
import pandas as pd,glob,re
I=pd.read_csv('data/target_labels/index.csv');rows=[]
for f in sorted(glob.glob('data/target_labels/b*.tsv')):
    for l in open(f):
        if l.strip():
            p=[x.strip() for x in l.rstrip('\n').split('\t')];rows.append(p)
L=pd.DataFrame(rows,columns=['sid','lab','outc','ev']);G=I.merge(L,on='sid',how='left');assert G.lab.notna().all() and len(G)==len(I)
for c in ['T15','T2','NZ','NDC','POL','LOWF','BASE','OTHER']: G[c]=G.lab.apply(lambda x:c in x.split(','))
for c in 'ENCJTHLRO': G['o'+c]=G.outc.apply(lambda x:c in x.split(','))
G['target']=G[['T15','T2','NZ','NDC','POL']].any(axis=1);G['hasout']=G.outc!='-'
G.to_pickle('work/TAG.pkl')
if __name__=='__main__':
    print(len(G),G[['T15','T2','NZ','NDC','POL','LOWF','BASE','OTHER','target']].sum().to_dict())
