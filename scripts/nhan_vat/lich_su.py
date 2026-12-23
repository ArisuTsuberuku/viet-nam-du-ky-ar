"""Tám nhân vật lịch sử (cùng bộ khung, cùng phong cách với nhan_vat.py; quy ước khớp: README.md).

    python3 scripts/nhan_vat/lich_su.py [thư mục ra] [trung_trac ba_trieu ngo_quyen ly_thuong_kiet tran_hung_dao le_loi nguyen_trai quang_trung]

Căn cứ trang phục, chỗ nào phỏng đoán: docs/12-nhan-vat-lich-su-can-cu-trang-phuc.md.
"""
import io
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from nhan_vat import DA, NC, VANG, foot, hand, mix, phang, quanh, xuat
from sdf import A, Part, box, cone, cut, ell, half, hx, inter, moved, revolve, rot, shell, slab, torus, tube, union

FIX, CHU, KL = 'MAT_FIX_VAI', 'MAT_CHU_AO', 'MAT_FIX_VANG'
THEP, DONG, DO, DEN = '#cfd6dc', '#b98a4a', '#a51d1a', '#26211f'


# ---------------------------------------------------------------- hoa văn (xám trắng, nhân với màu đỉnh)
def _webp(im, q=80):
    b = io.BytesIO()
    im.save(b, 'WEBP', quality=q, method=6)
    return b.getvalue()


def hoa_van():
    S, out = 256, {}
    im = Image.new('RGB', (S, S), '#3a3634')        # giáp lá: phiến đứng bo đầu, xâu dây
    d = ImageDraw.Draw(im)
    w, h = S // 8, S // 4
    for j in range(-1, 5):
        for i in range(8):
            x, y = i * w, j * h
            d.rounded_rectangle((x + 1, y + 2, x + w - 2, y + h + 9), 9, fill='#cfcac4', outline='#6d6762', width=2)
            d.rectangle((x + 5, y + 12, x + 9, y + h - 8), fill='#ffffff')
            for k in (14, 26):
                d.ellipse((x + w / 2 + 1, y + k, x + w / 2 + 6, y + k + 5), fill='#5a4a44')
    out['giap_la'] = _webp(im)
    im = Image.new('RGB', (S, S), '#3a3634')        # giáp vảy cá: hàng trên đè lên hàng dưới
    d = ImageDraw.Draw(im)
    w = h = S / 8
    for j in range(8, -2, -1):
        for i in range(-1, 9):
            x, y = (i + .5 * (j % 2)) * w, j * h
            d.ellipse((x + 1, y - h * .75, x + w - 1, y + h * 1.28), fill='#c4bfb9', outline='#55504c', width=3)
            d.ellipse((x + 7, y - h * .3, x + w - 9, y + h * .98), fill='#ffffff')
            d.ellipse((x + 6, y - h * .6, x + w - 6, y + h * .74), fill='#d6d1cb')
    out['giap_vay'] = _webp(im.resize((192, 192), Image.LANCZOS), 60)

    def lap_(ve):       # vẽ gấp 3 rồi thu lại cho nét mịn, lặp liền mép
        im = Image.new('RGB', (S * 3, S * 3), '#ffffff')
        ve(ImageDraw.Draw(im), 3)
        return _webp(im.resize((S, S), Image.LANCZOS), 84)
    K, K2 = '#a59c95', '#cbc4bd'

    def cuc(d, z):      # hoa cúc tròn thời Lý – Trần
        for cx, cy, r in ((64, 64, 46), (192, 192, 46)):
            for i in range(14):
                a = i * np.pi / 7
                x, y = cx + r * .62 * np.cos(a), cy + r * .62 * np.sin(a)
                d.ellipse([z * q for q in (x - 9, y - 9, x + 9, y + 9)], fill=K2, outline=K, width=3 * z)
            d.ellipse([z * q for q in (cx - r, cy - r, cx + r, cy + r)], outline=K, width=4 * z)
            d.ellipse([z * q for q in (cx - 14, cy - 14, cx + 14, cy + 14)], fill='#ffffff', outline=K, width=4 * z)
            d.ellipse([z * q for q in (cx - 5, cy - 5, cx + 5, cy + 5)], fill=K)
        for cx, cy in ((192, 64), (64, 192)):
            for i in range(4):
                a = i * np.pi / 2 + np.pi / 4
                x, y = cx + 11 * np.cos(a), cy + 11 * np.sin(a)
                d.ellipse([z * q for q in (x - 8, y - 8, x + 8, y + 8)], fill=K2, outline=K, width=2 * z)
    out['cuc'] = lap_(cuc)

    def may(d, z):      # mây cuộn có đuôi
        for cx, cy, s in ((66, 62, 1), (194, 190, 1), (194, 62, -1), (66, 190, -1)):
            d.polygon([(z * (cx + s * a), z * (cy + b)) for a, b in ((-30, 12), (30, 12), (52, 22), (20, 20), (-34, 20))], fill=K2)
            for ox, oy, r in ((-22, 4, 13), (22, 4, 13), (0, -8, 19)):
                X, Y = cx + s * ox, cy + oy
                d.ellipse([z * q for q in (X - r, Y - r, X + r, Y + r)], fill=K2, outline=K, width=3 * z)
                pts = [(z * (X + s * r * (.72 - .10 * t) * np.cos(t)), z * (Y + r * (.72 - .10 * t) * np.sin(t))) for t in np.linspace(0, 5.6, 40)]
                d.line(pts, fill=K, width=3 * z, joint='curve')
    out['may'] = lap_(may)

    n = 384             # rồng cuộn tròn thêu vàng: thân uốn, vảy, đầu ở giữa, mây lửa quanh
    im = Image.new('RGB', (n * 2, n * 2), '#8a1f16')
    d = ImageDraw.Draw(im)
    e = lambda x, y, r, **q: d.ellipse(((n + x - r), (n + y - r), (n + x + r), (n + y + r)), **q)
    e(0, 0, 372, fill='#f2c55c')
    e(0, 0, 350, fill='#9c2418')
    th = np.linspace(-.5, 9.6, 260)
    R = np.interp(th, [-.5, 5.2, 9.6], [292, 232, 96])
    R = R + 26 * np.sin(th * 7)        # thân uốn lượn hình sin như rồng Lý – Trần – Lê sơ
    X, Y = R * np.cos(th), R * np.sin(th)
    W = np.interp(th, [-.5, 1.5, 8.2, 9.6], [6, 24, 34, 28])
    for k in range(0, 260, 9):      # vây lưng
        a = th[k]
        d.polygon([(n + X[k] + (W[k] + 24) * np.cos(a), n + Y[k] + (W[k] + 24) * np.sin(a)), (n + X[k] + W[k] * np.cos(a - .10), n + Y[k] + W[k] * np.sin(a - .10)), (n + X[k] + W[k] * np.cos(a + .14), n + Y[k] + W[k] * np.sin(a + .14))], fill='#ffe9a8')
    for x, y, w_ in zip(X, Y, W):
        e(x, y, w_, fill='#d8902a')
    for x, y, w_ in zip(X, Y, W):
        e(x, y, w_ * .78, fill='#f6cf6a')
    for k in range(4, 256, 7):
        e(X[k], Y[k], W[k] * .5, outline='#b8701c', width=5)
    for a0, r0 in ((1.1, 268), (3.0, 250), (4.6, 238), (6.3, 210)):      # bốn chân
        x, y = r0 * np.cos(a0), r0 * np.sin(a0)
        for q in (-.55, -.18, .2, .55):
            d.line((n + x, n + y, n + x + 74 * np.cos(a0 + 2.5 + q), n + y + 74 * np.sin(a0 + 2.5 + q)), fill='#ffe08a', width=12)
    hxx, hy_ = X[-1] - 6, Y[-1] - 4      # đầu rồng
    for a in np.linspace(1.6, 5.4, 9):      # bờm
        d.line((n + hxx, n + hy_, n + hxx + 108 * np.cos(a), n + hy_ + 108 * np.sin(a)), fill='#ffe9a8', width=16)
    e(hxx, hy_, 62, fill='#f8d878', outline='#b8701c', width=5)
    e(hxx + 52, hy_ + 24, 38, fill='#f8d878', outline='#b8701c', width=5)
    for s in (-1, 1):
        d.line((n + hxx - 20, n + hy_ - 30, n + hxx - 70, n + hy_ - 84 + s * 16, n + hxx - 104, n + hy_ - 92 + s * 34), fill='#fff0bc', width=14)
        e(hxx + 12 + s * 17, hy_ - 14, 11, fill='#3a0f0a')
    e(78, -34, 24, fill='#ff5a30')
    im = im.resize((192, 192), Image.LANCZOS)
    out['rong'] = _webp(im, 84)
    im = Image.new('RGB', (S, S), '#c4231c')        # cờ đào: mặt trời vàng giữa nền đỏ (u dọc cán, v ngang)
    d = ImageDraw.Draw(im)
    d.ellipse((S * .5 - 66, S * .47 - 56, S * .5 + 66, S * .47 + 56), fill='#f6c945')
    out['co_dao'] = _webp(im)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tho_nam_quoc_son_ha.webp'), 'rb') as f:     # bốn câu chữ Hán, đọc từ phải sang
        out['tho'] = f.read()
    return out


def vat_lieu():
    t = lambda i, r, m=0.: {"pbrMetallicRoughness": {"roughnessFactor": r, "metallicFactor": m, "baseColorTexture": {"index": i}}}
    return {'MAT_FIX_GIAPLA': t('giap_la', .42, .45), 'MAT_FIX_GIAPVAY': t('giap_vay', .40, .5), 'MAT_CHU_MAY': t('may', .6), 'MAT_FIX_MAY': t('may', .6), 'MAT_CHU_CUC': t('cuc', .6), 'MAT_FIX_CUC': t('cuc', .6), 'MAT_FIX_RONG': t('rong', .55), 'MAT_FIX_DS': t('dong_son', .7), 'MAT_FIX_CO': t('co_dao', .8), 'MAT_FIX_THO': t('tho', .8),
            'MAT_FIX_THEP': {"pbrMetallicRoughness": {"roughnessFactor": .26, "metallicFactor": .8}}}


