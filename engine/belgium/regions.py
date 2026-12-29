import json
from shapely.geometry import shape, Polygon, mapping
from shapely.ops import unary_union
G=json.load(open('/home/claude/reels/dl/ne_10m_admin_1_states_provinces.geojson'))
P={f['properties']['name']:shape(f['geometry']) for f in G['features'] if f['properties'].get('adm0_a3')=='BEL'}
fl=unary_union([g for n,g in P.items() if n in ('West Flanders','East Flanders','Antwerp','Limburg','Flemish Brabant')])
bru=P['Brussels']
ger_box=unary_union([Polygon([(5.93,50.57),(6.45,50.57),(6.45,50.80),(5.85,50.80)]),Polygon([(6.15,50.50),(6.45,50.50),(6.45,50.10),(5.98,50.10),(6.05,50.30),(6.15,50.36)])])
ger=P['Liege'].intersection(ger_box)
wa=unary_union([g for n,g in P.items() if n in ('Hainaut','Namur','Luxembourg','Liege','Walloon Brabant')]).difference(ger)
fl=fl.difference(bru.buffer(0.0005))
def rings(g):
    out=[]
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.area>1e-4: out.append(list(p.exterior.coords))
    return out
json.dump({k:rings(v) for k,v in dict(FLA=fl,WAL=wa,BRU=bru,GER=ger).items()},open('bel_rings.json','w'))
for k,v in dict(FLA=fl,WAL=wa,BRU=bru,GER=ger).items(): print(k, round(v.area,3), v.centroid.coords[0])
