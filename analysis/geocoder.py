"""Geocode every 'Study Location' string in our dataset to (lat, lon).

Rule:
- Country name → capital city coords
- City/region → that location's coords
- Continental/global aggregate ("Global", "Europe", "Africa", etc.) → marked as
  AGGREGATE, no point coord (excluded from marginal bars but kept in Excel)
- Unrecognised → NaN

Outputs:
- study_location_coords.csv with columns: location, lat, lon, level, source
- DataFrame importable for marginal-bar plotting
"""
from pathlib import Path
import pandas as pd
import numpy as np

# =============================================================================
# 1. Country name → capital (lat, lon)
# Format: 'name': (lat, lon)  — supports common aliases too
# =============================================================================
COUNTRY_CAPITAL = {
    # === Top-counted countries first ===
    'China': (39.9042, 116.4074),         # Beijing
    'United States': (38.8951, -77.0364), # Washington DC
    'U.S.': (38.8951, -77.0364),
    'USA': (38.8951, -77.0364),
    'US': (38.8951, -77.0364),
    'United States of America': (38.8951, -77.0364),
    'Contiguous United States': (39.0, -98.0),    # geographic centre
    'conterminous United States': (39.0, -98.0),
    'India': (28.6139, 77.2090),           # New Delhi
    'South Korea': (37.5665, 126.9780),    # Seoul
    'Korea': (37.5665, 126.9780),
    'Republic of Korea': (37.5665, 126.9780),
    'Australia': (-35.2809, 149.1300),     # Canberra
    'Brazil': (-15.7942, -47.8822),        # Brasilia
    'UK': (51.5074, -0.1278),              # London
    'United Kingdom': (51.5074, -0.1278),
    'Great Britain': (51.5074, -0.1278),
    'England': (51.5074, -0.1278),
    'Scotland': (55.9533, -3.1883),        # Edinburgh
    'Wales': (51.4816, -3.1791),           # Cardiff
    'Finland': (60.1699, 24.9384),         # Helsinki
    'Switzerland': (46.9479, 7.4474),      # Bern
    'Canada': (45.4215, -75.6996),         # Ottawa
    'Sweden': (59.3293, 18.0686),          # Stockholm
    'France': (48.8566, 2.3522),           # Paris
    'Germany': (52.5200, 13.4050),         # Berlin
    'Japan': (35.6762, 139.6503),          # Tokyo
    'Iran': (35.6892, 51.3890),            # Tehran
    'Netherlands': (52.3676, 4.9041),      # Amsterdam
    'Ethiopia': (9.0320, 38.7469),         # Addis Ababa
    'Greece': (37.9838, 23.7275),          # Athens
    'Spain': (40.4168, -3.7038),           # Madrid
    'Mexico': (19.4326, -99.1332),         # Mexico City
    'Italy': (41.9028, 12.4964),           # Rome
    'Austria': (48.2082, 16.3738),         # Vienna
    'Turkey': (39.9334, 32.8597),          # Ankara
    'Poland': (52.2297, 21.0122),          # Warsaw
    'Bangladesh': (23.8103, 90.4125),      # Dhaka
    'Portugal': (38.7223, -9.1393),        # Lisbon
    'Ireland': (53.3498, -6.2603),         # Dublin
    'Norway': (59.9139, 10.7522),          # Oslo
    'Hungary': (47.4979, 19.0402),         # Budapest
    'Pakistan': (33.6844, 73.0479),        # Islamabad
    'South Africa': (-25.7479, 28.2293),   # Pretoria
    'Nepal': (27.7172, 85.3240),           # Kathmandu
    'Czech Republic': (50.0755, 14.4378),  # Prague
    'Jordan': (31.9454, 35.9284),          # Amman
    'Kenya': (-1.2921, 36.8219),           # Nairobi
    'Russia': (55.7558, 37.6173),          # Moscow
    'Argentina': (-34.6037, -58.3816),     # Buenos Aires
    'Egypt': (30.0444, 31.2357),           # Cairo
    'Indonesia': (-6.2088, 106.8456),      # Jakarta
    'Nigeria': (9.0765, 7.3986),           # Abuja
    'Vietnam': (21.0285, 105.8542),        # Hanoi
    'Thailand': (13.7563, 100.5018),       # Bangkok
    'Philippines': (14.5995, 120.9842),    # Manila
    'Malaysia': (3.1390, 101.6869),        # Kuala Lumpur
    'Saudi Arabia': (24.7136, 46.6753),    # Riyadh
    'Belgium': (50.8503, 4.3517),          # Brussels
    'Romania': (44.4268, 26.1025),         # Bucharest
    'Denmark': (55.6761, 12.5683),         # Copenhagen
    'Bulgaria': (42.6977, 23.3219),        # Sofia
    'Croatia': (45.8150, 15.9819),         # Zagreb
    'Serbia': (44.7866, 20.4489),          # Belgrade
    'Slovenia': (46.0569, 14.5058),        # Ljubljana
    'Slovakia': (48.1486, 17.1077),        # Bratislava
    'Lithuania': (54.6872, 25.2797),       # Vilnius
    'Latvia': (56.9496, 24.1052),          # Riga
    'Estonia': (59.4370, 24.7536),         # Tallinn
    'Ukraine': (50.4501, 30.5234),         # Kyiv
    'Belarus': (53.9006, 27.5590),         # Minsk
    'Israel': (31.7683, 35.2137),          # Jerusalem
    'Iraq': (33.3152, 44.3661),            # Baghdad
    'Lebanon': (33.8886, 35.4955),         # Beirut
    'Syria': (33.5138, 36.2765),           # Damascus
    'Yemen': (15.3694, 44.1910),           # Sana'a
    'Oman': (23.5859, 58.4059),            # Muscat
    'UAE': (24.4539, 54.3773),             # Abu Dhabi
    'United Arab Emirates': (24.4539, 54.3773),
    'Kuwait': (29.3759, 47.9774),          # Kuwait City
    'Qatar': (25.2854, 51.5310),           # Doha
    'Bahrain': (26.2285, 50.5860),         # Manama
    'Sri Lanka': (6.9271, 79.8612),        # Colombo
    'Myanmar': (16.8409, 96.1735),         # Yangon
    'Cambodia': (11.5564, 104.9282),       # Phnom Penh
    'Laos': (17.9757, 102.6331),           # Vientiane
    'Mongolia': (47.8864, 106.9057),       # Ulaanbaatar
    'Kazakhstan': (51.1605, 71.4704),      # Astana
    'Uzbekistan': (41.2995, 69.2401),      # Tashkent
    'Afghanistan': (34.5553, 69.2075),     # Kabul
    'New Zealand': (-41.2865, 174.7762),   # Wellington
    'Singapore': (1.3521, 103.8198),
    'Taiwan': (25.0330, 121.5654),         # Taipei
    'Hong Kong': (22.3193, 114.1694),
    'Macao': (22.1987, 113.5439),
    'Chile': (-33.4489, -70.6693),         # Santiago
    'Peru': (-12.0464, -77.0428),          # Lima
    'Colombia': (4.7110, -74.0721),        # Bogotá
    'Venezuela': (10.4806, -66.9036),      # Caracas
    'Ecuador': (-0.1807, -78.4678),        # Quito
    'Bolivia': (-16.5000, -68.1500),       # La Paz
    'Paraguay': (-25.2637, -57.5759),      # Asunción
    'Uruguay': (-34.9011, -56.1645),       # Montevideo
    'Cuba': (23.1136, -82.3666),           # Havana
    'Morocco': (33.9716, -6.8498),         # Rabat
    'Algeria': (36.7378, 3.0865),          # Algiers
    'Tunisia': (36.8065, 10.1815),         # Tunis
    'Libya': (32.8872, 13.1913),           # Tripoli
    'Sudan': (15.5007, 32.5599),           # Khartoum
    'Tanzania': (-6.7924, 39.2083),        # Dar es Salaam
    'Uganda': (0.3476, 32.5825),           # Kampala
    'Ghana': (5.6037, -0.1870),            # Accra
    'Senegal': (14.7167, -17.4677),        # Dakar
    'Cameroon': (3.8480, 11.5021),         # Yaoundé
    'Madagascar': (-18.8792, 47.5079),     # Antananarivo
    'Mozambique': (-25.9692, 32.5732),     # Maputo
    'Zambia': (-15.3875, 28.3228),         # Lusaka
    'Zimbabwe': (-17.8252, 31.0335),       # Harare
    'Angola': (-8.8390, 13.2894),          # Luanda
    'Botswana': (-24.6282, 25.9231),       # Gaborone
    'Namibia': (-22.5597, 17.0832),        # Windhoek
    'Mali': (12.6392, -8.0029),            # Bamako
    'Niger': (13.5117, 2.1251),            # Niamey
    'Chad': (12.1348, 15.0557),            # N'Djamena
    'Burkina Faso': (12.3714, -1.5197),    # Ouagadougou
    'Mauritania': (18.0735, -15.9582),     # Nouakchott
    'Somalia': (2.0469, 45.3182),          # Mogadishu
    'Rwanda': (-1.9579, 30.1127),          # Kigali
    'Burundi': (-3.3614, 29.3599),         # Bujumbura
    'Democratic Republic of the Congo': (-4.4419, 15.2663),  # Kinshasa
    'DR Congo': (-4.4419, 15.2663),
    'Iceland': (64.1466, -21.9426),        # Reykjavík
    'Luxembourg': (49.6116, 6.1319),
    'Cyprus': (35.1856, 33.3823),          # Nicosia
    'Malta': (35.8989, 14.5146),           # Valletta
    'Albania': (41.3275, 19.8189),         # Tirana
    'North Macedonia': (41.9981, 21.4254),  # Skopje
    'Macedonia': (41.9981, 21.4254),
    'Bosnia and Herzegovina': (43.8563, 18.4131),  # Sarajevo
    'Montenegro': (42.4304, 19.2594),      # Podgorica
    'Moldova': (47.0105, 28.8638),         # Chișinău
    'Georgia': (41.7151, 44.8271),         # Tbilisi
    'Armenia': (40.1872, 44.5152),         # Yerevan
    'Azerbaijan': (40.4093, 49.8671),      # Baku
    'Kyrgyzstan': (42.8746, 74.5698),      # Bishkek
    'Tajikistan': (38.5598, 68.7870),      # Dushanbe
    'Turkmenistan': (37.9601, 58.3261),    # Ashgabat
    # === Smaller states / territories that appeared in the corpus ===
    'Greenland': (64.1836, -51.7214),      # Nuuk
    'Costa Rica': (9.9281, -84.0907),      # San José
    'Benin': (6.4969, 2.6283),             # Porto-Novo
    'Puerto Rico': (18.4655, -66.1057),    # San Juan
    'Malawi': (-13.9626, 33.7741),         # Lilongwe
    'Palestine': (31.9522, 35.2332),       # Ramallah
    'Gaza Strip': (31.5, 34.47),           # Gaza City
    'North Korea': (39.0392, 125.7625),    # Pyongyang
    'Democratic People\'s Republic of Korea': (39.0392, 125.7625),
    'Guatemala': (14.6349, -90.5069),      # Guatemala City
    'Papua New Guinea': (-9.4438, 147.1803),  # Port Moresby
    'Honduras': (14.0723, -87.1921),       # Tegucigalpa
    'Lesotho': (-29.3151, 27.4869),        # Maseru
    'Vanuatu': (-17.7333, 168.3273),       # Port Vila
    'Côte d\'Ivoire': (6.8276, -5.2893),   # Yamoussoukro
    'Cote d\'Ivoire': (6.8276, -5.2893),
    'Ivory Coast': (6.8276, -5.2893),
    'Bhutan': (27.4728, 89.6390),          # Thimphu
    'El Salvador': (13.6929, -89.2182),    # San Salvador
    'Kosovo': (42.6629, 21.1655),          # Pristina
    'Fiji': (-18.1248, 178.4501),          # Suva
    'Falkland Islands': (-51.6975, -57.8517),  # Stanley
    'Suriname': (5.8520, -55.2038),        # Paramaribo
    'Gambia': (13.4549, -16.5790),         # Banjul
    'The Gambia': (13.4549, -16.5790),
    'Brunei': (4.9031, 114.9398),          # Bandar Seri Begawan
    'Panama': (8.9824, -79.5199),          # Panama City
    'Central African Republic': (4.3947, 18.5582),  # Bangui
    'Togo': (6.1725, 1.2314),              # Lomé
    'Bahamas': (25.0480, -77.3554),        # Nassau
    'The Bahamas': (25.0480, -77.3554),
    'Nicaragua': (12.1149, -86.2362),      # Managua
    'Eswatini': (-26.3054, 31.1367),       # Mbabane
    'Swaziland': (-26.3054, 31.1367),
    'Dominican Republic': (18.4861, -69.9312),  # Santo Domingo
    'New Caledonia': (-22.2758, 166.4580),  # Nouméa
    'Guinea-Bissau': (11.8636, -15.5977),  # Bissau
    'Guinea Bissau': (11.8636, -15.5977),
}

