from common import *
import gzip
from scipy.stats import chi2_contingency as chi
P,Y,S=load();pc=lambda x:round(100*x,1)
names={}
for l in gzip.open('data/scenario_records.jsonl.gz','rt'):
    r=json.loads(l)
    if r['runs_forward_scenario'] in('yes','borderline'): names[r['key']]=' | '.join(str(s.get('name') or '')+' '+str(s.get('description') or '')[:200] for s in r['scenarios'])+' || '+str(r.get('climate_models') or '')
N=pd.Series(names);Y=Y.set_index('key');Y['txt']=N
for c,pat in [('GBR',r'UKCP|UKCIP'),('AUS',r'NARCliM|CSIRO|Climate Change in Australia|OzClim'),('USA',r'NCA|LOCA|MACA|NARCCAP|National Climate Assessment'),('CAN',r'CanESM|CanRCM|PCIC|CRCM'),('ESP',r'CORDEX|AEMET|ENSEMBLES|PRUDENCE'),('KOR',r'KMA|HadGEM3-RA'),('CHN',r'CORDEX|RegCM')]:
    d=Y[Y.iso3==c];own=d[~d['std']];print(c,len(d),'own-only',len(own),'pattern hit among own-only',int(own.txt.str.contains(pat,case=False).sum()),'among all',int(d.txt.str.contains(pat,case=False).sum()))
g=Y[Y.iso3=='GBR'];o=g[~g['std']];print(o.txt.str[:160].head(12).to_string())
# own-only by type for countries
for c in ['GBR','AUS','USA','CHN','IND']:
    d=Y[Y.iso3==c];print(c,'mitigation share',pc(d.domain.str.contains('mitigation').mean()),'impact share',pc(d.domain.str.contains('impact').mean()),'borderline share',pc((d.verdict=='borderline').mean()),'median year',d.year.median())
# wording for the high scenario among impact studies that run 8.5
I=Y[Y.domain.str.contains('impact')&Y.rcpssp&Y['l_8.5']];b=I.bau.str.lower()
cat=lambda s:'bau' if re.search(r'business.as.usual|\bbau\b',s) else ('worst' if re.search(r'worst|pessimis|extreme|high.end|upper',s) else ('high' if re.search(r'high|no.mitigation|no.policy|unmitigated|fossil',s) else ('none' if s=='' else 'other')))
k=b.apply(cat).value_counts();print('8.5 users',len(I),k.to_dict(),{a:pc(v/len(I)) for a,v in k.items()})
for per in [(2010,2019),(2020,2025)]:
    d=I[(I.year>=per[0])&(I.year<=per[1])];print(per,len(d),'bau wording',pc(d.bau.str.lower().str.contains(r'business.as.usual|\bbau\b').mean()))
a=I[(I.year>=2010)&(I.year<=2019)];c_=I[(I.year>=2020)&(I.year<=2025)];f=lambda d:d.bau.str.lower().str.contains(r'business.as.usual|\bbau\b')
print('p=%.3g'%chi([[f(a).sum(),(~f(a)).sum()],[f(c_).sum(),(~f(c_)).sum()]])[1])
# health / air quality trend
K=pd.read_pickle('work/SEC.pkl').set_index('key');Y['sectors']=K.sectors
for s in ['Health','Water','Crops','Ecosystems and species','Air quality']:
    h=Y.sectors.str.split(';').apply(lambda x:s in x);print(s,'share 2010-2019',pc(h[(Y.year>=2010)&(Y.year<=2019)].mean()),'2020-2025',pc(h[(Y.year>=2020)].mean()))
# vulnerable third: sector mix, and who studies
