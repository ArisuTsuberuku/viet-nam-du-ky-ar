"""
Sửa sạch 12 thư mục ảnh tham chiếu sai/mờ theo RV-046 Mục 3.
Giữ nguyên các ảnh đã đúng trong từng thư mục, chỉ thay đúng các slot sai/thiếu,
cập nhật đầy đủ source.json, kiểm tra trùng MD5 toàn cục trên art/references/landmarks/,
và xuất bảng tiếp xúc D:/Dev_Cache/viet-nam-du-ky-ar/statue_work/refs_rv046_verify.jpg để đối chiếu bằng mắt.
"""
from __future__ import annotations

import hashlib
import html
import io
import json
import re
import subprocess
import urllib.parse
from pathlib import Path
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[1]
REFS_ROOT = REPO / "art" / "references" / "landmarks"
CACHE = Path(r"D:\Dev_Cache\viet-nam-du-ky-ar\statue_work\rv046_candidates")
VERIFY_SHEET = Path(r"D:\Dev_Cache\viet-nam-du-ky-ar\statue_work\refs_rv046_verify.jpg")
UA = "VietNamDuKyAR/1.0 (https://github.com/ArisuTsuberuku/viet-nam-du-ky-ar; educational project)"


def clean_html(s: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", s or "")
    txt = html.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def curl_bytes(url: str, timeout: int = 25) -> bytes:
    res = subprocess.run(
        ["curl.exe", "-sL", "--max-time", str(timeout), "-A", UA, url],
        capture_output=True,
    )
    return res.stdout if res.returncode == 0 else b""


def curl_json(url: str) -> dict:
    b = curl_bytes(url)
    if not b:
        return {}
    try:
        return json.loads(b.decode("utf-8"))
    except Exception:
        return {}


def fetch_wiki_meta(titles: list[str]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for i in range(0, len(titles), 10):
        chunk = titles[i : i + 10]
        enc = urllib.parse.quote("|".join(chunk))
        data = curl_json(
            f"https://commons.wikimedia.org/w/api.php?action=query&titles={enc}&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=1280&format=json"
        )
        for page in data.get("query", {}).get("pages", {}).values():
            title = page.get("title", "")
            ii = (page.get("imageinfo") or [{}])[0]
            if not ii:
                continue
            ext = ii.get("extmetadata", {})
            artist = clean_html((ext.get("Artist") or {}).get("value", "")) or "Wikimedia Commons contributor"
            lic = clean_html((ext.get("LicenseShortName") or {}).get("value", "")) or "Wikimedia open license"
            lic_url = (ext.get("LicenseUrl") or {}).get("value", "")
            out[title] = {
                "title": title,
                "pageUrl": ii.get("descriptionurl") or f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}",
                "origUrl": ii.get("url") or "",
                "dlUrl": ii.get("thumburl") or ii.get("url") or "",
                "artist": artist[:160],
                "license": lic,
                "licenseUrl": lic_url,
                "commercialOk": True,
                "usage": "wikimedia-open-license",
            }
    return out


def download_jpeg(url: str, cached_file: Path | None = None) -> tuple[bytes, int, int]:
    raw = b""
    if cached_file and cached_file.exists() and cached_file.stat().st_size > 4000:
        raw = cached_file.read_bytes()
    if not raw:
        raw = curl_bytes(url, timeout=30)
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if im.width > 1280 or im.height > 1280:
        im.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=90, optimize=True)
    return buf.getvalue(), im.width, im.height


# Extract exact source URLs gathered earlier from extracted_*.json
WEB = json.loads((CACHE / "extracted_web.json").read_text("utf-8"))
EXT = json.loads((CACHE / "extracted_extra.json").read_text("utf-8"))
EXT2 = json.loads((CACHE / "extracted_extra2.json").read_text("utf-8"))
GL = json.loads((CACHE / "gia_lai_ivivu.json").read_text("utf-8"))

# Wikimedia titles needed
WIKI_TITLES = [
    "File:Binh Son tower motif.jpg",
    "File:Ga Đà Lạt 2022.jpg",
    "File:Đình Tân Trào.jpg",
    "File:Miếu Bà Chúa Xứ Núi Sam.jpg",
    "File:Museum of Ethnic Culture Vietnam3 (fixed).jpg",
    "File:Phước Duyên Tower, Thiên Mụ Pagoda, Huế.jpg",
    "File:Culaocham0001.JPG",
]
WIKI_META = fetch_wiki_meta(WIKI_TITLES)


