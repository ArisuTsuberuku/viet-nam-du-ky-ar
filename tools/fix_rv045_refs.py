"""Tải lại & chuẩn hóa ảnh tham chiếu thật (Wikimedia Commons non-Cirrus API + Open External) cho RV-045 / RV-039."""
from __future__ import annotations

import hashlib
import io
import json
import os
import pathlib
import re
import subprocess
import time
import unicodedata
import urllib.parse
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
REFS_DIR = ROOT / "art" / "references" / "landmarks"
OUT_VERIFY = pathlib.Path(os.environ.get("STATUE_WORK", r"D:\Dev_Cache\viet-nam-du-ky-ar\statue_work")) / "refs_rv045_verify.jpg"

UA = "VietNamDuKyAR-RefAudit/3.0 (https://github.com/ArisuTsuberuku/viet-nam-du-ky-ar)"
GOOD_LICENSES = ("cc0", "cc-by", "cc by", "public domain", "pd", "attribution", "free")
GLOBAL_BAN = (
    "koran", "quran", "alcatraz", "afghanistan", "operation ", "louvre", "evangeliarium",
    "ngomon2", "tay do castle", "bat diep", "lienhoabatdiep", "suoi ca", "ban map", "admin map",
    "banner", "flag of", "coat of arms", "emblem", "locator map", "satellite",
    "shin'yanagawara", "saudi", "charlemagne", "nhiet dien", "nhiệt điện",
    "houng tich", "perfume pagoda", "my son", "mỹ sơn", "cong bac", "cổng bắc", "nnu ", "đền ngọc sơn",
)

