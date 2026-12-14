# every number quoted in Sections 3.1-3.3 and 3.5, all papers counted together
from common import *
from scipy.stats import chi2_contingency as chi, spearmanr
P,Y,S=load();K=pd.read_pickle('work/SEC.pkl');Y=Y.merge(K,on='key')
pc=lambda x:round(100*x,1)
print('papers',len(P),P.verdict.value_counts().to_dict(),'studies',len(Y),'scenarios',len(S[S.key.isin(Y.key)]))
print('scen per study median',Y.n_scen.median(),'IQR',Y.n_scen.quantile([.25,.75]).tolist(),'mean',round(Y.n_scen.mean(),2))
print('year range',Y.year.min(),Y.year.max(),'missing',Y.year.isna().sum())
print('std any',pc(Y['std'].mean()),'own only',pc((~Y['std']).mean()))
Sy=S[S.key.isin(Y.key)];print('scenario src',(100*Sy.src.value_counts(normalize=True)).round(1).to_dict(),'n',len(Sy))
for d in ['impact','adaptation','mitigation','land_use']: print(d,int(Y.domain.str.contains(d).sum()))
# trends
for y in [2005,2010,2015,2020,2022,2023,2024,2025]:
    d=Y[Y.year==y];print(y,len(d),'SRES',pc(d.g_SRES.mean()),'RCP',pc(d.g_RCP.mean()),'SSP',pc(d.g_SSP.mean()),'own',pc((~d['std']).mean()))
t=Y.groupby('year')[['g_SRES','g_RCP','g_SSP']].mean();print('RCP peak',t.g_RCP.idxmax(),pc(t.g_RCP.max()),'SSP passes RCP',t[(t.g_SSP>t.g_RCP)].index.min())
# geography
C=Y[~Y.iso3.isin(AGG)&Y.iso3.notna()];cn=C.groupby('iso3').size().sort_values(ascending=False)
print('global',int((Y.iso3=='GLOBAL').sum()),'country studies',len(C),'countries',len(cn),'top10',cn.head(10).to_dict(),'top3 share',pc(cn.head(3).sum()/len(C)),'top10 share',pc(cn.head(10).sum()/len(C)))
for c in cn.head(10).index:
    d=C[C.iso3==c];r=d[d.year>=2021];print(c,len(d),'own only',pc((~d['std']).mean()),'SSP since 2021',pc(r.g_SSP.mean()),'RCP since 2021',pc(r.g_RCP.mean()),'8.5 among rcpssp',pc(d[d.rcpssp]['l_8.5'].mean()))
g=Y[Y.iso3=='GLOBAL'];print('GLOBAL own only',pc((~g['std']).mean()),'SSP since 2021',pc(g[g.year>=2021].g_SSP.mean()))
top=cn.head(10).index;tab=[[(~C[C.iso3==c]['std']).sum(),C[C.iso3==c]['std'].sum()] for c in top];print('own-only across top10 chi p=%.2g'%chi(tab)[1])
tab=[[C[(C.iso3==c)&(C.year>=2021)].g_SSP.sum(),(~C[(C.iso3==c)&(C.year>=2021)].g_SSP).sum()] for c in top];print('SSP since 2021 across top10 chi p=%.2g'%chi(tab)[1])
# SSP combos
ss=Sy[Sy.gen=='SSP'];ss=ss.assign(ssp=ss.fam.str.extract(r'(SSP\d)')[0]);print('SSP scen',len(ss),(100*ss.ssp.value_counts(normalize=True)).round(1).to_dict())
four=ss.fam.isin(['SSP1-2.6','SSP2-4.5','SSP3-7.0','SSP5-8.5']);hasl=ss.level!='';print('with level',int(hasl.sum()),'four tier-1 share of those with level',pc(four.sum()/hasl.sum()),'of all',pc(four.mean()));print(ss.fam.value_counts().head(12).to_dict())
rc=Sy[Sy.gen=='RCP'];print('RCP scen',len(rc),(100*rc.fam.value_counts(normalize=True)).round(1).head(6).to_dict())
# type x family
I=Y[Y.domain.str.contains('impact')];M=Y[Y.domain.str.contains('mitigation')];Io=Y[Y.domain.str.contains('impact')&~Y.domain.str.contains('mitigation')];Mo=Y[Y.domain.str.contains('mitigation')&~Y.domain.str.contains('impact')]
print('impact',len(I),'std',pc(I['std'].mean()),'mitigation',len(M),'std',pc(M['std'].mean()),'p=%.2g'%chi([[I['std'].sum(),(~I['std']).sum()],[M['std'].sum(),(~M['std']).sum()]])[1])
print('impact-only',len(Io),pc(Io['std'].mean()),'mitigation-only',len(Mo),pc(Mo['std'].mean()))
from sectors import SEC,EMIT
for n,_ in SEC:
    d=Y[Y.sectors.str.split(';').apply(lambda x:n in x)];e=d.end.dropna();e=e[e>=2020];R_=d[d.rcpssp]
    print(n,len(d),'stop<=2050',pc((e<=2050).mean()),'to2100',pc((e>=2100).mean()),'8.5',pc(R_['l_8.5'].mean()),'4.5',pc(R_['l_4.5'].mean()),'<=2.6',pc((R_['l_2.6']|R_['l_1.9']).mean()),'own',pc((~d['std']).mean()))
print('no sector',int((Y.sectors=='').sum()))
R_=I[I.rcpssp];nl=R_[['l_1.9','l_2.6','l_3.4','l_4.5','l_6.0','l_7.0','l_8.5']].sum(axis=1)
print('impact rcpssp',len(R_),'8.5',pc(R_['l_8.5'].mean()),'4.5',pc(R_['l_4.5'].mean()),'<=2.6',pc((R_['l_2.6']|R_['l_1.9']).mean()),'8.5 with lower',pc((R_['l_8.5']&(nl>1)).sum()/R_['l_8.5'].sum()),'single level',pc((nl==1).mean()),'8.5 only',pc((R_['l_8.5']&(nl==1)).mean()))
print('bau wording among 8.5 users:',pc((R_[R_['l_8.5']].bau!='').mean()),R_[R_['l_8.5']].bau.str.lower().str[:25].value_counts().head(8).to_dict())
e=Y.end.dropna();e=e[e>=2020];print('end year known',len(e),'to 2100',pc((e==2100).mean()),'>=2100',pc((e>=2100).mean()),'<=2050',pc((e<=2050).mean()),'2051-2099',pc(((e>2050)&(e<2100)).mean()),'==2050',pc((e==2050).mean()))
