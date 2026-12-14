from common import *
from scipy.stats import chi2_contingency as chi, fisher_exact, spearmanr
src=open('analysis/fig3_target_world.py').read().split("fig=plt.figure")[0];exec(src)
import gzip,warnings
warnings.filterwarnings('ignore')
from sectors import SEC,EMIT
pc=lambda x:round(100*x,1)
P,Y,S=load();K=pd.read_pickle('work/SEC.pkl');Y=Y.merge(K,on='key');W=world()
has=lambda D,s:D.sectors.str.split(';').apply(lambda x:s in x)
# ---- sectors: what the scenarios of mitigation studies vary (keywords in scenario name + description)
txt={}
for l in gzip.open('data/scenario_records.jsonl.gz','rt'):
    r=json.loads(l)
    if r['key'] in R.index: txt[r['key']]=' | '.join(str(s.get('name') or '')+' '+str(s.get('description') or '') for s in r['scenarios']).lower()
T_=pd.Series(txt);R['txt']=T_
KW={'carbon price or tax':r'carbon (tax|pric)|emissions? trading|\bets\b|cap.and.trade','renewable share':r'renewable|solar|wind|photovoltaic|\bpv\b','coal phase-out or retirement':r'coal (phase|retire|exit|ban)|phase.?out of coal|no new coal','electrification / electric vehicles':r'electrif|electric vehicle|\bevs?\b|heat pump','efficiency':r'efficien|retrofit|insulation','ccs / removal':r'\bccs\b|ccus|carbon capture|beccs|direct air','hydrogen or alternative fuels':r'hydrogen|ammonia|biofuel|sustainable aviation fuel|\bsaf\b|methanol|\blng\b','demand or behaviour':r'demand|behaviou?r|diet|modal shift|lifestyle','technology cost or deployment case':r'technolog|deployment|penetration|cost reduction|learning'}
# ---- sectors sizes over time & why : impact sectors by standard share
for s,_ in SEC:
    d=Y[has(Y,s)];print(s,len(d),'std',pc(d['std'].mean()),'median year',d.year.median(),'share 2021-25',pc((d.year>=2021).mean()))
# ---- UK etc: families since 2021
for c in ['GBR','AUS','USA','CAN','CHN','IND','KOR']:
    d=Y[(Y.iso3==c)&(Y.year>=2021)];print(c,len(d),'SSP',pc(d.g_SSP.mean()),'RCP',pc(d.g_RCP.mean()),'SRES',pc(d.g_SRES.mean()),'own only',pc((~d['std']).mean()),'RCP only',pc((d.g_RCP&~d.g_SSP).mean()))
gl=Y[(Y.iso3=='GLOBAL')&(Y.year>=2021)];print('GLOBAL',len(gl),'SSP',pc(gl.g_SSP.mean()),'RCP only',pc((gl.g_RCP&~gl.g_SSP).mean()))
nat=Y[~Y.iso3.isin(AGG)&(Y.year>=2021)];print('national all',len(nat),'SSP',pc(nat.g_SSP.mean()),'RCP only',pc((nat.g_RCP&~nat.g_SSP).mean()))
# ---- Fig 4 material
C=Y[~Y.iso3.isin(AGG)&Y.iso3.notna()]
nd=pd.read_csv('data/ndgain_country_index.csv')[['ISO3','2024']].rename(columns={'ISO3':'iso3','2024':'nd_gain'}).dropna()
d=nd.merge(C.groupby('iso3').size().rename('n').reset_index(),on='iso3',how='left').fillna({'n':0})
q=d.nd_gain.quantile([1/3,2/3]).values;d['vc']=np.where(d.nd_gain<q[0],2,np.where(d.nd_gain<q[1],1,0))
print('countries with index',len(d),'zero studies',int((d.n==0).sum()),'in most vulnerable third zero',int(((d.n==0)&(d.vc==2)).sum()),'n third',d.groupby('vc').size().to_dict())
print('spearman all',spearmanr(d.nd_gain,d.n),'n>0',spearmanr(d[d.n>0].nd_gain,d[d.n>0].n),len(d[d.n>0]))
print('median studies per country by tercile',d.groupby('vc').n.median().to_dict(),'sum',d.groupby('vc').n.sum().to_dict(),'share',(d.groupby('vc').n.sum()/d.n.sum()*100).round(1).to_dict())
mv=d[d.vc==2].sort_values('n',ascending=False);print('most vulnerable top',[(a,int(b)) for a,b in zip(mv.iso3.head(8),mv.n.head(8))],'top3 share of the tercile',pc(mv.n.head(3).sum()/mv.n.sum()),'<=20',int((mv.n<=20).sum()),'<=5',int((mv.n<=5).sum()))
vc=dict(zip(d.iso3,d.vc));C=C.assign(vc=C.iso3.map(vc))
for a,b in [(2000,2015),(2016,2020),(2021,2025)]:
    x=C[(C.year>=a)&(C.year<=b)&C.vc.notna()];print(a,b,len(x),'most vulnerable share',pc((x.vc==2).mean()),'least',pc((x.vc==0).mean()))
