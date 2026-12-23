#!/usr/bin/env python3
"""
Thu thập ảnh tham chiếu báo chí chính thống Việt Nam (CHỈ dùng đối chiếu local, không tái phân phối)
cho các di tích/tượng đài địa phương chưa có đủ ảnh đúng chủ đề trên Wikimedia Commons.
Mọi ảnh đều ghi rõ `"commercialOk": false, "usage": "local-modeling-reference-only"` trong `source.json`.
"""
from __future__ import annotations

import io
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
REFS_ROOT = REPO_ROOT / "art" / "references" / "landmarks"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.8",
}

PRESS_TARGETS: dict[str, dict] = {
    "nghe_an_l2": {
        "name": "Quảng trường Hồ Chí Minh (Vinh)",
        "mode": "keep_best_plus_fetch",
        "keep_files": ["ref_03.jpg"],
        "urls": [
            ("Quảng trường HCM Vinh", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEaBSTiAsa27rEIXPsJfEuqgbpOErimQtWwNj8ppimlxer_C_yxfSrBq9ggUCq3GDmyp9vQrXLEGYwGSwhgG6IFj6HbCs-5qQoMvFYjqHP1sCj85lByywpf23aj3ak6q5ICF2cM_-wGOr6dAr8yxXv06xf9PLQvlaSfkOuEaG0qZ3j9a1P3r3vjjr7D3v5aJ4gItGmH2LPbgW9SitEjegfTS94n"),
            ("Báo Tuổi Trẻ", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH5vE6h8yORR2f3GcLRN797FNZ_Oh5D9CwIfAM5zWZKerFKoQxBjmwriJSBxuef4_4UlO9X_uvatM0VELSkHK0NvbInsmu1ohfxZcpj-eNp1MwfoMjzTJYfoBaY_mvvjM1imF2TNHZFbV78xlzpTND9HB-UwvzKQafGlNZ1nRh6mz2_U89URsGG_im1tG-nXSzy8cI__dXozvWJC05jnNUhEg21PEA="),
            ("Báo Lao Động", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHwSL7QhSkqT4RanXANsYZvsteQbuhnsq2Zhk8-VdinMx5hBvOCRRqe9VQ6E1XjdkVjUtSRAu36DmZ2l6Jvlp7xWIegIMBIermsubhXNrfMdWMbSi1KAktjGguKA2dEmbXPHWaF4vEdcNRjA-rnskRNt7-MlHcIUPAzX4R4Hrgb5pZMhA=="),
        ],
    },
    "lai_chau_l3": {
        "name": "Tượng đài Bác Hồ Lai Châu",
        "mode": "keep_best_plus_fetch",
        "keep_files": ["ref_01.jpg"],
        "urls": [
            ("Báo Tiền Phong", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGQhA1jLmBSxuscqSn3_8dd_XhH-FukE7p6lXAvzrASvfitka6ghDgQYf_okYV1zAxK5_-6c3_QHjcnj5VfBw_t77PlJ9DX2EOqkvb2ZkYWd3YxL3VwFwVpLFlU7ni0qJlTqdpKb1DIKOdkVCqHM83lMHQvMrZfgFuGnG3PXjXuP_E26WR-nQNYXAFMloOjlCFrhBT9P3C5"),
        ],
    },
    "ha_tinh_l3": {
        "name": "Ngã ba Đồng Lộc",
        "mode": "replace",
        "urls": [
            ("VnExpress", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEkOzokDXl3mgdZL0bE7_b0ebr9qnytjvq-ECkN6MIe1weeVSWHFBgTbgYUdV6jR4Hk_ItTzDpKNXcxSrMo1TJ3oCzJwuF-0nuje7bSYNnsqmqCCuJv2DRk3Ss3YrzNMzgY5BFz7bpkyR7HS0ulpjBoljvSJWKd3QHSu6t8ULrlyDEQwC-T1QRm"),
            ("Báo Dân Trí", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGaGK72FdazxyAQYYqzjCiJuR-YGbU16Lzr5woSOMdGOx1MtDCoVP9rTLdfMSagoZfn26WfKdeBl_yA1E5Gr6ngctP-sZynkTj-LRVM96zHnM1jQLHbpKCph82PG8JikNnsFgIj0BknDPPu8BcBKO_27NBBrNqQjLlZCv0zGoILsDaYrst3emgNVq-67UCcSAZI0nvazzZUIbbBH-MldW21U6KseY9h7gYNHvb8efqPi74l7ks="),
            ("Báo Nhân Dân", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEZdMnC7vjXJV9lo0BUjiNU8JJgiQJ74gBQ4ETdx6PM1A-UwmHE8DtVyBEMR4401D-l_UFJ3JIHEIL-GFVIvYkrE2YyoCvCWiNw19iIo9_-LKNIJMqBubQRQcs-8vRLKhkMy7PXSKRZk5fupc4HDT6MnxQnXw=="),
            ("Báo Lao Động", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHOtEmevbmfH_YXbKF7i64RF-PTiIUU9UrpgK_VMMTqVOl2gX0CMTM3XmaXGtXnTgsaH9SK8wK4AWhia0hWE5cRXxIETkOjHlTTIr6XRKbvwGeLIP4i__4ed4t1_jyLSx_LvJ9usXl_hSgc5jFkCFmI7Az-gx5WnUnAjZ-IFrsgS6Vxs4EnfQe2xg=="),
        ],
    },
    "gia_lai_l2": {
        "name": "Bảo tàng Quang Trung Tây Sơn",
        "mode": "keep_best_plus_fetch",
        "keep_files": ["ref_03.jpg"],
        "urls": [
            ("Báo Thanh Niên", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGoi6kupqLKFsvhhEk1WCNSY9Fdin_Cz8aHznm5nYrcnfKjXZW_UkCusKwlzzlDvgA3yiXdpnCjDcLRdAP4DfhUO3PNN55WhPs1zHHXC-Qzo_JOd_RkJR60aXYs48HG6zPZCxhdAVAP0o_pI9ev4J7Q0sO_YlZ8Y2rBgCrPfR4gBPoX"),
            ("Báo Tiền Phong", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFFl56tPkM-mG2cV2S074wehLFpSrfVfzGpqqfw7YKBY_qgi_l1rSGdc44YDspAAYVhz1vTKrclzCuf9C3s1YHTpRYGYeez2epBqZq1wnWINIwJ8LuhjW_zepynjGVRuko_q7Cb4CDBjMci5VXtHLCayx7hBMoQE1Xl6b98d8tY0SnX52v9mdeoiRVznBzZOYpWr1SsKZvCCSVLdWtY1XJbnrdDxas0kXV5Pnx_715ld-bFtwM="),
        ],
    },
    "quang_ngai_l3": {
        "name": "Tượng đài Hải đội Hoàng Sa",
        "mode": "replace",
        "urls": [
            ("VnExpress", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHJ0m688KAZVni3Nevx4uzLa9BuLh4F3dNsi718rahe698z0l65F-UCA3MzMdMNU6kux9j9-B1F3rrQ4ncXjOqhNayqk3Bsa87IQst8nX3yU0GClM5S5acXVm-_X7PM7TyyViYNeSVtlMdPe6TTlTD8qjWpDLfeRBTCQ2uB"),
            ("Báo Tuổi Trẻ", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEeCwrDK6LH7Uv5KS-bNTbxJtCBTkqCWHX5k7E87CdvmboSWTEUWN2VBnLvl1rzt4uFvS-DJuvrQB34AbRWLpv4I4B9bkY1DeVtSlbA-QBBNBrdIRd5czJx-gOFWZybHtdh5dxOI5ck4VJr7_CtmsMYlMAsgfHTIKJN9qPCtMVCVZmmMe5-AvB8kF_lSsQMAoKOdYCL50l7LUxSLofw04xQRtcnAg=="),
            ("Báo Tuổi Trẻ", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGy7htzGMdCVTrhFz1vG9F9ClOA1RHul9BMV3AQu5656tQHz1itm1SppUiiIh41OpfcSU2NNSHKPTWr2a-FQX2d7yTQ8hBPL6vP7Ao5MwpLdgGxT0ASr8-w3nOnv7PN_w08HZ2VwKJGKw3d-n6ps0KO7m_8HCog8d48lIty2xPc"),
        ],
    },
    "lang_son_l2": {
        "name": "Thành Nhà Mạc & Nàng Tô Thị Lạng Sơn",
        "mode": "keep_best_plus_fetch",
        "keep_files": ["ref_01.jpg"],
        "urls": [
            ("Gody / Du lịch Lạng Sơn", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHhagKT0VgRDyek2e7ANlqFz93tc3fErt49OCkXqvQGURNWjk65cWLrtuqW_hJe3kn8mEdBfeCNyxxGb8NoYlXV13JF2iHudksoygeXHqK-2X_DvpC1SAjVzKzufuMPAZtdd-QaKpTbardIBg=="),
            ("Báo Dân Việt", "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFjoNLK9Q678yCPD2VOY9C3SrA-NGD-ie4pS3f7g20kwhMW63Koeln8AfAYIN4mSO9a3kE3tbNVa9h-wsTvSD-pk1ERInopGRA570YCZPhGEqTm9ECBruIFKc2_l1DkrBdpsiLA2qlOq1C7WHj_JClyxVK4nwDiFWK0jFkI8UrKsuHExgn_PuEZR2PrCtSwD6RkTdum8O1oiKDKm6VeiYYwkhSJFmySXHmBbvMNULYfwMDZqVeQ8-IpBZohwpAH3AcM9A2DM4w2trMMGA=="),
        ],
    },
}

SKIP_IMG_RE = re.compile(r"(logo|avatar|icon|banner|ads|svg|gif|spacer|1x1|facebook|zalo|youtube|qrcode|thumb_?small)", re.I)


def extract_candidate_images(html_text: str, base_url: str) -> list[str]:
    urls: list[str] = []
    for pat in (
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
        r'data-src=["\']([^"\']+\.(?:jpg|jpeg|png|webp)(?:\?[^"\']*)?)["\']',
        r'<img[^>]+src=["\']([^"\']+\.(?:jpg|jpeg|png|webp)(?:\?[^"\']*)?)["\']',
    ):
        for m in re.finditer(pat, html_text, re.I):
            u = m.group(1).strip()
            if u.startswith("//"):
                u = "https:" + u
            elif u.startswith("/"):
                u = urljoin(base_url, u)
            if not u.startswith("http") or SKIP_IMG_RE.search(u):
                continue
            if u not in urls:
                urls.append(u)
    return urls[:8]


def fetch_one(lid: str, cfg: dict):
    out_dir = REFS_ROOT / lid
    out_dir.mkdir(parents=True, exist_ok=True)
    src_path = out_dir / "source.json"

    existing: list[dict] = []
    if cfg.get("mode") == "append" and src_path.exists():
        try:
            sj = json.loads(src_path.read_text(encoding="utf-8"))
            for im in sj.get("images") or []:
                if im.get("file") and (out_dir / im["file"]).exists():
                    existing.append(im)
        except Exception:
            existing = []

    saved_pairs: list[tuple[Image.Image, dict]] = []
    seen_imgs: set[str] = set()

    if cfg.get("mode") == "keep_best_plus_fetch" and src_path.exists():
        try:
            sj = json.loads(src_path.read_text(encoding="utf-8"))
            by_file = {im.get("file"): im for im in (sj.get("images") or [])}
            for kf in cfg.get("keep_files") or []:
                kp = out_dir / kf
                if kp.exists() and kf in by_file:
                    im_copy = Image.open(kp).convert("RGB")
                    meta_copy = dict(by_file[kf])
                    meta_copy.pop("file", None)
                    saved_pairs.append((im_copy, meta_copy))
        except Exception as exc:
            print(f"[warn] keep_best {lid}: {exc}")

    for outlet, u in cfg["urls"]:
        if len(existing) + len(saved_pairs) >= 3:
            break
        try:
            r = requests.get(u, headers=HEADERS, timeout=20, allow_redirects=True)
            if r.status_code != 200:
                continue
            final_page = r.url
            img_urls = extract_candidate_images(r.text, final_page)
            for iu in img_urls:
                if iu in seen_imgs:
                    continue
                seen_imgs.add(iu)
                try:
                    ir = requests.get(iu, headers={**HEADERS, "Referer": final_page}, timeout=18)
                    if ir.status_code != 200 or len(ir.content) < 12000:
                        continue
                    im = Image.open(io.BytesIO(ir.content))
                    im.load()
                    if im.width < 480 or im.height < 320:
                        continue
                    ratio = im.width / max(1, im.height)
                    if ratio < 0.45 or ratio > 2.5:
                        continue
                    if im.mode != "RGB":
                        im = im.convert("RGB")
                    im.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
                    saved_pairs.append((im, {
                        "title": Path(urlparse(iu).path).name or "press_photo.jpg",
                        "pageUrl": final_page,
                        "origUrl": iu,
                        "artist": outlet,
                        "license": "Editorial reference only (not redistributed)",
                        "licenseUrl": "",
                        "commercialOk": False,
                        "usage": "local-modeling-reference-only",
                        "width": im.width,
                        "height": im.height,
                        "query": "press_reference",
                    }))
                    if len(existing) + len(saved_pairs) >= 3:
                        break
                except Exception:
                    continue
            time.sleep(0.25)
        except Exception as exc:
            print(f"[warn] {lid} ({outlet}): {exc}")

    if not saved_pairs:
        print(f"[press_refs] {lid}: 0 anh moi")
        return

    final_images: list[dict] = []
    if cfg.get("mode") in ("replace", "keep_best_plus_fetch"):
        for old in list(out_dir.glob("ref_*.jpg")) + list(out_dir.glob("ref_*.png")):
            try:
                old.unlink()
            except OSError:
                pass
        idx = 1
    else:
        final_images.extend(existing)
        idx = len(final_images) + 1

    for im, meta in saved_pairs:
        if len(final_images) >= 3:
            break
        fname = f"ref_{idx:02d}.jpg"
        idx += 1
        im.save(out_dir / fname, format="JPEG", quality=90, optimize=True)
        final_images.append({"file": fname, **meta})

    src_meta = {
        "id": lid,
        "name": cfg["name"],
        "queries": ["press_reference"],
        "refCount": len(final_images),
        "images": final_images,
    }
    src_path.write_text(json.dumps(src_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[press_refs] {lid}: da luu {len(final_images)} anh -> {out_dir}")


def cleanup_ninh_binh_l3_and_thanh_hoa_l3():
    # Xóa ref_01 (Cầu Đông) ở ninh_binh_l3, đôn ref_02 (Tràng An) & ref_03 (Vũ Lâm) lên ref_01..02
    nb_dir = REFS_ROOT / "ninh_binh_l3"
    nb_src = nb_dir / "source.json"
    if nb_src.exists():
        sj = json.loads(nb_src.read_text(encoding="utf-8"))
        imgs = sj.get("images") or []
        kept = [im for im in imgs if "CauDong" not in im.get("title", "") and im.get("file") != "ref_01.jpg"]
        if len(kept) >= 2:
            new_imgs = []
            for idx, im in enumerate(kept, start=1):
                src_f = nb_dir / im["file"]
                dst_name = f"ref_{idx:02d}.jpg"
                dst_f = nb_dir / dst_name
                if src_f.exists() and src_f != dst_f:
                    data = src_f.read_bytes()
                    dst_f.write_bytes(data)
                im2 = dict(im, file=dst_name)
                new_imgs.append(im2)
            for p in nb_dir.glob("ref_*.jpg"):
                if p.name not in {x["file"] for x in new_imgs}:
                    p.unlink()
            sj["images"] = new_imgs
            sj["refCount"] = len(new_imgs)
            nb_src.write_text(json.dumps(sj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"[cleanup] ninh_binh_l3: con {len(new_imgs)} anh dung chu de")

    # Đôn ref_02 (Cổng Nam Thành Nhà Hồ) ở thanh_hoa_l3 lên ref_01 để ảnh so sánh hiện đúng cổng thành
    th_dir = REFS_ROOT / "thanh_hoa_l3"
    th_src = th_dir / "source.json"
    if th_src.exists():
        sj = json.loads(th_src.read_text(encoding="utf-8"))
        imgs = sj.get("images") or []
        # Ưu tiên ảnh có từ "Gate" hoặc "ThanhNhaHo" hoặc "Citadel" lên đầu (hoặc chuyển ref_02 hiện tại lên đầu)
        if len(imgs) >= 2 and "CongNam" not in imgs[0].get("title", "") and "Gate" not in imgs[0].get("title", ""):
            reordered = [imgs[1], imgs[0]] + imgs[2:]
            tmp_bytes = [(th_dir / im["file"]).read_bytes() for im in reordered if (th_dir / im["file"]).exists()]
            new_imgs = []
            for idx, (im, b) in enumerate(zip(reordered, tmp_bytes), start=1):
                dst_name = f"ref_{idx:02d}.jpg"
                (th_dir / dst_name).write_bytes(b)
                new_imgs.append(dict(im, file=dst_name))
            sj["images"] = new_imgs
            th_src.write_text(json.dumps(sj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"[cleanup] thanh_hoa_l3: da dua anh Cong Nam len ref_01")


def main():
    for lid, cfg in PRESS_TARGETS.items():
        fetch_one(lid, cfg)
    cleanup_ninh_binh_l3_and_thanh_hoa_l3()


if __name__ == "__main__":
    main()
