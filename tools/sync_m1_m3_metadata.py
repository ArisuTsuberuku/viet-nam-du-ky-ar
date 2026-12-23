"""
Đồng bộ data/landmark_models_manifest.json, data/model_production_tracker.json và
data/asset_licenses.json cho toàn bộ 69 công trình vừa dựng lại / tinh chỉnh (M1 Đ2–4, Mức 2, Mức 3).
"""
from __future__ import annotations

import json
import struct
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

M1_D2_IDS = ["vinh_long_l2", "can_tho_l2", "ca_mau_l3", "dak_lak_l1", "gia_lai_l1"]
M1_D3_IDS = [
    "an_giang_l1", "hung_yen_l1", "hai_phong_l2", "dong_thap_l2",
    "dong_nai_l1", "can_tho_l1", "can_tho_l3", "son_la_l2", "cao_bang_l1",
]
M1_D4_IDS = [
    "ca_mau_l1", "bac_ninh_l1", "thanh_hoa_l2", "ha_tinh_l1",
    "ha_tinh_l2", "lai_chau_l1", "dak_lak_l3", "vinh_long_l1",
]
M2_IDS = [
    "lao_cai_l1", "tay_ninh_l2", "da_nang_l2", "hue_l2", "tp_hcm_l3",
    "khanh_hoa_l3", "khanh_hoa_l1", "lam_dong_l1", "tay_ninh_l1",
    "tuyen_quang_l1", "quang_tri_l1", "nghe_an_l1", "gia_lai_l3",
    "phu_tho_l1", "quang_ngai_l2", "ninh_binh_l2", "dak_lak_l2",
    "phu_tho_l3", "hue_l1",
]
M3_IDS = [
    "ha_noi_l1", "ha_noi_l3", "sb_noi_bai", "sb_da_nang", "sb_cam_ranh",
    "sb_tan_son_nhat", "da_nang_l1", "quang_tri_l2", "bac_ninh_l3",
    "hung_yen_l2", "ninh_binh_l1", "son_la_l1", "son_la_l3",
    "dien_bien_l1", "dien_bien_l2", "lao_cai_l2", "tuyen_quang_l3",
    "thai_nguyen_l1", "thai_nguyen_l2", "lang_son_l1", "lang_son_l3",
    "thanh_hoa_l3", "dong_nai_l3", "lam_dong_l2", "an_giang_l2",
    "an_giang_l3", "vinh_long_l3", "dong_thap_l3",
]

ALL_69_IDS = set(M1_D2_IDS + M1_D3_IDS + M1_D4_IDS + M2_IDS + M3_IDS)
PURE_PROCEDURAL_41 = {
    **{k: ("scripts/blender/build_arch_scenes_m1_d2.py", "RV-045 Mức 1 Đợt 2") for k in M1_D2_IDS},
    **{k: ("scripts/blender/build_arch_scenes_m1_d3.py", "RV-045 Mức 1 Đợt 3") for k in M1_D3_IDS},
    **{k: ("scripts/blender/build_arch_scenes_m1_d4.py", "RV-045 Mức 1 Đợt 4") for k in M1_D4_IDS},
    **{k: ("scripts/blender/build_arch_scenes_m2.py", "RV-045 Mức 2") for k in M2_IDS},
}


def inspect_glb_metrics(glb_path: Path) -> tuple[int, float]:
    raw = glb_path.read_bytes()
    size_kb = round(len(raw) / 1024.0, 1)
    jlen = struct.unpack("<I", raw[12:16])[0]
    gltf = json.loads(raw[20 : 20 + jlen].decode("utf-8"))
    accessors = gltf.get("accessors", [])
    tris = 0
    for mesh in gltf.get("meshes", []):
        for prim in mesh.get("primitives", []):
            mode = prim.get("mode", 4)
            if mode != 4:
                continue
            if "indices" in prim and prim["indices"] is not None:
                tris += accessors[prim["indices"]]["count"] // 3
            elif "POSITION" in prim.get("attributes", {}):
                tris += accessors[prim["attributes"]["POSITION"]]["count"] // 3
    return tris, size_kb