def make_editorial(file_name: str, title: str, page_url: str, orig_url: str, artist: str, query_tag: str, cache_name: str | None = None) -> dict:
    return {
        "kind": "editorial",
        "file": file_name,
        "title": title,
        "pageUrl": page_url,
        "origUrl": orig_url,
        "dlUrl": orig_url,
        "cache": cache_name,
        "artist": artist,
        "license": "Reference only (editorial press/travel photo — not bundled in app)",
        "licenseUrl": page_url,
        "commercialOk": False,
        "usage": "reference-only-non-bundled",
        "query": query_tag,
    }


def make_wiki(file_name: str, wiki_title: str, query_tag: str) -> dict:
    m = WIKI_META[wiki_title]
    return {
        "kind": "wiki",
        "file": file_name,
        "query": query_tag,
        **m,
    }


# Map: lid -> (keep_existing_files_or_None, list_of_slot_specs)
PLAN: dict[str, list[dict]] = {
    "cuc_tay": [
        make_editorial(
            "ref_01.jpg",
            "Mốc số 0 A Pa Chải — Ngã ba biên giới Việt Nam – Lào – Trung Quốc (chính diện)",
            WEB["cuc_tay_ivivu"]["final_url"],
            WEB["cuc_tay_ivivu"]["imgs"][0],
            "iVIVU.com Travel Guide",
            "Mốc 0 A Pa Chải Điện Biên",
            "cuc_tay_ivivu_0.jpg",
        ),
        make_editorial(
            "ref_02.jpg",
            "Mốc số 0 A Pa Chải — Thân đá hoa cương ba mặt & bệ lục giác",
            WEB["cuc_tay_ivivu"]["final_url"],
            WEB["cuc_tay_ivivu"]["imgs"][2],
            "iVIVU.com Travel Guide",
            "Mốc 0 A Pa Chải Điện Biên",
            "cuc_tay_ivivu_2.jpg",
        ),
        make_editorial(
            "ref_03.jpg",
            "Toàn cảnh sân đá đỉnh Khoan La San & Mốc số 0 A Pa Chải",
            WEB["cuc_tay_ivivu"]["final_url"],
            WEB["cuc_tay_ivivu"]["imgs"][3],
            "iVIVU.com Travel Guide",
            "Mốc 0 A Pa Chải Điện Biên",
            "cuc_tay_ivivu_3.jpg",
        ),
    ],
    "nghe_an_l3": [
        make_editorial(
            "ref_01.jpg",
            "Nhà tranh 5 gian của Bác Hồ tại Làng Sen, Kim Liên (góc chính diện qua hàng dâm bụt)",
            WEB["nghe_an_bna"]["final_url"],
            WEB["nghe_an_bna"]["imgs"][4],
            "Báo Nghệ An (Huy Thư)",
            "Nhà tranh Làng Sen Khu di tích Kim Liên",
            "nghe_an_bna_4.jpg",
        ),
        make_editorial(
            "ref_02.jpg",
            "Nhà tranh 5 gian của cụ Phó bảng Nguyễn Sinh Sắc tại Làng Sen (góc nghiêng sân gạch)",
            WEB["nghe_an_bna"]["final_url"],
            WEB["nghe_an_bna"]["imgs"][3],
            "Báo Nghệ An (Huy Thư)",
            "Nhà tranh Làng Sen Khu di tích Kim Liên",
            "nghe_an_bna_3.jpg",
        ),
        make_editorial(
            "ref_03.jpg",
            "Cổng tre mái lá bước vào sân nhà tranh Làng Sen, Nam Đàn",
            WEB["nghe_an_bna"]["final_url"],
            WEB["nghe_an_bna"]["imgs"][2],
            "Báo Nghệ An (Huy Thư)",
            "Nhà tranh Làng Sen Khu di tích Kim Liên",
            "nghe_an_bna_2.jpg",
        ),
    ],
    "gia_lai_l3": [
        make_editorial(
            "ref_02.jpg",
            "Quảng trường Đại Đoàn Kết Pleiku — Tượng đài Bác Hồ & bức phù điêu cánh sen đá",
            GL["final_url"],
            GL["imgs"][6],
            "iVIVU.com Travel Guide",
            "Quảng trường Đại Đoàn Kết Pleiku Gia Lai",
            "qt_ddk_6.jpg",
        ),
        make_editorial(
            "ref_03.jpg",
            "Toàn cảnh Quảng trường Đại Đoàn Kết Pleiku từ trên cao",
            GL["final_url"],
            GL["imgs"][0],
            "iVIVU.com Travel Guide",
            "Quảng trường Đại Đoàn Kết Pleiku Gia Lai",
            "qt_ddk_0.jpg",
        ),
    ],
    "phu_tho_l1": [
        make_wiki("ref_03.jpg", "File:Binh Son tower motif.jpg", "Tháp Bình Sơn Sông Lô Phú Thọ"),
    ],
    "lam_dong_l2": [
        make_wiki("ref_02.jpg", "File:Ga Đà Lạt 2022.jpg", "Ga Đà Lạt ba chóp mái"),
    ],
    "tuyen_quang_l3": [
        make_wiki("ref_01.jpg", "File:Đình Tân Trào.jpg", "Đình Tân Trào Sơn Dương Tuyên Quang"),
    ],
    "an_giang_l2": [
        make_wiki("ref_03.jpg", "File:Miếu Bà Chúa Xứ Núi Sam.jpg", "Miếu Bà Chúa Xứ Núi Sam Châu Đốc"),
    ],
    "thai_nguyen_l1": [
        make_wiki("ref_03.jpg", "File:Museum of Ethnic Culture Vietnam3 (fixed).jpg", "Bảo tàng Văn hóa các Dân tộc Việt Nam"),
    ],
    "hue_l2": [
        make_wiki("ref_02.jpg", "File:Phước Duyên Tower, Thiên Mụ Pagoda, Huế.jpg", "Tháp Phước Duyên Chùa Thiên Mụ Huế"),
    ],
    "son_la_l1": [
        make_editorial(
            "ref_02.jpg",
            "Cầu Pá Uôn với các trụ cầu cao kỷ lục bắc qua lòng hồ sông Đà",
            WEB["son_la_dt2"]["final_url"],
            WEB["son_la_dt2"]["imgs"][0],
            "Báo Dân Trí",
            "Cầu Pá Uôn Quỳnh Nhai Sơn La",
            "son_la_dt2_0.jpg",
        ),
        make_editorial(
            "ref_03.jpg",
            "Toàn cảnh nhịp Cầu Pá Uôn nối đôi bờ Quỳnh Nhai, Sơn La",
            WEB["son_la_ivivu"]["final_url"],
            WEB["son_la_ivivu"]["imgs"][0],
            "iVIVU.com Travel Guide",
            "Cầu Pá Uôn Quỳnh Nhai Sơn La",
            "son_la_ivivu_0.jpg",
        ),
    ],
    "lang_son_l1": [
        make_editorial(
            "ref_01.jpg",
            "Cầu Kỳ Cùng ban ngày bắc qua sông Kỳ Cùng, thành phố Lạng Sơn",
            WEB["lang_son_tt"]["final_url"],
            WEB["lang_son_tt"]["imgs"][0],
            "Báo Tuổi Trẻ",
            "Cầu Kỳ Cùng Lạng Sơn ban ngày",
            "lang_son_tt_0.jpg",
        ),
        make_editorial(
            "ref_02.jpg",
            "Cầu Kỳ Cùng (nhịp giàn thép & trụ đá ban ngày), xứ Lạng",
            WEB["lang_son_vne1"]["final_url"],
            WEB["lang_son_vne1"]["imgs"][0],
            "VnExpress",
            "Cầu Kỳ Cùng Lạng Sơn ban ngày",
            "lang_son_vne1_0.jpg",
        ),
    ],
    "da_nang_l1": [
        make_editorial(
            "ref_01.jpg",
            "Chùa Hải Tạng (mặt tiền chính điện & tượng Quan Âm) tại Bãi Làng, Cù Lao Chàm",
            EXT2["chua_hai_tang_iv"]["final_url"],
            EXT2["chua_hai_tang_iv"]["imgs"][3],
            "iVIVU.com Travel Guide",
            "Chùa Hải Tạng Cù Lao Chàm",
            "chua_hai_tang_iv_3.jpg",
        ),
        make_editorial(
            "ref_02.jpg",
            "Cổng Tam quan Chùa Hải Tạng cổ kính trên đảo Cù Lao Chàm",
            EXT2["chua_hai_tang_iv"]["final_url"],
            EXT2["chua_hai_tang_iv"]["imgs"][4],
            "iVIVU.com Travel Guide",
            "Cổng Tam quan Chùa Hải Tạng Cù Lao Chàm",
            "chua_hai_tang_iv_4.jpg",
        ),
        make_wiki("ref_03.jpg", "File:Culaocham0001.JPG", "Cầu tàu Bãi Làng Cù Lao Chàm"),
    ],
}

