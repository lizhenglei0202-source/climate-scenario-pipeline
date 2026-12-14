from common import *
from scipy.stats import chi2_contingency as chi, fisher_exact
src=open('analysis/fig3_target_world.py').read().split("fig=plt.figure")[0];exec(src)
import gzip
pc=lambda x:round(100*x,1)
def p2(a,b,col='anyt'):
    t=[[a[col].sum(),(~a[col]).sum()],[b[col].sum(),(~b[col]).sum()]];return chi(t)[1] if min(min(t))>=5 else fisher_exact(t)[1]
na=R[~R.iso3.isin(AGG)];cn=na.groupby('iso3').size().sort_values(ascending=False);print('top15 mitigation 2016+',cn.head(15).to_dict(),'countries',len(cn))
TY={'CHN':(2060,2020),'USA':(2050,2021),'IND':(2070,2021),'GBR':(2050,2019),'BRA':(2050,2021),'CAN':(2050,2020),'DEU':(2045,2021),'JPN':(2050,2020),'KOR':(2050,2020),'AUS':(2050,2021),'ESP':(2050,2021),'FRA':(2050,2019),'ITA':(2050,2021),'SWE':(2045,2017),'FIN':(2035,2019),'CHE':(2050,2019),'MYS':(2050,2021)}
def reach(d,ty):
    e=d.end.dropna();e=e[(e>=2020)&(e<=2100)];return int((e>=ty).sum()),len(e)
for c in cn.head(12).index:
    d=R[R.iso3==c];ty=TY.get(c);print(c,len(d),'any',pc(d.anyt.mean()),'NZ',int(d.has_NZ.sum()),'NDC',int(d.has_NDC.sum()),'POL',int(d.has_POL.sum()),'reach',reach(d,ty[0]) if ty else None)
# after / before pledge for countries with a pledge year
af=pd.concat([R[(R.iso3==c)&(R.year>py)] for c,(ty,py) in TY.items()]);bf=pd.concat([R[(R.iso3==c)&(R.year<=py)] for c,(ty,py) in TY.items()])
print('17 pledge countries: before n',len(bf),'any',pc(bf.anyt.mean()),'NZ',pc(bf.has_NZ.mean()),'| after n',len(af),'any',pc(af.anyt.mean()),'NZ',pc(af.has_NZ.mean()),'p any %.3g p NZ %.3g'%(p2(bf,af),p2(bf,af,'has_NZ')))
c_af=R[(R.iso3=='CHN')&(R.year>2020)];c_bf=R[(R.iso3=='CHN')&(R.year<=2020)];print('CHN before',len(c_bf),pc(c_bf.anyt.mean()),int(c_bf.has_NZ.sum()),'after',len(c_af),pc(c_af.anyt.mean()),int(c_af.has_NZ.sum()),'p NZ %.3g'%p2(c_bf,c_af,'has_NZ'))
print('share of national studies published after pledge',pc(len(af)/(len(af)+len(bf))))
r21=R[R.year>=2021];print('2021-2025 n',len(r21),'any',pc(r21.anyt.mean()),'none',pc((~r21.anyt).mean()))
gl=R[R.iso3=='GLOBAL'];print('global NZ',pc(gl.has_NZ.mean()),'T15',pc(gl.has_T15.mean()),'T2',pc(gl.has_T2.mean()),'national T15/T2',pc((na.has_T15|na.has_T2).mean()),'national NDC',pc(na.has_NDC.mean()),'global NDC',pc(gl.has_NDC.mean()),'national POL',pc(na.has_POL.mean()),'national NZ',pc(na.has_NZ.mean()))
# what do no-target studies contain
gg=G[G.key.isin(R.index)].groupby('key')[['BASE','OTHER','LOWF','target']].any();nt=gg[~gg.target]
print('no-target studies',len(nt),'have OTHER',pc(nt.OTHER.mean()),'only BASE/LOWF',pc((~nt.OTHER).mean()),'LOWF',pc(nt.LOWF.mean()))
print('std family among mitigation R',pc(R['std'].mean()),'among no-target',pc(R.loc[nt.index.intersection(R.index),'std'].mean()),'among target',pc(R[R.anyt]['std'].mean()))
# end year
e=R.end.dropna();e=e[(e>=2020)&(e<=2100)];print('mitigation end known',len(e),'<=2030',pc((e<=2030).mean()),'<=2050',pc((e<=2050).mean()),'==2050',pc((e==2050).mean()),'2051-2099',pc(((e>2050)&(e<2100)).mean()),'2100',pc((e>=2100).mean()))
et=R[R.anyt].end.dropna();et=et[(et>=2020)&(et<=2100)];print('target studies reach 2050',pc((et>=2050).mean()),'others',pc((R[~R.anyt].end.dropna()>=2050).mean()))
# sectors
txt={}
for l in gzip.open('data/scenario_records.jsonl.gz','rt'):
    r=json.loads(l)
    if r['key'] in R.index: txt[r['key']]=' '.join([str(r.get('summary') or '')]+[' '.join(str(s.get(k) or '') for k in ('name','description','quote')) for s in r['scenarios']])