# Danh sách tệp Wikimedia Commons chuẩn + Category dự phòng (không dùng CirrusSearch đang lỗi 503/busy)
COMMONS_CURATED: dict[str, tuple[list[str], list[str], tuple[str, ...]]] = {
    "dak_lak_l1": (
        ["Tháp Nhạn Tuy Hòa", "Category:Thap Nhan"],
        ["File:Tháp Nhạn, Tuy Hòa, Phú Yên.JPG", "File:Nhan Tower 1.jpg", "File:Nhan Tower 2.jpg", "File:Nhan Tower 3.jpg"],
        ("Thap Nhan",),
    ),
    "hai_phong_l2": (
        ["Đền Kiếp Bạc Chí Linh"],
        ["File:KiepBac1.jpg", "File:Kiếp Bạc temple in 1904.jpg", "File:TranHungDao altar.jpg", "File:Tượng đồng Trần Hưng Đạo tại đền Kiếp Bạc.jpg"],
        (),
    ),
    "ca_mau_l1": (
        ["Nhà Công tử Bạc Liêu"],
        ["File:Nhà Công tử Bạc Liêu, TX.Bạc Liêu.jpg", "File:Nhà Công tử Bạc Liêu.jpg", "File:Xe hơi Công tử Bạc Liêu.jpeg", "File:Xe hơi Công tử Bạc Liêu 1.jpeg"],
        (),
    ),
    "thanh_hoa_l2": (
        ["Lam Kinh Thanh Hóa", "Category:Lam Kinh"],
        ["File:Lam Kinh.jpg", "File:Bia Vinh Lang.JPG", "File:Main entrance of Lê Lai Temple.jpg", "File:Front hall of Lê Lai Temple.jpg"],
        ("Lam Kinh", "Vinh Lang stele", "Le Lai Temple"),
    ),
    "vinh_long_l1": (
        ["Lò gạch Mang Thít", "Category:Mang Thit District"],
        ["File:Lò gạch Mang Thít.jpg", "File:Lò gạch Mang Thít Vĩnh Long.jpg", "File:Lò gạch kênh thầy cai- Mang Thít.jpg", "File:A woman is drying bricks in the sun in Vinh Long, Vietnam.jpg"],
        ("Mang Thit", "Mang Thit District"),
    ),
    "nghe_an_l1": (
        ["Thành cổ Vinh", "Category:Citadel of Vinh"],
        ["File:Congthanhnghean.jpg", "File:Nghe An - Vinh - La porte et l'entrée de la citadelle.jpg", "File:La citadelle de Vinh.jpg", "File:Old citadel Vauban Vinh.jpg"],
        ("Citadel of Vinh",),
    ),
    "quang_ngai_l2": (
        ["Cổng Tò Vò Lý Sơn", "Category:Ly Son"],
        ["File:Anh8-5.jpg", "File:Anh12-5.jpg", "File:Dao Ly Son nhin tu xa.jpg", "File:Mot phan quang canh Ly Son.jpg"],
        ("Ly Son",),
    ),
    "lang_son_l3": (
        ["Cửa khẩu Hữu Nghị Lạng Sơn"],
        ["File:Huu Nghi International Checkpoint (Jul 9, 2019).jpg", "File:Hữu Nghị Quan.JPG", "File:Hữu Nghị Quan 2.JPG", "File:Cua khau Huu Nghi.jpg"],
        (),
    ),
    "son_la_l1": (
        ["Cầu Pá Uôn Quỳnh Nhai"],
        ["File:Cầu Pá Uôn, Sơn La Province.jpg", "File:Quỳnh Nhai - panoramio.jpg", "File:Quỳnh Nhai - panoramio (1).jpg"],
        (),
    ),
    "bac_ninh_l3": (
        ["Đền Đô Từ Sơn Bắc Ninh"],
        ["File:Đền Đô.jpg", "File:Đền Đô (2334078851).jpg", "File:Đền Đô 2013 - 12219040415.jpg", "File:Den Do (Den Ly Bat De).jpg"],
        (),
    ),
    "an_giang_l3": (
        ["Cầu Hôn Thị trấn Hoàng Hôn Phú Quốc"],
        ["File:Kiss Bridge Phu Quoc aerial sunset view.jpg", "File:Kiss Bridge at sunset Phu Quoc Island Vietnam.jpg", "File:Sunset Town Phu Quoc at night.jpg"],
        (),
    ),
    "lang_son_l1": (
        ["Cầu Kỳ Cùng Đền Kỳ Cùng Lạng Sơn"],
        ["File:Cầu Kỳ Cùng buổi tối Lạng Sơn.jpg", "File:Cầu Kỳ Cùng tại Lạng Sơn buổi tối.jpg", "File:Đền Kỳ Cùng.jpg", "File:Bến đá Kỳ Cùng.jpg"],
        (),
    ),
    "thai_nguyen_l1": (
        ["Bảo tàng Văn hóa các dân tộc Việt Nam", "Category:Museum of Ethnic Culture Vietnam"],
        ["File:Bảo tàng Văn hóa các Dân tộc Việt Nam.jpg", "File:Museum of Ethnic Culture Vietnam.jpg", "File:Museum of Ethnic Culture Vietnam2.jpg"],
        ("Museum of Ethnic Culture Vietnam",),
    ),
    "dong_nai_l3": (
        ["Thủy điện Trị An", "Category:Tri An Reservoir"],
        ["File:Tri An Hydroelectric Dam.jpg", "File:Tri An Hydroelectric Dam And Its Reservoir.jpg", "File:Tri An Controlled Spillway.jpg"],
        ("Tri An Reservoir",),
    ),
    "dien_bien_l1": (
        ["Cầu Mường Thanh Điện Biên", "Category:Muong Thanh Bridge"],
        [
            "File:Muong Thanh Bridge - From 1954 Battle - Dien Bien Phu - Vietnam (48159215027).jpg",
            "File:Muong Thanh Bridge with 1954 Battle Monument - Dien Bien Phu - Vietnam (48159214017).jpg",
            "File:Muong Thanh Bridge with Mountain Backdrop - Dien Bien Phu - Vietnam (48168815142).jpg",
        ],
        ("Muong Thanh Bridge",),
    ),
    "dien_bien_l2": (
        ["Hầm Đờ Cát Điện Biên", "Category:Bunker of Colonel de Castries"],
        [
            "File:Hầm chỉ huy cứ điểm Điện Biên Phủ.jpg",
            "File:Hầm chỉ huy tập đoàn cứ điểm Điện Biên Phủ (2022).jpg",
            "File:Bunker of Colonel de Castries - Dien Bien Phu - Vietnam - 01 (48168749426).jpg",
        ],
        ("Bunker of Colonel de Castries",),
    ),
    "nghe_an_l3": (
        ["Khu di tích lịch sử Kim Liên Làng Sen"],
        ["File:Kim Lien Monuments Park.JPG", "File:Cổng chào làng Hoàng Trù và Mậu Tài, Nam Đàn, Nghệ An.jpeg", "File:Khu mộ bà Hoàng Thị Loan.jpg"],
        (),
    ),
    "quang_ninh_l1": (
        ["Bảo tàng Quảng Ninh", "Category:Quang Ninh Museum"],
        ["File:Quang Ninh Museum facade 1.jpg", "File:Quang Ninh Museum facade 2.jpg", "File:Quang Ninh Museum and Quang Ninh Library facades.jpg"],
        ("Quang Ninh Museum",),
    ),
    "son_la_l3": (
        ["Thủy điện Sơn La", "Category:Son La Dam"],
        ["File:Sơn La Dam.JPG", "File:Sơn La Dam reservoir.JPG", "File:ThuyDienSonLa2010.JPG"],
        ("Son La Dam",),
    ),
    "ha_tinh_l1": (
        ["Khu lưu niệm Nguyễn Du Nghi Xuân"],
        ["File:Nhà thờ cụ Nguyễn Du.jpg", "File:Tomb of Nguyễn Du and students from Vinh Middle School.jpg"],
        (),
    ),
    "ha_tinh_l2": (
        ["Chùa Hương Tích Hà Tĩnh"],
        ["File:Chùa Hương Tích, Hà Tĩnh.JPG", "File:Đường lên chùa Hương Tích 2, Hà Tĩnh.JPG", "File:Am Phật Bà, chùa Hương Tích, Hà Tĩnh.JPG"],
        ("Pagodas in Ha Tinh",),
    ),
    "dong_thap_l3": (
        ["Khu di tích Nguyễn Sinh Sắc Cao Lãnh"],
        ["File:Mộ Nguyễn Sinh Sắc (1862–1929).jpg", "File:NgSinhSac Tomb-CaoLanh-DongThap.jpg", "File:Tượng Nguyễn Sinh Sắc.jpg"],
        (),
    ),
    "thai_nguyen_l2": (
        ["ATK Định Hóa Thái Nguyên"],
        ["File:ATK Dinh Hoa.jpg", "File:ATK DINH HOA.JPG", "File:Flower ATK DH.JPG"],
        (),
    ),
    "lam_dong_l1": (
        ["Tháp Pô Sah Inư Phan Thiết", "Category:Thap Po Sah Inu"],
        ["File:Poshanu Cham Towers (14611382581).jpg", "File:Po Sha Inu, Vietnam.jpg", "File:ChamMuiNe.jpg"],
        ("Thap Po Sah Inu",),
    ),
    # 4 thư mục sạch còn sót ở vòng trước (bị giữ ảnh Ngọ Môn / Tây Đô / Hương Tích HN)
    "khanh_hoa_l1": (
        ["Tháp Po Klong Garai Ninh Thuận"],
        ["File:Po Klong Garai, Champa Hindu temples complex 03.jpg", "File:Po Klong Garai, Champa Hindu temples complex 01.jpg", "File:Po Klong Garai Temple.jpg"],
        ("Temple of Po Klong Garai",),
    ),
    "son_la_l2": (
        ["Nhà tù Sơn La", "Category:Son La prison"],
        ["File:Nhatusonla.jpg", "File:Nhà tù Sơn La - panoramio.jpg", "File:Nhà tù Sơn La - panoramio (1).jpg"],
        ("Son La prison",),
    ),
    "cao_bang_l3": (
        ["Động Ngườm Ngao Cao Bằng"],
        [
            "File:Nguom Ngao Cave - Cao Bang Province - Vietnam - 01 (48119822398).jpg",
            "File:Nguom Ngao Cave - Cao Bang Province - Vietnam - 02 (48119821703).jpg",
            "File:Nguom Ngao Cave - Cao Bang Province - Vietnam - 03 (48119821128).jpg",
        ],
        (),
    ),
    "thai_nguyen_l3": (
        ["Hồ Núi Cốc Thái Nguyên"],
        ["File:Hồ Núi Cốc.JPG", "File:Hồ Núi Cốc 02.JPG", "File:Nui Coc Lake2.jpg"],
        (),
    ),
}