# =============================================================================
# 2. Sub-national / region / city lookups (Beijing, California, etc.)
# =============================================================================
REGION_CITY = {
    'California': (36.7783, -119.4179),
    'Texas': (31.9686, -99.9018),
    'Florida': (27.9944, -81.7603),
    'New York': (40.7128, -74.0060),
    'Beijing, China': (39.9042, 116.4074),
    'Beijing': (39.9042, 116.4074),
    'Shanghai': (31.2304, 121.4737),
    'Shanghai, China': (31.2304, 121.4737),
    'Hong Kong, China': (22.3193, 114.1694),
    'Tibetan Plateau': (33.0, 88.0),
    'Qinghai-Tibetan Plateau': (33.0, 88.0),
    'Qinghai–Tibet Plateau': (33.0, 88.0),
    'Qinghai-Tibet Plateau': (33.0, 88.0),
    'North China Plain': (35.5, 116.0),
    'Loess Plateau, China': (37.0, 110.0),
    'Loess Plateau': (37.0, 110.0),
    'Northeast China': (45.0, 125.0),
    'Northwest China': (40.0, 100.0),
    'Southwest China': (28.0, 102.0),
    'Yellow River Basin, China': (35.5, 110.0),
    'Yangtze River Basin': (30.6, 114.3),
    'Pearl River Basin': (23.1, 113.3),
    'Ontario, Canada': (51.0, -85.0),
    'British Columbia, Canada': (54.0, -125.0),
    'Quebec, Canada': (52.0, -71.0),
    'Alberta, Canada': (53.5, -113.5),
    'Iberian Peninsula': (40.0, -4.0),
    'Mediterranean region': (38.0, 18.0),
    'Mediterranean Sea': (35.0, 18.0),
    'Mediterranean basin': (38.0, 18.0),
    'Central Europe': (50.0, 15.0),
    'Eastern Europe': (50.0, 30.0),
    'Western Europe': (50.0, 5.0),
    'Northern Europe': (60.0, 18.0),
    'Southern Europe': (40.0, 15.0),
    'East Asia': (35.0, 115.0),
    'South Asia': (20.0, 80.0),
    'Southeast Asia': (5.0, 110.0),
    'Central Asia': (45.0, 65.0),
    'West Africa': (10.0, 0.0),
    'East Africa': (0.0, 36.0),
    'Southern Africa': (-25.0, 25.0),
    'sub-Saharan Africa': (0.0, 20.0),
    'Sahel': (15.0, 0.0),
    'Horn of Africa': (8.0, 45.0),
    'Sahara': (23.0, 5.0),
    'Sahara desert': (23.0, 5.0),
    'Amazon': (-3.0, -60.0),
    'Amazon Basin': (-3.0, -60.0),
    'Andes': (-15.0, -70.0),
    'Patagonia': (-45.0, -70.0),
    'Arabian Peninsula': (25.0, 45.0),
    'Indian subcontinent': (20.0, 78.0),
    'Korean Peninsula': (38.0, 127.5),
    'Scandinavia': (60.0, 15.0),
    'Balkan Peninsula': (42.0, 22.0),
    'Iberian peninsula': (40.0, -4.0),
    'Anatolia': (39.0, 35.0),
    'Indochina': (15.0, 105.0),
    'European Union': (50.0, 10.0),  # central EU
    'EU': (50.0, 10.0),
    'EU-27': (50.0, 10.0),
    'BRICS': (np.nan, np.nan),       # too dispersed
}

