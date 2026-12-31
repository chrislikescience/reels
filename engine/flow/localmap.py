"""Sharp close-up ground for small islands: detail is drawn at the resolution of the shot, not stretched from the world image."""
import cv2, numpy as np
from geo import my, myv
def _fr(rg, h, w, scales, seed_blur=1.2):
    o = np.zeros((h, w), np.float32)
    for q, a in scales: o += a * cv2.resize(cv2.GaussianBlur(rg.normal(0, 1, (int(h / q) + 3, int(w / q) + 3)).astype(np.float32), (0, 0), seed_blur), (w, h), interpolation=cv2.INTER_CUBIC)
    return o / sum(a for _, a in scales)
def build(lon0, lon1, lat0, lat1, rings, ppd=560, seed=6):
    Wd, Hd = int((lon1 - lon0) * ppd), int((my(lat1) - my(lat0)) * ppd); rg = np.random.default_rng(seed); land = np.zeros((Hd, Wd), np.uint8)
    for r in rings:
        r = np.array(r, float)
        for _ in range(3): r = np.concatenate([.75 * r + .25 * np.roll(r, -1, 0), .25 * r + .75 * np.roll(r, -1, 0)], 1).reshape(-1, 2)   # round the coarse coastline
        q = np.stack([(r[:, 0] - lon0) * ppd, (my(lat1) - myv(r[:, 1])) * ppd], 1); n = np.arange(len(q)); q += np.stack([np.sin(n * .9) + np.sin(n * .37 + 1), np.cos(n * .7) + np.cos(n * .29)], 1) * ppd * .0016; cv2.fillPoly(land, [np.round(q * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    warp = _fr(rg, Hd, Wd, ((90, 1.), (40, .5))) * ppd * .10; L = land.astype(np.float32) / 255; dout = cv2.distanceTransform(255 - land, cv2.DIST_L2, 5); din = cv2.distanceTransform(land, cv2.DIST_L2, 5)
    # seafloor: ridges + slopes, lit from the north-west, at full resolution
    sf = _fr(rg, Hd, Wd, ((300, 1.), (130, .75), (60, .5), (26, .33), (11, .2), (5, .11))); rid = 1 - np.abs(_fr(rg, Hd, Wd, ((170, 1.), (70, .5), (30, .28), (12, .15)))) * 2.4; dep = sf * 1.2 + rid * .35 + 1.5 * np.exp(-dout / (ppd * .16))
    gy, gx = np.gradient(cv2.GaussianBlur(dep, (0, 0), .8)); sh = np.clip((gx * .75 + gy) * 30, -1, 1); d = np.clip(dep * .45 + .32, 0, 1)[..., None]
    sea = np.array([74, 40, 8], np.float32) * (1 - d) + np.array([150, 104, 30], np.float32) * d; sea *= (1 + .34 * sh)[..., None]
    sw = _fr(rg, Hd, Wd, ((14, 1.), (6, .8), (3, .5))); gl = np.clip(cv2.GaussianBlur(sw, (0, 0), 1.1) * 2.2, 0, 1) * np.clip(_fr(rg, Hd, Wd, ((200, 1.), (80, .6))) * 1.6 + .5, 0, 1); sea += (gl * 34)[..., None]   # fine sun glint
    reef = np.clip(1 - (dout + warp * .55) / (ppd * .055), 0, 1) * (1 - L); wide = np.exp(-dout / (ppd * .10)) * (1 - L); sea = sea * (1 - .55 * wide[..., None]) + np.array([176, 150, 44], np.float32) * .55 * wide[..., None]; rp = (reef * (.75 + .5 * _fr(rg, Hd, Wd, ((9, 1.), (4, .6)))))[..., None]; sea = sea * (1 - np.clip(rp, 0, 1)) + np.array([198, 214, 96], np.float32) * np.clip(rp, 0, 1)
    foam = np.exp(-((dout + warp * .4 - ppd * .034) / (ppd * .0055)) ** 2) * np.clip(_fr(rg, Hd, Wd, ((16, 1.), (7, .8))) * 3 + .8, 0, 1) * (1 - L); sea += (foam * 150)[..., None]
    # land: volcanic spine, valleys, forest, beach
    h = np.minimum(din / (ppd * .20), 1) ** .8 * 1.5 + (1 - np.abs(_fr(rg, Hd, Wd, ((46, 1.), (22, .6), (10, .4), (5, .2)))) * 2.8) * np.minimum(din / (ppd * .05), 1) * .62; gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 1.)); ls = np.clip((gx * .75 + gy) * 15, -1, 1); m = np.clip(h / 2, 0, 1)[..., None]
    ld = np.array([58, 138, 84], np.float32) * (1 - m) + np.array([40, 88, 44], np.float32) * m; ld = ld * (1 + .62 * ls)[..., None] + (_fr(rg, Hd, Wd, ((4, 1.), (2, .7))) * 26)[..., None]; b = np.clip(1 - din / (ppd * .007), 0, 1)[..., None]; ld = ld * (1 - b) + np.array([170, 216, 236], np.float32) * b
    a = np.clip(cv2.distanceTransform(np.pad(np.ones((Hd - 2, Wd - 2), np.uint8), 1), cv2.DIST_L2, 5) / (ppd * .55), 0, 1); return np.clip(sea * (1 - L[..., None]) + ld * L[..., None], 0, 255).astype(np.uint8), (a * a * (3 - 2 * a) * 255).astype(np.uint8)
if __name__ == '__main__':
    import json
    R = json.load(open('rings.json')); im, al = build(-174.6, -168.6, -18.6, -9.6, R['WSM'] + R['ASM']); np.save('loc.npy', np.dstack([im, al])); print(im.shape); cv2.imwrite('/tmp/an/loc.jpg', cv2.resize(im[1750:3350, 800:2900], None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA))
