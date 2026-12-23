"""Phương tiện đi giữa các tỉnh: tàu hoả (đầu máy + toa hở), xe ô tô mui trần, thuyền gỗ có buồm.

    python3 scripts/nhan_vat/xe_co.py [ra.glb] [TAU_DAU TAU_TOA O_TO THUYEN ...]

Đơn vị như nhan_vat.py (100 = chiều cao nhân vật), đầu xe hướng +z. MAT_CHU_* nhuộm màu người chơi trong travel3d.js.
Nút có khớp: BANH_* (quay quanh trục x), BUOM (buồm), CHO (chỗ nhân vật ngồi, chỉ là điểm neo).
"""
import io
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from sdf import A, Part, box, cone, cut, ell, half, hx, inter, moved, revolve, rot, shell, slab, torus, tube, union, write_glb
from nhan_vat import mix, quanh

NC, VANG = '#ffffff', '#e8b64a'


def banh(name, x, y, z, r, w, mam='#d9d4c8', lop='#1d1c1f', ray=False):
    """Bánh xe quay quanh trục x."""
    q = Part(name, (x, y, z))
    Rz = rot('z', 90)
    m = lambda f: moved(f, (x, y, z), Rz)
    if ray:     # bánh sắt có gờ và nan
        q.add('MAT_KIM', m(revolve([(0, -w * .35), (r * .3, -w * .35), (r * .34, -w * .15), (r * .78, -w * .15), (r * .8, -w * .5), (r, -w * .5), (r, w * .4), (r * .8, w * .4), (r * .78, w * .15), (r * .34, w * .15), (r * .3, w * .5), (0, w * .5)])), '#6a6d74', 260, 54, .5)
        for i in range(4):
            a = np.pi * i / 4
            q.add('MAT_SON', cone((x, y - np.cos(a) * r * .82, z - np.sin(a) * r * .82), (x, y + np.cos(a) * r * .82, z + np.sin(a) * r * .82), r * .09, r * .09), '#c33a2c', 40, 30, 0)
        q.add('MAT_KIM', m(ell((0, w * .5, 0), (r * .22, w * .25, r * .22))), VANG, 60, 20, 0)
    else:
        q.add('MAT_SON', m(revolve([(r * .60, -w / 2), (r * .92, -w / 2), (r, -w * .32), (r, w * .32), (r * .92, w / 2), (r * .60, w / 2)], r=.3)), lop, 420, 60, .5)
        q.add('MAT_KIM', m(revolve([(0, -w * .34), (r * .62, -w * .34), (r * .62, w * .34), (r * .42, w * .20), (r * .2, w * .36), (0, w * .42)])), mam, 200, 44, .4)
        s = 1 if x > 0 else -1
        for i in range(6):
            a = 2 * np.pi * i / 6
            q.add('MAT_SON', ell((x + s * w * .30, y + np.cos(a) * r * .46, z + np.sin(a) * r * .46), (.5, 1.0, 1.0)), '#2a2a2e', 24, 14, 0)
    return q


def kinh(p, f, tris=200, res=60):
    p.add('MAT_KINH', f, '#bfe3ee', tris, res, 0)


def den(p, c, r=3.2, d=(0, 0, 1)):
    p.add('MAT_KIM', ell(c, (r * 1.15, r * 1.15, r * .8)), '#e7e3da', 120, 30, .2)
    p.add('MAT_DEN', ell(A(c) + A(d) * r * .35, (r * .86, r * .86, r * .62)), '#fff1c4', 110, 26, 0)


