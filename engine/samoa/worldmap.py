"""Mercator ground for ANYWHERE on Earth (the detailed satellite files stop at 8 S). Detailed where we have it, world15 + seafloor texture elsewhere, crisp coasts from Natural Earth 10m."""
import cv2, json, numpy as np
from geo import my, myv
def build(lon0, lon1, lat0, lat1, ppd=60, W15='/home/claude/reels/world15.npy', GEO='/home/claude/reels/dl/ne_10m_admin_0_countries.geojson', sat='/home/claude/reels/am_m0.npy'):
    w = np.load(W15, mmap_mode='r'); E = w.shape[1] / 360; Wd, Hd = int((lon1 - lon0) * ppd), int((my(lat1) - my(lat0)) * ppd)
    ys = my(lat1) - (np.arange(Hd) + .5) / ppd; lat = np.degrees(2 * np.arctan(np.exp(np.radians(ys))) - np.pi / 2) if abs(my(45) - np.degrees(np.log(np.tan(np.pi / 4 + np.pi / 8)))) < 1 else np.interp(ys, myv(np.linspace(-84, 84, 6000)), np.linspace(-84, 84, 6000))
    lon = lon0 + (np.arange(Wd) + .5) / ppd; mx = ((lon + 180) % 360) * E - .5; myy = (90 - lat) * E - .5
    pad = np.concatenate([np.asarray(w), np.asarray(w[:, :8])], 1); o = np.zeros((Hd, Wd, 3), np.uint8)
    for a in range(0, Hd, 2000): o[a:a + 2000] = cv2.remap(pad, np.tile(mx.astype(np.float32), (len(myy[a:a + 2000]), 1)), np.repeat(myy[a:a + 2000, None].astype(np.float32), Wd, 1), cv2.INTER_CUBIC)
    o = o.astype(np.float32); land = np.zeros((Hd, Wd), np.uint8)
    for f in json.load(open(GEO))['features']:
        g = f['geometry']; P = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for p in P:
            r = np.array(p[0], float)
            for sh in (-360, 0, 360):
                if r[:, 0].max() + sh < lon0 or r[:, 0].min() + sh > lon1: continue
                q = np.stack([(r[:, 0] + sh - lon0) * ppd, (my(lat1) - myv(np.clip(r[:, 1], -84, 84))) * ppd], 1); cv2.fillPoly(land, [np.round(q * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    rg = np.random.default_rng(3); n = sum(cv2.resize(cv2.GaussianBlur(rg.normal(0, 1, (Hd // q + 2, Wd // q + 2)).astype(np.float32), (0, 0), 1.3), (Wd, Hd), interpolation=cv2.INTER_CUBIC) * a for q, a in ((64, 1.), (28, .8), (12, .7), (5, .5)))
    gy, gx = np.gradient(cv2.GaussianBlur(n, (0, 0), 1.5)); hill = np.clip((gx + gy) * 16, -1, 1); L = land[..., None] / 255.; shelf = np.exp(-cv2.distanceTransform(255 - land, cv2.DIST_L2, 5) / 9)[..., None]
    g = cv2.cvtColor(o.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 2.6); rel = g - cv2.GaussianBlur(g, (0, 0), 40); dep = np.clip((cv2.GaussianBlur(g, (0, 0), 14) - 122) / 95, 0, .55)[..., None]; base = np.array([92, 54, 14], np.float32); sea = base * (1 - dep) + np.array([150, 116, 40], np.float32) * dep; sea = sea * (1 + np.clip(rel / 95, -.2, .3))[..., None] + shelf * np.array([95, 85, 35]); ld = o * (1 + .20 * hill[..., None]) + 6
    ld = np.where((o[..., :1] > o[..., 1:2] + 4), np.array([52, 98, 78], np.float32) * (1 + .35 * hill[..., None]), ld)   # tiny islands the coarse image paints as sea
    return np.ascontiguousarray(np.clip(sea * (1 - L) + ld * L, 0, 255).astype(np.uint8))
