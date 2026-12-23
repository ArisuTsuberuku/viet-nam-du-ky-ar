"""
Dựng 8 mô hình công trình chạy thử Đợt 1 chất lượng cao, bám sát ảnh thật Wikimedia Commons:
  1. public/models/specials/cuc_bac.glb     — Cột Cờ Lũng Cú (Điểm Cực Bắc)
  2. public/models/landmarks/ha_noi_l1.glb  — Chùa Một Cột (Liên Hoa Đài)
  3. public/models/landmarks/ha_noi_l2.glb  — Khuê Văn Các (Văn Miếu)
  4. public/models/landmarks/ha_noi_l3.glb  — Tháp Rùa & Cầu Thê Húc (Hồ Hoàn Kiếm)
  5. public/models/landmarks/da_nang_l2.glb — Chùa Linh Ứng & Phật Bà Sơn Trà
  6. public/models/landmarks/da_nang_l3.glb — Chùa Cầu Hội An (Lai Viễn Kiều)
  7. public/models/landmarks/tp_hcm_l1.glb  — Chợ Bến Thành (Cửa Nam & Tháp Đồng Hồ)
  8. public/models/landmarks/tp_hcm_l3.glb  — Tòa Tháp Landmark 81 (25 ống bó tre)

Quy ước hệ trục & kích thước (khớp Hốc Lồng Kính):
  - Trong Blender: -Y là mặt chính diện (export Y-up -> +Z), +Z là trục đứng lên, đáy tại Z = 0.0.
  - Kích thước tối đa: W <= 1.64, D <= 1.34, H <= 1.50.

Chạy bằng Blender 5.1.2 (MSI):
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" -b -P scripts/blender/build_batch1_pilot.py
"""
from __future__ import annotations

import math
import os
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parent.parent
OUT_LANDMARKS = REPO_ROOT / "public" / "models" / "landmarks"
OUT_SPECIALS = REPO_ROOT / "public" / "models" / "specials"
TMP_TEX_DIR = REPO_ROOT / "art" / "tmp_tex"
RAW_STATUE_GLB = REPO_ROOT / "art" / "raw_3d" / "da_nang_l2_statue_raw.glb"

if str(THIS_DIR) not in os.sys.path:
    os.sys.path.insert(0, str(THIS_DIR))

from lib_diorama import (
    apply_smooth_diorama,
    clear_scene,
    create_box,
    create_cylinder,
    create_empty,
    create_torus_ring,
    link_to_parent,
    make_pbr_mat,
)
from kitbash_vn_arch import (
    create_arched_wall_panel,
    create_balustrade_segment,
    create_crisp_arched_wall,
    create_crisp_box,
    create_curved_lotus_petal,
    create_foliage_tree,
    create_lotus_pond,
    create_stepped_stairs,
    create_straight_hip_roof,
    create_uv_box,
    create_uv_disc,
    create_vn_curved_roof,
    create_waving_flag,
    make_group,
    make_textured_pbr_mat,
)