def tau_dau():
    """Đầu máy hơi nước tròn trịa kiểu đồ chơi, sơn màu người chơi, viền vàng, cờ đỏ sao vàng trước mũi."""
    B = Part('BODY', (0, 0, 0))
    chu, son, kim = 'MAT_CHU', 'MAT_SON', 'MAT_KIM'
    B.add(son, box((0, 16, 0), (17, 3.2, 62), 1.6), '#2a2b30', 220, 90, .8)
    B.add(kim, box((0, 19.6, 0), (17.6, .7, 62.4), .5), VANG, 120, 90, .3)
    R = rot('x', 90)
    noi = moved(revolve([(0, -34), (14.6, -34), (14.6, 34), (13.2, 37), (0, 37.6)], r=.6), (0, 36, 16), R)      # nồi hơi nằm dọc trục z
    B.add(chu, noi, NC, 700, 96, .9)
    for z in (-6, 12, 30, 45):
        B.add(kim, moved(torus((0, 0, 0), 14.9, .85), (0, 36, z), R), VANG, 220, 70, .2)
    B.add(son, moved(revolve([(0, 0), (12.4, 0), (12.0, 2.2), (0, 3.0)]), (0, 36, 53.4), R), '#2d2f36', 200, 60, .4)
    B.add(kim, ell((0, 36, 56.8), (2.6, 2.6, 1.6)), VANG, 70, 22, 0)
    B.add(son, moved(ell((0, 0, 0), (13.2, 3.0, 13.2)), (0, 44, 53.0), R), '#d8261c', 10, 10, 0) if 0 else None
    # ống khói, vòm hơi, còi
    B.add(son, revolve([(0, 48), (4.6, 48), (4.2, 56), (5.0, 63), (8.2, 68), (8.4, 70.5), (6.6, 71), (5.6, 68), (0, 66)], (0, 0, 40)), '#2a2b30', 420, 70, .5)
    B.add(kim, torus((0, 69.6, 40), 7.9, .9), VANG, 160, 46, .1)
    B.add(kim, revolve([(0, 46), (7.4, 47), (6.6, 52), (6.4, 56), (3.6, 59.6), (0, 60.4)], (0, 0, 18)), VANG, 320, 54, .3)
    B.add(kim, union(cone((5.6, 48, 1), (5.6, 58, 1), 1.0, 1.0), ell((5.6, 59, 1), (1.7, 1.4, 1.7))), '#f3dc9a', 90, 34, .2)
    # buồng lái có mái cong, cửa sổ tròn
    ca = inter(box((0, 45, -36), (16.6, 27, 17), 2.2), ell((0, 57.2, -36), (22.2, 17.9, 61))) if 0 else box((0, 42.5, -36), (16.6, 22.5, 17), 2.2)
    ca = cut(ca, box((0, 52, -36), (30, 8.6, 10.5), 3.0), box((0, 53, -20), (11.5, 7.6, 12), 3.0), box((0, 46, -52), (11.0, 18, 14), 2.0), box((0, 46, -36), (14.0, 21, 14.4), 1.2), k=.6)
    B.add(chu, ca, NC, 1300, 90, .9)
    for s in (-1, 1):
        B.add(kim, shell(inter(box((s * 16.8, 52, -36), (.6, 9.3, 11.2), .5), half(0, -1, -99)), .0) if 0 else box((s * 16.9, 42.6, -36), (.5, .7, 11), .4), VANG, 40, 40, 0)
        B.add(kim, box((s * 16.9, 27, -36), (.4, .6, 14), .3), VANG, 40, 40, 0)
    B.add(son, inter(cut(ell((0, 58, -36), (22.5, 18.5, 60)), ell((0, 56.2, -36), (22, 17.4, 62))), box((0, 75, -36), (20.6, 9, 22), 1.4)), '#30323a', 700, 80, .5)
    # gầm, thanh truyền, cản trước hình lưỡi cày
    for s in (-1, 1):
        B.add(kim, box((s * 19.6, 12.6, 2), (.8, 1.3, 27), .6), '#dcd8cf', 60, 60, .2)
        B.add(son, box((s * 15.8, 21.6, 30), (2.6, 1.0, 28), .8), '#8c2a20', 80, 60, .4)
    for i in range(-3, 4):
        B.add(son, cone((i * 4.6, 17, 62), (i * 5.6, 3.4, 72 - abs(i) * 2.0), 1.15, 1.15), '#c8322a', 44, 36, .3)
    B.add(son, box((0, 17, 63), (17.6, 3.2, 1.6), 1.2), '#c8322a', 110, 50, .3)
    for s in (-1, 1):
        B.add(kim, cone((s * 11.5, 17, 64), (s * 11.5, 17, 68.6), 2.4, 2.9), '#dcd8cf', 80, 26, .2)
    den(B, (0, 55.4, 51), 4.2)
    # cờ đỏ sao vàng: đĩa tròn trước nồi hơi
    B.raw('MAT_CO', *dia((0, 36, 59.2), 9.4), '#ffffff', 0, uv=diauv(33))
    for s in (-1, 1):   # cờ nhỏ hai bên
        B.add(kim, cone((s * 14, 19, 60), (s * 15.5, 36, 62), .5, .4), VANG, 40, 30, 0)
        B.vai('MAT_CO', lambda u, v, s=s: np.stack([s * 15.2 + 0 * u, 35.5 - 7 * v, 61.6 - 5.4 * (u + 1) + .0 * v], 1) + np.stack([1.1 * np.sin(u * 3 + 1), 0 * u, 0 * u], 1), 6, 3, '#ffffff', .12, 0, uv=True)
    W = []
    for i, (z, r) in enumerate(((-34, 11.5), (-10, 11.5), (14, 11.5), (40, 7.6))):
        for s in (-1, 1):
            W.append(banh(f'BANH_{2 * i + (s > 0)}', s * 17.0, r + .2, z, r, 3.6, ray=True))
    return [B, *W, neo('CHO', (0, 24, -38)), neo('KHOI', (0, 72, 40))]