x1=C[(C.year<=2015)&C.vc.notna()];x2=C[(C.year>=2021)&C.vc.notna()];print('p trend %.3g'%chi([[(x1.vc==2).sum(),(x1.vc!=2).sum()],[(x2.vc==2).sum(),(x2.vc!=2).sum()]])[1])
for v in [2,1,0]:
    x=C[C.vc==v];print('tercile',v,len(x),'adaptation',pc(x.domain.str.contains('adaptation').mean()),'mitigation',pc(x.domain.str.contains('mitigation').mean()),'std',pc(x['std'].mean()),'SSP since 2021',pc(x[x.year>=2021].g_SSP.mean()),'water',pc(has(x,'Water').mean()),'crops',pc(has(x,'Crops').mean()),'health',pc(has(x,'Health').mean()),'eco',pc(has(x,'Ecosystems and species').mean()))
a=C[C.vc==2];b=C[C.vc==0]
for col,f in [('crops',lambda x:has(x,'Crops')),('adapt',lambda x:x.domain.str.contains('adaptation')),('health',lambda x:has(x,'Health')),('std',lambda x:x['std'])]:
    print(col,'p=%.3g'%chi([[f(a).sum(),(~f(a)).sum()],[f(b).sum(),(~f(b)).sum()]])[1])
NE=dict(zip(W['ISO_A3'],W['CONTINENT']));AG={'EUR':'Europe','NEU':'Europe','AFR':'Africa','ASIA':'Asia','SEA':'Asia','MEA':'Asia','NAM':'North America','CAM':'North America','CAR':'North America','SAM':'South America','PAC':'Oceania','GLOBAL':'Global'}
Y['cont']=Y.iso3.map(lambda x:AG.get(x) or NE.get(x))
tab={}
for c in ['Africa','Asia','Europe','North America','South America','Oceania','Global']:
    x=Y[Y.cont==c];tab[c]=[len(x)]+[pc(has(x,s).mean()) for s in ['Crops','Forestry and land use','Water','Ecosystems and species','Health','Air quality']]
print(pd.DataFrame(tab,index=['n','Crops','Forestry','Water','Eco','Health','AirQ']).T.to_string())
x=Y[Y.cont.isin(['Africa','Asia','Europe','North America','South America','Oceania'])];print('health by region p=%.3g'%chi(pd.crosstab(x.cont,has(x,'Health')))[1],'crops p=%.3g'%chi(pd.crosstab(x.cont,has(x,'Crops')))[1],'water p=%.3g'%chi(pd.crosstab(x.cont,has(x,'Water')))[1])
h=Y[has(Y,'Health')];print('health studies',len(h),'global',pc((h.iso3=='GLOBAL').mean()),'top countries',h[~h.iso3.isin(AGG)].iso3.value_counts().head(5).to_dict(),'in most vulnerable third',int(h.iso3.map(vc).eq(2).sum()))
