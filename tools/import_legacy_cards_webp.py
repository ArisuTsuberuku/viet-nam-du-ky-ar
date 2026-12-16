"""
Nén bộ 43 Thẻ Bưu Thiếp (cards/*.png) & 51 Ảnh Địa Danh (texture/*.png) từ thư mục Monopoly gốc (CHỈ ĐỌC)
thành tài nguyên WebP gọn nhẹ cho Web 3D + UI Thẻ Sở Hữu trong Monopoly Việt:
  - public/assets/cards/<nodeId>.webp   (max width 720px, quality=82, method=4)
  - public/assets/cards/airport_cover.webp (từ cards/35.png)
  - public/assets/tiles/<nodeId>.webp   (320x320 crop trung tâm sạch, quality=80)
  - public/assets/card_manifest.json    (ánh xạ 48 node -> { cardUrl, tileUrl })

Chạy: python tools/import_legacy_cards_webp.py
"""
import json
import os
import unicodedata
from pathlib import Path
from PIL import Image, ImageOps

REPO_ROOT = Path(__file__).resolve().parent.parent
LEGACY_DIR = REPO_ROOT.parent / "Monopoly"
LEGACY_CARDS_DIR = LEGACY_DIR / "cards"
LEGACY_TEXTURES_DIR = LEGACY_DIR / "texture"

OUT_ASSETS_DIR = REPO_ROOT / "public" / "assets"
OUT_CARDS_DIR = OUT_ASSETS_DIR / "cards"
OUT_TILES_DIR = OUT_ASSETS_DIR / "tiles"
OUT_MANIFEST = OUT_ASSETS_DIR / "card_manifest.json"


def norm_key(text: str) -> str:
    """Chuẩn hóa NFC, bỏ ký tự dấu câu thừa và thống nhất dấu thanh tiếng Việt."""
    s = unicodedata.normalize("NFC", text).strip().lower()
    for ch in (".", ",", "(", ")", "—", "-"):
        s = s.replace(ch, " ")
    # Thống nhất hòa/hoà, hóa/hoá theo từ điển chuẩn dễ đối chiếu
    s = (
        s.replace("hoà", "hòa")
        .replace("hoá", "hóa")
        .replace("thuỷ", "thủy")
        .replace("quí", "quý")
    )
    return " ".join(s.split())


# Danh sách đủ 48 node của đồ thị v3.1.0 (ROKR 48 ô: 4 Điểm Cực ở 4 Góc + Khởi Hành giữa Nam)
# Tuple: (nodeId, tên file thẻ gốc không đuôi .png hoặc None, tên file texture gốc không đuôi .png)
NODES_48_MAP = [
    # 0 — Giữa cạnh Nam
    ("go_khoi_hanh", None, "Khởi hành"),
    # 1..5 — Nửa trái cạnh Nam
    ("tp_hcm", "TP. Hồ Chí Minh", "TP Hồ Chí Minh"),
    ("dong_nai", "Đồng Nai", "Đồng Nai"),
    ("tay_ninh", "Tây Ninh", "Tây Ninh"),
    ("dong_thap", "Đồng Tháp", "Đồng Tháp"),
    ("vinh_long", "Vĩnh Long", "Vĩnh Long"),
    # 6 — Góc SW
    ("cuc_nam", "Điểm cực Nam", "Điểm cực Nam"),
    # 7..17 — Cạnh Tây
    ("ca_mau", "Cà Mau", "Cà Mau"),
    ("an_giang", "An Giang", "An Giang"),
    ("can_tho", "TP. Cần Thơ", "TP Cần Thơ"),
    ("sb_tan_son_nhat", "Sân bay Tân Sơn Nhất", "Sân bay Tân Sơn Nhất"),
    ("lam_dong", "Lâm Đồng", "Lâm Đồng"),
    ("khi_van_nam", None, "Khí Vận"),
    ("dak_lak", "Đắk Lắk", "Đắk Lắk"),
    ("gia_lai", "Gia Lai", "Gia Lai"),
    ("phu_tho", "Phú Thọ", "Phú Thọ"),
    ("son_la", "Sơn La", "Sơn La"),
    ("dien_bien", "Điện Biên", "Điện Biên"),
    # 18 — Góc NW
    ("cuc_tay", "Điểm cực Tây", "Điểm cực Tây"),
    # 19..29 — Cạnh Bắc
    ("lai_chau", "Lai Châu", "Lai Châu"),
    ("lao_cai", "Lào Cai", "Lào Cai"),
    ("co_hoi_bac", None, "Cơ Hội"),
    ("tuyen_quang", "Tuyên Quang", "Tuyên Quang"),
    ("cao_bang", "Cao Bằng", "Cao Bằng"),
    ("tram_le_hoi_trung_tam", None, "Quần đảo Hoàng Sa Trường Sa (Bãi đỗ xe)"),
    ("thai_nguyen", "Thái Nguyên", "Thái Nguyên"),
    ("lang_son", "Lạng Sơn", "Lạng Sơn"),
    ("sb_noi_bai", "Sân bay Nội Bài", "Sân bay Nội Bài"),
    ("bac_ninh", "Bắc Ninh", "Bắc Ninh"),
    ("ha_noi", "Hà Nội", "Hà Nội"),
    # 30 — Góc NE
    ("cuc_bac", "Điểm cực Bắc", "Điểm cực Bắc"),
    # 31..41 — Cạnh Đông
    ("quang_ninh", "Quảng Ninh", "Quảng Ninh"),
    ("hai_phong", "Hải Phòng", "Hải Phòng"),
    ("hung_yen", "Hưng Yên", "Hưng Yên"),
    ("ninh_binh", "Ninh Bình", "Ninh Bình"),
    ("thanh_hoa", "Thanh Hóa", "Thanh Hoá"),
    ("khi_van_trung", None, "Khí Vận"),
    ("nghe_an", "Nghệ An", "Nghệ An"),
    ("ha_tinh", "Hà Tĩnh", "Hà Tĩnh"),
    ("quang_tri", "Quảng Trị", "Quảng Trị"),
    ("hue", "Huế", "Huế"),
    ("sb_da_nang", "Sân bay Đà Nẵng", "Sân bay Đà Nẵng"),
    # 42 — Góc SE
    ("cuc_dong", "Điểm cực Đông", "Điểm cực Đông"),
    # 43..47 — Nửa phải cạnh Nam
    ("da_nang", "Đà Nẵng", "Đà Nẵng"),
    ("quang_ngai", "Quảng Ngãi", "Quảng Ngãi"),
    ("co_hoi_trung", None, "Cơ Hội"),
    ("khanh_hoa", "Khánh Hòa", "Khánh Hoà"),
    ("sb_cam_ranh", "35", "35"),
]