def neo(n, p):
    q = Part(n, p)
    e = .01
    q.raw('MAT_KIM', A(p) + A([[0, 0, 0], [e, 0, 0], [0, e, 0]]), [[0, 0, 1]] * 3, [[0, 1, 2]], '#ffffff')
    return q


def dia(c, r, n=32):
    g = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    V = np.concatenate([[c], np.stack([c[0] + r * np.sin(g), c[1] + r * np.cos(g), 0 * g + c[2]], 1)])
    return V, np.tile([0, 0, 1.], (n + 1, 1)), [[0, (i + 1) % n + 1, i + 1] for i in range(n)]


def diauv(n):
    g = np.linspace(0, 2 * np.pi, n)[:-1]
    return np.concatenate([[[.5, .5]], np.stack([.5 + .33 * np.sin(g), .5 - .5 * np.cos(g)], 1)])


def tau_toa():
    """Toa hở hai bên có mái, ghế gỗ, lan can."""
    B = Part('BODY', (0, 0, 0))
    chu, son, kim = 'MAT_CHU', 'MAT_SON', 'MAT_KIM'
    B.add(son, box((0, 15, 0), (16, 2.4, 47), 1.2), '#2a2b30', 160, 80, .8)
    thung = cut(box((0, 28, 0), (17.4, 11.5, 45), 2.4), box((0, 33, 0), (15.4, 13, 43), 1.6), k=.5)
    B.add(chu, thung, NC, 800, 92, .9)
    B.add(kim, cut(box((0, 38.8, 0), (18.0, 1.0, 45.6), .8), box((0, 38.8, 0), (15.2, 4, 42.8), .8)), VANG, 260, 92, .2)
    B.add(kim, cut(box((0, 24, 0), (17.8, .5, 45.4), .3), box((0, 24, 0), (17.0, 4, 44.6), .3)), VANG, 200, 92, .0)
    for s in (-1, 1):
        B.raw('MAT_CHUHIEU', *bang((s * 17.62, 31.2, 0), 33, 4.6, s), '#ffffff', 0, uv=A([[0, 1], [1, 1], [1, 0], [0, 0]], float))
    B.add('MAT_GO', box((0, 21.2, 0), (15.6, 1.0, 43.4), .3), lambda V, N: mix('#8a5a34', '#b98350', .5 + .5 * np.sin(V[:, 0] * 2.6)), 120, 70, .5)
    B.add('MAT_GO', union(box((0, 28.6, -7), (14.0, 1.4, 8), .8), box((0, 37.5, -15.4), (14.0, 9.6, 1.3), .8)), '#c98f55', 240, 60, .6)
    B.add('MAT_VAI', union(box((0, 30.4, -6.6), (12.6, 1.2, 7), 1.0), box((0, 38.0, -13.6), (12.6, 7.4, 1.0), .9)), '#a8322a', 160, 50, .5)
    # hành lí: vali, sọt chè
    B.add('MAT_GO', box((-7, 27.4, 27), (6.4, 5.4, 9.5), 1.0), '#a86a38', 140, 44, .6)
    B.add('MAT_VAI', revolve([(0, 22), (6.0, 22), (7.4, 31), (6.4, 31), (5.4, 24), (0, 24)], (8.0, 0, 28)), '#d2a55e', 220, 44, .6)
    B.add('MAT_VAI', ell((8.0, 30.6, 28), (5.6, 3.6, 5.6)), lambda V, N: mix('#3f7d3c', '#83b85a', .5 + .5 * np.sin(V[:, 0] * 3) * np.sin(V[:, 2] * 3)), 160, 40, .4)
    # hai vòm đồng treo đèn lồng, không có mái để nhìn từ trên thấy người ngồi
    for z in (-42.5, 42.5):
        g = np.linspace(0, np.pi, 15)
        B.add(kim, union(tube(np.stack([15.8 * np.cos(g), 66 + 13 * np.sin(g), 0 * g + z], 1), .95), cone((15.8, 38, z), (15.8, 66, z), .95, .95), cone((-15.8, 38, z), (-15.8, 66, z), .95, .95)), VANG, 420, 80, .1)
        for x, y in ((-8.6, 0), (0, 2.6), (8.6, 0)):
            B.add('MAT_DEN2', ell((x, 65.4 + y, z), (2.9, 3.4, 2.9)), '#ff4a2a' if x == 0 else '#ffb13a', 90, 22, 0)
            B.add(kim, union(cone((x, 68.4 + y, z), (x, 66 + 13 * np.sqrt(1 - (x / 15.8) ** 2), z), .25, .25), ell((x, 68.6 + y, z), (1.4, .6, 1.4)), ell((x, 62.2 + y, z), (1.4, .6, 1.4))), VANG, 60, 30, 0)
    B.add(kim, cone((0, 13.4, 44), (0, 13.4, 56), 1.4, 1.4), '#8a8d94', 50, 40, .2)
    W = []
    for i, z in enumerate((-33, -17, 17, 33)):
        for s in (-1, 1):
            W.append(banh(f'BANH_{2 * i + (s > 0)}', s * 15.4, 7.6, z, 7.4, 3.2, ray=True))
    return [B, *W, neo('CHO', (0, 31.4, -6))]


