"""nhac_nen.py — hai bản nhạc nền tự soạn (không lấy giai điệu có sẵn): ban ngày điệu Bắc tươi, ban đêm điệu Nam chậm.
Ghi public/assets/audio/nhac_ngay.mp3, nhac_dem.mp3. Đầu và cuối tệp chép lấn sang nhau 0,25 giây để trình duyệt lặp không hở tiếng."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nhac_cu import *
RA = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/assets/audio')); os.makedirs(RA, exist_ok=True)
LAN = .25
r = np.random.default_rng(7)
_nho = {}
def nho(f, *a, **k):
    key = (f.__name__, a, tuple(sorted(k.items())))
    if key not in _nho: _nho[key] = f(*a, **k)
    return _nho[key]

def ghep(b, dai, ten, ir, muc=.8):
    x = b.ra(ir); n = int(dai * SR); y = x[:, :n].copy(); d = x[:, n:]; y[:, :d.shape[1]] += d      # đuôi vang vòng về đầu
    y = nen(loc(y, 45)); y = np.tanh(y / np.abs(y).max() * 1.5) / np.tanh(1.5) * muc; k = int(LAN * SR)
    y = np.concatenate([y[:, -k:], y, y[:, :k]], 1); ghi(f'{RA}/{ten}.mp3', y, 80); print(ten, round(dai, 3), 's', os.path.getsize(f'{RA}/{ten}.mp3') // 1024, 'KB'); return y

def ngay():
    """80 nhịp một phút, 20 nhịp 4/4 = 60 giây, giọng Sol điệu Bắc: Sol La Đô Rê Mi."""
    q = 60 / 80; bar = 4 * q; dai = 20 * bar; b = Ban(dai + 4); th = [55, 57, 60, 62, 64]; not_ = lambda i: th[i % 5] + 12 * (i // 5)   # i=0 là Sol3
    # Giai điệu: (phách, bậc, độ dài); bậc 5 = Sol4
    A = [(0, 7, 1.5), (1.5, 8, .5), (2, 9, 1), (3, 8, 1), (4, 7, 1), (5, 5, 1), (6, 6, 2), (8, 5, 1.5), (9.5, 6, .5), (10, 7, 1), (11, 9, 1), (12, 8, 3)]
    A2 = [(0, 7, 1.5), (1.5, 8, .5), (2, 9, 1), (3, 10, 1), (4, 9, 1), (5, 8, 1), (6, 7, 2), (8, 6, 1), (9, 7, .5), (9.5, 6, .5), (10, 5, 1), (11, 4, 1), (12, 5, 3.4)]
    B = [(0, 10, 2), (2, 9, .5), (2.5, 10, .5), (3, 11, 1), (4, 10, 1), (5, 9, .5), (5.5, 8, .5), (6, 9, 2), (8, 8, 1), (9, 9, .5), (9.5, 8, .5), (10, 7, 1), (11, 6, 1), (12, 7, 3)]
    goc = {0: 5, 1: 3, 2: 0, 3: 1}
    nen_ = [0, 0, 3, 1, 0, 0, 3, 0, 2, 3, 0, 1, 0, 0, 3, 1, 2, 3, 1, 0]       # bậc trầm của từng ô nhịp
    for k in range(20):
        t0 = k * bar; g = nen_[k] - 5 if nen_[k] >= 3 else nen_[k]
        b.dat(t0, nho(dan_nguyet, not_(g) - 12 if not_(g) > 47 else not_(g), 2.4), .42, -.1, .2)
        if k % 2: b.dat(t0 + 2.5 * q, nho(dan_nguyet, not_(g + 2) - 12, 1.6), .26, -.1, .2)
        mau = [0, 2, 4, 5, 7, 5, 4, 2] if k % 4 != 3 else [0, 2, 3, 5, 6, 8, 7, 5]
        for j, d in enumerate(mau):                                             # đàn tranh rải móc đơn
            if k % 4 == 3 and j > 5: continue
            b.dat(t0 + j * q / 2 + r.normal(0, .006), nho(dan_tranh, not_(g + d + 2), 2.2), (.20 if j % 2 else .27) * r.uniform(.85, 1.1), .42, .3)
        if k in (3, 11, 15):                                                    # vuốt đàn tranh cuối câu
            for j in range(11): b.dat(t0 + 3 * q + j * .045, nho(dan_tranh, not_(15 - j), 1.8), .16 + .006 * j, .5 - j * .05, .35)
        if k in (7, 19):
            for j in range(12): b.dat(t0 + 2.9 * q + j * .05, nho(dan_tranh, not_(2 + j), 1.8), .13 + .008 * j, -.2 + j * .06, .35)
        for p, l in ((0, .30), (2.5, .16), (3, .20)):
            if k >= 4: b.dat(t0 + p * q, nho(trong, 88 if p == 0 else 132, .9, .8, .16), l * .62, -.25, .22)
        for p in (1, 3): b.dat(t0 + p * q, nho(go, 1280 if p == 1 else 1130, .2), .055, .3, .3)
        if k in (0, 12): b.dat(t0, nho(trong_dong, 196, 4.5), .15, 0, .35)
    def cau(ds, o, nc, l):
        for i, (p, d, le) in enumerate(ds):
            t = (o * 4 + p) * q + r.normal(0, .008); m = not_(d)
            if nc == 'sao': b.dat(t, sao(m, le * q * .96, .9, tu=not_(d - 1) if i % 3 == 0 else None, rung=.2 if le >= 1 else .05), l, -.32, .34)
            else: b.dat(t, dan_tranh(m, 2.4, .9, rung=.28 if le >= 1.5 else 0, vuot=-1.2 if i % 4 == 1 else 0), l, .15, .3)
    cau(A, 0, 'tranh', .46); cau(A2, 4, 'tranh', .46)
    cau(B, 8, 'sao', .15); cau(A, 12, 'sao', .13); cau(A, 12, 'tranh', .30); cau(A2, 16, 'sao', .14); cau(A2, 16, 'tranh', .28)      # sáo ngân liền hơi nên chỉ cần nửa mức đàn gảy
    return ghep(b, dai, 'nhac_ngay', vang(1.5)), dai

def dem():
    """60 nhịp một phút, 15 nhịp 4/4 = 60 giây, giọng La điệu Nam: La Đô Rê Mi Sol."""
    q = 1.; bar = 4.; dai = 60.; b = Ban(dai + 5); th = [57, 60, 62, 64, 67]; not_ = lambda i: th[i % 5] + 12 * (i // 5)
    goc = [0, 0, 2, 0, 3, 2, 0, 0, 4, 2, 3, 0, 2, 3, 0]
    for k in range(15):
        t0 = k * bar; g = goc[k]; b.dat(t0, nho(dan_nguyet, not_(g) - 24 if not_(g) - 24 > 38 else not_(g) - 12, 3.4), .40, 0, .3)
        for j, d in enumerate([0, 2, 5, 4, 7, 5]):
            if j == 5 and k % 2: continue
            b.dat(t0 + .5 + j * .5 + r.normal(0, .012), nho(dan_tranh, not_(g + d), 2.8), .17 * r.uniform(.8, 1.1), .4 - .1 * j, .45)
        if k % 5 == 0: b.dat(t0, nho(trong_dong, 146.8, 5.), .16, 0, .5)
        if k % 5 == 4:
            for j in range(9): b.dat(t0 + 2.6 + j * .075, nho(dan_tranh, not_(12 - j), 2.4), .13, .5 - .1 * j, .5)
        if k % 2: b.dat(t0 + 2, nho(go, 640, .3, .7, .05), .05, -.35, .6)
    C = [(4, 7, 2.5), (6.5, 6, .5), (7, 5, 3), (12, 8, 2), (14, 7, 1), (15, 6, 1), (16, 7, 4), (24, 9, 2.5), (26.5, 8, .5), (27, 7, 1), (28, 8, 3), (32, 7, 1.5), (33.5, 6, .5), (34, 5, 2), (36, 6, 1), (37, 5, 1), (38, 4, 2), (44, 7, 2), (46, 9, 1), (47, 8, 1), (48, 7, 2), (50, 6, 2), (52, 5, 5)]
    for i, (p, d, le) in enumerate(C): b.dat(p + r.normal(0, .015), sao(not_(d), le * .97, .9, tu=not_(d) - 1.6 if i % 2 == 0 else None, rung=.3, luyen=not_(d) - .8 if le >= 3 else None), .16, -.25, .55)
    for p, d in ((0, 9), (1.5, 8), (20, 9), (21, 10), (22, 9), (40, 7), (41, 8), (42, 9), (43, 7), (58, 5), (59, 7)): b.dat(p, dan_tranh(not_(d), 3, .8, rung=.35, vuot=-1.), .30, .2, .45)
    return ghep(b, dai, 'nhac_dem', vang(2.4, 4200), .64), dai      # đêm nhỏ hơn ngày một chút

if __name__ == '__main__':
    J = {}
    for f, t in ((ngay, 'nhac_ngay'), (dem, 'nhac_dem')): _, d = f(); J[t] = {'lead': LAN, 'loop': round(d, 5)}
    p = RA + '/am_thanh.json'; o = json.load(open(p)) if os.path.exists(p) else {}; o['music'] = J; json.dump(o, open(p, 'w'), separators=(',', ':'))