# 5 địa danh mới/hiếm ảnh dùng URL trực tiếp (Flickr / Cổng du lịch tỉnh / bảo tàng chính thức)
EXTERNAL_SPECS: dict[str, tuple[list[str], list[dict]]] = {
    "dak_lak_l3": (
        ["Bảo tàng Thế giới Cà phê Buôn Ma Thuột", "World Coffee Museum"],
        [
            {
                "title": "World Coffee Museum - BMT (Exterior 1)",
                "url": "https://live.staticflickr.com/65535/54410159142_eb7188c83e_b.jpg",
                "pageUrl": "https://www.flickr.com/search/?tags=worldcoffeemuseum",
                "artist": "Flickr Community Photographer (World Coffee Museum)",
                "license": "Reference only (Flickr editorial — not bundled in app)",
                "licenseUrl": "https://www.flickr.com/help/terms",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
            {
                "title": "World Coffee Museum - BMT (Exterior 2)",
                "url": "https://live.staticflickr.com/65535/54411214439_d9b9d60ab6_b.jpg",
                "pageUrl": "https://www.flickr.com/search/?tags=worldcoffeemuseum",
                "artist": "Flickr Community Photographer (World Coffee Museum)",
                "license": "Reference only (Flickr editorial — not bundled in app)",
                "licenseUrl": "https://www.flickr.com/help/terms",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
            {
                "title": "Bảo tàng Thế giới Cà phê — Trang chính thức",
                "url": "https://baotangthegioicaphe.com/Data/Sites/1/News/2605/home---cau-chuyen-ve-bttgcp---785-x-530.jpg",
                "pageUrl": "https://baotangthegioicaphe.com/",
                "artist": "Bảo tàng Thế giới Cà phê (Trung Nguyên Legend)",
                "license": "Reference only (official museum site — not bundled in app)",
                "licenseUrl": "https://baotangthegioicaphe.com/",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
        ],
    ),
    "lai_chau_l1": (
        ["Đền thờ Vua Lê Thái Tổ Nậm Nhùn Lai Châu", "Bia Lê Lợi"],
        [
            {
                "title": "Đền thờ Vua Lê Thái Tổ (Du lịch Lai Châu)",
                "url": "https://dulichlaichau.vn/mypicture/images/Nm2024/2025/vui-4.jpg",
                "pageUrl": "https://dulichlaichau.vn/",
                "artist": "Cổng thông tin Du lịch Lai Châu",
                "license": "Reference only (provincial tourism portal — not bundled in app)",
                "licenseUrl": "https://dulichlaichau.vn/",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
            {
                "title": "Bảo vật Quốc gia Bia Vua Lê Thái Tổ (Lai Châu Portal)",
                "url": "https://laichau.gov.vn/upload/2000066/20220804/grab48d9820220803_152629_pimcM6ZI.jpg",
                "pageUrl": "https://laichau.gov.vn/",
                "artist": "Cổng thông tin điện tử tỉnh Lai Châu",
                "license": "Reference only (provincial portal — not bundled in app)",
                "licenseUrl": "https://laichau.gov.vn/",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
        ],
    ),
    "tay_ninh_l1": (
        ["Tháp cổ Bình Thạnh Tây Ninh"],
        [
            {
                "title": "Tháp cổ Bình Thạnh Tây Ninh (Du lịch Tây Ninh 1)",
                "url": "https://dulich.tayninh.gov.vn/uploads/images/%C4%90%E1%BB%8Ba%20%C4%91i%E1%BB%83m//thap-co-binh-thanh-tay-ninh_1624593855.jpg",
                "pageUrl": "https://dulich.tayninh.gov.vn/",
                "artist": "Cổng thông tin Du lịch Tây Ninh",
                "license": "Reference only (provincial tourism portal — not bundled in app)",
                "licenseUrl": "https://dulich.tayninh.gov.vn/",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
            {
                "title": "Tháp cổ Bình Thạnh Tây Ninh (Du lịch Tây Ninh 2)",
                "url": "https://dulich.tayninh.gov.vn/uploads/images/image-20250729005722-1.jpeg",
                "pageUrl": "https://dulich.tayninh.gov.vn/",
                "artist": "Cổng thông tin Du lịch Tây Ninh",
                "license": "Reference only (provincial tourism portal — not bundled in app)",
                "licenseUrl": "https://dulich.tayninh.gov.vn/",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
            {
                "title": "Tháp cổ Bình Thạnh Tây Ninh (Du lịch Tây Ninh 3)",
                "url": "https://dulich.tayninh.gov.vn/uploads/images//image-20260727152129-1.jpeg",
                "pageUrl": "https://dulich.tayninh.gov.vn/",
                "artist": "Cổng thông tin Du lịch Tây Ninh",
                "license": "Reference only (provincial tourism portal — not bundled in app)",
                "licenseUrl": "https://dulich.tayninh.gov.vn/",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
        ],
    ),
    "cuc_tay": (
        ["Mốc 0 A Pa Chải Điện Biên"],
        [
            {
                "title": "APACHAI - CỰC TÂY TỔ QUỐC (1)",
                "url": "https://live.staticflickr.com/5478/30832234242_841695b2cb_b.jpg",
                "pageUrl": "https://www.flickr.com/search/?tags=apachai",
                "artist": "Flickr Community Photographer (A Pa Chai)",
                "license": "Reference only (Flickr editorial — not bundled in app)",
                "licenseUrl": "https://www.flickr.com/help/terms",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
            {
                "title": "APACHAI - CỰC TÂY TỔ QUỐC (2)",
                "url": "https://live.staticflickr.com/5340/30832233782_57700e0103_b.jpg",
                "pageUrl": "https://www.flickr.com/search/?tags=apachai",
                "artist": "Flickr Community Photographer (A Pa Chai)",
                "license": "Reference only (Flickr editorial — not bundled in app)",
                "licenseUrl": "https://www.flickr.com/help/terms",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
            {
                "title": "A Pa Chải — Cực Tây Tổ quốc (Du lịch)",
                "url": "https://mia.vn/media/uploads/blog-du-lich/a-pa-chai-mien-dat-than-thuong-noi-cuc-tay-to-quoc-1781068250.jpg",
                "pageUrl": "https://mia.vn/",
                "artist": "MIA.vn Travel Guide",
                "license": "Reference only (editorial travel photo — not bundled in app)",
                "licenseUrl": "https://mia.vn/",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
        ],
    ),
    "dak_lak_l2": (
        ["Tháp Nghinh Phong Tuy Hòa Phú Yên"],
        [
            {
                "title": "Tháp Nginh Phong. Tuy Hòa (Flickr tttc)",
                "url": "https://live.staticflickr.com/65535/53021063719_0ac1b37184_b.jpg",
                "pageUrl": "https://www.flickr.com/photos/tttc/53021063719/",
                "artist": "tttc (Flickr)",
                "license": "Reference only (Flickr — not bundled in app)",
                "licenseUrl": "https://www.flickr.com/photos/tttc/53021063719/",
                "commercialOk": False,
                "usage": "reference-only-non-bundled",
            },
            {
                "commonsTitle": "File:Đường phố ở Tuy Hòa nhìn từ tháp Nghinh Phong.jpg",
            },
        ],
    ),
}

PROMOTE_REF01: dict[str, str] = {
    "can_tho_l2": "File:Chùa Mahatúp.JPG",
    "dong_thap_l2": "File:Nhà cổ Huỳnh Thủy Lê.jpg",
    "hue_l2": "File:ThienMuPagoda.jpg",
    "ninh_binh_l2": "File:Chua Bai Dinh X1.JPG",
}


def norm(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def _curl_bytes(url: str, timeout: int = 25, ua: str = UA) -> bytes | None:
    try:
        res = subprocess.run(
            ["curl.exe", "-sL", "--fail", "--max-time", str(timeout), "-A", ua, url],
            capture_output=True,
            timeout=timeout + 5,
        )
        return res.stdout if res.returncode == 0 and res.stdout else None
    except Exception:
        return None


def api_json(url: str) -> dict:
    raw = _curl_bytes(url, timeout=25)
    if not raw:
        raise RuntimeError(f"curl failed for {url[:80]}")
    return json.loads(raw.decode("utf-8"))


def query_commons_titles(titles: list[str], query_tag: str = "") -> list[dict]:
    if not titles:
        return []
    out: list[dict] = []
    for i in range(0, len(titles), 20):
        batch = titles[i : i + 20]
        params = {
            "action": "query",
            "format": "json",
            "titles": "|".join(batch),
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": "1280",
        }
        data = api_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
        pages_by_title = {}
        for p in (data.get("query") or {}).get("pages", {}).values():
            if "missing" not in p:
                pages_by_title[p.get("title", "")] = p
        for t in batch:
            p = pages_by_title.get(t) or pages_by_title.get(t.replace("_", " "))
            if not p:
                continue
            ii = (p.get("imageinfo") or [None])[0]
            if not ii or ii.get("mime", "") not in ("image/jpeg", "image/png", "image/webp"):
                continue
            w, h = int(ii.get("width") or 0), int(ii.get("height") or 0)
            if w < 340 or h < 240 or not (0.45 <= (w / max(1, h)) <= 3.2):
                continue
            meta = ii.get("extmetadata") or {}
            lic = re.sub(r"<[^>]+>", "", (meta.get("LicenseShortName") or {}).get("value", "")).strip()
            if not any(g in lic.lower() for g in GOOD_LICENSES):
                continue
            artist = re.sub(r"<[^>]+>", "", (meta.get("Artist") or {}).get("value", "")).strip()[:160]
            out.append({
                "title": p.get("title", ""),
                "pageUrl": ii.get("descriptionurl", ""),
                "origUrl": ii.get("url", ""),
                "fetchUrl": ii.get("thumburl") or ii.get("url", ""),
                "artist": artist or "Wikimedia Commons contributor",
                "license": lic or "CC BY-SA",
                "licenseUrl": (meta.get("LicenseUrl") or {}).get("value", ""),
                "commercialOk": True,
                "usage": "wikimedia-open-license",
                "width": min(1280, w),
                "height": int(h * min(1.0, 1280 / w)),
                "query": query_tag,
            })
    return out


def cat_files(cat: str, limit: int = 30) -> list[str]:
    params = {
        "action": "query",
        "format": "json",
        "list": "categorymembers",
        "cmtitle": f"Category:{cat}",
        "cmtype": "file",
        "cmlimit": str(limit),
    }
    d = api_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    return [x["title"] for x in (d.get("query") or {}).get("categorymembers", []) if not x["title"].lower().endswith(".svg")]


def save_dir_images(d: pathlib.Path, sj: dict, queries: list[str], items: list[dict], raw_jpgs: list[bytes]) -> None:
    for f in list(d.glob("ref_*.*")):
        f.unlink()
    for im_info, jpg in zip(items, raw_jpgs):
        (d / im_info["file"]).write_bytes(jpg)
    sj["queries"] = queries
    sj["refCount"] = len(items)
    sj["images"] = items
    (d / "source.json").write_text(json.dumps(sj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def download_and_encode(url: str) -> tuple[bytes, int, int] | None:
    raw = _curl_bytes(url, timeout=30, ua=UA)
    if not raw or len(raw) < 8000:
        return None
    try:
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if max(im.width, im.height) > 1280:
            im.thumbnail((1280, 1280))
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=88)
        return buf.getvalue(), im.width, im.height
    except Exception:
        return None


def collect_untouched_hashes(exclude_ids: set[str]) -> tuple[set[str], set[str]]:
    seen_md5, seen_titles = set(), set()
    for d in REFS_DIR.iterdir():
        if not d.is_dir() or d.name in exclude_ids:
            continue
        for f in d.glob("ref_*.*"):
            seen_md5.add(hashlib.md5(f.read_bytes()).hexdigest())
        sj = d / "source.json"
        if sj.exists():
            try:
                for im in json.loads(sj.read_text(encoding="utf-8")).get("images", []):
                    if im.get("title"):
                        seen_titles.add(im["title"])
            except Exception:
                pass
    return seen_md5, seen_titles


def process_commons(lid: str, seen_md5: set[str], seen_titles: set[str]) -> tuple[bool, int]:
    d = REFS_DIR / lid
    sj = json.loads((d / "source.json").read_text(encoding="utf-8"))
    queries, curated_titles, cats = COMMONS_CURATED[lid]
    titles = list(curated_titles)
    for c in cats:
        try:
            for t in cat_files(c, limit=25):
                if t not in titles:
                    titles.append(t)
        except Exception as exc:
            print(f"  WARN cat {lid}/{c}: {exc}")

    cand_metas = []
    seen_local = set()
    for m in query_commons_titles(titles, queries[0]):
        tl = norm(m["title"])
        if m["title"] in seen_local or m["title"] in seen_titles:
            continue
        if any(b in tl for b in GLOBAL_BAN):
            continue
        seen_local.add(m["title"])
        cand_metas.append(m)

    saved, saved_bytes = [], []
    for c in cand_metas:
        if len(saved) >= 3:
            break
        res = download_and_encode(c["fetchUrl"]) or download_and_encode(c["origUrl"])
        if not res:
            continue
        jpg, w, h = res
        md5 = hashlib.md5(jpg).hexdigest()
        if md5 in seen_md5:
            continue
        seen_md5.add(md5)
        seen_titles.add(c["title"])
        idx = len(saved) + 1
        saved_bytes.append(jpg)
        saved.append({
            "file": f"ref_0{idx}.jpg",
            "title": c["title"],
            "pageUrl": c["pageUrl"],
            "origUrl": c["origUrl"],
            "artist": c["artist"],
            "license": c["license"],
            "licenseUrl": c["licenseUrl"],
            "commercialOk": True,
            "usage": "wikimedia-open-license",
            "width": w,
            "height": h,
            "query": c["query"],
        })
    if len(saved) >= 2:
        save_dir_images(d, sj, queries, saved, saved_bytes)
        return True, len(saved)
    return False, len(saved)


def process_external(lid: str, seen_md5: set[str], seen_titles: set[str]) -> tuple[bool, int]:
    d = REFS_DIR / lid
    sj = json.loads((d / "source.json").read_text(encoding="utf-8"))
    queries, entries = EXTERNAL_SPECS[lid]
    saved, saved_bytes = [], []
    for entry in entries:
        if len(saved) >= 3:
            break
        if "commonsTitle" in entry:
            metas = query_commons_titles([entry["commonsTitle"]], queries[0])
            if not metas:
                continue
            m = metas[0]
            res = download_and_encode(m["fetchUrl"]) or download_and_encode(m["origUrl"])
            if not res:
                continue
            jpg, w, h = res
            md5 = hashlib.md5(jpg).hexdigest()
            if md5 in seen_md5:
                continue
            seen_md5.add(md5)
            seen_titles.add(m["title"])
            idx = len(saved) + 1
            saved_bytes.append(jpg)
            saved.append({
                "file": f"ref_0{idx}.jpg",
                "title": m["title"],
                "pageUrl": m["pageUrl"],
                "origUrl": m["origUrl"],
                "artist": m["artist"],
                "license": m["license"],
                "licenseUrl": m["licenseUrl"],
                "commercialOk": True,
                "usage": "wikimedia-open-license",
                "width": w,
                "height": h,
                "query": queries[0],
            })
        else:
            res = download_and_encode(entry["url"])
            if not res:
                print(f"  WARN ext dl {lid}: {entry['url']}")
                continue
            jpg, w, h = res
            md5 = hashlib.md5(jpg).hexdigest()
            if md5 in seen_md5:
                continue
            seen_md5.add(md5)
            idx = len(saved) + 1
            saved_bytes.append(jpg)
            saved.append({
                "file": f"ref_0{idx}.jpg",
                "title": entry["title"],
                "pageUrl": entry["pageUrl"],
                "origUrl": entry["url"],
                "artist": entry["artist"],
                "license": entry["license"],
                "licenseUrl": entry["licenseUrl"],
                "commercialOk": entry["commercialOk"],
                "usage": entry["usage"],
                "width": w,
                "height": h,
                "query": queries[0],
            })
    if len(saved) >= 2:
        save_dir_images(d, sj, queries, saved, saved_bytes)
        return True, len(saved)
    return False, len(saved)


def promote_ref01(lid: str, preferred_title: str) -> None:
    d = REFS_DIR / lid
    sj_path = d / "source.json"
    sj = json.loads(sj_path.read_text(encoding="utf-8"))
    imgs = sj.get("images", [])
    idx = next((i for i, im in enumerate(imgs) if im.get("title") == preferred_title), None)
    if idx is None or idx == 0:
        return
    ordered = [imgs[idx]] + imgs[:idx] + imgs[idx + 1 :]
    raws = [(d / im["file"]).read_bytes() for im in ordered]
    for f in list(d.glob("ref_*.*")):
        f.unlink()
    for i, (im, raw) in enumerate(zip(ordered, raws), start=1):
        ext = pathlib.Path(im["file"]).suffix or ".jpg"
        new_fn = f"ref_0{i}{ext}"
        im["file"] = new_fn
        (d / new_fn).write_bytes(raw)
    sj["images"] = ordered
    sj["refCount"] = len(ordered)
    sj_path.write_text(json.dumps(sj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[promote] {lid}: {preferred_title} -> ref_01")


def make_contact_sheet(ids: list[str]) -> None:
    OUT_VERIFY.parent.mkdir(parents=True, exist_ok=True)
    cols = 4
    cw, ch = 380, 145
    rows = (len(ids) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * cw, rows * ch), (244, 246, 249))
    draw = ImageDraw.Draw(canvas)
    for idx, lid in enumerate(ids):
        r, c = divmod(idx, cols)
        x0, y0 = c * cw, r * ch
        draw.rectangle([x0 + 4, y0 + 4, x0 + cw - 5, y0 + ch - 5], outline=(180, 190, 205), fill=(255, 255, 255))
        draw.text((x0 + 10, y0 + 7), f"{lid}", fill=(20, 40, 80))
        d = REFS_DIR / lid
        imgs = sorted(d.glob("ref_*.*"))[:2]
        for j, ip in enumerate(imgs):
            try:
                im = Image.open(ip).convert("RGB")
                im.thumbnail((174, 108))
                canvas.paste(im, (x0 + 10 + j * 182, y0 + 28))
            except Exception:
                pass
    canvas.save(OUT_VERIFY, quality=88)
    print(f"[verify_sheet] OK -> {OUT_VERIFY}")


if __name__ == "__main__":
    all_touched = set(COMMONS_CURATED) | set(EXTERNAL_SPECS)
    seen_md5, seen_titles = collect_untouched_hashes(all_touched)
    failed = []
    for lid in COMMONS_CURATED:
        ok, n_got = process_commons(lid, seen_md5, seen_titles)
        print(f"[commons] {lid}: {'OK' if ok else 'FAIL'} ({n_got} imgs)")
        if not ok:
            failed.append(lid)
        time.sleep(0.12)
    for lid in EXTERNAL_SPECS:
        ok, n_got = process_external(lid, seen_md5, seen_titles)
        print(f"[external] {lid}: {'OK' if ok else 'FAIL'} ({n_got} imgs)")
        if not ok:
            failed.append(lid)
    for lid, title in PROMOTE_REF01.items():
        promote_ref01(lid, title)

    g_hashes: dict[str, list[str]] = {}
    for d in sorted(REFS_DIR.iterdir()):
        if not d.is_dir():
            continue
        for f in sorted(d.glob("ref_*.*")):
            h = hashlib.md5(f.read_bytes()).hexdigest()
            g_hashes.setdefault(h, []).append(f"{d.name}/{f.name}")
    dups = [v for v in g_hashes.values() if len(v) > 1]
    print(f"[summary] failed={failed} | global_md5_dups={len(dups)}")
    for d_list in dups:
        print("  DUP:", d_list)

    sheet_ids = list(COMMONS_CURATED) + list(EXTERNAL_SPECS) + list(PROMOTE_REF01) + [
        "hung_yen_l1", "hung_yen_l2", "khanh_hoa_l3", "phu_tho_l1", "phu_tho_l3",
        "tay_ninh_l2", "can_tho_l1", "tuyen_quang_l1", "lam_dong_l2", "thanh_hoa_l1", "bac_ninh_l1",
    ]
    make_contact_sheet(sheet_ids)
    if failed or dups:
        raise SystemExit(1)
