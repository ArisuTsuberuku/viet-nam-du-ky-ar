"""Biến ảnh chụp khối (chup_net.py) thành tranh nét mực và mảng loang.
Ra <mã ô>.png kiểu LA: L = 0 nét mực .. 255 giấy (đã trộn mảng tối), kênh A = mặt nạ vật.
python scripts/board_faces/khac_net.py --anh <thư mục ảnh chụp> --out <thư mục ra>"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, maximum_filter, sobel, binary_opening, label
A = sys.argv; SRC = A[A.index('--anh') + 1]; OUT = A[A.index('--out') + 1]; os.makedirs(OUT, exist_ok=True)
T = json.load(open(os.path.join(os.path.dirname(__file__), 'tranh.json'), encoding='utf-8'))['tranh']
only = A[A.index('--out') + 2:]
CAN = f'{OUT}/can.json'; can = json.load(open(CAN)) if os.path.exists(CAN) else {}

def im(code, suf):
    a = np.asarray(Image.open(f'{SRC}/{code}_{suf}.png')).astype(float); return a / (65535. if a.max() > 260 else 255.)

for x in T:
    if only and x['o'] not in only: continue
    s = im(x['khoi'], 's').copy()
    for x0, y0, x1, y1 in x.get('xoa', []):      # xoá cờ, biển hiệu trên nóc
        s[int(y0 * s.shape[0]):int(y1 * s.shape[0]), int(x0 * s.shape[1]):int(x1 * s.shape[1]), 3] = 0
    n = im(x['khoi'], 'n'); d = im(x['khoi'], 'd'); al = s[..., 3]
    L = (s[..., :3] * [.3, .59, .11]).sum(2)
    N = n[..., :3] * (n[..., 3:] > .5) + .5 * (n[..., 3:] <= .5); gn = sum(np.hypot(sobel(N[..., k], 0), sobel(N[..., k], 1)) for k in range(3)) / 8
    D = np.where(al > .5, d[..., 0], d[..., 0][al > .5].max() if (al > .5).any() else 1); rng = np.ptp(D[al > .5]) + 1e-6; dd = D / rng
    gd = np.abs(-4 * dd + np.roll(dd, 1, 0) + np.roll(dd, -1, 0) + np.roll(dd, 1, 1) + np.roll(dd, -1, 1))
    sil = np.hypot(sobel(blur(al, .8), 0), sobel(blur(al, .8), 1)) / 4
    # nét trong mảnh, nét chia lớp vừa, nét viền đậm; vùng lá cây rối thì giảm nét
    busy = blur((gn > .12).astype(float), 9); inner = np.clip((gn - .10) / .25, 0, 1) * np.clip(1.15 - busy * 1.15, .18, 1)
    layer = np.clip((blur(gd, .6) - .012) / .03, 0, 1); ink = np.maximum.reduce([blur(inner, .7) * .85, np.clip(blur(layer, .8) * 1.3, 0, 1) * .9, np.clip(blur(sil, 1.2) * 2.2, 0, 1)])
    p = np.percentile(L[al > .6], [4, 96]); tone = np.clip((L - p[0]) / (p[1] - p[0] + 1e-6), 0, 1) ** .8
    tone = .62 * blur(tone, 1.4) + .38 * tone; wash = (1 - tone) * .62 + .05
    v = (1 - np.clip(wash, 0, 1)) * (1 - ink * .92); a = np.clip(np.maximum(al, blur(sil, 1.2) * 2.2), 0, 1)
    cov = (al[:, int(.1 * al.shape[1]):int(.9 * al.shape[1])] > .5); top = int(np.argmax(cov.sum(1) > 14)); tall = (al[top:top + 90] > .5).sum(0); xs = np.arange(al.shape[1])
    can[x['o']] = [round(top / al.shape[0], 4), round(float((tall * xs).sum() / max(tall.sum(), 1)) / al.shape[1], 4)]
    Image.fromarray(np.dstack([np.clip(v, 0, 1) * 255, a * 255]).astype('uint8'), 'LA').save(f"{OUT}/{x['o']}.png")
json.dump(can, open(CAN, 'w'))
