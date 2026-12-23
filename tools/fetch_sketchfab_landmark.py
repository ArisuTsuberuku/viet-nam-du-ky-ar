"""
Công cụ tìm kiếm & tải mô hình 3D sạch bản quyền (CC BY / CC BY-SA / CC0) qua Sketchfab API v3.

Nguyên tắc bảo mật & bản quyền:
- Đọc SKETCHFAB_API_TOKEN từ biến môi trường hoặc tệp .env cục bộ tại gốc repo (không in token ra log).
- Chỉ cho phép tải các model miễn phí (price is None) có giấy phép CC BY, CC BY-SA hoặc CC0.
- Lưu kèm <uid>_meta.json (tác giả, URL, giấy phép, chuỗi attribution) để nạp vào asset_licenses.json.

Ví dụ:
  python tools/fetch_sketchfab_landmark.py --search "one pillar pagoda" --count 8
  python tools/fetch_sketchfab_landmark.py --uid 163964f2b42543e098118939029af406 --id ha_noi_l1
  python tools/fetch_sketchfab_landmark.py --batch-pilot
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT_DIR = REPO_ROOT / "art" / "imports" / "sketchfab"
ALLOWED_LICENSES = {"by", "by-sa", "cc0"}

SPAM_RE = re.compile(
    r"sv388|làm bằng|lam bang|bằng lái|bang lai|\bb2\b|nhà cái|nha cai|"
    r"cá cược|ca cuoc|chứng minh nhân dân|chung minh nhan dan|đèn led|den led|quạt trần|quat tran",
    re.IGNORECASE,
)

PILOT_CANDIDATES = [
    ("ha_noi_l1", "163964f2b42543e098118939029af406"),
    ("ha_noi_l1", "8475a13cd0ce41ffacd977eea63ac245"),
    ("ha_noi_l2", "bd978368dc0444058c6c61336ed8f2d0"),
    ("ha_noi_l2", "b569fede5a5a400a95bf798b2d5ccd5e"),
    ("ha_noi_l2", "6e8f73c745bd40a181a5434d1bdd52ab"),
    ("ha_noi_l3", "a22adcd051914e2e911debf0730cab28"),
    ("tp_hcm_l1", "1bd228453de84339917d014c8e81b269"),
    ("tp_hcm_l2", "2c4905c6a1fd4fb18981886a77ba4fa9"),
    ("tp_hcm_l2", "1f5dacba847e4e668cf09b617fa9fe17"),
    ("tp_hcm_l3", "cf68d02944c74d96933637fcc7e73021"),
    ("da_nang_l2", "ea26840f2fd243d4b246d3086d2df7b1"),
    ("da_nang_l2", "260973f7abd8475f8c7073119408cdf8"),
]


def _load_token() -> str:
    tok = os.environ.get("SKETCHFAB_API_TOKEN", "").strip()
    if tok:
        return tok
    env_file = REPO_ROOT / ".env"
    if env_file.exists():
        for raw_line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == "SKETCHFAB_API_TOKEN":
                val = v.strip().strip('"').strip("'")
                if val:
                    return val
    raise RuntimeError("Thieu SKETCHFAB_API_TOKEN trong bien moi truong hoac tep .env tai goc repo.")


def _headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Token {token}",
        "User-Agent": "VietNamDuKyAR-AssetFetcher/1.0",
        "Accept": "application/json",
    }


def _get_json(url: str, token: str) -> dict:
    req = urllib.request.Request(url, headers=_headers(token))
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_binary(url: str, dest_path: Path) -> int:
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dest_path.with_suffix(dest_path.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "VietNamDuKyAR-AssetFetcher/1.0"})
    total = 0
    with urllib.request.urlopen(req, timeout=60) as resp, tmp_path.open("wb") as out_f:
        while True:
            chunk = resp.read(262144)
            if not chunk:
                break
            out_f.write(chunk)
            total += len(chunk)
    tmp_path.replace(dest_path)
    return total


def search_models(query: str, count: int, token: str) -> list[dict]:
    q_enc = urllib.parse.quote(query)
    url = f"https://api.sketchfab.com/v3/search?type=models&downloadable=true&count={max(1, min(24, count * 2))}&q={q_enc}"
    raw = _get_json(url, token)
    kept = []
    for item in raw.get("results", []):
        name = (item.get("name") or "").strip()
        if SPAM_RE.search(name):
            continue
        uid = item.get("uid")
        if not uid:
            continue
        lic = (item.get("license") or {}).get("slug")
        price = item.get("price")
        if lic is None or price is None and not item.get("license"):
            try:
                detail = _get_json(f"https://api.sketchfab.com/v3/models/{uid}", token)
            except urllib.error.HTTPError:
                continue
        else:
            detail = item
        lic_obj = detail.get("license") or {}
        lic_slug = (lic_obj.get("slug") or "").lower()
        if detail.get("price") is not None or lic_slug not in ALLOWED_LICENSES:
            continue
        user = detail.get("user") or {}
        kept.append(
            {
                "uid": uid,
                "name": detail.get("name") or name,
                "author": user.get("displayName") or user.get("username") or "Unknown",
                "username": user.get("username") or "",
                "license": lic_slug,
                "licenseLabel": lic_obj.get("label") or lic_slug.upper(),
                "faceCount": detail.get("faceCount") or 0,
                "vertexCount": detail.get("vertexCount") or 0,
                "modelUrl": f"https://sketchfab.com/3d-models/{uid}",
            }
        )
        if len(kept) >= count:
            break
    return kept


def download_model(uid: str, landmark_id: str, out_dir: Path, token: str, force: bool = False) -> dict:
    detail = _get_json(f"https://api.sketchfab.com/v3/models/{uid}", token)
    if not detail.get("isDownloadable"):
        raise RuntimeError(f"Model {uid} khong bat cho phep tai (isDownloadable=False).")
    price = detail.get("price")
    if price is not None:
        raise RuntimeError(f"Model {uid} la model tra phi (price={price}), bi tu choi.")

    lic_obj = detail.get("license") or {}
    lic_slug = (lic_obj.get("slug") or "").lower()
    if lic_slug not in ALLOWED_LICENSES:
        raise RuntimeError(
            f"Model {uid} co giay phep '{lic_slug or 'none'}' ({lic_obj.get('label')}) khong dat cong CC BY/BY-SA/CC0."
        )

    target_dir = out_dir / landmark_id
    target_dir.mkdir(parents=True, exist_ok=True)
    glb_path = target_dir / f"{uid}.glb"
    meta_path = target_dir / f"{uid}_meta.json"
    thumb_path = target_dir / f"{uid}_thumb.jpg"

    model_name = (detail.get("name") or uid).strip()
    user = detail.get("user") or {}
    author = (user.get("displayName") or user.get("username") or "Sketchfab Creator").strip()
    author_url = user.get("profileUrl") or (f"https://sketchfab.com/{user.get('username')}" if user.get("username") else "")
    model_url = detail.get("viewerUrl") or f"https://sketchfab.com/3d-models/{uid}"
    lic_label = lic_obj.get("label") or ("CC BY 4.0" if lic_slug == "by" else lic_slug.upper())
    lic_url = lic_obj.get("url") or (
        "https://creativecommons.org/licenses/by/4.0/" if lic_slug == "by" else ""
    )
    attribution = f'"{model_name}" by {author} ({model_url}), licensed under {lic_label}'

    downloaded_file = glb_path
    if force or not glb_path.exists():
        dl_info = _get_json(f"https://api.sketchfab.com/v3/models/{uid}/download", token)
        if isinstance(dl_info.get("glb"), dict) and dl_info["glb"].get("url"):
            size_bytes = _download_binary(dl_info["glb"]["url"], glb_path)
            downloaded_file = glb_path
            print(f"[fetch_sketchfab] Tai xong GLB -> {glb_path.relative_to(REPO_ROOT)} ({size_bytes / 1024:.1f} KB)")
        elif isinstance(dl_info.get("gltf"), dict) and dl_info["gltf"].get("url"):
            zip_path = target_dir / f"{uid}_gltf.zip"
            size_bytes = _download_binary(dl_info["gltf"]["url"], zip_path)
            extract_dir = target_dir / f"{uid}_gltf"
            extract_dir.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(extract_dir)
            gltfs = list(extract_dir.rglob("*.gltf")) + list(extract_dir.rglob("*.glb"))
            if not gltfs:
                raise RuntimeError(f"Goi gltf.zip cua {uid} khong chua tep .gltf/.glb")
            downloaded_file = gltfs[0]
            print(f"[fetch_sketchfab] Giai nen GLTF -> {downloaded_file.relative_to(REPO_ROOT)} ({size_bytes / 1024:.1f} KB)")
        else:
            raise RuntimeError(f"Model {uid} khong co dinh dang glb hoac gltf trong /download.")
    else:
        print(f"[fetch_sketchfab] Da co san -> {glb_path.relative_to(REPO_ROOT)}")

    # Tai thumbnail anh xem truoc
    thumbs = sorted(
        (detail.get("thumbnails") or {}).get("images", []),
        key=lambda t: int(t.get("width") or 0),
        reverse=True,
    )
    if thumbs and (force or not thumb_path.exists()):
        best_thumb = next((t for t in thumbs if int(t.get("width") or 0) <= 1024), thumbs[0])
        if best_thumb.get("url"):
            try:
                _download_binary(best_thumb["url"], thumb_path)
            except Exception:
                pass

    meta = {
        "uid": uid,
        "landmarkId": landmark_id,
        "name": model_name,
        "author": author,
        "username": user.get("username") or "",
        "authorUrl": author_url,
        "modelUrl": model_url,
        "licenseSlug": lic_slug,
        "licenseLabel": lic_label,
        "licenseUrl": lic_url,
        "faceCount": detail.get("faceCount") or 0,
        "vertexCount": detail.get("vertexCount") or 0,
        "downloadedPath": str(downloaded_file.relative_to(REPO_ROOT)).replace("\\", "/"),
        "thumbnailPath": str(thumb_path.relative_to(REPO_ROOT)).replace("\\", "/") if thumb_path.exists() else "",
        "attribution": attribution,
    }
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return meta


def parse_args():
    p = argparse.ArgumentParser(description="Tim va tai model Sketchfab sach ban quyen CC BY/SA/CC0")
    p.add_argument("--search", help="Tu khoa tim kiem Sketchfab")
    p.add_argument("--count", type=int, default=8, help="So ket qua toi da khi --search")
    p.add_argument("--uid", help="Sketchfab model UID can tai")
    p.add_argument("--id", dest="landmark_id", help="Ma dia danh trong project (vd: ha_noi_l1)")
    p.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Thu muc luu file tai ve")
    p.add_argument("--batch-pilot", action="store_true", help="Tai toan bo danh sach ung vien Dot 1 da duyet")
    p.add_argument("--force", action="store_true", help="Tai lai du da co file")
    return p.parse_args()


def main():
    args = parse_args()
    token = _load_token()
    out_dir = Path(args.out_dir).resolve()

    if args.search:
        rows = search_models(args.search, args.count, token)
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return

    if args.batch_pilot:
        results = []
        for landmark_id, uid in PILOT_CANDIDATES:
            try:
                meta = download_model(uid, landmark_id, out_dir, token, force=args.force)
                results.append(meta)
            except Exception as exc:
                print(f"[fetch_sketchfab] LOI {landmark_id}/{uid}: {exc}", file=sys.stderr)
                sys.exit(1)
        print(f"[fetch_sketchfab] Hoan tat batch pilot: {len(results)}/{len(PILOT_CANDIDATES)} model hop le CC.")
        return

    if args.uid and args.landmark_id:
        meta = download_model(args.uid, args.landmark_id, out_dir, token, force=args.force)
        print(json.dumps(meta, ensure_ascii=False, indent=2))
        return

    print("Can chi dinh --search, --batch-pilot, hoac ca --uid va --id.", file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main()