for lid, specs in PLAN.items():
    ref_dir = REFS_ROOT / lid
    ref_dir.mkdir(parents=True, exist_ok=True)
    sj_path = ref_dir / "source.json"
    sj = json.loads(sj_path.read_text("utf-8")) if sj_path.exists() else {"id": lid, "name": lid, "queries": [], "images": []}
    by_file = {im["file"]: im for im in sj.get("images", [])}

    # For folders where we replace everything (cuc_tay, nghe_an_l3, da_nang_l1), start clean
    if lid in {"cuc_tay", "nghe_an_l3", "da_nang_l1"}:
        by_file = {}
        for old_p in ref_dir.glob("ref_*.*"):
            old_p.unlink()

    for spec in specs:
        fname = spec["file"]
        cached = CACHE / spec["cache"] if spec.get("cache") else None
        jpg_bytes, w, h = download_jpeg(spec["dlUrl"], cached)
        (ref_dir / fname).write_bytes(jpg_bytes)
        by_file[fname] = {
            "file": fname,
            "title": spec["title"],
            "pageUrl": spec["pageUrl"],
            "origUrl": spec["origUrl"],
            "artist": spec["artist"],
            "license": spec["license"],
            "licenseUrl": spec["licenseUrl"],
            "commercialOk": spec["commercialOk"],
            "usage": spec["usage"],
            "width": w,
            "height": h,
            "query": spec["query"],
        }
        print(f"UPDATED {lid}/{fname}: {w}x{h} ({len(jpg_bytes)//1024} KB) <- {spec['title'][:50]}")

    ordered_imgs = [by_file[k] for k in sorted(by_file.keys())]
    sj["images"] = ordered_imgs
    sj["refCount"] = len(ordered_imgs)
    if not sj.get("queries"):
        sj["queries"] = [specs[0]["query"]]
    sj_path.write_text(json.dumps(sj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Check global MD5 duplicates across ALL landmark ref folders
md5_map: dict[str, list[str]] = {}
for p in sorted(REFS_ROOT.rglob("ref_*.*")):
    h = hashlib.md5(p.read_bytes()).hexdigest()
    md5_map.setdefault(h, []).append(str(p.relative_to(REFS_ROOT)))
dups = [v for v in md5_map.values() if len(v) > 1]
print(f"\nGLOBAL_MD5_CHECK: total_imgs={sum(len(v) for v in md5_map.values())}, duplicates={len(dups)}")
if dups:
    for d in dups:
        print("  DUP:", d)

# Build verification contact sheet covering ALL images of the 12 fixed folders
row_h = 220
col_w = 340
sheet_w = 180 + 3 * col_w
sheet_h = 54 + len(PLAN) * row_h
sh = Image.new("RGB", (sheet_w, sheet_h), (248, 249, 250))
dr = ImageDraw.Draw(sh)
dr.text((16, 16), "DOI CHIEU 12 THU MUC ANH THAM CHIEU SAU KHI SUA RV-046 MUC 3 (2026-12-23)", fill=(15, 23, 42))

for r_idx, lid in enumerate(PLAN.keys()):
    y0 = 54 + r_idx * row_h
    ref_dir = REFS_ROOT / lid
    sj = json.loads((ref_dir / "source.json").read_text("utf-8"))
    dr.rectangle([0, y0, sheet_w - 1, y0 + row_h - 1], outline=(210, 214, 220))
    dr.text((12, y0 + 18), lid, fill=(15, 23, 42))
    dr.text((12, y0 + 40), sj.get("name", "")[:24], fill=(71, 85, 105))
    dr.text((12, y0 + 62), f"refs={sj.get('refCount', 0)}", fill=(22, 101, 52))
    for c_idx, im_meta in enumerate(sj.get("images", [])[:3]):
        x0 = 180 + c_idx * col_w
        img_p = ref_dir / im_meta["file"]
        im = Image.open(img_p).convert("RGB")
        im.thumbnail((col_w - 16, row_h - 46), Image.Resampling.LANCZOS)
        sh.paste(im, (x0 + 8, y0 + 32))
        tag = f"{im_meta['file']} ({im_meta['width']}x{im_meta['height']}) {'Wiki' if im_meta['commercialOk'] else 'Press'}"
        dr.text((x0 + 8, y0 + 8), tag[:46], fill=(30, 41, 59))

sh.save(VERIFY_SHEET, quality=90)
print(f"SAVED verification sheet: {VERIFY_SHEET}")
