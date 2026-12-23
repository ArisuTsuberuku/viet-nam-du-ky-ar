"""Bốn nhân vật quân cờ có khớp (đầu, thân, hai tay, hai chân, tà áo) để đi bộ, ngồi xe, chèo thuyền.

    python3 scripts/nhan_vat/nhan_vat.py [thư mục ra] [co_gai lai_do dong_son em_be]

co_gai: cô gái áo dài, nón lá, hoa sen · lai_do: bác lái đò khăn rằn, mái chèo · dong_son: người Đông Sơn đội mũ lông chim, trống đồng
em_be: em bé rước đèn ông sao. Vật liệu MAT_CHU_* nhuộm màu người chơi trong scene3d, MAT_FIX_* giữ nguyên màu. Quy ước khớp: README.md.
"""
import io
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from sdf import A, Part, box, cone, cut, ell, half, hx, inter, moved, revolve, rot, shell, slab, torus, tube, union, warp, write_glb

NC, VANG, DA, DA2, TOC = '#ffffff', '#e0ab3c', '#f0c09c', '#dfa27a', '#1c1411'


def mix(a, b, t):
    t = np.clip(t, 0, 1)[:, None]
    return hx(a) * (1 - t) + hx(b) * t


def head(p, da=DA, mat_c='#2b1a12', r=(15, 15.6, 14.2), may=.42, moi='#c9504c', ma='#ee8d7c', nu=True, hy=76., mieng=1.):
    """Đầu tròn kiểu đồ chơi: má phúng phính, mắt to có đốm sáng, miệng cười."""
    H = union(ell((0, hy, 0), r), ell((0, hy - 7.2, 2.2), (11.2, 7.4, 9.8)), ell((-6.8, hy - 5.6, 6.6), 5.7), ell((6.8, hy - 5.6, 6.6), 5.7), k=7)
    nose = ell((0, hy - 3.6, 14.2), (1.35, 1.1, 1.5) if nu else (1.8, 1.4, 1.9))
    ears = [union(ell((s * 14.7, hy - 2.2, -.6), (2.1, 3.7, 2.8)), k=1) for s in (-1, 1)]
    F = union(H, nose, *ears, k=2.4)

    def fz(x, y):
        z = np.linspace(20, 2, 400)
        d = H(np.stack([np.full(400, x), np.full(400, y), z], 1))
        return z[np.argmax(d < 0)]

    def dac(V, N):
        c = np.tile(hx(da), (len(V), 1))
        for s in (-1, 1):
            g = np.exp(-(((V[:, 0] - s * 8.8) / 3.3) ** 2 + ((V[:, 1] - hy + 5.6) / 2.4) ** 2)) * (V[:, 2] > 4)
            c = c * (1 - .62 * g[:, None]) + hx(ma) * .62 * g[:, None]
        t = np.exp(-(((np.abs(V[:, 0]) - 15.6) / 1.8) ** 2 + ((V[:, 1] - hy + 2.2) / 2.2) ** 2)) * .35
        return c * (1 - t[:, None]) + hx('#c9785c') * t[:, None]
    p.add('MAT_FIX_DA', union(F, cone((0, 58, -.6), (0, 66, 0), 4.0, 4.4), k=2), dac, 1500, 84, .8)
    for s in (-1, 1):
        x, y = s * 6.0, hy - 1.0
        z = fz(x, y)
        n = A([x / 15 ** 2, 0, z / 14 ** 2])
        n = n / np.linalg.norm(n)
        R = rot('y', np.degrees(np.arctan2(n[0], n[2])))
        c = A([x, y, z])
        p.add('MAT_FIX_BONG', moved(ell((0, 0, -.35), (2.55, 3.35, 1.0)), c, R), '#fdfaf4', 110, 26, 0)
        p.add('MAT_FIX_BONG', moved(ell((-s * .25, -.1, .05), (2.0, 2.85, .95)), c, R), lambda V, N, y=y, m=mat_c: mix('#0d0705', m, (y + .8 - V[:, 1]) / 2.6), 110, 26, 0)
        p.add('MAT_FIX_BONG', moved(union(ell((.75, 1.15, .78), (.78, .92, .4)), ell((-.7, -1.2, .8), (.38, .42, .3))), c, R), '#ffffff', 60, 26, 0)
        lash = [(s * (-2.5 + 5.3 * u), 1.9 + 1.75 * np.sin(np.pi * min(1, u * .86 + .12)) - 1.0 * u * u, .55 - .8 * abs(u - .5) * (1 + u)) for u in np.linspace(0, 1, 7)]
        p.add('MAT_FIX_TOC', moved(tube(lash, np.interp(np.linspace(0, 1, 7), [0, .5, 1], [.22, .5, .34] if nu else [.2, .36, .26])), c, R), '#1a0f0b', 110, 40, 0)
        br = [(s * (3.0 + 6.2 * u), hy + 5.0 + 1.3 * np.sin(np.pi * u * .9) - .5 * u) for u in np.linspace(0, 1, 5)]
        p.add('MAT_FIX_TOC', tube([(a, b, fz(a, b) + .1) for a, b in br], np.interp(np.linspace(0, 1, 5), [0, .4, 1], [may, may * 1.5, may * .7])), '#2a1a12', 100, 36, 0)
    m = [(3.1 * u * mieng, hy - 7.6 + 1.05 * u * u * mieng) for u in np.linspace(-1, 1, 7)]
    if nu:
        p.add('MAT_FIX_DA', tube([(a, b, fz(a, b) + .06) for a, b in m], [.25, .5, .72, .78, .72, .5, .25]), moi, 120, 36, 0)
    else:       # cười hé răng
        c = A([0, hy - 7.5, fz(0, hy - 7.5)])
        p.add('MAT_FIX_DA', inter(ell(c + [0, .9, -.3], (3.3 * mieng, 2.7, 1.1)), half(1, 1, c[1] + .9)), '#7c2a26', 120, 30, 0)
        p.add('MAT_FIX_BONG', inter(ell(c + [0, .9, .05], (2.8 * mieng, 1.2, .95)), half(1, 1, c[1] + .9)), '#fffaf2', 70, 28, 0)
    return H


def hand(c, r=2.75, s=1):
    c = A(c, float)
    return union(ell(c, (r * .92, r * 1.1, r)), cone(c + [-s * r * .5, r * .2, r * .5], c + [-s * r * .9, -r * .1, r * 1.1], r * .36, r * .3), k=1.2)


def foot(x, f=1.):
    return cut(union(ell((x, 2.6, 2.6), (3.5 * f, 3.2 * f, 6.4 * f)), ell((x, 3.6, -.8), (3.2 * f, 3.6 * f, 3.6 * f)), k=2.5), half(1, 1, .0), k=.4)


