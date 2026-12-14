import gzip,json,re,pandas as pd,numpy as np
SEC=[('Power',r'electricit|power (sector|system|plant|generation|grid)|renewable|solar|photovoltaic|wind (power|energy|farm)|hydropower|coal.fired|nuclear'),
('Heating and buildings',r'heating|cooling (demand|load|energy)|building|residential|household|dwelling|air.condition'),
('Industry',r'industr|steel|\biron\b|cement|chemical|petrochem|refiner|manufactur|coking|alumin'),
('Road transport',r'transport|vehicle|\bcars?\b|truck|freight|\bEVs?\b|traffic|mobility'),
('Shipping and aviation',r'shipping|maritime|aviation|aircraft|vessel'),
('Livestock',r'livestock|cattle|dairy|grazing|pasture|rangeland|manure'),
('Crops',r'crop|yield|wheat|maize|rice|soybean|fertili[sz]er|irrigat|agricultur'),
('Forestry and land use',r'forest|land.use|deforest|afforest|timber|wildfire'),
('Water',r'streamflow|runoff|hydrolog|water (resource|availab|supply|demand|quality)|flood|drought|groundwater|river'),
('Ecosystems and species',r'species|biodiversity|habitat|ecosystem|suitab|coral|fish'),
('Health',r'health|mortality|disease|malaria|dengue|heat stress'),
('Air quality',r'air quality|pm2\.5|ozone|air pollut|aerosol')]
EMIT=['Power','Heating and buildings','Industry','Road transport','Shipping and aviation','Livestock']
def endy_dummy(): pass
def endy(t):
    ys=[int(x) for x in re.findall(r'(?<!\d)(20\d\d|21\d\d|22\d\d)(?!\d)',t or '')];return max(ys) if ys else np.nan
def main():
    rows=[]
    for l in gzip.open('data/scenario_records.jsonl.gz','rt'):
        r=json.loads(l)
        if r['runs_forward_scenario'] not in('yes','borderline'): continue
        t=(r.get('summary') or '')+' '+' '.join((o.get('variable') or '') for s in r['scenarios'] for o in (s.get('outputs') or []))
        hit=[n for n,p in SEC if re.search(p,t,re.I)]
        e=[endy(str(s.get('time_horizon'))+' '+str(s.get('model_time_span'))) for s in r['scenarios']]
        rows.append(dict(key=r['key'],sectors=';'.join(hit),end=np.nanmax(e) if len(e) and not np.all(np.isnan(e)) else np.nan))
    pd.DataFrame(rows).to_pickle('work/SEC.pkl')
    d=pd.DataFrame(rows);print(d.end.notna().mean(),d.end.describe())
if __name__=='__main__': main()
