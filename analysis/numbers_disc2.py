from common import *
from scipy.stats import chi2_contingency as chi, fisher_exact
import warnings;warnings.filterwarnings('ignore')
src=open('analysis/fig3_target_world.py').read().split("fig=plt.figure")[0];exec(src)
pc=lambda x:round(100*x,1)
P,Y,S=load();K=pd.read_pickle('work/SEC.pkl');Y=Y.merge(K,on='key');W=world()
has=lambda D,s:D.sectors.str.split(';').apply(lambda x:s in x)
e=Y.end.dropna();e=e[(e>=2020)];print('end n',len(e),'<=2050',pc((e<=2050).mean()),'2051-2099',pc(((e>2050)&(e<2100)).mean()),'>=2100',pc((e>=2100).mean()),'==2100',pc((e==2100).mean()),'==2050',pc((e==2050).mean()))
a=R[R.year<=2020];b=R[R.year>=2021];print('any target 2016-2020',len(a),pc(a.anyt.mean()),'2021-2025',len(b),pc(b.anyt.mean()),'p=%.3g'%chi([[a.anyt.sum(),(~a.anyt).sum()],[b.anyt.sum(),(~b.anyt).sum()]])[1])
print('2016-2018',pc(R[R.year<=2018].anyt.mean()),'2023-2025',pc(R[R.year>=2023].anyt.mean()))
C=Y[~Y.iso3.isin(AGG)&Y.iso3.notna()]
nd=pd.read_csv('data/ndgain_country_index.csv')[['ISO3','Name','2024']].rename(columns={'ISO3':'iso3','2024':'nd_gain'}).dropna()
d=nd.merge(C.groupby('iso3').size().rename('n').reset_index(),on='iso3',how='left').fillna({'n':0})
q=d.nd_gain.quantile([1/3,2/3]).values;d['vc']=np.where(d.nd_gain<q[0],2,np.where(d.nd_gain<q[1],1,0))
print('most vulnerable with zero:',d[(d.vc==2)&(d.n==0)].Name.tolist());print('<=20 lowest index:',[(a,int(b)) for a,b in d[(d.vc==2)&(d.n<=20)].sort_values('nd_gain')[['Name','n']].head(12).values])
vc=dict(zip(d.iso3,d.vc));C=C.assign(vc=C.iso3.map(vc));a=C[C.vc==2];b=C[C.vc==0]
for col,f in [('mitigation',lambda x:x.domain.str.contains('mitigation')),('water',lambda x:has(x,'Water'))]:
    print(col,pc(f(a).mean()),pc(f(b).mean()),'p=%.3g'%chi([[f(a).sum(),(~f(a)).sum()],[f(b).sum(),(~f(b)).sum()]])[1])
print([c for c in P.columns])
top=['CHN','USA','IND','BRA','CAN','IRN','AUS','KOR','GBR','ESP'];x=Y[Y.iso3.isin(top)&(Y.year>=2021)];print('SSP since 2021 top10 p=%.3g'%chi(pd.crosstab(x.iso3,x.g_SSP))[1])
for col in ['cmip','cmip_generation','climate_models']:
    if col in Y:
        for c in top: 
            dd=Y[(Y.iso3==c)&(Y.year>=2021)];print(col,c,len(dd),'CMIP6',pc(dd[col].astype(str).str.contains('CMIP6|6').mean()),'CORDEX/regional',pc(dd[col].astype(str).str.contains('CORDEX|RCM|RegCM|WRF|UKCP|NARCliM|LOCA|MACA',case=False).mean()))
print('emitting union',int(Y.sectors.str.split(';').apply(lambda x:any(s in x for s in EMIT)).sum()))
gl=R[R.iso3=='GLOBAL'];na=R[~R.iso3.isin(AGG)];print('global n',len(gl),'national n',len(na))
