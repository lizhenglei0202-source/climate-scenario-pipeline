from common import *
from scipy.stats import chi2_contingency as chi, fisher_exact
src=open('analysis/fig3_target_world.py').read().split("fig=plt.figure")[0];exec(src)
def p2(a,b,col='anyt'):
    t=[[a[col].sum(),(~a[col]).sum()],[b[col].sum(),(~b[col]).sum()]];return chi(t)[1] if min(min(t))>=5 else fisher_exact(t)[1]
print('N',len(R),'any %.1f'%(100*R.anyt.mean()),'lowonly %.1f'%(100*R.lowonly.mean()),{t:round(100*R['has_'+t].mean(),1) for t in T},'temp %.1f'%(100*(R.has_T2|R.has_T15).mean()))
gl=R[R.iso3=='GLOBAL'];na=R[~R.iso3.isin(AGG)];print('global %.1f n%d national %.1f n%d p=%.2g'%(100*gl.anyt.mean(),len(gl),100*na.anyt.mean(),len(na),p2(gl,na)))
for a,b in [('CHN','USA'),('IND','CHN'),('GBR','USA')]:
    A,B=R[R.iso3==a],R[R.iso3==b];print(a,b,'%.1f %.1f p=%.3g'%(100*A.anyt.mean(),100*B.anyt.mean(),p2(A,B)))
print('NZ by period',(100*R.groupby(pd.cut(R.year,[2015,2018,2020,2022,2025])).has_NZ.mean()).round(1).to_dict(),'any',(100*R.groupby(pd.cut(R.year,[2015,2018,2020,2022,2025])).anyt.mean()).round(1).to_dict())
a,b=R[R.year<=2020],R[R.year>=2021];print('NZ <=2020 %.1f vs >=2021 %.1f p=%.2g ; any p=%.2g'%(100*a.has_NZ.mean(),100*b.has_NZ.mean(),p2(a,b,'has_NZ'),p2(a,b)))
print('national NZ: ',{c:(int(R[(R.iso3==c)].has_NZ.sum()),len(R[R.iso3==c])) for c in ['CHN','USA','IND','GBR','BRA','CAN','DEU','JPN']})
sec=lambda s:R[R.sectors.str.split(';').apply(lambda x:s in x)]
hi=pd.concat([sec('Road transport'),sec('Power')]).drop_duplicates(subset=None) if False else R[R.sectors.str.contains('Road transport|Power')];lo=R[R.sectors.str.contains('Livestock|Shipping|Forestry')&~R.sectors.str.contains('Road transport|Power')]
print('power/road %.1f n%d vs livestock/shipping/forestry %.1f n%d p=%.2g'%(100*hi.anyt.mean(),len(hi),100*lo.anyt.mean(),len(lo),p2(hi,lo)))
# reach target year
TY={'CHN':(2060,2020),'IND':(2070,2021),'USA':(2050,2021),'GBR':(2050,2019),'CAN':(2050,2020),'BRA':(2050,2021)}
def reach(d,ty):
    e=d.end.dropna();e=e[(e>=2020)&(e<=2100)];return int((e>=ty).sum()),len(e)
for c,(ty,py) in TY.items():
    print(c,ty,'all',reach(R[R.iso3==c],ty),'published after pledge',reach(R[(R.iso3==c)&(R.year>py)],ty),'pre',reach(R[(R.iso3==c)&(R.year<=py)],ty))
oth=R[R.iso3.isin(['USA','GBR','CAN','BRA'])];e=oth.end.dropna();e=e[(e>=2020)&(e<=2100)];c1=reach(R[R.iso3=='CHN'],2060);i1=reach(R[R.iso3=='IND'],2070)
print('others',(e>=2050).sum(),len(e),'CHN p=%.2g IND p=%.2g'%(chi([[c1[0],c1[1]-c1[0]],[(e>=2050).sum(),(e<2050).sum()]])[1],fisher_exact([[i1[0],i1[1]-i1[0]],[(e>=2050).sum(),(e<2050).sum()]])[1]))
c2=reach(R[(R.iso3=='CHN')&(R.year>2020)],2060);c0=reach(R[(R.iso3=='CHN')&(R.year<=2020)],2060);print('CHN after vs before pledge p=%.3g'%fisher_exact([[c2[0],c2[1]-c2[0]],[c0[0],c0[1]-c0[0]]])[1])
# outcomes: target scenarios vs baseline
ON={'oE':'Emissions','oN':'Energy mix and demand','oC':'Cost and prices','oJ':'Economy and jobs','oT':'Temperature and climate','oH':'Air quality and health','oL':'Land, food and water','oR':'Carbon removal'};OC=list(ON);Dn=G[G.hasout&G.key.isin(R.index)];tg=Dn[Dn.target];bs=Dn[Dn.BASE]
print('scenarios 2016+',int(G.key.isin(R.index).sum()),'target',int((G.target&G.key.isin(R.index)).sum()),'with outputs',len(tg),'baseline with outputs',len(bs))
for c in OC:
    t=[[tg[c].sum(),(~tg[c]).sum()],[bs[c].sum(),(~bs[c]).sum()]];print(ON[c],'target %.1f baseline %.1f p=%.2g'%(100*tg[c].mean(),100*bs[c].mean(),chi(t)[1]))
# paper-level: among papers with a target scenario with outputs, share reporting each
pk=tg.groupby('key')[OC].any();print('papers with target scen+outputs',len(pk),(100*pk.mean()).round(1).rename(index=ON).to_dict())
