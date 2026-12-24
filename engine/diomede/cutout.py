# remove white background from Gemini character/prop images -> RGBA, trimmed, sparkle watermark removed
import sys, cv2, numpy as np
from rembg import remove, new_session
sess = new_session('isnet-general-use')
for name in sys.argv[1:]:
    src = cv2.imread(f'/home/claude/dio/art/{name}.jpg')
    h, w = src.shape[:2]
    rgba = remove(cv2.cvtColor(src, cv2.COLOR_BGR2RGB), session=sess, post_process_mask=True)
    rgba = np.array(rgba); a = rgba[..., 3]
    # kill bottom-right watermark area if isolated
    a[int(h * .88):, int(w * .84):] = 0
    # refine: also white-key the edges (pure white -> transparent)
    wh = (src.min(2) > 242).astype(np.uint8)
    a = np.where(wh & (cv2.erode(a, np.ones((5, 5), np.uint8)) < 250), 0, a)
    a = cv2.GaussianBlur(a, (0, 0), .6)
    ys, xs = np.where(a > 20); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out = cv2.cvtColor(rgba[..., :3], cv2.COLOR_RGB2BGR)
    out = np.dstack([out, a])[max(0, y0 - 4):y1 + 4, max(0, x0 - 4):x1 + 4]
    cv2.imwrite(f'/home/claude/dio/cut/{name}.png', out); print(name, out.shape)