# ---------------------------------------------------------------- đầu
def dau(p, da=DA, mat_c='#2b1a12', r=(15, 15.4, 14.2), may=.62, xech=.0, moi='#b4584e', ma='#e08c74', nu=False, hy=76., mieng=1., cuoi=.75, long_may='#231712', gia=0.):
    """Như nhan_vat.head nhưng vẻ mặt trang nghiêm: miệng khép, lông mày có độ xếch (xech > 0: đuôi mày cao, mày gằn)."""
    H = union(ell((0, hy, 0), r), ell((0, hy - 7.2, 2.2), (11.0 if nu else 11.8, 7.4, 9.8)), ell((-6.6, hy - 5.8, 6.4), 5.5), ell((6.6, hy - 5.8, 6.4), 5.5), k=7)
    mui = ell((0, hy - 3.6, 14.2), (1.35, 1.1, 1.5)) if nu else union(ell((0, hy - 3.7, 14.3), (1.75, 1.3, 1.8)), cone((0, hy + .5, 13.4), (0, hy - 3, 14.4), .8, 1.0), k=1.5)
    tai = [union(ell((s * 14.7, hy - 2.2, -.6), (2.1, 3.9, 2.8)), ell((s * 14.9, hy - 5.6, -.2), (1.3, 1.7, 1.6)), k=1.5) for s in (-1, 1)]

    def fz(x, y):
        z = np.linspace(20, 2, 400)
        return z[np.argmax(H(np.stack([np.full(400, x), np.full(400, y), z], 1)) < 0)]

    def dac(V, N):
        c = np.tile(hx(da), (len(V), 1))
        for s in (-1, 1):
            g = (np.exp(-(((V[:, 0] - s * 8.8) / 3.3) ** 2 + ((V[:, 1] - hy + 5.6) / 2.4) ** 2)) * (V[:, 2] > 4))[:, None] * (.62 if nu else .42)
            c = c * (1 - g) + hx(ma) * g
            if gia:     # nếp cười và quầng mắt của người lớn tuổi
                e = (np.exp(-(((V[:, 0] - s * (5.0 + .28 * (hy - 4 - V[:, 1]))) / .5) ** 2)) * (V[:, 1] < hy - 4.2) * (V[:, 1] > hy - 9.5) * (V[:, 2] > 4))[:, None] * gia
                c = c * (1 - .4 * e)
        t = np.exp(-(((np.abs(V[:, 0]) - 15.6) / 1.8) ** 2 + ((V[:, 1] - hy + 2.2) / 2.2) ** 2))[:, None] * .35
        return c * (1 - t) + hx('#b06a50') * t
    p.add('MAT_FIX_DA', union(union(H, mui, *tai, k=2.4), cone((0, 58, -.6), (0, 66, 0), 4.4, 4.8), k=2), dac, 1600, 86, .8)
    m = lambda f, c, t=100: p.add('MAT_FIX_BONG', f, c, t, 26, 0)
    for s in (-1, 1):
        x, y = s * 6.0, hy - 1.0
        n = A([x / 15 ** 2, 0, fz(x, y) / 14 ** 2])
        R = rot('y', np.degrees(np.arctan2(n[0], n[2])))
        c = A([x, y, fz(x, y)])
        ky = 1. if nu else .90
        m(moved(ell((0, 0, -.35), (2.55, 3.3 * ky, 1.0)), c, R), '#fdfaf4')
        m(moved(ell((-s * .25, -.1, .05), (1.95, 2.8 * ky, .95)), c, R), lambda V, N, y=y: mix('#0d0705', mat_c, (y + .8 - V[:, 1]) / 2.6))
        m(moved(union(ell((.75, 1.05, .78), (.74, .86, .4)), ell((-.7, -1.2, .8), (.36, .4, .3))), c, R), '#ffffff', 60)
        u7 = np.linspace(0, 1, 7)
        lash = [(s * (-2.6 + 5.5 * u), (1.9 + 1.7 * np.sin(np.pi * min(1, u * .86 + .12)) - .9 * u * u) * ky, .55 - .8 * abs(u - .5) * (1 + u)) for u in u7]
        p.add('MAT_FIX_TOC', moved(tube(lash, np.interp(u7, [0, .5, 1], [.22, .5, .36] if nu else [.28, .46, .30])), c, R), '#1a0f0b', 110, 40, 0)
        u5 = np.linspace(0, 1, 6)
        br = [(s * (2.7 + 6.8 * u), hy + 4.5 + 1.2 * np.sin(np.pi * u * .9) - .5 * u + xech * (u - .35) * 2.6) for u in u5]
        p.add('MAT_FIX_TOC', tube([(a, b, fz(a, b) + .15) for a, b in br], np.interp(u5, [0, .45, 1], [may * 1.05, may * 1.45, may * .5])), long_may, 120, 40, 0)
    q = [(3.0 * u * mieng, hy - 7.7 + cuoi * u * u * mieng) for u in np.linspace(-1, 1, 7)]
    p.add('MAT_FIX_DA', tube([(a, b, fz(a, b) + .06) for a, b in q], np.array([.2, .42, .62, .68, .62, .42, .2]) * (1.12 if nu else .95)), moi, 120, 36, 0)
    H.fz = fz
    return H


def rau(H, fz, dai=14., rong=6.4, mau='#1d1512', mau2='#4a3a32', ria=1., hy=76., nhon=1., day=1.):
    """Râu: ria hai mép, chòm cằm thả xuống trước ngực (gắn vào HEAD nên quay theo đầu)."""
    c = lambda V, N: mix(mau, mau2, .42 + .42 * np.sin(V[:, 0] * 3.4 + 1.1 * np.sin(V[:, 1] * .28)) + .16 * np.sin(V[:, 0] * 8))
    if ria:
        H.add('MAT_FIX_TOC', union(*[tube([(s * .4, hy - 5.8, fz(0, hy - 5.8) + .25), (s * 3.0, hy - 6.2, fz(3.0, hy - 6.2) + .4), (s * 5.4, hy - 8.2, fz(5.4, hy - 8.2) + .5), (s * 6.6, hy - 8.4 - 3.6 * ria, fz(6, hy - 10) + .8)], [.5, .95, .8, .16]) for s in (-1, 1)]), c, 260, 60, 0)
    if dai:
        y0 = hy - 10.6
        soi = []
        for x in np.linspace(-1, 1, 5):
            X = x * rong * .62
            z0 = fz(X, y0)
            soi.append(tube([(X, y0 + .5 + 1.5 * x * x, fz(X, y0 + .5 + 1.5 * x * x) - .5), (X * 1.10, y0 - dai * .28, z0 + .9), (X * .80, y0 - dai * .66, z0 + 1.2), (X * .22 / nhon, y0 - dai * (1 - .12 * x * x), z0 + .3)], [1.1 * day, 1.75 * day, 1.3 * day, .2]))
        H.add('MAT_FIX_TOC', union(*soi, ell((0, y0 - dai * .22, fz(0, y0) - .6), (rong * .62, dai * .28, 1.6)), k=2.2), c, 560, 84, .3)


# ---------------------------------------------------------------- áo, giáp, đồ cầm tay
def huong(d, up=(0, 0, 1)):
    """Ma trận đưa trục y về hướng d."""
    y = A(d, float) / np.linalg.norm(d)
    x = np.cross(y, A(up, float))
    x /= np.linalg.norm(x)
    return np.stack([x, y, np.cross(x, y)], 1)


def tien(P, mat, prof, col, c=(0, 0, 0), R=None, n=28, sx=1., sz=1., ao=.35, uv=None, song=None, nhan=50):
    """Khối tiện tròn (lưới thẳng, nét hơn SDF): prof [(bán kính, cao)] đi từ dưới lên ở mặt ngoài. uv=(lặp quanh, cao một ảnh)."""
    R, prof = np.eye(3) if R is None else R, A(prof, float)
    seg = np.diff(prof, axis=0)
    ns = np.stack([seg[:, 1], -seg[:, 0]], 1) / np.maximum(np.linalg.norm(seg, axis=1), 1e-9)[:, None]
    L = np.r_[0, np.cumsum(np.linalg.norm(seg, axis=1))]
    a = np.linspace(0, 2 * np.pi, n + 1)
    V, N, T, U, m = [], [], [], [], 0
    for i in range(len(seg)):
        for e, k in ((0, i - 1), (1, i + 1)):
            v = ns[i]
            if 0 <= k < len(seg) and ns[k] @ v > np.cos(np.radians(nhan)):
                v = ns[k] + v
            v = v / np.linalg.norm(v)
            r, y = prof[i + e]
            q = r * (song(a, y) if song else 1.)
            V.append(np.stack([q * np.sin(a) * sx, 0 * a + y, q * np.cos(a) * sz], 1))
            w = np.stack([v[0] * np.sin(a) / sx, 0 * a + v[1], v[0] * np.cos(a) / sz], 1)
            N.append(w / np.linalg.norm(w, axis=1, keepdims=True))
            if uv:
                U.append(np.stack([a / (2 * np.pi) * uv[0], 0 * a - L[i + e] / uv[1]], 1))
        k = np.arange(n) + m
        if prof[i][0] > 1e-6:
            T.append(np.stack([k, k + 1, k + n + 2], 1))
        if prof[i + 1][0] > 1e-6:
            T.append(np.stack([k, k + n + 2, k + n + 1], 1))
        m += 2 * (n + 1)
    P.raw(mat, np.concatenate(V) @ R.T + A(c, float), np.concatenate(N) @ R.T, np.concatenate(T), col, ao, np.concatenate(U) if uv else None)


def vong(P, mat, c, r, day, col, R=None, sz=1., sy=1., n=26, ao=.2, m=6, sx=1.):
    """Vòng tròn (nhẫn, vòng cổ, đai) bằng khối tiện."""
    t = np.linspace(0, 2 * np.pi, m + 1)
    tien(P, mat, np.stack([r + day * np.cos(t), day * sy * np.sin(t)], 1), col, c, R, n, sx, sz, ao, nhan=80)


def la(P, mat, c, R, dai, rong, col, cong=0., nu=5, nv=8, day=.16, gay=.4, nhon=.8):
    """Lá, lông chim, ngọn lửa: dải thon dài mọc theo trục y của R, uốn theo -z."""
    c = A(c, float)

    def fn(u, v):
        w = rong * (.32 + .68 * np.sin(np.pi * np.clip(v * nhon + .1, 0, 1)) ** .7) * np.clip((1 - v) * 7, .02, 1) ** .5
        return np.stack([u * w, v * dai, -cong * v ** 2 - gay * np.abs(u)], 1) @ R.T + c
    P.vai(mat, fn, nu, nv, col, day, .3)


def dia(P, mat, c, R, r, col=NC, n=36, phong=.0):
    """Đĩa tròn phẳng có ảnh (rồng thêu, bổ tử); mặt theo +z của R."""
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    c = A(c, float)
    V = np.concatenate([[[0, 0, phong]], np.stack([r * np.sin(a), r * np.cos(a), 0 * a], 1)]) @ R.T + c
    P.raw(mat, V, np.tile(R @ A([0, 0, 1.]), (n + 1, 1)), [[0, (i + 1) % n + 1, i + 1] for i in range(n)], col, .3, np.concatenate([[[.5, .5]], np.stack([.5 + .49 * np.sin(a), .5 - .49 * np.cos(a)], 1)]))


def than_giap(B, mat='MAT_FIX_GIAPVAY', mau='#d9dee3', vien=VANG, lap=5, h=17., guong=True, day=0.):
    f = union(revolve([(0, 33.5), (10.4 + day, 33.5), (10.0 + day, 38), (9.2 + day, 43), (9.9 + day, 50), (10.8 + day, 55), (9.2, 59.6), (5.4, 61.6), (0, 61.6)], sz=.84), ell((-3.8, 53, 4.4), (5, 4.4, 4.0)), ell((3.8, 53, 4.4), (5, 4.4, 4.0)), k=2.6)
    B.add(mat, f, mau, 1500, 88, .8, uv=quanh(h=h, lap=lap))
    if guong:       # hộ tâm: hai gương tròn trước ngực
        for g in (-1, 1):
            tien(B, KL, [(3.7, -.6), (3.9, .3), (3.3, .9), (2.8, .45), (1.4, .8), (0, 1.1)], vien, (g * 4.3, 52.4, 8.6), rot('y', g * 15) @ rot('x', 84), 18)
    return f


def dai_lung(B, y=36.6, r=10.5, mau='#5a2a1c', mat=FIX, khoa=VANG, sz=.84, cao=1.9):
    tien(B, mat, [(r - 1.4, -cao), (r, -cao), (r + .35, 0), (r, cao), (r - 1.4, cao)], mau, (0, y, 0), None, 36, 1, sz, .4)
    if khoa:
        B.add(KL, union(box((0, y, r * sz + .3), (2.7, 2.2, .7), .7), ell((0, y, r * sz + .9), (1.5, 1.3, .8)), k=.4), khoa, 180, 36, .2)
        for g in (34, 58, -34, -58):
            a = np.radians(g)
            B.add(KL, moved(box((0, 0, 0), (1.15, 1.25, .4), .35), ((r + .3) * np.sin(a), y, (r + .3) * sz * np.cos(a)), rot('y', g)), khoa, 44, 20, .1)


