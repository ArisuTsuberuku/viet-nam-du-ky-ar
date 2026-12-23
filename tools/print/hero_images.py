"""Đổi ảnh chụp khối 3D (scripts/cards/chup_khoi.py, PNG 1120x1080) thành ảnh in art/print/khoi/<mã ô>.jpg.
Chỉnh màu giống scripts/cards/ghep_the.py để bản in khớp thẻ trong game.
python tools/print/hero_images.py --anh <thư mục PNG>"""
import os, sys
import numpy as np
from PIL import Image, ImageEnhance

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = sys.argv[sys.argv.index('--anh') + 1]
OUT = os.path.join(ROOT, 'art', 'print', 'khoi')
WIDE = os.path.join(OUT, 'rong')
os.makedirs(WIDE, exist_ok=True)


def tight(im):
    """Cắt bớt khoảng nền trên và dưới công trình để vật to hơn trong tranh ngang."""
    a = np.asarray(im).astype(float)
    edge = (a[:, :12].mean(1) + a[:, -12:].mean(1)) / 2
    rows = np.flatnonzero((np.abs(a - edge[:, None]).max(2) > 26).sum(1) > 14)
    top, bottom = (rows[0], rows[-1]) if len(rows) else (0, im.height - 1)
    return im.crop((0, max(0, top - 34), im.width, min(im.height, bottom + 30)))


def widen(im, w, h):
    """Nối dài phông nền hai bên để tranh ngang trên thẻ không cắt mất đỉnh tháp, đầu tượng."""
    k = h / im.height
    im = im.resize((round(im.width * k), h), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    side = (w - im.width) // 2
    out = np.zeros((h, w, 3))
    for col, x0, x1 in ((a[:, :10].mean(1), 0, side + 30), (a[:, -10:].mean(1), side + im.width - 30, w)):
        pad = np.pad(col, ((20, 20), (0, 0)), mode='edge')
        col = np.stack([np.convolve(pad[:, c], np.ones(41) / 41, 'valid') for c in range(3)], 1)
        out[:, x0:x1] = col[:, None]
    fade = np.clip(np.minimum(np.arange(im.width), np.arange(im.width)[::-1]) / 30, 0, 1)[None, :, None]
    out[:, side:side + im.width] = out[:, side:side + im.width] * (1 - fade) + a * fade if side > 30 else a
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))


for name in sorted(os.listdir(SRC)):
    if not name.endswith('.png'):
        continue
    dst = os.path.join(OUT, name[:-4] + '.jpg')
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(os.path.join(SRC, name)):
        continue
    im = Image.open(os.path.join(SRC, name)).convert('RGB')
    x = np.clip((np.asarray(im).astype(float) / 255 - .02) * 1.13, 0, 1) ** .92
    im = ImageEnhance.Color(Image.fromarray((x * 255).astype('uint8'))).enhance(1.16)
    im.resize((1008, 972), Image.LANCZOS).save(dst, quality=87, optimize=True)
    widen(tight(im), 960 if name.startswith(('co_hoi', 'khi_van')) else 1155, 420).save(os.path.join(WIDE, name[:-4] + '.jpg'), quality=88, optimize=True)
    print(name, os.path.getsize(dst) // 1024, 'KB')
