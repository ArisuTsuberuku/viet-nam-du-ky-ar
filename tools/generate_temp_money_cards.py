#!/usr/bin/env python3
"""
Tạo 5 thẻ tiền gỗ tạm (.webp) cho khay tiền Playmat 3D (Đợt 1).
Thẻ sẽ được thay thế bằng bộ thẻ Canva chuẩn ở Đợt 2 khi thầy chốt thiết kế.
Chạy:
  python tools/generate_temp_money_cards.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(REPO_ROOT, "public", "assets", "money_temp")

CARDS = [
    {
        "value": 10,
        "label": "10k",
        "word": "MƯỜI NGHÌN",
        "bg": (235, 224, 198),
        "grain": (222, 209, 180),
        "border": (104, 118, 52),
        "accent": (72, 88, 34),
        "text": (52, 42, 26),
        "badge_bg": (248, 243, 230),
    },
    {
        "value": 20,
        "label": "20k",
        "word": "HAI MƯƠI NGHÌN",
        "bg": (218, 234, 245),
        "grain": (201, 221, 235),
        "border": (37, 99, 178),
        "accent": (29, 78, 148),
        "text": (22, 44, 72),
        "badge_bg": (244, 249, 253),
    },
    {
        "value": 50,
        "label": "50k",
        "word": "NĂM MƯƠI NGHÌN",
        "bg": (245, 219, 224),
        "grain": (232, 200, 207),
        "border": (176, 38, 88),
        "accent": (142, 24, 68),
        "text": (72, 20, 40),
        "badge_bg": (253, 243, 246),
    },
    {
        "value": 100,
        "label": "100k",
        "word": "MỘT TRĂM NGHÌN",
        "bg": (214, 238, 222),
        "grain": (196, 225, 206),
        "border": (22, 124, 68),
        "accent": (16, 98, 52),
        "text": (18, 54, 34),
        "badge_bg": (242, 252, 245),
    },
    {
        "value": 500,
        "label": "500k",
        "word": "NĂM TRĂM NGHÌN",
        "bg": (250, 226, 198),
        "grain": (238, 208, 174),
        "border": (196, 22, 42),
        "accent": (176, 114, 18),
        "text": (118, 16, 28),
        "badge_bg": (255, 246, 230),
    },
]


def load_font(size, bold=True):
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\tahomabd.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\tahoma.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def draw_card(spec):
    w, h = 512, 256
    img = Image.new("RGB", (w, h), spec["bg"])
    draw = ImageDraw.Draw(img)

    # Vân gỗ sồi mảnh nằm ngang
    for y in range(4, h, 8):
        shade = spec["grain"] if (y // 8) % 2 == 0 else tuple(max(0, c - 6) for c in spec["bg"])
        draw.line([(8, y), (w - 8, y)], fill=shade, width=2)

    # Viền gỗ khắc & đường đồng
    draw.rounded_rectangle([8, 8, w - 9, h - 9], radius=18, outline=spec["border"], width=7)
    draw.rounded_rectangle([18, 18, w - 19, h - 19], radius=12, outline=spec["accent"], width=2)

    # Huy chương oval trung tâm
    cx, cy = w // 2, h // 2
    draw.ellipse([cx - 134, cy - 82, cx + 134, cy + 82], fill=spec["badge_bg"], outline=spec["accent"], width=4)
    draw.ellipse([cx - 124, cy - 72, cx + 124, cy + 72], outline=spec["border"], width=2)

    # 4 góc họa tiết + số mệnh giá
    font_corner = load_font(28, bold=True)
    font_big = load_font(72, bold=True)
    font_sub = load_font(15, bold=True)
    font_brand = load_font(14, bold=False)

    label = spec["label"]
    for px, py, anchor in [(34, 28, "lt"), (w - 34, 28, "rt"), (34, h - 26, "lb"), (w - 34, h - 26, "rb")]:
        draw.text((px, py), label, fill=spec["text"], font=font_corner, anchor=anchor)

    # Ấn triện 2 bên (hình thoi & chữ K/VND bằng glyph ASCII an toàn)
    for sx in (68, w - 68):
        draw.ellipse([sx - 24, cy - 24, sx + 24, cy + 24], fill=spec["badge_bg"], outline=spec["border"], width=3)
        diamond = [(sx, cy - 13), (sx + 13, cy), (sx, cy + 13), (sx - 13, cy)]
        draw.polygon(diamond, outline=spec["accent"], fill=spec["bg"])
        draw.text((sx, cy), "V" if spec["value"] >= 100 else "K", fill=spec["border"], font=load_font(14, bold=True), anchor="mm")

    draw.text((cx, cy - 16), label, fill=spec["text"], font=font_big, anchor="mm")
    draw.text((cx, cy + 34), spec["word"] + " VNĐ", fill=spec["accent"], font=font_sub, anchor="mm")
    draw.text((cx, h - 30), "THẺ GỖ · MONOPOLY VIỆT", fill=spec["border"], font=font_brand, anchor="mm")

    out_path = os.path.join(OUT_DIR, f"money_{spec['value']}.webp")
    img.save(out_path, "WEBP", quality=90)
    return out_path


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for spec in CARDS:
        path = draw_card(spec)
        size = os.path.getsize(path)
        print(f"Generated {os.path.relpath(path, REPO_ROOT)} ({size} bytes)")


if __name__ == "__main__":
    main()