def nua_vay(name, dz, top, L, r0, r1, mat, col, goc=94, sz=.84, nep=.03, k=9, day=.34, uv=None, ph=0., nu=19, nv=9, pz=5., cong=1.2):
    """Nửa vạt áo ôm quanh hông (trước hoặc sau), gắn khớp hông để đưa theo bước chân."""
    P = Part(name, (0, top - 1.5, dz * pz))

    def fn(u, v):
        t = u * np.radians(goc) * -dz
        r = (r0 + (r1 - r0) * v ** cong) * (1 + nep * v * np.cos(k * t + ph))
        return np.stack([np.sin(t) * r * 1.0, top - L * v, dz * np.cos(t) * r * (sz + (1 - sz) * .4 * v)], 1)
    P.vai(mat, fn, nu, nv, col, day, .6, uv=uv)
    P.fn = fn
    return P


def vien_vay(P, mat, mau, v0=.93, v1=1.0, day=.12, u0=-1., u1=1., nu=19):
    """Đường viền chạy ở gấu vạt áo."""
    def fn(u, v):
        a, b = u0 + (u1 - u0) * (u + 1) / 2, v0 + (v1 - v0) * v
        e = 1e-3
        n = np.cross(P.fn(a + e, b) - P.fn(a, b), P.fn(a, b + e) - P.fn(a, b))
        return P.fn(a, b) + n / np.linalg.norm(n, axis=1, keepdims=True) * .42
    P.vai(mat, fn, nu, 3, mau, day, 0)


def ao_choang(mat='MAT_CHU_AO', vien=VANG, top=60.5, L=50, col=NC, r=9.5, lot=None, uv=None):
    """Áo choàng: khớp ở gáy, xoè dần, nếp dọc; vật liệu màu người chơi."""
    C = Part('CAPE', (0, 58, -6))

    def fn(u, v):
        t = u * np.radians(78 - 18 * v)
        R = r + 9.5 * v ** .8
        g = .75 * v ** .7 * np.cos(u * 11)
        return np.stack([-np.sin(t) * (R + g * .5), top - L * v - 2.2 * v * np.cos(u * 1.5) + 1.6 * np.abs(u) ** 2 * (v < .02), -np.cos(t) * (8.6 + 7.4 * v ** .7 + g) - .8], 1)
    C.vai(mat, fn, 25, 13, col, .38, .6, uv=uv)
    C.fn = fn
    if vien:
        vien_vay(C, KL, vien, .945, .985, .1, nu=25)
    return C


def cau_vai(q, s, mat='MAT_FIX_GIAPVAY', mau='#d9dee3', vien=VANG, r=5.4, lop=2):
    """Giáp vai nhiều lớp, gắn vào tay nên đưa theo tay."""
    for i in range(lop):
        c, k = (s * (10.2 + 1.5 * i), 57.4 - 3.0 * i, 0), 1 - .06 * i
        f = cut(shell(ell(c, (r * k, r * k, r * k * 1.05)), .5), half(1, 1, c[1] - 2.2), moved(half(0, 1, 0), (s * 7.2, 0, 0)) if s > 0 else moved(half(0, -1, 0), (s * 7.2, 0, 0)), k=.3)
        q.add(mat, f, mau, 300, 60, .5, uv=quanh((c[0], 0, 0), 12., lap=3))
        if vien:
            vong(q, KL, (c[0], c[1] - 2.2, 0), r * k * .93, .42, vien, n=18, m=5)


def tam(P, mat, fn, nu, nv, col, lap=(1, 1), day=.3, ao=.5):
    """Tấm mềm có ảnh lặp (lần ngang, lần dọc)."""
    k = len(P.pieces)
    P.vai(mat, fn, nu, nv, col, day, ao, uv=True)
    for q in P.pieces[k:]:
        q[7] = q[7] * A(lap, float)


def che_co(H, mat, mau, goc=128, dai=17, y=83., loe=2.6, vien=VANG, r=16.4, lap=(5, 1.25)):
    """Diềm giáp rủ từ vành mũ: hai bên tai và sau gáy, chừa mặt."""
    def fn(u, v):
        t = np.pi - u * np.radians(goc - 10 * v)
        q = r + loe * v ** 1.5
        return np.stack([q * np.sin(t), y - dai * v * (1 - .10 * np.abs(u) ** 4), q * .97 * np.cos(t) - .5], 1)
    tam(H, mat, fn, 27, 6, mau, lap)
    if vien:
        g = lambda u, v: fn(u, .94 + .06 * v) + np.stack([0 * u, 0 * u, 0 * u], 1)
        H.vai(KL, g, 27, 2, vien, .55, 0)


def mu_tru(H, mau, vien=VANG, y=82.4, cao=15.5, gan=8, sau=.05, r=16.2, lop=None):
    """Mũ trụ: chỏm có gân múi, vành cuộn trước trán."""
    t = np.linspace(0, 1, 7)
    prof = [(r * np.cos(a * np.pi / 2) ** .72, y + cao * np.sin(a * np.pi / 2)) for a in t]
    prof[-1] = (0, y + cao)
    ph = lambda a, z: 1 + sau * np.abs(np.cos(a * gan / 2)) ** 14 * np.clip((y + cao - z) / 6, 0, 1)
    col = lambda V, N: mix(mau, vien, 1.3 * np.abs(np.cos(np.arctan2(V[:, 0], (V[:, 2] + .5)) * gan / 2)) ** 14)
    tien(H, KL, prof, col, (0, 0, -.5), None, gan * 6, 1, .97, .4, song=ph)
    vong(H, KL, (0, y, -.5), r + .2, 1.5, vien, rot('x', -3), .97, 1.25, 36, .3, 7)


def ngu(H, y, mau=NC):
    """Ngù mũ: chùm lông xoè tròn rủ quanh chóp nhọn."""
    tien(H, KL, [(3.4, y - 2.6), (2.2, y - .6), (1.5, y + 1.6), (1.3, y + 6.4), (2.0, y + 7.6), (.9, y + 9.6), (0, y + 12.4)], VANG, (0, 0, -.5), None, 14)
    c = lambda V, N: hx(mau) * (.84 + .16 * np.sin(np.arctan2(V[:, 0], V[:, 2] + .5) * 16))[:, None]
    tien(H, CHU, [(2.0, y + 1.0), (6.6, y - 2.0), (7.6, y - .4), (6.6, y + 3.0), (4.2, y + 5.8), (1.2, y + 6.8)], c, (0, 0, -.5), None, 48, song=lambda a, z: 1 + .10 * np.cos(a * 12) * np.clip((y + 4 - z) / 5, 0, 1), nhan=75)


def toc(H, sk, mau='#17100d', day=1.1, thap=68.5, tran=0., res=76, them=(), dinh=None):
    """Tóc ôm đầu, hở mặt."""
    f = cut(shell(sk, day), ell((0, 70.5 + tran, 12.5), (15.4, 15.2, 13)), half(1, 1, thap), *([half(1, -1, dinh)] if dinh else []), k=1.2)       # dinh: cắt phần khuất trong mũ
    H.add('MAT_FIX_TOC', union(f, *them, k=1.6) if them else f, lambda V, N: mix(mau, '#5b4a42', .16 + .16 * np.sin(np.arctan2(V[:, 0], V[:, 2]) * 26)), 620, res, .6)


def co_ao(B, mau, y=61.2, r=5.6, day=1.5):
    vong(B, FIX, (0, y, .2), r, day, mau, sy=1.15, n=24, ao=.6)


def khan_vai(B, mat=CHU, mau=NC, nut=True):
    """Khăn cuộn quanh cổ, thắt nút trước ngực, nối liền với áo choàng."""
    a = np.linspace(0, 2 * np.pi, 33)
    w = np.linspace(0, 2 * np.pi, 9)
    a, w = (q.ravel() for q in np.meshgrid(a, w, indexing='ij'))
    v = np.cos(a / 2) ** 6 if nut else 0 * a
    v = np.where(np.cos(a) > 0, np.clip(np.cos(a), 0, 1) ** 3, 0) * (1 if nut else .3)
    R = 8.4 + 1.9 * np.cos(w)
    V = np.stack([R * np.sin(a), 60.2 + 1.6 * np.sin(w) - 2.6 * v, (R * .92 + .9 * v) * np.cos(a)], 1)
    N = np.stack([np.cos(w) * np.sin(a), np.sin(w), np.cos(w) * np.cos(a)], 1)
    k = (np.arange(32)[:, None] * 9 + np.arange(8)[None]).ravel()
    T = np.concatenate([np.stack([k, k + 9, k + 10], 1), np.stack([k, k + 10, k + 1], 1)])
    c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    T = T if (c * N[T].mean(1)).sum() > 0 else T[:, ::-1]
    B.raw(mat, V, N, T, lambda V, N: hx(mau) * (.90 + .10 * np.sin(np.arctan2(V[:, 0], V[:, 2]) * 14 + V[:, 1] * 1.6))[:, None], .5)
    if nut:
        B.add(mat, union(ell((0, 57.6, 10.6), (2.3, 2.0, 1.5)), tube([(-.6, 57, 10.8), (-2.4, 53, 11.2), (-2.8, 49, 10.8)], [1.0, 1.4, .7]), tube([(.6, 57, 10.8), (2.0, 53.6, 11.4), (2.6, 50.6, 11.0)], [1.0, 1.3, .7]), k=.8), mau, 240, 54, .3)


def giap_dui(F, mat, mau, L=15, r0=11.3, r1=13.4, cap=((-.64, -.05), (.05, .64)), vien=VANG, lap=(1.6, 1.5), top=35.8, dz=1):
    """Tấm giáp che đùi, treo trên vạt áo."""
    fn = nua_vay('X', dz, top, L, r0, r1, mat, mau).fn
    for u0, u1 in cap:
        g = lambda u, v, u0=u0, u1=u1: fn(u0 + (u1 - u0) * (u + 1) / 2, v)
        tam(F, mat, g, 7, 5, mau, lap, .4)
        if vien:
            F.vai(KL, lambda u, v, g=g: g(u, .92 + .10 * v), 7, 2, vien, .62, 0)


def kiem(P, c, d, L=34, up=(0, 0, 1), vo=None, luoi=THEP, chuoi='#3a241a', w=1.35, day=.5, thang=True, chan=VANG, chuoi_dai=5.2):
    """Gươm: c = tâm bàn tay cầm, d = hướng mũi. vo = màu vỏ gươm (đang tra vỏ)."""
    R, c = huong(d, up), A(c, float)
    a = lambda f: moved(f, c, R)
    t = lambda mat, prof, col, n=12, sz=1., y=0., ao=.1: tien(P, mat, prof, col, c + R @ A([0, y, 0]), R, n, 1., sz, ao)
    t(FIX, [(.95, -chuoi_dai), (1.05, -1), (.9, 2.6)], chuoi)
    t(KL, [(0, -chuoi_dai - 2.2), (1.2, -chuoi_dai - 1.6), (1.45, -chuoi_dai - .7), (.8, -chuoi_dai + .2)], chan)
    P.add(KL, a(union(box((0, 3.2, 0), (3.1, .62, 1.15), .5), ell((0, 3.2, 0), (1.5, 1.1, 1.4)), k=.3)), chan, 130, 44, .1)
    if vo:
        t(FIX, [(1.75, 3.6), (1.45, L), (0, L + .8)], vo, 14, .7, 0, .4)
        for y in (6.0, L * .5, L - 1.2):
            vong(P, KL, c + R @ A([0, y, 0]), 1.62 - .008 * y, .38, chan, R, .72, 1.9, 14, 0, 6)
    else:
        # lưỡi: mặt cắt hình thoi, sống nổi giữa hai má
        ys = A([3.4, L * .5, L - (6 if thang else 9), L - 2.5, L])
        xa, xb = A([-w, -w, -w * .92, -w * (.45 if thang else .2), 0]), A([w, w, w * .92, w * (.45 if thang else .75), 0])
        if not thang:
            xa[-1] = xb[-1] = w * .6
        V, N, T = [], [], []
        for sz in (-1, 1):
            for x_ in (xa, xb):
                sg = 1 if x_ is xb else -1
                for m in range(4):
                    q = A([[(xa[m] + xb[m]) / 2, ys[m], sz * day], [x_[m], ys[m], 0], [x_[m + 1], ys[m + 1], 0], [(xa[m + 1] + xb[m + 1]) / 2, ys[m + 1], sz * day * (m < 3)]])
                    n = A([sg * day, 0, sz * w])
                    f = A([[0, 1, 2], [0, 2, 3]])
                    if np.cross(q[1] - q[0], q[2] - q[0]) @ n < 0:
                        f = f[:, ::-1]
                    T.append(f + 4 * len(V))
                    V.append(q)
                    N.append(np.tile(n / np.linalg.norm(n), (4, 1)))
        P.raw('MAT_FIX_THEP', np.concatenate(V) @ R.T + c, np.concatenate(N) @ R.T, np.concatenate(T), luoi)