# =============================================================================
# 3. Continental / global aggregates — flagged but no point coord
# =============================================================================
AGGREGATES = {
    'Global', 'Worldwide', 'World', 'world',
    'Europe', 'Africa', 'Asia', 'Americas',
    'North America', 'South America', 'Central America',
    'Oceania', 'Antarctica', 'Arctic',
    'Northern Hemisphere', 'Southern Hemisphere',
    'North Atlantic', 'South Atlantic', 'Atlantic Ocean',
    'North Pacific', 'South Pacific', 'Pacific Ocean',
    'Indian Ocean', 'Arctic Ocean', 'Southern Ocean',
    'Baltic Sea', 'Black Sea', 'Red Sea', 'Caribbean Sea',
    'OECD', 'G20', 'G7',
}


# ISO3 -> capital coordinate fallback. Built from COUNTRY_CAPITAL by mapping
# the canonical country English name to its ISO3 code via the build_analysis
# lookup. Populated lazily on first use to avoid an import cycle at module load.
_ISO3_TO_CAPITAL = None


def _iso3_to_capital_lookup():
    global _ISO3_TO_CAPITAL
    if _ISO3_TO_CAPITAL is not None:
        return _ISO3_TO_CAPITAL
    raise LookupError('place known only at country level: counted on the country map, no point position')
    iso_lookup = _build_iso3_lookup()
    out = {}
    for name_lower, iso3 in iso_lookup.items():
        for canonical, coords in COUNTRY_CAPITAL.items():
            if canonical.lower() == name_lower:
                out[iso3] = coords
                break
    _ISO3_TO_CAPITAL = out
    return out


