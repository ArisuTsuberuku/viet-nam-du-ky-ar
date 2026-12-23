#!/usr/bin/env python3
"""
Công cụ đồng bộ sổ sách 3D tự động cho toàn bộ 110+ công trình Việt Nam Du Ký AR:
  1. Quét public/models/specials/*.glb và public/models/landmarks/*.glb
  2. Kiểm tra node CORE_MAIN / ENV_SURROUND, đếm triangles & KB
  3. Cập nhật data/asset_licenses.json (chỉ bổ sung mục mới nếu chưa có, hoặc cập nhật theo --sketchfab-meta)
  4. Cập nhật data/model_production_tracker.json (status=done, tris, sizeKB, refCount, previewUrl)
  5. Ghép Contact Sheet đối chiếu ảnh thật Wikimedia vs Render 3D theo từng Đợt (--contact-sheet)

Ví dụ:
  python tools/sync_model_registry.py --sync
  python tools/sync_model_registry.py --contact-sheet art/previews/landmarks/batch1b_contact_sheet.png --title "ĐỢT 1B" --ids cuc_nam,cuc_tay,cuc_dong
"""
from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = REPO_ROOT / "public" / "models"
REFS_DIR = REPO_ROOT / "art" / "references" / "landmarks"
PREVIEWS_DIR = REPO_ROOT / "art" / "previews" / "landmarks"
LICENSES_PATH = REPO_ROOT / "data" / "asset_licenses.json"
TRACKER_PATH = REPO_ROOT / "data" / "model_production_tracker.json"


def inspect_glb(fp: Path) -> dict:
    data = fp.read_bytes()
    if data[:4] != b"glTF":
        raise RuntimeError(f"Not a valid GLB: {fp}")
    jlen = struct.unpack("<I", data[12:16])[0]
    g = json.loads(data[20 : 20 + jlen].decode("utf-8"))
    acc = g.get("accessors", [])
    tris = 0
    for mesh in g.get("meshes", []):
        for prim in mesh.get("primitives", []):
            if prim.get("mode", 4) != 4:
                continue
            if "indices" in prim:
                tris += acc[prim["indices"]].get("count", 0) // 3
            elif "POSITION" in prim.get("attributes", {}):
                tris += acc[prim["attributes"]["POSITION"]].get("count", 0) // 3
    nodes = g.get("nodes", [])
    by_name = {n.get("name"): n for n in nodes if n.get("name")}
    core_c = by_name.get("CORE_MAIN", {}).get("children", [])
    env_c = by_name.get("ENV_SURROUND", {}).get("children", [])
    return {
        "tris": tris,
        "sizeKB": round(len(data) / 1024.0, 1),
        "hasCore": len(core_c) > 0,
        "hasEnv": len(env_c) > 0,
    }