def cuon(P, c, d, L=13, r=1.7, giay='#f0e2bd', dai=NC):
    """Cuộn thư buộc dải màu người chơi."""
    R, c = huong(d), A(c, float)
    t = lambda mat, prof, col, n=16: tien(P, mat, prof, col, c, R, n)
    t(FIX, [(0, -L / 2), (r, -L / 2), (r, L / 2), (0, L / 2)], giay, 20)
    for s in (-1, 1):
        t(FIX, [(.6, s * L / 2), (.6, s * (L / 2 + 1.2)), (1.1, s * (L / 2 + 1.5)), (.9, s * (L / 2 + 2.6)), (0, s * (L / 2 + 2.9))][::s] if s > 0 else [(0, -L / 2 - 2.9), (.9, -L / 2 - 2.6), (1.1, -L / 2 - 1.5), (.6, -L / 2 - 1.2), (.6, -L / 2)], '#6b2f1e', 12)
    vong(P, CHU, c, r + .1, .45, dai, R, 1, 2.2, 18, 0, 6)


def chan_ung(s, quan='#3b2a26', ung='#241d1b', x=4.6, mui=VANG, coung=15.5, vai_quan=FIX):
    """Quần nhét ủng."""
    q = Part('LEG_L' if s > 0 else 'LEG_R', (s * 4.5, 35, 0))
    q.add(vai_quan, union(cone((s * 4.4, 34.5, 0), (s * 5.0, 21, .2), 5.0, 4.9), cone((s * 5.0, 21, .2), (s * 5.1, 14.5, .2), 4.9, 3.9), k=2), quan, 340, 56, .9)
    q.add(FIX, union(cone((s * 5.1, coung - 1, .1), (s * 5.2, 5, 0), 4.0, 3.1), foot(s * 5.2, 1.0), k=2.2), ung, 420, 60, .7)
    vong(q, FIX, (s * 5.1, coung, .1), 3.9, .8, '#8a5a34', sy=1.3, n=20, m=8, ao=.3)
    if mui:
        q.add(KL, ell((s * 5.2, 5.0, 7.9), (1.6, .8, .9)), mui, 50, 18, .1)
    return q


def tay_xuoi(s, ao, mau, da, tay_r=(3.9, 3.6, 3.9), bao=None, uv=None):
    """Tay buông tự nhiên."""
    q = Part('ARM_L' if s > 0 else 'ARM_R', (s * 9.4, 57, 0))
    q.add(ao, union(cone((s * 9.3, 57, 0), (s * 14.0, 46.8, -.3), tay_r[0], tay_r[1]), cone((s * 14.0, 46.8, -.3), (s * 14.8, 40.4, 1.4), tay_r[1], tay_r[2]), k=2), mau, 380, 58, .8, uv=uv)
    q.add('MAT_FIX_DA', hand((s * 14.9, 35.4, 2.8), 2.9, s), da, 240, 36, .6)
    if bao:
        a, b = A([s * 14.3, 44.4, .2]), A([s * 14.9, 37.8, 2.1])
        d = np.linalg.norm(b - a)
        tien(q, bao[0], [(3.4, 0), (4.3, 0), (4.3, .7), (3.7, d), (2.8, d)], bao[1], a, huong(b - a), 18)
        vong(q, KL, b, 3.6, .42, VANG, huong(b - a), n=18, m=5)
    return q


def tay_gap(s, ao, mau, da, khuyu, co, tay, tay_r=(3.9, 3.6, 3.6), bao=None, r=2.9, uv=None):
    """Tay gập: khuỷu, cổ tay, bàn tay."""
    q = Part('ARM_L' if s > 0 else 'ARM_R', (s * 9.4, 57, 0))
    k, c, t = A(khuyu, float), A(co, float), A(tay, float)
    q.add(ao, union(cone((s * 9.3, 57, 0), k, tay_r[0], tay_r[1]), cone(k, c, tay_r[1], tay_r[2]), k=2), mau, 400, 60, .8, uv=uv)
    q.add('MAT_FIX_DA', union(cone(c, t, 2.3, 2.2), hand(t, r, s), k=1.4), da, 280, 40, .6)
    if bao:
        a, b = c + (k - c) * .56, c + (t - c) * .10        # bao tay che từ giữa cẳng tay tới cổ tay
        d, r0, r1 = np.linalg.norm(b - a), tay_r[1] + .5, tay_r[2] + .35
        tien(q, bao[0], [(r0 - .8, 0), (r0, 0), (r0, .7), (r1, d), (r1 - .9, d)], bao[1], a, huong(b - a), 18)
        vong(q, KL, b, r1 - .1, .42, VANG, huong(b - a), n=18, m=5)
    return q


# ============================================================================ TRẦN HƯNG ĐẠO
def tran_hung_dao():
    """Quốc công Tiết chế: giáp vảy ngoài áo bào đỏ sẫm, áo choàng, mũ trụ, tay phải cầm binh thư, tay trái tựa đốc gươm."""
    da, bao, giap = '#e2a680', '#8f1f1c', '#a9b3bb'
    B = Part('BODY', (0, 36, 0))
    than_giap(B, mau=giap, lap=5)
    dai_lung(B, mau='#3a1512')
    khan_vai(B)
    F, K = (nua_vay(n, dz, 35.5, 24, 10.4, 14.2, 'MAT_FIX_MAY', bao, uv=True) for n, dz in (('SKIRT_F', 1), ('SKIRT_B', -1)))
    vien_vay(F, KL, VANG, .9, .97)
    vien_vay(K, KL, VANG, .9, .97)
    giap_dui(F, 'MAT_FIX_GIAPVAY', giap)
    H = Part('HEAD', (0, 62.5, 0))
    sk = dau(H, da=da, may=.74, xech=.5, gia=.7, cuoi=.55, long_may='#3a302c')
    rau(H, sk.fz, dai=15.5, rong=6.6, mau='#2a211e', mau2='#6e625a', ria=1.2)
    mu_tru(H, giap)
    che_co(H, 'MAT_FIX_GIAPVAY', giap)
    H.add(KL, union(moved(ell((0, 0, 0), (2.8, 4.2, 1.2)), (0, 85.4, 16.4), rot('x', -14)), *[moved(ell((s * 4.4, -.6, -.6), (3.2, 1.8, 1.0)), (0, 85.2, 16.0), rot('z', s * 24)) for s in (-1, 1)], k=1.), '#ffd98a', 300, 60, .2)
    H.add(FIX, ell((0, 85.6, 17.6), (1.4, 1.9, .9)), '#c4201c', 60, 20, 0)
    ngu(H, 98.4)
    R = tay_gap(-1, 'MAT_FIX_MAY', bao, da, (-14.4, 47.4, 1.4), (-11.0, 47.0, 10.0), (-9.6, 48.0, 13.2), bao=(KL, '#8c7a58'), uv=quanh((-12, 0, 4), 24.))
    P = Part('PROP', (-9.6, 48, 13.2))      # binh thư
    cuon(P, (-9.2, 50.6, 14.6), (-.25, 1, .15), 15, 2.0)
    R.kids.append(P)
    L = tay_gap(1, 'MAT_FIX_MAY', bao, da, (15.8, 48.0, -2.0), (14.6, 42.0, 4.6), (13.4, 40.4, 7.4), bao=(KL, '#8c7a58'), uv=quanh((13, 0, 2), 24.))
    for q, s in ((R, -1), (L, 1)):
        cau_vai(q, s, mau=giap)
    kiem(L, (13.4, 40.6, 7.6), (.42, -1, -.62), 30, vo='#5a1512')
    return [B, F, K, *[chan_ung(s) for s in (-1, 1)], H, R, P, L, ao_choang('MAT_CHU_MAY', uv=True)]


