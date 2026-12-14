"""Assign each paper a country or region and a map position from the study location written in the paper."""
import os
import numpy as np, pandas as pd
from locations import _build_iso3_lookup, loc_to_iso3
from geocoder import geocode

lookup = _build_iso3_lookup(); keys = sorted(lookup, key=lambda k: (-len(k), k))
P = pd.read_pickle('work/P.pkl')
locs = P.location.fillna('').unique()
iso = {l: (loc_to_iso3(l, lookup, keys) if l.strip() else None) for l in locs}
pos = {}
for l in locs:
    try: pos[l] = geocode(l)[:2] if l.strip() else (np.nan, np.nan)
    except Exception: pos[l] = (np.nan, np.nan)
P['iso3'] = P.location.fillna('').map(iso)
P['lat'] = P.location.fillna('').map(lambda l: pos[l][0]); P['lon'] = P.location.fillna('').map(lambda l: pos[l][1])
P.to_pickle('work/P.pkl')
Y = P[P.verdict.isin(['yes', 'borderline'])]
print('scenario studies', len(Y), 'with a map position', int(Y.lat.notna().sum()))
print(Y.iso3.value_counts(dropna=False).head(15))