def bang(c, w, h, s):
    c = A(c, float)
    V = c + A([[0, -h, s * w], [0, -h, -s * w], [0, h, -s * w], [0, h, s * w]])
    return V, np.tile([s, 0, 0.], (4, 1)), [[0, 1, 2], [0, 2, 3]]


def o_to():
    """Xe mui trần leo đèo: đầu tròn, lưới tản nhiệt, kính gập, bánh dự phòng, giá chở ba lô và nón."""
    B = Part('BODY', (0, 0, 0))
    chu, son, kim = 'MAT_CHU', 'MAT_SON', 'MAT_KIM'
    than = union(box((0, 26, -2), (19.5, 9.5, 48), 5), box((0, 31, 30), (15.8, 8.5, 17), 6), k=6)
    khoang = box((0, 38, -13), (15.6, 15.5, 25), 4)
    hoc = [moved(revolve([(0, -9), (14.2, -9), (14.2, 9), (0, 9)]), (s * 20, 14, z), rot('z', 90)) for s in (-1, 1) for z in (32, -32)]
    B.add(chu, cut(than, khoang, *hoc, k=1.6), NC, 2600, 110, .9)
    B.add(son, cut(box((0, 17.0, 0), (18.6, 2.6, 46), 1.6), *hoc), '#26272c', 300, 90, .8)
    for s in (-1, 1):   # chắn bùn
        for z in (32, -32):
            cb = inter(cut(moved(revolve([(0, -4.4), (16.6, -4.4), (16.6, 4.4), (0, 4.4)], r=.8), (s * 18.6, 14, z), rot('z', 90)), moved(revolve([(0, -9), (14.0, -9), (14.0, 9), (0, 9)]), (s * 19, 14, z), rot('z', 90)), k=.4), half(1, -1, 13.0))
            B.add(chu, cb, NC, 420, 64, .7)
        B.add(son, box((s * 20.4, 15.0, 0), (3.2, 1.0, 17), .8), '#33343a', 90, 50, .4)
        den(B, (s * 11.4, 31.5, 46.2), 4.2)
        B.add('MAT_DEN2', ell((s * 15.6, 27, -50), (2.2, 2.0, 1.0)), '#ff3a24', 60, 20, 0)
        B.add(kim, union(cone((s * 17.2, 41, 11), (s * 22.6, 45.5, 9), .55, .55), ell((s * 23.4, 46.6, 9), (2.7, 2.1, .9))), '#e7e3da', 120, 34, .1)
    for i in range(-3, 4):  # lưới tản nhiệt
        B.add(kim, cone((i * 2.1, 25, 47.6 - abs(i) * .25), (i * 2.1, 36, 47.0 - abs(i) * .25), .72, .72), '#f2efe6', 40, 30, .1)
    B.add(son, box((0, 30.5, 46.0), (8.2, 6.6, 1.0), 1.0), '#1f2024', 80, 40, .1)
    B.add(kim, box((0, 19.2, 51.0), (18.8, 2.5, 1.8), 1.6), '#e7e3da', 160, 60, .3)
    B.add(kim, box((0, 19.2, -51.0), (18.8, 2.4, 1.6), 1.5), '#e7e3da', 140, 60, .3)
    B.raw('MAT_BIEN', *dang((0, 19.4, 53.1), 7.4, 2.0), '#ffffff', 0, uv=A([[0, 1], [1, 1], [1, 0], [0, 0]], float))
    # kính chắn gió
    Rk = rot('x', -16)
    kh = moved(cut(box((0, 0, 0), (16.2, 8.6, .9), .8), box((0, 0, 0), (14.4, 6.9, 4), .8)), (0, 47.0, 10.4), Rk)
    B.add(kim, kh, '#e7e3da', 240, 70, .2)
    B.raw('MAT_KINH', *(lambda V, N, T: (V @ Rk.T + A([0, 47.0, 10.4]), N @ Rk.T, T))(*dang((0, 0, 0), 14.5, 7.0)), '#cfeaf2')
    # ghế, vô lăng
    B.add(son, union(box((0, 25.6, -12), (14.4, 3.2, 8.4), 2.2), box((0, 34.5, -21.4), (14.4, 9.6, 2.6), 2.2), k=2), '#c98a4e', 420, 64, .7)
    B.add(son, union(box((0, 25.2, -31), (14.4, 2.6, 5.4), 2.0), box((0, 33.5, -37.0), (14.4, 8.6, 2.0), 1.8), k=1), '#b87a42', 260, 60, .6)
    B.add(son, moved(torus((0, 0, 0), 5.0, .8), (0, 39.2, 3.6), rot('x', 62)), '#26272c', 160, 40, .2)
    B.add(kim, cone((0, 38.8, 3.8), (0, 34, 9), .8, .9), '#8a8d94', 40, 24, .2)
    # hành lí sau xe
    B.add(kim, cut(box((0, 38.4, -45.5), (14.4, .8, 6.4), .6), box((0, 38.4, -45.5), (12.8, 3, 4.8), .4)), '#e7e3da', 120, 50, .2)
    B.add('MAT_GO', box((-5.6, 44.4, -45.4), (7.4, 5.4, 5.2), 1.0), '#a86a38', 160, 44, .6)
    for z in (-3.4, 3.4):
        B.add(son, cut(box((-5.6 + z, 44.4, -45.4), (.8, 5.7, 5.5), .3), box((-5.6 + z, 44.4, -45.4), (4, 5.2, 5.0), .3)), '#5e3a20', 90, 40, 0)
    B.add('MAT_VAI', union(ell((7.4, 44.2, -45.2), (5.6, 6.0, 5.2)), ell((7.4, 43.0, -40.4), (3.8, 3.8, 2.2)), k=1.4), '#4f7a52', 260, 44, .6)
    B.add('MAT_VAI', moved(revolve([(0, 8.0), (10.4, 0), (10.2, -.5), (0, 7.2)]), (4.8, 48.6, -46.4), rot('z', -14) @ rot('x', -12)), '#ecd6a2', 220, 50, .3)
    # bánh dự phòng
    W = [banh(f'BANH_{i}', s * 18.4, 11.6, z, 11.4, 7.6) for i, (s, z) in enumerate(((-1, 32), (1, 32), (-1, -32), (1, -32)))]
    dp = banh('DU_PHONG', 0, 0, 0, 9.4, 5.0)
    for q in dp.pieces:
        q[1] = q[1] @ rot('y', 90).T + A([0, 29, -54.4])
        q[2] = q[2] @ rot('y', 90).T
        f0 = q[5]
        q[5] = moved(f0, (0, 29, -54.4), rot('y', 90))
        B.pieces.append(q)
    return [B, *W, neo('CHO', (0, 28.6, -12)), neo('KHOI', (12, 14, -54))]


