"""Build data/santa.json: Santa's Christmas Eve route for the Santa tracker.

Rule: every stop is reached between local midnight and 1 am on 25 December.
Stops are grouped by their UTC offset on that night, flown east to west starting at
UTC+14 (Kiribati Line Islands, 10:00 UTC on 24 Dec) and ending at UTC-11 (American
Samoa, 11:00-12:00 UTC on 25 Dec). Inside each time zone the stops are ordered as a
short path (greedy nearest neighbour + 2-opt) and timed at constant speed, so the
sleigh never doubles back in time. Departs the North Pole at 09:00 UTC on the 24th
and is home by 13:00 UTC on the 25th (28 hours).

Times are stored as seconds after 24 Dec 00:00 UTC, so the same file works every year.
Cities: GeoNames (CC-BY 4.0) via the geonamescache package.

    pip install geonamescache
    python santa_route.py            # writes ../data/santa.json
"""
import json, math, os
from datetime import datetime
from zoneinfo import ZoneInfo
import geonamescache

R = 6371.0
def gc(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R * math.asin(min(1, math.sqrt(h)))

gcache = geonamescache.GeonamesCache(min_city_population=5000)
countries = gcache.get_countries()
cities = list(gcache.get_cities().values())
# small places the 5,000-population list misses (populations from GeoNames)
MANUAL = [dict(name='Kiritimati', countrycode='KI', latitude=1.8721, longitude=-157.4278, population=7369, timezone='Pacific/Kiritimati'),
          dict(name='Utqiagvik', countrycode='US', latitude=71.2906, longitude=-156.7886, population=4429, timezone='America/Anchorage'),
          dict(name='Longyearbyen', countrycode='SJ', latitude=78.2232, longitude=15.6267, population=2060, timezone='Arctic/Longyearbyen'),
          dict(name='Adamstown', countrycode='PN', latitude=-25.0660, longitude=-130.1015, population=40, timezone='Pacific/Pitcairn')]
have = {(c['countrycode'], c['name']) for c in cities}
cities += [m for m in MANUAL if (m['countrycode'], m['name']) not in have]
SPECIAL_EXTRA = {(m['countrycode'], m['name']) for m in MANUAL}

_off = {}
def offset_h(tz):  # UTC offset (hours) at local midnight starting 25 December
    if tz not in _off:
        try:
            d = datetime(2026, 12, 25, 0, 0, tzinfo=ZoneInfo(tz))
            _off[tz] = d.utcoffset().total_seconds() / 3600
        except Exception:
            _off[tz] = None
    return _off[tz]

# always-visit places: capitals plus remote and polar favourites
capitals = {(c['iso'], c['capital']) for c in countries.values() if c.get('capital')}
SPECIAL = {('KI', 'Kiritimati'), ('KI', 'Tarawa'), ('TO', "Nuku`alofa"), ('WS', 'Apia'), ('AS', 'Pago Pago'),
           ('US', 'Honolulu'), ('US', 'Anchorage'), ('US', 'Fairbanks'), ('US', 'Utqiagvik'), ('GL', 'Nuuk'),
           ('SJ', 'Longyearbyen'), ('IS', 'Reykjavik'), ('NO', 'Tromsø'), ('FI', 'Rovaniemi'), ('AR', 'Ushuaia'),
           ('FK', 'Stanley'), ('AU', 'Hobart'), ('NZ', 'Christchurch'), ('NZ', 'Auckland'), ('CL', 'Punta Arenas'),
           ('PF', 'Papeete'), ('FJ', 'Suva'), ('CA', 'Whitehorse'), ('CA', 'Yellowknife'), ('CA', 'Iqaluit'),
           ('RU', 'Murmansk'), ('RU', 'Yakutsk'), ('RU', 'Petropavlovsk-Kamchatsky'), ('CK', 'Avarua'),
           ('NU', 'Alofi'), ('TV', 'Funafuti'), ('US', 'New York City'), ('AU', 'Sydney'), ('US', 'San Francisco'), ('US', 'Chicago'), ('CA', 'Toronto'), ('MH', 'Majuro'), ('PW', 'Ngerulmud'), ('NR', 'Yaren')}
MIN_POP, MIN_KM, CAP = 570_000, 490, 27

pool = {}
for c in cities:
    oh = offset_h(c['timezone'])
    if oh is None:
        continue
    key = (c['countrycode'], c['name'])
    must = key in SPECIAL or key in SPECIAL_EXTRA
    cap = key in capitals
    if not must and not cap and c['population'] < MIN_POP:
        continue
    pool.setdefault(oh, []).append((must, cap, c))

groups = {}
for oh, lst in pool.items():
    lst.sort(key=lambda m: (not m[0], not m[1], -m[2]['population']))
    kept = []
    for must, cap, c in lst:
        p = (c['latitude'], c['longitude'])
        if any(gc(p, (k['latitude'], k['longitude'])) < (60 if must else MIN_KM) for k in kept):
            continue
        if not must and sum(1 for k in kept) >= CAP:
            continue
        kept.append(c)
    groups[oh] = kept

# zone population (all cities >= 5k) -> share of a festive 2.2 billion gifts
zone_pop = {}
for c in cities:
    oh = offset_h(c['timezone'])
    if oh is not None:
        zone_pop[oh] = zone_pop.get(oh, 0) + c['population']
TOTAL_GIFTS = 2_200_000_000
popsum = sum(zone_pop.values())

def order(stops, start):
    pts = [(s['latitude'], s['longitude']) for s in stops]
    left = list(range(len(stops)))
    cur, path = start, []
    while left:
        j = min(left, key=lambda k: gc(cur, pts[k]))
        path.append(j); left.remove(j); cur = pts[j]
    improved = True  # 2-opt, open path with fixed start point
    def L(i, j):
        a = start if i < 0 else pts[path[i]]
        return gc(a, pts[path[j]])
    while improved:
        improved = False
        for i in range(-1, len(path) - 2):
            for j in range(i + 2, len(path)):
                a = start if i < 0 else pts[path[i]]
                b, c = pts[path[i + 1]], pts[path[j]]
                d = pts[path[j + 1]] if j + 1 < len(path) else None
                old = gc(a, b) + (gc(c, d) if d else 0)
                new = gc(a, c) + (gc(b, d) if d else 0)
                if new < old - 1e-6:
                    path[i + 1:j + 1] = reversed(path[i + 1:j + 1]); improved = True
    return [stops[k] for k in path]

offs = sorted(groups, reverse=True)
DAY0 = 0  # 24 Dec 00:00 UTC
NP = (90.0, 0.0)
route = []
cur = NP
ordered = []
for oh in offs:
    st = order(groups[oh], cur)
    ordered.append((oh, st))
    cur = (st[-1]['latitude'], st[-1]['longitude'])

stops = [{'n': 'North Pole', 'cc': '', 'co': 'Santa\'s Village', 'la': 90.0, 'lo': 0.0, 't': 9 * 3600, 'g': 0, 'p': 0, 'z': None}]
gifts = 0
for gi, (oh, st) in enumerate(ordered):
    t0 = (24 - oh) * 3600                # local midnight 25 Dec, seconds after 24 Dec 00:00 UTC
    t1 = (24 - offs[gi + 1]) * 3600 if gi + 1 < len(offs) else t0 + 3600
    t1 = min(t1, t0 + 3600)
    nxt = (ordered[gi + 1][1][0]['latitude'], ordered[gi + 1][1][0]['longitude']) if gi + 1 < len(ordered) else NP
    pts = [(s['latitude'], s['longitude']) for s in st]
    legs = [gc(pts[k], pts[k + 1]) for k in range(len(pts) - 1)]
    tot = sum(legs) + gc(pts[-1], nxt) * (0 if gi + 1 == len(ordered) else 1)
    zone_g = TOTAL_GIFTS * zone_pop.get(oh, 0) / popsum
    zp = sum(s['population'] for s in st) or 1
    acc = 0
    for k, s in enumerate(st):
        if k:
            acc += legs[k - 1]
        t = t0 + (t1 - t0) * (acc / tot if tot else k / len(st))
        gifts += zone_g * s['population'] / zp
        stops.append({'n': s['name'], 'cc': s['countrycode'], 'co': countries.get(s['countrycode'], {}).get('name', s['countrycode']),
                      'la': round(s['latitude'], 4), 'lo': round(s['longitude'], 4), 't': round(t), 'g': round(gifts),
                      'p': s['population'], 'z': oh})
last = (24 - offs[-1]) * 3600 + 3600
stops.append({'n': 'North Pole', 'cc': '', 'co': 'Home again', 'la': 90.0, 'lo': 0.0, 't': last + 3600, 'g': round(gifts), 'p': 0, 'z': None})

for a, b in zip(stops, stops[1:]):
    assert b['t'] >= a['t'], (a, b)
dist = sum(gc((a['la'], a['lo']), (b['la'], b['lo'])) for a, b in zip(stops, stops[1:]))
out = {'about': 'Santa route: local midnight to 1 am on 25 Dec in every stop. t = seconds after 24 Dec 00:00 UTC. Cities: GeoNames (CC-BY 4.0).',
       'depart': stops[0]['t'], 'home': stops[-1]['t'], 'km': round(dist), 'stops': stops}
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'santa.json')
with open(dst, 'w') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print(json.dumps({'stops': len(stops), 'zones': len(offs), 'km': round(dist), 'gifts': round(gifts),
                  'depart_utc_h': stops[0]['t'] / 3600, 'home_utc_h': stops[-1]['t'] / 3600, 'bytes': os.path.getsize(dst)}))
