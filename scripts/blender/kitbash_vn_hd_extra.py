"""
Thư viện High-Detail mở rộng (Đợt 2 → Đợt 6) — không làm thay đổi kitbash_vn_highdetail.py
đã kiểm định ở Đợt 1B và 4 Điểm Cực:

- Bộ texture PBR lượng tử hóa mịn 256px (5–18 KB/texture) + biển hiệu tiếng Việt sắc nét.
- Hình học điêu khắc bmesh kín đáy cho núi đồi, đảo karst phân tầng, mái tháp đa giác cong vểnh,
  tượng đài anh hùng, đỉnh đồng, cây thông Bắc Bộ, đập thủy điện cong nhiều cửa xả,
  du thuyền buồm cánh dơi Hạ Long, cổng Tam Quan 2 mặt có phào chỉ & tượng cừu đá Chùa Dâu.
"""
from __future__ import annotations

import math
import os
import random
import subprocess
from pathlib import Path

try:
    import bmesh
    import bpy
    from mathutils import Euler, Vector, noise
    HAS_BPY = True
except ImportError:
    bmesh = bpy = Euler = Vector = noise = None  # type: ignore
    HAS_BPY = False

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    HAS_PIL = True
except ImportError:
    Image = ImageDraw = ImageFilter = ImageFont = None  # type: ignore
    HAS_PIL = False

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parent.parent
TMP_TEX_DIR = REPO_ROOT / "art" / "tmp_tex"

if str(THIS_DIR) not in os.sys.path:
    os.sys.path.insert(0, str(THIS_DIR))

if HAS_BPY:
    from kitbash_vn_arch import (  # noqa: E402
        create_crisp_arched_wall,
        create_crisp_box,
        make_textured_pbr_mat,
    )
    from kitbash_vn_highdetail import (  # noqa: E402
        apply_weighted_smooth,
        highdetail_mats,
    )
    from lib_diorama import (  # noqa: E402
        create_cylinder,
        create_empty,
        link_to_parent,
        make_pbr_mat,
    )


def _pick_font(size: int, bold: bool = True):
    candidates = [
        REPO_ROOT / "art" / "fonts" / ("BeVietnamPro-Bold.ttf" if bold else "BeVietnamPro-SemiBold.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"),
    ]
    for fp in candidates:
        if fp.exists():
            try:
                return ImageFont.truetype(str(fp), size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def _save_q(img, out_path: Path, colors: int = 24, blur: float = 0.0):
    if blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(radius=blur))
    img.quantize(colors=colors).save(out_path, format="PNG", optimize=True)


# ---------------------------------------------------------------------------
# 1. Bộ sinh Texture lượng tử hóa gọn KB (256x256 + Biển hiệu sắc nét)
# ---------------------------------------------------------------------------

def _tex_terracotta_carved(out_path: Path, seed: int = 11):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (118, 56, 36))
    draw = ImageDraw.Draw(img)
    rows, cols = 12, 8
    rh, cw = h // rows, w // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = c * cw + offset_or(off) + 2
            y0 = r * rh + 2
            x1 = x0 + cw - 4
            y1 = y0 + rh - 4
            d = rng.randint(-18, 16)
            col = (max(60, min(228, 182 + d)), max(34, min(145, 92 + d // 2)), max(22, min(105, 58 + d // 2)))
            draw.rectangle((x0, y0, x1, y1), fill=col)
            draw.line((x0, y0, x1, y0), fill=(min(240, col[0] + 16), min(200, col[1] + 12), min(160, col[2] + 8)), width=1)
            if r % 4 == 0:
                draw.rectangle((x0 + 4, y0 + 4, x1 - 4, y1 - 4), outline=(146, 68, 42), width=1)
    # Dải hoa văn sóng gạch Lý-Trần
    for py in (64, 192):
        draw.rectangle((0, py - 2, w, py + 4), fill=(134, 62, 38))
        for x in range(8, w, 16):
            draw.ellipse((x - 4, py - 1, x + 4, py + 3), fill=(198, 114, 72))
    _save_q(img, out_path, colors=24, blur=0.6)


def offset_or(v: int) -> int:
    return v


def _tex_old_plaster_grey(out_path: Path, seed: int = 23):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (168, 166, 158))
    draw = ImageDraw.Draw(img)
    for _ in range(420):
        x = rng.randint(0, w - 12)
        y = rng.randint(0, h - 12)
        r = rng.randint(5, 18)
        d = rng.randint(-26, 18)
        col = (max(80, min(215, 164 + d)), max(80, min(215, 162 + d)), max(75, min(208, 154 + d)))
        if rng.random() < 0.14:
            col = (max(60, col[0] - 28), max(72, col[1] - 12), max(55, col[2] - 30))
        draw.ellipse((x - r, y - r, x + r, y + r), fill=col)
    for y in range(0, h, 32):
        draw.line((0, y, w, y), fill=(122, 122, 114), width=1)
    _save_q(img, out_path, colors=20, blur=0.9)


def _tex_ochre_french(out_path: Path, seed: int = 31):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (226, 198, 126))
    draw = ImageDraw.Draw(img)
    for _ in range(280):
        x, y, r = rng.randint(0, w), rng.randint(0, h), rng.randint(6, 20)
        d = rng.randint(-12, 10)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(min(248, 228 + d), min(225, 198 + d), min(160, 124 + d)))
    for y in range(0, h, 32):
        draw.line((0, y, w, y), fill=(208, 178, 106), width=2)
    _save_q(img, out_path, colors=20, blur=0.8)


