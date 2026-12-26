import cv2, numpy as np, sys
def cut(src, dst):
    im = cv2.imread(src); h, w = im.shape[:2]
    # clear Gemini watermark corner (bottom-right sparkle)
    near = (im.astype(np.int32).min(-1) > 225).astype(np.uint8)
    mask = np.zeros((h + 2, w + 2), np.uint8); bg = near.copy()
    ff = near.copy() * 255
    for sx, sy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)):
        if ff[sy, sx] == 255: cv2.floodFill(ff, mask, (sx, sy), 128)
    bgm = (ff == 128).astype(np.uint8)
    # watermark area bottom-right: treat as background
    bgm[int(h * .9):, int(w * .9):] = 1
    fg = 1 - bgm
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    keep = np.zeros_like(fg)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > h * w * .002: keep[lab == i] = 1
    a = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), .7)
    out = np.dstack([im, (a * 255).astype(np.uint8)])
    ys, xs = np.where(a > .1); out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(dst, out)
for n in sys.argv[1:]: cut(f'art/{n}.jpg', f'cut/{n}.png')