def count_refs(lid: str) -> int:
    ref_dir = REPO / "art" / "references" / "landmarks" / lid
    if not ref_dir.exists():
        return 0
    return sum(
        1
        for p in ref_dir.iterdir()
        if p.is_file() and p.name.startswith("ref_") and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
    )


def sanitize_display_text(txt: str) -> str:
    return txt.replace("Nhà Tù", "Di Tích Lịch Sử").replace("Nhà tù", "Di tích lịch sử").replace("nhà tù", "di tích lịch sử")


def main() -> None:
    metrics: dict[str, tuple[int, float]] = {}
    for sub in ("landmarks", "specials"):
        for p in sorted((REPO / "public" / "models" / sub).glob("*.glb")):
            metrics[p.stem] = inspect_glb_metrics(p)

    # 1. Manifest
    manifest_path = REPO / "data" / "landmark_models_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["updated"] = "2026-12-22"
    for group in ("landmarks", "specials"):
        for lid, entry in manifest.get(group, {}).items():
            if lid in metrics:
                tris, size_kb = metrics[lid]
                entry["tris"] = tris
                entry["sizeKB"] = size_kb
                if lid in ALL_69_IDS:
                    entry["version"] = max(int(entry.get("version", 2)), 3)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. Production tracker
    tracker_path = REPO / "data" / "model_production_tracker.json"
    tracker = json.loads(tracker_path.read_text(encoding="utf-8"))
    tracker["meta"]["updated"] = "2026-12-22"
    name_map: dict[str, str] = {}
    for m_entry in tracker.get("models", []):
        lid = m_entry["id"]
        name_map[lid] = sanitize_display_text(m_entry.get("name", lid))
        if lid in metrics:
            tris, size_kb = metrics[lid]
            m_entry["tris"] = tris
            m_entry["sizeKB"] = size_kb
        rc = count_refs(lid)
        if rc > 0:
            m_entry["refCount"] = rc
            m_entry["hasReference"] = rc >= 2
        if lid in ALL_69_IDS:
            m_entry["reviewedAgainstPhoto"] = True
            m_entry["previewUrl"] = f"art/previews/landmarks/{lid}.png"
    tracker_path.write_text(json.dumps(tracker, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 3. Asset licenses (clear stale Sketchfab claims on 41 rebuilt M1 D2–4 + M2 procedural models)
    lic_path = REPO / "data" / "asset_licenses.json"
    licenses = json.loads(lic_path.read_text(encoding="utf-8"))
    licenses["updated"] = "2026-12-22"
    updated_lic = 0
    for item in licenses.get("assets", []):
        rel = item.get("file", "")
        if not rel.startswith(("public/models/landmarks/", "public/models/specials/")):
            continue
        lid = Path(rel).stem
        if lid in PURE_PROCEDURAL_41:
            script_rel, stage_label = PURE_PROCEDURAL_41[lid]
            label = name_map.get(lid, lid)
            item["source"] = f"tu-ve ({script_rel})"
            item["author"] = "Nhóm dự án Việt Nam Du Ký AR"
            item["license"] = "Internal-Project (Blender 5.1.2)"
            item["attribution"] = f"Nhóm dự án Việt Nam Du Ký AR · Tham chiếu hình khối {label} (ảnh thực tế từ Wikimedia Commons / nguồn tham chiếu)"
            item["commercialOk"] = True
            item["note"] = f"Dựng lại 22/12/2026 ({stage_label}) bằng mã Blender 5.1.2 bám sát ảnh thật, không dùng prop Sketchfab, tách CORE_MAIN / ENV_SURROUND."
            updated_lic += 1
        elif lid in M3_IDS and "da_nang_l1" != lid:
            # Mức 3 giữ nguyên thông tin nguồn hiện có (prop Sketchfab hoặc nội bộ)
            pass
    lic_path.write_text(json.dumps(licenses, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    reviewed = sum(1 for x in tracker["models"] if x.get("reviewedAgainstPhoto"))
    print(f"[sync_m1_m3_metadata] Synced metrics={len(metrics)}, 69 rebuilt IDs reviewedAgainstPhoto (total reviewed={reviewed}), procedural licenses updated={updated_lic}")


if __name__ == "__main__":
    main()
