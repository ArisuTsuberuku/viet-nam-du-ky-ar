"""
Nén và ánh xạ trọn bộ thẻ & tiền Canva DAHd9EkS1Ck (56 trang) đã xuất PNG
vào tài nguyên WebP cho Monopoly Việt 3D:
  - public/assets/cards/<nodeId>.webp         (max width 960px, quality=84) cho 42 ô sở hữu + airport_cover.webp
  - public/assets/money/money_<denom>.webp    (max width 768px, quality=86) cho 10k, 20k, 50k, 100k, 500k
  - public/assets/money_temp/money_<denom>.webp (đồng bộ ghi đè bản tương thích)
  - public/assets/card_manifest.json          (cập nhật đầy đủ cardUrl, giữ nguyên tileUrl danh thắng)

Chạy:
  python tools/import_canva_cards_webp.py --src "<thư-mục-chứa-page_001.png..>"
"""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageOps

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_ASSETS_DIR = REPO_ROOT / "public" / "assets"
OUT_CARDS_DIR = OUT_ASSETS_DIR / "cards"
OUT_MONEY_DIR = OUT_ASSETS_DIR / "money"
OUT_MONEY_TEMP_DIR = OUT_ASSETS_DIR / "money_temp"
OUT_MANIFEST = OUT_ASSETS_DIR / "card_manifest.json"

DEFAULT_SRC_DIR = (
    Path.home()
    / ".gemini"
    / "antigravity"
    / "brain"
    / "b8888acc-546e-490f-9637-e1dd1980ba5a"
    / "scratch"
    / "canva_export"
)

CARD_PAGE_MAP = {
    # 34 tỉnh (P1..P34)
    1: "tuyen_quang",
    2: "lao_cai",
    3: "thai_nguyen",
    4: "phu_tho",
    5: "cao_bang",
    6: "lai_chau",
    7: "dien_bien",
    8: "lang_son",
    9: "son_la",
    10: "quang_ninh",
    11: "ha_noi",
    12: "bac_ninh",
    13: "ninh_binh",
    14: "hai_phong",
    15: "hung_yen",
    16: "nghe_an",
    17: "quang_tri",
    18: "thanh_hoa",
    19: "ha_tinh",
    20: "hue",
    21: "quang_ngai",
    22: "da_nang",
    23: "khanh_hoa",
    24: "lam_dong",
    25: "gia_lai",
    26: "dak_lak",
    27: "dong_nai",
    28: "tay_ninh",
    29: "tp_hcm",
    30: "an_giang",
    31: "ca_mau",
    32: "can_tho",
    33: "vinh_long",
    34: "dong_thap",
    # Bìa hàng không (P35)
    35: "airport_cover",
    # 4 Sân bay (P36..P39)
    36: "sb_tan_son_nhat",
    37: "sb_noi_bai",
    38: "sb_da_nang",
    39: "sb_cam_ranh",
    # 4 Điểm Cực (P40..P43)
    40: "cuc_bac",
    41: "cuc_nam",
    42: "cuc_tay",
    43: "cuc_dong",
}

MONEY_PAGE_MAP = {
    52: "money_10",
    53: "money_20",
    54: "money_50",
    55: "money_100",
    56: "money_500",
}


def find_page_png(src_dir: Path, page_num: int) -> Path:
    candidates = [
        src_dir / f"page_{page_num:03d}.png",
        src_dir / f"{page_num:04d}.png",
        src_dir / f"{page_num}.png",
    ]
    for p in candidates:
        if p.is_file():
            return p
    glob_matches = sorted(src_dir.glob(f"*{page_num:04d}*.png"))
    if glob_matches:
        return glob_matches[0]
    raise FileNotFoundError(f"Không tìm thấy PNG trang {page_num} trong {src_dir}")


def save_webp(src_path: Path, dst_path: Path, max_w: int, quality: int) -> int:
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src_path) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGB")
        w, h = im.size
        if w > max_w:
            nh = max(1, round(h * (max_w / w)))
            im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
        im.save(dst_path, "WEBP", quality=quality, method=4)
    return dst_path.stat().st_size


def main():
    parser = argparse.ArgumentParser(description="Import bộ thẻ & tiền Canva sang WebP")
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC_DIR, help="Thư mục chứa ảnh PNG xuất từ Canva")
    args = parser.parse_args()

    src_dir = args.src.resolve()
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Thư mục nguồn không tồn tại: {src_dir}")

    OUT_CARDS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MONEY_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MONEY_TEMP_DIR.mkdir(parents=True, exist_ok=True)

    manifest = {}
    if OUT_MANIFEST.is_file():
        manifest = json.loads(OUT_MANIFEST.read_text(encoding="utf-8"))

    card_bytes = 0
    for page_num, node_id in CARD_PAGE_MAP.items():
        png_path = find_page_png(src_dir, page_num)
        out_path = OUT_CARDS_DIR / f"{node_id}.webp"
        card_bytes += save_webp(png_path, out_path, max_w=960, quality=84)
        if node_id != "airport_cover":
            entry = manifest.get(node_id, {})
            entry["cardUrl"] = f"/assets/cards/{node_id}.webp"
            if "tileUrl" not in entry:
                entry["tileUrl"] = f"/assets/tiles/{node_id}.webp"
            manifest[node_id] = entry

    money_bytes = 0
    for page_num, name in MONEY_PAGE_MAP.items():
        png_path = find_page_png(src_dir, page_num)
        out_main = OUT_MONEY_DIR / f"{name}.webp"
        out_compat = OUT_MONEY_TEMP_DIR / f"{name}.webp"
        money_bytes += save_webp(png_path, out_main, max_w=768, quality=86)
        save_webp(png_path, out_compat, max_w=768, quality=86)

    OUT_MANIFEST.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        f"[import_canva_cards_webp] Đã xuất {len(CARD_PAGE_MAP)} thẻ ({card_bytes/1024:.1f} KB) "
        f"& {len(MONEY_PAGE_MAP)} tờ tiền ({money_bytes/1024:.1f} KB) từ {src_dir}"
    )


if __name__ == "__main__":
    main()
