# numbers behind the supplementary tables -> work/si_tables.json
from common import *
from sectors import SEC,EMIT
import json as J
src=open('analysis/fig3_target_world.py').read().split("fig=plt.figure")[0];exec(src)
out={}
# S2 decision routes
lab={'agree':'Both models agree','screened_out':'Set aside at screening by both models','debate_claude':'Debate: Claude record','debate_gpt':'Debate: GPT record','debate_either':'Debate: either record','debate_no_scenario':'Debate: no scenario','human':'Decided by human readers'}
t=pd.crosstab(P.decided_by,P.verdict).reindex(columns=['yes','borderline','no','unclear']).fillna(0).astype(int)
out['S2']=[[lab[i]]+t.loc[i].tolist()+[int(t.loc[i].sum())] for i in lab]+[['Total']+t.sum().tolist()+[int(t.values.sum())]]
# S10 sectors
K2=pd.read_pickle('work/SEC.pkl');YY=Y if 'sectors' in Y else Y.merge(K2,on='key')
rows=[]
for n,_ in SEC:
    d=YY[YY.sectors.str.split(';').apply(lambda x:n in x)];Rr=d[d.rcpssp];e=d.end.dropna();e=e[e>=2020]
    m=R[R.sectors.str.split(';').apply(lambda x:n in x)]
    rows.append([n,len(d),len(Rr)]+[round(100*Rr['l_'+l].mean()) for l in ['1.9','2.6','4.5','6.0','7.0','8.5']]+[round(100*(~d['std']).mean()),round(100*(e<=2050).mean()),len(m)]+([round(100*m['has_'+c].mean()) for c in T]+[round(100*m.anyt.mean()),round(100*m.lowonly.mean())] if len(m)>=15 else ['–']*7))
out['S10']=rows
# S11 countries
TY={'CHN':2060,'USA':2050,'GBR':2050,'IND':2070,'BRA':2050,'SWE':2045,'FIN':2035,'CAN':2050,'AUS':2050,'ESP':2050,'FRA':2050,'ITA':2050,'CHE':2050,'JPN':2050,'KOR':2050,'DEU':2045}
NM=dict(zip(W['ISO_A3'],W['NAME']));rows=[]
for c,ty in TY.items():
    d=R[R.iso3==c];e=d.end.dropna();e=e[(e>=2020)&(e<=2100)]
    rows.append([NM.get(c,c),ty,int((Y.iso3==c).sum()),len(d),round(100*d.anyt.mean()) if len(d) else '–',len(e),round(100*(e>=ty).mean()) if len(e) else '–'])
d=R[R.iso3=='GLOBAL'];rows.append(['Global studies','–',int((Y.iso3=='GLOBAL').sum()),len(d),round(100*d.anyt.mean()),'–','–'])
out['S11']=rows
# S12 outcomes by kind of scenario (labels read scenario by scenario)
ON={'oE':'Emissions','oN':'Energy mix and demand','oC':'Cost and prices','oJ':'Economy and jobs','oT':'Temperature and climate','oH':'Air quality and health','oL':'Land, food and water','oR':'Carbon removal'};OC=list(ON)
Ga=G[G.key.isin(R.index)];Dn=Ga[Ga.hasout]
kinds=[('2 °C','T2'),('1.5 °C','T15'),('Net zero or neutrality','NZ'),('NDC or pledge','NDC'),('Other official target','POL'),('Any policy target','target'),('Standard low-forcing label only','LOWF'),('Baseline or reference','BASE'),('Other','OTHER')]
out['S12']=[[n,int(Ga[k].sum()),int(Dn[k].sum())]+[round(100*Dn[Dn[k]][c].mean()) for c in OC] for n,k in kinds];out['S12cols']=[ON[c] for c in OC]
# S11 extra: before / after the pledge for China

# S14 main shares with and without the papers of the second search
from scipy.stats import chi2_contingency as chi
def shares(D):
    I=D[D.domain.str.contains('impact')];Mm=D[D.domain.str.contains('mitigation')];y25=D[D.year==2025];y20=D[D.year==2020]
    return [len(D),round(100*D['std'].mean()),round(100*I['std'].mean()),round(100*Mm['std'].mean()),round(100*y20.g_RCP.mean()),round(100*y25.g_RCP.mean()),round(100*y25.g_SSP.mean()),round(100*I[I.rcpssp]['l_8.5'].mean())]
out['S14']=[['All papers']+shares(Y),['First search only']+shares(Y[Y.set=='first_search'])]
# S16 national mitigation studies before and after the national net-zero pledge (16 countries of Table S8)
PY={'CHN':2020,'USA':2021,'IND':2021,'GBR':2019,'BRA':2021,'CAN':2020,'DEU':2021,'JPN':2020,'KOR':2020,'AUS':2021,'ESP':2021,'FRA':2019,'ITA':2021,'SWE':2017,'FIN':2019,'CHE':2019}
def ba(cs):
    b=pd.concat([R[(R.iso3==c)&(R.year<=PY[c])] for c in cs]);a=pd.concat([R[(R.iso3==c)&(R.year>PY[c])] for c in cs])
    def pv(col):
        t=[[b[col].sum(),(~b[col]).sum()],[a[col].sum(),(~a[col]).sum()]]
        from scipy.stats import fisher_exact
        return chi(t)[1] if min(min(t))>=5 else fisher_exact(t)[1]
    return [len(b),round(100*b.anyt.mean(),1),round(100*b.has_NZ.mean(),1),len(a),round(100*a.anyt.mean(),1),round(100*a.has_NZ.mean(),1),'%.2g'%pv('anyt'),'%.2g'%pv('has_NZ')]
out['S16']=[['16 countries']+ba(list(PY)),['China']+ba(['CHN']),['15 other countries']+ba([c for c in PY if c!='CHN'])]
# S9x: mitigation studies of each emitting sector, 2016-2025
rows=[]
for n in EMIT:
    d=R[R.sectors.str.split(';').apply(lambda x:n in x)];e=d.end.dropna();e=e[(e>=2020)&(e<=2100)]
    rows.append([n,len(d),round(100*d.anyt.mean()),int(d.has_NZ.sum()),int(d.has_POL.sum()),round(100*(e>=2050).mean())])
out['S9x']=rows
J.dump(out,open('work/si_tables.json','w'),ensure_ascii=False,indent=0)
for k,v in out.items(): print(k,v[:3])
