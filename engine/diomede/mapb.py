# Bering Strait parchment map, lon in 0..360 space (east-positive past 180)
import numpy as np, cv2, sys, os, json
sys.path.insert(0, '/home/claude/mi')
from geo import my, myv
from shapely.geometry import shape, box, Polygon, MultiPolygon
L0, L1, A0, A1, PPD = [float(x) for x in os.environ['MAPBOX'].split(',')]
OUT = os.environ['MAPOUT']; SMOOTH = int(os.environ.get('SMOOTH', '0'))
Y0, Y1 = my(A1), my(A0)
W, H = int((L1 - L0) * PPD), int((Y0 - Y1) * PPD)
def to_px(a):
    a = np.asarray(a, float)
    return np.stack([(a[:, 0] - L0) * PPD, (Y0 - myv(a[:, 1])) * PPD], 1)
def shift(geom):
    out = []
    for p in (geom.geoms if hasattr(geom, 'geoms') else [geom]):
        c = np.asarray(p.exterior.coords)
        if c[:, 0].max() <= 0: c = c + [360, 0]
        out.append(c)
    return out
def chaikin(c, n):
    for _ in range(n):
        q = .75 * c[:-1] + .25 * c[1:]; r = .25 * c[:-1] + .75 * c[1:]
        c = np.empty((2 * len(q), 2)); c[0::2] = q; c[1::2] = r; c = np.vstack([c, c[:1]])
    return c
def rough(c, amp, seed):
    rng = np.random.default_rng(seed); n = len(c)
    d = np.gradient(c, axis=0); nrm = np.stack([-d[:, 1], d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    k = np.zeros(n)
    for f, a in ((3, 1), (7, .5), (15, .25), (31, .12)):
        ph = rng.random() * 6.28; k += a * np.sin(np.linspace(0, 6.28 * f, n) + ph)
    return c + nrm * (k * amp)[:, None]
G = json.load(open('/home/claude/reels/dl/ne_10m_admin_0_countries.geojson'))
rings = {}
for f in G['features']:
    n = f['properties']['ADMIN']
    if n in ('Russia', 'United States of America'):
        g = shape(f['geometry'])
        for c in shift(g):
            if c[:, 0].max() < L0 - 1 or c[:, 0].min() > L1 + 1 or c[:, 1].max() < A0 - 1 or c[:, 1].min() > A1 + 1: continue
            rings.setdefault(n, []).append(c)
land = np.zeros((H, W), np.uint8)
for n, rs in rings.items():
    for i, c in enumerate(rs):
        if SMOOTH and Polygon(c).area < .02:  # small islands: smooth + rough coast
            c = chaikin(c, 4); c = rough(c, .0016 if Polygon(c).area < .002 else .003, i + len(n)); rs[i] = c
        cv2.fillPoly(land, [np.round(to_px(c) * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
land = cv2.GaussianBlur(land, (0, 0), min(max(1, PPD / 400), 1.5))
L = land.astype(np.float32)[..., None] / 255
# relief from satellite
sat = np.load('/home/claude/reels/am_m0.npy', mmap_mode='r'); P, S0 = 60, -240; YT = my(83.5)
x0, x1 = int((L0 - 360 - S0) * P), int((L1 - 360 - S0) * P) + 1; y0, y1 = int((YT - Y0) * P), int((YT - Y1) * P) + 1
s = cv2.resize(np.ascontiguousarray(sat[y0:y1, x0:x1]), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
lum = cv2.cvtColor(s.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
k_ = max(1., PPD / 160)
rel = lum - cv2.GaussianBlur(lum, (0, 0), 25 * min(k_, 3)); rel = cv2.GaussianBlur(rel, (0, 0), 3 * min(k_, 4)) / 70
rng0 = np.random.default_rng(9)
if SMOOTH:  # synthetic hill shading for tiny islands (satellite too coarse)
    dist_in = cv2.distanceTransform(land, cv2.DIST_L2, 5)
    h = np.minimum(dist_in / (PPD * .02), 1.) ** .6 + cv2.GaussianBlur(rng0.normal(0,1,land.shape).astype(np.float32),(0,0),PPD*.004)*.8*(land>0)
    gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 6))
    rel = np.clip(-(gx + gy) * 260, -1, 1) + .25 * (h - .5)
rng = np.random.default_rng(3)
noise = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (H // 8 + 1, W // 8 + 1)).astype(np.float32), (0, 0), 2), (W, H), interpolation=cv2.INTER_CUBIC) * .06
fib = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * .025
land_col = np.array([150, 196, 222], np.float32); sea_col = np.array([160, 150, 112], np.float32)
lc = land_col * (1 + noise + fib)[..., None] * (1 + .18 * np.clip(rel, -1, 1))[..., None]
dist = cv2.distanceTransform(255 - land, cv2.DIST_L2, 5)
shal = np.exp(-dist / (60 * k_ ** .6))[..., None]
sc = sea_col * (1 + noise * .7 + fib)[..., None] * (1 + .12 * shal)
img = lc * L + sc * (1 - L)
kr = k_ ** .6
for d, a in ((10 * kr, .28), (22 * kr, .16), (36 * kr, .09)):
    rip = ((np.abs(dist - d) < 1.3 * kr) & (land < 128)).astype(np.float32)
    rip = cv2.GaussianBlur(rip, (0, 0), .7)[..., None]
    img = img * (1 - a * rip) + np.array([90, 80, 50], np.float32) * a * rip
e = 3 + 2 * int(k_ > 2)
edge = cv2.GaussianBlur(cv2.morphologyEx(land, cv2.MORPH_GRADIENT, np.ones((e, e), np.uint8)).astype(np.float32) / 255, (0, 0), .8)[..., None]
img = img * (1 - .85 * edge) + np.array([40, 60, 85], np.float32) * .85 * edge
cv2.imwrite(f'/home/claude/dio/{OUT}.png', np.clip(img, 0, 255).astype(np.uint8))
json.dump({k: [c.tolist() for c in v] for k, v in rings.items()}, open(f'/home/claude/dio/{OUT}_rings.json', 'w'))
print(W, H)