def petal(c, R, L, w, t=.32, cong=.35):
    """Cánh hoa: thìa cong."""
    def fn(P):
        q = (P - A(c)) @ R
        q = q.copy()
        q[:, 2] -= cong * L * (np.clip(q[:, 1] / L, 0, 1.1) ** 2) - .25 * q[:, 0] ** 2 / w
        return q
    lo, hi = A(c) - L * 1.3, A(c) + L * 1.3
    return warp(ell((0, L * .5, 0), (w, L * .56, t)), fn, (lo, hi))


def sen(p, c, R=None, s=1., tan='#f7a9c4', dam='#e14f86'):
    """Bông sen: ba lớp cánh, đài và nhuỵ vàng."""
    R = np.eye(3) if R is None else R
    c = A(c, float)
    o = c - R @ A([0, 1, 0]) * .2

    def col(V, N):
        return mix(tan, dam, (np.linalg.norm(V - o, axis=1) / (6.2 * s) - .25) * 1.15)
    for n, tilt, L, w, e in ((6, 62, 6.2, 2.25, 0), (6, 38, 5.9, 2.1, .5), (4, 16, 5.2, 1.8, .2)):
        fs = [petal(c, R @ rot('y', 360 * (i + e) / n) @ rot('x', tilt), L * s, w * s) for i in range(n)]
        p.add('MAT_FIX_VAI', union(*fs), col, 90 * n, 84, .35)
    p.add('MAT_FIX_VAI', ell(c + R @ A([0, 1.6 * s, 0]), 1.5 * s), '#f2c53d', 80, 24, .2)


def _phap(fn, u, v, e=1e-3):
    n = np.cross(fn(u + e, v) - fn(u, v), fn(u, v + e) - fn(u, v))
    return n / np.linalg.norm(n, axis=1, keepdims=True)


def quanh(c=(0, 0, 0), h=10., R=None, lap=1., y0=0.):
    """UV quấn quanh trục y của khối (u theo góc, v theo chiều cao)."""
    R = np.eye(3) if R is None else R

    def f(V, N):
        q = (V - A(c, float)) @ R
        return np.stack([np.arctan2(q[:, 0], q[:, 2]) / (2 * np.pi) + .5, (y0 - q[:, 1]) / h], 1) * [lap, 1]
    f.lap = lap
    return f


def phang(k=.1):
    return lambda V, N: np.stack([V[:, 0] * k * .999, -V[:, 1] * k], 1)


