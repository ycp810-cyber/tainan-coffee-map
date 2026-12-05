import json,glob,sys
from shapely.geometry import LineString,Point
from shapely.ops import polygonize,unary_union
from shapely.strtree import STRtree
O='/tmp/claude-0/s/820139567170/scratchpad/osm/'
dd=json.load(open(O+'dist.json'))['elements']
names=[];polys=[]
for e in dd:
    ls=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e['members'] if m['type']=='way' and m.get('role')=='outer' and m.get('geometry')]
    g=unary_union(list(polygonize(unary_union(ls))))
    if not g.is_empty: names.append(e['tags']['name']);polys.append(g)
tree=STRtree(polys)
seen=set();out=[]
for f in sorted(glob.glob(O+'r[0-9].json')):
    for e in json.load(open(f))['elements']:
        key=(e['type'],e['id'])
        if key in seen or 'tags' not in e: continue
        seen.add(key)
        lat=e.get('lat') or e.get('center',{}).get('lat'); lon=e.get('lon') or e.get('center',{}).get('lon')
        if lat is None: continue
        p=Point(lon,lat);d=''
        for j in tree.query(p):
            if polys[j].contains(p): d=names[j];break
        out.append({'k':e['type'][0],'id':e['id'],'lat':round(lat,6),'lon':round(lon,6),'d':d,'t':e['tags']})
json.dump(out,open(O+'all.json','w'),ensure_ascii=False)
print(len(out),len(polys),sum(1 for x in out if not x['d']))