KW={'IMO':r'\bIMO\b|International Maritime Organi[sz]ation','ICAO/CORSIA':r'\bICAO\b|CORSIA|International Civil Aviation','IEA NZE':r'Net Zero (Emissions )?by 2050|\bNZE\b','IEA STEPS/APS/SDS':r'\bSTEPS\b|Stated Policies|\bAPS\b|Announced Pledges|Sustainable Development Scenario','China dual carbon':r'dual.carbon|carbon peak|peak(ing)? (carbon|CO2|emissions) (before|by|in|around) 2030|carbon neutral\w* (before|by|in) 2060','EU Green Deal/Fit for 55':r'Fit.for.55|Green Deal|European Climate Law','ICE phase-out / ZEV':r'phase.?out of (internal combustion|ICE|gasoline|petrol|diesel)|ban on (the sale|sales) of|zero.emission vehicle (mandate|target|sales)|\bZEV\b','coal phase-out':r'coal phase.?out|phas\w+ out (of )?(unabated )?coal','renewable target':r'renewable (energy |electricity |portfolio )?(target|standard|share target)|100 ?% renewable','methane pledge':r'Global Methane Pledge','five-year plan':r'Five.Year Plan','GCCA/cement roadmap':r'GCCA|cement (technology )?roadmap','FAO':r'\bFAO\b'}
T_=pd.Series(txt)
for k,p in KW.items(): print('kw',k,int(T_.str.contains(p,case=(k in('IMO','FAO','IEA STEPS/APS/SDS')),regex=True).sum()))
secs=EMIT+['Crops','Forestry and land use']
for s in secs:
    d=R[R.sectors.str.split(';').apply(lambda x:s in x)];e=d.end.dropna();e=e[(e>=2020)&(e<=2100)]
    hit={k:int(T_.reindex(d.index).str.contains(p,case=(k in('IMO','FAO','IEA STEPS/APS/SDS')),regex=True).sum()) for k,p in KW.items()}
    print(s,len(d),'any',pc(d.anyt.mean()),'NZ',pc(d.has_NZ.mean()),int(d.has_NZ.sum()),'POL',int(d.has_POL.sum()),'end<=2030',pc((e<=2030).mean()),'<=2050',pc((e<=2050).mean()),'>=2050',pc((e>=2050).mean()),'n_end',len(e),{k:v for k,v in hit.items() if v})
# outcome by sector for target scenarios
Dn=G[G.hasout&G.key.isin(R.index)];tg=Dn[Dn.target]
for s in ['Power','Industry','Road transport','Heating and buildings']:
    ks=R[R.sectors.str.split(';').apply(lambda x:s in x)].index;d=tg[tg.key.isin(ks)];print('outc',s,len(d),{c:pc(d[c].mean()) for c in ['oE','oC','oJ','oH','oN']})
print('NZ scen with outputs',int(Dn.NZ.sum()),{c:pc(Dn[Dn.NZ][c].mean()) for c in ['oE','oC','oJ','oH','oN','oR']})
print('papers w target+outputs reporting cost or jobs or health',pc(tg.groupby('key')[['oC','oJ','oH']].any().any(axis=1).mean()),'all three',pc(tg.groupby('key')[['oC','oJ','oH']].any().all(axis=1).mean()))
