"""Map the study location written in a paper to a country (ISO3) or a world region."""
import re
import pandas as pd
import geopandas as gpd

REGION_ALIASES = {
    'global': 'GLOBAL', 'worldwide': 'GLOBAL', 'world': 'GLOBAL',
    'northern hemisphere': 'GLOBAL', 'southern hemisphere': 'GLOBAL',
    'europe': 'EUR', 'european union': 'EUR', 'eu': 'EUR', 'eu27': 'EUR',
    'iberian peninsula': 'EUR', 'scandinavia': 'EUR', 'mediterranean': 'EUR',
    'central europe': 'EUR', 'western europe': 'EUR', 'northern europe': 'EUR',
    'southern europe': 'EUR', 'eastern europe': 'EUR', 'baltic': 'EUR',
    'asia': 'ASIA', 'east asia': 'ASIA', 'south asia': 'ASIA',
    'central asia': 'ASIA', 'northeast asia': 'ASIA',
    'south-east asia': 'SEA', 'southeast asia': 'SEA',
    'africa': 'AFR', 'sub-saharan africa': 'AFR', 'subsaharan africa': 'AFR',
    'west africa': 'AFR', 'east africa': 'AFR', 'southern africa': 'AFR',
    'horn of africa': 'AFR', 'sahel': 'AFR',
    'north america': 'NAM', 'south america': 'SAM', 'latin america': 'SAM',
    'middle east': 'MEA', 'central america': 'CAM', 'caribbean': 'CAR',
    'arctic': 'ARC', 'antarctic': 'ANT', 'antarctica': 'ANT',
    'pacific': 'PAC', 'oceania': 'PAC', 'south pacific': 'PAC',
    'north atlantic': 'GLOBAL', 'atlantic': 'GLOBAL', 'north sea': 'GLOBAL',
    'usa': 'USA', 'united states': 'USA', 'us': 'USA', 'u.s.': 'USA',
    'united states of america': 'USA',
    'california': 'USA', 'texas': 'USA', 'florida': 'USA', 'alaska': 'USA',
    'new england': 'USA', 'midwest': 'USA', 'us southwest': 'USA',
    'us west': 'USA', 'us east': 'USA', 'great plains': 'USA',
    'colorado': 'USA', 'oregon': 'USA',
    'uk': 'GBR', 'united kingdom': 'GBR', 'britain': 'GBR', 'england': 'GBR',
    'scotland': 'GBR', 'wales': 'GBR', 'great britain': 'GBR',
    'china': 'CHN', 'tibetan plateau': 'CHN', 'tibet': 'CHN',
    'qinghai-tibet': 'CHN', 'qinghai-tibet plateau': 'CHN',
    'inner mongolia': 'CHN', 'north china plain': 'CHN',
    'northeast china': 'CHN', 'south china': 'CHN', 'north china': 'CHN',
    'east china': 'CHN', 'west china': 'CHN', 'mongolia': 'MNG',
    'taiwan': 'TWN', 'macao': 'CHN', 'hong kong': 'CHN',
    'iran': 'IRN', 'south korea': 'KOR', 'korea': 'KOR', 'north korea': 'PRK',
    'russia': 'RUS', 'russian federation': 'RUS',
    'czech republic': 'CZE', 'czechia': 'CZE',
    'vietnam': 'VNM', 'syria': 'SYR', 'congo': 'COD',
    'amazon': 'BRA', 'amazon basin': 'BRA', 'amazonia': 'BRA',
    'cerrado': 'BRA', 'pantanal': 'BRA',
    'andes': 'SAM', 'patagonia': 'ARG',
    'sahara': 'AFR', 'congo basin': 'COD',
    'india': 'IND', 'himalaya': 'IND', 'himalayas': 'IND',
    'indo-gangetic plain': 'IND', 'kashmir': 'IND',
    'iberian': 'EUR', 'alps': 'EUR', 'alpine': 'EUR', 'pyrenees': 'EUR',
    'south africa': 'ZAF', 'turkey': 'TUR', 'türkiye': 'TUR',
    'egypt': 'EGY', 'kenya': 'KEN', 'ethiopia': 'ETH', 'ghana': 'GHA',
    'nigeria': 'NGA', 'morocco': 'MAR', 'algeria': 'DZA', 'tunisia': 'TUN',
    'pakistan': 'PAK', 'bangladesh': 'BGD', 'nepal': 'NPL',
    'sri lanka': 'LKA', 'thailand': 'THA', 'malaysia': 'MYS',
    'indonesia': 'IDN', 'philippines': 'PHL', 'cambodia': 'KHM',
    'myanmar': 'MMR', 'singapore': 'SGP',
    'australia': 'AUS', 'new zealand': 'NZL',
    'japan': 'JPN', 'canada': 'CAN', 'mexico': 'MEX', 'brazil': 'BRA',
    'argentina': 'ARG', 'chile': 'CHL', 'peru': 'PER', 'colombia': 'COL',
    'venezuela': 'VEN', 'bolivia': 'BOL', 'ecuador': 'ECU',
    'spain': 'ESP', 'italy': 'ITA', 'germany': 'DEU', 'france': 'FRA',
    'netherlands': 'NLD', 'belgium': 'BEL', 'switzerland': 'CHE',
    'austria': 'AUT', 'sweden': 'SWE', 'norway': 'NOR', 'finland': 'FIN',
    'denmark': 'DNK', 'poland': 'POL', 'portugal': 'PRT', 'greece': 'GRC',
    'ireland': 'IRL', 'romania': 'ROU', 'hungary': 'HUN', 'bulgaria': 'BGR',
    'serbia': 'SRB', 'croatia': 'HRV', 'slovenia': 'SVN', 'slovakia': 'SVK',
    'lithuania': 'LTU', 'latvia': 'LVA', 'estonia': 'EST',
    'iceland': 'ISL', 'cyprus': 'CYP', 'malta': 'MLT', 'luxembourg': 'LUX',
    'ukraine': 'UKR', 'belarus': 'BLR', 'moldova': 'MDA',
    'kazakhstan': 'KAZ', 'uzbekistan': 'UZB', 'kyrgyzstan': 'KGZ',
    'tajikistan': 'TJK', 'turkmenistan': 'TKM',
    'afghanistan': 'AFG', 'iraq': 'IRQ', 'jordan': 'JOR',
    'saudi arabia': 'SAU', 'lebanon': 'LBN', 'israel': 'ISR',
    'uae': 'ARE', 'oman': 'OMN', 'qatar': 'QAT', 'kuwait': 'KWT',
    'bahrain': 'BHR', 'yemen': 'YEM',
    'sudan': 'SDN', 'tanzania': 'TZA', 'uganda': 'UGA', 'rwanda': 'RWA',
    'burundi': 'BDI', 'mozambique': 'MOZ', 'madagascar': 'MDG',
    'malawi': 'MWI', 'zambia': 'ZMB', 'zimbabwe': 'ZWE', 'botswana': 'BWA',
    'namibia': 'NAM', 'angola': 'AGO', 'cameroon': 'CMR', 'senegal': 'SEN',
    'mali': 'MLI', 'niger': 'NER', 'chad': 'TCD', 'burkina faso': 'BFA',
    'guatemala': 'GTM', 'honduras': 'HND', 'el salvador': 'SLV',
    'nicaragua': 'NIC', 'costa rica': 'CRI', 'panama': 'PAN',
    'dominican republic': 'DOM', 'haiti': 'HTI', 'cuba': 'CUB',
    'jamaica': 'JAM', 'trinidad and tobago': 'TTO',
    'fiji': 'FJI', 'papua new guinea': 'PNG',
    'greenland': 'GRL',
}