# ============================================================================ TRƯNG TRẮC
def trung_trac():
    """Phỏng theo hiện vật Đông Sơn: tấm che ngực đồng vuông, thắt lưng đồng, váy hoa văn răng cưa và vòng tròn, băng đầu cắm lông chim, gươm ngắn."""
    da, ao = '#dc9d70', '#7c2a1e'
    B = Part('BODY', (0, 36, 0))
    B.add(FIX, union(revolve([(0, 33.5), (9.6, 33.5), (9.2, 37), (7.8, 43), (8.8, 50), (9.8, 55), (8.4, 59.4), (4.6, 61.6), (0, 61.6)], sz=.8), ell((-3.8, 52.4, 4.2), (4.4, 4.0, 3.8)), ell((3.8, 52.4, 4.2), (4.4, 4.0, 3.8)), k=2.6), ao, 900, 80, .8)
    # hộ tâm phiến: phiến đồng vuông khắc vòng tròn đồng tâm
    f = lambda u, v: np.stack([u * 5.6, 56.4 - 11.8 * v, 9.7 - .045 * (u * 5.6) ** 2 - 1.4 * (v - .45) ** 2 * 4 * .5], 1)
    B.vai(KL, f, 9, 7, DONG, .55, .3)
    for r, m in ((3.6, '#f1cf86'), (2.2, '#f1cf86')):
        vong(B, KL, (0, 50.4, 10.2), r, .36, m, rot('x', 88), n=22, m=6)
    B.add(KL, ell((0, 50.4, 10.4), (1.1, 1.1, .8)), '#f6da98', 60, 20, 0)
    for x in (-4.4, 4.4):
        for y in (55.0, 46.0):
            B.add(KL, ell((x, y, 9.2), (.7, .7, .6)), '#f1cf86', 30, 14, 0)
    dai_lung(B, y=36.6, r=10.2, mau=lambda V, N: mix(DONG, '#f0cf86', .5 + .5 * np.sin(np.arctan2(V[:, 0], V[:, 2]) * 18)), mat=KL, khoa=None, cao=2.3)
    for g in (-24, 24):     # khoá đai có chuông nhỏ
        a = np.radians(g)
        B.add(KL, ell((10.8 * np.sin(a), 32.8, 8.9 * np.cos(a) + .3), (1.1, 1.4, 1.1)), VANG, 60, 20, .1)
    khan_vai(B, nut=False)
    vong(B, KL, (0, 62.2, .6), 5.6, .7, VANG, n=22, m=6)
    F, K = (nua_vay(n, dz, 35.6, 25, 10.2, 14.4, 'MAT_FIX_DS', '#d98a4a', uv=True, nep=.02) for n, dz in (('SKIRT_F', 1), ('SKIRT_B', -1)))
    vien_vay(F, KL, DONG, .94, 1.0)
    vien_vay(K, KL, DONG, .94, 1.0)
    def te(u, v):       # dải thắt lưng buông trước
        x = u * (2.6 + .8 * v)
        return np.stack([x, 35.4 - 20 * v - 2 * v * (1 - u * u), 10.2 + 4.4 * v ** 1.1 + .3 * np.sin(u * 5) * v], 1)
    tam(F, 'MAT_CHU_DS', te, 7, 7, NC, (.28, 1), .32)
    legs = []
    for s in (-1, 1):
        q = Part('LEG_L' if s > 0 else 'LEG_R', (s * 4.5, 35, 0))
        q.add('MAT_FIX_DA', union(cone((s * 4.4, 34.5, 0), (s * 5.0, 18, .3), 4.6, 3.6), cone((s * 5.0, 18, .3), (s * 5.1, 5, 0), 3.6, 2.7), foot(s * 5.1, .92), k=2.4), da, 480, 64, .9)
        for y in (6.6, 8.6):
            vong(q, KL, (s * 5.1, y, 0), 3.05, .62, DONG, n=16, m=6)
        q.add(FIX, moved(box((0, 0, 0), (3.6, .8, 6.6), .7), (s * 5.1, .9, 2.4)), '#6b4a2a', 60, 30, .2)
        legs.append(q)
    H = Part('HEAD', (0, 62.5, 0))
    sk = dau(H, da=da, nu=True, may=.5, xech=.34, moi='#b8423c', cuoi=.6, r=(15, 15.2, 14.0))
    toc(H, sk, thap=66, them=(ell((0, 69, -12.6), (9.5, 9, 4.8)),))
    H.add('MAT_FIX_TOC', union(ell((0, 93.2, -3.4), (6.4, 5.2, 6.0)), ell((0, 97.4, -4.0), (3.8, 3.0, 3.6)), k=2), '#17100d', 260, 56, .4)     # búi tóc cao
    vong(H, KL, (0, 90.4, -3.0), 5.4, .9, DONG, n=24, m=6)
    for s in (-1, 1):   # khuyên tai vành khăn to
        vong(H, KL, (s * 16.2, 67.8, -.2), 2.3, .62, VANG, rot('z', 90), n=20, m=6)
    tien(H, KL, [(15.4, -2.1), (16.4, -1.8), (16.7, 0), (16.4, 1.8), (15.4, 2.1)], lambda V, N: mix(DONG, '#f4d48c', .5 + .5 * np.sin(np.arctan2(V[:, 0], V[:, 2]) * 22)), (0, 84.0, -.5), rot('x', -8), 44, 1, .96, .3)
    tien(H, KL, [(3.4, -.6), (3.5, .5), (2.4, .9), (2.2, .5), (1.0, .7), (0, 1.3)], '#f4d48c', (0, 86.2, 15.6), rot('x', 80), 22)
    for i in range(5):  # lông chim như người trên mặt trống Ngọc Lũ
        u = (i - 2) / 2
        la(H, FIX if i % 2 == 0 else CHU, (u * 7, 86.6 - 1.2 * u * u, 13.0 - 3 * abs(u)), rot('z', -26 * u) @ rot('x', -14), 21 - 3.5 * abs(u), 2.9, (lambda V, N: mix('#fffaf0', '#c99a4a', (V[:, 1] - 96) / 9)) if i % 2 == 0 else NC, cong=5.5)
    R = tay_gap(-1, FIX, ao, da, (-15.6, 47.6, .6), (-14.6, 45.8, 9.0), (-14.2, 46.6, 12.4), bao=(KL, DONG))
    P = Part('PROP', (-14.2, 46.6, 12.4))
    kiem(P, (-14.2, 46.8, 12.6), (-.20, 1, .28), 26, luoi='#d9b06a', chuoi=DONG, w=1.9, chan='#e0b566', thang=True)
    R.kids.append(P)
    L = tay_xuoi(1, FIX, ao, da, bao=(KL, DONG))
    return [B, F, K, *legs, H, R, P, L, ao_choang('MAT_CHU_AO', vien=DONG)]


# ============================================================================ BÀ TRIỆU
def ba_trieu():
    """Theo truyền thuyết: giáp vàng, khăn vàng, guốc ngà, gươm giơ cao; đầu voi trên khoá đai nhắc tới voi trận."""
    da, vang, lua = '#eeb48c', '#f0c24a', '#e9b23a'
    B = Part('BODY', (0, 36, 0))
    B.add('MAT_FIX_GIAPLA', union(revolve([(0, 33.5), (9.9, 33.5), (9.4, 37.5), (7.9, 43), (9.0, 50), (10.0, 55), (8.6, 59.4), (4.8, 61.6), (0, 61.6)], sz=.8), ell((-3.9, 52.4, 4.4), (4.5, 4.1, 3.9)), ell((3.9, 52.4, 4.4), (4.5, 4.1, 3.9)), k=2.6), vang, 1300, 86, .8, uv=quanh(h=17., lap=4))
    co_ao(B, '#b3261f', r=5.2, day=1.3)
    dai_lung(B, r=10.0, mau='#8e1f1a', khoa=None)
    # khoá đai đầu voi: trán, tai, vòi, ngà
    B.add(KL, union(ell((0, 37.4, 9.2), (3.0, 2.9, 1.7)), tube([(0, 36.6, 10.4), (0, 33.6, 11.6), (.4, 31.0, 11.2), (1.7, 30.4, 11.6)], [1.3, 1.0, .75, .5]), ell((-3.7, 37.4, 8.8), (1.9, 2.5, .8)), ell((3.7, 37.4, 8.8), (1.9, 2.5, .8)), k=.8), '#ffdd8a', 460, 60, .4)
    for s in (-1, 1):
        B.add(FIX, tube([(s * 1.5, 35.8, 10.5), (s * 2.0, 34.0, 12.0), (s * 1.7, 34.0, 13.4)], [.5, .42, .12]), '#fffaf0', 60, 26, 0)
        B.add('MAT_FIX_BONG', ell((s * 1.4, 38.0, 10.7), .4), '#1a0f0b', 24, 12, 0)
    khan_vai(B)
    F, K = (nua_vay(n, dz, 35.6, 25, 10.2, 14.6, 'MAT_FIX_CUC', '#b3261f', uv=True) for n, dz in (('SKIRT_F', 1), ('SKIRT_B', -1)))
    vien_vay(F, KL, VANG, .91, .98)
    vien_vay(K, KL, VANG, .91, .98)
    giap_dui(F, 'MAT_FIX_GIAPLA', vang, L=14, r0=11.0, r1=13.2, lap=(1.2, 1))
    giap_dui(K, 'MAT_FIX_GIAPLA', vang, L=14, r0=11.0, r1=13.2, lap=(1.2, 1), dz=-1)
    legs = []
    for s in (-1, 1):
        q = Part('LEG_L' if s > 0 else 'LEG_R', (s * 4.5, 35, 0))
        q.add(FIX, union(cone((s * 4.4, 34.5, 0), (s * 5.0, 18, .3), 4.8, 4.2), cone((s * 5.0, 18, .3), (s * 5.1, 9, 0), 4.2, 3.4), k=2.4), '#fbeecb', 320, 56, .9)
        q.add('MAT_FIX_DA', union(cone((s * 5.1, 9, 0), (s * 5.1, 6, 0), 2.6, 2.4), moved(foot(0, .86), (s * 5.1, 2.2, 0)), k=2), da, 240, 46, .6)
        q.add(FIX, union(box((s * 5.1, 1.6, 6.2), (3.2, 1.6, 1.8), .6), box((s * 5.1, 1.6, -1.4), (3.0, 1.6, 1.8), .6), box((s * 5.1, 2.7, 2.6), (3.5, .7, 6.4), .6), k=.4), '#fff6e2', 260, 60, .2)      # guốc ngà
        q.add(KL, tube([(s * 5.1 - 3.2, 3.2, 4.4), (s * 5.1, 6.2, 4.8), (s * 5.1 + 3.2, 3.2, 4.4)], .75), VANG, 90, 30, .1)
        legs.append(q)
    H = Part('HEAD', (0, 62.5, 0))
    sk = dau(H, da=da, nu=True, may=.52, xech=.62, moi='#c2403c', cuoi=.7, r=(15, 15.2, 14.0))
    toc(H, sk, thap=63, them=(ell((0, 67, -12.4), (10.5, 11, 5.0)),))
    H.add('MAT_FIX_TOC', union(ell((0, 94.0, -4.4), (5.6, 5.0, 5.4)), ell((0, 91, -3), (6.4, 3.4, 6.2)), k=2), '#17100d', 260, 56, .4)
    H.add(KL, tube([(-9.5, 96.8, -4.6), (0, 94.6, -4.4), (9.5, 92.6, -4.2)], [.55, .5, .35]), VANG, 90, 40, 0)     # trâm vàng
    H.add(KL, ell((-9.8, 97.0, -4.6), 1.3), '#ffdd8a', 60, 20, 0)
    # khăn vàng chít ngang trán, thắt sau gáy, hai dải bay
    tien(H, FIX, [(15.2, -2.6), (16.3, -2.4), (16.8, -.2), (16.3, 2.3), (15.0, 2.6)], lambda V, N: mix(lua, '#ffe08a', .5 + .5 * np.sin(V[:, 1] * 2.4 + 2 * np.sin(np.arctan2(V[:, 0], V[:, 2]) * 3))), (0, 84.0, -.5), rot('x', -10), 40, 1, .96, .4)
    tien(H, KL, [(2.7, -.6), (2.8, .5), (1.7, 1.1), (0, 1.6)], '#ffdd8a', (0, 86.4, 15.7), rot('x', 78), 18)
    H.add('MAT_FIX_BONG', ell((0, 86.6, 17.2), (1.1, 1.2, .8)), '#c4201c', 40, 16, 0)
    for s in (-1, 1):
        H.vai(CHU, lambda u, v, s=s: np.stack([s * (2 + 7 * v) + u * (1.6 + 1.5 * v) * .8, 82 - 25 * v + 2.4 * np.sin(v * 5), -16.8 - 5.5 * v + 1.4 * np.sin(v * 6 + s) - u * s * .8], 1), 5, 10, NC, .26, .3)
        vong(H, KL, (s * 16.0, 68.0, -.2), 1.7, .5, VANG, rot('z', 90), n=16, m=6)
    H.add(FIX, ell((0, 81.8, -16.6), (3.2, 2.4, 1.8)), lua, 90, 24, .2)
    R = Part('ARM_R', (-9.4, 57, 0))      # tay phải giơ gươm
    R.add('MAT_FIX_CUC', union(cone((-9.3, 57, 0), (-17.4, 52.4, 1.6), 3.9, 3.6), cone((-17.4, 52.4, 1.6), (-20.2, 62.2, 4.8), 3.6, 3.2), k=2), '#b3261f', 420, 60, .7, uv=quanh((-15, 0, 2), 24.))
    R.add('MAT_FIX_DA', union(cone((-20.2, 62.2, 4.8), (-20.8, 66.0, 6.2), 2.2, 2.1), hand((-20.9, 67.4, 6.6), 2.8, -1), k=1.4), da, 260, 40, .4)
    a, b = A([-18.6, 56.6, 3.0]), A([-20.4, 63.0, 5.0])
    tien(R, KL, [(4.1, 0), (4.2, .6), (3.6, 6.4), (3.7, 7.2)], vang, a, huong(b - a), 18)
    P = Part('PROP', (-20.9, 67.4, 6.6))
    kiem(P, (-20.9, 67.6, 6.6), (-.10, 1, -.16), 33, chuoi='#8e1f1a')
    R.kids.append(P)
    L = tay_gap(1, 'MAT_FIX_CUC', '#b3261f', da, (16.4, 48.6, -1.6), (14.0, 42.4, 4.4), (12.4, 40.8, 6.6), bao=(KL, vang), uv=quanh((13, 0, 2), 24.))
    for q, s in ((R, -1), (L, 1)):
        cau_vai(q, s, 'MAT_FIX_GIAPLA', vang, r=5.0)
    return [B, F, K, *legs, H, R, P, L, ao_choang('MAT_CHU_CUC', uv=True, L=46)]