def export_clean_glb(out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    for max_dim, qual in [(512, 82), (384, 72), (256, 65)]:
        for img in bpy.data.images:
            w, h = img.size[0], img.size[1]
            if w > max_dim or h > max_dim:
                sc = float(max_dim) / max(w, h)
                img.scale(max(64, int(w * sc)), max(64, int(h * sc)))
            try:
                img.pack()
            except Exception:
                pass

        bpy.ops.export_scene.gltf(
            filepath=str(out_path.resolve()),
            export_format="GLB",
            export_yup=True,
            export_apply=True,
            export_image_format="WEBP",
            export_image_quality=qual,
        )
        size_kb = out_path.stat().st_size / 1024.0
        if size_kb <= 420.0:
            break
    print(f"[build_batch1_pilot] OK -> {out_path.name} ({out_path.stat().st_size / 1024:.1f} KB)")


def common_mats():
    return {
        "stone": make_pbr_mat("MAT_STONE_GRANITE", (0.58, 0.58, 0.57, 1.0), roughness=0.74),
        "stone_dark": make_pbr_mat("MAT_STONE_DARK", (0.32, 0.34, 0.36, 1.0), roughness=0.80),
        "plaster_white": make_pbr_mat("MAT_PLASTER_WHITE", (0.86, 0.85, 0.82, 1.0), roughness=0.70),
        "cream": make_pbr_mat("MAT_CREAM_WALL", (0.87, 0.76, 0.53, 1.0), roughness=0.64),
        "wood_dark": make_pbr_mat("MAT_WOOD_IRON", (0.24, 0.14, 0.08, 1.0), roughness=0.52),
        "wood_red": make_pbr_mat("MAT_WOOD_LACQUER", (0.68, 0.11, 0.10, 1.0), roughness=0.38),
        "brick": make_pbr_mat("MAT_TERRACOTTA", (0.62, 0.21, 0.14, 1.0), roughness=0.64),
        "bronze_dark": make_pbr_mat("MAT_BRONZE_DARK", (0.36, 0.24, 0.12, 1.0), roughness=0.42, metallic=0.75),
        "roof_tiles": make_textured_pbr_mat("MAT_VN_ROOF_TILES", TMP_TEX_DIR / "vn_roof_tiles.png", roughness=0.60),
        "roof_green": make_pbr_mat("MAT_ROOF_GLAZED_GREEN", (0.14, 0.42, 0.30, 1.0), roughness=0.35),
        "ridge_white": make_pbr_mat("MAT_RIDGE_STUCCO", (0.84, 0.83, 0.80, 1.0), roughness=0.68),
        "grass": make_pbr_mat("MAT_GRASS_HILL", (0.24, 0.50, 0.20, 1.0), roughness=0.85),
        "leaf": make_pbr_mat("MAT_TREE_FOLIAGE", (0.17, 0.44, 0.18, 1.0), roughness=0.78),
        "water_jade": make_pbr_mat("MAT_WATER_JADE", (0.12, 0.42, 0.40, 1.0), roughness=0.10, metallic=0.12),
        "water_sea": make_pbr_mat("MAT_WATER_SEA", (0.10, 0.50, 0.62, 1.0), roughness=0.14, metallic=0.10),
        "lotus_pink": make_pbr_mat("MAT_LOTUS_PETAL", (0.94, 0.48, 0.64, 1.0), roughness=0.45),
        "gold": make_pbr_mat("MAT_GOLD", (0.94, 0.74, 0.18, 1.0), roughness=0.28, metallic=0.85),
        "steel": make_pbr_mat("MAT_STEEL_POLE", (0.76, 0.80, 0.85, 1.0), roughness=0.24, metallic=0.88),
        "dark_void": make_pbr_mat("MAT_INTERIOR_DARK", (0.06, 0.05, 0.05, 1.0), roughness=0.92),
        "led_warm": make_pbr_mat("MAT_LED_WARM", (1.0, 0.82, 0.36, 1.0), roughness=0.25, emission=(1.0, 0.78, 0.30, 1.0), emission_strength=1.4),
        "sky_led": make_pbr_mat("MAT_SKY_LED", (1.0, 0.88, 0.56, 1.0), roughness=0.20, emission=(1.0, 0.84, 0.44, 1.0), emission_strength=1.6),
        "beacon_red": make_pbr_mat("MAT_BEACON_RED", (0.95, 0.15, 0.15, 1.0), roughness=0.25, emission=(0.95, 0.15, 0.15, 1.0), emission_strength=1.6),
        "pink_wall": make_pbr_mat("MAT_HOIAN_PINK", (0.72, 0.44, 0.41, 1.0), roughness=0.74),
        "cobble_bank": make_pbr_mat("MAT_COBBLE_BANK", (0.46, 0.44, 0.40, 1.0), roughness=0.82),
    }


# ---------------------------------------------------------------------------
# 1. CỘT CỜ LŨNG CÚ (cuc_bac.glb)
# ---------------------------------------------------------------------------
def build_cuc_bac():
    clear_scene()
    m = common_mats()
    m["flag_vn"] = make_textured_pbr_mat("MAT_FLAG_VN", TMP_TEX_DIR / "vn_flag_2x3.png", roughness=0.55)
    m["drum_panel"] = make_textured_pbr_mat("MAT_BRONZE_DRUM_PANEL", TMP_TEX_DIR / "bronze_drum_panel.png", roughness=0.35, metallic=0.75)

    root = create_empty("ROOT_CUC_BAC", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    # Đồi núi Rồng phân tầng (đáy Z=0.0) -> ENV_SURROUND để bản đồ chỉ lấy đài & cột cờ chính
    create_cylinder("BaseHill_0", 0.74, 0.66, 0.11, 16, (0, 0, 0.055), mat=m["grass"], parent=env, bevel=0.015)
    create_cylinder("BaseHill_1", 0.60, 0.52, 0.10, 12, (0, 0.02, 0.15), mat=m["stone_dark"], parent=env, bevel=0.012)

    # Sân bát giác đỉnh núi + lan can đá (CORE_MAIN)
    create_cylinder("OctPlatform", 0.48, 0.46, 0.08, 8, (0, 0.02, 0.24), mat=m["stone"], parent=core, bevel=0.010)
    for i in range(8):
        ang = math.radians(i * 45 + 22.5)
        px = math.cos(ang) * 0.42
        py = 0.02 + math.sin(ang) * 0.42
        create_box(f"PlatPost_{i}", (0.04, 0.04, 0.085), (px, py, 0.31), mat=m["stone"], parent=core, bevel=0.005)
        if i % 2 == 0:
            create_cylinder(f"Lamp_{i}", 0.022, 0.022, 0.032, 8, (px, py, 0.365), mat=m["led_warm"], parent=core, bevel=0.005)

    # Bậc thang đá leo lên sân bát giác từ hướng -Y (ENV_SURROUND)
    create_stepped_stairs("MountainStairs", 0.20, 0.38, 0.23, steps=9, location=(0, -0.44, 0.02), mat_step=m["stone"], mat_wall=m["stone_dark"], with_posts=False, parent=env)

    # Bệ tháp bát giác vát + Tầng trống đồng 8 mặt (vành đồng sẫm đúng ảnh ref_01)
    create_cylinder("TowerFoot", 0.30, 0.23, 0.12, 8, (0, 0.02, 0.34), mat=m["stone"], parent=core, bevel=0.010)
    create_cylinder("DrumBase", 0.21, 0.20, 0.11, 8, (0, 0.02, 0.45), mat=m["bronze_dark"], parent=core, bevel=0.008)
    for i in range(8):
        ang = math.radians(i * 45)
        rx = math.sin(ang) * 0.198
        ry = 0.02 - math.cos(ang) * 0.198
        create_uv_disc(
            f"DrumMedallion_{i}",
            0.048,
            0.022,
            16,
            (rx, ry, 0.455),
            rotation=(math.radians(90), 0, ang),
            mat=m["drum_panel"],
            parent=core,
        )

    # Thân tháp bát giác cao + khe cửa sổ đứng 3 tầng trên 4 mặt chính
    create_cylinder("TowerShaft", 0.145, 0.115, 0.54, 8, (0, 0.02, 0.77), mat=m["stone"], parent=core, bevel=0.008)
    for ang_deg in (0, 90, 180, 270):
        ang = math.radians(ang_deg)
        for z_slit in (0.61, 0.77, 0.92):
            sx = math.sin(ang) * 0.124
            sy = 0.02 - math.cos(ang) * 0.124
            create_box(f"Slit_{ang_deg}_{z_slit:.2f}", (0.028, 0.024, 0.095), (sx, sy, z_slit), rotation=(0, 0, ang), mat=m["dark_void"], parent=core, bevel=0.0)

    # Đài vọng cảnh đỉnh tháp + lan can thép mảnh
    create_cylinder("TopBalcony", 0.185, 0.17, 0.045, 16, (0, 0.02, 1.06), mat=m["stone_dark"], parent=core, bevel=0.006)
    create_cylinder("BalconyRing", 0.178, 0.178, 0.015, 18, (0, 0.02, 1.135), mat=m["steel"], parent=core, bevel=0.0)
    for i in range(12):
        a = i * 2 * math.pi / 12
        create_cylinder(f"RailP_{i}", 0.006, 0.006, 0.06, 6, (math.cos(a) * 0.172, 0.02 + math.sin(a) * 0.172, 1.11), mat=m["steel"], parent=core, bevel=0.0)

    # Cán cờ inox cao & Lá cờ đỏ sao vàng bay phấp phới
    create_cylinder("FlagMastBase", 0.045, 0.032, 0.05, 12, (0, 0.02, 1.105), mat=m["stone"], parent=core, bevel=0.005)
    create_cylinder("FlagPole", 0.013, 0.008, 0.38, 10, (0, 0.02, 1.31), mat=m["steel"], parent=core, bevel=0.0)
    create_cylinder("PoleFinial", 0.018, 0.004, 0.03, 8, (0, 0.02, 1.505), mat=m["gold"], parent=core, bevel=0.0)
    create_waving_flag("VietnamFlag", 0.38, 0.253, location=(0.010, 0.02, 1.355), mat=m["flag_vn"], parent=core)

    # Cây xanh sườn núi Rồng (ENV_SURROUND)
    for idx, (tx, ty, tz, s) in enumerate([(-0.56, 0.28, 0.10, 1.0), (0.54, 0.22, 0.10, 0.9), (-0.48, -0.32, 0.08, 0.8), (0.46, -0.28, 0.08, 0.85)]):
        create_foliage_tree(f"HillTree_{idx}", 0.12 * s, 0.095 * s, (tx, ty, tz), m["wood_dark"], m["leaf"], parent=env, seed=30 + idx)

    export_clean_glb(OUT_SPECIALS / "cuc_bac.glb")


# ---------------------------------------------------------------------------
# 2. CHÙA MỘT CỘT — LIÊN HOA ĐÀI (ha_noi_l1.glb)
# ---------------------------------------------------------------------------
def build_ha_noi_l1():
    clear_scene()
    m = common_mats()
    root = create_empty("ROOT_HA_NOI_L1", (0, 0, 0))

    # Hồ Linh Chiểu kè đá + mặt nước + lá & hoa sen (Z = 0..0.14)
    create_box("PlinthBase", (1.44, 1.24, 0.04), (0, 0, 0.02), mat=m["stone_dark"], parent=root, bevel=0.008)
    create_lotus_pond("LinhChieuPond", 1.38, 1.18, 0.13, m["water_jade"], m["stone"], m["leaf"], m["lotus_pink"], parent=root, seed=19)

    # Trụ đá 2 khúc giữa hồ
    create_cylinder("PillarLower", 0.088, 0.084, 0.24, 16, (0, 0.06, 0.21), mat=m["stone"], parent=root, bevel=0.008)
    create_cylinder("PillarCollar", 0.096, 0.096, 0.03, 16, (0, 0.06, 0.33), mat=m["stone_dark"], parent=root, bevel=0.005)
    create_cylinder("PillarUpper", 0.080, 0.078, 0.22, 16, (0, 0.06, 0.44), mat=m["stone"], parent=root, bevel=0.008)

    # Hệ 8 thanh rường gỗ lim chống xiên tỏa như cánh sen (dưới sàn chùa)
    for i in range(8):
        ang = math.radians(i * 45)
        bx = math.cos(ang) * 0.18
        by = 0.06 + math.sin(ang) * 0.18
        tilt = math.radians(42)
        rot_z = ang + math.pi * 0.5
        create_box(
            f"LotusStrut_{i}",
            (0.036, 0.044, 0.32),
            (bx, by, 0.42),
            rotation=(tilt * math.cos(rot_z), tilt * math.sin(rot_z), ang),
            mat=m["wood_dark"],
            parent=root,
            bevel=0.004,
        )
    # Dầm ngang chữ thập đỡ sàn gỗ
    create_box("UnderBeamX", (0.72, 0.06, 0.05), (0, 0.06, 0.515), mat=m["wood_dark"], parent=root, bevel=0.005)
    create_box("UnderBeamY", (0.06, 0.72, 0.05), (0, 0.06, 0.515), mat=m["wood_dark"], parent=root, bevel=0.005)

    # Sàn gỗ vuông & lan can con tiện 4 phía
    create_box("SanctuaryFloor", (0.74, 0.74, 0.04), (0, 0.06, 0.56), mat=m["wood_dark"], parent=root, bevel=0.006)
    for label, lx, ly, rot_z in [
        ("N", 0, 0.06 + 0.34, 0),
        ("W", -0.34, 0.06, math.pi / 2),
        ("E", 0.34, 0.06, math.pi / 2),
    ]:
        create_balustrade_segment(f"Rail_{label}", 0.66, 0.11, 7, (lx, ly, 0.58), (0, 0, rot_z), m["wood_dark"], parent=root)
    # Lan can mặt trước chừa khoảng cầu thang ở bên trái (như ảnh ref_01)
    create_balustrade_segment("Rail_FrontRight", 0.36, 0.11, 4, (0.16, 0.06 - 0.34, 0.58), (0, 0, 0), m["wood_dark"], parent=root)

    # Cầu thang gạch 11 bậc dẫn từ sân trước lên cửa chùa + 2 cột búp sen
    create_stepped_stairs(
        "PagodaStairs",
        0.24,
        0.38,
        0.44,
        steps=10,
        location=(-0.18, -0.42, 0.12),
        mat_step=m["stone_dark"],
        mat_wall=m["stone"],
        mat_finial=m["stone"],
        parent=root,
    )

    # Khung điện thờ gỗ sơn son & 4 cột gỗ + đèn lồng nhỏ dưới hiên
    create_box("ShrineCore", (0.48, 0.48, 0.30), (0, 0.06, 0.73), mat=m["wood_dark"], parent=root, bevel=0.008)
    create_box("ShrineDoor", (0.24, 0.03, 0.24), (0, 0.06 - 0.24, 0.70), mat=m["wood_red"], parent=root, bevel=0.005)
    create_box("AltarGlow", (0.12, 0.02, 0.12), (0, 0.06 - 0.25, 0.71), mat=m["gold"], parent=root, bevel=0.004)
    for sx in (-0.28, 0.28):
        for sy in (-0.22, 0.34):
            create_cylinder(f"Col_{sx}_{sy}", 0.022, 0.020, 0.31, 8, (sx, sy, 0.73), mat=m["wood_dark"], parent=root, bevel=0.003)
    for lx in (-0.24, 0.24):
        create_cylinder(f"Lantern_{lx}", 0.024, 0.018, 0.055, 8, (lx, -0.25, 0.80), mat=m["led_warm"], parent=root, bevel=0.005)

    # Mái ngói cong 4 phía đầu đao vút & Lưỡng long chầu nguyệt
    create_vn_curved_roof(
        "PagodaRoof",
        width=1.02,
        depth=1.02,
        height=0.33,
        location=(0, 0.06, 0.87),
        curve_dip=0.28,
        corner_upturn=0.11,
        ridge_ratio=0.34,
        tile_ribs=10,
        mat_roof=m["roof_tiles"],
        mat_ridge=m["ridge_white"],
        mat_gold=m["gold"],
        add_dragons=True,
        parent=root,
    )

    # Hai cây xanh góc sân sau hồ
    create_foliage_tree("TreeL", 0.22, 0.13, (-0.56, 0.44, 0.12), m["wood_dark"], m["leaf"], parent=root, seed=5)
    create_foliage_tree("TreeR", 0.20, 0.12, (0.56, 0.42, 0.12), m["wood_dark"], m["leaf"], parent=root, seed=9)

    export_clean_glb(OUT_LANDMARKS / "ha_noi_l1.glb")


# ---------------------------------------------------------------------------
# 3. KHUÊ VĂN CÁC — VĂN MIẾU QUỐC TỬ GIÁM (ha_noi_l2.glb)
# ---------------------------------------------------------------------------
def build_ha_noi_l2():
    from build_arch_scenes_m1 import build_ha_noi_l2 as _build
    return _build()


# ---------------------------------------------------------------------------
# 4. THÁP RÙA & CẦU THÊ HÚC — HỒ HOÀN KIẾM (ha_noi_l3.glb)
# ---------------------------------------------------------------------------
def build_ha_noi_l3():
    clear_scene()
    m = common_mats()
    m["aged_stone"] = make_textured_pbr_mat("MAT_AGED_STONE", TMP_TEX_DIR / "aged_stone_moss.png", roughness=0.78)
    m["the_huc_plaque"] = make_textured_pbr_mat("MAT_PLAQUE_THEHUC", TMP_TEX_DIR / "plaque_the_huc.png", roughness=0.35)
    root = create_empty("ROOT_HA_NOI_L3", (0, 0, 0))

    # Hồ Hoàn Kiếm mặt nước xanh lục bảo + bờ kè đá
    create_box("LakeBed", (1.58, 1.24, 0.04), (0, 0, 0.02), mat=m["stone_dark"], parent=root, bevel=0.008)
    create_box("LakeWater", (1.50, 1.16, 0.03), (0, 0, 0.045), mat=m["water_jade"], parent=root, bevel=0.004)
    # Bờ đất bên trái đón đầu Cầu Thê Húc
    create_box("WestBank", (0.28, 0.62, 0.10), (-0.68, -0.26, 0.06), mat=m["grass"], parent=root, bevel=0.012)
    create_foliage_tree("WillowL", 0.18, 0.11, (-0.66, -0.44, 0.10), m["wood_dark"], m["leaf"], parent=root, seed=41)
    create_foliage_tree("WillowN", 0.20, 0.12, (-0.62, 0.36, 0.06), m["wood_dark"], m["leaf"], parent=root, seed=42)

    # Gò Rùa (đảo cỏ phía phải X=+0.28, Y=+0.08) + bậc đá thấp trước tháp (không trụ chắn vòm)
    tx, ty = 0.28, 0.08
    create_cylinder("TurtleIsland", 0.42, 0.39, 0.08, 18, (tx, ty, 0.065), mat=m["grass"], parent=root, bevel=0.012)
    create_cylinder("TurtleIslandRim", 0.43, 0.43, 0.04, 18, (tx, ty, 0.045), mat=m["stone_dark"], parent=root, bevel=0.006)
    create_stepped_stairs("IslandSteps", 0.14, 0.09, 0.055, steps=3, location=(tx, ty - 0.26, 0.075), mat_step=m["stone"], with_walls=False, parent=root)

    # THÁP RÙA ĐÚNG TỶ LỆ 4 TẦNG VÒM NHỌN (căn tại tx, ty)
    def build_tower_tier(tag: str, w: float, d: float, h: float, z0: float, arch_front: int, arch_side: int, shape: str = "pointed"):
        t_wall = 0.048
        # Lõi tối bên trong để tạo chiều sâu vòm rỗng
        create_box(f"{tag}_Core", (w - t_wall * 2.1, d - t_wall * 2.1, h * 0.94), (tx, ty, z0 + h * 0.47), mat=m["dark_void"], parent=root, bevel=0.0)
        # Mặt trước (-Y) & Mặt sau (+Y)
        create_arched_wall_panel(f"{tag}_F", w, t_wall, h, arch_front, shape, 0.74, 0.64, (tx, ty - d * 0.5 + t_wall * 0.5, z0), (0, 0, 0), m["aged_stone"], parent=root)
        create_arched_wall_panel(f"{tag}_B", w, t_wall, h, arch_front, shape, 0.74, 0.64, (tx, ty + d * 0.5 - t_wall * 0.5, z0), (0, 0, math.pi), m["aged_stone"], parent=root)
        # Mặt trái (-X) & Mặt phải (+X)
        create_arched_wall_panel(f"{tag}_L", d, t_wall, h, arch_side, shape, 0.74, 0.64, (tx - w * 0.5 + t_wall * 0.5, ty, z0), (0, 0, -math.pi / 2), m["aged_stone"], parent=root)
        create_arched_wall_panel(f"{tag}_R", d, t_wall, h, arch_side, shape, 0.74, 0.64, (tx + w * 0.5 - t_wall * 0.5, ty, z0), (0, 0, math.pi / 2), m["aged_stone"], parent=root)
        # Sàn diềm + lan can tường rào đá trên nóc tầng
        create_box(f"{tag}_Cornice", (w + 0.05, d + 0.05, 0.032), (tx, ty, z0 + h + 0.016), mat=m["stone"], parent=root, bevel=0.005)
        for sx in (-w * 0.5, 0.0, w * 0.5):
            for sy in (-d * 0.5, d * 0.5):
                create_box(f"{tag}_P_{sx:.2f}_{sy:.2f}", (0.032, 0.032, 0.065), (tx + sx, ty + sy, z0 + h + 0.045), mat=m["aged_stone"], parent=root, bevel=0.003)

    # Tầng 1 (3 vòm nhọn x 2 vòm nhọn), Tầng 2 (3 x 2 thu gọn), Tầng 3 (1 vòm tròn)
    create_box("TurtleBaseSlab", (0.64, 0.50, 0.04), (tx, ty, 0.115), mat=m["stone"], parent=root, bevel=0.006)
    build_tower_tier("TT1", 0.58, 0.44, 0.28, 0.135, arch_front=3, arch_side=2, shape="pointed")
    build_tower_tier("TT2", 0.46, 0.34, 0.22, 0.445, arch_front=3, arch_side=2, shape="pointed")
    build_tower_tier("TT3", 0.30, 0.22, 0.15, 0.695, arch_front=1, arch_side=1, shape="round")

    # Tầng 4: Cổ lầu nhỏ trên đỉnh & mái ngói cong rồng chầu
    create_box("TT4_Neck", (0.20, 0.16, 0.08), (tx, ty, 0.90), mat=m["aged_stone"], parent=root, bevel=0.004)
    create_vn_curved_roof(
        "TurtleTopRoof",
        width=0.34,
        depth=0.28,
        height=0.14,
        location=(tx, ty, 0.94),
        curve_dip=0.25,
        corner_upturn=0.045,
        ridge_ratio=0.36,
        tile_ribs=6,
        mat_roof=m["roof_tiles"],
        mat_ridge=m["ridge_white"],
        mat_gold=m["gold"],
        add_dragons=True,
        parent=root,
    )

    # CẦU THÊ HÚC ĐỎ SON UỐN CONG HÌNH CON TÔM (dài hơn, 7 nhịp trụ rõ nét tới gần đảo Rùa)
    bx0, bx1 = -0.66, 0.04
    by_center = -0.30
    segs = 14
    bridge_w = 0.14
    for i in range(segs):
        t0 = i / segs
        t1 = (i + 1) / segs
        tm = (t0 + t1) * 0.5
        xm = bx0 + tm * (bx1 - bx0)
        seg_len = (bx1 - bx0) / segs
        arch_z = 0.11 + 0.095 * math.sin(tm * math.pi)
        slope_ang = math.atan2(
            0.095 * math.pi * math.cos(tm * math.pi) / (bx1 - bx0),
            1.0,
        )
        # Mặt cầu gỗ đỏ
        create_box(f"BridgeDeck_{i}", (seg_len * 1.08, bridge_w, 0.026), (xm, by_center, arch_z), rotation=(0, -slope_ang, 0), mat=m["wood_red"], parent=root, bevel=0.004)
        # Thành lan can 2 bên
        for sy in (-bridge_w * 0.48, bridge_w * 0.48):
            create_box(f"BridgeRail_{i}_{sy:.2f}", (seg_len * 1.08, 0.016, 0.055), (xm, by_center + sy, arch_z + 0.036), rotation=(0, -slope_ang, 0), mat=m["wood_red"], parent=root, bevel=0.003)
        # Cặp cọc chân cầu nghiêng xuống hồ kèm cổ đá trắng (giống ảnh ref_01)
        if i % 2 == 1:
            for sy in (-bridge_w * 0.44, bridge_w * 0.44):
                create_cylinder(f"BridgePile_{i}_{sy:.2f}", 0.012, 0.010, arch_z - 0.02, 6, (xm, by_center + sy, (arch_z + 0.04) * 0.5), rotation=(sy * 0.35, 0, 0), mat=m["wood_red"], parent=root, bevel=0.0)
                create_cylinder(f"PileCollar_{i}_{sy:.2f}", 0.015, 0.014, 0.025, 6, (xm, by_center + sy, 0.055), mat=m["plaster_white"], parent=root, bevel=0.0)

    # Biển chữ "THÊ HÚC KIỀU" gắn giữa thành cầu phía trước
    create_uv_box("TheHucPlaque", (0.14, 0.018, 0.045), ((bx0 + bx1) * 0.5, by_center - bridge_w * 0.50, 0.238), mat=m["the_huc_plaque"], parent=root)

    export_clean_glb(OUT_LANDMARKS / "ha_noi_l3.glb")


# ---------------------------------------------------------------------------
# 5. CHÙA CẦU HỘI AN — LAI VIỄN KIỀU (da_nang_l3.glb)
# ---------------------------------------------------------------------------
def build_da_nang_l3():
    clear_scene()
    m = common_mats()
    m["chua_cau_plaque"] = make_textured_pbr_mat("MAT_PLAQUE_CHUACAU", TMP_TEX_DIR / "plaque_chua_cau.png", roughness=0.35)
    m["hoian_roof"] = make_textured_pbr_mat("MAT_HOIAN_TILED_ROOF", TMP_TEX_DIR / "hoian_tiled_roof.png", roughness=0.64)
    m["hoian_pink"] = make_textured_pbr_mat("MAT_HOIAN_PINK_WALL", TMP_TEX_DIR / "hoian_pink_plaster.png", roughness=0.78)
    m["hoian_stone"] = make_textured_pbr_mat("MAT_HOIAN_ASHLAR", TMP_TEX_DIR / "hoian_ashlar_stone.png", roughness=0.82)
    m["porcelain_blue"] = make_pbr_mat("MAT_PORCELAIN_BLUE", (0.36, 0.48, 0.76, 1.0), roughness=0.38)
    m["lime_white"] = make_pbr_mat("MAT_LIME_WHITE", (0.86, 0.85, 0.81, 1.0), roughness=0.72)

    root = create_empty("ROOT_DA_NANG_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    # Kênh nước Hoài Giang & bờ kè đá cuội thoai thoải thấp hơn mặt cầu (tránh khối bê tông thô) -> ENV_SURROUND
    create_crisp_box("CanalBed", (1.56, 1.18, 0.022), (0, 0, 0.011), mat=m["stone_dark"], parent=env)
    create_crisp_box("CanalWater", (1.52, 1.14, 0.018), (0, 0, 0.026), mat=m["water_jade"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"BankSlope_{sx}", (0.30, 1.10, 0.072), (sx * 0.56, 0, 0.088), rotation=(0, sx * 0.18, 0), mat=m["hoian_stone"], parent=env)
        create_crisp_box(f"BankQuay_{sx}", (0.28, 1.10, 0.11), (sx * 0.63, 0, 0.082), mat=m["hoian_stone"], parent=env)
        create_foliage_tree(f"HoiAnTree_{sx}", 0.13, 0.075, (sx * 0.65, 0.36, 0.125), m["wood_dark"], m["leaf"], parent=env, seed=70 + sx)

    # Hệ mố đá 5 khoang đặc trưng Chùa Cầu (1 nhịp chính giữa rộng + 2 nhịp vòm hẹp mỗi bên) -> CORE_MAIN
    pier_xs = (-0.42, -0.26, -0.11, 0.11, 0.26, 0.42)
    for idx_p, px in enumerate(pier_xs):
        pw = 0.064 if abs(px) < 0.15 else 0.056
        z_top = 0.275 + 0.045 * max(0.0, 1.0 - (px / 0.45) ** 2)
        create_crisp_box(f"StonePier_{idx_p}", (pw, 0.38, z_top - 0.01), (px, -0.02, (z_top + 0.02) * 0.5), mat=m["hoian_stone"], parent=core)

    # Mảng tường đá khoét vòm liên hoàn cho 2 đôi vòm hai bên & dầm vòm giữa (Z=0.14..0.29)
    for sx in (-1, 1):
        create_crisp_arched_wall(
            f"PierArches_{sx}",
            width=0.31,
            thickness=0.37,
            height=0.18,
            arch_count=2,
            arch_height_ratio=0.76,
            arch_width_ratio=0.68,
            location=(sx * 0.265, -0.02, 0.105),
            rotation=(0, sx * 0.11, 0),
            mat_wall=m["hoian_stone"],
            parent=core,
        )

    # Thân cầu vòm cong với 9 nhịp cột gỗ lim, dầm vòm trắng, con tiện mảnh & đèn lồng -> CORE_MAIN
    span_w = 0.88
    n_seg = 9
    for i in range(n_seg):
        tm = (i + 0.5) / n_seg
        xm = -span_w * 0.5 + tm * span_w
        seg_l = span_w / n_seg
        arch_dz = 0.062 * math.sin(tm * math.pi)
        slope = math.atan2(0.062 * math.pi * math.cos(tm * math.pi) / span_w, 1.0)
        z_deck = 0.272 + arch_dz

        # Dầm vòm vôi trắng chạy suốt thân cầu + sàn gỗ gụ tối màu + lõi tối bên trong hành lang
        create_crisp_box(f"CC_WhiteBeam_{i}", (seg_l * 1.06, 0.38, 0.036), (xm, -0.02, z_deck - 0.012), rotation=(0, -slope, 0), mat=m["lime_white"], parent=core)
        create_crisp_box(f"CC_Deck_{i}", (seg_l * 1.05, 0.34, 0.026), (xm, -0.02, z_deck + 0.015), rotation=(0, -slope, 0), mat=m["wood_dark"], parent=core)
        create_crisp_box(f"CC_CoreVoid_{i}", (seg_l * 1.02, 0.14, 0.16), (xm, -0.02, z_deck + 0.11), rotation=(0, -slope, 0), mat=m["dark_void"], parent=core)

        for sy in (-0.175, 0.135):
            create_crisp_box(f"CC_Col_{i}_{sy:.2f}", (0.018, 0.018, 0.205), (xm, sy, z_deck + 0.125), mat=m["wood_dark"], parent=core)
            create_crisp_box(f"CC_TopRail_{i}_{sy:.2f}", (seg_l * 1.05, 0.018, 0.014), (xm, sy, z_deck + 0.082), rotation=(0, -slope, 0), mat=m["wood_dark"], parent=core)
            create_crisp_box(f"CC_BotRail_{i}_{sy:.2f}", (seg_l * 1.05, 0.016, 0.012), (xm, sy, z_deck + 0.030), rotation=(0, -slope, 0), mat=m["wood_dark"], parent=core)
            for bi in (-0.026, 0.0, 0.026):
                create_crisp_box(f"CC_Picket_{i}_{sy:.2f}_{bi:.2f}", (0.008, 0.008, 0.048), (xm + bi, sy, z_deck + 0.056), mat=m["brick"], parent=core)

    # Hoa văn gốm ô vuông dưới nhịp giữa + đèn lồng treo mái hiên
    create_crisp_box("CenterLatticeFrieze", (0.20, 0.39, 0.026), (0, -0.02, 0.282), mat=m["brick"], parent=core)
    for lx in (-0.28, -0.10, 0.10, 0.28):
        create_cylinder(f"HoiAnLantern_{lx:.2f}", 0.017, 0.014, 0.038, 8, (lx, -0.16, 0.455), mat=m["led_warm"], parent=core, bevel=0.003)

    # Mái ngói âm dương Chùa Cầu 3 phân khúc phân bậc: gian giữa nhô cao + 2 cánh mái dốc nhẹ theo thân cầu
    center_pav = create_vn_curved_roof(
        "BridgeCenterRoof",
        width=0.38,
        depth=0.45,
        height=0.185,
        location=(0, -0.02, 0.548),
        curve_dip=0.14,
        corner_upturn=0.024,
        ridge_ratio=0.58,
        tile_ribs=8,
        mat_roof=m["hoian_roof"],
        mat_ridge=m["lime_white"],
        mat_gold=m["porcelain_blue"],
        add_dragons=True,
        parent=core,
    )
    for sx in (-1, 1):
        w_grp = create_straight_hip_roof(
            f"BridgeWingRoof_{sx}",
            width=0.33,
            depth=0.40,
            height=0.145,
            location=(sx * 0.305, -0.02, 0.512),
            ridge_ratio=0.80,
            overhang_fascia=True,
            mat_roof=m["hoian_roof"],
            mat_trim=m["lime_white"],
            parent=core,
        )
        w_grp.rotation_euler = (0.0, sx * 0.135, 0.0)

        # Hai đầu cầu xây tường vôi hồng đỏ Hội An + cửa vòm tối + mái ngói con
        create_crisp_arched_wall(
            f"GateWall_{sx}",
            width=0.21,
            thickness=0.36,
            height=0.24,
            arch_count=1,
            arch_height_ratio=0.68,
            arch_width_ratio=0.46,
            arch_shape="round",
            location=(sx * 0.545, -0.02, 0.135),
            mat_wall=m["hoian_pink"],
            mat_recess=m["dark_void"],
            parent=core,
        )
        create_vn_curved_roof(
            f"GateRoof_{sx}",
            width=0.25,
            depth=0.40,
            height=0.105,
            location=(sx * 0.545, -0.02, 0.375),
            curve_dip=0.14,
            corner_upturn=0.018,
            ridge_ratio=0.34,
            tile_ribs=5,
            mat_roof=m["hoian_roof"],
            mat_ridge=m["porcelain_blue"],
            parent=core,
        )

    # Gian miếu Bắc Đế Trấn Võ phía sau (+Y) nối liền mái giữa + 2 trụ đá chống xuống lòng kênh
    for px in (-0.11, 0.11):
        create_crisp_box(f"SanctuaryPier_{px:.2f}", (0.064, 0.16, 0.27), (px, 0.24, 0.145), mat=m["hoian_stone"], parent=core)
    create_crisp_box("SanctuaryWing", (0.34, 0.25, 0.24), (0, 0.24, 0.39), mat=m["hoian_pink"], parent=core)
    create_vn_curved_roof(
        "SanctuaryRoof",
        width=0.39,
        depth=0.31,
        height=0.145,
        location=(0, 0.24, 0.51),
        curve_dip=0.16,
        corner_upturn=0.024,
        ridge_ratio=0.36,
        tile_ribs=7,
        mat_roof=m["hoian_roof"],
        mat_ridge=m["porcelain_blue"],
        parent=core,
    )
    create_uv_box("ChuaCauPlaque", (0.18, 0.016, 0.046), (0, -0.195, 0.535), mat=m["chua_cau_plaque"], parent=core)

    export_clean_glb(OUT_LANDMARKS / "da_nang_l3.glb")


# ---------------------------------------------------------------------------
# 6. CHÙA LINH ỨNG & PHẬT BÀ SƠN TRÀ (da_nang_l2.glb)
# ---------------------------------------------------------------------------
def build_sculpted_quan_am(parent, mat_jade_white, mat_gold, mat_shadow_stone=None):
    """Tạo tượng Phật Bà Quan Âm đứng uy nghi tỷ lệ giải phẫu, tay áo rủ & nếp áo cà sa mềm."""
    statue = create_empty("QuanAmStatue", (0, 0, 0), parent=parent)

    # 1. Thân áo cà sa loe nhẹ ở chân váy, thắt eo thanh thoát & có 18 múi nếp uốn lượn
    bm = bmesh.new()
    segs = 28
    z_levels = [0.0, 0.05, 0.14, 0.25, 0.36, 0.46, 0.55, 0.63, 0.70, 0.74, 0.78, 0.82, 0.87, 0.91]
    r_x =      [0.160, 0.148, 0.132, 0.118, 0.108, 0.102, 0.116, 0.128, 0.112, 0.058, 0.036, 0.048, 0.044, 0.028]
    r_y =      [0.118, 0.106, 0.095, 0.086, 0.080, 0.076, 0.082, 0.088, 0.076, 0.052, 0.036, 0.050, 0.046, 0.030]

    grid = []
    for ri, (zl, rx, ry) in enumerate(zip(z_levels, r_x, r_y)):
        row = []
        for si in range(segs):
            a = 2.0 * math.pi * si / segs
            # Nếp áo mềm ở thân dưới + hai dải tay áo rộng 2 bên
            sleeve_flare = 0.06 * (math.cos(a) ** 4) if 3 <= ri <= 7 else 0.0
            fold = 1.0 + sleeve_flare + (0.048 * math.sin(a * 9.0) if ri < 8 else 0.0)
            row.append(bm.verts.new((rx * fold * math.cos(a), ry * (1.0 + 0.03 * math.sin(a * 9.0) if ri < 8 else 1.0) * math.sin(a), zl)))
        grid.append(row)

    for ri in range(len(z_levels) - 1):
        for si in range(segs):
            ns = (si + 1) % segs
            bm.faces.new((grid[ri][si], grid[ri][ns], grid[ri + 1][ns], grid[ri + 1][si]))
    bm.faces.new(list(reversed(grid[0])))
    bm.faces.new(grid[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sm = bpy.data.meshes.new("QuanAmBody_Mesh")
    bm.to_mesh(sm)
    bm.free()
    body_obj = bpy.data.objects.new("QuanAmBody", sm)
    body_obj.data.materials.append(mat_jade_white)
    link_to_parent(body_obj, statue)
    for p in body_obj.data.polygons:
        p.use_smooth = True

    # 2. Cổ áo & vòng chuỗi ngọc ôm sát cổ + dải lụa mềm rủ 2 bên
    collar = create_torus_ring("Necklace", major_r=0.044, minor_r=0.008, major_seg=14, minor_seg=5, z=0.0, mat=mat_shadow_stone or mat_jade_white, parent=statue)
    collar.location = (0, -0.005, 0.735)
    collar.rotation_euler = (math.radians(8), 0, 0)
    for sx in (-1, 1):
        create_box(f"RobeScarf_{sx}", (0.036, 0.022, 0.42), (sx * 0.118, -0.028, 0.36), rotation=(0.05, sx * 0.08, 0), mat=mat_shadow_stone or mat_jade_white, parent=statue, bevel=0.006)

    # 3. Khuôn mặt thanh tú, đôi tai dài, vương miện Phật A Di Đà & Hào quang vàng
    create_cylinder("FaceSculpt", 0.044, 0.042, 0.068, 14, (0, -0.012, 0.825), mat=mat_jade_white, parent=statue, bevel=0.010)
    for sx in (-0.046, 0.046):
        create_box(f"EarLobe_{sx}", (0.012, 0.018, 0.042), (sx, -0.004, 0.815), mat=mat_jade_white, parent=statue, bevel=0.004)
    create_cylinder("CrownBase", 0.048, 0.036, 0.068, 12, (0, 0, 0.90), mat=mat_jade_white, parent=statue, bevel=0.006)
    create_cylinder("CrownNiche", 0.020, 0.016, 0.038, 10, (0, -0.038, 0.895), mat=mat_gold, parent=statue, bevel=0.004)
    create_cylinder("HaloDisc", 0.098, 0.098, 0.012, 22, (0, 0.055, 0.845), rotation=(math.radians(90), 0, 0), mat=mat_gold, parent=statue, bevel=0.003)

    # 4. Hai cánh tay mềm mại: Tay phải thủ ấn trước ngực, tay trái nâng Bình Cam Lộ
    create_cylinder("RightSleeve", 0.044, 0.028, 0.14, 10, (0.095, -0.015, 0.635), rotation=(0.2, -0.35, 0), mat=mat_jade_white, parent=statue, bevel=0.008)
    create_cylinder("RightForearm", 0.020, 0.015, 0.11, 10, (0.065, -0.065, 0.665), rotation=(0.35, 0.28, 0), mat=mat_jade_white, parent=statue, bevel=0.005)
    create_cylinder("LeftSleeve", 0.044, 0.028, 0.14, 10, (-0.095, -0.015, 0.625), rotation=(0.25, 0.35, 0), mat=mat_jade_white, parent=statue, bevel=0.008)
    create_cylinder("LeftForearm", 0.018, 0.014, 0.12, 10, (-0.042, -0.082, 0.595), rotation=(1.25, 0, -0.55), mat=mat_jade_white, parent=statue, bevel=0.005)
    create_cylinder("NectarVase", 0.019, 0.008, 0.078, 12, (-0.008, -0.098, 0.645), mat=mat_gold, parent=statue, bevel=0.004)
    return statue


def _create_cloud_band_drum(name: str, r_bot: float, r_top: float, height: float, location=(0, 0, 0), mat=None, parent=None):
    """Tạo dải trụ tròn có UV quấn 4 vòng cho họa tiết mây xanh Sơn Trà (ref_01)."""
    bm = bmesh.new()
    segs = 24
    bot_v, top_v = [], []
    for i in range(segs + 1):
        a = 2.0 * math.pi * (i % segs) / segs
        bot_v.append(bm.verts.new((math.cos(a) * r_bot, math.sin(a) * r_bot, 0.0)))
        top_v.append(bm.verts.new((math.cos(a) * r_top, math.sin(a) * r_top, height)))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for i in range(segs):
        f = bm.faces.new((bot_v[i], bot_v[i + 1], top_v[i + 1], top_v[i]))
        u0, u1 = (i / segs) * 3.0, ((i + 1) / segs) * 3.0
        f.loops[0][uv_layer].uv = (u0, 0.0)
        f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0)
        f.loops[3][uv_layer].uv = (u0, 1.0)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def build_da_nang_l2():
    from build_arch_scenes_m2 import build_da_nang_l2 as _build
    return _build()


def _legacy_unused_da_nang_l2():
    clear_scene()
    m = common_mats()
    m["jade_white"] = make_pbr_mat("MAT_BUDDHA_WHITE", (0.91, 0.92, 0.94, 1.0), roughness=0.44)
    m["jade_petal"] = make_pbr_mat("MAT_LOTUS_STONE", (0.85, 0.87, 0.90, 1.0), roughness=0.50)
    m["sontra_clouds"] = make_textured_pbr_mat("MAT_SONTRA_CLOUDS", TMP_TEX_DIR / "sontra_clouds.png", roughness=0.58)
    m["slate_blue"] = make_pbr_mat("MAT_SLATE_BLUE", (0.20, 0.28, 0.36, 1.0), roughness=0.66)

    root = create_empty("ROOT_DA_NANG_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    # Bán đảo Sơn Trà: biển xanh, đồi xanh & sân chùa lát gạch -> ENV_SURROUND
    create_crisp_box("SeaStrip", (1.56, 1.24, 0.03), (0, 0, 0.015), mat=m["water_sea"], parent=env)
    create_cylinder("SonTraHill", 0.68, 0.58, 0.13, 18, (0, 0.05, 0.075), mat=m["grass"], parent=env, bevel=0.012)
    create_crisp_box("TempleCourtyard", (1.02, 0.74, 0.044), (0, -0.04, 0.132), mat=m["brick"], parent=env)

    # Đài Điện Thờ Bát Giác sắc nét bên dưới tượng với khung cửa viền đá trắng (ref_01) -> CORE_MAIN
    bx, by = 0.08, 0.06
    create_stepped_stairs("BuddhaStairs", 0.22, 0.16, 0.07, steps=4, location=(bx, by - 0.30, 0.135), mat_step=m["stone"], with_walls=False, parent=core)
    create_cylinder("SanctuaryOct", 0.275, 0.275, 0.185, 8, (bx, by, 0.232), rotation=(0, 0, math.radians(22.5)), mat=m["slate_blue"], parent=core, bevel=0.0, segments=0)
    create_cylinder("OctCorniceBot", 0.292, 0.292, 0.022, 8, (bx, by, 0.145), rotation=(0, 0, math.radians(22.5)), mat=m["jade_white"], parent=core, bevel=0.0, segments=0)
    create_cylinder("OctCorniceTop", 0.296, 0.296, 0.022, 8, (bx, by, 0.326), rotation=(0, 0, math.radians(22.5)), mat=m["jade_white"], parent=core, bevel=0.0, segments=0)
    for i in range(8):
        ang = math.radians(i * 45)
        fx = bx + math.sin(ang) * 0.256
        fy = by - math.cos(ang) * 0.256
        create_crisp_box(f"OctArchFrame_{i}", (0.108, 0.022, 0.125), (fx, fy, 0.232), rotation=(0, 0, ang), mat=m["jade_white"], parent=core)
        create_crisp_box(f"OctDoor_{i}", (0.076, 0.028, 0.098), (fx, fy, 0.222), rotation=(0, 0, ang), mat=m["dark_void"], parent=core)

    # Tầng Mây Xanh Sơn Trà quấn họa tiết cuộn trắng + búp mây nổi (ref_01)
    _create_cloud_band_drum("CloudBand", 0.285, 0.258, 0.078, location=(bx, by, 0.336), mat=m["sontra_clouds"], parent=core)
    create_cylinder("CloudLip", 0.268, 0.244, 0.018, 16, (bx, by, 0.412), mat=m["jade_petal"], parent=core, bevel=0.0, segments=0)

    # Đài Sen 2 tầng cánh nhọn uốn cong + chuỗi tràng hạt dưới chân Phật Bà (ref_01)
    create_cylinder("LotusCore", 0.220, 0.175, 0.105, 16, (bx, by, 0.465), mat=m["jade_petal"], parent=core, bevel=0.0, segments=0)
    for i in range(14):
        a = i * 2 * math.pi / 14
        px = bx + math.cos(a) * 0.205
        py = by + math.sin(a) * 0.205
        create_curved_lotus_petal(
            f"LotusOuter_{i}",
            width=0.102,
            height=0.118,
            curl=0.28,
            location=(px, py, 0.405),
            rotation=(math.radians(-18) * math.sin(a), math.radians(18) * math.cos(a), a + math.pi * 0.5),
            mat=m["jade_petal"],
            parent=core,
        )
        a2 = a + math.pi / 14
        px2 = bx + math.cos(a2) * 0.174
        py2 = by + math.sin(a2) * 0.174
        create_curved_lotus_petal(
            f"LotusInner_{i}",
            width=0.090,
            height=0.128,
            curl=0.18,
            location=(px2, py2, 0.428),
            rotation=(math.radians(-8) * math.sin(a2), math.radians(8) * math.cos(a2), a2 + math.pi * 0.5),
            mat=m["jade_white"],
            parent=core,
        )
    for i in range(16):
        ab = i * 2 * math.pi / 16
        create_cylinder(f"PearlBead_{i}", 0.015, 0.015, 0.012, 6, (bx + math.cos(ab) * 0.145, by + math.sin(ab) * 0.145, 0.522), mat=m["jade_white"], parent=core, bevel=0.0, segments=0)

    # Tượng Phật Bà Quan Âm trắng đứng uy nghi từ Sketchfab CC BY (KHÔNG vòng tròn vàng giả)
    statue_placed = False
    if RAW_STATUE_GLB.exists():
        before_objs = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(RAW_STATUE_GLB))
        new_objs = [o for o in bpy.context.scene.objects if o not in before_objs]
        imp_meshes = [o for o in new_objs if o.type == "MESH"]
        if imp_meshes:
            statue_placed = True
            bpy.ops.object.select_all(action="DESELECT")
            for o in imp_meshes:
                mw = o.matrix_world.copy()
                o.parent = None
                o.matrix_world = mw
                o.select_set(True)
            bpy.context.view_layer.objects.active = imp_meshes[0]
            if len(imp_meshes) > 1:
                bpy.ops.object.join()
            st_obj = bpy.context.view_layer.objects.active
            for o in new_objs:
                if o != st_obj and o.name in bpy.data.objects:
                    bpy.data.objects.remove(o, do_unlink=True)
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            ys = [v.co.y for v in st_obj.data.vertices]
            zs = [v.co.z for v in st_obj.data.vertices]
            if (max(ys) - min(ys)) > (max(zs) - min(zs)) * 1.25:
                st_obj.rotation_euler = (math.radians(90.0), 0.0, 0.0)
                bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            cur_tris = sum(max(1, len(p.vertices) - 2) for p in st_obj.data.polygons)
            if cur_tris > 3400:
                dec = st_obj.modifiers.new("StatueDec", "DECIMATE")
                dec.ratio = 3300.0 / cur_tris
                bpy.context.view_layer.objects.active = st_obj
                bpy.ops.object.modifier_apply(modifier=dec.name)
            mn_v = Vector((min(v.co.x for v in st_obj.data.vertices), min(v.co.y for v in st_obj.data.vertices), min(v.co.z for v in st_obj.data.vertices)))
            mx_v = Vector((max(v.co.x for v in st_obj.data.vertices), max(v.co.y for v in st_obj.data.vertices), max(v.co.z for v in st_obj.data.vertices)))
            cx_s, cy_s = (mn_v.x + mx_v.x) * 0.5, (mn_v.y + mx_v.y) * 0.5
            h_s = max(0.01, mx_v.z - mn_v.z)
            dx_s = max(0.01, mx_v.x - mn_v.x)
            dy_s = max(0.01, mx_v.y - mn_v.y)
            sc_z = 0.93 / h_s
            sc_xy = min(sc_z, 0.32 / max(dx_s, dy_s))
            for v in st_obj.data.vertices:
                v.co.x = (v.co.x - cx_s) * sc_xy
                v.co.y = (v.co.y - cy_s) * sc_xy
                v.co.z = (v.co.z - mn_v.z) * sc_z
            st_obj.data.update()
            st_obj.name = "LadyBuddhaStatue"
            st_obj.location = (bx, by, 0.515)
            st_obj.data.materials.clear()
            st_obj.data.materials.append(m["jade_white"])
            st_obj.parent = core

    if not statue_placed:
        st_grp = build_sculpted_quan_am(core, m["jade_white"], m["gold"], m["jade_petal"])
        st_grp.location = (bx, by, 0.520)

    # Cổng Tam Quan Chùa Linh Ứng (trụ xám xanh + chữ vàng + mái ngói xanh ngọc theo ref_02) -> ENV_SURROUND
    create_crisp_arched_wall(
        "LinhUngTamQuan",
        width=0.44,
        thickness=0.18,
        height=0.18,
        arch_count=3,
        arch_height_ratio=0.72,
        arch_width_ratio=0.58,
        arch_shape="round",
        location=(-0.38, -0.20, 0.15),
        mat_wall=m["slate_blue"],
        mat_recess=m["dark_void"],
        parent=env,
    )
    for tx in (-0.54, -0.44, -0.32, -0.22):
        create_crisp_box(f"TamQuanGold_{tx:.2f}", (0.018, 0.014, 0.14), (tx, -0.292, 0.235), mat=m["gold"], parent=env)
    create_vn_curved_roof(
        "LinhUngSideRoofs",
        width=0.50,
        depth=0.25,
        height=0.10,
        location=(-0.38, -0.20, 0.33),
        curve_dip=0.22,
        corner_upturn=0.040,
        ridge_ratio=0.40,
        tile_ribs=7,
        mat_roof=m["roof_green"],
        mat_ridge=m["ridge_white"],
        add_dragons=True,
        parent=env,
    )
    create_vn_curved_roof(
        "LinhUngCenterRoof",
        width=0.28,
        depth=0.23,
        height=0.095,
        location=(-0.38, -0.20, 0.40),
        curve_dip=0.22,
        corner_upturn=0.040,
        ridge_ratio=0.40,
        tile_ribs=6,
        mat_roof=m["roof_green"],
        mat_ridge=m["ridge_white"],
        mat_gold=m["gold"],
        add_dragons=True,
        parent=env,
    )

    for idx, (tx, ty, tz) in enumerate([(-0.54, 0.28, 0.12), (0.52, 0.32, 0.12), (0.50, -0.22, 0.12)]):
        create_foliage_tree(f"SonTraTree_{idx}", 0.16, 0.10, (tx, ty, tz), m["wood_dark"], m["leaf"], parent=env, seed=60 + idx)

    export_clean_glb(OUT_LANDMARKS / "da_nang_l2.glb")


# ---------------------------------------------------------------------------
# 7. CHỢ BẾN THÀNH — CỬA NAM & THÁP ĐỒNG HỒ (tp_hcm_l1.glb)
# ---------------------------------------------------------------------------
def build_tp_hcm_l1():
    clear_scene()
    m = common_mats()
    m["clock_face"] = make_textured_pbr_mat("MAT_CLOCK_FACE", TMP_TEX_DIR / "clock_face.png", roughness=0.32)
    m["bt_sign"] = make_textured_pbr_mat("MAT_BT_SIGN", TMP_TEX_DIR / "ben_thanh_sign.png", roughness=0.44)
    m["bt_bull"] = make_textured_pbr_mat("MAT_BT_BULL", TMP_TEX_DIR / "bt_relief_bull.png", roughness=0.52)
    m["road_asphalt"] = make_pbr_mat("MAT_ROAD_ASPHALT", (0.24, 0.26, 0.28, 1.0), roughness=0.88)

    root = create_empty("ROOT_TP_HCM_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    # Quảng trường, vỉa hè & vạch qua đường sắc cạnh trước cửa Nam -> ENV_SURROUND
    create_crisp_box("Plaza", (1.56, 1.24, 0.05), (0, 0, 0.025), mat=m["stone"], parent=env)
    create_crisp_box("RoadStrip", (1.54, 0.24, 0.012), (0, -0.49, 0.054), mat=m["road_asphalt"], parent=env)
    for cx in (-0.18, -0.09, 0.0, 0.09, 0.18):
        create_crisp_box(f"Crosswalk_{cx:.2f}", (0.044, 0.15, 0.006), (cx, -0.49, 0.062), mat=m["plaster_white"], parent=env)

    # Nhà lồng chợ phía sau (100% hộp vuông sắc cạnh + mái dốc thẳng Pháp thuộc) -> CORE_MAIN
    create_crisp_box("MarketHallBody", (1.44, 0.56, 0.27), (0, 0.18, 0.185), mat=m["cream"], parent=core)
    create_straight_hip_roof("HallRoofLower", 1.50, 0.64, 0.125, location=(0, 0.18, 0.325), ridge_ratio=0.72, mat_roof=m["brick"], mat_trim=m["cream"], parent=core)
    create_crisp_box("ClerestoryMonitor", (1.16, 0.26, 0.095), (0, 0.18, 0.435), mat=m["cream"], parent=core)
    create_crisp_box("ClerestoryLouver", (1.12, 0.27, 0.032), (0, 0.18, 0.440), mat=m["dark_void"], parent=core)
    create_straight_hip_roof("ClerestoryRoof", 1.24, 0.33, 0.105, location=(0, 0.18, 0.485), ridge_ratio=0.76, mat_roof=m["brick"], mat_trim=m["cream"], parent=core)

    # Hai cánh dãy vòm cuốn ngoài cùng (mặt phẳng đứng sắc nét, không mái cong) & gian trung gian phẳng
    for sx in (-1, 1):
        create_crisp_box(f"SideBayWall_{sx}", (0.30, 0.20, 0.36), (sx * 0.35, -0.25, 0.23), mat=m["cream"], parent=core)
        create_crisp_box(f"SideBayCap_{sx}", (0.32, 0.22, 0.022), (sx * 0.35, -0.25, 0.415), mat=m["cream"], parent=core)
        create_crisp_box(f"SideBayDoor_{sx}", (0.20, 0.04, 0.21), (sx * 0.35, -0.342, 0.155), mat=m["dark_void"], parent=core)
        create_crisp_box(f"SideBayTransom_{sx}", (0.20, 0.024, 0.040), (sx * 0.35, -0.350, 0.282), mat=m["plaster_white"], parent=core)
        create_crisp_box(f"SideBayPilaster_{sx}", (0.036, 0.044, 0.38), (sx * 0.495, -0.338, 0.24), mat=m["cream"], parent=core)
        create_crisp_box(f"SideBayMedallion_{sx}", (0.048, 0.016, 0.052), (sx * 0.35, -0.352, 0.355), mat=m["brick"], parent=core)

        create_crisp_arched_wall(
            f"WingColonnade_{sx}",
            width=0.33,
            thickness=0.18,
            height=0.27,
            arch_count=2,
            arch_height_ratio=0.68,
            arch_width_ratio=0.66,
            arch_shape="round",
            location=(sx * 0.64, -0.23, 0.05),
            mat_wall=m["cream"],
            mat_recess=m["dark_void"],
            parent=core,
        )
        create_crisp_box(f"WingCoping_{sx}", (0.34, 0.20, 0.022), (sx * 0.64, -0.23, 0.326), mat=m["cream"], parent=core)

    # Khối Cửa Nam nhô ra chính diện với vòm cổng khoét sâu + cặp trụ vuông sắc nét
    create_crisp_arched_wall(
        "SouthPortal",
        width=0.40,
        thickness=0.22,
        height=0.45,
        arch_count=1,
        arch_height_ratio=0.72,
        arch_width_ratio=0.56,
        arch_shape="round",
        location=(0, -0.26, 0.05),
        mat_wall=m["cream"],
        mat_recess=m["dark_void"],
        parent=core,
    )
    for sx in (-1, 1):
        create_crisp_box(f"PortalPilaster_{sx}", (0.044, 0.048, 0.48), (sx * 0.195, -0.355, 0.29), mat=m["cream"], parent=core)
        create_crisp_box(f"PortalPilasterCap_{sx}", (0.056, 0.060, 0.022), (sx * 0.195, -0.355, 0.535), mat=m["cream"], parent=core)
    create_crisp_box("PortalCornice", (0.45, 0.24, 0.022), (0, -0.26, 0.495), mat=m["cream"], parent=core)
    create_crisp_box("BullPlaqueFrame", (0.082, 0.014, 0.088), (0, -0.368, 0.435), mat=m["cream"], parent=core)
    create_uv_box("BullPlaque", (0.072, 0.012, 0.078), (0, -0.375, 0.435), mat=m["bt_bull"], parent=core)
    create_crisp_box("SignParapet", (0.38, 0.055, 0.076), (0, -0.340, 0.538), mat=m["cream"], parent=core)
    create_uv_box("BenThanhSign", (0.36, 0.018, 0.066), (0, -0.372, 0.538), mat=m["bt_sign"], parent=core)

    # Tháp Đồng Hồ vuông 4 góc sắc cạnh, diềm mái chìa rộng & mái ngói 4 dốc thẳng (ref_01)
    create_crisp_box("TowerShaft", (0.30, 0.30, 0.31), (0, -0.21, 0.655), mat=m["cream"], parent=core)
    for cx in (-0.145, 0.145):
        for cy in (-0.355, -0.065):
            create_crisp_box(f"TowerCorner_{cx:.2f}_{cy:.2f}", (0.034, 0.034, 0.32), (cx, cy, 0.655), mat=m["cream"], parent=core)
    create_crisp_box("TowerCornice", (0.34, 0.34, 0.024), (0, -0.21, 0.805), mat=m["cream"], parent=core)
    create_crisp_box("TowerVentBand", (0.18, 0.312, 0.026), (0, -0.21, 0.775), mat=m["stone_dark"], parent=core)

    # Mặt đồng hồ La Mã viền xanh ngọc lam chính diện & 2 mặt hông
    create_uv_disc("ClockFront", 0.064, 0.014, 24, (0, -0.362, 0.680), rotation=(math.radians(90), 0, 0), mat=m["clock_face"], parent=core)
    create_uv_disc("ClockSideL", 0.056, 0.014, 24, (-0.152, -0.21, 0.680), rotation=(math.radians(90), 0, -math.pi / 2), mat=m["clock_face"], parent=core)
    create_uv_disc("ClockSideR", 0.056, 0.014, 24, (0.152, -0.21, 0.680), rotation=(math.radians(90), 0, math.pi / 2), mat=m["clock_face"], parent=core)

    create_crisp_box("TowerEave", (0.42, 0.42, 0.020), (0, -0.21, 0.835), mat=m["stone"], parent=core)
    create_straight_hip_roof("TowerRoof", width=0.40, depth=0.40, height=0.068, location=(0, -0.21, 0.845), ridge_ratio=0.06, overhang_fascia=False, mat_roof=m["brick"], mat_trim=m["brick"], parent=core)
    create_crisp_box("TowerSpireBase", (0.045, 0.045, 0.024), (0, -0.21, 0.922), mat=m["stone"], parent=core)
    create_cylinder("TowerSpire", 0.009, 0.003, 0.17, 8, (0, -0.21, 1.015), mat=m["steel"], parent=core, bevel=0.0, segments=0)

    # Chậu cây cảnh cắt tỉa tầng chóp nón trước cửa Nam (ref_01) -> ENV_SURROUND
    for bx in (-0.56, -0.27, 0.27, 0.56):
        create_cylinder(f"Pot_{bx:.2f}", 0.026, 0.032, 0.038, 10, (bx, -0.39, 0.069), mat=m["brick"], parent=env, bevel=0.0, segments=0)
        create_cylinder(f"Trunk_{bx:.2f}", 0.008, 0.006, 0.08, 6, (bx, -0.39, 0.125), mat=m["wood_dark"], parent=env, bevel=0.0, segments=0)
        for ti, (tz, r1, r2) in enumerate([(0.12, 0.042, 0.028), (0.155, 0.032, 0.018), (0.185, 0.020, 0.004)]):
            create_cylinder(f"Topiary_{bx:.2f}_{ti}", r1, r2, 0.036, 12, (bx, -0.39, tz), mat=m["leaf"], parent=env, bevel=0.0, segments=0)

    export_clean_glb(OUT_LANDMARKS / "tp_hcm_l1.glb")


# ---------------------------------------------------------------------------
# 8. LANDMARK 81 — 25 ỐNG BÓ TRE CURTAIN WALL (tp_hcm_l3.glb)
# ---------------------------------------------------------------------------
def build_tp_hcm_l3():
    from build_arch_scenes_m2 import build_tp_hcm_l3 as _build
    return _build()


def _legacy_unused_tp_hcm_l3():
    clear_scene()
    m = common_mats()
    m["glass_wall"] = make_textured_pbr_mat("MAT_LANDMARK81_GLASS", TMP_TEX_DIR / "landmark81_glass.png", roughness=0.16, metallic=0.55)
    root = create_empty("ROOT_TP_HCM_L3", (0, 0, 0))

    # Công viên Vinhomes Central Park & dải sông Sài Gòn
    create_box("ParkGround", (1.50, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=root, bevel=0.008)
    create_box("SaigonRiver", (1.46, 0.24, 0.045), (0, 0.48, 0.022), mat=m["water_sea"], parent=root, bevel=0.004)
    create_box("PlazaDeck", (0.98, 0.80, 0.05), (0, -0.06, 0.045), mat=m["stone"], parent=root, bevel=0.006)

    # Khối đế trung tâm thương mại Vincom Center 2 tầng uốn bậc (có UV kính)
    create_uv_box("PodiumL1", (0.86, 0.72, 0.09), (0, -0.06, 0.115), mat=m["glass_wall"], parent=root, uv_scale=(3.0, 0.6))
    create_uv_box("PodiumL2", (0.74, 0.64, 0.07), (0, -0.06, 0.195), mat=m["glass_wall"], parent=root, uv_scale=(2.5, 0.5))
    create_box("PodiumCanopy", (0.34, 0.12, 0.022), (0, -0.45, 0.12), mat=m["gold"], parent=root, bevel=0.004)

    # Ma trận chiều cao 5x5 (= 25 ống khối vuông bó tre đặc trưng của Landmark 81)
    heights_5x5 = [
        [0.42, 0.56, 0.72, 0.58, 0.40],
        [0.62, 0.90, 1.12, 0.92, 0.64],
        [0.78, 1.18, 1.32, 1.22, 0.80],
        [0.60, 0.96, 1.16, 0.94, 0.56],
        [0.44, 0.62, 0.76, 0.58, 0.42],
    ]
    tube_w = 0.106
    gap = 0.003
    step = tube_w + gap
    z_base = 0.21

    for r_idx in range(5):
        for c_idx in range(5):
            h = heights_5x5[r_idx][c_idx]
            tx = (c_idx - 2) * step
            ty = -0.06 + (r_idx - 2) * step
            uv_v = max(1.0, h * 2.2)
            create_uv_box(
                f"Tube_{r_idx}_{c_idx}",
                (tube_w, tube_w, h - z_base),
                (tx, ty, (z_base + h) * 0.5),
                mat=m["glass_wall"],
                parent=root,
                uv_scale=(0.5, uv_v),
            )
            # Vườn treo trên đỉnh các ống thấp hơn đỉnh chính
            if h < 1.25:
                create_box(f"SkyGarden_{r_idx}_{c_idx}", (tube_w * 0.86, tube_w * 0.86, 0.016), (tx, ty, h + 0.008), mat=m["leaf"], parent=root, bevel=0.0)

            # Dải đèn LED đứng dọc cạnh ngoài các khối cao (hiệu ứng đêm giống ảnh ref_02)
            if (r_idx in (1, 2, 3) and c_idx in (1, 2, 3)) and not (r_idx == 2 and c_idx == 2):
                edge_x = tx + (tube_w * 0.49 if c_idx >= 2 else -tube_w * 0.49)
                edge_y = ty + (tube_w * 0.49 if r_idx >= 2 else -tube_w * 0.49)
                create_box(f"LedFin_{r_idx}_{c_idx}", (0.010, 0.010, h - z_base), (edge_x, edge_y, (z_base + h) * 0.5), mat=m["sky_led"], parent=root, bevel=0.0)

    # Đỉnh tháp lõi & kim thu sét vươn cao 1.48m + đèn hàng không đỏ
    create_cylinder("CrownSpire", 0.016, 0.004, 0.16, 8, (0, -0.06, 1.40), mat=m["steel"], parent=root, bevel=0.0)
    create_cylinder("CrownBeacon", 0.022, 0.022, 0.032, 8, (0, -0.06, 1.335), mat=m["beacon_red"], parent=root, bevel=0.004)

    # Cây xanh công viên quanh chân tháp
    for idx, (px, py) in enumerate([(-0.56, -0.34), (-0.54, 0.14), (0.56, -0.32), (0.54, 0.16)]):
        create_foliage_tree(f"ParkTree_{idx}", 0.10, 0.07, (px, py, 0.04), m["wood_dark"], m["leaf"], parent=root, seed=81 + idx)

    export_clean_glb(OUT_LANDMARKS / "tp_hcm_l3.glb")


def main():
    import argparse
    import sys

    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build Batch 1 Pilot Landmarks")
    parser.add_argument("--only", default="", help="Comma-separated IDs to build (e.g. cuc_bac,da_nang_l2)")
    args = parser.parse_args(argv)
    only_set = {s.strip() for s in args.only.split(",") if s.strip()}

    builders = [
        ("cuc_bac", build_cuc_bac),
        ("ha_noi_l1", build_ha_noi_l1),
        ("ha_noi_l2", build_ha_noi_l2),
        ("ha_noi_l3", build_ha_noi_l3),
        ("da_nang_l2", build_da_nang_l2),
        ("da_nang_l3", build_da_nang_l3),
        ("tp_hcm_l1", build_tp_hcm_l1),
        ("tp_hcm_l3", build_tp_hcm_l3),
    ]
    built = []
    for bid, fn in builders:
        if not only_set or bid in only_set:
            fn()
            built.append(bid)
    print(f"[build_batch1_pilot] Hoàn tất xuất {len(built)} công trình: {', '.join(built)}")


if __name__ == "__main__":
    main()