# Online cache (Nominatim results) — populated by tools/online_geocode.py.
# Loaded once on first geocode() call; persists across all calls.
_ONLINE_CACHE = None


def _load_online_cache():
    global _ONLINE_CACHE
    if _ONLINE_CACHE is not None:
        return _ONLINE_CACHE
    import csv
    cache_path = Path('data') / 'online_geocode_cache.csv'
    out = {}
    if cache_path.exists():
        for r in csv.DictReader(open(cache_path)):
            lat = r.get('lat', '').strip()
            lon = r.get('lon', '').strip()
            if lat and lon:
                try:
                    out[r['location']] = (float(lat), float(lon))
                except ValueError:
                    pass
    _ONLINE_CACHE = out
    return out


def geocode(location: str):
    """Return (lat, lon, level) where level ∈ {city, country, region,
    aggregate, country (iso3 fallback), online (nominatim), unknown}.

    The 'country (iso3 fallback)' level fires when the literal location string
    is not in REGION_CITY / COUNTRY_CAPITAL but the same ISO3 substring lookup
    used by locations resolves it to a country (e.g. 'a remote
    rural area in southwestern China' -> CHN -> Beijing coordinates). This
    closes the gap between iso3-mapped pairs and point-geocoded pairs in
    Fig. 3 panel a marginal bars.
    """
    if not isinstance(location, str) or not location.strip():
        return (np.nan, np.nan, 'unknown')
    loc = location.strip()
    if loc in AGGREGATES:
        return (np.nan, np.nan, 'aggregate')
    if loc in REGION_CITY:
        lat, lon = REGION_CITY[loc]
        return (lat, lon, 'region/city')
    if loc in COUNTRY_CAPITAL:
        lat, lon = COUNTRY_CAPITAL[loc]
        return (lat, lon, 'country (capital)')
    # Try removing trailing country qualifier ("X, China" → use "X" or "China")
    if ',' in loc:
        first_part = loc.split(',')[0].strip()
        last_part = loc.split(',')[-1].strip()
        if first_part in REGION_CITY:
            lat, lon = REGION_CITY[first_part]
            return (lat, lon, 'region/city (parsed)')
        if last_part in COUNTRY_CAPITAL:
            lat, lon = COUNTRY_CAPITAL[last_part]
            return (lat, lon, 'country (parsed)')
    # Fallback: use locations ISO3 lookup. If the location string
    # contains a recognised country keyword anywhere (e.g. "southwestern China"
    # -> CHN), return that country's capital coordinates so the pair contributes
    # to the marginal lat/lon bars of Fig. 3 panel a.
    raise LookupError('place known only at country level: counted on the country map, no point position')
    iso_lookup = _build_iso3_lookup()
    iso_keys = sorted(iso_lookup.keys(), key=lambda k: (-len(k), k))
    iso3 = loc_to_iso3(loc, iso_lookup, iso_keys)
    AGG_CODES = {'GLOBAL', 'OTHER', 'EUR', 'ASIA', 'AFR', 'NAM', 'SAM',
                 'SEA', 'CAR', 'PAC', 'ANT', 'ARC', 'MEA', 'CAM', 'NEU'}
    if iso3 and iso3 not in AGG_CODES:
        cap_lookup = _iso3_to_capital_lookup()
        if iso3 in cap_lookup:
            lat, lon = cap_lookup[iso3]
            return (lat, lon, 'country (iso3 fallback)')
    # Final fallback: online cache populated by tools/online_geocode.py
    online = _load_online_cache()
    if loc in online:
        lat, lon = online[loc]
        return (lat, lon, 'online (nominatim)')
    return (np.nan, np.nan, 'unknown')
