"""Bước 3: vẽ ảnh phủ sa bàn từ số liệu thật.

Xuất (public/assets):
  sa_ban_mau_4096.webp / _2048.webp   màu
  sa_ban_phap_2048.webp               bản đồ pháp tuyến (Oy hướng lên trời)
  sa_ban_phu_1024.webp                R = độ nước, G = độ nhám, B = đèn thành phố
Dải 1/32 cuối ảnh là vân lớp đất đá dùng cho vách tỉnh.
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import geo

S = 4096
BAND = 128                       # dải vách = S/32
ROWS = S - BAND                  # phần bản đồ
W = geo.WORK
OUT = os.path.join(geo.REPO, "public", "assets")
FONTS = os.path.join(geo.REPO, "art", "fonts")
rng = np.random.default_rng(20261223)
PX = geo.SPAN / S



def g(a, s):
    return ndi.gaussian_filter(a.astype(np.float32), s)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lut(v, stops):
    xs = [s[0] for s in stops]
    return np.stack([np.interp(v, xs, [s[1][k] for s in stops]) for k in range(3)], -1).astype(np.float32)


def fbm(sizes, seed):
    r = np.random.default_rng(seed)
    out = np.zeros((S, S), np.float32)
    tot = 0
    for n, w in sizes:
        im = Image.fromarray(r.random((n, n), dtype=np.float32), "F").resize((S, S), Image.BICUBIC)
        out += np.asarray(im) * w
        tot += w
    out /= tot
    return (out - out.mean()) / (out.std() + 1e-6)


def relief(e):
    """Độ cao (m) -> độ cao trên bàn (đơn vị bàn). Dùng chung cho lưới và pháp tuyến."""
    return 0.62 * (np.clip(e, 0, None) / 3000.0) ** 0.80


def cells(step, seed):
    """Mã ô ngẫu nhiên kiểu thửa ruộng."""
    r = np.random.default_rng(seed)
    n = S // step
    gx, gy = np.meshgrid(np.arange(n), np.arange(n))
    pts = np.stack([(gx + r.random((n, n))) * step, (gy + r.random((n, n))) * step], -1).reshape(-1, 2)
    t = cKDTree(pts)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    d, i = t.query(np.stack([xx.ravel(), yy.ravel()], 1), k=2, workers=-1)
    val = r.random(len(pts)).astype(np.float32)[i[:, 0]].reshape(S, S)
    edge = (d[:, 1] - d[:, 0]).astype(np.float32).reshape(S, S)
    return val, edge


def islet_rings():
    out = []
    for key, ((tx, tz), bw, bd) in geo.INSET.items():
        rings = [np.array(r, float) for r in geo.MAP["islands"][key] if len(r) >= 3]
        allp = np.concatenate(rings)
        mn, mx = allp.min(0), allp.max(0)
        sc = min(bw / (mx[0] - mn[0]), bd / (mx[1] - mn[1]))
        c = (mn + mx) / 2
        for r in rings:
            q = (r - c) * sc
            out.append((key, np.stack([tx + q[:, 0] * geo.CA - q[:, 1] * geo.SA, tz + q[:, 0] * geo.SA + q[:, 1] * geo.CA], 1)))
    return out


def label(img, text, wx, wz, size, fill, track=0.0, angle=45, font="BeVietnamPro-BoldItalic.ttf", stroke=(8, 34, 56, 150), sw=3):
    f = ImageFont.truetype(os.path.join(FONTS, font), size)
    lines = text.split("\n")
    pad = size
    ws = [sum(f.getlength(ch) + track * size for ch in ln) - track * size for ln in lines]
    im = Image.new("RGBA", (int(max(ws) + pad * 2), int(size * 1.35 * len(lines) + pad * 2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, ln in enumerate(lines):
        x = (im.width - ws[k]) / 2
        for ch in ln:
            d.text((x, pad + k * size * 1.35), ch, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
            x += f.getlength(ch) + track * size
    im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    px, py = geo.world_to_px(wx, wz, S)
    img.alpha_composite(im, (int(px - im.width / 2), int(py - im.height / 2)))


def main():
    z = np.load(os.path.join(W, "mat_na.npz"))
    sea, lake, lab, foreign, river, border, island = (z[k] for k in ("sea", "lake", "label", "foreign", "river", "border", "island"))
    dem = np.load(os.path.join(W, "dem.npy"))
    phu = np.load(os.path.join(W, "phu.npy"), mmap_mode="r")
    vn = lab > 0
    land = vn | (foreign > 0) | island
    land &= ~(sea & ~vn)
    frac = lambda i, s=0.8: g(np.asarray(phu[i]) / 255.0, s)
    tree, grass, crop, built, bare, wet = frac(0), frac(2) + frac(1), frac(3), frac(4, 1.2), frac(5), frac(8) + frac(9)
    lon, lat = geo.grid_lonlat(S)

    # ---- độ cao ----
    e = np.where(land, np.maximum(dem, 0), 0).astype(np.float32)
    es = g(e, 1.3)
    h = relief(es)
    valley = g(h, 14) - h
    ao = np.clip(1 - valley * 4.2, 0.66, 1.16)
    gy, gx = np.gradient(h, PX)
    slope = np.hypot(gx, gy)

    # ---- màu đất ----
    n1 = fbm([(24, .4), (60, .3), (160, .3)], 1)
    n2 = fbm([(300, .5), (700, .5)], 2)
    forest = lut(e + n1 * 90, [(0, (92, 142, 66)), (300, (74, 126, 60)), (900, (58, 106, 58)), (1700, (66, 104, 66)), (2400, (112, 126, 88)), (3100, (176, 170, 146))])
    val, edge = cells(11, 5)
    paddy = lut(val, [(0, (150, 184, 78)), (.35, (174, 198, 86)), (.6, (204, 200, 96)), (.8, (222, 194, 92)), (1, (130, 170, 74))])
    paddy *= (0.90 + 0.10 * smooth(edge, 0.3, 1.8))[..., None]
    val2, edge2 = cells(15, 6)
    bazan = lut(val2, [(0, (118, 140, 66)), (.4, (170, 112, 66)), (.7, (188, 124, 72)), (1, (96, 128, 62))])
    bazan *= (0.92 + 0.08 * smooth(edge2, 0.3, 2))[..., None]
    hi = (smooth(e, 280, 480) * (1 - smooth(e, 1000, 1500)) * smooth(lon, 107.2, 107.7) * smooth(15.0 - lat, 0, .5) * smooth(lat, 11.2, 11.6))[..., None]
    field = paddy * (1 - hi) + bazan * hi
    meadow = lut(e + n1 * 120, [(0, (160, 182, 92)), (600, (150, 168, 88)), (1600, (162, 160, 100)), (2600, (186, 176, 140))])
    town = np.array([226, 178, 142], np.float32) * (0.93 + 0.10 * (val2 > .5))[..., None]
    sand = np.array([238, 218, 164], np.float32)
    mang = np.array([70, 138, 104], np.float32)
    ws = np.stack([tree, grass * 1.1, crop * 1.05, built * 1.5, bare, wet], -1)
    ws = np.maximum(ws, 1e-3) ** 1.35
    ws /= ws.sum(-1, keepdims=True)
    col = forest * ws[..., :1] + meadow * ws[..., 1:2] + field * ws[..., 2:3] + town * ws[..., 3:4] + sand * ws[..., 4:5] + mang * ws[..., 5:6]
    col *= (1 + n2 * 0.030 + n1 * 0.018)[..., None]
    rock = smooth(slope, 0.9, 2.2)[..., None] * 0.35
    col = col * (1 - rock) + np.array([142, 138, 112], np.float32) * rock
    nw = (-gx - gy) * 0.7071
    col *= (ao * (1 + np.clip(nw * 0.13, -0.24, 0.20)))[..., None]

    dsea = ndi.distance_transform_edt(~sea).astype(np.float32)
    beach = (smooth(6.5 - dsea, 0, 4) * (es < 60))[..., None] * 0.8
    col = col * (1 - beach) + sand * beach

    # nước trong đất: sông chính, hồ, kênh
    wfrac = g(np.asarray(phu[7]) / 255.0, 0.9)
    inl = np.clip(smooth(wfrac, 0.30, 0.75) * (dsea > 1) + g(river / 255.0, 1.1) * 0.95, 0, 1) * (land & ~sea)
    bank = np.clip(g(inl, 3) - inl, 0, 1)[..., None]
    col = col * (1 - bank * 0.35)
    wcol = np.array([66, 142, 168], np.float32)
    wcol = np.where((smooth(70 - dsea, 0, 40) * (es < 8))[..., None] > .5, np.array([112, 196, 188], np.float32), wcol)   # vịnh, đầm, ao nuôi ven biển
    col = col * (1 - inl[..., None]) + wcol * inl[..., None]

    # láng giềng dịu hơn để Việt Nam nổi bật
    fo = g((land & ~vn & ~island).astype(np.float32), 0.7)[..., None]
    grey = col.mean(-1, keepdims=True)
    mute = (grey + (col - grey) * 0.42) * 0.62 + np.array([218, 198, 152], np.float32) * 0.40
    mute = mute * (1 - inl[..., None]) + np.array([92, 142, 156], np.float32) * inl[..., None]
    col = col * (1 - fo) + mute * fo
    vcol = np.clip((col - 118) * 1.07 + 122, 0, 255)
    col = np.where(vn[..., None], vcol, col)

    # ---- biển: các tầng độ sâu kiểu ván cắt lớp ----
    depth = np.where(sea, np.maximum(-dem, 0.5), 0).astype(np.float32)
    w = g(sea.astype(np.float32), 9) + 1e-4
    depth = g(depth, 9) / w
    dl = ndi.distance_transform_edt(sea).astype(np.float32)
    dv = ndi.distance_transform_edt(~vn).astype(np.float32)
    depth = np.minimum(depth, dl * 1.1 + 1)
    lv = np.interp(depth, [0, 8, 20, 40, 70, 120, 250, 700, 1500, 2600, 4300], np.arange(11)).astype(np.float32)
    lv += fbm([(30, .6), (80, .4)], 9) * 0.10
    reef = np.zeros((S, S), np.float32)
    im = Image.fromarray(np.zeros((S, S), np.uint8))
    d = ImageDraw.Draw(im)
    im_i = Image.fromarray(np.zeros((S, S), np.uint8))
    di = ImageDraw.Draw(im_i)
    for key, r in islet_rings():
        c = r.mean(0)
        cx, cy = geo.world_to_px(c[0], c[1], S)
        rad = 46 if key == "hoangSaRaw" else 34
        d.ellipse((cx - rad, cy - rad * .8, cx + rad, cy + rad * .8), fill=255)
        q = c + (r - c) * 1.45
        x, y = geo.world_to_px(q[:, 0], q[:, 1], S)
        di.polygon(list(zip(x.tolist(), y.tolist())), fill=255)
    reef = np.clip(g(np.asarray(im) / 255.0, 13) * 1.25 + n1 * 0.05 * (g(np.asarray(im) / 255.0, 24) > .1), 0, 1)
    reef2 = g(np.asarray(im) / 255.0, 60)
    lv = lv * (1 - np.clip(reef2 * 1.6, 0, .55))
    lv = lv * (1 - reef) + 0.5 * reef
    islet = g(np.asarray(im_i) / 255.0, 0.8)
    f = lv - np.floor(lv)
    lq = np.floor(lv) + smooth(f, 0.0, 0.10)
    sc = lut(lq * 0.8 + lv * 0.2, [(0, (150, 220, 204)), (1, (108, 200, 194)), (2, (74, 176, 184)), (3, (52, 152, 172)), (4, (40, 130, 158)), (5, (31, 110, 143)), (6, (25, 92, 128)), (7, (20, 76, 112)), (8, (16, 62, 97)), (9, (13, 50, 83)), (10, (10, 40, 70))])
    qy, qx = np.gradient(g(lq, 0.8))
    sc *= (1 + np.clip((qx + qy) * -0.55, -0.20, 0.16))[..., None]          # mép tầng: một bên sáng, một bên tối
    sc *= (1 + n2 * 0.008)[..., None]
    halo = np.clip(1 - dl / 5, 0, 1)[..., None] * 0.55                      # viền sóng trắng sát bờ
    sc = sc * (1 - halo) + np.array([232, 246, 238], np.float32) * halo
    sh = (g(vn.astype(np.float32), 13) * (~vn))[..., None]
    a = g(land.astype(np.float32), 0.7)[..., None]
    out = sc * (1 - a) + col * a
    out *= 1 - sh * 0.45                                                    # bóng quanh dải chữ S
    il = islet[..., None]
    ring = np.clip(g(islet, 4) * 2.2, 0, 1)[..., None] * (1 - il)
    out = out * (1 - ring * .8) + np.array([240, 226, 176], np.float32) * ring * .8
    out = out * (1 - il) + np.array([112, 160, 78], np.float32) * il

    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")

    # ---- biên giới, ranh tỉnh ----
    over = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bm = g(((border > 0) & (dv > 16) & (dsea > 3)).astype(np.float32), 0.8)
    o = np.zeros((S, S, 4), np.uint8)
    o[..., :3] = (112, 84, 54)
    o[..., 3] = np.clip(bm * 190, 0, 255)
    over.alpha_composite(Image.fromarray(o))
    dr = ImageDraw.Draw(over)
    with open(os.path.join(W, "tinh.json")) as fh:
        tinh = json.load(fh)
    for pid, polys in tinh.items():
        for p in polys:
            for r in p:
                r = np.array(r)
                x, y = geo.world_to_px(r[:, 0], r[:, 1], S)
                pts = list(zip(x.tolist(), y.tolist()))
                dr.line(pts + pts[:2], fill=(250, 238, 204, 235), width=7, joint="curve")
    img.alpha_composite(over)

    # ---- chữ ----
    L = lambda lo, la: tuple(float(v) for v in geo.lonlat_to_world(lo, la))
    label(img, "BIỂN ĐÔNG", 12.7, -5.5, 80, (214, 240, 244, 235), track=0.30)
    label(img, "Vịnh Bắc Bộ", *L(107.75, 19.55), 50, (222, 244, 244, 225), track=0.10)
    label(img, "Vịnh Thái Lan", 2.3, 16.2, 50, (214, 240, 244, 225), track=0.10)
    brown = (96, 70, 44, 205)
    pale = (244, 232, 200, 110)
    for t, lo, la, sz in [("TRUNG QUỐC", 104.6, 24.6, 66), ("LÀO", 102.9, 19.25, 66), ("THÁI LAN", 102.6, 16.0, 66), ("CAMPUCHIA", 105.1, 13.1, 60), ("MI-AN-MA", 98.2, 19.5, 56)]:
        x, zc = L(lo, la) if t != "TRUNG QUỐC" else (-14.6, -15.2)
        if t == "MI-AN-MA":
            x, zc = -17.0, 3.2
        print(t, round(x, 1), round(zc, 1))
        label(img, t, x, zc, sz, brown, track=0.30, font="BeVietnamPro-SemiBold.ttf", stroke=pale, sw=2)
    label(img, "Q.đ. Hoàng Sa\n(Việt Nam)", 8.5, -6.0, 40, (250, 250, 246, 245), stroke=(8, 34, 56, 220))
    label(img, "Q.đ. Trường Sa\n(Việt Nam)", 16.2, -2.6, 40, (250, 250, 246, 245), stroke=(8, 34, 56, 220))
    rgb = np.asarray(img.convert("RGB")).astype(np.float32)

    # ---- pháp tuyến ----
    hn = relief(g(e, 1.8)) * 0.62 * np.where(vn, 1.0, 0.75) - inl * 0.012
    hn += np.where(land, n2 * 0.0016 * (1 + tree * 2), 0)
    hn = np.where(land, hn + 0.02, 0) + islet * 0.05
    hn = np.where(land | (islet > .05), hn, -lq * 0.010)
    hn = g(hn, 0.6)
    gy, gx = np.gradient(hn, PX)
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    nor = np.stack([-gx * nz, -gy * nz, nz], -1)                             # x theo +u, y theo +v (đảo dấu khi nạp)

    water = np.where(land, inl, 1.0) * (1 - np.clip(islet + ring[..., 0] * .5, 0, 1))
    rough = np.where(water > .5, 0.30, 0.90)
    light = np.clip(g(built * vn, 1.0) * 1.6 + g(built * (~vn & land), 1.0) * 0.8, 0, 1)

    # ---- dải vách: lớp đất đá, lặp theo chiều ngang ----
    bx = np.arange(S) / S * 2 * math.pi
    r2 = np.random.default_rng(3)
    wav = sum(np.sin(bx * k + r2.random() * 6.28) * (1.0 / k ** .7) for k in (3, 7, 12, 19, 33, 57)) * 1.3
    yy = np.arange(BAND)[:, None] / BAND + (wav[None] * 0.012)
    grain = r2.random((BAND, S)).astype(np.float32)
    grain = ndi.gaussian_filter(grain, (0.8, 9), mode=("nearest", "wrap"))
    grain = (grain - grain.mean()) / grain.std()
    strata = lut(yy + grain * 0.006, [(0, (120, 150, 72)), (.07, (112, 138, 66)), (.09, (126, 88, 54)), (.20, (150, 104, 62)), (.22, (196, 150, 96)), (.38, (206, 162, 106)), (.40, (170, 116, 74)), (.52, (180, 126, 80)), (.54, (222, 186, 134)), (.62, (214, 176, 122)), (.64, (148, 108, 78)), (.80, (132, 98, 74)), (.82, (108, 84, 68)), (1, (88, 70, 60))])
    strata *= (1 + grain * 0.045)[..., None]

    full = np.zeros((S, S, 3), np.float32)
    idx = (np.arange(ROWS) + 0.5) / ROWS * S - 0.5
    rs = lambda a: ndi.map_coordinates(a, np.meshgrid(idx, np.arange(S), indexing="ij"), order=1, mode="nearest").astype(np.float32)
    for k in range(3):
        full[:ROWS, :, k] = rs(rgb[..., k])
    full[ROWS:] = strata
    C = Image.fromarray(np.clip(full, 0, 255).astype(np.uint8))
    C.save(os.path.join(W, "mau.png"))
    C.save(os.path.join(OUT, "sa_ban_mau_4096.webp"), quality=80, method=6)
    C.resize((2048, 2048), Image.LANCZOS).save(os.path.join(OUT, "sa_ban_mau_2048.webp"), quality=84, method=6)
    nf = np.zeros((S, S, 3), np.float32)
    for k in range(3):
        nf[:ROWS, :, k] = rs(nor[..., k])
    nf[ROWS:] = (0, 0, 1)
    gy, gx = np.gradient(grain)
    nf[ROWS:, :, 1] = np.clip(-gy * 0.5, -.4, .4)
    N = Image.fromarray(np.clip(nf * 127.5 + 127.5, 0, 255).astype(np.uint8)).resize((2048, 2048), Image.LANCZOS)
    N.save(os.path.join(OUT, "sa_ban_phap_2048.webp"), quality=82, method=6)
    mf = np.zeros((S, S, 3), np.float32)
    for k, a_ in enumerate((water, rough, light)):
        mf[:ROWS, :, k] = rs(a_.astype(np.float32)) * 255
    mf[ROWS:] = (0, 0.9 * 255, 0)
    Image.fromarray(mf.astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, "sa_ban_phu_1024.webp"), quality=80, method=6)
    np.save(os.path.join(W, "do_cao.npy"), relief(g(e, 4.2)).astype(np.float32))
    np.save(os.path.join(W, "dat.npy"), land)
    for n in ("mau_4096", "mau_2048", "phap_2048", "phu_1024"):
        print(n, os.path.getsize(os.path.join(OUT, f"sa_ban_{n}.webp")) // 1024, "KB")


if __name__ == "__main__":
    main()