def index_png_dir(folder: Path) -> dict[str, Path]:
    idx: dict[str, Path] = {}
    if not folder.is_dir():
        raise FileNotFoundError(f"Không tìm thấy thư mục nguồn chỉ đọc: {folder}")
    for p in folder.glob("*.png"):
        idx[norm_key(p.stem)] = p
    return idx


def save_card_webp(src_path: Path, dst_path: Path, max_w: int = 720, quality: int = 82) -> None:
    with Image.open(src_path) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGB")
        w, h = im.size
        if w > max_w:
            nh = max(1, round(h * (max_w / w)))
            im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
        im.save(dst_path, "WEBP", quality=quality, method=4)


def save_tile_webp(src_path: Path, dst_path: Path, size: int = 320, quality: int = 80) -> None:
    with Image.open(src_path) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGB")
        # Crop trung tâm vuông gọn gàng (dịch tâm dọc lên nhẹ 44% để tránh mất phần bầu trời/đỉnh danh thắng)
        im_sq = ImageOps.fit(
            im,
            (size, size),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.44),
        )
        im_sq.save(dst_path, "WEBP", quality=quality, method=4)


def main():
    cards_idx = index_png_dir(LEGACY_CARDS_DIR)
    tex_idx = index_png_dir(LEGACY_TEXTURES_DIR)

    OUT_CARDS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_TILES_DIR.mkdir(parents=True, exist_ok=True)

    manifest = {}
    missing = []
    cards_written = 0
    tiles_written = 0

    for node_id, card_stem, tex_stem in NODES_48_MAP:
        tex_key = norm_key(tex_stem)
        tex_src = tex_idx.get(tex_key)
        if tex_src is None:
            missing.append(f"texture:{node_id}({tex_stem})")
            continue

        tile_out = OUT_TILES_DIR / f"{node_id}.webp"
        save_tile_webp(tex_src, tile_out, size=320, quality=80)
        tiles_written += 1

        card_url = None
        if card_stem is not None:
            card_key = norm_key(card_stem)
            card_src = cards_idx.get(card_key)
            if card_src is None:
                missing.append(f"card:{node_id}({card_stem})")
            else:
                card_out = OUT_CARDS_DIR / f"{node_id}.webp"
                save_card_webp(card_src, card_out, max_w=720, quality=82)
                card_url = f"/assets/cards/{node_id}.webp"
                cards_written += 1

        manifest[node_id] = {
            "cardUrl": card_url,
            "tileUrl": f"/assets/tiles/{node_id}.webp",
        }

    # Xuất thêm bìa hàng không chuẩn từ cards/35.png
    cover_src = cards_idx.get(norm_key("35"))
    if cover_src is not None:
        save_card_webp(cover_src, OUT_CARDS_DIR / "airport_cover.webp", max_w=720, quality=82)

    if missing:
        raise RuntimeError(f"Thiếu ảnh nguồn đối chiếu: {missing}")

    OUT_MANIFEST.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    total_bytes = sum(p.stat().st_size for p in OUT_ASSETS_DIR.rglob("*") if p.is_file())
    print(
        f"[import_legacy_cards_webp] Hoàn tất: {tiles_written}/48 tiles, {cards_written}/42 cards, "
        f"tổng dung lượng public/assets = {total_bytes / (1024 * 1024):.2f} MB"
    )


if __name__ == "__main__":
    main()
