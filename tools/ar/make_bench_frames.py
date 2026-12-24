"""Tạo khung hình camera giả lập từ bàn in để so cách nhận mốc AR (RV-025).
Mỗi khung: chụp bàn (mặc định khổ A3) từ khoảng cách, góc nghiêng, ánh sáng khác nhau, có hoặc không che khoảng 30% bàn.
Lưu ý: đây là phép thử trong máy, không thay cho phép thử bằng điện thoại thật.
python tools/ar/make_bench_frames.py --board bàn.png --out thư-mục [--size A4] [--width 1280 --height 720]"""
import json, os, sys
import cv2
import numpy as np

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SRC, OUT = arg('--board'), arg('--out')
W, H = int(arg('--width', 1280)), int(arg('--height', 720))
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(2026)
sheet = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'ar_board_spec.json'), encoding='utf-8'))['sheets'][arg('--size', 'A3')]
board = cv2.imread(SRC)                      # nguyên tờ giấy có bàn
ppm = board.shape[1] / sheet['widthMm']
UNIT = sheet['mmPerUnit']                    # mm trên một đơn vị bàn
CX, CY = sheet['boardCenterMm']
F = 0.85 * W
tex = cv2.resize(rng.normal(0, 1, (5, 8)).astype('float32'), (W, H), interpolation=cv2.INTER_CUBIC)
frames = []
for dist in (30, 45, 60, 80, 100):
    for tilt in (10, 35, 55):
        for light in ('sang', 'toi', 'loa'):
            for cover in (0, 1):
                az, roll = rng.uniform(-180, 180), rng.uniform(-12, 12)
                look = rng.uniform(-3, 3, 2)
                # Hệ bàn: x phải, y xuống, z xuống dưới mặt bàn. Camera nằm phía trên bàn (z âm).
                t, a = np.radians(tilt), np.radians(az)
                d = dist * 10 / UNIT
                cam = np.array([look[0] + d * np.sin(t) * np.sin(a), look[1] + d * np.sin(t) * np.cos(a), -d * np.cos(t)])
                zc = np.array([look[0], look[1], 0]) - cam
                zc /= np.linalg.norm(zc)
                up = np.array([-np.sin(a), -np.cos(a), 0]) if tilt < 80 else np.array([0, 0, -1])
                yc = -(up - up @ zc * zc)
                yc /= np.linalg.norm(yc)
                xc = np.cross(yc, zc)
                R = np.stack([xc, yc, zc])
                r = np.radians(roll)
                R = np.array([[np.cos(r), -np.sin(r), 0], [np.sin(r), np.cos(r), 0], [0, 0, 1]]) @ R
                T = -R @ cam
                K = np.array([[F, 0, W / 2], [0, F, H / 2], [0, 0, 1]])
                HM = K @ np.stack([R[:, 0], R[:, 1], T], 1)
                A = np.array([[1 / (UNIT * ppm), 0, -CX / UNIT], [0, 1 / (UNIT * ppm), -CY / UNIT], [0, 0, 1]])
                SS = 2
                S = np.diag([SS, SS, 1.0])
                M = S @ HM @ A
                img = np.zeros((H * SS, W * SS, 3), np.uint8)
                img[:] = (92, 124, 150)
                img = cv2.warpPerspective(board, M, (W * SS, H * SS), dst=img, borderMode=cv2.BORDER_TRANSPARENT, flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR)
                img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA).astype('float32')
                if cover:                    # bàn tay, quân cờ, thẻ rải rác tới khi che khoảng 30% phần bàn nằm trong khung
                    q = (np.array([[-25.9, -25.9, 1], [25.9, -25.9, 1], [25.9, 25.9, 1], [-25.9, 25.9, 1]]) @ HM.T)
                    m = np.zeros((H, W), np.uint8)
                    cv2.fillConvexPoly(m, (q[:, :2] / q[:, 2:]).astype(np.int32), 1)
                    total = m.sum()
                    occ = np.zeros((H, W), np.uint8)
                    while (occ & m).sum() < 0.30 * total:
                        p = np.array([*rng.uniform(-26, 26, 2), 1]) @ HM.T
                        s = F / p[2]
                        col = [(120, 150, 205), (40, 40, 190), (200, 215, 225), (60, 130, 60)][rng.integers(4)]
                        e = ((float(p[0] / p[2]), float(p[1] / p[2])), (float(s * rng.uniform(1.5, 9)), float(s * rng.uniform(1.5, 5))), float(rng.uniform(0, 180)))
                        cv2.ellipse(img, e, col, -1)
                        cv2.ellipse(occ, e, 1, -1)
                img = cv2.GaussianBlur(img, (0, 0), 0.8 if light != 'toi' else 1.1)
                k = int(rng.integers(1, 4 if light != 'toi' else 6))   # rung tay nhẹ
                if k > 1:
                    img = cv2.blur(img, (k, 1)) if rng.random() < .5 else cv2.blur(img, (1, k))
                shade = 1 + .12 * tex[..., None]
                if light == 'sang':
                    img = img * .95 * shade + rng.normal(0, 3, img.shape)
                elif light == 'toi':
                    img = img * .32 * shade + 8 + rng.normal(0, 7, img.shape)
                else:                        # đèn hắt loá trên giấy bóng
                    yy, xx = np.mgrid[0:H, 0:W]
                    gx, gy = rng.uniform(.25, .75) * W, rng.uniform(.25, .75) * H
                    g = np.exp(-(((xx - gx) / 170) ** 2 + ((yy - gy) / 120) ** 2))[..., None]
                    img = img * .8 * shade * (1 - .75 * g) + 235 * g + rng.normal(0, 3, img.shape)
                name = f'{len(frames):03d}.jpg'
                cv2.imwrite(os.path.join(OUT, name), np.clip(img, 0, 255).astype('uint8'), [cv2.IMWRITE_JPEG_QUALITY, 82])
                frames.append(dict(file=name, distCm=dist, tilt=tilt, light=light, cover=cover, R=R.flatten().tolist(), t=T.tolist(), f=F))
json.dump(dict(width=W, height=H, frames=frames), open(os.path.join(OUT, 'frames.json'), 'w'))
print(len(frames), 'khung')
