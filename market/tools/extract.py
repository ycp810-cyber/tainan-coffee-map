import osmium, json, sys, re
from shapely.geometry import Point, shape
from shapely import wkb as swkb
from shapely.strtree import STRtree

PBF = sys.argv[1]
OUT = sys.argv[2]
S, W, N, E = 22.93, 120.10, 23.35, 120.40
KEEP_SHOP = {'supermarket','wholesale','department_store','mall','greengrocer','butcher','seafood','spices','deli',
             'health_food','frozen_food','farm','dairy','cheese','food','grocery','general','rice','nuts','pastry','baking'}
NAMERE = re.compile(r'市場|南北貨|雜貨|食品行|調味|香料|烘焙|超市|量販|好市多|Costco|全聯|家樂福|大潤發|愛買|美廉社|楓康|頂好|喜互惠|聖德科斯|city.?super|Jasons|LOPIA|IKEA|大買家|食材|醬油|醬園|乾貨|蔬果|果菜|魚市|肉品|進口|里仁|主婦聯盟|棉花田|有機', re.I)

fab = osmium.geom.WKBFactory()
items = []
dists = []

def inb(lat, lon):
    return S <= lat <= N and W <= lon <= E

def want(t):
    sh = t.get('shop'); am = t.get('amenity'); n = t.get('name', '') + ' ' + t.get('brand', '')
    if am == 'marketplace': return True
    if sh in KEEP_SHOP: return True
    if (sh or am == 'marketplace') and NAMERE.search(n): return True
    if not sh and not am and t.get('building') is None and NAMERE.search(t.get('name', '')) and ('landuse' in t and t['landuse'] == 'retail'):
        return True
    return False

class H(osmium.SimpleHandler):
    def node(self, n):
        t = dict(n.tags)
        if not t or not want(t): return
        if not n.location.valid(): return
        lat, lon = n.location.lat, n.location.lon
        if inb(lat, lon): items.append(('n', n.id, lat, lon, t))

    def area(self, a):
        t = dict(a.tags)
        if t.get('boundary') == 'administrative' and t.get('admin_level') in ('7',) and t.get('name', '').endswith('區'):
            try:
                g = swkb.loads(fab.create_multipolygon(a), hex=True)
                c = g.representative_point()
                if 22.8 < c.y < 23.5 and 120.0 < c.x < 120.7: dists.append((t['name'], g))
            except Exception: pass
            return
        if not want(t): return
        try:
            g = swkb.loads(fab.create_multipolygon(a), hex=True)
        except Exception: return
        c = g.representative_point()
        if inb(c.y, c.x): items.append(('w' if a.from_way() else 'r', a.orig_id(), c.y, c.x, t))

H().apply_file(PBF, locations=True, idx='flex_mem')
print('items', len(items), 'dists', len(dists), file=sys.stderr)
tree = STRtree([g for _, g in dists])
out = []
for k, i, lat, lon, t in items:
    p = Point(lon, lat); d = ''
    for j in tree.query(p):
        if dists[j][1].contains(p): d = dists[j][0]; break
    out.append({'k': k, 'id': i, 'lat': round(lat, 6), 'lon': round(lon, 6), 'd': d, 't': t})
json.dump(out, open(OUT, 'w'), ensure_ascii=False)
print('wrote', len(out), file=sys.stderr)
