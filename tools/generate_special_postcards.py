"""
Ghép 8 ảnh cảnh quan/di sản Việt Nam 16:9 chất lượng cao vào mẫu Bưu Thiếp Tem Thư Chuẩn Hóa
(đồng bộ 100% phong cách với bộ 43 bưu thiếp Canva DAHd9EkS1Ck như `ha_noi.webp`) cho toàn bộ
các ô đặc biệt trên bàn cờ 56 ô và cập nhật đủ 56/56 node trong `public/assets/card_manifest.json`.

Chạy:
  python tools/generate_special_postcards.py
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "public" / "assets"
CARDS_DIR = ASSETS_DIR / "cards"
MANIFEST_PATH = ASSETS_DIR / "card_manifest.json"
BOARD_GRAPH_PATH = REPO_ROOT / "data" / "board_graph.json"

SRC_ART_DIR = (
    Path.home()
    / ".gemini"
    / "antigravity"
    / "brain"
    / "b8888acc-546e-490f-9637-e1dd1980ba5a"
    / "scratch"
    / "special_art"
)

# Render siêu nét 2x (1920x1080) rồi thu mượt LANCZOS xuống 960x540 WebP
RENDER_W, RENDER_H = 1920, 1080
OUT_W, OUT_H = 960, 540


def load_font(size_px: int, serif: bool = True, bold: bool = False, italic: bool = False) -> ImageFont.FreeTypeFont:
    if serif:
        if bold and italic:
            cands = [r"C:\Windows\Fonts\timesbi.ttf", r"C:\Windows\Fonts\georgiab.ttf"]
        elif bold:
            cands = [r"C:\Windows\Fonts\timesbd.ttf", r"C:\Windows\Fonts\georgiab.ttf", r"C:\Windows\Fonts\segoeuib.ttf"]
        elif italic:
            cands = [r"C:\Windows\Fonts\timesi.ttf", r"C:\Windows\Fonts\georgiai.ttf", r"C:\Windows\Fonts\segoeuii.ttf"]
        else:
            cands = [r"C:\Windows\Fonts\times.ttf", r"C:\Windows\Fonts\georgia.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    else:
        if bold:
            cands = [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\tahomabd.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        elif italic:
            cands = [r"C:\Windows\Fonts\segoeuii.ttf", r"C:\Windows\Fonts\ariali.ttf"]
        else:
            cands = [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\tahoma.ttf"]
    for p in cands:
        if Path(p).is_file():
            return ImageFont.truetype(p, size_px)
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip() if cur else w
        box = draw.textbbox((0, 0), cand, font=font)
        if box[2] - box[0] <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def make_perforated_stamp_mask(x0: int, y0: int, x1: int, y1: int, hole_r: int = 13, step: int = 40) -> Image.Image:
    """Tạo mask khung tem thư viền răng cưa bán nguyệt đồng đều y hệt ha_noi.webp."""
    mask = Image.new("L", (RENDER_W, RENDER_H), 0)
    dm = ImageDraw.Draw(mask)
    dm.rectangle((x0, y0, x1, y1), fill=255)

    # Khoét các lỗ răng cưa tròn dọc 4 cạnh
    for x in range(x0 + step // 2, x1 - step // 4, step):
        dm.ellipse((x - hole_r, y0 - hole_r, x + hole_r, y0 + hole_r), fill=0)
        dm.ellipse((x - hole_r, y1 - hole_r, x + hole_r, y1 + hole_r), fill=0)
    for y in range(y0 + step // 2, y1 - step // 4, step):
        dm.ellipse((x0 - hole_r, y - hole_r, x0 + hole_r, y + hole_r), fill=0)
        dm.ellipse((x1 - hole_r, y - hole_r, x1 + hole_r, y + hole_r), fill=0)
    return mask


def draw_centered_multiline(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    lines: list[str],
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int, int],
    line_gap: int = 6,
):
    heights = []
    for ln in lines:
        b = draw.textbbox((0, 0), ln, font=font)
        heights.append(max(1, b[3] - b[1]))
    total_h = sum(heights) + line_gap * max(0, len(lines) - 1)
    y = cy - total_h * 0.5
    for idx, ln in enumerate(lines):
        draw.text((cx, y + heights[idx] * 0.5), ln, font=font, fill=fill, anchor="mm")
        y += heights[idx] + line_gap


def build_postcard(cfg: dict) -> Path:
    src_path = SRC_ART_DIR / cfg["bg_file"]
    if not src_path.is_file():
        raise FileNotFoundError(f"Thiếu ảnh nền di sản: {src_path}")

    with Image.open(src_path) as raw_im:
        bg_photo = ImageOps.fit(raw_im.convert("RGBA"), (RENDER_W, RENDER_H), Image.Resampling.LANCZOS)

    # Lớp phủ mờ ấm từ trái sang phải (trái 92% -> tan mượt ở 60% để nửa phải khoe trọn ảnh đẹp)
    xx = np.linspace(0.0, 1.0, RENDER_W, dtype=np.float32)
    t = np.clip((xx - 0.31) / (0.60 - 0.31), 0.0, 1.0)
    smooth_step = t * t * (3.0 - 2.0 * t)
    alpha_1d = np.clip((1.0 - smooth_step) * 0.91, 0.0, 1.0)
    alpha_2d = np.broadcast_to(alpha_1d[None, :], (RENDER_H, RENDER_W))

    fade_arr = np.zeros((RENDER_H, RENDER_W, 4), dtype=np.uint8)
    fade_arr[..., 0] = 250
    fade_arr[..., 1] = 247
    fade_arr[..., 2] = 240
    fade_arr[..., 3] = np.clip(alpha_2d * 255.0, 0, 255).astype(np.uint8)
    fade_layer = Image.fromarray(fade_arr, mode="RGBA")
    canvas = Image.alpha_composite(bg_photo, fade_layer)

    # Tiêu đề lớn phía trên tem (đồng bộ kiểu tiêu đề vàng-đỏ hoặc chủ đề nổi bật trên ha_noi.webp)
    title_layer = Image.new("RGBA", (RENDER_W, RENDER_H), (0, 0, 0, 0))
    dt = ImageDraw.Draw(title_layer)
    f_title = load_font(76, serif=False, bold=True)
    title_cx, title_cy = 500, 102
    dt.text((title_cx + 5, title_cy + 5), cfg["title"], font=f_title, fill=(*cfg["title_shadow"], 235), anchor="mm")
    dt.text((title_cx, title_cy), cfg["title"], font=f_title, fill=(*cfg["title_color"], 255), anchor="mm")
    canvas = Image.alpha_composite(canvas, title_layer)

    # Khung tem thư răng cưa bên trái
    sx0, sy0, sx1, sy1 = 56, 174, 944, 1014
    stamp_mask = make_perforated_stamp_mask(sx0, sy0, sx1, sy1, hole_r=14, step=42)

    shadow_img = Image.new("RGBA", (RENDER_W, RENDER_H), (0, 0, 0, 0))
    shadow_alpha = stamp_mask.point(lambda v: int(v * 0.16))
    shadow_fill = Image.new("RGBA", (RENDER_W, RENDER_H), (30, 22, 14, 255))
    shadow_fill.putalpha(shadow_alpha)
    shadow_img.alpha_composite(shadow_fill, (4, 8))
    shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(radius=14))
    canvas = Image.alpha_composite(canvas, shadow_img)

    # Giấy kem tinh tế của con tem + dải màu điểm nhấn nhẹ ở đầu bảng
    stamp_body = Image.new("RGBA", (RENDER_W, RENDER_H), (247, 242, 233, 255))
    stamp_draw = ImageDraw.Draw(stamp_body)
    bx0, by0, bx1, by1 = 104, 222, 896, 966
    hdr_h = 84
    stamp_draw.rectangle((bx0, by0, bx1, by0 + hdr_h), fill=(*cfg["header_tint"], 255))
    stamp_body.putalpha(stamp_mask)
    canvas = Image.alpha_composite(canvas, stamp_body)

    # Dấu bưu điện tròn rất mờ ở góc dưới phải con tem
    postmark = Image.new("RGBA", (RENDER_W, RENDER_H), (0, 0, 0, 0))
    dpm = ImageDraw.Draw(postmark)
    pm_x, pm_y = 835, 922
    for rr in (74, 54):
        dpm.ellipse((pm_x - rr, pm_y - rr, pm_x + rr, pm_y + rr), outline=(105, 92, 76, 36), width=3)
    for k in range(5):
        yy = pm_y - 24 + k * 12
        dpm.line([(pm_x - 16, yy), (pm_x - 135, yy)], fill=(105, 92, 76, 32), width=2)
    postmark.putalpha(Image.composite(postmark.getchannel("A"), Image.new("L", (RENDER_W, RENDER_H), 0), stamp_mask))
    canvas = Image.alpha_composite(canvas, postmark)

    # Vẽ bảng cấu trúc chuẩn đồng bộ ha_noi.webp
    dc = ImageDraw.Draw(canvas)
    border_col = (148, 134, 114, 220)
    dc.rectangle((bx0, by0, bx1, by1), outline=border_col, width=2)

    col_mid1 = 568  # Chia cột mô tả và cột mốc
    col_mid2 = 724  # Chia cột mốc và cột giá trị
    dc.line([(col_mid1, by0), (col_mid1, by1 - 92)], fill=border_col, width=2)
    dc.line([(col_mid2, by0), (col_mid2, by1 - 92)], fill=border_col, width=2)

    f_hdr_main = load_font(27, serif=True, bold=True)
    f_hdr_sub = load_font(25, serif=True, bold=True)
    f_cell_main = load_font(26, serif=True, bold=False)
    f_cell_bold = load_font(26, serif=True, bold=True)
    f_note = load_font(24, serif=True, italic=True)

    ink_dark = (36, 28, 20, 255)
    ink_accent = (*cfg["accent_ink"], 255)

    # Hàng 0: Header bảng
    y_cur = by0
    dc.line([(bx0, y_cur + hdr_h), (bx1, y_cur + hdr_h)], fill=border_col, width=2)
    dc.text(((bx0 + col_mid1) * 0.5, y_cur + hdr_h * 0.5), cfg["category"], font=f_hdr_main, fill=ink_dark, anchor="mm")
    dc.text(((col_mid1 + col_mid2) * 0.5, y_cur + hdr_h * 0.5), cfg["col2_hdr"], font=f_hdr_sub, fill=ink_dark, anchor="mm")
    dc.text(((col_mid2 + bx1) * 0.5, y_cur + hdr_h * 0.5), cfg["col3_hdr"], font=f_hdr_sub, fill=ink_dark, anchor="mm")
    y_cur += hdr_h

    # 3 hàng nội dung + 1 hàng chân bảng
    rows = cfg["rows"]
    footer_h = 92
    body_h = by1 - footer_h - y_cur
    row_h = body_h // len(rows)

    for idx, (col1_txt, col2_txt, col3_txt) in enumerate(rows):
        row_bot = y_cur + (row_h if idx < len(rows) - 1 else body_h - row_h * (len(rows) - 1))
        dc.line([(bx0, row_bot), (bx1, row_bot)], fill=border_col, width=2)
        cy_row = (y_cur + row_bot) * 0.5

        lines1 = wrap_text(dc, f"• {col1_txt}", f_cell_main, col_mid1 - bx0 - 38)
        line_gap = 6
        total_h = sum(
            (dc.textbbox((0, 0), ln, font=f_cell_main)[3] - dc.textbbox((0, 0), ln, font=f_cell_main)[1])
            for ln in lines1
        ) + line_gap * max(0, len(lines1) - 1)
        ty = cy_row - total_h * 0.5
        for li, ln in enumerate(lines1):
            bh = dc.textbbox((0, 0), ln, font=f_cell_main)[3] - dc.textbbox((0, 0), ln, font=f_cell_main)[1]
            dc.text((bx0 + (22 if li == 0 else 40), ty + bh * 0.5), ln, font=f_cell_main, fill=ink_dark, anchor="lm")
            ty += bh + line_gap

        lines2 = wrap_text(dc, col2_txt, f_cell_main, col_mid2 - col_mid1 - 20)
        draw_centered_multiline(dc, (col_mid1 + col_mid2) * 0.5, cy_row, lines2, f_cell_main, ink_dark)

        lines3 = wrap_text(dc, col3_txt, f_cell_bold, bx1 - col_mid2 - 20)
        draw_centered_multiline(dc, (col_mid2 + bx1) * 0.5, cy_row, lines3, f_cell_bold, ink_accent)

        y_cur = row_bot

    # Hàng chân bảng (footer)
    cy_foot = (y_cur + by1) * 0.5
    foot_mid = col_mid1
    dc.line([(foot_mid, y_cur), (foot_mid, by1)], fill=border_col, width=2)
    dc.text(((bx0 + foot_mid) * 0.5, cy_foot), cfg["footer_label"], font=f_hdr_sub, fill=ink_dark, anchor="mm")
    foot_val_lines = wrap_text(dc, cfg["footer_val"], f_note, bx1 - foot_mid - 26)
    draw_centered_multiline(dc, (foot_mid + bx1) * 0.5, cy_foot, foot_val_lines, f_note, ink_accent)

    # Thu mượt LANCZOS xuống 960x540 chuẩn thẻ Canva
    out_im = canvas.convert("RGB").resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)
    out_path = CARDS_DIR / cfg["filename"]
    out_im.save(out_path, "WEBP", quality=86, method=6)
    return out_path


SPECIAL_CARDS = [
    {
        "filename": "go_khoi_hanh.webp",
        "bg_file": "go_khoi_hanh_bg.jpg",
        "title": "KHỞI HÀNH",
        "title_color": (200, 16, 46),
        "title_shadow": (245, 184, 46),
        "header_tint": (241, 224, 210),
        "accent_ink": (180, 24, 42),
        "category": "Ô Khởi Hành · An Toàn",
        "col2_hdr": "Mốc",
        "col3_hdr": "Quyền lợi",
        "rows": [
            ("Lương vòng cờ mỗi khi đi qua hoặc dừng lại", "Mỗi vòng", "+200k"),
            ("Thưởng thêm theo số Điểm Cực đang giữ", "Tối đa 4", "+25k / Cực"),
            ("Mở quyền Đầu tư từ xa cho 1 tỉnh Đất nền (S0)", "Tại ô này", "Lên Bậc 1"),
        ],
        "footer_label": "Trạng thái an toàn",
        "footer_val": "Miễn mọi khoản phí dừng",
    },
    {
        "filename": "co_hoi.webp",
        "bg_file": "co_hoi_bg.jpg",
        "title": "THẺ CƠ HỘI",
        "title_color": (15, 118, 86),
        "title_shadow": (235, 198, 118),
        "header_tint": (222, 237, 228),
        "accent_ink": (13, 110, 82),
        "category": "Ô Cơ Hội · Rút Thẻ",
        "col2_hdr": "Nhóm",
        "col3_hdr": "Hiệu lực",
        "rows": [
            ("Xào bộ bài Cơ Hội và lật 1 lá ngẫu nhiên", "Mở rộng", "Rút 1 thẻ"),
            ("Cơ hội bay nhanh, nâng cấp sớm hoặc thưởng lớn", "Tức thì", "Kích hoạt"),
            ("Nhận thẻ Giữ Tay (tối đa 4 lá) dùng đầu lượt", "Đặc quyền", "Lưu tối đa 4"),
        ],
        "footer_label": "Khu vực đặt thẻ",
        "footer_val": "Ô An Toàn · Không mất phí",
    },
    {
        "filename": "khi_van.webp",
        "bg_file": "khi_van_bg.jpg",
        "title": "THẺ KHÍ VẬN",
        "title_color": (180, 56, 24),
        "title_shadow": (245, 195, 108),
        "header_tint": (242, 228, 212),
        "accent_ink": (166, 46, 20),
        "category": "Ô Khí Vận · Rút Thẻ",
        "col2_hdr": "Nhóm",
        "col3_hdr": "Hiệu lực",
        "rows": [
            ("Xào bộ bài Khí Vận và mở ngay 1 lá sự kiện", "Ngẫu nhiên", "Rút 1 thẻ"),
            ("Thu lộc từ người chơi khác hoặc đóng Quỹ Lễ Hội", "Ngân quỹ", "Cộng / Trừ"),
            ("Có xác suất nhận Lệnh Đặc Xá miễn phí ra tù", "Giữ tay", "Thoát Côn Đảo"),
        ],
        "footer_label": "Khu vực đặt thẻ",
        "footer_val": "Ô An Toàn · Không mất phí",
    },
    {
        "filename": "thue_thu_nhap.webp",
        "bg_file": "thue_thu_nhap_bg.jpg",
        "title": "THUẾ THU NHẬP",
        "title_color": (168, 86, 12),
        "title_shadow": (245, 198, 120),
        "header_tint": (244, 232, 210),
        "accent_ink": (180, 83, 9),
        "category": "Ô Chức Năng · Thuế",
        "col2_hdr": "Mức đóng",
        "col3_hdr": "Đích đến",
        "rows": [
            ("Đóng thuế phát triển hạ tầng giao thông quốc gia", "Cố định", "-100k"),
            ("Tiền thuế được chuyển thẳng vào Quỹ Lễ Hội", "Tích lũy", "+100k Quỹ"),
            ("Luật xác nhận thanh toán giúp quản trị vốn trước khi trừ", "Phiếu thu", "Xác nhận"),
        ],
        "footer_label": "Thẻ miễn trừ hợp lệ",
        "footer_val": "Dùng được thẻ Miễn Thuế",
    },
    {
        "filename": "thue_di_san.webp",
        "bg_file": "thue_di_san_bg.jpg",
        "title": "THUẾ DI SẢN",
        "title_color": (166, 26, 78),
        "title_shadow": (244, 180, 140),
        "header_tint": (244, 224, 228),
        "accent_ink": (157, 23, 77),
        "category": "Ô Chức Năng · Di Sản",
        "col2_hdr": "Mức đóng",
        "col3_hdr": "Đích đến",
        "rows": [
            ("Đóng góp quỹ trùng tu và bảo tồn di sản Việt Nam", "Cố định", "-150k"),
            ("Toàn bộ khoản phí dồn vào Quỹ Trạm Dừng Nghỉ", "Tích lũy", "+150k Quỹ"),
            ("Có thể thế chấp hoặc bán bớt công trình khi thiếu vốn", "Xử lý nợ", "Linh hoạt"),
        ],
        "footer_label": "Thẻ miễn trừ hợp lệ",
        "footer_val": "Dùng được thẻ Miễn Thuế",
    },
    {
        "filename": "nha_tu_con_dao.webp",
        "bg_file": "nha_tu_con_dao_bg.jpg",
        "title": "NHÀ TÙ CÔN ĐẢO",
        "title_color": (58, 72, 92),
        "title_shadow": (228, 168, 96),
        "header_tint": (230, 232, 236),
        "accent_ink": (180, 83, 9),
        "category": "Ô Góc · Di Tích Lịch Sử",
        "col2_hdr": "Trạng thái",
        "col3_hdr": "Quy tắc",
        "rows": [
            ("Đi qua hoặc dừng lượt thường ở làn Thăm Di Tích", "Tự do", "An toàn 0k"),
            ("Nếu bị giam (tối đa 3 lượt): đóng bảo lãnh để ra ngay", "Bảo lãnh", "50k / Đặc xá"),
            ("Quay Vòng Quay Di Sản trúng ô 12 điểm để vượt ngục", "Vượt ngục", "Ô 12 điểm"),
        ],
        "footer_label": "Quá 3 lượt trong khu giam",
        "footer_val": "Đóng 50k bắt buộc & đi tiếp",
    },
    {
        "filename": "vao_tu.webp",
        "bg_file": "vao_tu_bg.jpg",
        "title": "VÀO TÙ CÔN ĐẢO",
        "title_color": (166, 22, 34),
        "title_shadow": (232, 164, 110),
        "header_tint": (242, 222, 222),
        "accent_ink": (185, 28, 28),
        "category": "Ô Góc · Lệnh Áp Giải",
        "col2_hdr": "Điều kiện",
        "col3_hdr": "Tác động",
        "rows": [
            ("Áp giải thẳng từ góc này vào Khu Giam Nhà Tù Côn Đảo", "Tức thì", "Vào khu giam"),
            ("Bỏ qua lộ trình thông thường, không nhận lương vòng cờ", "Qua START", "0k lương"),
            ("Lượt sau chọn quay ô 12 điểm, đóng 50k hoặc Lệnh Đặc Xá", "Thoát giam", "Tối đa 3 lượt"),
        ],
        "footer_label": "Lưu ý chiến thuật",
        "footer_val": "Đất đã mua vẫn thu phí thuê",
    },
    {
        "filename": "tram_dung_nghi_cao_toc.webp",
        "bg_file": "tram_dung_nghi_cao_toc_bg.jpg",
        "title": "TRẠM DỪNG NGHỈ",
        "title_color": (15, 114, 108),
        "title_shadow": (242, 198, 112),
        "header_tint": (222, 238, 234),
        "accent_ink": (15, 118, 110),
        "category": "Ô Góc · Quỹ Lễ Hội",
        "col2_hdr": "Trạng thái",
        "col3_hdr": "Phần thưởng",
        "rows": [
            ("Điểm dừng chân cao tốc an toàn, miễn mọi chi phí", "An toàn", "Không mất tiền"),
            ("Nhận trọn vẹn Quỹ Lễ Hội tích lũy từ thuế và sự kiện", "Dừng tại ô", "+100% Quỹ"),
            ("Quỹ Lễ Hội khởi điểm ban đầu và tự nạp lại sau khi rút", "Mặc định", "Tích lũy 100k+"),
        ],
        "footer_label": "Tài sản trên sa bàn",
        "footer_val": "Nghỉ dưỡng an toàn & nhận Quỹ",
    },
]

SPECIAL_NODE_CARD_MAP = {
    "go_khoi_hanh": "/assets/cards/go_khoi_hanh.webp",
    "co_hoi_nam": "/assets/cards/co_hoi.webp",
    "co_hoi_tay": "/assets/cards/co_hoi.webp",
    "co_hoi_bac": "/assets/cards/co_hoi.webp",
    "co_hoi_dong": "/assets/cards/co_hoi.webp",
    "khi_van_nam": "/assets/cards/khi_van.webp",
    "khi_van_tay": "/assets/cards/khi_van.webp",
    "khi_van_bac": "/assets/cards/khi_van.webp",
    "khi_van_dong": "/assets/cards/khi_van.webp",
    "thue_thu_nhap": "/assets/cards/thue_thu_nhap.webp",
    "thue_di_san": "/assets/cards/thue_di_san.webp",
    "nha_tu_con_dao": "/assets/cards/nha_tu_con_dao.webp",
    "vao_tu": "/assets/cards/vao_tu.webp",
    "tram_dung_nghi_cao_toc": "/assets/cards/tram_dung_nghi_cao_toc.webp",
}

SPECIAL_NODE_TILE_FALLBACK = {
    "go_khoi_hanh": "/assets/cards/go_khoi_hanh.webp",
    "co_hoi_nam": "/assets/tiles/co_hoi_trung.webp",
    "co_hoi_tay": "/assets/tiles/co_hoi_bac.webp",
    "co_hoi_bac": "/assets/tiles/co_hoi_bac.webp",
    "co_hoi_dong": "/assets/tiles/co_hoi_trung.webp",
    "khi_van_nam": "/assets/tiles/khi_van_nam.webp",
    "khi_van_tay": "/assets/tiles/khi_van_trung.webp",
    "khi_van_bac": "/assets/tiles/khi_van_nam.webp",
    "khi_van_dong": "/assets/tiles/khi_van_trung.webp",
    "thue_thu_nhap": "/assets/cards/thue_thu_nhap.webp",
    "thue_di_san": "/assets/cards/thue_di_san.webp",
    "nha_tu_con_dao": "/assets/cards/nha_tu_con_dao.webp",
    "vao_tu": "/assets/cards/vao_tu.webp",
    "tram_dung_nghi_cao_toc": "/assets/cards/tram_dung_nghi_cao_toc.webp",
}


def main():
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    total_kb = 0.0
    for cfg in SPECIAL_CARDS:
        out = build_postcard(cfg)
        kb = out.stat().st_size / 1024.0
        total_kb += kb
        print(f"  + {out.name}: {kb:.1f} KB")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    for node_id, card_url in SPECIAL_NODE_CARD_MAP.items():
        entry = manifest.get(node_id, {})
        entry["cardUrl"] = card_url
        entry["tileUrl"] = SPECIAL_NODE_TILE_FALLBACK.get(node_id, card_url)
        manifest[node_id] = entry

    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    bg = json.loads(BOARD_GRAPH_PATH.read_text(encoding="utf-8"))
    missing = []
    for n in bg["nodes"]:
        nid = n["id"]
        entry = manifest.get(nid)
        if not entry or not entry.get("cardUrl"):
            missing.append((nid, "no cardUrl"))
            continue
        f_rel = entry["cardUrl"].lstrip("/")
        if not (REPO_ROOT / "public" / f_rel).is_file():
            missing.append((nid, f"missing file {f_rel}"))

    if missing:
        raise RuntimeError(f"Thiếu bưu thiếp cho các node: {missing}")

    print(f"[generate_special_postcards] Hoàn tất 8 bưu thiếp tem thư chuẩn hóa ({total_kb:.1f} KB). Đủ {len(bg['nodes'])}/{len(bg['nodes'])} node!")


if __name__ == "__main__":
    main()
