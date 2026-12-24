# Build the parchment map (Great Lakes) as a big RGB image in Web-Mercator degrees.
import numpy as np, cv2, sys, json
sys.path.insert(0, '/home/claude/mi')
from geo import *
import os
LON0, LON1, LAT0, LAT1, PPD = [float(x) for x in os.environ.get('MAPBOX', '-95,-74,37,50,160').split(',')]
OUT = os.environ.get('MAPOUT', 'map_parch')
Y0, Y1 = my(LAT1), my(LAT0)
Wm, Hm = int((LON1 - LON0) * PPD), int((Y0 - Y1) * PPD)
def to_px(lonlat):
    a = np.asarray(lonlat, float)
    return np.stack([(a[:, 0] - LON0) * PPD, (Y0 - myv(a[:, 1])) * PPD], 1)
def poly_mask(polys, h=Hm, w=Wm, holes=True):
    m = np.zeros((h, w), np.uint8)
    for p in polys:
        cv2.fillPoly(m, [np.round(to_px(p[0]) * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
        if holes:
            for r in p[1:]: cv2.fillPoly(m, [np.round(to_px(r) * 4).astype(np.int32)], 0, cv2.LINE_AA, shift=2)
    return m
if __name__ == '__main__':
    # satellite crop -> water classification for Canada side
    sat = np.load('/home/claude/reels/am_m0.npy', mmap_mode='r'); P, L0 = 60, -240; YT = my(83.5)
    x0, x1 = int((LON0 - L0) * P), int((LON1 - L0) * P); y0, y1 = int((YT - Y0) * P), int((YT - Y1) * P)
    s = np.ascontiguousarray(sat[y0:y1, x0:x1]).astype(np.float32)
    s = cv2.resize(s, (Wm, Hm), interpolation=cv2.INTER_CUBIC)
    b, g, r = s[..., 0], s[..., 1], s[..., 2]
    water = ((b > r + 12) & (b > g - 6)).astype(np.uint8) * 255
    water = cv2.GaussianBlur(water, (0, 0), 3); water = (water > 128).astype(np.uint8) * 255
    water = cv2.morphologyEx(water, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    us = poly_mask(NATION)
    can = poly_mask(ne_country('Canada'))
    land = np.maximum(us, cv2.bitwise_and(255 - water, can))
    land = cv2.GaussianBlur(land, (0, 0), 1.2)
    L = land.astype(np.float32)[..., None] / 255
    # relief from satellite luminance (high-pass)
    lum = cv2.cvtColor(s.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    rel = lum - cv2.GaussianBlur(lum, (0, 0), 25); rel = cv2.GaussianBlur(rel, (0, 0), 3 * PPD / 160) / 70
    # paper texture
    try:
        pap = cv2.imread('/home/claude/mi/art/paper.png') if False else None
    except Exception: pap = None
    rng = np.random.default_rng(3)
    noise = cv2.GaussianBlur(rng.normal(0, 1, (Hm // 8, Wm // 8)).astype(np.float32), (0, 0), 2)
    noise = cv2.resize(noise, (Wm, Hm), interpolation=cv2.INTER_CUBIC) * 0.06
    fib = cv2.GaussianBlur(rng.normal(0, 1, (Hm, Wm)).astype(np.float32), (0, 0), 0.8) * 0.025
    land_col = np.array([150, 196, 222], np.float32)   # BGR parchment
    sea_col = np.array([160, 150, 112], np.float32)    # BGR muted teal
    lc = land_col * (1 + noise + fib)[..., None] * (1 + 0.18 * np.clip(rel, -1, 1))[..., None]
    # sea: depth tint near coast lighter
    k_ = max(1., PPD / 160)
    dist = cv2.distanceTransform(255 - land, cv2.DIST_L2, 5)
    shal = np.exp(-dist / (60 * k_))[..., None]
    sc = sea_col * (1 + noise * .7 + fib)[..., None] * (1 + .12 * shal)
    img = lc * L + sc * (1 - L)
    # old-map ripple lines in water

    for d, a in ((10 * k_, .28), (22 * k_, .16), (36 * k_, .09)):
        rip = ((np.abs(dist - d) < 1.3 * k_) & (land < 128)).astype(np.float32)
        rip = cv2.GaussianBlur(rip, (0, 0), .7)[..., None]
        img = img * (1 - a * rip) + np.array([90, 80, 50], np.float32) * a * rip
    # rivers
    rv = np.zeros((Hm, Wm), np.uint8); wr = max(1, int(round(1.6 * k_ ** .7)))
    for a in np.load('/home/claude/mi/rivers.npy', allow_pickle=True):
        a = np.asarray(a, float)
        if a[:, 0].max() < LON0 or a[:, 0].min() > LON1 or a[:, 1].max() < LAT0 or a[:, 1].min() > LAT1: continue
        cv2.polylines(rv, [np.round(to_px(a) * 4).astype(np.int32)], False, 255, wr, cv2.LINE_AA, shift=2)
    rvf = (cv2.bitwise_and(rv, land).astype(np.float32) / 255)[..., None]
    rvo = (cv2.dilate(rv, np.ones((3, 3), np.uint8)).astype(np.float32) / 255)[..., None] * (land[..., None] / 255.)
    img = img * (1 - .5 * rvo) + np.array([60, 70, 80], np.float32) * .5 * rvo
    img = img * (1 - rvf) + sea_col * 1.05 * rvf
    # coastline
    edge = cv2.morphologyEx(land, cv2.MORPH_GRADIENT, np.ones((3 + 2 * int(k_ > 2), 3 + 2 * int(k_ > 2)), np.uint8)).astype(np.float32) / 255
    edge = cv2.GaussianBlur(edge, (0, 0), .8)[..., None]
    img = img * (1 - .85 * edge) + np.array([40, 60, 85], np.float32) * .85 * edge
    # state borders dashed (US)
    bord = np.zeros((Hm, Wm), np.uint8)
    for nm, polys in STATES.items():
        for p in polys:
            pts = to_px(p[0])
            for i in range(0, len(pts) - 1):
                if (i // 3) % 2 == 0: cv2.line(bord, tuple(np.round(pts[i] * 4).astype(int)), tuple(np.round(pts[i + 1] * 4).astype(int)), 255, 2, cv2.LINE_AA, shift=2)
    bord = (cv2.bitwise_and(bord, land).astype(np.float32) / 255)[..., None]
    img = img * (1 - .45 * bord) + np.array([50, 75, 105], np.float32) * .45 * bord
    # vignette-free; save
    img = np.clip(img, 0, 255).astype(np.uint8)
    cv2.imwrite(f'/home/claude/mi/{OUT}.png', img)
    print(Wm, Hm)