def dang(c, w, h):
    c = A(c, float)
    return c + A([[-w, -h, 0], [w, -h, 0], [w, h, 0], [-w, h, 0]]), np.tile([0, 0, 1.], (4, 1)), [[0, 1, 2], [0, 2, 3]]


def thuyen():
    """Thuyền gỗ miền sông nước: thân ghép ván, mắt thuyền ở mũi, khoang chở trái cây, buồm cánh dơi màu người chơi."""
    B = Part('BODY', (0, 0, 0))
    son, kim = 'MAT_SON', 'MAT_KIM'
    L = 66.

    def vo(u, v, d=0.):     # u: -1 mạn trái .. 1 mạn phải (qua đáy), v: 0 đuôi .. 1 mũi
        t = v * 2 - 1
        rong = (21.5 - d) * np.clip(1 - np.abs(t) ** 2.6, 0, 1) ** .62 + .8
        mep = 21 + 15 * np.clip(t, 0, 1) ** 2.4 + 9 * np.clip(-t, 0, 1) ** 2.6
        day = 2.5 + d + 21 * np.clip(np.abs(t) - .35, 0, 1) ** 1.9 * 1.4
        a = np.abs(u)
        x = np.sign(u) * rong * np.sin(np.minimum(a * 1.18, 1) * np.pi / 2) ** .75
        y = day + (mep - day) * np.clip((a - .30) / .70, 0, 1) ** 1.25
        return np.stack([x, y, t * L * (1 + .04 * np.clip(a, 0, 1) * (t > 0))], 1)

    def go(V, N):
        k = np.floor(V[:, 1] / 3.1)
        return mix('#7c4a26', '#a8693a', .5 + .5 * np.sin(k * 2.4) * .8 + .12 * np.sin(V[:, 2] * .8 + k)) * np.where(np.abs(V[:, 1] / 3.1 - k - .04) < .06, .55, 1.)[:, None]
    B.vai('MAT_GO', lambda u, v: vo(u, v), 21, 29, go, .9, .7)
    for s in (-1, 1):   # mạn thuyền viền màu người chơi, chỉ vàng, mắt thuyền
        t = np.linspace(.0, 1., 22)
        q = vo(np.full(22, s * 1.0), t)
        B.add('MAT_CHU', tube(q + [0, .7, 0], 1.5), NC, 420, 110, .3)
        e = vo(A([s * .84]), A([.90]))[0]
        n = A([s * .82, 0, .57])
        Rm = rot('y', np.degrees(np.arctan2(n[0], n[2])))
        for r, c, o in ((4.4, '#fdfaf0', .6), (2.5, '#15110e', 1.2), (.9, '#ffffff', 1.7)):
            B.add(son, moved(ell((0, 0, 0), (r * 1.25, r * .86, .9)), e + n * o + A([0, .4 if r < 1 else 0, 0]) + (A([0, .9, 0]) if r < 1 else 0), Rm), c, 90, 24, 0)
    B.vai('MAT_GO', lambda u, v: np.stack([vo(np.full(len(v), .62), v * .86 + .07)[:, 0] * u, 11.5 + 9 * np.abs(v - .5) ** 3 * 4, vo(u * 0 + .62, v * .86 + .07)[:, 2]], 1), 5, 21, lambda V, N: mix('#a87443', '#cf9d62', .5 + .5 * np.sin(np.floor(V[:, 0] / 3.6) * 2.2)), .5, .6)
    for z in (-34, -12, 24, 42):    # thanh ngang
        w = vo(A([.93]), A([z / L / 2 + .5]))[0]
        B.add('MAT_GO', box((0, w[1] - 2, z), (abs(w[0]) - .5, 1.3, 2.2), .6), '#8a5630', 90, 50, .4)
    # sọt trái cây ở mũi
    B.add('MAT_VAI', revolve([(0, 12), (8.4, 12), (10.2, 20.6), (9.0, 20.6), (7.6, 14), (0, 14)], (0, 0, 33)), lambda V, N: mix('#8f6a3a', '#d9b26a', .5 + .5 * np.sin(np.arctan2(V[:, 0], V[:, 2] - 33) * 18) * np.sign(np.sin(V[:, 1] * 2.2))), 360, 54, .6)
    rng = np.random.default_rng(3)
    for i in range(11):
        a, r = rng.uniform(0, 6.28), rng.uniform(0, 5.6)
        c, k = [('#e8792a', 2.9), ('#d8352a', 2.6), ('#f0c23a', 3.0), ('#7fae3c', 3.1)][i % 4]
        B.add(son, ell((r * np.cos(a), 20.4 + (6 - r) * .38 + .4 * (i % 3), 33 + r * np.sin(a)), k), c, 70, 20, .3)
    B.add('MAT_VAI', tube([(0, 24.5, 33), (1.0, 28.5, 32.4), (2.8, 31, 31.4)], [.5, .4, .3]), '#4c8f45', 40, 26, 0)
    # cột và buồm cánh dơi (nút riêng để phồng, lắc)
    Bu = Part('BUOM', (0, 14, 6))
    Bu.add('MAT_GO', cone((0, 12, 6), (0, 128, 3), 1.9, 1.1), '#7a4a28', 160, 110, .4)
    n = 6

    def buom(u, v):
        y = 48 + 72 * v
        sau, truoc = -(35 - 15 * v ** 1.6), 15 - 9 * v ** 1.3
        z = sau + (truoc - sau) * (u + 1) / 2 + 4
        k = v * n
        rang = 1.5 * np.abs(np.sin(np.pi * k)) * (u < -.9)
        return np.stack([4.2 * np.clip(np.sin(np.pi * (u + 1) / 2), 1e-6, 1) ** .8 * (1 - .3 * v) + .8 * np.abs(np.sin(np.pi * k)) + 2.4, y + 7.5 * (1 - (u + 1) / 2) * v, z + rang * 2.2], 1)
    Bu.vai('MAT_CHU', buom, 11, 25, lambda V, N: hx(NC) * (.86 + .14 * np.cos((V[:, 1] - 48) / 12 * 2 * np.pi))[:, None], .3, .4)
    for i in range(n + 1):
        q = buom(np.linspace(-1, 1, 7), np.full(7, i / n))
        Bu.add('MAT_GO', tube(q + [.5, 0, 0], .72), '#8a5a30', 90, 70, 0)
    Bu.raw('MAT_CO', *(lambda P, N, T: (P, N, T))(*_co(buom)), '#ffffff', 0, uv=A([[0, 1], [1, 1], [1, 0], [0, 0]], float)) if 0 else None
    Bu.vai('MAT_CO', lambda u, v: np.stack([1.6 * np.sin((u + 1) * 2.4) * (u + 1) / 2, 129 - 8.6 * v, 2.6 - 6.6 * (u + 1)], 1), 8, 3, '#ffffff', .12, 0, uv=True)
    Bu.add(kim, ell((0, 129.5, 3), 1.7), VANG, 50, 18, 0)
    # đèn bão đuôi thuyền
    B.add(kim, tube([(0, 27, -58), (0, 42, -61), (0, 45.5, -56)], .7), '#8a8d94', 60, 40, .1)
    B.add('MAT_DEN', ell((0, 40.4, -56), (2.6, 3.4, 2.6)), '#ffd98a', 90, 24, 0)
    B.add(kim, union(ell((0, 44, -56), (2.4, .8, 2.4)), ell((0, 37, -56), (2.4, .8, 2.4))), '#8a5a30', 80, 26, 0)
    # chỗ ngồi giữa thuyền
    B.add('MAT_GO', box((0, 21.4, -26), (13.6, 1.4, 6.4), .8), '#c98f55', 110, 40, .4)
    return [B, Bu, neo('CHO', (0, 22.6, -26))]