CONTINENT_OF_ISO3 = {
    'GLOBAL': 'Global', 'EUR': 'Europe', 'AFR': 'Africa', 'ASIA': 'Asia',
    'SEA': 'Asia', 'NAM': 'North America', 'SAM': 'South America',
    'MEA': 'Asia', 'CAM': 'North America', 'CAR': 'North America',
    'ARC': 'Polar', 'ANT': 'Polar', 'PAC': 'Oceania',
}


def _build_iso3_lookup():
    """name(lower) -> ISO3 dict, from Natural Earth 110m + REGION_ALIASES."""
    import geopandas as gpd
    gpkg = 'data/ne_110m_countries.gpkg'
    g = gpd.read_file(gpkg)[['NAME', 'NAME_LONG', 'ADMIN', 'ADM0_A3']]
    out = {}
    for _, r in g.iterrows():
        iso = r['ADM0_A3']
        for c in ('NAME', 'NAME_LONG', 'ADMIN'):
            if pd.notna(r[c]):
                out[str(r[c]).lower().strip()] = iso
    out.update(REGION_ALIASES)
    return out


def loc_to_iso3(loc, lookup, substr_keys=None):
    """Map free-text Study Location → ISO3-or-region. Returns 'OTHER' if unmappable.

    Resolution order (longest match wins):
      1. exact match
      2. parenthetical stripped, then 'the ' prefix stripped
      3. comma-separated tokens, longest first
      4. substring match against any alias key (longest alias wins)
    """
    if pd.isna(loc) or not str(loc).strip():
        return None
    s_orig = str(loc).lower().strip()
    s = re.sub(r'\s*\([^)]*\)', '', s_orig).strip()
    s = re.sub(r'[–—]', '-', s)
    s = re.sub(r'\s+', ' ', s)
    if s in lookup: return lookup[s]
    s2 = re.sub(r'^the\s+', '', s).strip()
    if s2 in lookup: return lookup[s2]
    # comma-separated tokens, longest first
    # Ties on length must break alphabetically: set iteration order is
    # randomised per process, so `key=len` alone makes the mapping
    # non-reproducible across runs.
    toks = sorted({t.strip() for t in re.split(r'[,/]', s) if t.strip()},
                  key=lambda t: (-len(t), t))
    for t in toks:
        if t in lookup: return lookup[t]
    # substring match against the longest applicable alias
    if substr_keys is None:
        substr_keys = sorted(lookup.keys(), key=lambda k: (-len(k), k))
    for k in substr_keys:
        if len(k) >= 4 and re.search(rf'\b{re.escape(k)}\b', s):
            return lookup[k]
    # ocean / sea heuristic
    if any(w in s for w in ('ocean', 'sea ', ' sea', 'gulf', 'bay')):
        return 'GLOBAL'
    return 'OTHER'


