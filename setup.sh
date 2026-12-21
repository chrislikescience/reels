#!/bin/bash
# One-time setup in a fresh session: bash setup.sh  (run from the repo root)
set -e
pip install --break-system-packages -q opencv-python-headless cairocffi shapely soundfile pocketsphinx numpy pillow >/dev/null 2>&1 || true
mkdir -p ~/.fonts && cp assets/fonts/*.ttf ~/.fonts/ && fc-cache -f >/dev/null 2>&1 || true
mkdir -p dl vo out && cp -n assets/geo/*.geojson dl/
python3 - <<'EOF'
import numpy as np, cv2, os
os.environ['OPENCV_IO_MAX_IMAGE_PIXELS'] = str(2**33)
for pre in ['eu_', 'am_']:
    if os.path.exists(f'{pre}m2.npy'): continue
    parts = [cv2.imread(f'assets/maps/{pre}m0_{i}.jpg') for i in range(4)]
    m0 = np.ascontiguousarray(np.hstack(parts)); np.save(f'{pre}m0.npy', m0)
    H, W = m0.shape[:2]
    m1 = cv2.resize(m0, (W // 2, H // 2), interpolation=cv2.INTER_AREA); np.save(f'{pre}m1.npy', m1)
    np.save(f'{pre}m2.npy', cv2.resize(m1, (W // 4, H // 4), interpolation=cv2.INTER_AREA))
    print('built', pre, m0.shape)
if not os.path.exists('world15.npy'):
    np.save('world15.npy', cv2.imread('assets/maps/world15.png')); print('built world15')
EOF
echo setup done