def _co(f):
    return dang((0, 0, 0), 1, 1)


def anh():
    out = {}
    fp = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

    def luu(n, im, q=84):
        b = io.BytesIO()
        im.save(b, 'WEBP', quality=q, method=6)
        out[n] = b.getvalue()
    im = Image.new('RGB', (192, 128), '#d9251c')
    d = ImageDraw.Draw(im)
    cx, cy, R = 96, 64, 38
    d.polygon([(cx + (R if i % 2 == 0 else R * .382) * np.sin(i * np.pi / 5), cy - (R if i % 2 == 0 else R * .382) * np.cos(i * np.pi / 5)) for i in range(10)], fill='#ffde2e')
    luu('co', im, 90)
    im = Image.new('RGB', (512, 72), '#f8efd8')
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, 508, 68), outline='#b98a2e', width=4)
    f = ImageFont.truetype(fp, 34)
    d.text((256, 36), 'THỐNG NHẤT · BẮC – NAM', font=f, fill='#8c1f17', anchor='mm')
    luu('chu_hieu', im)
    im = Image.new('RGB', (192, 52), '#fbfbf6')
    d = ImageDraw.Draw(im)
    d.rectangle((2, 2, 189, 49), outline='#202020', width=3)
    d.text((96, 27), 'DU KÝ', font=ImageFont.truetype(fp, 30), fill='#16181c', anchor='mm')
    luu('bien', im)
    return out