def sync_registry(sketchfab_meta_map: dict[str, Path]):
    licenses_data = json.loads(LICENSES_PATH.read_text(encoding="utf-8"))
    lic_by_file = {e["file"]: e for e in licenses_data.get("assets", [])}
    tracker = json.loads(TRACKER_PATH.read_text(encoding="utf-8"))
    tracker_by_id = {m["id"]: m for m in tracker.get("models", [])}

    scanned: dict[str, tuple[str, Path, dict]] = {}
    for sub in ("specials", "landmarks"):
        sdir = MODELS_DIR / sub
        if not sdir.exists():
            continue
        for fp in sorted(sdir.glob("*.glb")):
            lid = fp.stem
            info = inspect_glb(fp)
            rel = f"public/models/{sub}/{fp.name}"
            scanned[lid] = (rel, fp, info)

    # Cập nhật model_production_tracker.json
    for lid, m in tracker_by_id.items():
        ref_dir = REFS_DIR / lid
        if ref_dir.exists():
            m["refCount"] = len(list(ref_dir.glob("ref_*.jpg")))
        prev_file = PREVIEWS_DIR / f"{lid}.png"
        if prev_file.exists():
            m["previewUrl"] = f"art/previews/landmarks/{lid}.png"
        if lid in scanned:
            rel, _, info = scanned[lid]
            m["tris"] = info["tris"]
            m["sizeKB"] = info["sizeKB"]
            if m.get("status") == "planned":
                m["status"] = "done"

    by_status: dict[str, int] = {}
    for m in tracker["models"]:
        st = m.get("status", "planned")
        by_status[st] = by_status.get(st, 0) + 1
    tracker["meta"]["updated"] = "2026-12-21"
    tracker["meta"]["byStatus"] = by_status
    TRACKER_PATH.write_text(json.dumps(tracker, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Cập nhật asset_licenses.json cho toàn bộ specials & landmarks còn thiếu hoặc có --sketchfab-meta
    added = 0
    updated = 0
    for lid, (rel, _, info) in sorted(scanned.items()):
        m_info = tracker_by_id.get(lid, {})
        disp_name = m_info.get("name", lid)
        if lid in sketchfab_meta_map:
            meta = json.loads(sketchfab_meta_map[lid].read_text(encoding="utf-8"))
            lic_label = "CC BY 4.0" if meta.get("licenseSlug") == "by" else (
                "CC BY-SA 4.0" if meta.get("licenseSlug") == "by-sa" else "CC0 1.0"
            )
            entry = {
                "file": rel,
                "type": "model",
                "source": f"Sketchfab {lic_label} ({meta.get('modelUrl', '')}) + chuẩn hóa Blender 5.1.2",
                "author": f"{meta.get('author', 'Unknown')} + Nhóm dự án Việt Nam Du Ký AR",
                "license": f"{lic_label} + Internal-Project",
                "attribution": f"{meta.get('attribution', disp_name)}; cảnh quan & chuẩn hóa Blender 5.1.2.",
                "commercialOk": True,
                "note": f"Mô hình 3D {disp_name} từ Sketchfab ({lic_label}), tách CORE_MAIN/ENV_SURROUND & chuẩn hóa GLB."
            }
            if rel in lic_by_file:
                idx = next(i for i, e in enumerate(licenses_data["assets"]) if e["file"] == rel)
                licenses_data["assets"][idx] = entry
                updated += 1
            else:
                licenses_data["assets"].append(entry)
                lic_by_file[rel] = entry
                added += 1
        elif rel not in lic_by_file:
            script_ref = "scripts/blender/build_batch1b_specials_and_core.py" if m_info.get("batch") == "batch_1" else "scripts/blender/build_regions_batch.py"
            entry = {
                "file": rel,
                "type": "model",
                "source": f"tu-ve ({script_ref})",
                "author": "Nhóm dự án Việt Nam Du Ký AR",
                "license": "Internal-Project (Blender 5.1.2)",
                "attribution": f"Nhóm dự án Việt Nam Du Ký AR · Tham chiếu hình khối {disp_name} (Wikimedia Commons CC BY/CC BY-SA/CC0)",
                "commercialOk": True,
                "note": f"Mô hình 3D {disp_name} dựng sạch bằng Blender 5.1.2, tách 2 nhóm CORE_MAIN / ENV_SURROUND."
            }
            licenses_data["assets"].append(entry)
            lic_by_file[rel] = entry
            added += 1

    licenses_data["updated"] = "2026-12-21"
    LICENSES_PATH.write_text(json.dumps(licenses_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[sync_registry] Scanned {len(scanned)} GLBs | asset_licenses +{added}/~{updated} | tracker byStatus={by_status}")


def build_contact_sheet(out_png: Path, title: str, ids: list[str]):
    tracker = json.loads(TRACKER_PATH.read_text(encoding="utf-8"))
    by_id = {m["id"]: m for m in tracker.get("models", [])}

    font_bold = REPO_ROOT / "art" / "fonts" / "BeVietnamPro-Bold.ttf"
    font_reg = REPO_ROOT / "art" / "fonts" / "BeVietnamPro-Regular.ttf"
    f_title = ImageFont.truetype(str(font_bold), 22) if font_bold.exists() else ImageFont.load_default()
    f_sub = ImageFont.truetype(str(font_reg), 16) if font_reg.exists() else ImageFont.load_default()

    row_h = 330
    col_w = 1380
    sheet = Image.new("RGB", (col_w, row_h * len(ids) + 64), (245, 240, 232))
    draw = ImageDraw.Draw(sheet)
    draw.rectangle([0, 0, col_w, 60], fill=(30, 41, 59))
    draw.text((24, 16), title, fill=(250, 204, 21), font=f_title)

    for idx, lid in enumerate(ids):
        y0 = 64 + idx * row_h
        draw.rectangle([12, y0 + 6, col_w - 12, y0 + row_h - 6], fill=(255, 255, 255), outline=(203, 213, 225), width=2)
        m = by_id.get(lid, {})
        label = m.get("name", lid)
        draw.text((28, y0 + 14), f"{idx + 1}. {lid} · {label}", fill=(15, 23, 42), font=f_title)

        sub_dir = "specials" if (MODELS_DIR / "specials" / f"{lid}.glb").exists() else "landmarks"
        glb_file = MODELS_DIR / sub_dir / f"{lid}.glb"
        if glb_file.exists():
            info = inspect_glb(glb_file)
            info_txt = f"{sub_dir}/{lid}.glb · {info['tris']} tris · {info['sizeKB']:.1f} KB · CORE={'OK' if info['hasCore'] else 'NO'} · ENV={'OK' if info['hasEnv'] else 'NO'}"
        else:
            info_txt = "Chưa có GLB"
        draw.text((28, y0 + 44), info_txt, fill=(71, 85, 105), font=f_sub)

        ref_file = REFS_DIR / lid / "ref_01.jpg"
        if ref_file.exists():
            ref_img = Image.open(ref_file).convert("RGB")
            ref_img.thumbnail((390, 236), Image.Resampling.LANCZOS)
            sheet.paste(ref_img, (28, y0 + 74))

        prev_file = PREVIEWS_DIR / f"{lid}.png"
        if prev_file.exists():
            p_img = Image.open(prev_file).convert("RGB")
            front = p_img.crop((0, 0, 480, 480)).resize((245, 245), Image.Resampling.LANCZOS)
            iso = p_img.crop((480, 0, 960, 480)).resize((245, 245), Image.Resampling.LANCZOS)
            side = p_img.crop((0, 480, 480, 960)).resize((245, 245), Image.Resampling.LANCZOS)
            sheet.paste(front, (460, y0 + 70))
            sheet.paste(iso, (724, y0 + 70))
            sheet.paste(side, (988, y0 + 70))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png, format="PNG")
    print(f"[contact_sheet] OK -> {out_png}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sync", action="store_true", help="Quét GLB, đồng bộ asset_licenses.json & model_production_tracker.json")
    p.add_argument("--sketchfab-meta", action="append", default=[], help="Định dạng <id>=<duong_dan_meta_json>")
    p.add_argument("--contact-sheet", help="Đường dẫn PNG output cho contact sheet")
    p.add_argument("--title", default="ĐỐI CHIẾU MÔ HÌNH 3D (TRÁI: ẢNH THẬT · PHẢI: BLENDER 3 GÓC)")
    p.add_argument("--ids", default="", help="Danh sách ID cho contact sheet (phân cách bằng dấu phẩy)")
    args = p.parse_args()

    sf_map: dict[str, Path] = {}
    for kv in args.sketchfab_meta:
        if "=" in kv:
            k, v = kv.split("=", 1)
            sf_map[k.strip()] = Path(v.strip())

    if args.sync or not args.contact_sheet:
        sync_registry(sf_map)
    if args.contact_sheet:
        ids = [s.strip() for s in args.ids.split(",") if s.strip()]
        if not ids:
            raise SystemExit("Thiếu --ids cho --contact-sheet")
        build_contact_sheet(Path(args.contact_sheet), args.title, ids)


if __name__ == "__main__":
    main()
