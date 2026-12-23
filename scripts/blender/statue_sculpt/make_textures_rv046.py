"""Sinh 5 ảnh vân cho RV-046 (gạch tháp Bình Sơn, đá ong thành Vinh, đá nhà thờ Sa Pa, kính Landmark 81, mặt bia khắc). Chạy: python make_textures_rv046.py"""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

D = Path(__file__).resolve().parents[3] / "art" / "statues"
rnd = random.Random(46)


def bricks(name, base, gap, rows, cols, var):
    im = Image.new("RGB", (256, 256), gap)
    d = ImageDraw.Draw(im)
    h, w = 256 / rows, 256 / cols
    for r in range(rows):
        for c in range(-1, cols + 1):
            k = rnd.uniform(1 - var, 1 + var)
            x = (c + (0.5 if r % 2 else 0)) * w
            d.rectangle((x + 1, r * h + 1, x + w - 1, (r + 1) * h - 1), fill=tuple(min(255, int(v * k)) for v in base))
    for _ in range(2600):
        x, y, k = rnd.randrange(256), rnd.randrange(256), rnd.uniform(0.78, 1.12)
        im.putpixel((x, y), tuple(min(255, int(v * k)) for v in im.getpixel((x, y))))
    im.filter(ImageFilter.GaussianBlur(0.5)).save(D / f"{name}.png", optimize=True)


bricks("tex_bs_gach", (205, 140, 84), (142, 92, 56), 16, 8, 0.16)
bricks("tex_da_ong", (128, 88, 62), (78, 56, 42), 8, 4, 0.20)
bricks("tex_sp_da", (214, 200, 168), (168, 154, 126), 10, 5, 0.10)
im = Image.new("RGB", (128, 128), (58, 88, 116))
d = ImageDraw.Draw(im)
for r in range(16):
    for c in range(8):
        k = rnd.uniform(0.80, 1.25)
        d.rectangle((c * 16 + 2, r * 8 + 2, c * 16 + 15, r * 8 + 7), fill=tuple(int(v * k) for v in (74, 112, 146)))
im.save(D / "tex_l81_kinh.png", optimize=True)
# mặt bia: đá sẫm, viền và các cột khắc mờ, cố ý không giả chữ vì chưa có bản dập văn bia thật
im = Image.new("RGB", (192, 256), (92, 88, 82))
d = ImageDraw.Draw(im)
d.rectangle((8, 8, 183, 247), outline=(150, 140, 118), width=3)
for c in range(7):
    x = 28 + c * 22
    y = 24
    while y < 228:
        n = rnd.randint(5, 10)
        d.line((x, y, x, y + n), fill=(158, 150, 130), width=4)
        y += n + 5
im.filter(ImageFilter.GaussianBlur(0.7)).save(D / "tex_bia_khac.png", optimize=True)

# gạch Chăm theo màu ảnh thật từng cụm: cam sáng (Po Klong Garai, Pô Sah Inư, Bình Thạnh, tháp Nhạn), xám vàng (Ponagar), đỏ nâu (Tháp Đôi)
bricks("tex_cham_cam", (206, 128, 82), (150, 92, 60), 16, 8, 0.15)
bricks("tex_cham_xam", (178, 134, 94), (126, 96, 70), 16, 8, 0.17)
bricks("tex_cham_do", (156, 82, 54), (104, 58, 40), 16, 8, 0.17)
im = Image.new("RGB", (256, 256))              # ngói Khmer cam đỏ sáng
px = im.load()
import math
for y in range(256):
    for x in range(256):
        k = (0.80 + 0.22 * abs(math.sin(math.pi * x / 25.6))) * (0.74 if y % 26 < 3 else 1.0)
        px[x, y] = tuple(min(255, int(v * k)) for v in (216, 92, 52))
im.save(D / "tex_khmer_ngoi_cam.png", optimize=True)
