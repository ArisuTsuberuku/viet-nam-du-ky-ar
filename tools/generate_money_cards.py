#!/usr/bin/env python3
"""
Tạo 5 tờ Xu Đông Sơn hư cấu (.webp) cho khay ngân quỹ 3D trên Playmat.
Đọc tên thương hiệu và đơn vị tiền từ data/brand.json; sử dụng font Be Vietnam Pro (OFL)
trong art/fonts/ (không phụ thuộc font hệ thống Windows, không dùng chữ bản quyền hay tiền thật).

Chạy:
  python tools/generate_money_cards.py
"""
import json
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
BRAND_PATH = REPO_ROOT / "data" / "brand.json"
FONT_DIR = REPO_ROOT / "art" / "fonts"
OUT_DIR = REPO_ROOT / "public" / "assets" / "money"

BRAND = json.loads(BRAND_PATH.read_text(encoding="utf-8"))
CURRENCY_NAME = BRAND.get("currencyName", "Xu Đông Sơn").upper()
CURRENCY_SHORT = BRAND.get("currencyShort", "Xu")
ISSUER_LABEL = BRAND.get("issuerLabel", "KHO BẠC DI SẢN").upper()
BRAND_BANNER = f"{BRAND.get('name', '').upper()} · {ISSUER_LABEL}"

CARDS = [
    {
        "value": 10,
        "word": "MƯỜI XU ĐÔNG SƠN",
        "motif": "Mặt trời 12 cánh",
        "bg": (236, 226, 200),
        "grain": (223, 211, 182),
        "border": (110, 118, 48),
        "accent": (76, 86, 30),
        "text": (54, 42, 22),
        "badge_bg": (250, 245, 232),
    },
    {
        "value": 20,
        "word": "HAI MƯƠI XU ĐÔNG SƠN",
        "motif": "Chim Lạc bay",
        "bg": (219, 235, 246),
        "grain": (203, 223, 236),
        "border": (35, 98, 174),
        "accent": (24, 74, 140),
        "text": (20, 42, 70),
        "badge_bg": (244, 249, 254),
    },
    {
        "value": 50,
        "word": "NĂM MƯƠI XU ĐÔNG SƠN",
        "motif": "Hoa sen đồng bằng",
        "bg": (245, 220, 226),
        "grain": (232, 202, 210),
        "border": (170, 40, 86),
        "accent": (134, 26, 64),
        "text": (72, 20, 38),
        "badge_bg": (253, 244, 247),
    },
    {
        "value": 100,
        "word": "MỘT TRĂM XU ĐÔNG SƠN",
        "motif": "Trống đồng Ngọc Lũ",
        "bg": (214, 238, 222),
        "grain": (197, 225, 206),
        "border": (22, 122, 68),
        "accent": (16, 94, 52),
        "text": (16, 52, 32),
        "badge_bg": (242, 252, 245),
    },
    {
        "value": 500,
        "word": "NĂM TRĂM XU ĐÔNG SƠN",
        "motif": "Địa đầu Lũng Cú",
        "bg": (250, 227, 198),
        "grain": (239, 209, 175),
        "border": (190, 62, 28),
        "accent": (166, 108, 16),
        "text": (110, 24, 20),
        "badge_bg": (255, 247, 232),
    },
]


def load_font(size, weight="Bold"):
    file_map = {
        "Regular": "BeVietnamPro-Regular.ttf",
        "Medium": "BeVietnamPro-Medium.ttf",
        "SemiBold": "BeVietnamPro-SemiBold.ttf",
        "Bold": "BeVietnamPro-Bold.ttf",
        "ExtraBold": "BeVietnamPro-ExtraBold.ttf",
    }
    font_path = FONT_DIR / file_map.get(weight, "BeVietnamPro-Bold.ttf")
    if not font_path.is_file():
        raise FileNotFoundError(f"Thiếu font OFL bắt buộc: {font_path}")
    return ImageFont.truetype(str(font_path), size)


def draw_dong_son_seal(draw, cx, cy, r, outline_col, accent_col, fill_col):
    """Vẽ ấn triện Xu Đông Sơn hình đồng xu hoa văn 8 tia mặt trời."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill_col, outline=outline_col, width=3)
    inner = max(6, int(r * 0.48))
    draw.rectangle([cx - inner // 2, cy - inner // 2, cx + inner // 2, cy + inner // 2], outline=accent_col, width=2)
    import math
    for i in range(8):
        ang = (i / 8.0) * math.pi * 2.0
        x1 = cx + math.cos(ang) * (inner * 0.65)
        y1 = cy + math.sin(ang) * (inner * 0.65)
        x2 = cx + math.cos(ang) * (r * 0.86)
        y2 = cy + math.sin(ang) * (r * 0.86)
        draw.line([(x1, y1), (x2, y2)], fill=accent_col, width=2)


def draw_card(spec):
    w, h = 768, 384
    img = Image.new("RGB", (w, h), spec["bg"])
    draw = ImageDraw.Draw(img)

    # Hoa văn sọc dệt gấm mảnh nằm ngang
    for y in range(6, h, 10):
        shade = spec["grain"] if (y // 10) % 2 == 0 else tuple(max(0, c - 5) for c in spec["bg"])
        draw.line([(10, y), (w - 10, y)], fill=shade, width=2)

    # Khung viền đồng họa tiết kỷ hà
    draw.rounded_rectangle([12, 12, w - 13, h - 13], radius=24, outline=spec["border"], width=9)
    draw.rounded_rectangle([26, 26, w - 27, h - 27], radius=16, outline=spec["accent"], width=3)

    cx, cy = w // 2, h // 2
    draw.ellipse([cx - 210, cy - 122, cx + 210, cy + 122], fill=spec["badge_bg"], outline=spec["accent"], width=5)
    draw.ellipse([cx - 196, cy - 108, cx + 196, cy + 108], outline=spec["border"], width=2)

    font_corner = load_font(31, "ExtraBold")
    font_big = load_font(90, "ExtraBold")
    font_unit = load_font(27, "Bold")
    font_sub = load_font(18, "Bold")
    font_brand = load_font(15, "SemiBold")

    corner_label = f"{spec['value']} {CURRENCY_SHORT}"
    for px, py, anchor in [(42, 38, "lt"), (w - 42, 38, "rt"), (42, h - 38, "lb"), (w - 42, h - 38, "rb")]:
        draw.text((px, py), corner_label, fill=spec["text"], font=font_corner, anchor=anchor)

    draw_dong_son_seal(draw, 92, cy, 38, spec["border"], spec["accent"], spec["badge_bg"])
    draw_dong_son_seal(draw, w - 92, cy, 38, spec["border"], spec["accent"], spec["badge_bg"])

    draw.text((cx, 44), BRAND_BANNER, fill=spec["border"], font=font_brand, anchor="mm")
    draw.text((cx, cy - 34), f"{spec['value']}", fill=spec["text"], font=font_big, anchor="mm")
    draw.text((cx, cy + 22), CURRENCY_NAME, fill=spec["accent"], font=font_unit, anchor="mm")
    draw.text((cx, cy + 56), spec["word"], fill=spec["border"], font=font_sub, anchor="mm")
    draw.text((cx, h - 42), f"HỌA TIẾT: {spec['motif'].upper()}", fill=spec["border"], font=font_brand, anchor="mm")

    out_path = OUT_DIR / f"money_{spec['value']}.webp"
    img.save(str(out_path), "WEBP", quality=90)
    return out_path


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for spec in CARDS:
        path = draw_card(spec)
        print(f"Generated {path.relative_to(REPO_ROOT)} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