def mats():
    v = lambda r, m=0., **k: {"pbrMetallicRoughness": {"roughnessFactor": r, "metallicFactor": m}, **k}
    t = lambda i, r: {"pbrMetallicRoughness": {"roughnessFactor": r, "metallicFactor": 0, "baseColorTexture": {"index": i}}}
    return {'MAT_CHU': v(.34), 'MAT_SON': v(.5), 'MAT_KIM': v(.28, .8), 'MAT_GO': v(.62), 'MAT_VAI': v(.8), 'MAT_CO': {**t(0, .7), "doubleSided": True}, 'MAT_CHUHIEU': t(1, .6), 'MAT_BIEN': t(2, .5),
            'MAT_DEN': v(.3, 0., emissiveFactor=[.5, .38, .16]), 'MAT_DEN2': v(.35, 0., emissiveFactor=[.35, .05, .02]),
            'MAT_KINH': {**v(.05), "alphaMode": "BLEND", "doubleSided": True, "pbrMetallicRoughness": {"roughnessFactor": .05, "metallicFactor": 0., "baseColorFactor": [1, 1, 1, .28]}}}


if __name__ == '__main__':
    Part.GIAM = .72
    out = sys.argv[1] if len(sys.argv) > 1 else 'xe_co.glb'
    fn = {'TAU_DAU': tau_dau, 'TAU_TOA': tau_toa, 'O_TO': o_to, 'THUYEN': thuyen}
    write_glb(out, [(n, fn[n](), None if n == 'THUYEN' else 0.) for n in (sys.argv[2:] or fn)], mats(), images=anh())