def _tex_slate_mansard(out_path: Path, seed: int = 41):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (64, 76, 88))
    draw = ImageDraw.Draw(img)
    rh, cw = 16, 16
    for r in range(h // rh):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, w // cw + 2):
            x0, y0 = c * cw + off, r * rh
            d = rng.randint(-12, 12)
            col = (max(36, 68 + d), max(46, 80 + d), max(56, 94 + d))
            draw.rectangle((x0 + 1, y0 + 1, x0 + cw - 1, y0 + rh - 1), fill=col, outline=(42, 50, 58), width=1)
    _save_q(img, out_path, colors=20, blur=0.5)


def _tex_black_curtain_wall(out_path: Path):
    w = h = 256
    img = Image.new("RGB", (w, h), (16, 20, 26))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        s = int(14 + 14 * (1.0 - abs(t - 0.35)))
        draw.line((0, y, w, y), fill=(s, s + 4, s + 10))
    for x in range(0, w, 32):
        draw.line((x, 0, x, h), fill=(52, 60, 72), width=2)
    for y in range(0, h, 32):
        draw.line((0, y, w, y), fill=(46, 54, 66), width=2)
    _save_q(img, out_path, colors=20, blur=0.0)


def _tex_roof_tiles_aged(out_path: Path, seed: int = 55):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (88, 34, 24))
    draw = ImageDraw.Draw(img)
    for r in range(16):
        y0 = r * 16
        off = 8 if (r % 2 == 1) else 0
        for c in range(-1, 18):
            x0 = c * 16 + off
            d = rng.randint(-14, 14)
            col = (max(60, 128 + d), max(28, 48 + d // 2), max(18, 34 + d // 2))
            draw.pieslice((x0, y0 - 4, x0 + 16, y0 + 16), 0, 180, fill=col, outline=(66, 24, 16), width=1)
    _save_q(img, out_path, colors=24, blur=0.5)


def _tex_foam_spillway(out_path: Path, seed: int = 67):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (78, 168, 182))
    draw = ImageDraw.Draw(img)
    for x in range(0, w, 5):
        p = rng.random()
        col = (232, 246, 250) if p > 0.34 else (136, 208, 220) if p > 0.14 else (64, 144, 162)
        draw.rectangle((x, 0, x + rng.randint(2, 5), h), fill=col)
    for _ in range(90):
        ex = rng.randint(0, w - 18)
        ey = rng.randint(150, h - 6)
        draw.ellipse((ex, ey, ex + rng.randint(16, 48), ey + rng.randint(10, 26)), fill=(244, 250, 255))
    _save_q(img, out_path, colors=20, blur=0.9)


def _make_plaque_q(out_path: Path, size: tuple[int, int], lines: list[str], bg, border, fg, font_sizes: list[int], draw_grid: bool = False):
    w, h = size
    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)
    if draw_grid:
        for x in range(0, w, 42):
            draw.line((x, 0, x, h), fill=(44, 52, 64), width=2)
        for y in range(0, h, 42):
            draw.line((0, y, w, y), fill=(40, 48, 58), width=2)
    draw.rectangle((5, 5, w - 6, h - 6), outline=border, width=5)
    if len(lines) == 1:
        f = _pick_font(font_sizes[0], bold=True)
        draw.text((w // 2, h // 2), lines[0], fill=fg, font=f, anchor="mm")
    else:
        f0 = _pick_font(font_sizes[0], bold=True)
        f1 = _pick_font(font_sizes[1], bold=True)
        draw.text((w // 2, int(h * 0.34)), lines[0], fill=fg, font=f0, anchor="mm")
        draw.text((w // 2, int(h * 0.69)), lines[1], fill=fg, font=f1, anchor="mm")
    _save_q(img, out_path, colors=24, blur=0.0)


def _tex_sapa_stone(out_path: Path, seed: int = 73):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (112, 114, 116))
    draw = ImageDraw.Draw(img)
    rows, cols = 12, 6
    rh, cw = h // rows, w // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = c * cw + off + 2
            y0 = r * rh + 2
            d = rng.randint(-18, 18)
            col = (max(80, min(206, 152 + d)), max(80, min(206, 150 + d)), max(78, min(202, 144 + d)))
            draw.rectangle((x0, y0, x0 + cw - 4, y0 + rh - 4), fill=col)
            if rng.random() < 0.20:
                draw.rectangle((x0 + 3, y0 + 3, x0 + cw - 7, y0 + rh - 7), fill=(col[0] - 10, col[1] - 4, col[2] - 14))
    _save_q(img, out_path, colors=20, blur=0.5)


def _tex_sandbag_earth(out_path: Path, seed: int = 83):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (138, 122, 92))
    draw = ImageDraw.Draw(img)
    rh, cw = 20, 44
    for r in range(h // rh + 1):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, w // cw + 2):
            x0 = c * cw + off + 1
            y0 = r * rh + 1
            d = rng.randint(-14, 14)
            col = (max(96, 182 + d), max(84, 162 + d), max(60, 122 + d))
            draw.rounded_rectangle((x0, y0, x0 + cw - 2, y0 + rh - 2), radius=5, fill=col, outline=(104, 90, 66), width=1)
    _save_q(img, out_path, colors=20, blur=0.5)


def _tex_thatch_roof(out_path: Path, seed: int = 97):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (132, 102, 58))
    draw = ImageDraw.Draw(img)
    for y in range(0, h, 8):
        shade = rng.randint(-12, 10)
        draw.line((0, y, w, y), fill=(max(80, 106 + shade), max(60, 78 + shade), max(32, 42 + shade)), width=2)
    for _ in range(950):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 18)
        ln = rng.randint(10, 26)
        d = rng.randint(-26, 28)
        draw.line((x, y, x + rng.randint(-2, 2), y + ln), fill=(max(72, min(214, 152 + d)), max(56, min(176, 118 + d)), max(30, min(108, 66 + d))), width=2)
    _save_q(img, out_path, colors=20, blur=0.4)


def _tex_museum_mural(out_path: Path):
    w, h = 256, 128
    img = Image.new("RGB", (w, h), (186, 134, 72))
    draw = ImageDraw.Draw(img)
    draw.rectangle((4, 4, w - 5, h - 5), outline=(124, 72, 34), width=4)
    # Họa tiết Trống Đồng + sóng núi tượng trưng 54 dân tộc Việt Nam
    cx, cy = w // 2, h // 2
    for r, col in [(48, (148, 86, 40)), (38, (226, 184, 92)), (22, (162, 56, 36)), (12, (244, 206, 98))]:
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=4)
    for k in range(12):
        a = k * math.pi / 6.0
        draw.line((cx + int(math.cos(a) * 16), cy + int(math.sin(a) * 16), cx + int(math.cos(a) * 44), cy + int(math.sin(a) * 44)), fill=(238, 198, 96), width=2)
    for sx in range(18, 88, 22):
        draw.polygon([(sx, h - 14), (sx + 10, 32), (sx + 20, h - 14)], fill=(138, 66, 38))
        draw.polygon([(w - sx - 20, h - 14), (w - sx - 10, 32), (w - sx, h - 14)], fill=(138, 66, 38))
    _save_q(img, out_path, colors=24, blur=0.0)


def _tex_imperial_yellow_tile(out_path: Path, seed: int = 101):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (168, 108, 18))
    draw = ImageDraw.Draw(img)
    for x in range(0, w, 16):
        d = rng.randint(-12, 12)
        draw.rectangle((x + 1, 0, x + 13, h), fill=(min(252, 232 + d), min(202, 168 + d), max(14, 34 + d // 2)))
        draw.line((x + 4, 0, x + 4, h), fill=(252, 212, 92), width=2)
    for y in range(0, h, 24):
        draw.line((0, y, w, y), fill=(138, 84, 16), width=2)
    _save_q(img, out_path, colors=20, blur=0.4)


def _tex_cham_brick(out_path: Path, seed: int = 109):
    """Mạch gạch Chăm nhỏ sắc nét, màu cam đất nung ấm (loại bỏ vệt sọc ván gỗ)."""
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (146, 68, 34))
    draw = ImageDraw.Draw(img)
    rows, cols = 32, 16
    rh, cw = h // rows, w // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 1, r * rh + 1
            d = rng.randint(-12, 12)
            col = (
                max(130, min(232, 204 + d)),
                max(58, min(140, 102 + d // 2)),
                max(26, min(88, 52 + d // 3)),
            )
            draw.rectangle((x0, y0, x0 + cw - 1, y0 + rh - 1), fill=col)
    _save_q(img, out_path, colors=20, blur=0.25)


def _tex_hoabinh_dam_face(out_path: Path):
    """Mặt mái đá đổ đập Hòa Bình với dòng chữ 'THỦY ĐIỆN HÒA BÌNH' màu trắng rõ nét."""
    w, h = 512, 256
    rng = random.Random(205)
    img = Image.new("RGB", (w, h), (64, 68, 72))
    draw = ImageDraw.Draw(img)
    for _ in range(900):
        x, y = rng.randint(0, w - 6), rng.randint(0, h - 6)
        v = rng.randint(-14, 14)
        draw.rectangle((x, y, x + rng.randint(3, 8), y + rng.randint(2, 5)), fill=(64 + v, 68 + v, 72 + v))
    for sy in (48, 184, 224):
        draw.line((0, sy, w, sy), fill=(158, 162, 166), width=3)
    f_big = _pick_font(34, bold=True)
    f_sm = _pick_font(22, bold=True)
    draw.text((w // 2, int(h * 0.42)), "THỦY ĐIỆN HÒA BÌNH", fill=(246, 248, 250), font=f_big, anchor="mm")
    draw.text((w // 2, int(h * 0.58)), "EVN", fill=(246, 248, 250), font=f_sm, anchor="mm")
    _save_q(img, out_path, colors=24, blur=0.0)


def _tex_basalt_stone(out_path: Path, seed: int = 113):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (48, 46, 48))
    draw = ImageDraw.Draw(img)
    for _ in range(520):
        x, y, r = rng.randint(0, w), rng.randint(0, h), rng.randint(4, 16)
        d = rng.randint(-18, 22)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(max(22, 54 + d), max(20, 50 + d), max(20, 50 + d)))
    _save_q(img, out_path, colors=20, blur=0.7)


def _tex_ho_granite(out_path: Path, seed: int = 127):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (62, 66, 70))
    draw = ImageDraw.Draw(img)
    rows, cols = 6, 3
    rh, cw = h // rows, w // cols
    for r in range(rows):
        off = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off + 3, r * rh + 3
            d = rng.randint(-16, 16)
            col = (max(62, 108 + d), max(64, 112 + d), max(66, 114 + d))
            draw.rectangle((x0, y0, x0 + cw - 6, y0 + rh - 6), fill=col)
            draw.line((x0, y0, x0 + cw - 6, y0), fill=(min(168, col[0] + 18), min(170, col[1] + 18), min(172, col[2] + 18)), width=2)
    _save_q(img, out_path, colors=20, blur=0.5)


def _tex_divine_eye(out_path: Path):
    w = h = 256
    img = Image.new("RGB", (w, h), (38, 118, 198))
    draw = ImageDraw.Draw(img)
    cx, cy = w // 2, h // 2
    for i in range(16):
        a = i * math.pi / 8.0
        draw.line((cx, cy, cx + int(math.cos(a) * 165), cy + int(math.sin(a) * 165)), fill=(246, 214, 96), width=5)
    draw.rectangle((6, 6, w - 7, h - 7), outline=(238, 196, 68), width=8)
    draw.ellipse((46, 78, w - 46, h - 78), fill=(252, 250, 246), outline=(22, 34, 48), width=5)
    draw.ellipse((94, 94, w - 94, h - 94), fill=(36, 72, 118))
    draw.ellipse((112, 112, w - 112, h - 112), fill=(18, 22, 28))
    draw.ellipse((120, 108, 134, 122), fill=(255, 255, 255))
    _save_q(img, out_path, colors=20, blur=0.0)


def _tex_artichoke_glass(out_path: Path):
    w = h = 256
    img = Image.new("RGB", (w, h), (24, 92, 68))
    draw = ImageDraw.Draw(img)
    step = 32
    for x in range(-h, w + h, step):
        draw.line((x, 0, x + h, h), fill=(116, 204, 148), width=3)
        draw.line((x + h, 0, x, h), fill=(96, 184, 128), width=3)
    for y in range(0, h, step):
        draw.line((0, y, w, y), fill=(18, 62, 46), width=2)
    _save_q(img, out_path, colors=16, blur=0.0)


def _tex_sunflower_grid(out_path: Path):
    w = h = 256
    img = Image.new("RGB", (w, h), (236, 178, 32))
    draw = ImageDraw.Draw(img)
    step = 32
    for x in range(-h, w + h, step):
        draw.line((x, 0, x + h, h), fill=(182, 118, 18), width=3)
        draw.line((x + h, 0, x, h), fill=(252, 224, 88), width=2)
    _save_q(img, out_path, colors=16, blur=0.0)


def _tex_dalat_clock(out_path: Path):
    w = h = 256
    img = Image.new("RGB", (w, h), (242, 238, 226))
    draw = ImageDraw.Draw(img)
    cx, cy = w // 2, h // 2
    draw.ellipse((10, 10, w - 10, h - 10), fill=(252, 250, 245), outline=(44, 36, 28), width=10)
    for k in range(12):
        a = k * math.pi / 6.0
        r0 = 86 if k % 3 else 78
        draw.line((cx + int(math.cos(a) * r0), cy + int(math.sin(a) * r0), cx + int(math.cos(a) * 102), cy + int(math.sin(a) * 102)), fill=(32, 28, 24), width=6 if k % 3 == 0 else 4)
    draw.line((cx, cy, cx - 42, cy - 38), fill=(24, 22, 20), width=8)
    draw.line((cx, cy, cx + 56, cy - 52), fill=(24, 22, 20), width=5)
    draw.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=(148, 36, 28))
    _save_q(img, out_path, colors=16, blur=0.0)


def _tex_khmer_gold_roof(out_path: Path, seed: int = 131):
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (192, 92, 22))
    draw = ImageDraw.Draw(img)
    rh, cw = 16, 16
    for r in range(h // rh):
        off = 8 if (r % 2) else 0
        for c in range(-1, w // cw + 2):
            x0, y0 = c * cw + off, r * rh
            d = rng.randint(-12, 12)
            col = (min(252, 232 + d), min(186, 134 + d), max(14, 28 + d // 2))
            if r % 4 == 0:
                col = (max(14, 34 + d // 2), min(192, 146 + d), max(38, 72 + d // 2))
            draw.polygon([(x0 + 8, y0), (x0 + 16, y0 + 8), (x0 + 8, y0 + 16), (x0, y0 + 8)], fill=col, outline=(128, 56, 16))
    _save_q(img, out_path, colors=20, blur=0.0)


def generate_batch2_hd_textures(force: bool = False) -> dict[str, Path]:
    TMP_TEX_DIR.mkdir(parents=True, exist_ok=True)
    specs = {
        "terracotta_carved": TMP_TEX_DIR / "hd_terracotta_carved_256.png",
        "old_plaster": TMP_TEX_DIR / "hd_old_plaster_grey_256.png",
        "ochre_french": TMP_TEX_DIR / "hd_ochre_french_256.png",
        "slate_mansard": TMP_TEX_DIR / "hd_slate_mansard_256.png",
        "black_curtain": TMP_TEX_DIR / "hd_black_curtain_wall_256.png",
        "roof_aged": TMP_TEX_DIR / "hd_roof_tiles_aged_256.png",
        "foam_spillway": TMP_TEX_DIR / "hd_foam_spillway_256.png",
        "sapa_stone": TMP_TEX_DIR / "hd_sapa_stone_256.png",
        "sandbag_earth": TMP_TEX_DIR / "hd_sandbag_256.png",
        "thatch_roof": TMP_TEX_DIR / "hd_thatch_roof_256.png",
        "museum_mural": TMP_TEX_DIR / "hd_museum_mural_256.png",
        "sign_bao_tang_qn": TMP_TEX_DIR / "hd_sign_bao_tang_qn_512.png",
        "plq_den_hung": TMP_TEX_DIR / "hd_plaque_den_hung.png",
        "plq_den_do": TMP_TEX_DIR / "hd_plaque_den_do.png",
        "plq_xich_dang": TMP_TEX_DIR / "hd_plaque_xich_dang.png",
        "plq_kiep_bac": TMP_TEX_DIR / "hd_plaque_kiep_bac.png",
        "plq_bach_dang": TMP_TEX_DIR / "hd_plaque_bach_dang.png",
        "plq_hoa_phong": TMP_TEX_DIR / "hd_plaque_hoa_phong.png",
        "plq_hoa_binh": TMP_TEX_DIR / "hd_plaque_hoa_binh.png",
        "plq_dbp": TMP_TEX_DIR / "hd_plaque_dbp.png",
        "plq_fansipan": TMP_TEX_DIR / "hd_plaque_fansipan.png",
        "plq_le_loi": TMP_TEX_DIR / "hd_plaque_le_loi.png",
        "plq_vua_meo": TMP_TEX_DIR / "hd_plaque_vua_meo.png",
        "plq_ban_gioc": TMP_TEX_DIR / "hd_plaque_ban_gioc.png",
        "plq_pac_bo": TMP_TEX_DIR / "hd_plaque_pac_bo.png",
        "plq_huu_nghi": TMP_TEX_DIR / "hd_plaque_huu_nghi.png",
        "plq_ky_cung": TMP_TEX_DIR / "hd_plaque_ky_cung.png",
        "imperial_yellow_tile": TMP_TEX_DIR / "hd_imperial_yellow_tile_256.png",
        "cham_brick": TMP_TEX_DIR / "hd_cham_brick_256.png",
        "basalt_stone": TMP_TEX_DIR / "hd_basalt_stone_256.png",
        "ho_granite": TMP_TEX_DIR / "hd_ho_granite_256.png",
        "plq_thanh_nha_ho": TMP_TEX_DIR / "hd_plaque_thanh_nha_ho.png",
        "plq_lang_sen": TMP_TEX_DIR / "hd_plaque_lang_sen.png",
        "plq_dong_loc": TMP_TEX_DIR / "hd_plaque_dong_loc.png",
        "plq_ngo_mon": TMP_TEX_DIR / "hd_plaque_ngo_mon.png",
        "plq_hoang_sa": TMP_TEX_DIR / "hd_plaque_hoang_sa.png",
        "plq_lam_kinh": TMP_TEX_DIR / "hd_plaque_lam_kinh.png",
        "divine_eye": TMP_TEX_DIR / "hd_divine_eye_256.png",
        "artichoke_glass": TMP_TEX_DIR / "hd_artichoke_glass_256.png",
        "sunflower_grid": TMP_TEX_DIR / "hd_sunflower_grid_256.png",
        "dalat_clock": TMP_TEX_DIR / "hd_dalat_clock_256.png",
        "khmer_gold_roof": TMP_TEX_DIR / "hd_khmer_gold_roof_256.png",
        "plq_tran_bien": TMP_TEX_DIR / "hd_plaque_tran_bien.png",
        "plq_quang_trung": TMP_TEX_DIR / "hd_plaque_quang_trung.png",
        "plq_rach_gia": TMP_TEX_DIR / "hd_plaque_rach_gia.png",
        "plq_ba_chua_xu": TMP_TEX_DIR / "hd_plaque_ba_chua_xu.png",
        "plq_vinh_trang": TMP_TEX_DIR / "hd_plaque_vinh_trang.png",
        "plq_nguyen_sinh_sac": TMP_TEX_DIR / "hd_plaque_nguyen_sinh_sac.png",
        "dam_hoabinh_face": TMP_TEX_DIR / "hd_dam_hoabinh_face_512.png",
        "plq_quang_trung_black": TMP_TEX_DIR / "hd_plaque_qt_black.png",
        "plq_vinh_uncle": TMP_TEX_DIR / "hd_plaque_vinh_uncle.png",
        "stele_hoang_sa": TMP_TEX_DIR / "hd_stele_hoang_sa.png",
    }
    if not force and all(p.exists() for p in specs.values()):
        return specs
    if not HAS_PIL:
        py_cmd = (
            f"import sys; sys.path.insert(0, r'{THIS_DIR}'); "
            "import kitbash_vn_hd_extra as e; e.generate_batch2_hd_textures(force=True)"
        )
        subprocess.run(["python", "-c", py_cmd], check=True)
        return specs

    _tex_terracotta_carved(specs["terracotta_carved"])
    _tex_old_plaster_grey(specs["old_plaster"])
    _tex_ochre_french(specs["ochre_french"])
    _tex_slate_mansard(specs["slate_mansard"])
    _tex_black_curtain_wall(specs["black_curtain"])
    _tex_roof_tiles_aged(specs["roof_aged"])
    _tex_foam_spillway(specs["foam_spillway"])
    _tex_sapa_stone(specs["sapa_stone"])
    _tex_sandbag_earth(specs["sandbag_earth"])
    _tex_thatch_roof(specs["thatch_roof"])
    _tex_museum_mural(specs["museum_mural"])
    _tex_imperial_yellow_tile(specs["imperial_yellow_tile"])
    _tex_cham_brick(specs["cham_brick"])
    _tex_basalt_stone(specs["basalt_stone"])
    _tex_ho_granite(specs["ho_granite"])
    _tex_divine_eye(specs["divine_eye"])
    _tex_artichoke_glass(specs["artichoke_glass"])
    _tex_sunflower_grid(specs["sunflower_grid"])
    _tex_dalat_clock(specs["dalat_clock"])
    _tex_khmer_gold_roof(specs["khmer_gold_roof"])

    _make_plaque_q(
        specs["sign_bao_tang_qn"], (512, 256), ["BẢO TÀNG", "QUẢNG NINH"],
        bg=(16, 20, 26), border=(84, 96, 112), fg=(248, 250, 252), font_sizes=[54, 54], draw_grid=True,
    )
    _make_plaque_q(specs["plq_den_hung"], (384, 112), ["ĐỀN HÙNG"], (126, 22, 18), (236, 190, 62), (255, 226, 108), [42])
    _make_plaque_q(specs["plq_den_do"], (384, 112), ["ĐỀN ĐÔ · LÝ BÁT ĐẾ"], (122, 22, 20), (236, 190, 62), (255, 226, 108), [28])
    _make_plaque_q(specs["plq_xich_dang"], (384, 112), ["VĂN MIẾU XÍCH ĐẰNG"], (186, 184, 174), (68, 66, 62), (28, 28, 28), [26])
    _make_plaque_q(specs["plq_kiep_bac"], (384, 112), ["ĐỀN KIẾP BẠC"], (124, 22, 18), (236, 190, 62), (255, 226, 108), [34])
    _make_plaque_q(specs["plq_bach_dang"], (384, 112), ["BẠCH ĐẰNG GIANG"], (36, 38, 42), (224, 176, 56), (255, 224, 102), [30])
    _make_plaque_q(specs["plq_hoa_phong"], (256, 128), ["HÒA PHONG", "THÁP"], (148, 68, 44), (72, 34, 22), (250, 232, 186), [30, 32])
    _make_plaque_q(specs["plq_hoa_binh"], (384, 112), ["CHỦ TỊCH HỒ CHÍ MINH"], (122, 22, 20), (236, 190, 62), (255, 226, 108), [26])
    _make_plaque_q(specs["plq_dbp"], (384, 112), ["ĐIỆN BIÊN PHỦ · 1954"], (34, 66, 52), (232, 188, 62), (255, 228, 112), [26])
    _make_plaque_q(specs["plq_fansipan"], (384, 112), ["FANSIPAN · 3.143M"], (128, 22, 20), (238, 192, 64), (255, 230, 116), [29])
    _make_plaque_q(specs["plq_le_loi"], (384, 112), ["ĐỀN VUA LÊ THÁI TỔ"], (126, 22, 20), (236, 190, 62), (255, 226, 108), [27])
    _make_plaque_q(specs["plq_vua_meo"], (384, 112), ["DINH THỰ HỌ VƯƠNG"], (74, 58, 42), (222, 180, 74), (252, 232, 152), [27])
    _make_plaque_q(specs["plq_ban_gioc"], (384, 112), ["TRÚC LÂM BẢN GIỐC"], (124, 24, 20), (236, 192, 62), (255, 226, 108), [27])
    _make_plaque_q(specs["plq_pac_bo"], (384, 112), ["PÁC BÓ · SUỐI LÊ-NIN"], (34, 72, 62), (232, 188, 62), (255, 230, 128), [26])
    _make_plaque_q(specs["plq_huu_nghi"], (384, 112), ["CỬA KHẨU HỮU NGHỊ"], (138, 22, 20), (240, 196, 62), (255, 232, 116), [26])
    _make_plaque_q(specs["plq_ky_cung"], (384, 112), ["ĐỀN KỲ CÙNG"], (124, 22, 18), (236, 190, 62), (255, 226, 108), [34])
    _make_plaque_q(specs["plq_thanh_nha_ho"], (384, 112), ["THÀNH NHÀ HỒ · 1397"], (72, 76, 80), (206, 210, 214), (242, 244, 246), [26])
    _make_plaque_q(specs["plq_lang_sen"], (384, 112), ["LÀNG SEN · KIM LIÊN"], (122, 22, 18), (236, 190, 62), (255, 226, 108), [27])
    _make_plaque_q(specs["plq_dong_loc"], (384, 112), ["NGÃ BA ĐỒNG LỘC"], (128, 22, 20), (240, 196, 62), (255, 232, 118), [28])
    _make_plaque_q(specs["plq_ngo_mon"], (384, 112), ["NGỌ MÔN · HUẾ"], (136, 24, 20), (242, 198, 62), (255, 230, 108), [32])
    _make_plaque_q(specs["plq_hoang_sa"], (384, 112), ["HẢI ĐỘI HOÀNG SA"], (22, 68, 118), (240, 196, 62), (255, 232, 120), [28])
    _make_plaque_q(specs["plq_lam_kinh"], (384, 112), ["CỐ ĐÔ LAM KINH"], (126, 22, 18), (236, 190, 62), (255, 226, 108), [30])
    _make_plaque_q(specs["plq_tran_bien"], (384, 112), ["VĂN MIẾU TRẤN BIÊN"], (124, 22, 18), (236, 190, 62), (255, 226, 108), [27])
    _make_plaque_q(specs["plq_quang_trung"], (384, 112), ["HOÀNG ĐẾ QUANG TRUNG"], (126, 22, 18), (240, 196, 62), (255, 232, 116), [24])
    _make_plaque_q(specs["plq_rach_gia"], (384, 112), ["RẠCH GIÁ · KIÊN GIANG"], (128, 22, 20), (238, 192, 62), (255, 228, 112), [26])
    _make_plaque_q(specs["plq_ba_chua_xu"], (384, 112), ["MIẾU BÀ CHÚA XỨ"], (24, 88, 68), (240, 196, 62), (255, 232, 118), [28])
    _make_plaque_q(specs["plq_vinh_trang"], (384, 112), ["CHÙA VĨNH TRÀNG"], (124, 24, 20), (238, 194, 62), (255, 228, 114), [30])
    _make_plaque_q(specs["plq_nguyen_sinh_sac"], (384, 112), ["NGUYỄN SINH SẮC"], (126, 24, 20), (240, 196, 62), (255, 232, 116), [29])
    _tex_hoabinh_dam_face(specs["dam_hoabinh_face"])
    _make_plaque_q(specs["plq_quang_trung_black"], (384, 128), ["HOÀNG ĐẾ QUANG TRUNG", "1753 - 1792"], (34, 28, 20), (196, 152, 62), (236, 198, 96), [22, 24])
    _make_plaque_q(specs["plq_vinh_uncle"], (384, 112), ["BÁC HỒ VỚI QUÊ HƯƠNG"], (128, 32, 28), (222, 178, 68), (252, 232, 148), [25])
    _make_plaque_q(specs["stele_hoang_sa"], (256, 384), ["VẠN LÝ", "HOÀNG SA"], (148, 146, 140), (74, 72, 68), (36, 34, 30), [38, 34])
    return specs


def batch2_hd_mats() -> dict:
    m = highdetail_mats()
    tex = generate_batch2_hd_textures()
    m.update({
        "terracotta_carved": make_textured_pbr_mat("MAT_HD_TERRACOTTA_CARVED", tex["terracotta_carved"], roughness=0.72),
        "old_plaster": make_textured_pbr_mat("MAT_HD_OLD_PLASTER", tex["old_plaster"], roughness=0.80),
        "ochre_french": make_textured_pbr_mat("MAT_HD_OCHRE_FRENCH", tex["ochre_french"], roughness=0.66),
        "slate_mansard": make_textured_pbr_mat("MAT_HD_SLATE_MANSARD", tex["slate_mansard"], roughness=0.52),
        "black_curtain": make_textured_pbr_mat("MAT_HD_BLACK_CURTAIN", tex["black_curtain"], roughness=0.14, metallic=0.38),
        "coal_anthracite": make_pbr_mat("MAT_HD_COAL_ANTHRACITE", (0.045, 0.05, 0.06, 1.0), roughness=0.24, metallic=0.18),
        "roof_aged": make_textured_pbr_mat("MAT_HD_ROOF_AGED", tex["roof_aged"], roughness=0.68),
        "ridge_terracotta": make_pbr_mat("MAT_HD_RIDGE_TERRACOTTA", (0.44, 0.21, 0.14, 1.0), roughness=0.72),
        "ridge_white": m["lime_white"],
        "bronze_bright": make_pbr_mat("MAT_HD_BRONZE_BRIGHT", (0.76, 0.56, 0.22, 1.0), roughness=0.28, metallic=0.84),
        "foam_spillway": make_textured_pbr_mat("MAT_HD_FOAM_SPILLWAY", tex["foam_spillway"], roughness=0.24),
        "poinciana_red": make_pbr_mat("MAT_HD_POINCIANA_RED", (0.88, 0.19, 0.14, 1.0), roughness=0.72),
        "blue_trim": make_pbr_mat("MAT_HD_BLUE_TRIM", (0.20, 0.44, 0.64, 1.0), roughness=0.58),
        "cloud_mist": make_pbr_mat("MAT_HD_CLOUD_MIST", (0.94, 0.96, 0.98, 1.0), roughness=0.90),
        "sail_brown": make_pbr_mat("MAT_HD_SAIL_BROWN", (0.56, 0.22, 0.12, 1.0), roughness=0.76),
        "sign_bao_tang_qn": make_textured_pbr_mat("MAT_HD_SIGN_BTQN", tex["sign_bao_tang_qn"], roughness=0.16, metallic=0.35),
        "plq_den_hung": make_textured_pbr_mat("MAT_HD_PLQ_DH", tex["plq_den_hung"], roughness=0.38),
        "plq_den_do": make_textured_pbr_mat("MAT_HD_PLQ_DD", tex["plq_den_do"], roughness=0.38),
        "plq_xich_dang": make_textured_pbr_mat("MAT_HD_PLQ_XD", tex["plq_xich_dang"], roughness=0.58),
        "plq_kiep_bac": make_textured_pbr_mat("MAT_HD_PLQ_KB", tex["plq_kiep_bac"], roughness=0.38),
        "plq_bach_dang": make_textured_pbr_mat("MAT_HD_PLQ_BD", tex["plq_bach_dang"], roughness=0.38),
        "plq_hoa_phong": make_textured_pbr_mat("MAT_HD_PLQ_HP", tex["plq_hoa_phong"], roughness=0.60),
        "plq_hoa_binh": make_textured_pbr_mat("MAT_HD_PLQ_HB", tex["plq_hoa_binh"], roughness=0.38),
        "sapa_stone": make_textured_pbr_mat("MAT_HD_SAPA_STONE", tex["sapa_stone"], roughness=0.78),
        "sandbag_earth": make_textured_pbr_mat("MAT_HD_SANDBAG_EARTH", tex["sandbag_earth"], roughness=0.88),
        "blossom_pink": make_pbr_mat("MAT_HD_BLOSSOM_PINK", (0.94, 0.46, 0.62, 1.0), roughness=0.74),
        "crane_orange": make_pbr_mat("MAT_HD_CRANE_ORANGE", (0.88, 0.34, 0.08, 1.0), roughness=0.38, metallic=0.30),
        "green_granite": make_pbr_mat("MAT_HD_GREEN_GRANITE", (0.22, 0.38, 0.30, 1.0), roughness=0.62),
        "plq_dbp": make_textured_pbr_mat("MAT_HD_PLQ_DBP", tex["plq_dbp"], roughness=0.38),
        "plq_fansipan": make_textured_pbr_mat("MAT_HD_PLQ_FS", tex["plq_fansipan"], roughness=0.36),
        "plq_le_loi": make_textured_pbr_mat("MAT_HD_PLQ_LL", tex["plq_le_loi"], roughness=0.38),
        "thatch_roof": make_textured_pbr_mat("MAT_HD_THATCH_ROOF", tex["thatch_roof"], roughness=0.92),
        "museum_mural": make_textured_pbr_mat("MAT_HD_MUSEUM_MURAL", tex["museum_mural"], roughness=0.52),
        "plq_vua_meo": make_textured_pbr_mat("MAT_HD_PLQ_VM", tex["plq_vua_meo"], roughness=0.44),
        "plq_ban_gioc": make_textured_pbr_mat("MAT_HD_PLQ_BG", tex["plq_ban_gioc"], roughness=0.38),
        "plq_pac_bo": make_textured_pbr_mat("MAT_HD_PLQ_PB", tex["plq_pac_bo"], roughness=0.40),
        "plq_huu_nghi": make_textured_pbr_mat("MAT_HD_PLQ_HN", tex["plq_huu_nghi"], roughness=0.36),
        "plq_ky_cung": make_textured_pbr_mat("MAT_HD_PLQ_KC", tex["plq_ky_cung"], roughness=0.38),
        "imperial_yellow_tile": make_textured_pbr_mat("MAT_HD_IMPERIAL_YELLOW", tex["imperial_yellow_tile"], roughness=0.30, metallic=0.14),
        "cham_brick": make_textured_pbr_mat("MAT_HD_CHAM_BRICK", tex["cham_brick"], roughness=0.72),
        "basalt_stone": make_textured_pbr_mat("MAT_HD_BASALT_STONE", tex["basalt_stone"], roughness=0.84),
        "ho_granite": make_textured_pbr_mat("MAT_HD_HO_GRANITE", tex["ho_granite"], roughness=0.78),
        "plq_thanh_nha_ho": make_textured_pbr_mat("MAT_HD_PLQ_TNH", tex["plq_thanh_nha_ho"], roughness=0.56),
        "plq_lang_sen": make_textured_pbr_mat("MAT_HD_PLQ_LS", tex["plq_lang_sen"], roughness=0.38),
        "plq_dong_loc": make_textured_pbr_mat("MAT_HD_PLQ_DL", tex["plq_dong_loc"], roughness=0.38),
        "plq_ngo_mon": make_textured_pbr_mat("MAT_HD_PLQ_NM", tex["plq_ngo_mon"], roughness=0.34),
        "plq_hoang_sa": make_textured_pbr_mat("MAT_HD_PLQ_HS", tex["plq_hoang_sa"], roughness=0.38),
        "plq_lam_kinh": make_textured_pbr_mat("MAT_HD_PLQ_LK", tex["plq_lam_kinh"], roughness=0.38),
        "divine_eye": make_textured_pbr_mat("MAT_HD_DIVINE_EYE", tex["divine_eye"], roughness=0.34),
        "artichoke_glass": make_textured_pbr_mat("MAT_HD_ARTICHOKE_GLASS", tex["artichoke_glass"], roughness=0.14, metallic=0.35),
        "sunflower_grid": make_textured_pbr_mat("MAT_HD_SUNFLOWER_GRID", tex["sunflower_grid"], roughness=0.18, metallic=0.28),
        "dalat_clock": make_textured_pbr_mat("MAT_HD_DALAT_CLOCK", tex["dalat_clock"], roughness=0.36),
        "khmer_gold_roof": make_textured_pbr_mat("MAT_HD_KHMER_GOLD", tex["khmer_gold_roof"], roughness=0.30, metallic=0.22),
        "plq_tran_bien": make_textured_pbr_mat("MAT_HD_PLQ_TB", tex["plq_tran_bien"], roughness=0.38),
        "plq_quang_trung": make_textured_pbr_mat("MAT_HD_PLQ_QT", tex["plq_quang_trung"], roughness=0.38),
        "plq_rach_gia": make_textured_pbr_mat("MAT_HD_PLQ_RG", tex["plq_rach_gia"], roughness=0.38),
        "plq_ba_chua_xu": make_textured_pbr_mat("MAT_HD_PLQ_BCX", tex["plq_ba_chua_xu"], roughness=0.36),
        "plq_vinh_trang": make_textured_pbr_mat("MAT_HD_PLQ_VT", tex["plq_vinh_trang"], roughness=0.38),
        "plq_nguyen_sinh_sac": make_textured_pbr_mat("MAT_HD_PLQ_NSS", tex["plq_nguyen_sinh_sac"], roughness=0.38),
        "dam_hoabinh_face": make_textured_pbr_mat("MAT_HD_DAM_HB_FACE", tex["dam_hoabinh_face"], roughness=0.84),
        "plq_quang_trung_black": make_textured_pbr_mat("MAT_HD_PLQ_QT_BLACK", tex["plq_quang_trung_black"], roughness=0.36, metallic=0.35),
        "plq_vinh_uncle": make_textured_pbr_mat("MAT_HD_PLQ_VINH", tex["plq_vinh_uncle"], roughness=0.42),
        "stele_hoang_sa": make_textured_pbr_mat("MAT_HD_STELE_HS", tex["stele_hoang_sa"], roughness=0.76),
        "statue_bronze": make_pbr_mat("MAT_HD_STATUE_BRONZE", (0.32, 0.22, 0.12, 1.0), roughness=0.48, metallic=0.62),
        "statue_bronze_red": make_pbr_mat("MAT_HD_STATUE_BRONZE_RED", (0.38, 0.20, 0.13, 1.0), roughness=0.44, metallic=0.65),
        "statue_granite_light": make_pbr_mat("MAT_HD_STATUE_GRANITE_LIGHT", (0.76, 0.76, 0.74, 1.0), roughness=0.74, metallic=0.0),
        "statue_stone_bluegrey": make_pbr_mat("MAT_HD_STATUE_BLUEGREY", (0.45, 0.50, 0.52, 1.0), roughness=0.76, metallic=0.0),
        "statue_sandstone": make_pbr_mat("MAT_HD_STATUE_SANDSTONE", (0.66, 0.65, 0.62, 1.0), roughness=0.78, metallic=0.0),
        "black_granite_polished": make_pbr_mat("MAT_HD_BLACK_GRANITE", (0.06, 0.065, 0.075, 1.0), roughness=0.22, metallic=0.10),
        "roof_glazed_green": make_pbr_mat("MAT_HD_ROOF_GLAZED_GREEN", (0.08, 0.36, 0.22, 1.0), roughness=0.34, metallic=0.08),
        "rockfill_dark": make_pbr_mat("MAT_HD_ROCKFILL_DARK", (0.24, 0.25, 0.27, 1.0), roughness=0.84, metallic=0.0),
        "lime_grey": make_pbr_mat("MAT_HD_LIME_GREY", (0.54, 0.53, 0.50, 1.0), roughness=0.80, metallic=0.0),
        "bamboo_raft": make_pbr_mat("MAT_HD_BAMBOO_RAFT", (0.62, 0.52, 0.28, 1.0), roughness=0.78, metallic=0.0),
    })
    return m


# ---------------------------------------------------------------------------
# 2. Tiện ích hình học điêu khắc High-Detail
# ---------------------------------------------------------------------------

def create_sculpted_hillside(
    name: str,
    width: float,
    depth: float,
    height: float,
    profile_fn,
    seg_x: int = 20,
    seg_y: int = 16,
    noise_amp: float = 0.035,
    seed: int = 1,
    location=(0.0, 0.0, 0.0),
    mat_grass=None,
    mat_rock=None,
    parent=None,
):
    """Khối đồi núi hữu cơ khép kín đáy Z=0; mặt dốc gán mat_rock, mặt thoai thoải gán mat_grass."""
    bm = bmesh.new()
    top_g, bot_g = [], []
    hw, hd = width * 0.5, depth * 0.5
    for ix in range(seg_x + 1):
        u = ix / seg_x
        x = -hw + u * width
        t_row, b_row = [], []
        for iy in range(seg_y + 1):
            v = iy / seg_y
            y = -hd + v * depth
            p_h = max(0.0, float(profile_fn(u * 2.0 - 1.0, v * 2.0 - 1.0)))
            nv = noise.fractal(Vector((x * 3.1 + seed * 7.3, y * 3.1 + seed * 3.9, 0.5)), 0.9, 2.0, 3)
            z = max(0.008, p_h * height + noise_amp * nv * min(1.0, p_h * 2.0))
            t_row.append(bm.verts.new((x, y, z)))
            b_row.append(bm.verts.new((x, y, 0.0)))
        top_g.append(t_row)
        bot_g.append(b_row)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for ix in range(seg_x):
        for iy in range(seg_y):
            f = bm.faces.new((top_g[ix][iy], top_g[ix + 1][iy], top_g[ix + 1][iy + 1], top_g[ix][iy + 1]))
            f.normal_update()
            is_rock = (mat_rock is not None and f.normal.z < 0.56)
            f.material_index = 1 if is_rock else 0
            for lp in f.loops:
                lp[uv_layer].uv = (lp.vert.co.x / max(0.1, width) + 0.5, lp.vert.co.y / max(0.1, depth) + 0.5)

    side_mat_idx = 1 if mat_rock is not None else 0
    for ix in range(seg_x):
        f1 = bm.faces.new((bot_g[ix][0], bot_g[ix + 1][0], top_g[ix + 1][0], top_g[ix][0]))
        f2 = bm.faces.new((top_g[ix][seg_y], top_g[ix + 1][seg_y], bot_g[ix + 1][seg_y], bot_g[ix][seg_y]))
        for f in (f1, f2):
            f.material_index = side_mat_idx
            for lp in f.loops:
                lp[uv_layer].uv = (lp.vert.co.x / max(0.1, width) + 0.5, lp.vert.co.z / max(0.1, height))
    for iy in range(seg_y):
        f1 = bm.faces.new((top_g[0][iy], top_g[0][iy + 1], bot_g[0][iy + 1], bot_g[0][iy]))
        f2 = bm.faces.new((bot_g[seg_x][iy], bot_g[seg_x][iy + 1], top_g[seg_x][iy + 1], top_g[seg_x][iy]))
        for f in (f1, f2):
            f.material_index = side_mat_idx
            for lp in f.loops:
                lp[uv_layer].uv = (lp.vert.co.y / max(0.1, depth) + 0.5, lp.vert.co.z / max(0.1, height))
    bm.faces.new((bot_g[0][0], bot_g[0][seg_y], bot_g[seg_x][seg_y], bot_g[seg_x][0])).material_index = side_mat_idx

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate(clean_customdata=True)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.data.materials.append(mat_grass or mat_rock)
    if mat_rock is not None:
        obj.data.materials.append(mat_rock)
    link_to_parent(obj, parent)
    apply_weighted_smooth(obj)
    return obj


def create_sculpted_karst_islet(
    name: str,
    profile_pts: list[tuple[float, float, float, float, float]],
    segs: int = 24,
    noise_amp: float = 0.12,
    strata_amp: float = 0.04,
    seed: int = 1,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mat_rock=None,
    mat_moss=None,
    moss_z_ratio: float = 0.65,
    parent=None,
):
    """Khối núi đá vôi / hòn đảo điêu khắc theo list (z, cx, cy, rx, ry) có phân tầng & chỏm rêu đỉnh."""
    bm = bmesh.new()
    z_max = max(p[0] for p in profile_pts)
    z_min = min(p[0] for p in profile_pts)
    h_span = max(0.05, z_max - z_min)
    rings = []
    for ir, (z, cx, cy, rx, ry) in enumerate(profile_pts):
        t = (z - z_min) / h_span
        strata = 1.0 + strata_amp * math.sin(t * math.pi * 6.0 + seed)
        row = []
        for iseg in range(segs):
            a = 2.0 * math.pi * iseg / segs
            p_s = Vector((math.cos(a) * 2.1 + seed * 5.7, math.sin(a) * 2.1 + seed * 3.1, t * 3.5))
            nv = noise.fractal(p_s, 0.9, 2.1, 3)
            disp = strata * (1.0 + noise_amp * nv * (0.28 + 0.72 * math.sin(min(1.0, t) * math.pi)))
            x = cx + rx * math.cos(a) * disp
            y = cy + ry * math.sin(a) * disp
            row.append(bm.verts.new((x, y, z)))
        rings.append(row)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for ir in range(len(rings) - 1):
        t_mid = (profile_pts[ir][0] + profile_pts[ir + 1][0]) * 0.5
        t_norm = (t_mid - z_min) / h_span
        for iseg in range(segs):
            nseg = (iseg + 1) % segs
            f = bm.faces.new((rings[ir][iseg], rings[ir][nseg], rings[ir + 1][nseg], rings[ir + 1][iseg]))
            f.normal_update()
            is_moss = (mat_moss is not None and f.normal.z > 0.44 and t_norm >= moss_z_ratio)
            f.material_index = 1 if is_moss else 0
            for lp in f.loops:
                co = lp.vert.co
                if is_moss:
                    lp[uv_layer].uv = (co.x * 1.8 + 0.5, co.y * 1.8 + 0.5)
                else:
                    lp[uv_layer].uv = ((co.x + co.y) * 1.6 + 0.5, co.z * 1.4)

    f_bot = bm.faces.new(list(reversed(rings[0])))
    f_bot.material_index = 0
    f_top = bm.faces.new(rings[-1])
    f_top.material_index = 1 if mat_moss is not None else 0
    for lp in f_top.loops:
        lp[uv_layer].uv = (lp.vert.co.x * 1.8 + 0.5, lp.vert.co.y * 1.8 + 0.5)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate(clean_customdata=True)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    obj.data.materials.append(mat_rock)
    if mat_moss is not None:
        obj.data.materials.append(mat_moss)
    link_to_parent(obj, parent)
    apply_weighted_smooth(obj)
    return obj


def create_vn_stupa_tier_roof(
    name: str,
    inner_r: float,
    outer_r: float,
    height: float,
    sides: int = 4,
    upturn: float = 0.020,
    thickness: float = 0.014,
    location=(0.0, 0.0, 0.0),
    rot_z: float = 0.0,
    mat_roof=None,
    mat_ridge=None,
    parent=None,
):
    """Mái tháp đa giác cong vểnh góc (4 cạnh cho Bình Sơn/Phổ Minh/Hòa Phong; 6 cạnh cho Bái Đính)."""
    bm = bmesh.new()
    rings_n = 4
    top_rings, bot_rings = [], []
    for ir in range(rings_n + 1):
        t = ir / rings_n  # 0 sát thân, 1 ngoài mép đao
        r = inner_r + (outer_r - inner_r) * t
        z = height * ((1.0 - t) ** 1.55) + upturn * (t ** 3.2)
        t_row, b_row = [], []
        for s in range(sides):
            a = rot_z + (2.0 * math.pi * s / sides)
            corner_lift = upturn * 0.55 * (t ** 3.0)
            t_row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z + corner_lift)))
            b_row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z + corner_lift - thickness)))
            # thêm điểm giữa cạnh võng thấp hơn góc
            a_mid = rot_z + (2.0 * math.pi * (s + 0.5) / sides)
            r_mid = r * math.cos(math.pi / sides)
            z_mid = height * ((1.0 - t) ** 1.55) - upturn * 0.10 * t
            t_row.append(bm.verts.new((r_mid * math.cos(a_mid), r_mid * math.sin(a_mid), z_mid)))
            b_row.append(bm.verts.new((r_mid * math.cos(a_mid), r_mid * math.sin(a_mid), z_mid - thickness)))
        top_rings.append(t_row)
        bot_rings.append(b_row)

    n_pts = sides * 2
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for ir in range(rings_n):
        for i in range(n_pts):
            ni = (i + 1) % n_pts
            f1 = bm.faces.new((top_rings[ir][i], top_rings[ir][ni], top_rings[ir + 1][ni], top_rings[ir + 1][i]))
            f2 = bm.faces.new((bot_rings[ir][i], bot_rings[ir + 1][i], bot_rings[ir + 1][ni], bot_rings[ir][ni]))
            f1.material_index = 0
            f2.material_index = 0
            for f in (f1, f2):
                for lp in f.loops:
                    lp[uv_layer].uv = (lp.vert.co.x / max(0.05, outer_r * 2) + 0.5, lp.vert.co.y / max(0.05, outer_r * 2) + 0.5)

    for i in range(n_pts):
        ni = (i + 1) % n_pts
        f_out = bm.faces.new((bot_rings[rings_n][i], top_rings[rings_n][i], top_rings[rings_n][ni], bot_rings[rings_n][ni]))
        f_in = bm.faces.new((top_rings[0][i], bot_rings[0][i], bot_rings[0][ni], top_rings[0][ni]))
        f_out.material_index = 1 if mat_ridge is not None else 0
        f_in.material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate(clean_customdata=True)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.data.materials.append(mat_roof)
    if mat_ridge is not None:
        obj.data.materials.append(mat_ridge)
    link_to_parent(obj, parent)
    for p in obj.data.polygons:
        p.use_smooth = False

    # Sống mái góc nổi nhẹ để thấy rõ góc đao khi nhìn từ xa
    if mat_ridge is not None:
        for s in range(sides):
            a = rot_z + 2.0 * math.pi * s / sides
            p0 = Vector((inner_r * math.cos(a), inner_r * math.sin(a), height + 0.004))
            p1 = Vector((outer_r * 1.02 * math.cos(a), outer_r * 1.02 * math.sin(a), upturn * 1.55 + 0.004))
            dv = p1 - p0
            mid = (p0 + p1) * 0.5
            rot = dv.to_track_quat("Z", "Y").to_euler()
            create_cylinder(f"{name}_Hip_{s}", 0.0055, 0.004, dv.length, 5, (mid.x + location[0], mid.y + location[1], mid.z + location[2]), rotation=rot, mat=mat_ridge, parent=parent, bevel=0.0)
    return obj


def create_sculpted_hero_statue(
    name: str,
    scale: float = 1.0,
    pose: str = "pointing",
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mat=None,
    parent=None,
):
    """Tượng đài anh hùng / Bác Hồ điêu khắc nhiều vòng cắt áo choàng & tay chân rõ dáng."""
    grp = create_empty(name, location=location, parent=parent)
    grp.rotation_euler = rotation
    s = scale

    bm = bmesh.new()
    segs = 14
    # Loft phần áo dài / áo choàng xếp nếp từ đế lên vai (z=0..0.34)
    profile = [
        (0.00, 0.072, 0.062, 0.0, 0.0),
        (0.05, 0.068, 0.058, 0.0, 0.0),
        (0.14, 0.058, 0.048, 0.0, 0.0),
        (0.22, 0.050, 0.042, 0.0, -0.004),
        (0.29, 0.064, 0.046, 0.0, -0.006),
        (0.34, 0.072, 0.044, 0.0, -0.004),
        (0.365, 0.036, 0.030, 0.0, -0.002),
        (0.39, 0.022, 0.022, 0.0, 0.0),
    ]
    rings = []
    for z, rx, ry, cx, cy in profile:
        row = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            pleat = 1.0 + (0.09 * math.cos(a * 5.0) if z < 0.22 else 0.0)
            row.append(bm.verts.new(((cx + rx * pleat * math.cos(a)) * s, (cy + ry * pleat * math.sin(a)) * s, z * s)))
        rings.append(row)
    for ir in range(len(rings) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[ir][i], rings[ir][ni], rings[ir + 1][ni], rings[ir + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_BodyMesh")
    bm.to_mesh(mesh)
    bm.free()
    body = bpy.data.objects.new(f"{name}_Body", mesh)
    if mat:
        body.data.materials.append(mat)
    link_to_parent(body, grp)
    apply_weighted_smooth(body)

    # Đầu & mũ/tóc cân đối
    bm_h = bmesh.new()
    bmesh.ops.create_uvsphere(bm_h, u_segments=12, v_segments=8, radius=0.036 * s)
    for v in bm_h.verts:
        v.co.z *= 1.18
        v.co.y *= 1.05
    mh = bpy.data.meshes.new(f"{name}_HeadMesh")
    bm_h.to_mesh(mh)
    bm_h.free()
    head = bpy.data.objects.new(f"{name}_Head", mh)
    head.location = (0, -0.002 * s, 0.422 * s)
    if mat:
        head.data.materials.append(mat)
    link_to_parent(head, grp)
    apply_weighted_smooth(head)

    # Cánh tay theo tư thế (liền khớp vai -> khuỷu -> cẳng tay)
    if pose == "pointing":
        create_cylinder(f"{name}_ArmR1", 0.015 * s, 0.013 * s, 0.095 * s, 8, (0.068 * s, -0.022 * s, 0.326 * s), rotation=(1.05, 0.0, -0.18), mat=mat, parent=grp, bevel=0.0)
        create_cylinder(f"{name}_ArmR2", 0.013 * s, 0.009 * s, 0.092 * s, 8, (0.082 * s, -0.082 * s, 0.365 * s), rotation=(1.20, 0.0, -0.14), mat=mat, parent=grp, bevel=0.0)
        create_cylinder(f"{name}_ArmL", 0.015 * s, 0.012 * s, 0.120 * s, 8, (-0.064 * s, -0.010 * s, 0.285 * s), rotation=(0.18, 0.12, 0.0), mat=mat, parent=grp, bevel=0.0)
    elif pose == "sword":
        create_cylinder(f"{name}_ArmR", 0.015 * s, 0.012 * s, 0.11 * s, 8, (0.072 * s, -0.032 * s, 0.33 * s), rotation=(0.95, 0.0, -0.28), mat=mat, parent=grp, bevel=0.0)
        create_crisp_box(f"{name}_Sword", (0.010 * s, 0.018 * s, 0.21 * s), (0.088 * s, -0.078 * s, 0.39 * s), rotation=(0.55, 0.08, -0.20), mat=mat, parent=grp)
        create_cylinder(f"{name}_ArmL", 0.015 * s, 0.012 * s, 0.11 * s, 8, (-0.066 * s, -0.022 * s, 0.295 * s), rotation=(0.45, 0.25, 0.0), mat=mat, parent=grp, bevel=0.0)
    else:  # scroll
        create_cylinder(f"{name}_ArmR", 0.015 * s, 0.012 * s, 0.11 * s, 8, (0.062 * s, -0.035 * s, 0.30 * s), rotation=(0.82, 0.12, 0.0), mat=mat, parent=grp, bevel=0.0)
        create_cylinder(f"{name}_ArmL", 0.015 * s, 0.012 * s, 0.11 * s, 8, (-0.062 * s, -0.032 * s, 0.31 * s), rotation=(0.95, -0.18, 0.0), mat=mat, parent=grp, bevel=0.0)
        create_cylinder(f"{name}_Scroll", 0.011 * s, 0.011 * s, 0.095 * s, 8, (0.0, -0.068 * s, 0.29 * s), rotation=(0, math.pi * 0.5, 0.2), mat=mat, parent=grp, bevel=0.0)
    return grp


def create_bronze_incense_burner(name: str, scale: float = 1.0, location=(0, 0, 0), mat_bronze=None, mat_stone=None, parent=None):
    """Đỉnh đồng / lư hương 3 chân quỳ trên bệ đá, thân bầu & nắp búp sen."""
    grp = create_empty(name, location=location, parent=parent)
    s = scale
    if mat_stone:
        create_crisp_box(f"{name}_Ped", (0.095 * s, 0.095 * s, 0.028 * s), (0, 0, 0.014 * s), mat=mat_stone, parent=grp)
    z0 = 0.028 * s if mat_stone else 0.0
    for i in range(3):
        a = i * 2.0 * math.pi / 3.0 + 0.52
        create_cylinder(f"{name}_Leg_{i}", 0.008 * s, 0.011 * s, 0.038 * s, 6, (math.cos(a) * 0.024 * s, math.sin(a) * 0.024 * s, z0 + 0.018 * s), mat=mat_bronze, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_Bowl", 0.030 * s, 0.036 * s, 0.038 * s, 12, (0, 0, z0 + 0.048 * s), mat=mat_bronze, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_Rim", 0.038 * s, 0.032 * s, 0.012 * s, 12, (0, 0, z0 + 0.071 * s), mat=mat_bronze, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_Lid", 0.030 * s, 0.010 * s, 0.022 * s, 10, (0, 0, z0 + 0.087 * s), mat=mat_bronze, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_Knob", 0.010 * s, 0.003 * s, 0.016 * s, 6, (0, 0, z0 + 0.105 * s), mat=mat_bronze, parent=grp, bevel=0.0)
    for sx in (-1, 1):
        create_crisp_box(f"{name}_Ear_{sx}", (0.010 * s, 0.012 * s, 0.032 * s), (sx * 0.040 * s, 0, z0 + 0.068 * s), rotation=(0, sx * -0.22, 0), mat=mat_bronze, parent=grp)
    return grp


def create_pine_tree_hd(name: str, height: float = 0.24, crown_r: float = 0.09, location=(0, 0, 0), mat_trunk=None, mat_leaf=None, parent=None, seed=5):
    """Cây thông / phi lao 4 tầng tán lá nhấp nhô tự nhiên (chuẩn vùng núi đồi Bắc Bộ)."""
    grp = create_empty(name, location=location, parent=parent)
    rng = random.Random(seed)
    trunk_h = height * 0.56
    create_cylinder(f"{name}_Trunk", crown_r * 0.16, crown_r * 0.08, trunk_h, 7, (0, 0, trunk_h * 0.5), mat=mat_trunk, parent=grp, bevel=0.0)
    tiers = 4
    for ti in range(tiers):
        tt = ti / max(1, tiers - 1)
        tz = height * (0.38 + tt * 0.44)
        rr = crown_r * (1.10 - tt * 0.56)
        th = height * (0.28 - tt * 0.04)
        bm = bmesh.new()
        segs = 10
        bot, mid, top = [], [], bm.verts.new((0, 0, th))
        for i in range(segs):
            a = 2.0 * math.pi * i / segs + ti * 0.3
            jit = rng.uniform(0.84, 1.18)
            bot.append(bm.verts.new((math.cos(a) * rr * jit, math.sin(a) * rr * jit, 0.0)))
            mid.append(bm.verts.new((math.cos(a + 0.18) * rr * 0.52 * jit, math.sin(a + 0.18) * rr * 0.52 * jit, th * 0.55)))
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((bot[i], bot[ni], mid[ni], mid[i]))
            bm.faces.new((mid[i], mid[ni], top))
        bm.faces.new(list(reversed(bot)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(f"{name}_Tier_{ti}")
        bm.to_mesh(mesh)
        bm.free()
        o = bpy.data.objects.new(f"{name}_Tier_{ti}", mesh)
        o.location = (0, 0, tz)
        if mat_leaf:
            o.data.materials.append(mat_leaf)
        link_to_parent(o, grp)
        apply_weighted_smooth(o)
    return grp


def create_curved_embankment_dam(
    name: str,
    width: float = 0.96,
    depth: float = 0.42,
    height: float = 0.42,
    spillways: int = 7,
    location=(0.0, 0.0, 0.0),
    mats=None,
    parent=None,
):
    """Đập Thủy Điện Hòa Bình: thân cong nhẹ, 7 khoang xả tràn có trụ pin & cửa van cung, bọt xả tràn & trạm phát điện."""
    grp = create_empty(name, location=location, parent=parent)
    seg_x = 18
    bm = bmesh.new()
    front_bot, front_top, back_top, back_bot = [], [], [], []
    hw = width * 0.5
    for i in range(seg_x + 1):
        u = -1.0 + 2.0 * i / seg_x
        x = u * hw
        arch_y = 0.055 * (1.0 - u * u)
        front_bot.append(bm.verts.new((x, arch_y - depth * 0.34, 0.0)))
        front_top.append(bm.verts.new((x, arch_y - depth * 0.06, height)))
        back_top.append(bm.verts.new((x, arch_y + depth * 0.16, height)))
        back_bot.append(bm.verts.new((x, arch_y + depth * 0.34, 0.0)))
    for i in range(seg_x):
        bm.faces.new((front_bot[i], front_bot[i + 1], front_top[i + 1], front_top[i]))
        bm.faces.new((front_top[i], front_top[i + 1], back_top[i + 1], back_top[i]))
        bm.faces.new((back_top[i], back_top[i + 1], back_bot[i + 1], back_bot[i]))
        bm.faces.new((back_bot[i], back_bot[i + 1], front_bot[i + 1], front_bot[i]))
    bm.faces.new((back_bot[0], front_bot[0], front_top[0], back_top[0]))
    bm.faces.new((front_bot[seg_x], back_bot[seg_x], back_top[seg_x], front_top[seg_x]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_BodyMesh")
    bm.to_mesh(mesh)
    bm.free()
    body = bpy.data.objects.new(f"{name}_Body", mesh)
    body.data.materials.append(mats["concrete_white"])
    link_to_parent(body, grp)

    # Đường mặt đập + trụ đèn & 7 cửa xả tràn trắng xóa
    for k in range(spillways + 1):
        u = -0.78 + 1.56 * (k / spillways)
        px = u * hw
        ay = 0.055 * (1.0 - u * u)
        create_crisp_box(f"{name}_Pier_{k}", (0.026, 0.16, height + 0.045), (px, ay - depth * 0.18, (height + 0.045) * 0.5), rotation=(0.48, 0, 0), mat=mats["stone"], parent=grp)
        create_crisp_box(f"{name}_TopCap_{k}", (0.032, 0.075, 0.055), (px, ay - depth * 0.06, height + 0.030), mat=mats["stone_dark"], parent=grp)
        if k % 2 == 0:
            create_cylinder(f"{name}_Lamp_{k}", 0.004, 0.003, 0.065, 6, (px, ay - depth * 0.06, height + 0.088), mat=mats["steel"], parent=grp, bevel=0.0)
            create_cylinder(f"{name}_Bulb_{k}", 0.009, 0.009, 0.012, 6, (px, ay - depth * 0.06, height + 0.122), mat=mats["led_warm"], parent=grp, bevel=0.0)

    for k in range(spillways):
        u = -0.78 + 1.56 * ((k + 0.5) / spillways)
        sx = u * hw
        ay = 0.055 * (1.0 - u * u)
        slot_w = (1.56 * hw / spillways) * 0.72
        create_crisp_box(f"{name}_Gate_{k}", (slot_w, 0.022, 0.085), (sx, ay - depth * 0.08, height - 0.042), mat=mats["steel"], parent=grp)
        create_crisp_box(f"{name}_WaterSheet_{k}", (slot_w, 0.022, height * 0.88), (sx, ay - depth * 0.22, height * 0.44), rotation=(0.56, 0, 0), mat=mats["foam_spillway"], parent=grp)

    # Trạm máy phát & ống áp lực bên trái chân đập
    create_crisp_box(f"{name}_PowerHouse", (0.18, 0.14, 0.14), (-hw * 0.82, -depth * 0.34, 0.07), mat=mats["stone"], parent=grp)
    create_crisp_box(f"{name}_PHRoof", (0.20, 0.16, 0.02), (-hw * 0.82, -depth * 0.34, 0.148), mat=mats["roof_teal"], parent=grp)
    return grp


def create_halong_junk_ship(
    name: str,
    length: float = 0.46,
    width: float = 0.14,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mats=None,
    parent=None,
):
    """Du thuyền buồm cánh dơi Vịnh Hạ Long: thân gỗ cong kín + cabin mái cong + 2 cánh buồm nan tre có độ dày thật."""
    grp = create_empty(name, location=location, parent=parent)
    grp.rotation_euler = rotation
    hl, hw = length * 0.5, width * 0.5

    bm = bmesh.new()
    stations = [
        (-1.00, 0.014, 0.008, 0.050, 0.072),
        (-0.72, 0.42, 0.72, 0.004, 0.056),
        (-0.25, 0.74, 1.00, 0.000, 0.044),
        (0.28, 0.72, 0.96, 0.000, 0.046),
        (0.76, 0.48, 0.78, 0.006, 0.062),
        (1.00, 0.18, 0.36, 0.042, 0.088),
    ]
    rings = []
    for yt, bw, tw, zb, zt in stations:
        y = yt * hl
        row = [
            bm.verts.new((-hw * bw, y, zb)),
            bm.verts.new((hw * bw, y, zb)),
            bm.verts.new((hw * tw, y, zt)),
            bm.verts.new((-hw * tw, y, zt)),
        ]
        rings.append(row)
    for i in range(len(rings) - 1):
        for s in range(4):
            ns = (s + 1) % 4
            bm.faces.new((rings[i][s], rings[i][ns], rings[i + 1][ns], rings[i + 1][s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_HullMesh")
    bm.to_mesh(mesh)
    bm.free()
    hull = bpy.data.objects.new(f"{name}_Hull", mesh)
    hull.data.materials.append(mats["wood_dark"])
    link_to_parent(hull, grp)
    apply_weighted_smooth(hull)

    # Sàn gỗ + cabin mái cong + viền đỏ vàng
    create_crisp_box(f"{name}_Deck", (width * 0.78, length * 0.62, 0.014), (0, 0.0, 0.046), mat=mats["cream"], parent=grp)
    create_crisp_box(f"{name}_Cabin", (width * 0.62, length * 0.32, 0.058), (0, 0.055, 0.078), mat=mats["wood_red"], parent=grp)
    create_crisp_box(f"{name}_CabinWin", (width * 0.65, length * 0.24, 0.024), (0, 0.055, 0.084), mat=mats["dark_void"], parent=grp)
    create_crisp_box(f"{name}_CabinRoof", (width * 0.74, length * 0.38, 0.014), (0, 0.055, 0.112), mat=mats["wood_dark"], parent=grp)

    # 2 cánh buồm cánh dơi nâu đỏ có độ dày thật + nan tre
    for idx, (my, mh, sw, tilt) in enumerate([(-0.085, 0.29, 0.18, -0.05), (0.045, 0.34, 0.21, 0.06)]):
        create_cylinder(f"{name}_Mast_{idx}", 0.006, 0.004, mh, 6, (0, my, 0.05 + mh * 0.5), rotation=(tilt, 0, 0), mat=mats["wood_dark"], parent=grp, bevel=0.0)
        bm_s = bmesh.new()
        nx, nz = 5, 6
        grid_f, grid_b = [], []
        for iz in range(nz + 1):
            vt = iz / nz
            z = 0.095 + vt * (mh * 0.78)
            width_t = sw * (0.68 + 0.38 * math.sin(vt * math.pi * 0.82))
            rf, rb = [], []
            for ix in range(nx + 1):
                ut = ix / nx
                y_pos = my - 0.02 + (ut - 0.15) * width_t
                billow = 0.026 * math.sin(ut * math.pi) * (0.35 + 0.65 * math.sin(vt * math.pi))
                rf.append(bm_s.verts.new((billow + 0.004, y_pos, z)))
                rb.append(bm_s.verts.new((billow - 0.004, y_pos, z)))
            grid_f.append(rf)
            grid_b.append(rb)
        for iz in range(nz):
            for ix in range(nx):
                bm_s.faces.new((grid_f[iz][ix], grid_f[iz][ix + 1], grid_f[iz + 1][ix + 1], grid_f[iz + 1][ix]))
                bm_s.faces.new((grid_b[iz][ix + 1], grid_b[iz][ix], grid_b[iz + 1][ix], grid_b[iz + 1][ix + 1]))
        for ix in range(nx):
            bm_s.faces.new((grid_b[0][ix], grid_b[0][ix + 1], grid_f[0][ix + 1], grid_f[0][ix]))
            bm_s.faces.new((grid_f[nz][ix], grid_f[nz][ix + 1], grid_b[nz][ix + 1], grid_b[nz][ix]))
        for iz in range(nz):
            bm_s.faces.new((grid_f[iz][0], grid_b[iz][0], grid_b[iz + 1][0], grid_f[iz + 1][0]))
            bm_s.faces.new((grid_b[iz][nx], grid_f[iz][nx], grid_f[iz + 1][nx], grid_b[iz + 1][nx]))
        bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
        ms = bpy.data.meshes.new(f"{name}_SailMesh_{idx}")
        bm_s.to_mesh(ms)
        bm_s.free()
        sail = bpy.data.objects.new(f"{name}_Sail_{idx}", ms)
        sail.data.materials.append(mats["sail_brown"])
        link_to_parent(sail, grp)
        apply_weighted_smooth(sail)
        # 4 nan tre ngang nổi
        for bi in range(1, 5):
            bt = bi / 5.0
            bz = 0.095 + bt * (mh * 0.78)
            bw = sw * (0.68 + 0.38 * math.sin(bt * math.pi * 0.82))
            create_cylinder(f"{name}_Batten_{idx}_{bi}", 0.003, 0.003, bw, 5, (0.022, my - 0.02 + 0.35 * bw, bz), rotation=(math.pi * 0.5, 0, 0), mat=mats["wood_dark"], parent=grp, bevel=0.0)
    return grp


def create_two_sided_vn_gate_hd(
    name: str,
    width: float,
    thickness: float,
    height: float,
    arch_count: int = 3,
    location=(0.0, 0.0, 0.0),
    mat_wall=None,
    mat_recess=None,
    mat_trim=None,
    mat_door=None,
    parent=None,
):
    """Cổng Tam Quan / Nghi Môn 2 mặt vòm cuốn thật có phào trụ & chân đế đá."""
    grp = create_empty(name, location=location, parent=parent)
    ht = thickness * 0.5
    create_crisp_arched_wall(f"{name}_F", width=width, thickness=ht, height=height, arch_count=arch_count, arch_height_ratio=0.70, arch_width_ratio=0.56, arch_shape="round", location=(0, -ht * 0.5, 0), mat_wall=mat_wall, mat_recess=mat_recess, parent=grp)
    create_crisp_arched_wall(f"{name}_B", width=width, thickness=ht, height=height, arch_count=arch_count, arch_height_ratio=0.70, arch_width_ratio=0.56, arch_shape="round", location=(0, ht * 0.5, 0), rotation=(0, 0, math.pi), mat_wall=mat_wall, mat_recess=mat_recess, parent=grp)
    if mat_trim:
        create_crisp_box(f"{name}_TopTrim", (width + 0.03, thickness + 0.032, 0.022), (0, 0, height - 0.008), mat=mat_trim, parent=grp)
        create_crisp_box(f"{name}_BaseTrim", (width + 0.024, thickness + 0.026, 0.026), (0, 0, 0.013), mat=mat_trim, parent=grp)
        for ix in range(arch_count + 1):
            px = -width * 0.48 + (ix / max(1, arch_count)) * width * 0.96
            create_crisp_box(f"{name}_Pil_{ix}", (0.028, thickness + 0.018, height), (px, 0, height * 0.5), mat=mat_trim, parent=grp)
    if mat_door:
        for sx in (-1, 1):
            create_crisp_box(f"{name}_DoorLeaf_{sx}", (0.044, 0.012, height * 0.54), (sx * 0.068, 0, height * 0.27), rotation=(0, 0, sx * 0.42), mat=mat_door, parent=grp)
    return grp


def create_stone_sheep_statue(name: str, scale: float = 1.0, location=(0, 0, 0), rotation=(0, 0, 0), mat_stone=None, parent=None):
    """Tượng cừu đá cổ nằm phục đặc trưng sân Chùa Dâu (bac_ninh_l2)."""
    grp = create_empty(name, location=location, parent=parent)
    grp.rotation_euler = rotation
    s = scale
    create_crisp_box(f"{name}_Plinth", (0.072 * s, 0.115 * s, 0.020 * s), (0, 0, 0.010 * s), mat=mat_stone, parent=grp)
    create_cylinder(f"{name}_Body", 0.028 * s, 0.025 * s, 0.078 * s, 10, (0, 0.005 * s, 0.036 * s), rotation=(math.pi * 0.5, 0, 0), mat=mat_stone, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_Head", 0.017 * s, 0.011 * s, 0.034 * s, 8, (0, -0.042 * s, 0.056 * s), rotation=(0.95, 0, 0), mat=mat_stone, parent=grp, bevel=0.0)
    return grp


def compact_flat_meshes_in_group(group_name: str, joined_name: str):
    """Gộp các mesh phẳng/tĩnh bằng bmesh thuần theo world matrix (tránh lỗi join/transform_apply của Blender)."""
    grp = bpy.data.objects.get(group_name)
    if not grp:
        return
    bpy.context.view_layer.update()
    cands = []
    stack = list(grp.children)
    while stack:
        cur = stack.pop(0)
        if cur.type == "MESH" and cur.data and cur.data.users == 1 and len(cur.data.vertices) > 0:
            if not any(p.use_smooth for p in cur.data.polygons):
                cands.append(cur)
        stack.extend(list(cur.children))
    if len(cands) <= 1:
        return

    deps = bpy.context.evaluated_depsgraph_get()
    grp_inv = grp.matrix_world.inverted()
    mat_list, mat_to_idx = [], {}
    bm_out = bmesh.new()
    uv_out = bm_out.loops.layers.uv.new("UVMap")

    for o in cands:
        eval_obj = o.evaluated_get(deps)
        me = eval_obj.to_mesh()
        if not me or len(me.polygons) == 0:
            eval_obj.to_mesh_clear()
            continue
        rel_mat = grp_inv @ o.matrix_world
        slot_map = {}
        for si, m_slot in enumerate(o.material_slots):
            mat = m_slot.material or bpy.data.materials.get("MAT_HD_STONE_GRANITE")
            if mat not in mat_to_idx:
                mat_to_idx[mat] = len(mat_list)
                mat_list.append(mat)
            slot_map[si] = mat_to_idx[mat]
        if not slot_map:
            dmat = bpy.data.materials.get("MAT_HD_STONE_GRANITE")
            if dmat not in mat_to_idx:
                mat_to_idx[dmat] = len(mat_list)
                mat_list.append(dmat)
            slot_map[0] = mat_to_idx[dmat]
        uv_layer_in = me.uv_layers.active.data if me.uv_layers.active else (me.uv_layers[0].data if len(me.uv_layers) > 0 else None)
        v_map = [bm_out.verts.new(rel_mat @ v.co) for v in me.vertices]
        for poly in me.polygons:
            try:
                f = bm_out.faces.new([v_map[vi] for vi in poly.vertices])
            except ValueError:
                continue
            f.smooth = False
            f.material_index = slot_map.get(poly.material_index, 0)
            if uv_layer_in is not None:
                for lp, li in zip(f.loops, poly.loop_indices):
                    lp[uv_out].uv = uv_layer_in[li].uv
        eval_obj.to_mesh_clear()

    if len(bm_out.faces) == 0:
        bm_out.free()
        return
    bmesh.ops.recalc_face_normals(bm_out, faces=bm_out.faces)
    out_mesh = bpy.data.meshes.new(f"{joined_name}_Mesh")
    bm_out.to_mesh(out_mesh)
    bm_out.free()
    for mat in mat_list:
        out_mesh.materials.append(mat)
    out_obj = bpy.data.objects.new(joined_name, out_mesh)
    out_obj.parent = grp
    out_obj.matrix_parent_inverse.identity()
    out_obj.matrix_local.identity()
    bpy.context.scene.collection.objects.link(out_obj)
    for p in out_obj.data.polygons:
        p.use_smooth = False
    for o in cands:
        old_data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if old_data and old_data.users == 0:
            bpy.data.meshes.remove(old_data)


def create_b2_tree(name: str, height: float = 0.24, crown_r: float = 0.11, location=(0, 0, 0), mat_trunk=None, mat_leaf=None, parent=None, seed=7):
    """Cây tán nhiều tầng tối ưu (~360 tris, hỗ trợ tán hoa đào / đỗ quyên)."""
    grp = create_empty(name, location=location, parent=parent)
    rng = random.Random(seed)
    trunk_h = height * 0.60
    create_cylinder(f"{name}_Trunk", crown_r * 0.17, crown_r * 0.08, trunk_h, 7, (0, 0, trunk_h * 0.5), mat=mat_trunk, parent=grp, bevel=0.0)
    for bi in range(3):
        ba = math.radians(bi * 120 + rng.uniform(-12, 12))
        bx, by = math.cos(ba) * crown_r * 0.22, math.sin(ba) * crown_r * 0.22
        create_cylinder(f"{name}_Br_{bi}", crown_r * 0.075, crown_r * 0.04, trunk_h * 0.44, 5, (bx, by, trunk_h * 0.82), rotation=(-math.sin(ba) * 0.42, math.cos(ba) * 0.42, 0), mat=mat_trunk, parent=grp, bevel=0.0)
    offsets = [(0, 0, trunk_h + crown_r * 0.52, 0.86)]
    for i in range(4):
        a = i * (math.pi * 0.5) + rng.uniform(-0.25, 0.25)
        offsets.append((math.cos(a) * crown_r * 0.52, math.sin(a) * crown_r * 0.52, trunk_h + crown_r * rng.uniform(0.20, 0.44), rng.uniform(0.56, 0.70)))
    bm = bmesh.new()
    for idx, (ox, oy, oz, sc) in enumerate(offsets):
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=crown_r * sc)
        for v in tmp.verts:
            nv = noise.fractal(Vector((v.co.x * 12 + seed + idx, v.co.y * 12, v.co.z * 12)), 0.9, 2.0, 2)
            v.co.x = v.co.x * (1.0 + 0.22 * nv) + ox
            v.co.y = v.co.y * (1.0 + 0.22 * nv) + oy
            v.co.z = v.co.z * (0.74 + 0.16 * nv) + oz
        uv_t = tmp.loops.layers.uv.new("UVMap")
        for f in tmp.faces:
            for lp in f.loops:
                lp[uv_t].uv = (lp.vert.co.x * 3.0 + 0.5, lp.vert.co.y * 3.0 + 0.5)
        me_t = bpy.data.meshes.new("_tmp_c")
        tmp.to_mesh(me_t)
        tmp.free()
        bm.from_mesh(me_t)
        bpy.data.meshes.remove(me_t)
    m_c = bpy.data.meshes.new(f"{name}_CanopyMesh")
    bm.to_mesh(m_c)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Canopy", m_c)
    if mat_leaf:
        o.data.materials.append(mat_leaf)
    link_to_parent(o, grp)
    apply_weighted_smooth(o)
    return grp


def export_hd_batch_glb(out_path: Path, max_kb: float = 370.0, min_tris_warn: int = 3500):
    from kitbash_vn_highdetail import export_highdetail_glb
    compact_flat_meshes_in_group("CORE_MAIN", "CORE_FLAT_MERGED")
    compact_flat_meshes_in_group("ENV_SURROUND", "ENV_FLAT_MERGED")
    return export_highdetail_glb(out_path, max_kb=max_kb, min_tris_warn=min_tris_warn)


def create_bailey_truss_bridge(
    name: str,
    span_w: float = 1.32,
    bays: int = 9,
    width: float = 0.28,
    deck_z: float = 0.19,
    truss_h: float = 0.20,
    location=(0.0, 0.0, 0.0),
    mats=None,
    parent=None,
):
    """Cầu dàn thép Bailey Mường Thanh: sàn ván gỗ, dầm ngang trên, giằng tam giác/vòm dày đặc & trụ đá."""
    grp = create_empty(name, location=location, parent=parent)
    create_crisp_box(f"{name}_Deck", (span_w, width, 0.030), (0, 0, deck_z), mat=mats["wood_dark"], parent=grp)
    for px in (-span_w * 0.22, span_w * 0.22):
        create_crisp_box(f"{name}_Pier_{px:.2f}", (0.068, width * 1.12, deck_z), (px, 0, deck_z * 0.5), mat=mats["stone_dark"], parent=grp)
        create_crisp_box(f"{name}_PierCap_{px:.2f}", (0.095, width * 1.18, 0.024), (px, 0, deck_z - 0.018), mat=mats["stone"], parent=grp)

    bw = span_w / bays
    hw = width * 0.46
    for sy in (-hw, hw):
        create_crisp_box(f"{name}_BotCh_{sy:.2f}", (span_w, 0.018, 0.020), (0, sy, deck_z + 0.018), mat=mats["steel"], parent=grp)
        create_crisp_box(f"{name}_TopCh_{sy:.2f}", (span_w * 0.94, 0.018, 0.018), (0, sy, deck_z + truss_h), mat=mats["steel"], parent=grp)
        for bi in range(bays + 1):
            bx = -span_w * 0.5 + bi * bw
            create_crisp_box(f"{name}_Vert_{sy:.2f}_{bi}", (0.013, 0.013, truss_h), (bx, sy, deck_z + truss_h * 0.5 + 0.008), mat=mats["steel"], parent=grp)
            if bi < bays:
                cx = bx + bw * 0.5
                ln = math.hypot(bw, truss_h * 0.92)
                ang = math.atan2(truss_h * 0.92, bw)
                create_crisp_box(f"{name}_DiagA_{sy:.2f}_{bi}", (ln, 0.010, 0.010), (cx, sy, deck_z + truss_h * 0.5 + 0.008), rotation=(0, -ang, 0), mat=mats["steel"], parent=grp)
                create_crisp_box(f"{name}_DiagB_{sy:.2f}_{bi}", (ln, 0.010, 0.010), (cx, sy, deck_z + truss_h * 0.5 + 0.008), rotation=(0, ang, 0), mat=mats["steel"], parent=grp)
    # Thanh giằng ngang đỉnh cầu nối 2 giàn thép
    for bi in range(1, bays):
        bx = -span_w * 0.5 + bi * bw
        create_crisp_box(f"{name}_TopTie_{bi}", (0.014, hw * 2.0, 0.014), (bx, 0, deck_z + truss_h), mat=mats["steel"], parent=grp)
        if bi < bays - 1:
            create_crisp_box(f"{name}_FloorBeam_{bi}", (0.018, width * 1.04, 0.018), (bx, 0, deck_z - 0.014), mat=mats["stone_dark"], parent=grp)
    return grp


def _rotate_pose_bone_world_axis(arm_obj, pb, axis_world, angle_deg: float):
    """Xoay pose bone quanh trục thế giới (bất biến với bone roll của Rigify/glTF)."""
    from mathutils import Matrix
    if abs(angle_deg) < 1e-4:
        return
    mw_inv = arm_obj.matrix_world.inverted()
    axis_arm = (mw_inv.to_3x3() @ Vector(axis_world)).normalized()
    rot_m = Matrix.Rotation(math.radians(angle_deg), 4, axis_arm)
    head_pos = pb.matrix.translation.copy()
    new_mat = rot_m @ pb.matrix
    new_mat.translation = head_pos
    pb.matrix = new_mat


def import_sculpted_statue_prop(
    glb_path: Path,
    name: str,
    target_height: float,
    target_tris: int = 2400,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    yaw_deg: float = 0.0,
    mat=None,
    parent=None,
    drop_prefixes=(),
    include_prefixes=(),
    crop_z_min: float = 0.0,
    crop_z_max: float = 1.0,
    crop_z_pad_bottom: float = 0.0,
    weld_dist: float = 0.002,
    world_pose_y: dict | None = None,
    world_pose_x: dict | None = None,
    mirror_x: bool = False,
    allow_voxel_remesh: bool = True,
):
    """Import tượng điêu khắc Sketchfab (CC BY/BY-SA/CC0), hàn liền chunk glTF, cắt bệ/cổ theo Z,
    hạ tay nhân vật có rig theo trục thế giới, decimate & phủ 1 vật liệu đồng/đá sạch (bỏ texture nặng)."""
    glb_path = Path(glb_path).resolve()
    if not glb_path.exists():
        raise FileNotFoundError(f"Missing statue GLB: {glb_path}")

    pre_objs = set(bpy.data.objects)
    pre_meshes = set(bpy.data.meshes)
    pre_mats = set(bpy.data.materials)
    pre_imgs = set(bpy.data.images)
    pre_arms = set(bpy.data.armatures)

    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    bpy.context.view_layer.update()

    new_objs = [o for o in bpy.data.objects if o not in pre_objs]
    new_arms = [o for o in new_objs if o.type == "ARMATURE"]
    new_meshes = [o for o in new_objs if o.type == "MESH"]

    # Áp tư thế xương (vd hạ tay từ T-pose xuống tự nhiên)
    if (world_pose_y or world_pose_x) and new_arms:
        for arm in new_arms:
            if world_pose_y:
                for key, deg in world_pose_y.items():
                    for pb in arm.pose.bones:
                        if key in pb.name:
                            _rotate_pose_bone_world_axis(arm, pb, (0.0, 1.0, 0.0), deg)
                            bpy.context.view_layer.update()
            if world_pose_x:
                for key, deg in world_pose_x.items():
                    for pb in arm.pose.bones:
                        if key in pb.name:
                            _rotate_pose_bone_world_axis(arm, pb, (1.0, 0.0, 0.0), deg)
                            bpy.context.view_layer.update()

    depsgraph = bpy.context.evaluated_depsgraph_get() if (world_pose_y or world_pose_x) and new_arms else None
    bm = bmesh.new()
    kept_any = False
    for o in new_meshes:
        nm = o.name
        if include_prefixes and not any(nm.startswith(p) for p in include_prefixes):
            continue
        if drop_prefixes and any(nm.startswith(p) for p in drop_prefixes):
            continue
        if len(o.data.polygons) == 0:
            continue
        if depsgraph is not None:
            o_eval = o.evaluated_get(depsgraph)
            me_tmp = o_eval.to_mesh().copy()
            me_tmp.transform(o_eval.matrix_world)
            o_eval.to_mesh_clear()
        else:
            me_tmp = o.data.copy()
            me_tmp.transform(o.matrix_world)
        # Xóa toàn bộ UV / Vertex Color thừa trước khi gộp & decimate (tượng dùng 1 vật liệu đồng/đá thuần)
        while len(me_tmp.uv_layers) > 0:
            me_tmp.uv_layers.remove(me_tmp.uv_layers[0])
        while len(me_tmp.color_attributes) > 0:
            me_tmp.color_attributes.remove(me_tmp.color_attributes[0])
        bm.from_mesh(me_tmp)
        bpy.data.meshes.remove(me_tmp)
        kept_any = True

    # Dọn sạch dữ liệu tạm của file glTF gốc (KHÔNG dùng orphans_purge!)
    for o in list(new_objs):
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m not in pre_meshes and m.users == 0:
            bpy.data.meshes.remove(m)
    for ar in list(bpy.data.armatures):
        if ar not in pre_arms and ar.users == 0:
            bpy.data.armatures.remove(ar)
    for mt in list(bpy.data.materials):
        if mt not in pre_mats and mt.users == 0:
            bpy.data.materials.remove(mt)
    for im in list(bpy.data.images):
        if im not in pre_imgs and im.users == 0:
            bpy.data.images.remove(im)

    if not kept_any or len(bm.verts) == 0:
        bm.free()
        raise RuntimeError(f"No geometry kept when importing statue {glb_path.name}")

    # Loại bỏ mảnh rác cực xa (nếu còn), hàn đỉnh nối các chunk glTF 16-bit
    zs_pre = [v.co.z for v in bm.verts]
    dz_pre = max(1e-5, max(zs_pre) - min(zs_pre))
    if weld_dist > 0:
        eff_weld = weld_dist * dz_pre if weld_dist < 0.01 else weld_dist
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=min(eff_weld, dz_pre * 0.0025))
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)

    # Cắt bệ/đầu theo tỷ lệ Z
    if crop_z_min > 0.0001 or crop_z_max < 0.9999:
        zs = [v.co.z for v in bm.verts]
        z0, z1 = min(zs), max(zs)
        dz = max(1e-5, z1 - z0)
        lo_z = z0 + dz * crop_z_min
        hi_z = z0 + dz * crop_z_max
        del_faces = [f for f in bm.faces if not (lo_z <= f.calc_center_median().z <= hi_z)]
        if del_faces:
            bmesh.ops.delete(bm, geom=del_faces, context="FACES")
        loose_v = [v for v in bm.verts if not v.link_faces]
        if loose_v:
            bmesh.ops.delete(bm, geom=loose_v, context="VERTS")

    # Chuẩn hóa về min_z = 0, tâm XY = (0,0), cao = target_height
    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    cx = (min(xs) + max(xs)) * 0.5
    cy = (min(ys) + max(ys)) * 0.5
    z0 = min(zs)
    h = max(1e-5, max(zs) - z0)
    sc = target_height / h
    yaw_r = math.radians(yaw_deg)
    cos_y, sin_y = math.cos(yaw_r), math.sin(yaw_r)
    for v in bm.verts:
        lx = (v.co.x - cx) * (-sc if mirror_x else sc)
        ly = (v.co.y - cy) * sc
        lz = (v.co.z - z0) * sc - crop_z_pad_bottom
        v.co = Vector((lx * cos_y - ly * sin_y, lx * sin_y + ly * cos_y, lz))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate(clean_customdata=True)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)

    cur_faces = len(obj.data.polygons)
    if cur_faces > target_tris:
        bpy.context.view_layer.objects.active = obj
        dec = obj.modifiers.new("DecStatue", "DECIMATE")
        dec.decimate_type = "COLLAPSE"
        dec.use_collapse_triangulate = True
        dec.ratio = max(0.002, min(1.0, (target_tris * 0.96) / float(cur_faces)))
        bpy.ops.object.modifier_apply(modifier="DecStatue")
        # Nếu file glTF gốc tách nhiều chunk/UV-seam/lớp nội bộ làm DECIMATE dừng cao hơn ngân sách:
        # - allow_voxel_remesh=True: VOXEL Remesh kín khối rồi DECIMATE về target_tris.
        # - allow_voxel_remesh=False (vỏ mỏng mở): hàn đỉnh nhẹ hơn + DECIMATE lần 2 để hạ tris mượt mà không vỡ hình.
        if allow_voxel_remesh and len(obj.data.polygons) > int(target_tris * 1.25):
            # Chọn voxel theo kích thước lớn nhất để giữ rõ đường nét khuôn mặt/mũ/súng/giáp
            vox = max(1e-4, max(obj.dimensions.x, obj.dimensions.y, obj.dimensions.z) / 76.0)
            rem = obj.modifiers.new("VoxStatue", "REMESH")
            rem.mode = "VOXEL"
            rem.voxel_size = vox
            rem.use_smooth_shade = True
            bpy.ops.object.modifier_apply(modifier="VoxStatue")
            cur2 = len(obj.data.polygons)
            if cur2 > target_tris:
                dec2 = obj.modifiers.new("DecStatue2", "DECIMATE")
                dec2.decimate_type = "COLLAPSE"
                dec2.use_collapse_triangulate = True
                dec2.ratio = max(0.002, min(1.0, (target_tris * 0.96) / float(cur2)))
                bpy.ops.object.modifier_apply(modifier="DecStatue2")
        elif (not allow_voxel_remesh) and len(obj.data.polygons) > int(target_tris * 1.25):
            bm2 = bmesh.new()
            bm2.from_mesh(obj.data)
            d_max = max(1e-4, max(obj.dimensions.x, obj.dimensions.y, obj.dimensions.z))
            bmesh.ops.remove_doubles(bm2, verts=bm2.verts, dist=d_max * 0.012)
            bmesh.ops.dissolve_degenerate(bm2, dist=1e-6, edges=bm2.edges)
            bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
            bm2.to_mesh(obj.data)
            bm2.free()
            obj.data.update()
            cur2 = len(obj.data.polygons)
            if cur2 > target_tris:
                dec2 = obj.modifiers.new("DecStatue2", "DECIMATE")
                dec2.decimate_type = "COLLAPSE"
                dec2.use_collapse_triangulate = True
                dec2.ratio = max(0.05, min(1.0, (target_tris * 0.96) / float(cur2)))
                bpy.ops.object.modifier_apply(modifier="DecStatue2")
        obj.data.validate(clean_customdata=True)

    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


# ---------------------------------------------------------------------------
# 3. Bộ phận dùng chung Mục 4.2 & Điêu khắc Tượng Đài Nguyên Khối (Blender Voxel)
# ---------------------------------------------------------------------------

def _add_mesh_from_bmesh(name: str, bm, mat=None, location=(0, 0, 0), rotation=(0, 0, 0), parent=None, smooth: bool = True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate(clean_customdata=True)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    if smooth:
        apply_weighted_smooth(obj)
    else:
        for p in obj.data.polygons:
            p.use_smooth = False
    return obj


def create_khmer_tiered_roof(
    name: str,
    width: float,
    depth: float,
    height: float,
    tiers: int = 3,
    location=(0.0, 0.0, 0.0),
    mat_roof=None,
    mat_gold=None,
    mat_gable=None,
    parent=None,
):
    """Mái chùa Khmer chuẩn kiến trúc Nam Bộ (mái dốc nhiều lớp, đầu hồi tam giác nhọn, đuôi chofa cong)."""
    grp = create_empty(name, location=location, parent=parent)
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.new("UVMap")
    cur_z = 0.0
    for ti in range(tiers):
        sc = 1.0 - ti * (0.48 / max(1, tiers))
        w = width * sc
        d = depth * sc
        th = height * (0.46 if tiers > 1 else 1.0) * (1.0 - ti * 0.14)
        hw, hd = w * 0.5, d * 0.5
        eave_lift = 0.025 * sc
        t_thick = 0.016
        # Vẽ 2 mái dốc dài theo chiều sâu (d) với sườn dốc ra hai bên (X) + đầu hồi tam giác (-Y/+Y)
        pts_l = [(-hw, -hd, cur_z + eave_lift), (-hw, hd, cur_z + eave_lift)]
        pts_c = [(0.0, -hd * 0.94, cur_z + th), (0.0, hd * 0.94, cur_z + th)]
        pts_r = [(hw, -hd, cur_z + eave_lift), (hw, hd, cur_z + eave_lift)]
        for side_pts in [(pts_l, pts_c), (pts_c, pts_r)]:
            a0, a1 = side_pts[0]
            b0, b1 = side_pts[1]
            va0 = bm.verts.new(a0); va1 = bm.verts.new(a1)
            vb0 = bm.verts.new(b0); vb1 = bm.verts.new(b1)
            va0d = bm.verts.new((a0[0], a0[1], a0[2] - t_thick))
            va1d = bm.verts.new((a1[0], a1[1], a1[2] - t_thick))
            vb0d = bm.verts.new((b0[0], b0[1], b0[2] - t_thick))
            vb1d = bm.verts.new((b1[0], b1[1], b1[2] - t_thick))
            for f_verts in [
                (va0, vb0, vb1, va1),
                (va1d, vb1d, vb0d, va0d),
                (va0, va1, va1d, va0d),
                (vb0, vb0d, vb1d, vb1),
                (va0, va0d, vb0d, vb0),
                (va1, vb1, vb1d, va1d),
            ]:
                f = bm.faces.new(f_verts)
                f.material_index = 0
                for lp in f.loops:
                    lp[uv_l].uv = (lp.vert.co.x * 2.5 + 0.5, lp.vert.co.y * 2.5 + 0.5)
        # Mảng tam giác đầu hồi trước (-Y) & sau (+Y)
        for sy in (-1, 1):
            yg = sy * (hd - 0.012)
            v0 = bm.verts.new((-hw * 0.88, yg, cur_z))
            v1 = bm.verts.new((hw * 0.88, yg, cur_z))
            v2 = bm.verts.new((0.0, yg * 0.94, cur_z + th * 0.95))
            yg2 = yg - sy * 0.020
            u0 = bm.verts.new((-hw * 0.88, yg2, cur_z))
            u1 = bm.verts.new((hw * 0.88, yg2, cur_z))
            u2 = bm.verts.new((0.0, yg2 * 0.94, cur_z + th * 0.95))
            fg = bm.faces.new((v0, v1, v2) if sy < 0 else (v1, v0, v2))
            fg.material_index = 1 if mat_gable else 0
            bm.faces.new((u1, u0, u2) if sy < 0 else (u0, u1, u2)).material_index = 1 if mat_gable else 0
        # Chóp nhọn chofa hai đầu nóc & sừng mái góc
        if mat_gold:
            for sy in (-1, 1):
                create_cylinder(f"{name}_Chofa_{ti}_{sy}", 0.012 * sc, 0.002, th * 0.55, 6, (0.0, sy * hd * 0.94, cur_z + th * 1.15), rotation=(sy * 0.25, 0, 0), mat=mat_gold, parent=grp, bevel=0.0)
                for sx in (-1, 1):
                    create_cylinder(f"{name}_Horn_{ti}_{sx}_{sy}", 0.009 * sc, 0.002, th * 0.34, 5, (sx * hw * 0.96, sy * hd * 0.96, cur_z + eave_lift + th * 0.14), rotation=(sy * 0.35, -sx * 0.35, 0), mat=mat_gold, parent=grp, bevel=0.0)
        cur_z += th * 0.54
    if mat_gold:
        create_cylinder(f"{name}_TopSpire", 0.016, 0.003, height * 0.48, 8, (0, 0, cur_z + height * 0.34), mat=mat_gold, parent=grp, bevel=0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_obj = bpy.data.meshes.new(f"{name}_RoofMesh")
    bm.to_mesh(m_obj)
    bm.free()
    m_obj.validate(clean_customdata=True)
    ro = bpy.data.objects.new(f"{name}_Roof", m_obj)
    ro.data.materials.append(mat_roof)
    if mat_gable:
        ro.data.materials.append(mat_gable)
    link_to_parent(ro, grp)
    for p in ro.data.polygons:
        p.use_smooth = False
    return grp


def create_karst_peak_hd(
    name: str,
    width: float,
    depth: float,
    height: float,
    peaks: int = 3,
    seed: int = 17,
    location=(0.0, 0.0, 0.0),
    mat_rock=None,
    mat_moss=None,
    mat_trunk=None,
    with_trees: bool = True,
    parent=None,
):
    """Núi đá vôi vách đứng tự nhiên nhiều chỏm nhọn/tròn không đều, phủ cây xanh (thay nón cụt)."""
    grp = create_empty(name, location=location, parent=parent)
    rng = random.Random(seed)
    bm = bmesh.new()
    segs_x, segs_y = 20, 14
    hw, hd = width * 0.5, depth * 0.5
    # Sinh các chỏm đỉnh phân bố lệch tự nhiên
    lobes = []
    for k in range(max(1, peaks)):
        t_k = (k / max(1, peaks - 1)) - 0.5 if peaks > 1 else 0.0
        lx = t_k * width * 0.54 + rng.uniform(-0.04, 0.04) * width
        ly = rng.uniform(-0.16, 0.16) * depth
        lh = height * (1.0 - 0.24 * abs(t_k) + rng.uniform(-0.08, 0.08))
        lr = max(width, depth) * (0.28 + 0.08 * (1.0 - abs(t_k)))
        lobes.append((lx, ly, lh, lr))

    top_g, bot_g = [], []
    for ix in range(segs_x + 1):
        u = ix / segs_x
        x = -hw + u * width
        t_row, b_row = [], []
        for iy in range(segs_y + 1):
            v = iy / segs_y
            y = -hd + v * depth
            # Mép biên vát tròn tự nhiên không tạo tường phẳng dựng vuông góc
            edge_fade = min(1.0, (min(u, 1.0 - u) * 3.8)) * min(1.0, (min(v, 1.0 - v) * 3.8))
            h_val = 0.02
            for lx, ly, lh, lr in lobes:
                d = math.hypot((x - lx) / max(0.05, lr * 0.85), (y - ly) / max(0.05, lr * 0.72))
                # Hàm mũ dốc đứng đặc trưng karst: vách đứng 75°, đỉnh tròn/nhọn tự nhiên
                contrib = lh * math.exp(- (d ** 2.35) * 1.45)
                if contrib > h_val:
                    h_val = contrib
            nv = noise.fractal(Vector((x * 5.2 + seed * 3.7, y * 5.2 + seed * 2.1, 1.1)), 0.95, 2.2, 4)
            crag = noise.fractal(Vector((x * 11.0 + seed, y * 11.0, h_val * 6.0)), 0.85, 2.0, 2)
            z = max(0.008, edge_fade * (h_val * (1.0 + 0.24 * nv) + 0.035 * crag * height))
            t_row.append(bm.verts.new((x, y, z)))
            b_row.append(bm.verts.new((x, y, 0.0)))
        top_g.append(t_row)
        bot_g.append(b_row)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    crown_pts = []
    for ix in range(segs_x):
        for iy in range(segs_y):
            f = bm.faces.new((top_g[ix][iy], top_g[ix + 1][iy], top_g[ix + 1][iy + 1], top_g[ix][iy + 1]))
            f.normal_update()
            fc = f.calc_center_median()
            is_moss = (mat_moss is not None and f.normal.z > 0.56 and fc.z > height * 0.24)
            f.material_index = 1 if is_moss else 0
            for lp in f.loops:
                co = lp.vert.co
                lp[uv_layer].uv = (co.x * 1.8 + 0.5, co.y * 1.8 + 0.5) if is_moss else ((co.x + co.y) * 1.5, co.z * 1.8)
            if is_moss and len(crown_pts) < 18 and rng.random() < 0.28:
                crown_pts.append((fc.x, fc.y, fc.z))

    for ix in range(segs_x):
        bm.faces.new((bot_g[ix][0], bot_g[ix + 1][0], top_g[ix + 1][0], top_g[ix][0])).material_index = 0
        bm.faces.new((top_g[ix][segs_y], top_g[ix + 1][segs_y], bot_g[ix + 1][segs_y], bot_g[ix][segs_y])).material_index = 0
    for iy in range(segs_y):
        bm.faces.new((top_g[0][iy], top_g[0][iy + 1], bot_g[0][iy + 1], bot_g[0][iy])).material_index = 0
        bm.faces.new((bot_g[segs_x][iy], bot_g[segs_x][iy + 1], top_g[segs_x][iy + 1], top_g[segs_x][iy])).material_index = 0
    bm.faces.new((bot_g[0][0], bot_g[0][segs_y], bot_g[segs_x][segs_y], bot_g[segs_x][0])).material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate(clean_customdata=True)
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat_rock)
    if mat_moss is not None:
        obj.data.materials.append(mat_moss)
    link_to_parent(obj, grp)
    apply_weighted_smooth(obj)

    if with_trees and mat_moss and crown_pts:
        # Gộp tán cây phủ sườn & đỉnh núi vào 1 mesh gọn tris
        bm_t = bmesh.new()
        for ci, (tx, ty, tz) in enumerate(crown_pts[:8]):
            tmp = bmesh.new()
            bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=min(width, depth) * rng.uniform(0.08, 0.13))
            for v in tmp.verts:
                v.co.x += tx
                v.co.y += ty
                v.co.z = v.co.z * 0.72 + tz
            me_tmp = bpy.data.meshes.new("_tmp_k_tr")
            tmp.to_mesh(me_tmp)
            tmp.free()
            bm_t.from_mesh(me_tmp)
            bpy.data.meshes.remove(me_tmp)
        _add_mesh_from_bmesh(f"{name}_Foliage", bm_t, mat=mat_moss, parent=grp, smooth=True)
    return grp


def create_waterfall_curtain_hd(
    name: str,
    width: float,
    height: float,
    drop_forward: float,
    location=(0.0, 0.0, 0.0),
    rot_z: float = 0.0,
    mat_water=None,
    mat_foam=None,
    seed: int = 1,
    parent=None,
):
    """Dải thác nước cong mềm ôm vách đá nhiều dòng chảy + chỏm bọt trắng mềm ở chân thác."""
    grp = create_empty(name, location=location, parent=parent)
    grp.rotation_euler = (0.0, 0.0, rot_z)
    bm = bmesh.new()
    nu, nv = 12, 8
    hw = width * 0.5
    thick = 0.016
    front_g, back_g = [], []
    for iv in range(nv + 1):
        t = iv / nv  # 0 đỉnh thác -> 1 chân thác
        # Parabol ôm vách đá ra phía -Y
        y_base = -drop_forward * (t ** 1.45)
        z_base = height * (1.0 - t ** 1.65)
        f_row, b_row = [], []
        for iu in range(nu + 1):
            u = (iu / nu) * 2.0 - 1.0
            # Thu nhẹ ở đỉnh, loe nhẹ ở chân thác
            w_scale = 0.88 + 0.16 * t
            x = u * hw * w_scale
            # Gợn sóng chia nhánh dòng nước dọc thân thác
            ripple = 0.012 * math.sin(u * math.pi * 3.5 + seed) * math.sin(t * math.pi)
            f_row.append(bm.verts.new((x, y_base - ripple, z_base)))
            b_row.append(bm.verts.new((x, y_base + thick - ripple * 0.5, z_base)))
        front_g.append(f_row)
        back_g.append(b_row)

    uv_l = bm.loops.layers.uv.new("UVMap")
    for iv in range(nv):
        for iu in range(nu):
            ff = bm.faces.new((front_g[iv][iu], front_g[iv + 1][iu], front_g[iv + 1][iu + 1], front_g[iv][iu + 1]))
            fb = bm.faces.new((back_g[iv][iu], back_g[iv][iu + 1], back_g[iv + 1][iu + 1], back_g[iv + 1][iu]))
            for f in (ff, fb):
                for lp in f.loops:
                    lp[uv_l].uv = ((lp.vert.co.x / max(0.05, width)) + 0.5, 1.0 - lp.vert.co.z / max(0.05, height))
    for iu in range(nu):
        bm.faces.new((front_g[0][iu], front_g[0][iu + 1], back_g[0][iu + 1], back_g[0][iu]))
        bm.faces.new((back_g[nv][iu], back_g[nv][iu + 1], front_g[nv][iu + 1], front_g[nv][iu]))
    for iv in range(nv):
        bm.faces.new((front_g[iv][0], back_g[iv][0], back_g[iv + 1][0], front_g[iv + 1][0]))
        bm.faces.new((back_g[iv][nu], front_g[iv][nu], front_g[iv + 1][nu], back_g[iv + 1][nu]))

    _add_mesh_from_bmesh(f"{name}_Curtain", bm, mat=mat_water, parent=grp, smooth=True)

    # Cụm bọt mềm chân thác
    if mat_foam:
        bm_f = bmesh.new()
        rng = random.Random(seed + 41)
        for bi in range(4):
            u_b = -0.34 + 0.68 * (bi / 3.0)
            tmp = bmesh.new()
            bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=width * rng.uniform(0.14, 0.20))
            for v in tmp.verts:
                v.co.x = v.co.x * 1.3 + u_b * width
                v.co.y = v.co.y * 0.85 - drop_forward * 0.96
                v.co.z = max(0.0, v.co.z * 0.42 + 0.015)
            me_tmp = bpy.data.meshes.new("_tmp_foam")
            tmp.to_mesh(me_tmp)
            tmp.free()
            bm_f.from_mesh(me_tmp)
            bpy.data.meshes.remove(me_tmp)
        _add_mesh_from_bmesh(f"{name}_Foam", bm_f, mat=mat_foam, parent=grp, smooth=True)
    return grp


def create_vn_boat_hd(
    name: str,
    style: str = "ghe_tam_ban",
    length: float = 0.28,
    location=(0.0, 0.0, 0.0),
    rot_z: float = 0.0,
    mats=None,
    parent=None,
):
    """5 loại thuyền/bè đặc trưng vùng miền Việt Nam (thay thuyền chèo phương Tây)."""
    grp = create_empty(name, location=location, parent=parent)
    grp.rotation_euler = (0.0, 0.0, rot_z)
    m_wood = mats.get("wood_dark")
    m_bamboo = mats.get("bamboo_raft") or mats.get("cream") or m_wood

    if style == "be_tre":
        # Bè tre truyền thống thác Bản Giốc / vùng cao: ghép 9 thân tre buộc nẹp ngang + 2 mái dầm
        n_logs = 8
        rad = length * 0.042
        spacing = rad * 1.85
        bm = bmesh.new()
        for i in range(n_logs):
            lx = (i - (n_logs - 1) * 0.5) * spacing
            log_len = length * (0.94 + 0.06 * math.cos(i - n_logs * 0.5))
            segs = 6
            pts_f, pts_b = [], []
            for s in range(segs):
                a = 2.0 * math.pi * s / segs
                rx, rz = lx + math.cos(a) * rad, math.sin(a) * rad + rad
                pts_f.append(bm.verts.new((rx, -log_len * 0.5, rz + rad * 0.7)))
                pts_b.append(bm.verts.new((rx, log_len * 0.5, rz)))
            for s in range(segs):
                ns = (s + 1) % segs
                bm.faces.new((pts_f[s], pts_f[ns], pts_b[ns], pts_b[s]))
            bm.faces.new(list(reversed(pts_f)))
            bm.faces.new(pts_b)
        _add_mesh_from_bmesh(f"{name}_Logs", bm, mat=m_bamboo, parent=grp, smooth=True)
        for ky in (-length * 0.28, 0.0, length * 0.28):
            create_crisp_box(f"{name}_Tie_{ky:.2f}", (n_logs * spacing, rad * 1.2, rad * 0.8), (0, ky, rad * 2.05), mat=m_wood, parent=grp)
        return grp

    if style == "thung_chai":
        # Thuyền thúng tròn đan tre viền vành cạp
        r_top = length * 0.52
        r_bot = r_top * 0.68
        h = length * 0.34
        create_cylinder(f"{name}_Outer", r_bot, r_top, h, 14, (0, 0, h * 0.5), mat=m_bamboo, parent=grp, bevel=0.0)
        rim = create_torus_ring(f"{name}_Rim", major_r=r_top, minor_r=r_top * 0.08, major_seg=14, minor_seg=6, z=h, mat=m_wood, parent=grp)
        return grp

    # Thuyền dài (ghe_tam_ban, xuong_ba_la, thuyen_doc_moc)
    width_ratio = {"ghe_tam_ban": 0.30, "xuong_ba_la": 0.22, "thuyen_doc_moc": 0.16}.get(style, 0.24)
    hw = length * width_ratio * 0.5
    hl = length * 0.5
    stations = [
        (-1.00, 0.03, 0.06, 0.11),
        (-0.62, 0.68, 0.01, 0.08),
        (0.00, 1.00, 0.00, 0.07),
        (0.62, 0.72, 0.01, 0.08),
        (1.00, 0.12 if style == "xuong_ba_la" else 0.28, 0.05, 0.105),
    ]
    bm = bmesh.new()
    rings = []
    for yt, wr, zb, zt in stations:
        y = yt * hl
        w_cur = hw * wr
        rings.append([
            bm.verts.new((-w_cur * 0.7, y, zb * length)),
            bm.verts.new((w_cur * 0.7, y, zb * length)),
            bm.verts.new((w_cur, y, zt * length)),
            bm.verts.new((-w_cur, y, zt * length)),
        ])
    for i in range(len(rings) - 1):
        for s in range(4):
            ns = (s + 1) % 4
            bm.faces.new((rings[i][s], rings[i][ns], rings[i + 1][ns], rings[i + 1][s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    _add_mesh_from_bmesh(f"{name}_Hull", bm, mat=m_wood, parent=grp, smooth=True)
    if style == "ghe_tam_ban":
        create_crisp_box(f"{name}_Canopy", (hw * 1.4, length * 0.34, length * 0.10), (0, length * 0.04, length * 0.11), mat=m_bamboo, parent=grp)
    return grp


def _add_tapered_limb(bm, p0: Vector, p1: Vector, r0: float, r1: float, segs: int = 10):
    """Thêm khối ống côn kín hai đầu kèm cầu khớp vào bmesh để Voxel Remesh nối liền mạch."""
    vec = p1 - p0
    ln = vec.length
    if ln < 1e-5:
        return
    quat = vec.normalized().to_track_quat("Z", "Y")
    # Tạo ống + 2 nắp bán cầu qua intermediate bmesh
    tbm = bmesh.new()
    bmesh.ops.create_cone(
        tbm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r0, radius2=r1, depth=ln,
    )
    rot_m = quat.to_matrix().to_4x4()
    mid = (p0 + p1) * 0.5
    for v in tbm.verts:
        v.co = (rot_m @ v.co) + mid
    me_t = bpy.data.meshes.new("_tmp_lmb")
    tbm.to_mesh(me_t)
    tbm.free()
    bm.from_mesh(me_t)
    bpy.data.meshes.remove(me_t)

    for pt, rad in ((p0, r0 * 1.02), (p1, r1 * 1.02)):
        sbm = bmesh.new()
        bmesh.ops.create_uvsphere(sbm, u_segments=segs, v_segments=6, radius=rad)
        for v in sbm.verts:
            v.co += pt
        me_s = bpy.data.meshes.new("_tmp_jnt")
        sbm.to_mesh(me_s)
        sbm.free()
        bm.from_mesh(me_s)
        bpy.data.meshes.remove(me_s)


def _add_loft_profile(bm, profile: list[tuple[float, float, float, float, float]], segs: int = 14, offset=(0, 0, 0)):
    """Loft các lát cắt elip kín từ chân lên cổ tạo thân áo choàng/áo kaki/áo dài/váy có nếp gấp."""
    ox, oy, oz = offset
    rings = []
    for z, rx, ry, cx, cy in profile:
        row = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            pleat = 1.0 + (0.06 * math.cos(a * 6.0) if z < profile[-1][0] * 0.65 else 0.0)
            row.append(bm.verts.new((ox + cx + rx * pleat * math.cos(a), oy + cy + ry * pleat * math.sin(a), oz + z)))
        rings.append(row)
    for ir in range(len(rings) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[ir][i], rings[ir][ni], rings[ir + 1][ni], rings[ir + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def _add_sculpt_box(bm, dims: tuple[float, float, float], loc: tuple[float, float, float], rot=(0.0, 0.0, 0.0)):
    tbm = bmesh.new()
    bmesh.ops.create_cube(tbm, size=1.0)
    rot_m = Euler(rot, "XYZ").to_matrix().to_4x4()
    sx, sy, sz = dims
    lx, ly, lz = loc
    for v in tbm.verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        v.co = (rot_m @ p) + Vector((lx, ly, lz))
    me = bpy.data.meshes.new("_tmp_sbox")
    tbm.to_mesh(me)
    tbm.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def create_sculpted_figure_group_hd(
    name: str,
    figures: list[dict],
    extra_solids: list[dict] | None = None,
    voxel_res: float = 56.0,
    target_tris: int = 3400,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mat=None,
    crisp_attachments: list[dict] | None = None,
    parent=None,
):
    """
    Điêu khắc cụm tượng đài 1 hoặc nhiều nhân vật liền khối bằng giải phẫu + Voxel Remesh + Smooth + Decimate.
    Quy ước mặt trước -Y:
      - Tay PHẢI (anatomical right) nằm bên -X (trái màn hình khi nhìn từ chính diện)
      - Tay TRÁI (anatomical left) nằm bên +X (phải màn hình khi nhìn từ chính diện)
    Mỗi dict trong `figures` có thể gồm:
      offset=(x,y,z), height, yaw_deg, garment='tunic'|'armor'|'robe'|'ao_dai'|'skirt'|'soldier',
      headgear='none'|'crown'|'helmet'|'pith'|'conical'|'turban'|'halo',
      cape=bool, stance='standing'|'stride',
      arm_r_elbow=(dx,dy,dz), arm_r_hand=(dx,dy,dz)  (tính tương đối theo chiều cao H từ gốc vai),
      arm_l_elbow=(dx,dy,dz), arm_l_hand=(dx,dy,dz),
      item_r='none'|'vase'|'sword'|'scroll'|'flag_pole', item_l='none'|'vase'|'sword'|'rifle'|'spear'|'baby'|'net'|'pillar_touch'
    """
    grp = create_empty(name, location=location, parent=parent)
    grp.rotation_euler = rotation
    bm = bmesh.new()
    max_h = 0.25

    for fig in figures:
        H = float(fig.get("height", 0.50))
        max_h = max(max_h, H)
        fx, fy, fz = fig.get("offset", (0.0, 0.0, 0.0))
        yaw = math.radians(float(fig.get("yaw_deg", 0.0)))
        rot_fig = Euler((0.0, 0.0, yaw), "XYZ").to_matrix()
        fbm = bmesh.new()

        garment = fig.get("garment", "tunic")
        # 1. Thân & trang phục kín khối theo chiều cao H
        if garment == "armor":
            # Đôi ủng giáp đứng vững dưới vạt áo giáp (0.02..0.30*H)
            _add_tapered_limb(fbm, Vector((-0.064 * H, 0.0, 0.02 * H)), Vector((-0.056 * H, 0.0, 0.30 * H)), 0.052 * H, 0.058 * H, 10)
            _add_tapered_limb(fbm, Vector((0.064 * H, 0.0, 0.02 * H)), Vector((0.056 * H, 0.0, 0.30 * H)), 0.052 * H, 0.058 * H, 10)
            profile = [
                (0.26 * H, 0.148 * H, 0.102 * H, 0.0, 0.0),
                (0.42 * H, 0.142 * H, 0.100 * H, 0.0, 0.0),
                (0.56 * H, 0.112 * H, 0.086 * H, 0.0, -0.006 * H),
                (0.72 * H, 0.152 * H, 0.098 * H, 0.0, -0.008 * H),
                (0.81 * H, 0.148 * H, 0.084 * H, 0.0, -0.005 * H),
                (0.855 * H, 0.062 * H, 0.056 * H, 0.0, 0.0),
            ]
        elif garment == "robe":
            profile = [
                (0.00 * H, 0.155 * H, 0.125 * H, 0.0, 0.0),
                (0.22 * H, 0.132 * H, 0.105 * H, 0.0, 0.0),
                (0.46 * H, 0.112 * H, 0.092 * H, 0.0, -0.005 * H),
                (0.66 * H, 0.128 * H, 0.094 * H, 0.0, -0.006 * H),
                (0.80 * H, 0.122 * H, 0.078 * H, 0.0, -0.004 * H),
                (0.855 * H, 0.056 * H, 0.052 * H, 0.0, 0.0),
            ]
        elif garment == "skirt":
            profile = [
                (0.00 * H, 0.158 * H, 0.135 * H, 0.0, 0.0),
                (0.28 * H, 0.138 * H, 0.115 * H, 0.0, 0.0),
                (0.48 * H, 0.098 * H, 0.080 * H, 0.0, -0.004 * H),
                (0.70 * H, 0.118 * H, 0.082 * H, 0.0, -0.005 * H),
                (0.80 * H, 0.116 * H, 0.074 * H, 0.0, -0.003 * H),
                (0.85 * H, 0.052 * H, 0.048 * H, 0.0, 0.0),
            ]
        elif garment == "soldier":
            # Chân tách vững (quân nhân đứng tấn / tiến lên) + thân áo quân phục thắt lưng
            _add_tapered_limb(fbm, Vector((-0.075 * H, 0.0, 0.02 * H)), Vector((-0.062 * H, -0.015 * H, 0.44 * H)), 0.055 * H, 0.065 * H, 10)
            _add_tapered_limb(fbm, Vector((0.075 * H, 0.02 * H, 0.02 * H)), Vector((0.062 * H, 0.0, 0.44 * H)), 0.055 * H, 0.065 * H, 10)
            profile = [
                (0.40 * H, 0.125 * H, 0.085 * H, 0.0, 0.0),
                (0.55 * H, 0.105 * H, 0.078 * H, 0.0, -0.004 * H),
                (0.70 * H, 0.132 * H, 0.086 * H, 0.0, -0.006 * H),
                (0.80 * H, 0.132 * H, 0.076 * H, 0.0, -0.004 * H),
                (0.855 * H, 0.056 * H, 0.050 * H, 0.0, 0.0),
            ]
        else:  # 'tunic' (Quần âu tách ống rõ dưới gấu áo đại cán / áo dài nam)
            _add_tapered_limb(fbm, Vector((-0.056 * H, 0.0, 0.02 * H)), Vector((-0.052 * H, 0.0, 0.45 * H)), 0.048 * H, 0.054 * H, 10)
            _add_tapered_limb(fbm, Vector((0.056 * H, 0.0, 0.02 * H)), Vector((0.052 * H, 0.0, 0.45 * H)), 0.048 * H, 0.054 * H, 10)
            profile = [
                (0.41 * H, 0.122 * H, 0.094 * H, 0.0, 0.0),
                (0.49 * H, 0.114 * H, 0.086 * H, 0.0, -0.003 * H),
                (0.58 * H, 0.106 * H, 0.082 * H, 0.0, -0.005 * H),
                (0.72 * H, 0.130 * H, 0.088 * H, 0.0, -0.006 * H),
                (0.805 * H, 0.128 * H, 0.076 * H, 0.0, -0.004 * H),
                (0.855 * H, 0.055 * H, 0.050 * H, 0.0, 0.0),
            ]
            # Nẹp cúc áo thẳng đứng & ve cổ áo chữ V giúp phân biệt rõ áo khoác kaki/cổ truyền
            _add_sculpt_box(fbm, (0.042 * H, 0.022 * H, 0.24 * H), (0.0, -0.082 * H, 0.64 * H))
            for sx in (-1.0, 1.0):
                _add_sculpt_box(fbm, (0.036 * H, 0.024 * H, 0.10 * H), (sx * 0.038 * H, -0.078 * H, 0.78 * H), rot=(0.0, sx * -0.35, 0.0))
        _add_loft_profile(fbm, profile, segs=14)

        if fig.get("cape", False):
            # Áo choàng bay sau lưng (đặc trưng Quang Trung, Trần Hưng Đạo, Ngô Quyền)
            _add_sculpt_box(fbm, (0.29 * H, 0.042 * H, 0.62 * H), (0.0, 0.095 * H, 0.48 * H), rot=(-0.11, 0.0, 0.0))

        # 2. Cổ & Đầu tỷ lệ điêu khắc chuẩn (1:6.8 -> dễ nhận diện ở cự ly sa bàn)
        _add_tapered_limb(fbm, Vector((0, 0, 0.82 * H)), Vector((0, -0.006 * H, 0.885 * H)), 0.048 * H, 0.044 * H, 10)
        head_r = 0.068 * H
        sbm = bmesh.new()
        bmesh.ops.create_uvsphere(sbm, u_segments=12, v_segments=8, radius=head_r)
        for v in sbm.verts:
            v.co.z = v.co.z * 1.18 + 0.922 * H
            v.co.y = v.co.y * 1.05 - 0.010 * H
        me_h = bpy.data.meshes.new("_tmp_head")
        sbm.to_mesh(me_h)
        sbm.free()
        fbm.from_mesh(me_h)
        bpy.data.meshes.remove(me_h)
        # Gờ mày & sống mũi nhẹ về phía -Y để gương mặt bắt sáng khi render 45 độ
        _add_sculpt_box(fbm, (0.072 * H, 0.028 * H, 0.022 * H), (0.0, -0.068 * H, 0.935 * H))
        _add_tapered_limb(fbm, Vector((0.0, -0.070 * H, 0.936 * H)), Vector((0.0, -0.080 * H, 0.905 * H)), 0.016 * H, 0.012 * H, 6)
        if fig.get("beard", False):
            _add_tapered_limb(fbm, Vector((0.0, -0.066 * H, 0.892 * H)), Vector((0.0, -0.058 * H, 0.848 * H)), 0.024 * H, 0.008 * H, 8)
        if fig.get("belt", False):
            _add_sculpt_box(fbm, (0.24 * H, 0.19 * H, 0.042 * H), (0.0, -0.004 * H, 0.54 * H))
        if garment == "armor":
            _add_sculpt_box(fbm, (0.14 * H, 0.042 * H, 0.14 * H), (0.0, -0.072 * H, 0.68 * H))
            for sx in (-1.0, 1.0):
                _add_sculpt_box(fbm, (0.088 * H, 0.13 * H, 0.055 * H), (sx * 0.145 * H, 0.0, 0.79 * H), rot=(0.0, sx * 0.25, 0.0))

        # 3. Mũ / Vương miện / Tóc
        hg = fig.get("headgear", "none")
        if hg == "helmet":  # Mũ trụ / mũ sắt danh tướng
            _add_tapered_limb(fbm, Vector((0, -0.010 * H, 0.945 * H)), Vector((0, -0.008 * H, 1.025 * H)), 0.076 * H, 0.036 * H, 10)
            _add_tapered_limb(fbm, Vector((0, -0.008 * H, 1.020 * H)), Vector((0, -0.008 * H, 1.055 * H)), 0.022 * H, 0.008 * H, 8)
        elif hg == "crown":  # Vương miện Phật Bà / mũ miện hoàng đế
            _add_tapered_limb(fbm, Vector((0, -0.010 * H, 0.955 * H)), Vector((0, -0.008 * H, 1.055 * H)), 0.068 * H, 0.042 * H, 10)
        elif hg == "pith":  # Mũ cối / mũ nan bọc lưới chiến sĩ (vành mũ rộng rõ ràng + chóp mũ)
            _add_tapered_limb(fbm, Vector((0, -0.010 * H, 0.942 * H)), Vector((0, -0.008 * H, 0.962 * H)), 0.118 * H, 0.106 * H, 12)
            _add_tapered_limb(fbm, Vector((0, -0.010 * H, 0.960 * H)), Vector((0, -0.008 * H, 1.018 * H)), 0.084 * H, 0.042 * H, 12)
        elif hg == "turban":  # Khăn vấn đồng bào dân tộc
            _add_tapered_limb(fbm, Vector((0, -0.010 * H, 0.942 * H)), Vector((0, -0.008 * H, 1.005 * H)), 0.082 * H, 0.080 * H, 10)
        elif hg == "conical":  # Nón / mũ dân tộc vành rộng
            _add_tapered_limb(fbm, Vector((0, -0.010 * H, 0.950 * H)), Vector((0, -0.008 * H, 1.020 * H)), 0.115 * H, 0.022 * H, 12)
        else:  # Chỏm tóc điêu khắc nhẹ sau gáy/đỉnh đầu (tránh đầu trọc)
            _add_tapered_limb(fbm, Vector((0, 0.004 * H, 0.948 * H)), Vector((0, 0.006 * H, 0.992 * H)), 0.072 * H, 0.044 * H, 10)

        # 4. Hai cánh tay chuẩn khớp vai -> khuỷu -> cổ tay/bàn tay (tay phải bên -X, tay trái bên +X)
        sh_r = Vector((-0.132 * H, -0.004 * H, 0.775 * H))
        sh_l = Vector((0.132 * H, -0.004 * H, 0.775 * H))
        arm_thick = 0.040 * H if garment in ("armor", "robe") else 0.036 * H

        p_re = sh_r + Vector(fig.get("arm_r_elbow", (-0.06, -0.02, -0.14))) * H
        p_rh = sh_r + Vector(fig.get("arm_r_hand", (-0.07, -0.05, -0.28))) * H
        p_le = sh_l + Vector(fig.get("arm_l_elbow", (0.06, -0.02, -0.14))) * H
        p_lh = sh_l + Vector(fig.get("arm_l_hand", (0.07, -0.05, -0.28))) * H

        _add_tapered_limb(fbm, sh_r, p_re, arm_thick, arm_thick * 0.88, 9)
        _add_tapered_limb(fbm, p_re, p_rh, arm_thick * 0.86, arm_thick * 0.68, 9)
        _add_tapered_limb(fbm, sh_l, p_le, arm_thick, arm_thick * 0.88, 9)
        _add_tapered_limb(fbm, p_le, p_lh, arm_thick * 0.86, arm_thick * 0.68, 9)
        # Bàn tay thuôn rõ ở cổ tay
        _add_tapered_limb(fbm, p_rh, p_rh + (p_rh - p_re).normalized() * (0.048 * H), arm_thick * 0.66, arm_thick * 0.42, 8)
        _add_tapered_limb(fbm, p_lh, p_lh + (p_lh - p_le).normalized() * (0.048 * H), arm_thick * 0.66, arm_thick * 0.42, 8)

        # 5. Đạo cụ / vật cầm dính liền vào khối điêu khắc
        ir = fig.get("item_r", "none")
        il = fig.get("item_l", "none")
        if ir == "scroll":
            _add_tapered_limb(fbm, p_rh + Vector((-0.02 * H, -0.03 * H, -0.04 * H)), p_rh + Vector((0.02 * H, -0.05 * H, 0.12 * H)), 0.026 * H, 0.026 * H, 8)
        elif ir == "vase" or il == "vase":
            vp = p_lh if il == "vase" else p_rh
            _add_tapered_limb(fbm, vp + Vector((0, -0.02 * H, -0.06 * H)), vp + Vector((0, -0.04 * H, 0.05 * H)), 0.036 * H, 0.018 * H, 8)
        if il == "sword":
            _add_tapered_limb(fbm, p_lh + Vector((0.01 * H, -0.02 * H, 0.04 * H)), p_lh + Vector((0.05 * H, 0.08 * H, -0.40 * H)), 0.022 * H, 0.014 * H, 8)
        elif il == "baby":
            # Em bé dân tộc Thái ngồi trên vai/cánh tay chiến sĩ
            bh = 0.28 * H
            _add_tapered_limb(fbm, p_lh + Vector((0.0, 0.01 * H, -0.02 * H)), p_lh + Vector((0.0, 0.0, 0.16 * H)), 0.048 * H, 0.042 * H, 8)
            _add_tapered_limb(fbm, p_lh + Vector((0.0, -0.005 * H, 0.15 * H)), p_lh + Vector((0.0, -0.01 * H, bh)), 0.044 * H, 0.040 * H, 8)
        elif il == "rifle" or ir == "rifle":
            rp = p_lh if il == "rifle" else p_rh
            _add_tapered_limb(fbm, rp + Vector((-0.14 * H, 0.02 * H, -0.04 * H)), rp + Vector((0.18 * H, -0.10 * H, 0.04 * H)), 0.020 * H, 0.014 * H, 8)
        elif il == "net":
            # Tấm lưới đánh cá vác vai người lính biển Hoàng Sa
            _add_sculpt_box(fbm, (0.065 * H, 0.20 * H, 0.18 * H), (sh_l.x + 0.02 * H, sh_l.y + 0.06 * H, sh_l.z + 0.04 * H), rot=(0.3, 0.2, 0.0))

        # Biến đổi bmesh nhân vật sang tọa độ cụm và gộp vào bm tổng
        for v in fbm.verts:
            v.co = (rot_fig @ v.co) + Vector((fx, fy, fz))
        me_f = bpy.data.meshes.new("_tmp_fig")
        fbm.to_mesh(me_f)
        fbm.free()
        bm.from_mesh(me_f)
        bpy.data.meshes.remove(me_f)

    # Khối bổ sung cùng đồng/đá để remesh liền (ví dụ lá cờ đồng bay Điện Biên Phủ, cột mốc Vạn Lý Hoàng Sa)
    for es in extra_solids or []:
        kind = es.get("kind", "box")
        if kind == "limb":
            _add_tapered_limb(bm, Vector(es["p0"]), Vector(es["p1"]), float(es["r0"]), float(es["r1"]), segs=10)
        elif kind == "flag_cloth":
            # Lá cờ đồng uốn lượn dày dặn (hỗ trợ bay chéo tilt_z & taper_left cho Điện Biên Phủ)
            x0, y0, z0 = es["origin"]
            fw, fh, fth = float(es["w"]), float(es["h"]), float(es.get("thickness", 0.024))
            tilt_z = float(es.get("tilt_z", 0.0))
            taper_left = float(es.get("taper_left", 1.0))
            for si in range(7):
                t = (si + 0.5) / 7.0
                cx = x0 - fw * 0.5 + t * fw
                cy = y0 + 0.026 * math.sin(t * math.pi * 1.8)
                cz = z0 + (t - 0.5) * tilt_z
                fh_cur = fh * (taper_left + (1.0 - taper_left) * t)
                _add_sculpt_box(bm, (fw / 6.2, fth, fh_cur), (cx, cy, cz), rot=(0.0, 0.0, 0.22 * math.cos(t * math.pi * 1.8)))
        else:
            _add_sculpt_box(bm, es["dims"], es["loc"], es.get("rot", (0.0, 0.0, 0.0)))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate(clean_customdata=True)
    obj = bpy.data.objects.new(name, mesh)
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, grp)

    # Hợp nhất toàn bộ khối điêu khắc bằng Voxel Remesh -> Smooth -> Decimate
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    vox = max(0.004, min(0.022, max_h / float(voxel_res)))
    rem = obj.modifiers.new("SculptVoxel", "REMESH")
    rem.mode = "VOXEL"
    rem.voxel_size = vox
    rem.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier="SculptVoxel")

    sm = obj.modifiers.new("SculptSmooth", "SMOOTH")
    sm.factor = 0.30
    sm.iterations = 2
    bpy.ops.object.modifier_apply(modifier="SculptSmooth")

    cur_tris_est = sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)
    if cur_tris_est > target_tris:
        dec = obj.modifiers.new("SculptDec", "DECIMATE")
        dec.decimate_type = "COLLAPSE"
        dec.use_collapse_triangulate = True
        dec.ratio = max(0.02, min(1.0, (target_tris * 0.96) / float(cur_tris_est)))
        bpy.ops.object.modifier_apply(modifier="SculptDec")

    obj.data.validate(clean_customdata=True)
    for p in obj.data.polygons:
        p.use_smooth = True

    # Chi tiết mảnh sắc nét gắn sau voxel (giáo, kiếm nhọn, bệ nổi nếu có) dùng đúng cùng 1 vật liệu
    for idx, ca in enumerate(crisp_attachments or []):
        m_ca = ca.get("mat") or mat
        if ca.get("kind") == "cylinder":
            create_cylinder(f"{name}_Att_{idx}", ca["r0"], ca["r1"], ca["h"], 8, ca["loc"], rotation=ca.get("rot", (0, 0, 0)), mat=m_ca, parent=grp, bevel=0.0)
        else:
            create_crisp_box(f"{name}_Att_{idx}", ca["dims"], ca["loc"], rotation=ca.get("rot", (0, 0, 0)), mat=m_ca, parent=grp)

    return grp


if __name__ == "__main__":
    out = generate_batch2_hd_textures(force=True)
    print(f"[kit_hd_extra] Generated {len(out)} textures in {TMP_TEX_DIR}")
