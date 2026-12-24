# geography helpers: Web-Mercator degrees, us-atlas topojson decode, NE polygons
import json, math, numpy as np
def my(lat): return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
def myv(lat): return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))
def inv_my(y): return math.degrees(2 * math.atan(math.exp(math.radians(y))) - math.pi / 2)

_T = json.load(open('/home/claude/reels/dl/ua/package/states-10m.json'))
_sc, _tr = _T['transform']['scale'], _T['transform']['translate']
def _arc(i):
    a = _T['arcs'][i if i >= 0 else ~i]; out = []; x = y = 0
    for dx, dy in a:
        x += dx; y += dy; out.append((x * _sc[0] + _tr[0], y * _sc[1] + _tr[1]))
    return out if i >= 0 else out[::-1]
def _ring(arcs):
    pts = []
    for i in arcs:
        a = _arc(i); pts += a if not pts else a[1:]
    return np.array(pts)
def _geom(g):
    polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
    return [[_ring(r) for r in p] for p in polys]  # list of polygons, each list of rings (outer first)
STATES = {g['properties']['name']: _geom(g) for g in _T['objects']['states']['geometries']}
NATION = _geom(_T['objects']['nation']['geometries'][0])
_NE0 = json.load(open('/home/claude/reels/dl/ne_10m_admin_0_countries.geojson'))['features']
def ne_country(name):
    g = next(f for f in _NE0 if f['properties']['ADMIN'] == name)['geometry']
    ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    return [[np.array(r) for r in p] for p in ps]
def outer_rings(polys, min_pts=4): return [p[0] for p in polys if len(p[0]) >= min_pts]