# ============================================================================ NGÔ QUYỀN
def ngo_quyen():
    """Giáp phiến, búi tóc chít khăn, tay phải chống cọc gỗ bịt sắt (cọc Bạch Đằng)."""
    da, ao, giap = '#d2946a', '#2f4a3c', '#8a6a48'
    B = Part('BODY', (0, 36, 0))
    than_giap(B, 'MAT_FIX_GIAPLA', giap, vien=DONG, lap=4, h=17.)
    dai_lung(B, mau='#3d2415', khoa=DONG)
    khan_vai(B)
    F, K = (nua_vay(n, dz, 35.5, 21, 10.4, 13.8, FIX, ao) for n, dz in (('SKIRT_F', 1), ('SKIRT_B', -1)))
    vien_vay(F, FIX, '#c9a05a', .9, .98)
    vien_vay(K, FIX, '#c9a05a', .9, .98)
    giap_dui(F, 'MAT_FIX_GIAPLA', giap, L=15, vien=DONG, lap=(1.3, 1), cap=((-.95, -.42), (-.34, .34), (.42, .95)))
    giap_dui(K, 'MAT_FIX_GIAPLA', giap, L=15, vien=DONG, lap=(1.3, 1), cap=((-.95, -.34), (-.3, .3), (.34, .95)), dz=-1)
    H = Part('HEAD', (0, 62.5, 0))
    sk = dau(H, da=da, may=.86, xech=.62, cuoi=.5, gia=.25)
    rau(H, sk.fz, dai=6.5, rong=8.0, mau='#17100d', mau2='#3a2c26', ria=.8, nhon=.8)
    toc(H, sk, thap=66)
    H.add('MAT_FIX_TOC', union(ell((0, 93.0, -2.4), (5.6, 4.0, 5.6)), ell((0, 97.6, -2.8), (4.6, 4.4, 4.6)), k=1.4), '#17100d', 260, 56, .4)
    tien(H, KL, [(4.8, -1.2), (5.2, 0), (4.8, 1.2)], DONG, (0, 94.6, -2.6), None, 20)
    H.add(KL, tube([(-8.0, 97.4, -2.8), (8.0, 97.4, -2.8)], [.5, .4]), '#e0b566', 60, 30, 0)
    tien(H, CHU, [(15.0, -2.7), (16.3, -2.4), (16.9, 0), (16.3, 2.4), (15.0, 2.7)], lambda V, N: hx(NC) * (.88 + .12 * np.sin(V[:, 1] * 2.6 + 2 * np.sin(np.arctan2(V[:, 0], V[:, 2]) * 3)))[:, None], (0, 84.2, -.5), rot('x', -9), 40, 1, .96, .4)
    H.add(CHU, ell((0, 81.8, -16.8), (3.2, 2.5, 1.9)), NC, 90, 24, .2)
    for s in (-1, 1):
        H.vai(CHU, lambda u, v, s=s: np.stack([s * (2 + 4 * v) + u * (1.6 + 1.2 * v), 81.4 - 16 * v, -17.4 - 3.6 * v + 1.0 * np.sin(v * 5 + s)], 1), 5, 8, NC, .26, .3)
    R = tay_gap(-1, FIX, ao, da, (-16.2, 47.8, 0), (-17.0, 47.6, 8.4), (-17.2, 49.0, 11.6), bao=(FIX, '#5a3a22'))
    P = Part('PROP', (-17.2, 49.0, 11.6))
    x, z = -18.4, 13.2
    go = lambda V, N: mix('#3a2618', '#7d5836', .5 + .5 * np.sin(np.arctan2(V[:, 0] - x, V[:, 2] - z) * 5 + 1.2 * np.sin(V[:, 1] * .22)))
    tien(P, FIX, [(0, 9), (1.7, 9), (2.6, 13), (3.0, 24), (2.5, 34), (3.0, 46), (2.6, 56), (2.9, 66), (2.6, 74)], go, (x, 0, z), None, 14, song=lambda a, y: 1 + .10 * np.cos(3 * a + y * .16) + .04 * np.cos(5 * a - y * .3))
    tien(P, 'MAT_FIX_THEP', [(3.0, 72.4), (3.7, 72.6), (3.5, 78), (0, 99)], lambda V, N: mix('#6b7378', '#dfe5ea', (V[:, 1] - 74) / 20), (x, 0, z), rot('y', 45), 4, nhan=20)
    vong(P, 'MAT_FIX_THEP', (x, 72.2, z), 3.1, .6, '#7a8288', n=14, m=6)
    P.add(FIX, tube([(x - 2.9, 57.4, z), (x, 57.0, z + 3.0), (x + 2.9, 57.4, z)], .6), '#c9b48a', 60, 30, 0)
    vong(P, FIX, (x, 57.2, z), 2.85, .65, '#c9b48a', n=16, m=6, sy=2)
    R.kids.append(P)
    L = tay_gap(1, FIX, ao, da, (15.8, 48.0, -2.0), (14.6, 42.0, 4.6), (13.4, 40.4, 7.4), bao=(FIX, '#5a3a22'))
    for q, s in ((R, -1), (L, 1)):
        cau_vai(q, s, 'MAT_FIX_GIAPLA', giap, vien=DONG)
    kiem(L, (13.4, 40.6, 7.6), (.42, -1, -.62), 30, vo='#3d2415', chan=DONG)
    return [B, F, K, *[chan_ung(s, '#3a2f26', '#2c221b', mui=None) for s in (-1, 1)], H, R, P, L, ao_choang('MAT_CHU_AO', vien=DONG)]


# ============================================================================ LÝ THƯỜNG KIỆT
def ly_thuong_kiet():
    """Mũ trụ chỏm tròn che kín tai, giáp vảy dài quá gối (gợi từ tượng Kim Cương thời Lý), mặt nhẵn không râu; tay trái mở cuộn thơ."""
    da, ao, giap = '#ebb48e', '#24477a', '#c99a4e'
    B = Part('BODY', (0, 36, 0))
    than_giap(B, 'MAT_FIX_GIAPVAY', giap, lap=5)
    dai_lung(B, mau='#7a1f1a')
    khan_vai(B)
    F, K = (nua_vay(n, dz, 35.5, 24, 10.4, 14.2, 'MAT_FIX_CUC', ao, uv=True) for n, dz in (('SKIRT_F', 1), ('SKIRT_B', -1)))
    vien_vay(F, KL, VANG, .9, .97)
    vien_vay(K, KL, VANG, .9, .97)
    giap_dui(F, 'MAT_FIX_GIAPVAY', giap, L=17)
    def te(u, v):
        return np.stack([u * (3.0 + .8 * v), 34.6 - 15 * v - 3.4 * v * (1 - np.abs(u)), 12.0 + 2.8 * v - .04 * (u * 3) ** 2], 1)
    F.vai(FIX, te, 7, 6, '#7a1f1a', .4, .4)
    H = Part('HEAD', (0, 62.5, 0))
    sk = dau(H, da=da, may=.62, xech=.46, cuoi=.62, gia=.3)
    mu_tru(H, giap, cao=14.8, gan=4, sau=.09)
    che_co(H, 'MAT_FIX_GIAPLA', '#d8a552', goc=137, dai=20, loe=1.6, lap=(6, 1.3), r=16.5)
    H.add(KL, union(ell((0, 86.0, 16.2), (3.4, 3.4, 1.4)), *[ell((s * 4.6, 84.8, 15.6), (2.8, 2.0, 1.1)) for s in (-1, 1)], *[tube([(s * 2, 88, 15.8), (s * 4.2, 91.0, 14.8), (s * 3.2, 94.0, 13.6)], [1.0, .9, .3]) for s in (-1, 1)], k=1.), '#ffd98a', 380, 64, .2)
    H.add('MAT_FIX_BONG', ell((0, 86.0, 17.5), (1.5, 1.5, .8)), '#2f8f6a', 50, 18, 0)
    # chùm lông mũ dựng, uốn ra sau
    tien(H, KL, [(2.8, 96.4), (1.9, 98.2), (1.3, 101)], VANG, (0, 0, -.5), None, 14)
    for g, x_, d in ((0, 2, 19), (-22, -8, 17), (22, -8, 17), (-46, -16, 14), (46, -16, 14), (0, -34, 18), (-26, -40, 14), (26, -40, 14)):
        la(H, CHU, (0, 100, -.5), rot('z', g) @ rot('x', x_), d, 3.4, lambda V, N: hx(NC) * (.86 + .14 * np.sin(V[:, 1] * 2.2))[:, None], cong=11, nu=3, nv=7)
    R = tay_gap(-1, 'MAT_FIX_CUC', ao, da, (-15.8, 48.0, -2.0), (-14.6, 42.0, 4.6), (-13.4, 40.4, 7.4), bao=(KL, giap), uv=quanh((-13, 0, 2), 24.))
    kiem(R, (-13.4, 40.6, 7.6), (-.42, -1, -.62), 30, vo='#1c2f52')
    L = tay_gap(1, 'MAT_FIX_CUC', ao, da, (16.2, 49.4, 1.0), (16.6, 53.6, 9.2), (16.4, 56.2, 12.0), bao=(KL, giap), uv=quanh((14, 0, 4), 24.))
    for q, s in ((R, -1), (L, 1)):
        cau_vai(q, s, 'MAT_FIX_GIAPVAY', giap, r=5.8)
        R_ = rot('y', s * 62) @ rot('x', 62)       # mặt tròn chạm nổi trên vai
        tien(q, KL, [(3.1, -.5), (3.2, .4), (2.4, .9), (2.0, .5), (0, 1.5)], '#ffd98a', (s * 13.6, 59.6, 2.2), R_, 16)
    P = Part('PROP', (16.4, 56.2, 12.0))    # cuộn thơ mở, mặt chữ quay ra trước
    x, y, z = 17.2, 58.6, 15.4
    P.vai(FIX, lambda u, v: np.stack([x + 5.6 * u, y - 20 * v, z + 1.0 * np.sin(v * 3.1) + .2], 1), 3, 9, '#f3e6c4', .16, .2)
    vv = np.repeat(np.linspace(.04, .96, 9), 2)
    uu = np.tile([-1., 1.], 9)
    k = np.arange(8) * 2
    P.raw('MAT_FIX_THO', np.stack([x + 5.1 * uu, y - 20 * vv, z + 1.0 * np.sin(vv * 3.1) + .48], 1), np.tile([0, 0, 1.], (18, 1)), np.concatenate([np.stack([k, k + 2, k + 3], 1), np.stack([k, k + 3, k + 1], 1)]), '#ffffff', .1, np.stack([(uu + 1) / 2, (vv - .04) / .92], 1))
    for q in (0, -20):
        Rx = huong((1, 0, 0))
        tien(P, FIX, [(0, -8), (.9, -7.8), (1.1, -6.2), (1.1, 6.2), (.9, 7.8), (0, 8)], '#6b2f1e', (x, y + q, z), Rx, 12)
    L.kids.append(P)
    return [B, F, K, *[chan_ung(s, '#24304a', '#241d1b', coung=17) for s in (-1, 1)], H, R, L, P, ao_choang('MAT_CHU_CUC', uv=True)]


