"""Sinh ảnh vân cho cảnh: đá hộc thành nhà Mạc, đường lát đá, cỏ dại (lang_son_l2); mái đập, bê tông tràn, máng xả, sân tròn, lan can, vách đá (phu_tho_l2); mái ngói sẫm, vách song, mặt chóp (9 khối núi đá)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
OUT = Path(__file__).resolve().parents[3] / "art" / "statues"
n = 256
Y, X = np.mgrid[0:n, 0:n] / n


def fbm(rng, s, aniso=(1, 1)):
    """nhiễu lặp liền mép"""
    r = sum(gaussian_filter(rng.random((n, n)), (s * aniso[0] / 2**k, s * aniso[1] / 2**k), mode="wrap") * 2**k / 2**(k * .9) for k in range(3))
    return (r - r.mean()) / r.std()


def cells(rng, count, warp=.0045, sq=1.5):
    """ô Voronoi méo, dẹt ngang như đá xếp; trả về chỉ số viên và khoảng cách tới mạch"""
    p = rng.random((count, 2)); q = np.concatenate([p + (a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]); w = np.c_[(X + warp * fbm(rng, 7)).ravel(), (Y + warp * fbm(rng, 7)).ravel()]
    d, i = cKDTree(q * (1, sq)).query(w * (1, sq), k=2); return (i[:, 0] % count).reshape(n, n), (d[:, 1] - d[:, 0]).reshape(n, n)


def save(name, c):
    Image.fromarray((np.clip(c, 0, 1) * 255).astype("uint8")).save(OUT / name)


def da_hoc():
    """tường đá hộc: đá vôi xám trắng lộ ra giữa vữa và rêu nâu đen"""
    r = np.random.default_rng(4); i, e = cells(r, 150); tone = r.uniform(.34, .60, 150)[i]; bare = SS(fbm(r, 20) * .5 + .75 * r.normal(size=150)[i], -.95, .05)
    st = tone * (1 + .06 * fbm(r, 3)); joint = np.exp(-(e / .012)**2); dirt = np.stack([.235 + .025 * fbm(r, 3), .205 + .022 * fbm(r, 3), .170 + .017 * fbm(r, 3)], -1)
    red = SS(fbm(r, 34), 1.2, 2.6)[..., None]; dirt = dirt * (1 - red) + dirt * np.array([1.5, 1.25, 1.1]) * red
    a = (bare * (1 - .85 * joint))[..., None]; save("tex_da_hoc_thanh_mac.png", dirt * (1 - a) + (st[..., None] * [1, .985, .94]) * a)


def duong_da():
    r = np.random.default_rng(8); i, e = cells(r, 46, sq=1.0); t = r.uniform(.42, .62, 46)[i] * (1 + .06 * fbm(r, 3)); j = np.exp(-(e / .012)**2)[..., None]
    save("tex_duong_lat_da.png", t[..., None] * [1.05, .82, .62] * (1 - j) + np.array([.30, .22, .15]) * j)


def co_dai():
    r = np.random.default_rng(6); f = fbm(r, 5, (1.6, .5)); b = fbm(r, 26); y = .6 * SS(b, -.6, 2.2)[..., None]; g = np.array([.36, .52, .22]) * (1 - y) + np.array([.55, .56, .27]) * y
    save("tex_co_dai.png", g * (1 + .11 * f)[..., None])


def SS(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def noise2(rng, h, w, s, an=(1, 1)):
    r = gaussian_filter(rng.random((h, w)), (s * an[0], s * an[1]), mode="wrap"); return (r - r.mean()) / r.std()


def mai_dap():
    """mái hạ lưu đập đá đổ Hòa Bình: đá xám sẫm, đường cơ và gờ trắng, hàng chữ trắng (vẽ thường, không nghiêng)"""
    from PIL import ImageDraw, ImageFont
    r = np.random.default_rng(3); w, h = 1024, 440
    g = .245 + .020 * noise2(r, h, w, 1.1) + .012 * noise2(r, h, w, 9, (.6, 2)) + .014 * noise2(r, h, w, 40)
    c = g[..., None] * [1.0, 1.02, 1.05]; low = np.clip((np.arange(h) / h - .74) / .05, 0, 1)[:, None, None]; c = c * (1 - low * .5) + np.array([.24, .29, .17]) * low * .5 * (g[..., None] / .245)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype("uint8")); d = ImageDraw.Draw(im); wh, dim = (222, 222, 214), (176, 178, 172)
    for y in (6, 236, 330): d.line([(0, y), (w, y)], fill=wh if y == 6 else dim, width=6 if y == 6 else 4)
    for x0, x1 in ((452, 470), (985, 1003)): d.line([(x0, 6), (x1, h)], fill=dim, width=5)
    f = ImageFont.truetype(str(OUT.parent / "fonts" / "BeVietnamPro-Bold.ttf"), 43); t = "THỦY ĐIỆN HÒA BÌNH"; b = d.textbbox((0, 0), t, font=f); d.text((734 - (b[2] - b[0]) / 2 - b[0], 122 - (b[1] + b[3]) / 2), t, font=f, fill=(238, 238, 230))
    im.save(OUT / "tex_hb_mai_dap.png")


def be_tong_tran():
    """bê tông cũ của đập tràn: xám, loang đen chảy dọc"""
    r = np.random.default_rng(5); st = SS(noise2(r, n, n, 3, (7, .8)), -.2, 2.2); c = (.47 + .02 * noise2(r, n, n, 2) - .26 * st)[..., None] * [1, .985, .95]
    save("tex_hb_be_tong.png", c)


def mang_tran():
    """máng xả: vệt nước loang nâu vàng, trắng và xám đen chạy theo dòng"""
    r = np.random.default_rng(7); a = noise2(r, n, n, 5, (9, .9)); b = noise2(r, n, n, 8, (7, 1.)); k = SS(a, -.1, 1.1)[..., None]; q = SS(b, .2, 1.3)[..., None]
    c = np.array([.33, .33, .32]) * (1 - k) + np.array([.62, .45, .25]) * k; c = c * (1 - q * .7) + np.array([.80, .77, .70]) * q * .7; save("tex_hb_mang_tran.png", c * (1 + .05 * noise2(r, n, n, 1.5))[..., None])


def san_tron():
    """sân tròn quanh tượng: gạch xám, vành và cánh hoa màu cam đất"""
    m = 384; y, x = np.mgrid[0:m, 0:m] / (m - 1) * 2 - 1; q = np.hypot(x, y); t = np.arctan2(y, x); r = np.random.default_rng(9); gr = np.array([.47, .47, .45]); cam = np.array([.64, .40, .29])
    pet = np.zeros((m, m)); 
    for k in range(8): a = k * np.pi / 4 + np.pi / 8; u = x * np.cos(a) + y * np.sin(a) - .73; v = -x * np.sin(a) + y * np.cos(a); pet = np.maximum(pet, SS(1 - (u / .17)**2 - (v / .235)**2, 0, .06))
    inner = SS(-np.abs(q - .30), -.045, -.035); k = np.maximum(pet, inner)[..., None]; c = gr * (1 - k) + cam * k
    px = m / 26; j = ((np.mgrid[0:m, 0:m] % px) < 1).any(0)[..., None]; c = c * (1 - .16 * j) * (1 + .03 * noise2(r, m, m, 1.2) + .03 * noise2(r, m, m, 14))[..., None]; edge = SS(q, .945, .955)[..., None]; save("tex_hb_san_tron.png", c * (1 - edge) + np.array([.62, .60, .56]) * edge)


def lan_can():
    """lan can trắng hoa văn kỷ hà, khoảng hở vẽ sẫm (lặp theo chiều ngang)"""
    from PIL import ImageDraw
    im = Image.new("RGB", (256, 96), (56, 66, 48)); d = ImageDraw.Draw(im); wh = (232, 230, 220)
    d.rectangle([0, 0, 255, 13], fill=wh); d.rectangle([0, 82, 255, 95], fill=wh); d.rectangle([0, 0, 12, 95], fill=wh); d.rectangle([243, 0, 255, 95], fill=wh)
    for s in (1, -1):
        X_ = lambda v: 127 + s * v
        d.line([(X_(6), 82), (X_(34), 13), (X_(62), 82)], fill=wh, width=9); d.line([(X_(72), 82), (X_(72), 28), (X_(104), 28), (X_(104), 66), (X_(87), 66), (X_(87), 46)], fill=wh, width=8)
    im.save(OUT / "tex_hb_lan_can.png")


def vach_da():
    """vách đá lộ ở vai phải đập: đá trắng xám nứt khối, chân ám đen"""
    r = np.random.default_rng(12); i, e = cells(r, 60, warp=.004, sq=.8); t = r.uniform(.56, .84, 60)[i] + .05 * noise2(r, n, n, 2); j = np.exp(-(e / .010)**2); st = SS(noise2(r, n, n, 7, (3, .8)), .3, 1.8); save("tex_hb_vach_da.png", ((t * (1 - .55 * st)) * (1 - .6 * j))[..., None] * [1, .985, .94])


def dl_mat_bang():
    """mặt bằng công viên Ngã ba Đồng Lộc (x -0,78..0,78; y -0,62..0,02 của sa bàn): hồ nước, thảm cỏ ô chữ nhật, lối giữa sẫm, đường nhựa phía trước"""
    from PIL import ImageDraw
    w, h, S = 1024, 420, 1024 / 1.56; r = np.random.default_rng(21); X = lambda x: (x + .78) * S; Y = lambda y: (.02 - y) * h / .64
    im = Image.new("RGB", (w, h), (112, 126, 58)); d = ImageDraw.Draw(im); pave, line, red = (172, 170, 176), (150, 147, 150), (166, 138, 128)
    P = lambda q, f: d.polygon([(X(a), Y(b)) for a, b in q], fill=f)
    P([(-.78, .02), (-.42, .02), (-.37, -.06), (-.40, -.18), (-.52, -.30), (-.58, -.42), (-.64, -.49), (-.78, -.50)], (170, 172, 150)); P([(-.78, .02), (-.44, .02), (-.39, -.06), (-.42, -.17), (-.54, -.29), (-.60, -.41), (-.66, -.475), (-.78, -.485)], (92, 122, 112))
    P([(-.33, -.34), (.36, -.34), (.44, -.545), (-.50, -.545)], pave); d.ellipse([X(-.02 - .30), Y(-.16 + .30), X(-.02 + .30), Y(-.16 - .30)], fill=(124, 122, 128)); d.ellipse([X(-.02 - .262), Y(-.16 + .262), X(-.02 + .262), Y(-.16 - .262)], fill=(104, 134, 46)); P([(-.30, -.27), (.28, -.27), (.36, -.36), (-.36, -.36)], pave)
    P([(.44, .02), (.52, .02), (.60, -.60), (.47, -.60)], (120, 118, 124))
    for s in (-1, 1):                                                     # hai thảm cỏ 3 x 6 ô, viền gạch
        for c in range(3):
            for q in range(5):
                u = lambda a, y: -.02 + s * (.045 + a * (.115 + .035 * (-.375 - y) / .16)) ; y0, y1 = -.375 - q * .032, -.375 - (q + 1) * .032 + .007
                P([(u(c + .06, y0), y0), (u(c + .94, y0), y0), (u(c + .94, y1), y1), (u(c + .06, y1), y1)], (98, 140, 34) if (c + q) % 2 else (108, 148, 40))
    P([(-.052, -.33), (.012, -.33), (.022, -.55), (-.062, -.55)], (92, 92, 102)); P([(-.78, -.548), (.78, -.548), (.78, -.62), (-.78, -.62)], (118, 117, 122))
    for k in range(26): P([(-.77 + k * .06, -.583), (-.74 + k * .06, -.583), (-.74 + k * .06, -.587), (-.77 + k * .06, -.587)], (214, 212, 208))
    c = np.asarray(im).astype(float) / 255; water = (np.abs(c - np.array([92, 122, 112]) / 255).sum(-1) < .02)[..., None]; n1 = noise2(r, h, w, 1.3); n2 = noise2(r, h, w, 14)
    c = c * (1 + (.055 * n1 + .05 * n2)[..., None] * (1 - water)) + water * np.array([.05, .06, .05]) * noise2(r, h, w, 5, (.7, 5))[..., None]; save("tex_dl_mat_bang.png", c)


def dl_thap_cua():
    """một mặt tầng tháp chuông: cột nâu sẫm hai mép, cửa vòm viền trắng, lòng tối"""
    from PIL import ImageDraw
    k = 4; w, h = 192, 128; im = Image.new("RGB", (w * k, h * k), (66, 45, 38)); d = ImageDraw.Draw(im); R = lambda a, b, c, e, f: d.rectangle([a * k, b * k, c * k, e * k], fill=f)
    R(0, 0, w, 12, (52, 36, 31)); R(0, 0, 20, h, (92, 60, 50)); R(172, 0, w, h, (92, 60, 50)); R(20, 0, 24, h, (44, 30, 26)); R(168, 0, 172, h, (44, 30, 26))
    for g, f in ((0, (226, 222, 214)), (9, (176, 170, 162)), (12, (34, 29, 30))): d.pieslice([(54 + g) * k, (44 + g) * k, (138 - g) * k, (112 - g) * k], 180, 360, fill=f); R(54 + g, 78, 138 - g, h, f)
    R(66, 108, 126, 111, (150, 140, 132)); R(24, 118, 168, h, (218, 214, 206)); im.resize((w, h), Image.LANCZOS).save(OUT / "tex_dl_thap_cua.png")


def dl_da_trang():
    """đá trắng ốp ô vuông của cột đài và bệ (6 ô mỗi chiều)"""
    r = np.random.default_rng(23); m = 384; q = 64; i, j = np.mgrid[0:m, 0:m]; t = r.uniform(.70, .80, (6, 6))[i // q, j // q]; g = np.minimum(np.minimum(i % q, q - 1 - i % q), np.minimum(j % q, q - 1 - j % q)); c = t * (1 - .30 * np.exp(-(g / 1.3)**2)) + .015 * noise2(r, m, m, 1.5) - .05 * SS(noise2(r, m, m, 8, (5, .8)), .8, 2.4); save("tex_dl_da_trang.png", c[..., None] * [1, .985, .95])


def vt_trang_tri():
    """dải trang trí chùa Vĩnh Tràng (lặp theo chiều ngang, 256 x 512): 0-72 tường chắn mái khảm sứ, 72-96 dải ô trám, 96-128 trụ khảm, 128-192 lan can con tiện, 192-288 hoa văn đắp nổi, 288-384 khảm sành cổng, 384-512 cửa song sắt"""
    from PIL import ImageDraw
    k = 3; im = Image.new("RGB", (256 * k, 512 * k), (214, 188, 128)); d = ImageDraw.Draw(im); r = np.random.default_rng(31)
    R = lambda a, b, c, e, f: d.rectangle([a * k, b * k, c * k, e * k], fill=f); L = lambda q, f, w: d.line([(a * k, b * k) for a, b in q], fill=f, width=int(w * k), joint="curve"); O = lambda x, y, a, f, b=None: d.ellipse([(x - a) * k, (y - (b or a)) * k, (x + a) * k, (y + (b or a)) * k], fill=f)
    kem, vang, men, xanh, la = (222, 200, 146), (170, 118, 48), (214, 224, 222), (72, 128, 158), (96, 150, 132)
    R(0, 0, 256, 72, kem); R(0, 0, 256, 7, vang); R(0, 65, 256, 72, vang); R(0, 7, 256, 10, (128, 86, 36))
    for a, b in ((14, 48), (62, 194), (208, 242)):                       # ba ô khảm sứ mỗi gian
        R(a - 3, 14, b + 3, 60, (178, 134, 66)); R(a, 17, b, 57, xanh)
        for x in np.arange(a + 6, b - 2, 11):
            for y in (22, 32, 42, 52): O(x, y, 4.6, men); O(x, y, 1.8, la if int(x + y) % 3 else (176, 70, 52))
    R(250, 7, 256, 65, (196, 206, 200)); R(0, 7, 6, 65, (196, 206, 200))
    R(0, 72, 256, 96, men)
    for x in range(0, 257, 16): d.polygon([((x + a) * k, (84 + b) * k) for a, b in ((-7, 0), (0, -9), (7, 0), (0, 9))], fill=xanh); O(x, 84, 2.2, (232, 214, 150))
    R(0, 96, 256, 128, xanh); R(0, 96, 256, 99, (150, 62, 40)); R(0, 125, 256, 128, (150, 62, 40))
    for x in range(8, 256, 16): O(x, 112, 6.4, men); O(x, 112, 3, la)
    for x in range(0, 257, 16): O(x, 104, 2, men); O(x, 120, 2, men)
    R(0, 128, 256, 192, (104, 84, 52)); R(0, 128, 256, 138, kem); R(0, 182, 256, 192, kem)
    for x in range(8, 256, 16): O(x, 168, 5.6, (236, 226, 196), 10); R(x - 2.2, 138, x + 2.2, 182, (236, 226, 196)); O(x, 149, 3.8, (236, 226, 196), 5); R(x - 4.5, 178, x + 4.5, 182, (236, 226, 196))
    R(0, 192, 256, 288, (150, 104, 44))
    for c0, y0, sg in ((32, 240, 1), (96, 240, -1), (160, 240, 1), (224, 240, -1)):   # dây cuộn đắp nổi
        for f, w, o in (((96, 62, 24), 9, 1.6), ((226, 196, 118), 5.5, 0)):
            t = np.linspace(0, 4.4 * np.pi, 70); L([(c0 + sg * (4 + 1.9 * a) * np.cos(a) + o, y0 + (5 + 2.6 * a) * np.sin(a) * .95 + o) for a in t], f, w)
        O(c0, y0, 6, (120, 152, 128)); O(c0, y0, 3, (232, 210, 150))
    for x in range(0, 257, 32): O(x, 200, 6, (212, 176, 96)); O(x, 280, 6, (212, 176, 96)); O(x, 200, 2.6, (150, 60, 42)); O(x, 280, 2.6, (150, 60, 42))
    R(0, 288, 256, 384, (118, 84, 62)); pal = [(206, 196, 178), (92, 122, 132), (150, 74, 50), (186, 142, 74), (110, 134, 100), (164, 128, 104)]
    for q in range(620): x, y = r.uniform(0, 256), r.uniform(292, 380); a, b = r.uniform(2, 6), r.uniform(1.6, 4); f = pal[r.integers(6)]; [O(x + s, y, a, f, b) for s in (0, -256, 256)]
    R(0, 288, 256, 292, (204, 150, 72)); R(0, 334, 256, 338, (204, 150, 72)); R(0, 380, 256, 384, (204, 150, 72))
    R(0, 384, 256, 512, (34, 28, 26))
    for x in range(0, 257, 16): R(x - 1, 384, x + 1, 512, (92, 80, 62))
    for y in (408, 452, 496): R(0, y, 256, y + 2, (92, 80, 62))
    for x in range(8, 256, 32): O(x, 430, 7, (104, 90, 66)); O(x, 430, 5, (34, 28, 26)); O(x, 474, 7, (104, 90, 66)); O(x, 474, 5, (34, 28, 26))
    R(100, 384, 156, 512, (120, 74, 40)); R(127, 384, 129, 512, (40, 26, 20)); R(106, 396, 122, 500, (150, 98, 54)); R(134, 396, 150, 500, (150, 98, 54))
    im.resize((256, 512), Image.LANCZOS).save(OUT / "tex_vt_trang_tri.png")


def vt_be_di_lac():
    """bệ tượng Di Lặc: đá chẻ xám ở trên, gạch đỏ và dòng chữ vàng ở dưới (phông Be Vietnam Pro)"""
    from PIL import ImageDraw, ImageFont
    w, h = 768, 232; r = np.random.default_rng(33); i, e = cells(r, 220, warp=.004, sq=.9); q = (r.uniform(.24, .40, 220)[i] * (1 - .5 * np.exp(-(e / .004)**2)))
    top = np.tile(q, (1, 4))[:128, :w, None] * [1, 1.02, 1.06]; y, x = np.mgrid[0:h - 128, 0:w]; jo = ((y % 13) < 1.5) | (((x + 13 * ((y // 13) % 2)) % 26) < 1.5); br = np.where(jo[..., None], np.array([.42, .20, .14]), np.array([.56, .17, .09]) * (1 + .06 * r.standard_normal((h - 128, w, 1))))
    im = Image.fromarray((np.clip(np.concatenate([top, br]), 0, 1) * 255).astype("uint8")); d = ImageDraw.Draw(im); d.rectangle([0, 0, w, 7], fill=(206, 142, 84)); d.rectangle([0, 124, w, 131], fill=(206, 142, 84))
    f = ImageFont.truetype(str(OUT.parent / "fonts" / "BeVietnamPro-Bold.ttf"), 37); t = "NAM MÔ ĐƯƠNG LAI DI LẶC TÔN PHẬT"; b = d.textbbox((0, 0), t, font=f); d.text((w / 2 - (b[2] + b[0]) / 2, 178 - (b[1] + b[3]) / 2), t, font=f, fill=(250, 200, 70)); im.save(OUT / "tex_vt_be_di_lac.png")


def vt_ngoi_san():
    """ngói âm dương đỏ nâu cũ (64 px) và sân lát gạch xám (192 px) của chùa Vĩnh Tràng"""
    r = np.random.default_rng(35); m = 64; y, x = np.mgrid[0:m, 0:m]; a = .5 + .5 * np.cos(x / 16 * 2 * np.pi); b = (y % 16) / 16; t = r.uniform(.82, 1.12, (4, 4))[y // 16, x // 16]; c = (t * (.45 + .60 * a) * (.72 + .32 * b))[..., None] * np.array([.62, .285, .20]); save("tex_vt_ngoi.png", c)
    m = 192; q = 24; i, j = np.mgrid[0:m, 0:m]; t = r.uniform(.50, .60, (8, 8))[i // q, j // q]; g = np.minimum(np.minimum(i % q, q - 1 - i % q), np.minimum(j % q, q - 1 - j % q)); save("tex_vt_san.png", (t * (1 - .30 * np.exp(-(g / .9)**2)) + .022 * noise2(r, m, m, 1.2) + .02 * noise2(r, m, m, 14))[..., None] * [1, .985, .95])


def mai_ngoi_sam():
    """ngói mũi hài xám đen (thuỷ đình Vũ Lâm, chùa Đồng): 8 hàng ngói so le"""
    r = np.random.default_rng(41); m = 192; q = 24; y, x = np.mgrid[0:m, 0:m]; row = y // q; xs = (x + (row % 2) * q // 2) % m; a, b = (xs % q) / q - .5, (y % q) / q
    edge = b - (.98 - 1.3 * a * a); t = r.uniform(.75, 1.1, (8, 8))[row, xs // q]; c = t * (.42 + .75 * np.cos(a * 2.9)) * (.60 + .50 * b) * (1 - .75 * np.exp(-(edge / .07)**2)) + .03 * noise2(r, m, m, 6)
    save("tex_mai_ngoi_sam.png", c[..., None] * np.array([.44, .43, .40]))


def yt_vach_song():
    """một gian vách chùa Đồng: ván dưới, chấn song trên, khung đồng"""
    from PIL import ImageDraw
    k = 3; im = Image.new("RGB", (128 * k, 128 * k), (74, 66, 55)); d = ImageDraw.Draw(im); R = lambda a, b, c, e, f: d.rectangle([a * k, b * k, c * k, e * k], fill=f)
    R(8, 8, 120, 66, (22, 19, 16)); R(8, 74, 120, 120, (52, 46, 38)); R(16, 81, 60, 113, (66, 58, 47)); R(68, 81, 112, 113, (66, 58, 47))
    for i in range(10): R(12 + i * 11, 8, 17 + i * 11, 66, (88, 78, 64))
    im.resize((128, 128), Image.LANCZOS).save(OUT / "tex_yt_vach_song.png")


def chop_mat(name, lines, bg, star=False):
    """một mặt chóp tam giác có chữ (Fansipan, Mũi Đôi); đỉnh tam giác ở giữa cạnh trên"""
    from PIL import ImageDraw, ImageFont
    r = np.random.default_rng(7); w = 384; f = OUT.parent / "fonts" / "BeVietnamPro-Bold.ttf"
    c = np.ones((w, w, 3)) * np.array(bg)
    if star: c[:int(w * .47)] = (.70, .71, .72)
    c = c * (1 + .06 * noise2(r, w, w, 1) + .05 * noise2(r, w, w, 20))[..., None]; im = Image.fromarray((np.clip(c, 0, 1) * 255).astype("uint8")); d = ImageDraw.Draw(im)
    if star:
        x, y = w / 2, w * .335; d.ellipse([x - 36, y - 36, x + 36, y + 36], outline=(52, 56, 62), width=5); d.polygon([(x + (27 if k % 2 == 0 else 11) * np.sin(k * np.pi / 5), y - (27 if k % 2 == 0 else 11) * np.cos(k * np.pi / 5)) for k in range(10)], fill=(60, 64, 72))
    for y, size, t, col in lines: d.text((w / 2, y), t, font=ImageFont.truetype(str(f), size), fill=col, anchor="mm")
    im.quantize(64).convert("RGB").save(OUT / name)


def chop_nui():
    chop_mat("tex_fs_chop.png", [(222, 35, "FANSIPAN", (58, 48, 42)), (290, 42, "3.143m", (58, 48, 42))], (.50, .34, .22), True); y = (236, 186, 74)
    chop_mat("tex_md_chop.png", [(214, 13, "MŨI ĐÔI - HÒN ĐÔI (HÒN ĐẦU)", y), (262, 17, "ĐIỂM CỰC ĐÔNG TRÊN ĐẤT LIỀN", y), (310, 14, "Tọa độ: 12°39'0\" Vĩ độ Bắc,", y), (334, 14, "109°28'0\" Kinh độ Đông", y)], (.27, .275, .27))


def _font(size):
    from PIL import ImageFont
    return ImageFont.truetype(str(OUT.parent / "fonts" / "BeVietnamPro-Bold.ttf"), size)


def _plaque_tex(name, w, h, bg, border, fg, text, size):
    from PIL import ImageDraw
    r = np.random.default_rng(sum(map(ord, name)))
    c = np.ones((h, w, 3)) * np.array(bg) / 255.0
    c = c * (1 + .04 * noise2(r, h, w, 2.0))[..., None]
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    d.rectangle([3, 3, w - 4, h - 4], outline=border, width=4)
    d.rectangle([9, 9, w - 10, h - 10], outline=border, width=1)
    d.text((w / 2, h / 2), text, font=_font(size), fill=fg, anchor="mm")
    im.save(OUT / name)


def _rib_tile_tex(name, rgb, seed, rows=8, cols=8, dark_seam=0.45):
    r = np.random.default_rng(seed)
    m = 128
    q = m / cols
    rh = m / rows
    y, x = np.mgrid[0:m, 0:m]
    row = np.minimum((y / rh).astype(int), rows - 1)
    col = np.minimum((x / q).astype(int), cols - 1)
    a = (x % q) / q - 0.5
    b = (y % rh) / rh
    ridge = 0.58 + 0.42 * np.cos(a * 2 * np.pi)
    lap = 0.72 + 0.30 * b - dark_seam * np.exp(-((1.0 - b) / 0.08) ** 2)
    t = r.uniform(0.84, 1.12, (rows, cols))[row, col]
    c = (t * ridge * lap)[..., None] * np.array(rgb) + 0.025 * noise2(r, m, m, 5.0)[..., None]
    save(name, c)


def kvc_textures():
    """Khuê Văn Các: trụ vôi trắng đắp nổi, hoành phi, câu đối, ngói mũi hài cổ nâu xám."""
    from PIL import ImageDraw
    r = np.random.default_rng(101)
    w, h = 192, 384
    base = 0.80 + 0.03 * noise2(r, h, w, 2.5) + 0.025 * noise2(r, h, w, 14)
    # ố rêu nhẹ chân trụ
    moss = np.clip(1.0 - np.arange(h) / 90.0, 0, 1)[::-1, None, None] * 0.16
    c = base[..., None] * np.array([0.96, 0.94, 0.89]) * (1 - moss) + np.array([0.28, 0.30, 0.22]) * moss
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    # khung chỉ lõm + hoa văn mây rồng đắp nổi trên mặt trụ trắng
    d.rectangle([24, 24, w - 25, h - 25], outline=(168, 162, 148), width=4)
    d.rectangle([32, 32, w - 33, h - 33], outline=(190, 184, 170), width=2)
    for k in range(7):
        cy = 58 + k * 44
        d.arc([44, cy - 18, w - 45, cy + 18], 10, 170, fill=(176, 170, 158), width=4)
        d.arc([52, cy - 8, w - 53, cy + 26], 195, 345, fill=(214, 208, 194), width=3)
    im.save(OUT / "tex_kvc_tru.png")
    _plaque_tex("tex_kvc_bien.png", 256, 96, (108, 22, 18), (222, 176, 58), (244, 202, 74), "KHUÊ VĂN CÁC", 27)
    # câu đối đỏ vàng hai bên cửa sổ tròn
    im2 = Image.new("RGB", (64, 224), (112, 22, 18))
    d2 = ImageDraw.Draw(im2)
    d2.rectangle([3, 3, 60, 220], outline=(222, 176, 58), width=3)
    for k in range(6):
        yy = 24 + k * 32
        d2.rounded_rectangle([18, yy, 46, yy + 20], radius=4, outline=(238, 194, 68), width=2)
        d2.line([(24, yy + 10), (40, yy + 10)], fill=(238, 194, 68), width=2)
    im2.save(OUT / "tex_kvc_caudoi.png")
    _rib_tile_tex("tex_kvc_ngoi.png", (0.45, 0.33, 0.26), 102, rows=8, cols=8, dark_seam=0.40)


def nm_textures():
    """Ngọ Môn Huế: tường gạch vồ nâu xám (hàng gạch nằm ngang), tường đá xám giữa, ngói hoàng lưu ly & thanh lưu ly."""
    r = np.random.default_rng(201)
    # gạch vồ Đại Nội (2 cánh chữ U): hàng gạch ngang nâu đất có rêu phong nhẹ
    y, x = np.mgrid[0:n, 0:n]
    rw, cl = 16, 8
    rh, cw = n // rw, n // cl
    row = np.minimum(y // rh, rw - 1)
    xs = (x + (row % 2) * cw // 2) % n
    col = np.minimum(xs // cw, cl - 1)
    tone = r.uniform(0.40, 0.54, (rw, cl))[row, col]
    jj = ((y % rh) < 2) | ((xs % cw) < 2)
    moss = SS(fbm(r, 10), 0.7, 2.2)[..., None] * 0.20
    brick = np.where(jj[..., None], np.array([0.54, 0.50, 0.45]), tone[..., None] * np.array([1.06, 0.72, 0.56]))
    brick = brick * (1 - moss) + np.array([0.22, 0.26, 0.16]) * moss
    save("tex_nm_da.png", brick)
    # đá thanh xám khối lớn (khu vực 3 cửa chính)
    r2 = np.random.default_rng(202)
    y, x = np.mgrid[0:n, 0:n]
    rw, cl = 8, 4
    rh, cw = n // rw, n // cl
    row = y // rh
    xs = (x + (row % 2) * cw // 2) % n
    t = r2.uniform(0.30, 0.45, (rw, cl))[row, xs // cw]
    jj = ((y % rh) < 2) | ((xs % cw) < 2)
    c2 = np.where(jj[..., None], np.array([0.22, 0.23, 0.24]), t[..., None] * np.array([0.92, 0.94, 0.96])) * (1 + 0.05 * noise2(r2, n, n, 4)[..., None])
    save("tex_nm_da_xam.png", c2)
    _rib_tile_tex("tex_nm_ngoi_vang.png", (0.86, 0.56, 0.10), 203, rows=6, cols=10, dark_seam=0.35)
    _rib_tile_tex("tex_nm_ngoi_xanh.png", (0.08, 0.42, 0.26), 204, rows=6, cols=10, dark_seam=0.35)


def th_textures():
    """Tháp Trầm Hương: bảng tên tường đá & mặt kính xanh tối có các tầng sàn."""
    from PIL import ImageDraw
    _plaque_tex("tex_th_bien.png", 512, 96, (162, 146, 134), (138, 122, 110), (218, 174, 48), "THÁP TRẦM HƯƠNG", 36)
    im = Image.new("RGB", (128, 256), (18, 52, 72))
    d = ImageDraw.Draw(im)
    for y in (60, 124, 188, 246):
        d.rectangle([0, y, 128, y + 10], fill=(122, 126, 132))
    for x in (32, 64, 96):
        d.line([(x, 0), (x, 256)], fill=(12, 30, 44), width=2)
    im.save(OUT / "tex_th_glass.png")


def lv_textures():
    """Quảng trường Lâm Viên: lưới kính Dã Quỳ vàng, Atisô xanh-vàng xoắn, chân kính xanh đậm."""
    from PIL import ImageDraw
    def diagrid(name, bg, c1, c2, step=32):
        im = Image.new("RGB", (256, 256), bg)
        d = ImageDraw.Draw(im)
        for y in range(0, 256, step):
            for x in range(0, 256, step):
                col = c1 if ((x // step + y // step) % 2 == 0) else c2
                d.rectangle([x, y, x + step - 1, y + step - 1], fill=col)
        for k in range(-256, 512, step):
            d.line([(k, 0), (k + 256, 256)], fill=(30, 42, 38), width=3)
            d.line([(k, 256), (k + 256, 0)], fill=(30, 42, 38), width=3)
        im.save(OUT / name)
    diagrid("tex_lv_da_quy.png", (232, 174, 34), (242, 186, 40), (218, 158, 26), step=32)
    diagrid("tex_lv_kinh_xanh.png", (22, 76, 66), (26, 86, 74), (18, 66, 58), step=32)
    diagrid("tex_lv_atiso_y.png", (166, 184, 44), (178, 198, 52), (146, 166, 36), step=28)
    diagrid("tex_lv_atiso_g.png", (20, 86, 70), (26, 98, 80), (16, 72, 58), step=28)
    # Atisô: dải kính xanh ngọc xen dải vàng lục nổi bật
    im = Image.new("RGB", (256, 256), (24, 92, 74))
    d = ImageDraw.Draw(im)
    for y in range(0, 256, 64):
        d.rectangle([0, y, 256, y + 32], fill=(154, 172, 40))
        d.rectangle([0, y + 32, 256, y + 64], fill=(22, 82, 68))
        d.line([(0, y), (256, y)], fill=(28, 36, 30), width=4)
        d.line([(0, y + 32), (256, y + 32)], fill=(28, 36, 30), width=3)
    for k in range(-256, 512, 32):
        d.line([(k, 0), (k + 256, 256)], fill=(28, 40, 34), width=2)
    im.save(OUT / "tex_lv_atiso.png")


def hp_textures():
    """Nhà hát lớn Hải Phòng: biển trán mái NHÀ HÁT THÀNH PHỐ."""
    _plaque_tex("tex_hp_bien.png", 384, 96, (218, 194, 134), (244, 236, 212), (82, 58, 34), "NHÀ HÁT THÀNH PHỐ", 28)


def kt_textures():
    """Nhà thờ gỗ Kon Tum: ván gỗ cà chít nâu đen, ngói nâu sẫm rêu phong, cửa sổ hoa hồng."""
    from PIL import ImageDraw
    r = np.random.default_rng(601)
    w, h = 192, 192
    y, x = np.mgrid[0:h, 0:w]
    plank = (x % 16) < 2
    rib = (x % 48) < 3
    wood = (0.14 + 0.025 * noise2(r, h, w, 1.5, (1.0, 5.0)))[..., None] * np.array([1.0, 0.72, 0.50])
    c = np.where(plank[..., None], np.array([0.07, 0.05, 0.04]), wood)
    c = np.where(rib[..., None], np.array([0.38, 0.30, 0.22]), c)
    save("tex_kt_go.png", c)
    _rib_tile_tex("tex_kt_ngoi.png", (0.34, 0.20, 0.14), 602, rows=8, cols=8, dark_seam=0.45)
    im = Image.new("RGB", (192, 192), (32, 24, 20))
    d = ImageDraw.Draw(im)
    d.ellipse([6, 6, 185, 185], fill=(42, 68, 112), outline=(188, 166, 126), width=8)
    for k in range(12):
        a = k * np.pi / 6
        d.line([(96, 96), (96 + 82 * np.cos(a), 96 + 82 * np.sin(a))], fill=(188, 166, 126), width=4)
    d.ellipse([64, 64, 128, 128], fill=(168, 84, 52), outline=(188, 166, 126), width=4)
    im.save(OUT / "tex_kt_rose.png")


def dau_textures():
    """Tháp Hòa Phong (Chùa Dâu): gạch mộc cổ nâu xám & bia HÒA PHONG THÁP."""
    r = np.random.default_rng(701)
    y, x = np.mgrid[0:n, 0:n]
    rw, cl = 16, 8
    rh, cw = n // rw, n // cl
    row = np.minimum(y // rh, rw - 1)
    xs = (x + (row % 2) * cw // 2) % n
    col = np.minimum(xs // cw, cl - 1)
    t = r.uniform(0.46, 0.62, (rw, cl))[row, col]
    jj = ((y % rh) < 2) | ((xs % cw) < 2)
    patina = 1.0 - 0.12 * SS(noise2(r, n, n, 7), 0.4, 2.0)
    brick = np.where(jj[..., None], np.array([0.58, 0.55, 0.50]), t[..., None] * np.array([1.02, 0.76, 0.60])) * patina[..., None]
    save("tex_dau_gach.png", brick)
    _plaque_tex("tex_dau_bien.png", 192, 128, (210, 206, 196), (138, 134, 126), (96, 78, 52), "HÒA PHONG", 26)


def cham_textures():
    """Bộ gạch Chăm cổ nung sát mạch cho 6 tháp Chăm M1/M2 (Tháp Nhạn, Tháp Đôi, Ponagar, Po Klong Garai, Pô Sah Inư, Bình Thạnh)."""
    r = np.random.default_rng(801)
    y, x = np.mgrid[0:n, 0:n]
    rw, cl = 24, 10
    rh, cw = n // rw, n // cl
    row = np.minimum(y // rh, rw - 1)
    xs = (x + (row % 2) * cw // 2) % n
    col = np.minimum(xs // cw, cl - 1)
    t = r.uniform(0.42, 0.62, (rw, cl))[row, col]
    jj = ((y % rh) < 1) | ((xs % cw) < 1)
    patina = 1.0 - 0.24 * SS(noise2(r, n, n, 5), 0.3, 2.2)
    brick = np.where(jj[..., None], np.array([0.34, 0.17, 0.10]), t[..., None] * np.array([1.08, 0.52, 0.30])) * patina[..., None]
    save("tex_cham_gach.png", brick)


def khmer_textures():
    """Bộ ngói & phù điêu đầu hồi chùa Khmer (Chùa Âng, Chùa Dơi, Chùa Xiêm Cán)."""
    from PIL import ImageDraw
    _rib_tile_tex("tex_khmer_tile_red.png", (0.76, 0.24, 0.18), 811, rows=10, cols=10, dark_seam=0.40)
    _rib_tile_tex("tex_khmer_tile_gold.png", (0.86, 0.58, 0.12), 812, rows=10, cols=10, dark_seam=0.35)
    _rib_tile_tex("tex_khmer_tile_green.png", (0.10, 0.48, 0.26), 813, rows=10, cols=10, dark_seam=0.38)

    # 1) Phù điêu đầu hồi chung (nền đỏ son + hoa văn cuộn vàng rực)
    im = Image.new("RGB", (256, 256), (146, 36, 28))
    d = ImageDraw.Draw(im)
    d.polygon([(128, 12), (244, 240), (12, 240)], fill=(158, 42, 30), outline=(238, 188, 48), width=8)
    for k in range(5):
        p = 30 + k * 20
        d.polygon([(128, p), (232 - k * 14, 230 - k * 6), (24 + k * 14, 230 - k * 6)], outline=(244, 202, 62), width=4)
    im.save(OUT / "tex_khmer_gable.png")

    # 2) Chùa Âng (vinh_long_l2/ref_01): tam giác nền xanh ngọc + phù điêu hoa lá vàng chạm dày đặc & viền vàng kép
    k = 2
    im_ang = Image.new("RGB", (256 * k, 256 * k), (28, 134, 88))
    da = ImageDraw.Draw(im_ang)
    da.rectangle([0, 0, 256 * k, 256 * k], fill=(228, 178, 38))
    da.polygon([(128 * k, 12 * k), (242 * k, 244 * k), (14 * k, 244 * k)], fill=(32, 146, 94), outline=(250, 212, 74), width=8 * k)
    da.polygon([(128 * k, 26 * k), (226 * k, 236 * k), (30 * k, 236 * k)], outline=(242, 194, 52), width=4 * k)
    for row_i, y in enumerate((88, 124, 160, 196, 222)):
        span = 26 + row_i * 34
        for cx in range(128 - span + 16, 128 + span - 15, 22):
            da.ellipse([(cx - 8) * k, (y - 8) * k, (cx + 8) * k, (y + 8) * k], outline=(248, 208, 66), width=3 * k)
            da.ellipse([(cx - 3) * k, (y - 3) * k, (cx + 3) * k, (y + 3) * k], fill=(252, 224, 96))
    # Đài sen trung tâm vàng rực
    da.polygon([(128 * k, 58 * k), (154 * k, 176 * k), (102 * k, 176 * k)], fill=(238, 192, 56), outline=(146, 96, 18), width=2 * k)
    im_ang.resize((256, 256), Image.LANCZOS).save(OUT / "tex_khmer_gable_ang.png")

    # 3) Chùa Xiêm Cán (ca_mau_l3/ref_01): nền đá kem sáng + 5 tượng Phật vàng ngồi trên đài sen + viền kép đen vàng
    im_xc = Image.new("RGB", (256 * k, 256 * k), (222, 214, 196))
    dx = ImageDraw.Draw(im_xc)
    dx.rectangle([0, 0, 256 * k, 256 * k], fill=(214, 166, 42))
    dx.polygon([(128 * k, 10 * k), (244 * k, 244 * k), (12 * k, 244 * k)], fill=(224, 216, 198), outline=(42, 46, 42), width=7 * k)
    dx.polygon([(128 * k, 20 * k), (232 * k, 238 * k), (24 * k, 238 * k)], outline=(228, 178, 44), width=5 * k)
    # 5 tượng Phật ngồi vàng xếp tầng (1 đỉnh, 3 giữa, 1 chính giữa dưới)
    buddha_pos = ((128, 76, 15), (86, 146, 13), (128, 142, 14), (170, 146, 13), (128, 202, 16))
    for bx, by, br in buddha_pos:
        # Đài sen & thân tượng vàng
        dx.polygon([(bx * k, (by - br) * k), ((bx - br) * k, (by + br) * k), ((bx + br) * k, (by + br) * k)], fill=(224, 168, 36), outline=(112, 74, 14), width=2 * k)
        dx.ellipse([(bx - br * 0.45) * k, (by - br * 1.4) * k, (bx + br * 0.45) * k, (by - br * 0.5) * k], fill=(238, 188, 52), outline=(112, 74, 14), width=2 * k)
        dx.ellipse([(bx - br * 1.1) * k, (by + br * 0.8) * k, (bx + br * 1.1) * k, (by + br * 1.35) * k], fill=(208, 152, 30))
    im_xc.resize((256, 256), Image.LANCZOS).save(OUT / "tex_khmer_gable_xc.png")


def arch_m1_d34_textures():
    """Texture bổ sung cho Mức 1 Đợt 3-4 & Mức 2."""
    _rib_tile_tex("tex_green_tile.png", (0.10, 0.46, 0.24), 821, rows=8, cols=10, dark_seam=0.38)
    _rib_tile_tex("tex_coffee_roof.png", (0.30, 0.24, 0.20), 822, rows=12, cols=6, dark_seam=0.30)
    r = np.random.default_rng(823)
    y, x = np.mgrid[0:n, 0:n]
    rw, cl = 16, 8
    rh, cw = n // rw, n // cl
    row = np.minimum(y // rh, rw - 1)
    xs = (x + (row % 2) * cw // 2) % n
    col = np.minimum(xs // cw, cl - 1)
    t = r.uniform(0.32, 0.50, (rw, cl))[row, col]
    jj = ((y % rh) < 2) | ((xs % cw) < 2)
    moss = SS(noise2(r, n, n, 7), 0.5, 2.2)[..., None] * 0.34
    ruin = np.where(jj[..., None], np.array([0.48, 0.45, 0.40]), t[..., None] * np.array([0.96, 0.58, 0.44]))
    ruin = ruin * (1 - moss) + np.array([0.24, 0.27, 0.17]) * moss
    save("tex_brick_ruin.png", ruin)
    kiln = np.where(jj[..., None], np.array([0.36, 0.26, 0.20]), t[..., None] * np.array([1.06, 0.52, 0.34])) * (1 - moss * 0.7)
    save("tex_kiln_brick.png", kiln)
    plank = (x % 18) < 2
    wood = (0.20 + 0.04 * noise2(r, n, n, 2.0, (1.0, 5.0)))[..., None] * np.array([1.0, 0.68, 0.42])
    save("tex_lam_kinh_wood.png", np.where(plank[..., None], np.array([0.09, 0.05, 0.03]), wood))


if __name__ == "__main__":
    da_hoc(); duong_da(); co_dai(); mai_dap(); be_tong_tran(); mang_tran(); san_tron(); lan_can(); vach_da(); dl_mat_bang(); dl_thap_cua(); dl_da_trang(); vt_trang_tri(); vt_be_di_lac(); vt_ngoi_san(); mai_ngoi_sam(); yt_vach_song(); chop_nui()
    kvc_textures(); nm_textures(); th_textures(); lv_textures(); hp_textures(); kt_textures(); dau_textures(); cham_textures(); khmer_textures(); arch_m1_d34_textures()