def anh():
    """Hoa văn nhỏ lặp lại: khăn rằn, gấm chữ thọ, dải Đông Sơn, mặt trống, thân trống."""
    out = {}

    def luu(n, im, q=82):
        b = io.BytesIO()
        im.save(b, 'WEBP', quality=q, method=6)
        out[n] = b.getvalue()
    S = 256     # khăn rằn: 4 × 4 ô
    im = Image.new('RGB', (S, S), '#f7f4ee')
    d = ImageDraw.Draw(im)
    k = S // 8
    for i in range(8):
        for j in range(8):
            c = '#17151a' if i % 2 == 0 and j % 2 == 0 else '#87848c' if i % 2 == 0 or j % 2 == 0 else '#f7f4ee'
            d.rectangle((i * k, j * k, i * k + k - 1, j * k + k - 1), fill=c)
    luu('khan_ran', im)
    im = Image.new('RGB', (S, S), '#ffffff')    # gấm: chữ thọ tròn, mây nhỏ xen kẽ
    d = ImageDraw.Draw(im)
    for cx, cy in ((S * .25, S * .25), (S * .75, S * .75)):
        for r, w in ((46, 5), (36, 3)):
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline='#a9a09a', width=w)
        for x0, y0, x1, y1 in ((-22, -20, 22, -16), (-22, 16, 22, 20), (-26, -2, 26, 2), (-2, -28, 2, 28), (-22, -20, -18, -8), (18, -20, 22, -8), (-22, 8, -18, 20), (18, 8, 22, 20), (-12, -12, 12, -9), (-12, 9, 12, 12)):
            d.rectangle((cx + x0, cy + y0, cx + x1, cy + y1), fill='#a9a09a')
    for cx, cy in ((S * .75, S * .25), (S * .25, S * .75)):
        for q in range(4):
            a = q * np.pi / 2 + np.pi / 4
            x, y = cx + 12 * np.cos(a), cy + 12 * np.sin(a)
            d.ellipse((x - 10, y - 10, x + 10, y + 10), outline='#bdb4ad', width=4)
        d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill='#a9a09a')
    luu('gam', im)
    im = Image.new('RGB', (S, S), '#ffffff')    # vạt khố: dải răng cưa, vòng tròn tiếp tuyến, hươu cách điệu
    d = ImageDraw.Draw(im)
    K = '#3f3a38'
    for y in (14, 24, 92, 102, 176, 186):
        d.rectangle((0, y, S, y + 4), fill=K)
    for i in range(16):
        x = i * 16
        d.polygon([(x, 92), (x + 8, 74), (x + 16, 92)], fill=K)
        d.polygon([(x, 28), (x + 8, 46), (x + 16, 28)], fill=K)
    for i in range(6):
        x = 21 + i * 42.6
        d.ellipse((x - 17, 122, x + 17, 156), outline=K, width=5)
        d.ellipse((x - 5, 134, x + 5, 144), fill=K)
        d.line((x + 12, 125, x + 31, 153), fill=K, width=4)
    for i in range(16):
        d.polygon([(i * 16, 190), (i * 16 + 8, 212), (i * 16 + 16, 190)], fill=K)
    luu('dong_son', im)
    S = 512     # mặt trống
    im = Image.new('RGB', (S, S), '#c99a4e')
    d = ImageDraw.Draw(im)
    c = S / 2
    e = lambda r, **q: d.ellipse((c - r * c, c - r * c, c + r * c, c + r * c), **q)
    K = '#4f3718'
    for r in (.98, .93, .72, .67, .46, .41, .36):
        e(r, outline=K, width=4)
    for r0, r1, n in ((.93, .98, 72), (.67, .72, 54), (.36, .41, 32)):
        for i in range(n):
            t = 2 * np.pi * i / n
            d.line([(c + r * c * np.cos(t + (r - r0) * .5), c + r * c * np.sin(t + (r - r0) * .5)) for r in (r0, r1)], fill=K, width=4)
    for i in range(10):     # chim Lạc bay ngược chiều kim đồng hồ
        t = 2 * np.pi * i / 10
        ca, sa = np.cos(t), np.sin(t)
        f = lambda x, y: (c + c * ((.825 + y) * ca - x * sa), c + c * ((.825 + y) * sa + x * ca))
        d.polygon([f(-.16, .0), f(-.05, .022), f(.03, .02), f(.07, .032), f(.15, .010), f(.07, .008), f(.02, -.014), f(-.05, -.012)], fill=K)
        d.polygon([f(-.035, .01), f(.035, .01), f(-.015, .080), f(-.055, .058)], fill=K)
        d.polygon([f(-.02, -.005), f(.02, -.005), f(-.02, -.068), f(-.06, -.05)], fill=K)
    for i in range(18):
        t = 2 * np.pi * i / 18
        x, y = c + .565 * c * np.cos(t), c + .565 * c * np.sin(t)
        d.ellipse((x - 17, y - 17, x + 17, y + 17), outline=K, width=4)
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=K)
    e(.355, fill='#a27430')
    d.polygon([(c + c * (.345 if i % 2 == 0 else .13) * np.sin(i * np.pi / 14), c - c * (.345 if i % 2 == 0 else .13) * np.cos(i * np.pi / 14)) for i in range(28)], fill='#f7dc96', outline=K)
    luu('mat_trong', im, 78)
    im = Image.new('RGB', (S, S // 2), '#b98a4a')   # thân trống (quấn quanh)
    d = ImageDraw.Draw(im)
    H = S // 2
    for y in (10, 22, 84, 96, 150, 236):
        d.rectangle((0, y, S, y + 4), fill=K)
    for i in range(48):
        x = i * S / 48
        d.line((x, 14, x + 5, 22), fill=K, width=3)
        d.line((x, 88, x + 5, 96), fill=K, width=3)
    for i in range(6):      # thuyền người
        x = S * (i + .5) / 6
        d.polygon([(x - 38, 44), (x - 28, 62), (x + 26, 62), (x + 38, 38), (x + 30, 74), (x - 28, 74)], fill=K)
        for j in range(4):
            q = x - 20 + j * 13
            d.line((q, 64, q, 42), fill=K, width=5)
            d.ellipse((q - 4, 33, q + 4, 42), fill=K)
            d.line((q, 36, q - 6, 26), fill=K, width=3)
    for i in range(12):
        x = S * (i + .5) / 12
        for q in (-6, 0, 6):
            d.line((x + q, 100, x + q, 150), fill=K, width=2)
            d.line((x + q, 156, x + q, 232), fill=K, width=2)
    luu('than_trong', im, 78)
    return out


# ============================================================================ NV_0
def co_gai():
    ao, fix = 'MAT_CHU_AO', 'MAT_FIX_VAI'
    B = Part('BODY', (0, 36, 0))
    than = revolve([(0, 35.5), (8.7, 35.5), (8.9, 38.5), (7.6, 42.5), (6.2, 47), (6.6, 50.5), (8.3, 54), (8.2, 57.2), (6.2, 60), (4.4, 61.5), (4.2, 64.6), (0, 64.6)], sz=.76)
    nguc = union(than, ell((-3.4, 53.2, 3.6), (3.9, 3.6, 3.4)), ell((3.4, 53.2, 3.6), (3.9, 3.6, 3.4)), ell((-7.4, 57.3, 0), 3.2), ell((7.4, 57.3, 0), 3.2), k=3.4)

    def aoc(V, N):      # vạt chéo và cổ viền vàng, thân dệt chìm hoa văn nhạt
        c = np.tile(hx(NC), (len(V), 1))
        c *= (.90 + .10 * (np.sin(V[:, 0] * 1.9) * np.sin(V[:, 1] * 1.7) > .55))[:, None]
        return c
    B.add(ao, nguc, aoc, 1400, 84)
    B.add('MAT_FIX_VANG', torus((0, 64.4, 0), 4.15, .5, sy=.9), VANG, 220, 60, .3)
    B.add('MAT_FIX_VANG', tube([(1.0, 63.4, 3.6), (3.2, 60.4, 4.1), (6.2, 57.2, 4.6), (8.0, 53.6, 3.2)], .34), VANG, 200, 60, .2)
    for q in ((2.9, 60.8, 4.45), (5.9, 57.4, 5.0), (7.9, 53.9, 3.5)):
        B.add('MAT_FIX_VANG', ell(q, .85), '#f6d27a', 50, 18, 0)
    # kiềng vàng
    B.add('MAT_FIX_VANG', moved(torus((0, 0, 0), 5.6, .55), (0, 60.2, 1.2), rot('x', 24)), '#f0c055', 260, 64, .2)

    def ta(name, dz, top, L, lech):
        """Tà áo: tấm vải cong từ eo xuống gần gót, xoè dần, gấu gợn sóng."""
        P_ = Part(name, (0, top, dz * 4.6))

        def fn(u, v):
            x = u * (7.0 + 5.0 * v ** .9)
            y = top - L * v - .9 * v ** 4 * np.cos(u * 2.6)
            z = dz * (5.6 + 2.0 * np.sin(np.minimum(v, .5) * np.pi) + 4.4 * v ** 1.5 - .034 * x * x * (1 - .5 * v)) + .75 * v ** 1.4 * np.sin(u * 7.5 + lech)
            return np.stack([x * -dz, y, z], 1)
        P_.vai(ao, fn, 13, 13, lambda V, N: hx(NC) * (1 - .10 * np.clip((top - V[:, 1]) / L, 0, 1))[:, None], ao=.7)
        off = lambda d: (lambda u, v: (lambda Q, e: Q + e * d)(fn(u, v), _phap(fn, u, v)))
        for v0, v1 in ((.935, .962), (.972, .985)):      # hai đường viền vàng ở gấu
            P_.vai('MAT_FIX_VANG', lambda u, v: off(.42)(u, v0 + (v1 - v0) * v), 13, 2, VANG, .1, 0)
        if dz > 0:      # sen thêu
            for cx, cy, w, sac in ((.05, .80, 4.9, '#f27ba6'), (-.42, .56, 3.4, '#f58fb2'), (.36, .40, 2.7, '#f58fb2'), (-.10, .22, 1.9, '#f6a3c0')):
                for i, a in enumerate((76, -76, 40, -40, 0)):
                    ca, sa = np.cos(np.radians(a)), np.sin(np.radians(a))

                    def canh(u, v, ca=ca, sa=sa, i=i):
                        lx, ly = u * w * .30 * np.sin(np.pi * np.clip(v * .86 + .12, 0, 1)) ** .8, v * w * (1 - .1 * (i < 2))
                        X, Y = lx * ca + ly * sa, -lx * sa + ly * ca
                        yv = cy - Y / L
                        return off(.40 + .10 * i)(cx - X / (7.0 + 5.0 * yv ** .9), yv)
                    P_.vai(fix, canh, 5, 6, lambda V, N, sac=sac, cx=cx, cy=cy: mix('#fffaf2', sac, 1 - np.hypot(V[:, 0] + cx * (7 + 5 * cy ** .9), V[:, 1] - (top - L * cy)) / w * 1.25), .05, 0)
        return P_
    F, K = ta('SKIRT_F', 1, 42.5, 35.5, 0.), ta('SKIRT_B', -1, 42.5, 36.5, 1.)

    legs = []
    for s, n in ((-1, 'LEG_R'), (1, 'LEG_L')):
        q = Part(n, (s * 4.0, 37, 0))
        qu = cut(union(cone((s * 3.8, 36.5, 0), (s * 4.3, 20, .1), 4.8, 5.0), cone((s * 4.3, 20, .1), (s * 4.6, 4.5, .4), 5.0, 6.3), k=2), half(1, 1, 3.4), k=.6)
        q.add(fix, qu, '#fdfbf6', 420, 60, .9)
        q.add(fix, foot(s * 4.6, .96), '#f3b7c6', 260, 44, .8)
        q.add('MAT_FIX_VANG', ell((s * 4.6, 4.6, 7.4), (1.5, .8, .9)), '#f6d27a', 60, 20, .2)
        legs.append(q)

    H = Part('HEAD', (0, 62.5, 0))
    sk = head(H, da='#f6c9a8', nu=True)
    # tóc: vòm ôm đầu, rẽ ngôi lệch, hai mái rủ, suối tóc dài sau lưng
    vom = cut(shell(sk, 1.35), cut(ell((0, 72.4, 13.5), (13.2, 12.2, 12)), ell((0, 86.4, 11), (15, 5.4, 9)), k=3), half(1, 1, 67.5), k=1.2)
    mai = [tube([(1.5, 90.4, 5.6), (s * 5 + 1.2 * (s > 0), 87.6, 11.6), (s * 10.6, 82.0, 11.6), (s * 14.0, 74.5, 7.8), (s * 14.4, 66.0, 5.8), (s * 13.4, 60.5, 6.4)], [2.2, 2.7, 2.7, 2.3, 1.5, .5]) for s in (-1, 1)]
    suoi = union(*[tube([(x * .85, 84, -11.5), (x, 72, -14.6), (x * 1.05, 58, -13.2), (x * .95, 46, -11.6), (x * .5, 37.5 + abs(x) * .5, -11.2)], [4.6, 5.0, 4.5, 3.6, 1.1]) for x in (-7.2, 0, 7.2)], k=4)
    hc = lambda V, N: mix('#17100d', '#4a3226', .55 * np.exp(-((V[:, 1] - 84 - .12 * V[:, 0]) / 2.6) ** 2) + .22 * (np.sin(V[:, 0] * 2.6) > .55))
    H.add('MAT_FIX_TOC', union(vom, *mai, suoi, k=2.2), hc, 1900, 104, .7)
    H.add('MAT_FIX_VAI', ell((12.6, 82.6, 8.4), .1), '#ffffff', 20, 12, 0) if 0 else None
    for a in range(5):  # hoa cài tóc
        R = rot('y', 48) @ rot('z', 72 * a)
        H.add(fix, moved(ell((0, 1.75, 0), (1.05, 1.6, .5)), (-13.4, 80.4, 8.6), rot('y', -56) @ rot('z', 72 * a)), '#ffe9f0', 50, 18, .2)
    H.add('MAT_FIX_VANG', ell((-13.8, 80.4, 8.9), .9), '#f2c53d', 40, 14, 0)
    # nón lá ngả ra sau để thấy mặt
    Rn = rot('x', -30)
    tn = (0, 84.2, -5.6)
    non = shell(revolve([(0, 17.6), (24.6, 0), (24.6, -.2), (0, 17.0)]), .42)
    non = moved(cut(union(revolve([(0, 18.4), (.8, 18.0), (25.0, .5), (25.2, -.3), (24.4, -.6), (0, 16.9)])), k=0), tn, Rn)

    def nonc(V, N):
        q = (V - A(tn)) @ Rn
        r = np.hypot(q[:, 0], q[:, 2])
        th = np.arctan2(q[:, 2], q[:, 0])
        c = mix('#f6e7be', '#e3c98d', .5 + .5 * np.sin(th * 46))
        ring = np.abs((r / 1.65) % 1 - .5) > .41
        c = np.where(ring[:, None], hx('#c9a566'), c)
        return np.where((r > 23.6)[:, None], hx('#a8743a'), c)
    H.add(fix, non, nonc, 2600, 96, .55)
    H.add('MAT_CHU_AO', tube([(-13.2, 82, 2.5), (-14.6, 72, 6.0), (-9.4, 62.6, 9.4), (0, 60.2, 10.6), (9.4, 62.6, 9.4), (14.6, 72, 6.0), (13.2, 82, 2.5)], .62), NC, 420, 80, .3)

    # tay trái buông, tay phải nâng bó sen
    L = Part('ARM_L', (8.6, 57, 0))
    L.add(ao, cut(union(cone((8.4, 57, 0), (12.4, 47.5, -.4), 3.1, 2.7), cone((12.4, 47.5, -.4), (13.4, 38.5, 2.4), 2.7, 3.6), k=2), moved(half(1, 1, 0), (13.4, 38.0, 2.4), rot('x', 14)), k=.5), NC, 420, 60, .8)
    L.add('MAT_FIX_DA', hand((13.5, 35.7, 3.0), 2.5, 1), '#f6c9a8', 260, 36, .6)
    L.add('MAT_FIX_VANG', torus((13.4, 38.3, 2.5), 2.5, .45), '#8fd0a8', 90, 30, .1)
    R = Part('ARM_R', (-8.6, 57, 0))
    R.add(ao, union(cone((-8.4, 57, 0), (-13.0, 48.4, 1.8), 3.1, 2.8), cone((-13.0, 48.4, 1.8), (-9.2, 47.6, 10.6), 2.8, 3.5), k=2), NC, 420, 60, .8)
    R.add('MAT_FIX_DA', hand((-8.0, 48.0, 12.6), 2.5, -1), '#f6c9a8', 260, 36, .6)
    for (cx, cz, ty, rx, rz, s) in ((-8.6, 13.6, 65.5, 14, 10, 1.0), (-13.8, 14.6, 60.5, 22, 34, .78)):
        R.add(fix, tube([(-7.2, 39.5, 12.2), (-8.0, 48, 13.0), (cx, ty - 1, cz + 1)], .62), '#4c8f45', 120, 50, .4)
        sen(R, (cx, ty, cz + 1.2), rot('z', rz) @ rot('x', rx), s)
    la = moved(revolve([(0, .5), (5.6, 1.9), (5.8, 1.5), (0, -.1)]), (-3.6, 57.5, 15.2), rot('x', 38) @ rot('z', -24))
    R.add(fix, la, lambda V, N: mix('#3f8f4e', '#7cc06a', .5 + .5 * np.sin(np.arctan2(V[:, 1] - 57.5, V[:, 0] + 3.6) * 9)), 260, 50, .4)
    R.add(fix, tube([(-7.0, 40.5, 12.4), (-6.6, 49, 13.8), (-3.6, 57.4, 15.0)], .5), '#4c8f45', 80, 44, .3)
    return [B, F, K, *legs, H, L, R]


# ============================================================================ NV_1
def lai_do():
    ao, fix = 'MAT_CHU_AO', 'MAT_FIX_VAI'
    da = '#d99a6c'
    B = Part('BODY', (0, 36, 0))
    than = revolve([(0, 31.5), (10.6, 31.5), (11.0, 34), (10.0, 42), (9.4, 50), (10.2, 55.5), (8.6, 60), (4.6, 62.2), (0, 62.2)], sz=.80)
    than = union(than, ell((-8.6, 57.0, 0), 4.0), ell((8.6, 57.0, 0), 4.0), k=3.5)
    B.add(ao, cut(than, slab([(-2.4, 63.5), (2.4, 63.5), (0, 55)], 0, 14)), NC, 1300, 84)
    B.add('MAT_FIX_DA', inter(ell((0, 57, 0), (8.6, 7, 6.9)), box((0, 59, 5), (3, 5, 5))), da, 120, 40, .5)
    B.add(ao, slab([(-.55, 55), (.55, 55), (.55, 31.6), (-.55, 31.6)], 7.0, 9.35, .2), '#e6e6e6', 60, 50, .2)
    for y in (52, 46.5, 41, 35.5):
        B.add('MAT_FIX_VANG', ell((0, y, 8.9 if y < 40 else 8.2 if y < 50 else 8.5), (.95, .95, .7)), '#f4e6c4', 50, 16, 0)
    for s in (-1, 1):   # hai túi dưới kiểu áo bà ba
        B.add(ao, moved(box((0, 0, 0), (3.1, 2.7, .8), .6), (s * 5.6, 37.2, 7.2), rot('y', s * 26)), '#e2e2e2', 110, 30, .5)

    B.add(fix, union(torus((0, 61.6, .2), 5.7, 2.0, sy=1.05), k=0), '#ffffff', 700, 80, .8, uv=quanh(h=9., lap=4)) if 0 else B.add('MAT_FIX_RAN', torus((0, 61.6, .2), 5.7, 2.0, sy=1.05), '#ffffff', 560, 80, .8, uv=quanh(h=9., lap=3))
    B.add('MAT_FIX_RAN', union(tube([(3.0, 61, 5.8), (5.2, 55, 8.4), (5.8, 48.5, 9.0)], [1.6, 2.1, 2.5]), tube([(-2.6, 61, 6.0), (-4.2, 57, 8.2), (-4.4, 53.0, 8.9)], [1.6, 1.9, 2.1]), k=1.2), '#ffffff', 420, 70, .6, uv=phang(.11))

    legs = []
    for s, n in ((-1, 'LEG_R'), (1, 'LEG_L')):
        q = Part(n, (s * 4.6, 35, 0))
        q.add(fix, cut(union(cone((s * 4.6, 34.5, 0), (s * 5.0, 20, .2), 5.4, 5.2), cone((s * 5.0, 20, .2), (s * 5.2, 13, .2), 5.2, 5.2), k=2), half(1, 1, 12.4), k=.6), '#3a3f52', 380, 56, .9)
        q.add(fix, torus((s * 5.2, 12.8, .2), 4.5, 1.05, sy=1.2), '#4d546c', 200, 40, .5)
        q.add('MAT_FIX_DA', union(cone((s * 5.2, 13.5, .2), (s * 5.2, 4, 0), 3.3, 2.7), foot(s * 5.2, .92), k=2), da, 420, 56, .8)
        legs.append(q)

    H = Part('HEAD', (0, 62.5, 0))
    sk = head(H, da=da, r=(15, 15.2, 14.2), may=.72, ma='#d97a5a', nu=False, mieng=1.15)
    H.add('MAT_FIX_TOC', cut(shell(sk, 1.1), ell((0, 70.5, 12.5), (15.5, 14.2, 13)), half(1, 1, 69.5), k=1.2), '#241b18', 700, 80, .6)
    # ria mép và chòm râu
    H.add('MAT_FIX_TOC', union(*[tube([(s * .5, 70.6, 15.0), (s * 2.8, 70.5, 14.9), (s * 5.4, 69.0, 13.6)], [.55, .85, .25]) for s in (-1, 1)]), '#2c211c', 180, 44, 0)
    # khăn rằn quấn đầu, thắt nút bên
    H.add('MAT_FIX_RAN', cut(union(shell(ell((0, 77.5, -.4), (15.4, 14.6, 14.9)), 1.25), torus((0, 82.0, -.4), 14.3, 2.0, sy=1.35), k=2), half(1, 1, 79.6), k=1.), '#ffffff', 1300, 96, .7,
          uv=lambda V, N: np.stack([V[:, 0] * .047, V[:, 2] * .047 - V[:, 1] * .055], 1))
    H.add('MAT_FIX_RAN', union(ell((-14.6, 82.5, 3.0), 2.4), tube([(-14.8, 82, 3), (-19.0, 85.5, 2.2), (-20.6, 83.2, 1.6)], [1.2, 2.0, .8]), tube([(-14.8, 82, 3), (-18.6, 78.8, 3.4), (-19.8, 74.8, 3.6)], [1.2, 2.0, .9]), k=1.), '#ffffff', 360, 60, .5, uv=phang(.09))

    L = Part('ARM_L', (9.6, 57, 0))
    L.add(ao, union(cone((9.4, 57, 0), (14.0, 46.6, -.4), 3.9, 3.6), cone((14.0, 46.6, -.4), (14.8, 42.0, .8), 3.6, 3.9), k=2), NC, 360, 56, .8)
    L.add('MAT_FIX_DA', union(cone((14.6, 44, .4), (15.2, 36.5, 2.6), 2.6, 2.2), hand((15.3, 34.2, 3.2), 2.9, 1), k=1.6), da, 340, 48, .7)
    R = Part('ARM_R', (-9.6, 57, 0))
    R.add(ao, union(cone((-9.4, 57, 0), (-14.6, 48.0, 2.0), 3.9, 3.6), cone((-14.6, 48.0, 2.0), (-14.8, 47.2, 5.6), 3.6, 3.8), k=2), NC, 360, 56, .8)
    R.add('MAT_FIX_DA', union(cone((-14.8, 47.4, 4.6), (-15.2, 47.4, 11.0), 2.6, 2.3), hand((-15.4, 47.6, 13.0), 3.0, -1), k=1.6), da, 340, 48, .7)
    P = Part('PROP', (-15.6, 47.6, 13.6))   # mái chèo
    go = lambda V, N: mix('#9a6433', '#c98b4c', .5 + .5 * np.sin(V[:, 0] * 5 + np.sin(V[:, 1] * .35) * 2))
    P.add(fix, cone((-15.6, 2.0, 13.6), (-15.6, 78, 13.6), 1.15, 1.05), go, 160, 90, .5)
    P.add(fix, cut(ell((-15.6, 88, 13.6), (5.6, 15.5, .95)), k=0), go, 420, 70, .3)
    P.add('MAT_CHU_AO', union(torus((-15.6, 74.5, 13.6), 1.0, .75, sy=1.6), torus((-15.6, 71.8, 13.6), 1.0, .7, sy=1.4)), NC, 160, 30, .1)
    P.add(fix, box((-15.6, 1.8, 13.6), (3.0, 1.0, 1.0), .8), '#7a4a26', 90, 26, .4)
    R.kids.append(P)
    return [B, *legs, H, L, R, P]


# ============================================================================ NV_2
def dong_son():
    ao, fix, dg = 'MAT_CHU_AO', 'MAT_FIX_VAI', 'MAT_FIX_VANG'
    da = '#c98a5c'
    DONG, DONG2 = '#b98a4a', '#5e7f63'
    B = Part('BODY', (0, 36, 0))
    than = union(revolve([(0, 33), (9.4, 33), (9.2, 38), (8.4, 44), (9.0, 50), (10.6, 55.5), (8.8, 60), (4.6, 62.2), (0, 62.2)], sz=.78), ell((-8.8, 57, 0), 3.9), ell((8.8, 57, 0), 3.9), ell((-4.2, 54.4, 4.6), (4.6, 3.4, 3.2)), ell((4.2, 54.4, 4.6), (4.6, 3.4, 3.2)), k=3.4)
    B.add('MAT_FIX_DA', than, da, 1200, 84, .9)
    # áo choàng vai lông vũ + vòng cổ
    for i in range(16):
        a = 2 * np.pi * i / 16
        x, z = np.sin(a), np.cos(a)
        B.add(fix, tube([(x * 5.0, 62, z * 4.4), (x * 9.4, 58.8, z * 7.4), (x * 12.2, 54.4, z * 9.2)], [1.1, 2.0, .55]), lambda V, N, i=i: mix('#f4ead2', '#8a5f34' if i % 2 else '#d9b06a', (60.0 - V[:, 1]) / 5.6), 74, 30, .5)
    B.add(ao, torus((0, 61.6, .2), 5.1, 1.35, sy=.9), NC, 300, 60, .5)
    B.add(dg, torus((0, 59.9, .6), 6.8, .6), VANG, 220, 60, .2)
    # thắt lưng đồng + khố
    B.add(dg, moved(revolve([(8.6, -2.0), (9.7, -2.0), (10.0, 0), (9.7, 2.0), (8.6, 2.0)], sz=.80), (0, 36.6, 0)), lambda V, N: mix(DONG, '#f0cf86', .5 + .5 * np.sin(np.arctan2(V[:, 2], V[:, 0]) * 28)), 460, 80, .4)

    def vat(name, dz):
        P_ = Part(name, (0, 35.5, dz * 6.0))

        def fn(u, v):
            x = u * (6.0 + 2.0 * v)
            y = 36.6 - 26 * v - 3.2 * v ** 3 * np.cos(u * np.pi)
            return np.stack([x * -dz, y, dz * (8.0 + 3.0 * v ** 1.3 - .05 * x * x * (1 - .5 * v)) + .35 * v * np.sin(u * 6)], 1)
        P_.vai('MAT_CHU_DS', fn, 11, 11, NC, .35, .6, uv=True)
        return P_
    F, K = vat('SKIRT_F', 1), vat('SKIRT_B', -1)

    legs = []
    for s, n in ((-1, 'LEG_R'), (1, 'LEG_L')):
        q = Part(n, (s * 4.6, 35, 0))
        q.add('MAT_FIX_DA', union(cone((s * 4.4, 34.5, 0), (s * 5.0, 19, .3), 4.9, 3.8), cone((s * 5.0, 19, .3), (s * 5.2, 5, 0), 3.8, 2.9), foot(s * 5.2, .94), k=2.4), da, 640, 70, .9)
        q.add(dg, torus((s * 5.2, 7.6, 0), 3.2, .85, sy=1.3), DONG, 150, 34, .3)
        q.add(ao, torus((s * 5.05, 17.4, .3), 3.7, .8, sy=1.6), NC, 140, 36, .3)
        legs.append(q)

    H = Part('HEAD', (0, 62.5, 0))
    sk = head(H, da=da, r=(15, 15.2, 14.2), may=.66, ma='#c96a48', nu=False, mieng=1.05)
    H.add('MAT_FIX_TOC', union(cut(shell(sk, 1.2), ell((0, 72.4, 13.2), (14.2, 13.4, 12.6)), half(1, 1, 64.5), k=1.5), ell((0, 70, -13.0), (8.5, 8.5, 4.5)), k=3), '#17100d', 760, 84, .7)
    for s in (-1, 1):
        H.add(dg, torus((s * 15.8, 69.6, -.4), 1.9, .5, axis=0), VANG, 120, 26, .1)
    # băng đầu + mũ lông chim xoè như trên mặt trống Ngọc Lũ
    H.add(ao, moved(revolve([(14.2, -2.2), (15.9, -2.2), (16.3, 0), (15.9, 2.2), (14.2, 2.2)], sz=.96), (0, 83.0, -.4), rot('x', -8)), lambda V, N: np.where((np.abs((np.arctan2(V[:, 2], V[:, 0]) * 7) % 1 - .5) < .2)[:, None], hx('#5a5a5a'), hx(NC)), 560, 84, .4)
    H.add(dg, moved(revolve([(0, -.8), (3.2, -.8), (3.4, 0), (3.2, .8), (0, .8)]), (0, 84.0, 15.4), rot('x', 82)), lambda V, N: mix('#f6d58a', DONG, (np.hypot(V[:, 0], V[:, 1] - 84) / 3.2) * 1.2), 160, 34, .1)
    for lop, n, goc, dai0, z in ((0, 9, 37, 33, -3.0), (1, 6, 27, 21, 1.6)):
        for i in range(n):
            u_ = (i / (n - 1) - .5) * 2
            dai = dai0 * (1 - .22 * u_ * u_)
            R = rot('x', -7) @ rot('z', -goc * u_)
            c = A([12.0 * u_, 83.0 - 1.5 * u_ * u_, z])
            w, cong = (3.3, 8.0) if lop == 0 else (3.0, 4.2)

            def la(u, v, R=R, c=c, dai=dai, w=w, cong=cong):
                """Một dải lông: thon dài, sống gồ ở giữa, uốn ngả ra sau ở ngọn."""
                r = w * (.30 + .70 * np.sin(np.pi * np.clip(v * .80 + .10, 0, 1)) ** .7) * np.clip((1 - v) * 7, 0.02, 1) ** .5
                q = np.stack([u * r, v * dai, -cong * v ** 2.2 - .55 * np.abs(u)], 1)
                return q @ R.T + c

            def lc(V, N, c=c, R=R, dai=dai, lop=lop):
                q = (V - c) @ R
                t = q[:, 1] / dai
                if lop:
                    return hx('#ffffff') * np.where(np.abs(q[:, 0]) < .3, .55, .84 + .16 * np.sin(q[:, 1] * 2.4))[:, None]
                w_ = mix('#fffaf0', '#e9d7ae', .5 + .5 * np.sin(q[:, 1] * 2.4 - np.abs(q[:, 0]) * 2))
                w_ = np.where((np.abs(t - .76) < .06)[:, None], hx('#c99a4a'), w_)
                return np.where((np.abs(q[:, 0]) < .3)[:, None], hx('#b98a4a'), w_)
            H.vai(ao if lop else fix, la, 5, 11, lc, .16, .3)
    # đầu chim Lạc bằng đồng gắn trước băng đầu
    H.add(dg, union(tube([(0, 85.6, 14.6), (0, 90.4, 15.8), (0, 93.2, 18.4), (0, 92.6, 22.0), (0, 90.6, 27.0)], [1.5, 1.35, 1.55, .95, .22]), tube([(0, 93.4, 17.8), (0, 96.4, 14.6), (0, 97.4, 10.4)], [.8, .7, .15]), k=1.), '#eac06a', 300, 70, .1)

    # trống đồng nhỏ đeo trước bụng, đánh bằng hai tay
    P = Part('PROP', (0, 45, 12))
    td = (0, 40.5, 15.6)
    Rt = rot('x', 20)
    prof = [(0, -8.4), (8.6, -8.4), (9.2, -7.6), (7.6, -4.0), (6.4, -.5), (6.6, 1.4), (9.0, 4.0), (9.4, 6.0), (9.9, 7.4), (10.2, 8.0), (10.0, 8.6), (0, 8.6)]

    P.add('MAT_FIX_TRONGT', moved(revolve(prof), td, Rt), lambda V, N: mix('#ffffff', '#9fbf9a', .30 + .25 * np.sin(np.arctan2(V[:, 2] - 15.6, V[:, 0]) * 5 + V[:, 1])), 1100, 90, .5, uv=quanh(td, 17.4, Rt, 1, 8.7))
    g = np.linspace(0, 2 * np.pi, 37)[:-1]
    Vt = np.concatenate([[[0, 8.95, 0]], np.stack([9.75 * np.sin(g), 0 * g + 8.68, 9.75 * np.cos(g)], 1)]) @ Rt.T + A(td)
    P.raw('MAT_FIX_TRONGM', Vt, np.tile(Rt @ A([0, 1., 0]), (37, 1)), [[0, i + 1, (i + 1) % 36 + 1] for i in range(36)], '#ffffff', .3,
          uv=np.concatenate([[[.5, .5]], np.stack([.5 + .49 * np.sin(g), .5 + .49 * np.cos(g)], 1)]))
    for s in (-1, 1):
        P.add(dg, moved(torus((s * 7.8, 1.2, 0), 2.6, .62, axis=2), td, Rt), DONG, 150, 36, .3)
        P.add(fix, tube([(s * 8.4, 44, 12.6), (s * 10.4, 52, 7.4), (s * 7.4, 60.6, 2.6)], .75), '#7a2f22', 110, 44, .4)
    arms = []
    for s, nm in ((1, 'ARM_L'), (-1, 'ARM_R')):
        q = Part(nm, (s * 9.6, 57, 0))
        q.add('MAT_FIX_DA', union(cone((s * 9.4, 57, 0), (s * 15.2, 48.6, 2.4), 3.6, 3.0), cone((s * 15.2, 48.6, 2.4), (s * 11.6, 52.0, 12.0), 3.0, 2.4), hand((s * 10.8, 52.8, 14.0), 2.8, s), k=1.8), da, 620, 70, .8)
        q.add(dg, moved(torus((0, 0, 0), 3.1, .7, sy=1.8), (s * 12.6, 51.0, 9.4), rot('z', s * 22) @ rot('x', 74)), DONG, 170, 36, .3)
        q.add(ao, moved(torus((0, 0, 0), 3.4, .75, sy=1.6), (s * 12.2, 53.0, 1.2), rot('z', s * 34)), NC, 150, 36, .3)
        q.add(fix, cone((s * 11.4, 52.2, 12.0), (s * 5.4, 57.4, 22.0), .62, .75), '#8a5a30', 70, 40, .2)
        q.add(ao, ell((s * 5.0, 57.8, 22.6), 1.7), NC, 90, 22, .1)
        arms.append(q)
    return [B, F, K, *legs, H, P, *arms]


# ============================================================================ NV_3
def em_be():
    ao, fix = 'MAT_CHU_AO', 'MAT_FIX_VAI'
    da = '#f4c49f'
    B = Part('BODY', (0, 34, 0))
    than = union(revolve([(0, 21.5), (13.0, 21.5), (13.2, 23), (11.0, 33), (9.4, 44), (9.8, 52), (8.4, 58), (4.7, 61), (4.5, 63.8), (0, 63.8)], sz=.82), ell((-8.0, 55, 0), 3.8), ell((8.0, 55, 0), 3.8), k=3.4)

    B.add('MAT_CHU_GAM', than, NC, 1300, 96, uv=quanh(h=22., lap=3))
    B.add('MAT_FIX_VANG', torus((0, 63.6, 0), 4.5, .6, sy=.9), VANG, 220, 60, .3)
    B.add('MAT_FIX_VANG', torus((0, 22.3, 0), 12.9, .62), VANG, 360, 90, .2) if 0 else None
    B.add('MAT_FIX_VANG', tube([(1.0, 62.4, 4.0), (3.4, 59.4, 5.4), (6.8, 55.4, 6.2), (9.0, 50.4, 4.4)], .36), VANG, 200, 60, .2)
    for q in ((3.1, 59.8, 5.7), (6.5, 55.8, 6.7), (8.9, 50.8, 4.9)):
        B.add('MAT_FIX_VANG', ell(q, .95), '#f6d27a', 50, 18, 0)
    legs = []
    for s, n in ((-1, 'LEG_R'), (1, 'LEG_L')):
        q = Part(n, (s * 4.4, 30, 0))
        q.add(fix, cut(cone((s * 4.4, 30, 0), (s * 4.8, 5, .2), 4.6, 5.0), half(1, 1, 3.8), k=.6), '#fdfbf6', 300, 56, .9)
        q.add(fix, foot(s * 4.8, .98), '#2a2430', 260, 44, .8)
        q.add('MAT_FIX_VANG', ell((s * 4.8, 4.8, 7.4), (1.4, .7, .8)), VANG, 50, 18, .1)
        legs.append(q)
    H = Part('HEAD', (0, 62, 0))
    sk = head(H, da=da, r=(15.6, 15.6, 14.6), may=.46, ma='#f08a78', nu=False, mieng=1.)
    H.add('MAT_FIX_TOC', cut(shell(sk, 1.25), ell((0, 70.6, 13.4), (15.4, 13.6, 13.6)), half(1, 1, 68), k=1.4), '#1a1210', 700, 84, .7)
    H.add('MAT_FIX_TOC', union(*[tube([(x * .6, 86.4, 11.2), (x, 83.2, 13.4), (x * 1.12, 80.2, 13.6)], [1.6, 1.7, .8]) for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)], k=1.2), '#1a1210', 420, 60, .4)
    # khăn đóng nhiều nếp
    for i, (y, r) in enumerate(((84.4, 15.2), (86.7, 15.3), (89.0, 14.7))):
        H.add(ao, moved(torus((0, 0, 0), r - 1.3, 1.75, sy=1.0), (0, y, -1.2), rot('x', -12)), '#ffffff' if i != 1 else '#e4e4e4', 420, 84, .5)
    H.add(ao, moved(ell((0, 0, 0), (12.6, 4.6, 12.0)), (0, 88.4, -1.6), rot('x', -12)), '#d2d2d2', 260, 60, .5)
    H.add('MAT_FIX_VANG', ell((0, 87.4, 13.7), (1.9, 1.9, 1.0)), '#f6d27a', 70, 22, 0)
    L = Part('ARM_L', (9.0, 54.5, 0))
    L.add('MAT_CHU_GAM', cut(union(cone((8.8, 54.5, 0), (13.4, 45.2, -.4), 3.6, 3.4), cone((13.4, 45.2, -.4), (14.6, 37.4, 1.8), 3.4, 4.6), k=2), half(1, 1, 36.0), k=.5), NC, 420, 60, .8, uv=quanh((11.5, 0, 0), 22.))
    L.add('MAT_FIX_DA', hand((14.6, 33.8, 2.4), 2.8, 1), da, 240, 36, .6)
    R = Part('ARM_R', (-9.0, 54.5, 0))
    R.add('MAT_CHU_GAM', union(cone((-8.8, 54.5, 0), (-13.4, 47.2, 3.0), 3.6, 3.4), cone((-13.4, 47.2, 3.0), (-12.2, 49.6, 10.4), 3.4, 4.3), k=2), NC, 420, 60, .8, uv=quanh((-11.5, 0, 4), 22.))
    R.add('MAT_FIX_DA', hand((-11.9, 50.6, 14.4), 2.8, -1), da, 240, 36, .6)
    # đèn ông sao trên que tre
    P = Part('PROP', (-11.9, 50.6, 15.6))
    P.add(fix, tube([(-11.9, 40, 14.6), (-12.3, 51, 15.2), (-19.0, 73, 16.6)], [.72, .72, .6]), '#b98a4c', 110, 70, .3)
    c = A([-21.5, 85.5, 17.0])
    pts = [((13.0 if i % 2 == 0 else 5.4) * np.sin(i * np.pi / 5), (13.0 if i % 2 == 0 else 5.4) * np.cos(i * np.pi / 5)) for i in range(10)]
    Rd = rot('y', 0)

    def sao(P_):
        q = (P_ - c) @ Rd
        d = slab(pts, -3.4, 3.4)(q)
        r = np.hypot(q[:, 0], q[:, 1])
        return np.maximum(d, np.abs(q[:, 2]) - 3.6 * np.clip(1 - r / 14.5, 0, 1)) * .8
    sao.box = (c - [13.4, 13.4, 3.8], c + [13.4, 13.4, 3.8])

    def sc(V, N):
        q = V - c
        th = np.arctan2(q[:, 0], q[:, 1])
        m = np.abs(((th * 10 / (2 * np.pi)) + 0) % 2 - 1)       # nửa cánh đỏ, sống cánh vàng như giấy kiếng căng nan
        w = mix('#d8140e', '#ff9a1a', (m - .55) * 1.5)
        return np.where((np.hypot(q[:, 0], q[:, 1]) < 3.2)[:, None], hx('#ffd23c'), w)
    P.add('MAT_FIX_DEN', sao, sc, 1500, 96, 0.)
    for i in range(10):
        a, b = pts[i], pts[(i + 1) % 10]
        P.add(fix, cone(c + [a[0], a[1], 0], c + [b[0], b[1], 0], .42, .42), '#f4d58a', 36, 40, 0)
    P.add(fix, torus(c, 13.4, .62, axis=2), '#35a85a', 420, 90, 0)
    for i in range(20):
        a = 2 * np.pi * i / 20
        P.add(fix, ell(c + [14.4 * np.sin(a), 14.4 * np.cos(a), 0], (1.0, 1.0, .5)), '#ffd84a' if i % 2 else '#ff6f91', 28, 14, 0)
    for s in (-1, 1):
        P.add(fix, tube([c + [s * 7.4, -10.6, 0], c + [s * 8.2, -16, .4], c + [s * 7.4, -21.5, 0]], [.6, 1.1, .4]), '#e23b30', 80, 34, 0)
    R.kids.append(P)
    return [B, *legs, H, L, R, P]


def mats():
    v = lambda r, m=0., **k: {"pbrMetallicRoughness": {"roughnessFactor": r, "metallicFactor": m}, **k}
    t = lambda i, r, m=0.: {"pbrMetallicRoughness": {"roughnessFactor": r, "metallicFactor": m, "baseColorTexture": {"index": i}}}
    return {'MAT_CHU_AO': v(.62)} | {'MAT_FIX_RAN': t(0, .8), 'MAT_CHU_GAM': t(1, .45), 'MAT_CHU_DS': t(2, .7), 'MAT_FIX_TRONGM': t(3, .36, .6), 'MAT_FIX_TRONGT': t(4, .4, .6)} | {'MAT_FIX_VAI': v(.78), 'MAT_FIX_DA': v(.55), 'MAT_FIX_TOC': v(.42), 'MAT_FIX_VANG': v(.30, .75), 'MAT_FIX_BONG': v(.12),
                                                              'MAT_FIX_DEN': v(.5, 0., emissiveFactor=[.20, .03, .01])}


NHAN_VAT = {'co_gai': co_gai, 'lai_do': lai_do, 'dong_son': dong_son, 'em_be': em_be}


def xuat(ten, parts, out, giam=.74, hoa_van=None, vat_lieu=None, tay=(1., 1.)):
    """Ghi một nhân vật ra out/<ten>.glb; chỉ kèm vật liệu và ảnh hoa văn thật sự dùng.

    tay = (trái, phải): mức vung tay khi đi, 1 = vung hết, 0 = giữ nguyên (tay đang cầm đồ).
    """
    M, im = {**mats(), **(vat_lieu or {})}, {**anh(), **(hoa_van or {})}
    dung = list(dict.fromkeys(p[0] for q in parts for p in q.pieces))
    ten_anh = list(im)
    M2, giu = {}, []
    for m in dung:
        d = json.loads(json.dumps(M[m]))
        t = d.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if t:
            n = t['index'] if isinstance(t['index'], str) else ten_anh[t['index']]
            if n not in giu:
                giu.append(n)
            t['index'] = giu.index(n)
        M2[m] = d
    write_glb(os.path.join(out, ten + '.glb'), [('NV', parts, 0.)], M2, images={n: im[n] for n in giu} or None, extras={'tay': list(tay)})


if __name__ == '__main__':
    Part.GIAM = .74
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'models', 'nhan_vat')
    os.makedirs(out, exist_ok=True)
    TAY = {'co_gai': (1., .18), 'lai_do': (1., .12), 'dong_son': (.0, .0), 'em_be': (1., .15)}
    for n in sys.argv[2:] or NHAN_VAT:
        xuat(n, NHAN_VAT[n](), out, tay=TAY[n])