# ============================================================================ LÊ LỢI
def le_loi():
    """Vua Lê Thái Tổ: mũ xung thiên, hoàng bào thêu rồng, gươm Thuận Thiên, rùa vàng trên tay (truyền thuyết Hồ Gươm)."""
    da, bao = '#e2a680', '#f0b92e'
    B = Part('BODY', (0, 36, 0))
    than = revolve([(0, 33.5), (10.6, 33.5), (10.2, 38), (9.6, 43), (10.0, 50), (10.6, 55), (9.0, 59.6), (5.4, 61.6), (0, 61.6)], sz=.86)
    B.add('MAT_FIX_MAY', than, bao, 900, 80, .8, uv=quanh(h=26., lap=2))
    co_ao(B, '#fff6e2', y=62.0, r=5.2, day=1.2)
    dia(B, 'MAT_FIX_RONG', (0, 45.8, 9.4), rot('x', 2), 6.6)
    dai_lung(B, y=36.8, r=11.0, mau='#8e1f1a', khoa=VANG)
    # vân kiên màu người chơi, viền vàng
    ck = lambda a, y: 1 + .05 * np.cos(4 * a) * np.clip((58 - y) / 4, 0, 1)
    tien(B, 'MAT_CHU_MAY', [(14.0, 51.6), (14.6, 52.6), (13.9, 57.4), (11.6, 60.9), (8.4, 62.4), (5.6, 63.0)], NC, (0, 0, .2), None, 40, 1.10, .90, .4, uv=(3, 26), song=ck)
    tien(B, KL, [(13.8, 51.0), (15.1, 51.3), (15.1, 52.6), (14.2, 53.0)], VANG, (0, 0, .2), None, 40, 1.10, .90, .3, song=lambda a, y: 1 + .05 * np.cos(4 * a))
    vong(B, KL, (0, 62.8, .2), 6.0, .55, VANG, n=24, m=6)
    F, K = (nua_vay(n, dz, 35.6, 29, 10.8, 15.8, 'MAT_FIX_MAY', bao, uv=True) for n, dz in (('SKIRT_F', 1), ('SKIRT_B', -1)))
    for q in (F, K):      # thuỷ ba ở gấu áo: ba dải màu
        vien_vay(q, FIX, '#2f6fa8', .84, .90)
        vien_vay(q, FIX, '#c4392c', .90, .95)
        vien_vay(q, KL, VANG, .95, 1.0)
    te = lambda u, v: np.stack([u * (3.6 + 1.2 * v), 35.0 - 22 * v, 11.4 + 5.0 * v ** 1.15 - .03 * (u * 4) ** 2], 1)
    tam(F, 'MAT_CHU_MAY', te, 7, 7, NC, (.5, 1.3), .4)
    F.vai(KL, lambda u, v: te(u, .93 + .07 * v), 7, 2, VANG, .6, 0)
    H = Part('HEAD', (0, 62.5, 0))
    sk = dau(H, da=da, may=.78, xech=.34, cuoi=.8, gia=.35)
    rau(H, sk.fz, dai=11, rong=5.6, mau='#17100d', mau2='#3a2c26', ria=1.0)
    toc(H, sk, thap=66, dinh=84.5)
    # mũ xung thiên: thân đen, bậc sau cao, hai cánh chĩa lên
    den = '#1d1a1c'
    tien(H, FIX, [(16.0, 81.0), (16.5, 82.0), (16.3, 87.0), (14.6, 91.4), (9.6, 94.0), (0, 94.8)], den, (0, 0, -.6), None, 40, 1, .97, .4)
    H.add(FIX, union(ell((0, 97.0, -5.6), (11.4, 12.4, 7.0)), ell((0, 90.0, -4.4), (12.4, 5, 9)), k=3), den, 480, 70, .4)
    vong(H, KL, (0, 82.0, -.6), 16.5, 1.1, VANG, None, .97, 1.3, 40, .2, 8)
    vong(H, KL, (0, 94.4, -5.4), 12.0, .6, VANG, rot('x', -6), .74, 1.2, 32, .2, 6)
    vong(H, KL, (0, 100.8, -5.9), 11.4, .5, VANG, rot('x', -6), .66, 1.1, 32, .2, 6)
    for s in (-1, 1):       # hai cánh mũ áp sau bậc sau, ngọn chĩa lên trời và chụm vào nhau
        def canh(u, v, s=s):
            w = 2.9 * np.sin(np.pi * np.clip(.16 + .76 * v, 0, 1)) ** .55
            return np.stack([s * (9.6 + 3.4 * np.sin(v * 2.4)) + u * w * .9, 93.5 + 20 * v, -11.6 - 1.4 * np.sin(v * 3.1) - .05 * (u * w) ** 2], 1)
        H.vai(FIX, canh, 5, 9, lambda V, N: mix('#4a4146', '#1b171b', .5 + .5 * np.sin(V[:, 1] * 1.8)), .34, .2)
        q = np.linspace(.02, .98, 6)
        H.add(KL, tube(canh(0 * q, q) + [0, 0, .5], [.6, .55, .5, .45, .4, .25]), VANG, 90, 44, 0)
        H.add(KL, tube(canh(0 * q, q) + [0, 0, -.5], [.6, .55, .5, .45, .4, .25]), VANG, 90, 44, 0)
        # mây cuộn chầu mặt trời
        t = np.linspace(0, 5.2, 9)
        for x0, r0 in ((6.6, 2.5), (11.6, 1.9)):
            H.add(KL, tube([(s * (x0 + (r0 - .28 * a) * np.cos(a + 3.4)), 87.6 + (r0 - .28 * a) * np.sin(a + 3.4), 15.9 * np.cos(x0 / 16.4) - .1) for a in t], np.linspace(.8, .5, 9)), '#ffd98a', 170, 44, .1)
    H.add(KL, ell((0, 88.0, 15.6), (2.6, 2.6, 1.3)), '#ffd98a', 90, 26, .1)
    H.add('MAT_FIX_BONG', ell((0, 88.0, 16.8), (1.7, 1.7, .9)), '#d8281e', 60, 20, 0)
    uv = quanh((-13, 0, 4), 26.)
    R = tay_gap(-1, 'MAT_FIX_MAY', bao, da, (-15.6, 47.8, 1.0), (-15.6, 47.0, 9.4), (-15.6, 48.4, 12.8), tay_r=(3.4, 4.0, 4.6), uv=uv)
    vong(R, FIX, (-15.6, 47.1, 9.9), 4.2, .8, '#c4392c', huong((0, .1, 1), (0, 1, 0)), n=20, m=6)
    P = Part('PROP', (-15.6, 48.4, 12.8))
    kiem(P, (-15.6, 48.6, 13.0), (-.16, 1, .10), 37, luoi='#e6edf2', chuoi='#2f6b4a', w=1.7)
    R.kids.append(P)
    L = tay_gap(1, 'MAT_FIX_MAY', bao, da, (15.2, 47.4, 1.2), (11.4, 46.6, 10.0), (9.8, 47.4, 13.4), tay_r=(3.4, 4.0, 4.6), uv=quanh((13, 0, 4), 26.))
    vong(L, FIX, (11.2, 46.7, 10.4), 4.2, .8, '#c4392c', huong((-.4, .1, 1), (0, 1, 0)), n=20, m=6)
    c = A([8.8, 51.6, 14.6])        # rùa vàng
    tien(L, KL, [(3.9, -.4), (4.3, 0), (3.8, 1.2), (2.4, 2.5), (0, 3.0)], lambda V, N: mix('#d99a2c', '#ffe08a', .5 + .5 * np.sin(np.arctan2(V[:, 0] - c[0], V[:, 2] - c[2]) * 6) * np.cos((V[:, 1] - c[1]) * 2.2)), c, None, 24, .9, 1.12)
    L.add(KL, union(tube([c + [0, .2, 4.0], c + [0, 1.6, 5.8]], [1.0, 1.2]), *[ell(c + A([sx * 3.2, -.4, sz]), (1.3, .7, 1.4)) for sx in (-1, 1) for sz in (-2.8, 2.8)], ell(c + A([0, -.2, 0]), (3.6, .6, 4.0)), k=.5), '#e9b23a', 320, 56, .2)
    legs = [chan_ung(s, '#d99a22', '#1d1a1c', mui=VANG, coung=12) for s in (-1, 1)]
    return [B, F, K, *legs, H, R, P, L]


