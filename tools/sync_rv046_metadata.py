"""
Đồng bộ data/landmark_models_manifest.json, data/model_production_tracker.json và
data/asset_licenses.json sau khi hoàn tất RV-046 (12 khối kiến trúc Mục 2 + 12 thư mục ảnh Mục 3).
Giữ nguyên bản ghi tượng Quan Âm `da_nang_l2` do Claude dựng 23/12/2026.
"""
from __future__ import annotations

import json
import struct
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

REBUILT_12 = {
    "dong_thap_l3": ("scripts/blender/build_batch6_mekong_delta.py", "Sửa RV-046 (23/12/2026): mái 9 cánh sen úp thấp, lăng đá granit xanh & quảng trường."),
    "dak_lak_l3": ("scripts/blender/build_arch_scenes_m1_d4.py", "Sửa RV-046 (23/12/2026): mái vòm uốn cong nhà dài 5 nếp + sống mái võng yên ngựa."),
    "lang_son_l3": ("scripts/blender/build_batch3b_northeast.py", "Sửa RV-046 (23/12/2026): Cổng Quốc Môn ngang xám trắng trên trụ V, mái giữa đỏ nhọn, 11 ô tròn & 3 đồi đá tự nhiên."),
    "ha_noi_l3": (None, "Sửa RV-046 (23/12/2026): Tháp Rùa Sketchfab CC BY 4.0 chuẩn hóa --albedo-lift 0.85 làm sáng tông đá xám trắng + đế Hồ Hoàn Kiếm & Cầu Thê Húc."),
    "ninh_binh_l1": (None, "Sửa RV-046 (23/12/2026): Tháp Phổ Minh 13 tầng gạch đá xám sẫm cổ kính + hàng cau/cọ (prop_tropical_plants CC BY 4.0)."),
    "son_la_l1": (None, "Sửa RV-046 (23/12/2026): Cầu Pá Uôn mở rộng lòng hồ và nâng lên 5 trụ chữ H cao + đá tảng (prop_rocks_pack CC BY 4.0)."),
    "can_tho_l3": ("scripts/blender/build_arch_scenes_m1_d3.py", "Sửa RV-046 (23/12/2026): Chợ nổi Cái Răng bổ sung Cầu đi bộ Ninh Kiều cong chữ S có 2 tháp sen vàng phát sáng."),
    "thanh_hoa_l3": (None, "Sửa RV-046 (23/12/2026): Cổng Nam Thành Nhà Hồ bỏ mảng cỏ rời trên nóc + giữ khối đá tảng (prop_rocks_pack CC BY 4.0)."),
    "bac_ninh_l1": (None, "Sửa RV-046 (23/12/2026): Chùa Vĩnh Nghiêm đổi sang ngói âm dương đỏ nâu tex_vt_ngoi + S.gable_roof cho 2 chái sâu."),
    "phu_tho_l3": (None, "Sửa RV-046 (23/12/2026): Đền Hùng gán vân đá chạm trổ, bảng đối tối, phù điêu vòm & mái ngói sẫm chống trắng trơn."),
    "vinh_long_l2": ("scripts/blender/build_arch_scenes_m1_d2.py", "Sửa RV-046 (23/12/2026): Chùa Âng Trà Vinh bổ sung đầu hồi chạm hoa văn Khmer tex_khmer_gable_ang."),
    "ca_mau_l3": ("scripts/blender/build_arch_scenes_m1_d2.py", "Sửa RV-046 (23/12/2026): Chùa Xiêm Cán bổ sung đầu hồi chạm vàng rực tex_khmer_gable_xc."),
}

REF_FIXED_12 = {
    "cuc_tay",
    "nghe_an_l3",
    "gia_lai_l3",
    "phu_tho_l1",
    "lam_dong_l2",
    "tuyen_quang_l3",
    "an_giang_l2",
    "thai_nguyen_l1",
    "hue_l2",
    "son_la_l1",
    "lang_son_l1",
    "da_nang_l1",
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
            if prim.get("mode", 4) != 4:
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


def main() -> None:
    metrics: dict[str, tuple[int, float]] = {}
    for sub in ("landmarks", "specials"):
        for p in sorted((REPO / "public" / "models" / sub).glob("*.glb")):
            metrics[p.stem] = inspect_glb_metrics(p)

    # 1. Manifest
    manifest_path = REPO / "data" / "landmark_models_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["updated"] = "2026-12-23"
    for group in ("landmarks", "specials"):
        for lid, entry in manifest.get(group, {}).items():
            if lid in metrics:
                tris, size_kb = metrics[lid]
                entry["tris"] = tris
                entry["sizeKB"] = size_kb
                if lid in REBUILT_12:
                    entry["version"] = max(int(entry.get("version", 2)), 3)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. Tracker
    tracker_path = REPO / "data" / "model_production_tracker.json"
    tracker = json.loads(tracker_path.read_text(encoding="utf-8"))
    tracker["meta"]["updated"] = "2026-12-23"
    for m_entry in tracker.get("models", []):
        lid = m_entry["id"]
        if lid in metrics:
            tris, size_kb = metrics[lid]
            m_entry["tris"] = tris
            m_entry["sizeKB"] = size_kb
        rc = count_refs(lid)
        if rc > 0:
            m_entry["refCount"] = rc
            m_entry["hasReference"] = rc >= 2
        if lid in REBUILT_12:
            m_entry["reviewedAgainstPhoto"] = True
            m_entry["previewUrl"] = f"art/previews/landmarks/{lid}.png"
    tracker_path.write_text(json.dumps(tracker, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 3. Asset licenses (update 12 rebuilt entries cleanly; leave Claude's da_nang_l2 intact)
    lic_path = REPO / "data" / "asset_licenses.json"
    licenses = json.loads(lic_path.read_text(encoding="utf-8"))
    licenses["updated"] = "2026-12-23"
    for item in licenses.get("assets", []):
        rel = item.get("file", "")
        if not rel.startswith(("public/models/landmarks/", "public/models/specials/")):
            continue
        lid = Path(rel).stem
        if lid in REBUILT_12:
            script_rel, note = REBUILT_12[lid]
            if script_rel is not None:
                item["source"] = f"tu-ve ({script_rel})"
                item["author"] = "Nhóm dự án Việt Nam Du Ký AR"
                item["license"] = "Internal-Project (Blender 5.1.2)"
                item["commercialOk"] = True
            item["note"] = note
    lic_path.write_text(json.dumps(licenses, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    reviewed = sum(1 for x in tracker["models"] if x.get("reviewedAgainstPhoto"))
    print(f"[sync_rv046_metadata] OK metrics={len(metrics)}, reviewedAgainstPhoto={reviewed}/110")


if __name__ == "__main__":
    main()