# ============================================================================ NGUYỄN TRÃI
def nguyen_trai():
    """Theo tranh chân dung còn lại: mũ cánh chuồn đen, áo bào hoa văn mây, râu tóc bạc, da hồng; tay cầm bút lông và cuộn cáo."""
    da = '#efb596'
    B = Part('BODY', (0, 36, 0))
    than = revolve([(0, 33.5), (10.8, 33.5), (10.4, 38), (9.8, 43), (10.0, 50), (10.4, 55), (9.0, 59.6), (5.4, 61.6), (0, 61.6)], sz=.86)
    B.add('MAT_CHU_MAY', than, NC, 900, 80, .8, uv=quanh(h=24., lap=2))
    co_ao(B, '#fffdf6', y=62.0, r=5.2, day=1.2)
    vong(B, FIX, (0, 60.6, .4), 6.6, 1.0, '#3a3236', n=24, m=6)
    B.vai(FIX, lambda u, v: np.stack([4.6 - 9.6 * v + u * 1.0, 60.8 - 16 * v, 7.4 + 3.0 * np.sin(np.clip(v, 0, 1) * 2.2) ** .8], 1), 4, 8, '#3a3236', .4, .2)     # vạt áo giao lĩnh
    # đai cứng mặt ngọc
    tien(B, FIX, [(10.9, -1.5), (11.9, -1.5), (12.1, 0), (11.9, 1.5), (10.9, 1.5)], '#7a1f1a', (0, 37.4, .6), rot('x', 6), 36, 1, .86, .3)
    for g in (-64, -40, -18, 0, 18, 40, 64):
        a = np.radians(g)
        B.add('MAT_FIX_BONG', moved(box((0, 0, 0), (1.7 if g else 2.1, 1.35, .5), .45), (12.1 * np.sin(a), 37.4 - 1.1 * np.cos(a) - .1, 10.4 * np.cos(a) + .7), rot('y', g)), '#e8f3e4', 44, 22, 0)
    F, K = (nua_vay(n, dz, 35.6, 29, 10.8, 16.0, 'MAT_CHU_MAY', NC, uv=True) for n, dz in (('SKIRT_F', 1), ('SKIRT_B', -1)))
    for q in (F, K):
        vien_vay(q, FIX, '#3a3236', .93, 1.0)
    H = Part('HEAD', (0, 62.5, 0))
    sk = dau(H, da=da, may=.80, xech=-.25, gia=.9, cuoi=.95, long_may='#f1ece4', ma='#ea8874', mat_c='#3a2418')
    rau(H, sk.fz, dai=17, rong=6.8, mau='#cfc8be', mau2='#ffffff', ria=1.3)
    toc(H, sk, mau='#d9d2c8', thap=66, dinh=84.5)
    den = '#201c1f'
    tien(H, FIX, [(15.9, 80.6), (16.5, 81.4), (16.4, 86.6), (14.8, 91.0), (9.8, 93.6), (0, 94.4)], den, (0, 0, -.6), None, 40, 1, .97, .4)
    H.add(FIX, union(box((0, 95.6, -6.2), (10.0, 8.0, 5.0), 3.6), ell((0, 90, -5), (12, 5, 9)), k=3), den, 420, 66, .4)
    vong(H, FIX, (0, 81.4, -.6), 16.4, 1.0, '#3a3236', None, .97, 1.4, 40, .2, 6)
    H.add(KL, moved(union(ell((0, 0, 0), (2.6, 2.6, .9)), *[ell((s * 3.4, -.2, -.2), (1.8, 1.3, .7)) for s in (-1, 1)], k=.7), (0, 87.4, 15.8), rot('x', -10)), '#ffd98a', 200, 46, .1)
    for s in (-1, 1):       # cánh chuồn ngang
        def canh(u, v, s=s):
            w = 3.1 * np.sin(np.pi * np.clip(.16 + .74 * v, 0, 1)) ** .6
            return np.stack([s * (9.5 + 19 * v), 90.4 + u * w * s + .9 * np.sin(v * 3.1), -11.0 - 2.0 * v ** 2], 1)
        H.vai(FIX, canh, 5, 9, lambda V, N: mix('#453c42', '#18141a', .5 + .5 * np.sin(V[:, 0] * 2.2)), .3, .2)
        H.add(KL, tube([(s * 9, 90.4, -10.8), (s * 18, 91.4, -11.4), (s * 28.4, 90.4, -13.0)], [.55, .4, .3]), VANG, 90, 44, 0)
    arms = []
    for s in (1, -1):       # tay áo thụng
        q = Part('ARM_L' if s > 0 else 'ARM_R', (s * 9.4, 57, 0))
        kh, co, t = A([s * 15.0, 47.6, 1.0]), A([s * 12.8, 47.4, 9.4]), A([s * 11.4, 49.0, 13.2])
        ngoai = union(cone((s * 9.3, 57, 0), kh, 4.0, 4.8), cone(kh, co, 4.8, 5.4), cone(kh + [0, -3.0, 1.0], co + [0, -6.0, -.6], 3.2, 3.4), k=3)
        n = (co - kh) / np.linalg.norm(co - kh)
        Rn = huong(n, (0, 1, 0))
        q.add('MAT_CHU_MAY', cut(ngoai, moved(box((0, 4.0, 0), (16, 4.0, 16)), co + n * .8, Rn), k=.4), NC, 700, 76, .7, uv=quanh((s * 13, 0, 4), 24.))
        q.add(FIX, moved(union(cone((0, 0, 0), (0, .2, 0), 4.3, 4.3), k=0), co + n * -3.0), '#fffdf6', 90, 30, .7)
        q.add('MAT_FIX_DA', union(cone(co - n * 2, t, 2.4, 2.2), hand(t, 2.8, s), k=1.4), da, 260, 40, .5)
        arms.append(q)
    L, R = arms
    P = Part('PROP', (-11.4, 49.0, 13.2))       # bút lông
    c, d = A([-11.0, 50.4, 15.0]), A([.34, 1, .12])
    Rb = huong(d)
    tien(P, FIX, [(.55, -5), (.7, -4.6), (.7, 11), (.9, 11.4), (0, 12.2)], '#7a4a24', c, Rb, 10)
    tien(P, KL, [(.85, -6), (.9, -4.6)], VANG, c, Rb, 10)
    tien(P, FIX, [(0, -11.4), (.55, -9.6), (1.15, -7.4), (.8, -5.8)], lambda V, N: mix('#17100d', '#f3ead8', ((V - c) @ Rb[:, 1] + 9.6) / 2.2), c, Rb, 12)
    R.kids.append(P)
    cuon(L, (11.0, 50.8, 14.8), (.55, 1, 0), 14, 2.0, dai='#e8e4de')
    return [B, F, K, *[chan_ung(s, '#cfcac4', '#201c1f', mui=None, coung=12, vai_quan=CHU) for s in (-1, 1)], H, L, R, P]


# ============================================================================ QUANG TRUNG
def quang_trung():
    """Áo vải cờ đào: khăn đỏ chít đầu, áo võ nâu đỏ, áo choàng, cờ đỏ giữa có mặt trời vàng, gươm bên hông."""
    da, ao, do = '#c98a60', '#7d3b22', '#c4231c'
    B = Part('BODY', (0, 36, 0))
    B.add(FIX, union(revolve([(0, 33.5), (10.4, 33.5), (10.0, 38), (9.4, 43), (10.0, 50), (11.0, 55), (9.4, 59.6), (5.4, 61.6), (0, 61.6)], sz=.84), ell((-3.9, 53, 4.4), (5, 4.4, 4.0)), ell((3.9, 53, 4.4), (5, 4.4, 4.0)), k=2.6), ao, 900, 80, .8)
    for s in (-1, 1):       # nẹp áo chéo, viền vàng
        B.vai(FIX, lambda u, v, s=s: np.stack([s * (4.8 - 4.8 * v) + u * 1.1, 60.6 - 17.5 * v, 6.6 + 3.7 * np.sin(np.clip(v * 2.0 + .1, 0, 1.6)) + .1 * s], 1), 4, 9, '#e0a93a', .4, .2)
    tien(B, 'MAT_FIX_GIAPVAY', [(10.3, 38.6), (10.6, 39.4), (10.3, 46.6), (9.9, 47.4)], '#8d6a4a', (0, 0, .3), None, 36, 1, .86, .4, uv=(4, 14))      # đai giáp ngang bụng
    for y in (39.0, 47.2):
        vong(B, KL, (0, y, .3), 10.45, .55, VANG, None, .86, 1.2, 36, .2, 6)
    dai_lung(B, mau='#3a1a12')
    khan_vai(B)
    F, K = (nua_vay(n, dz, 35.5, 21, 10.4, 14.0, FIX, ao) for n, dz in (('SKIRT_F', 1), ('SKIRT_B', -1)))
    vien_vay(F, FIX, '#e0a93a', .90, .98)
    vien_vay(K, FIX, '#e0a93a', .90, .98)
    for s in (-1, 1):       # dải thắt lưng đỏ
        F.vai(FIX, lambda u, v, s=s: np.stack([s * (1.4 + 2.2 * v) + u * (1.3 + .7 * v), 35.4 - (18 if s > 0 else 14) * v, 11.6 + 3.4 * v + .3 * np.sin(v * 7)], 1), 4, 7, do, .3, .3)
    H = Part('HEAD', (0, 62.5, 0))
    sk = dau(H, da=da, may=.92, xech=.7, cuoi=.6)
    rau(H, sk.fz, dai=5.0, rong=6.0, mau='#17100d', mau2='#33261f', ria=1.0)
    # tóc hơi quăn lộ dưới khăn
    xoan = [ell((15.0 * np.sin(a), 71.5 + 1.2 * np.cos(i * 2.2), 14.2 * np.cos(a) - .4), (2.7, 3.2, 2.7)) for i, a in enumerate(np.radians(np.arange(84, 280, 14)))]
    toc(H, sk, thap=69.5, them=xoan, res=84, dinh=83.5)
    khan = lambda V, N: mix('#8c130f', '#dc3a2c', .55 + .45 * np.sin((V[:, 1] - 84) * 1.5 + V[:, 0] * .35))
    tien(H, FIX, [(15.2, -4.0), (16.2, -3.2), (16.4, .4), (15.2, 4.6), (12.4, 8.0), (7.2, 10.4), (0, 11.2)], khan, (0, 83.6, -.6), rot('x', -5), 40, 1, .97, .4, song=lambda a, y: 1 + .012 * np.sin(a * 5 + y * .9))
    for s, dy in ((-1, 0), (1, .6)):        # hai lớp khăn bắt chéo trước trán
        def cuon_khan(u, v, s=s, dy=dy):
            a = u * np.radians(104)
            return np.stack([(16.6 + .5 * np.sin(v * 3.1) + dy) * np.sin(a), 82.0 + 2.6 * np.cos(a) + s * 2.2 * np.sin(a) + (v - .5) * 5.0, (16.2 + .5 * np.sin(v * 3.1) + dy) * np.cos(a) - .5], 1)
        H.vai(FIX, cuon_khan, 21, 4, lambda V, N: mix('#a51a14', '#e23c2e', .5 + .5 * np.sin(V[:, 1] * 2.1 + V[:, 0] * .2)), .3, .3)
    H.add(FIX, ell((0, 86.2, 16.6), (2.7, 2.3, 1.7)), '#dc3a2c', 120, 30, .2)       # nút khăn đầu rìu
    for g in (-1, 1):
        la(H, FIX, (g * 1.2, 87.0, 16.2), rot('z', -g * 38) @ rot('x', -14), 11.5, 3.1, '#e23c2e', cong=2.5, nhon=.62, day=.28)
    R = tay_gap(-1, FIX, ao, da, (-16.4, 48.6, 0), (-17.4, 50.4, 8.0), (-17.8, 52.0, 11.0), bao=(FIX, '#3a1a12'))
    P = Part('PROP', (-17.8, 52.0, 11.0))
    x, z = -19.0, 12.6
    tien(P, FIX, [(0, 14), (1.0, 14.4), (1.0, 112), (0, 112.4)], '#6b3a1e', (x, 0, z), None, 10)
    tien(P, KL, [(1.5, 111.4), (1.9, 112.4), (1.0, 114), (2.1, 116), (0, 121.5)], VANG, (x, 0, z), None, 10)
    def co(u, v):       # u dọc cán, v ra ngoài: cờ bay ra sau
        a = v * 24
        return np.stack([x - .8 - a * .84 + 1.4 * np.sin(v * 6.0) * v, 101 + u * (9.6 - .8 * v) - 2.4 * v * v, z - a * .5 + 1.6 * np.sin(v * 6.0 + .7) * v], 1)
    P.vai('MAT_FIX_CO', co, 9, 13, '#ffffff', .22, .1, uv=True)
    R.kids.append(P)
    L = tay_gap(1, FIX, ao, da, (15.8, 48.0, -2.0), (14.6, 42.0, 4.6), (13.4, 40.4, 7.4), bao=(FIX, '#3a1a12'))
    for q, s in ((R, -1), (L, 1)):
        cau_vai(q, s, 'MAT_FIX_GIAPVAY', '#8d6a4a')
    kiem(L, (13.4, 40.6, 7.6), (.42, -1, -.62), 30, vo='#5a1512')
    return [B, F, K, *[chan_ung(s, '#3a2a22', '#241a16', mui=None) for s in (-1, 1)], H, R, P, L, ao_choang('MAT_CHU_AO', L=47)]


NHAN_VAT = {'trung_trac': trung_trac, 'ba_trieu': ba_trieu, 'ngo_quyen': ngo_quyen, 'ly_thuong_kiet': ly_thuong_kiet, 'tran_hung_dao': tran_hung_dao, 'le_loi': le_loi, 'nguyen_trai': nguyen_trai, 'quang_trung': quang_trung}
# mức vung tay khi đi (trái, phải): tay cầm đồ thì gần như giữ yên
TAY = {'trung_trac': (.8, .12), 'ba_trieu': (.2, .06), 'ngo_quyen': (.15, .05), 'ly_thuong_kiet': (.08, .15), 'tran_hung_dao': (.12, .15), 'le_loi': (.08, .08), 'nguyen_trai': (.12, .12), 'quang_trung': (.15, .05)}
GIAM = {'ngo_quyen': .66, 'ly_thuong_kiet': .56, 'tran_hung_dao': .62, 'quang_trung': .64}       # bớt tam giác cho người nhiều chi tiết (trần 18.000)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'models', 'nhan_vat')
    os.makedirs(out, exist_ok=True)
    hv, vl = hoa_van(), vat_lieu()
    for n in sys.argv[2:] or NHAN_VAT:
        Part.GIAM = GIAM.get(n, .72)
        xuat(n, NHAN_VAT[n](), out, tay=TAY[n], hoa_van=hv, vat_lieu=vl)
