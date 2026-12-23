"""
Dựng lại TOÀN BỘ 11 công trình Đợt 1B theo chuẩn HIGH-DETAIL (ngang Đợt 1 Chùa Cầu · Chợ Bến Thành · Sketchfab CC BY):
  - Khoảng lưới mục tiêu: 3.500 – 11.500 tris | 150 – 440 KB | Đáy y0 = 0 | Tách CORE_MAIN & ENV_SURROUND
  - Kết hợp sub-asset CC BY thật từ Sketchfab (VNA A321/A330, Bamboo 787, ATC Tower, Ghe Biển VN, Cây Dừa, Cây Nhiệt Đới)
    với kiến trúc điêu khắc hữu cơ & chi tiết cao trên Blender 5.1.2.

  A. 3 Điểm Cực Tổ Quốc:
     1. public/models/specials/cuc_nam.glb      — Mũi Cà Mau (Con Tàu Cà Mau điêu khắc + Sàn gỗ vòng biển)
     2. public/models/specials/cuc_tay.glb      — Mốc A Pa Chải (Mốc đá 3 mặt trên đỉnh Khoan La San + Lan can con tiện)
     3. public/models/specials/cuc_dong.glb     — Mũi Đôi · Hòn Đầu (Đá granite điêu khắc + Chóp inox + Ghe Biển VN)
  B. 4 Sân Bay Quốc Tế (4 kiến trúc nhà ga khác biệt + ATC Tower + Máy bay VN CC BY):
     4. public/models/specials/sb_noi_bai.glb   — Nội Bài T2 (Mái cánh đồng vút + VNA A330-200)
     5. public/models/specials/sb_da_nang.glb   — Đà Nẵng T2 (Mái sóng hải âu xanh lam + VNA A321-200)
     6. public/models/specials/sb_cam_ranh.glb  — Cam Ranh T2 (Mái 3 sóng Tổ Yến + cột chữ Y + Bamboo 787-9)
     7. public/models/specials/sb_tan_son_nhat.glb — Tân Sơn Nhất (Vòm dài + cột Y + VNA A330 & Bamboo 787-9)
  C. 4 Địa danh Tỉnh Đợt 1:
     8. public/models/landmarks/da_nang_l1.glb  — Cù Lao Chàm (Chùa Hải Tạng mái âm dương 3D + Cầu tàu + Ghe Biển + Dừa)
     9. public/models/landmarks/quang_tri_l1.glb — Thành Cổ Quảng Trị (Cổng thành gạch rêu + Súng thần công + Đài tưởng niệm)
    10. public/models/landmarks/quang_tri_l2.glb — Nghĩa Trang Liệt Sĩ Trường Sơn (Đài 3 cánh + Cổng vòm đỏ + Hàng bia mộ)
    11. public/models/landmarks/quang_tri_l3.glb — Hang Sơn Đoòng (Vòm Karst Doline thật + Nhũ măng đá + Cây nhiệt đới CC BY)

Chạy bằng Blender 5.1.2 (MSI):
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" --python-exit-code 1 -b -P scripts/blender/build_batch1b_specials_and_core.py
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in os.sys.path:
    os.sys.path.insert(0, str(THIS_DIR))

from kitbash_vn_arch import (  # noqa: E402
    create_crisp_arched_wall,
    create_crisp_box,
    create_curved_lotus_petal,
    create_stepped_stairs,
    create_uv_box,
    create_waving_flag,
)
from kitbash_vn_highdetail import (  # noqa: E402
    OUT_LANDMARKS,
    OUT_SPECIALS,
    SKETCHFAB_DIR,
    apply_weighted_smooth,
    clone_prop_instance,
    create_curved_airport_terminal,
    create_detailed_tree,
    create_karst_cavern_shell,
    create_ribbed_vn_roof,
    create_sculpted_rock_mound,
    create_sculpted_wave_sea,
    create_stalagmite_cluster,
    create_turned_balustrade,
    export_highdetail_glb,
    highdetail_mats,
    import_sketchfab_prop,
)
from lib_diorama import clear_scene, create_cylinder, create_empty, link_to_parent  # noqa: E402
from build_extreme_points_hd import build_cuc_dong, build_cuc_nam, build_cuc_tay  # noqa: E402

SF_A321 = SKETCHFAB_DIR / "prop_vna_a321" / "3c78ea05609f4cb5b4d0ab2583021a7f.glb"
SF_A330 = SKETCHFAB_DIR / "prop_vna_a330" / "32412796194a4b879ed3a8abbf71e43d.glb"
SF_B787 = SKETCHFAB_DIR / "prop_bamboo_787" / "72cdafb207cd4edaab28706eeb0b95fa.glb"
SF_ATC = SKETCHFAB_DIR / "prop_atc_tower" / "84f215391662453680e646649d42b264.glb"
SF_BOAT = SKETCHFAB_DIR / "prop_vn_boat" / "869731ecd5204425bb138ec2e7012e86.glb"
SF_PALM = SKETCHFAB_DIR / "prop_palm_trees" / "20f8a8d5054b4191afb7cf3270dbd586.glb"
SF_TROPICAL = SKETCHFAB_DIR / "prop_tropical_plants" / "2f093afb792742438f0f7ba7eaab90f0.glb"


# ---------------------------------------------------------------------------
# Helper riêng Đợt 1B High-Detail
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# 1–3. BA ĐIỂM CỰC ĐƯỢC QUẢN LÝ TẠI build_extreme_points_hd.py (single source of truth)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# 4–7. BỐN SÂN BAY QUỐC TẾ (Tất cả dùng Sketchfab CC BY Jets + ATC + Terminal cong)
# ---------------------------------------------------------------------------
def _build_hd_airport_env(m, env, sign_mat, with_sea=False, clone_palm_src=None):
    if with_sea:
        # Tách riêng dải đường băng & kè biển Vịnh Cam Ranh (không giao cắt Z-fighting với mặt nhựa đường)
        create_uv_box("AirportTarmacHD", (1.60, 1.12, 0.038), (0, 0.10, 0.019), mat=m["runway_hd"], parent=env, uv_scale=(1.0, 1.0))
        create_crisp_box("CamRanhSeawall", (1.60, 0.032, 0.042), (0, -0.475, 0.021), mat=m["ashlar"], parent=env)
        create_sculpted_wave_sea("CamRanhBayStrip", 1.60, 0.20, thickness=0.020, seg_x=24, seg_y=8, amp=0.004, location=(0, -0.585, 0.002), mat=m["water_sea"], parent=env)
        light_y, sign_y = -0.38, -0.475
    else:
        create_uv_box("AirportTarmacHD", (1.60, 1.32, 0.038), (0, 0, 0.019), mat=m["runway_hd"], parent=env, uv_scale=(1.0, 1.0))
        light_y, sign_y = -0.45, -0.56
    create_crisp_box("TerminalCurb", (1.52, 0.16, 0.028), (0, 0.56, 0.050), mat=m["stone"], parent=env)
    # Hàng đèn tín hiệu đường băng dọc cạnh -Y
    for lx in (-0.64, -0.32, 0.0, 0.32, 0.64):
        create_cylinder(f"RunwayLight_{lx:.2f}", 0.010, 0.010, 0.016, 6, (lx, light_y, 0.044), mat=m["led_warm"], parent=env, bevel=0.0)
    # Bảng tên sân bay đặt mặt trước lệch phải, không che máy bay
    create_crisp_box("AirportSignPost", (0.50, 0.032, 0.125), (0.38, sign_y, 0.095), mat=m["stone_dark"], parent=env)
    create_uv_box("AirportSignPlate", (0.47, 0.016, 0.105), (0.38, sign_y - 0.020, 0.100), mat=sign_mat, parent=env)

    # Cây dừa nhiệt đới Sketchfab CC BY (2 texture gọn nhẹ từ Tropical Pack) hai bên curb
    palm_p = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.34, target_tris=720,
        include_prefixes=("SM_MZRa_Palm_B081",),
        location=(-0.64, 0.54, 0.06), name_prefix="AirportPalmL", tex_max_dim=192, parent=env,
    )
    clone_prop_instance(palm_p, "AirportPalmR", location=(0.64, 0.54, 0.06), rotation=(0, 0, 1.8), scale=0.95, parent=env)


def _add_b787_gear(grp, mat_metal, mat_tire):
    """Bổ sung càng bánh đáp cho Bamboo 787 chạm đúng mặt đường băng (lún xuống local z = -0.018)."""
    for gx, gy in [(0.0, -0.18), (-0.05, 0.02), (0.05, 0.02)]:
        create_cylinder(f"GearStrut_{gx:.2f}_{gy:.2f}", 0.005, 0.005, 0.036, 6, (gx, gy, 0.004), mat=mat_metal, parent=grp, bevel=0.0)
        create_cylinder(f"GearWheel_{gx:.2f}_{gy:.2f}", 0.010, 0.010, 0.016, 8, (gx, gy, -0.010), rotation=(0, math.pi * 0.5, 0), mat=mat_tire, parent=grp, bevel=0.0)


def _build_distinct_atc(variant: str, loc, m, parent):
    """Dựng 4 tháp kiểm soát không lưu khác biệt rõ ràng cho 4 sân bay (RV-045 #73-#76)."""
    tx, ty, z0 = loc
    if variant == "noi_bai":
        # Nội Bài: Tháp trắng cổ loe bát giác + cabin kính vòm thấp + ăng-ten đỏ trắng
        create_cylinder("NBA_Base", 0.068, 0.052, 0.12, 8, (tx, ty, z0 + 0.06), mat=m["stone"], parent=parent)
        create_cylinder("NBA_Shaft", 0.044, 0.036, 0.50, 8, (tx, ty, z0 + 0.37), mat=m["concrete_white"], parent=parent)
        create_cylinder("NBA_Collar", 0.036, 0.082, 0.07, 8, (tx, ty, z0 + 0.65), mat=m["roof_copper"], parent=parent)
        create_cylinder("NBA_Cab", 0.086, 0.096, 0.075, 8, (tx, ty, z0 + 0.72), mat=m["terminal_glass"], parent=parent)
        create_cylinder("NBA_Roof", 0.104, 0.025, 0.032, 8, (tx, ty, z0 + 0.775), mat=m["concrete_white"], parent=parent)
        create_cylinder("NBA_Spire", 0.008, 0.003, 0.11, 6, (tx, ty, z0 + 0.84), mat=m["wood_red"], parent=parent)
    elif variant == "tan_son_nhat":
        # Tân Sơn Nhất: Tháp bê tông SÁNG cao, thân vát khối hộp + cabin 2 tầng lệch nhịp đặc trưng
        create_crisp_box("TSN_Plinth", (0.14, 0.14, 0.14), (tx, ty, z0 + 0.07), mat=m["concrete_white"], parent=parent)
        create_cylinder("TSN_Shaft", 0.058, 0.048, 0.54, 6, (tx, ty, z0 + 0.41), mat=m["cream"], parent=parent)
        create_crisp_box("TSN_MidDeck", (0.135, 0.135, 0.024), (tx, ty, z0 + 0.64), mat=m["concrete_white"], parent=parent)
        create_cylinder("TSN_CabGlass", 0.092, 0.108, 0.082, 10, (tx, ty, z0 + 0.72), mat=m["terminal_glass"], parent=parent)
        create_cylinder("TSN_CabRoof", 0.115, 0.105, 0.026, 10, (tx, ty, z0 + 0.772), mat=m["concrete_white"], parent=parent)
        create_cylinder("TSN_Radar", 0.028, 0.028, 0.045, 10, (tx, ty, z0 + 0.805), mat=m["steel"], parent=parent)
    elif variant == "da_nang":
        # Đà Nẵng: Tháp thép/kính xanh lam lục giác kép nổi bật ở mũi cảng
        create_cylinder("DAD_Base", 0.074, 0.062, 0.10, 10, (tx, ty, z0 + 0.05), mat=m["stone_dark"], parent=parent)
        create_cylinder("DAD_RibShaft", 0.042, 0.042, 0.46, 12, (tx, ty, z0 + 0.33), mat=m["steel"], parent=parent)
        create_cylinder("DAD_LowRing", 0.072, 0.072, 0.036, 12, (tx, ty, z0 + 0.52), mat=m["roof_teal"], parent=parent)
        create_cylinder("DAD_Cab", 0.078, 0.094, 0.076, 12, (tx, ty, z0 + 0.61), mat=m["terminal_glass"], parent=parent)
        create_cylinder("DAD_Cap", 0.098, 0.058, 0.028, 12, (tx, ty, z0 + 0.66), mat=m["roof_teal"], parent=parent)
        create_cylinder("DAD_Mast", 0.008, 0.003, 0.09, 6, (tx, ty, z0 + 0.715), mat=m["steel"], parent=parent)
    else:
        # Cam Ranh: Tháp cánh buồm cong trắng-xanh kiểu hàng hải
        create_crisp_box("CXR_SailL", (0.024, 0.095, 0.58), (tx - 0.035, ty, z0 + 0.29), mat=m["concrete_white"], parent=parent)
        create_crisp_box("CXR_SailR", (0.024, 0.095, 0.58), (tx + 0.035, ty, z0 + 0.29), mat=m["concrete_white"], parent=parent)
        create_cylinder("CXR_Core", 0.032, 0.028, 0.54, 8, (tx, ty, z0 + 0.27), mat=m["steel"], parent=parent)
        create_cylinder("CXR_Cab", 0.088, 0.102, 0.074, 8, (tx, ty, z0 + 0.60), mat=m["terminal_glass"], parent=parent)
        create_cylinder("CXR_WaveCap", 0.112, 0.070, 0.026, 8, (tx, ty, z0 + 0.65), mat=m["concrete_white"], parent=parent)
        create_cylinder("CXR_Mast", 0.008, 0.003, 0.09, 6, (tx, ty, z0 + 0.705), mat=m["gold"], parent=parent)


def build_sb_noi_bai():
    clear_scene()
    m = highdetail_mats()
    root = create_empty("ROOT_SB_NOI_BAI", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    _build_hd_airport_env(m, env, m["sign_noi_bai"])
    create_curved_airport_terminal("noi_bai", width=1.34, depth=0.44, height=0.36, location=(0, 0.24, 0.038), mats=m, parent=core)
    _build_distinct_atc("noi_bai", (0.58, 0.42, 0.038), m, core)
    import_sketchfab_prop(SF_A330, target_max_dim=0.60, target_tris=1750, location=(-0.22, -0.22, 0.038), rotation=(0, 0, math.radians(112)), name_prefix="VnaA330", tex_max_dim=224, parent=core)

    export_highdetail_glb(OUT_SPECIALS / "sb_noi_bai.glb")


def build_sb_da_nang():
    clear_scene()
    m = highdetail_mats()
    root = create_empty("ROOT_SB_DA_NANG", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    _build_hd_airport_env(m, env, m["sign_da_nang"])
    create_curved_airport_terminal("da_nang", width=1.30, depth=0.42, height=0.34, location=(0, 0.24, 0.038), mats=m, parent=core)
    _build_distinct_atc("da_nang", (-0.58, 0.42, 0.038), m, core)
    import_sketchfab_prop(SF_A321, target_max_dim=0.58, target_tris=1650, location=(0.18, -0.22, 0.038), rotation=(0, 0, math.radians(68)), name_prefix="VnaA321", tex_max_dim=192, parent=core)

    export_highdetail_glb(OUT_SPECIALS / "sb_da_nang.glb")


def build_sb_cam_ranh():
    clear_scene()
    m = highdetail_mats()
    root = create_empty("ROOT_SB_CAM_RANH", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    _build_hd_airport_env(m, env, m["sign_cam_ranh"], with_sea=True)
    create_curved_airport_terminal("cam_ranh", width=1.32, depth=0.42, height=0.35, location=(0, 0.24, 0.038), mats=m, parent=core)
    _build_distinct_atc("cam_ranh", (0.58, 0.42, 0.038), m, core)
    b787 = import_sketchfab_prop(SF_B787, target_max_dim=0.60, target_tris=1850, location=(-0.20, -0.20, 0.056), rotation=(0, 0, math.radians(156)), name_prefix="Bamboo787", tex_max_dim=224, parent=core)
    _add_b787_gear(b787, m["steel"], m["dark_void"])

    export_highdetail_glb(OUT_SPECIALS / "sb_cam_ranh.glb")


def build_sb_tan_son_nhat():
    clear_scene()
    m = highdetail_mats()
    root = create_empty("ROOT_SB_TAN_SON_NHAT", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    _build_hd_airport_env(m, env, m["sign_tan_son_nhat"])
    create_curved_airport_terminal("tan_son_nhat", width=1.36, depth=0.44, height=0.36, location=(0, 0.22, 0.038), mats=m, parent=core)
    _build_distinct_atc("tan_son_nhat", (-0.58, 0.42, 0.038), m, core)
    import_sketchfab_prop(SF_A330, target_max_dim=0.52, target_tris=1150, location=(-0.26, -0.23, 0.038), rotation=(0, 0, math.radians(110)), name_prefix="TsnVnaA330", tex_max_dim=160, parent=core)
    b787 = import_sketchfab_prop(SF_B787, target_max_dim=0.50, target_tris=1150, location=(0.28, -0.23, 0.056), rotation=(0, 0, math.radians(-158)), name_prefix="TsnBamboo787", tex_max_dim=160, parent=core)
    _add_b787_gear(b787, m["steel"], m["dark_void"])

    export_highdetail_glb(OUT_SPECIALS / "sb_tan_son_nhat.glb")


# ---------------------------------------------------------------------------
# 8. ĐÀ NẴNG L1 — CÙ LAO CHÀM: CHÙA HẢI TẠNG & CẦU TÀU (da_nang_l1.glb)
# ---------------------------------------------------------------------------
def build_da_nang_l1():
    clear_scene()
    m = highdetail_mats()
    root = create_empty("ROOT_DA_NANG_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    # Biển gợn sóng xanh ngọc + bãi cát cong mịn + núi đá rừng rậm Cù Lao Chàm + cây Dừa Sketchfab CC BY -> ENV_SURROUND
    create_sculpted_wave_sea("ChamBaySea", 1.56, 1.24, thickness=0.026, seg_x=20, seg_y=16, amp=0.007, mat=m["water_sea"], parent=env)
    create_sculpted_rock_mound("ChamSandShore", 0.54, 0.36, 0.065, subdivisions=18, noise_scale=2.2, noise_amp=0.10, seed=61, location=(0.04, 0.02, 0.014), mat=m["sand"], parent=env, flat_top_ratio=0.55)
    create_sculpted_rock_mound("ChamGreenMountainL", 0.42, 0.34, 0.28, subdivisions=20, noise_scale=2.8, noise_amp=0.22, seed=62, location=(-0.22, 0.26, 0.018), mat=m["leaf_moss"], parent=env, flat_top_ratio=0.15)
    create_sculpted_rock_mound("ChamGreenMountainR", 0.40, 0.34, 0.25, subdivisions=20, noise_scale=2.8, noise_amp=0.22, seed=63, location=(0.24, 0.28, 0.018), mat=m["leaf_moss"], parent=env, flat_top_ratio=0.15)
    create_sculpted_rock_mound("ChamCoastKarstRear", 0.24, 0.20, 0.20, subdivisions=18, noise_scale=3.0, noise_amp=0.20, seed=64, location=(0.0, 0.38, 0.018), mat=m["karst"], parent=env)

    # Cây dừa nhiệt đới Sketchfab CC BY ôm hai bên & sau sườn đảo + Ghe Biển VN nguyên vẹn neo cạnh cầu tàu
    palm_src = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.38, target_tris=600,
        include_prefixes=("SM_MZRa_Palm_B081",),
        location=(-0.50, 0.36, 0.08), name_prefix="ChamPalmA", tex_max_dim=128, parent=env,
    )
    clone_prop_instance(palm_src, "ChamPalmB", location=(0.50, 0.34, 0.08), rotation=(0, 0, 2.2), scale=0.92, parent=env)
    clone_prop_instance(palm_src, "ChamPalmC", location=(0.48, 0.02, 0.06), rotation=(0, 0, -1.1), scale=0.82, parent=env)
    clone_prop_instance(palm_src, "ChamPalmRear", location=(-0.02, 0.50, 0.08), rotation=(0, 0, 0.8), scale=0.95, parent=env)

    import_sketchfab_prop(
        SF_BOAT, target_max_dim=0.40, target_tris=1200, tex_max_dim=128,
        drop_prefixes=(
            "Cube.019_den", "Cube.019_anh",
            "Cube.002", "Cube.004", "Cube.006", "Cube.008", "Cube.010", "Cube.012", "Cube.014", "Cube.016", "Cube.018",
            "Vert.002", "Vert.003", "Vert.004", "Vert.005", "Vert.006", "Vert.007", "Vert.008", "Vert.009", "Vert.010",
        ),
        location=(0.18, -0.38, 0.018), rotation=(0, 0, math.radians(-18)),
        name_prefix="ChamFishingBoat", parent=env,
    )

    # Quần thể Chùa Hải Tạng cổ kính + Bờ kè đá + Bức bình phong chạm khắc + Cầu tàu gỗ lát từng ván -> CORE_MAIN
    create_crisp_box("PagodaStoneTerrace", (0.82, 0.60, 0.065), (0, 0.16, 0.12), mat=m["ashlar"], parent=core)
    create_turned_balustrade("FrontTerraceRail", length=0.72, height=0.072, posts=7, location=(0, -0.14, 0.152), mat_rail=m["stone"], mat_baluster=m["concrete_white"], mat_lotus=m["gold"], parent=core)
    create_crisp_arched_wall("HaiTangTamQuan", width=0.58, thickness=0.095, height=0.22, arch_count=3, arch_height_ratio=0.72, arch_width_ratio=0.56, arch_shape="round", location=(0, -0.02, 0.152), mat_wall=m["ashlar"], mat_recess=m["dark_void"], parent=core)
    create_ribbed_vn_roof("TamQuanRoof", width=0.66, depth=0.20, height=0.13, location=(0, -0.02, 0.37), curve_dip=0.22, corner_upturn=0.045, ridge_ratio=0.45, tile_ribs_3d=10, mat_roof=m["hoian_roof"], mat_ridge=m["lime_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    create_crisp_box("PagodaSanctuary", (0.62, 0.32, 0.24), (0, 0.24, 0.27), mat=m["hoian_pink"], parent=core)
    # Khung cửa Tam quan & mặt tiền Chùa Hải Tạng 3 cửa gỗ cổ rõ nét
    for dx in (-0.18, 0.0, 0.18):
        create_crisp_box(f"PagodaDoorF_{dx:.2f}", (0.088, 0.022, 0.155), (dx, 0.075, 0.235), mat=m["wood_dark"], parent=core)
        create_crisp_box(f"PagodaDoorTrim_{dx:.2f}", (0.104, 0.016, 0.168), (dx, 0.078, 0.238), mat=m["ashlar"], parent=core)
    # Thuyền thúng chai tròn đan tre nổi đặc trưng Cù Lao Chàm (RV-045 #63)
    for idx, (tx, ty) in enumerate(((-0.44, -0.28), (-0.54, -0.40), (-0.38, -0.44))):
        create_cylinder(f"ThungChaiBowl_{idx}", 0.044, 0.058, 0.024, 10, (tx, ty, 0.024), mat=m["wood_dark"], parent=env, bevel=0.0)
        create_cylinder(f"ThungChaiRim_{idx}", 0.058, 0.056, 0.008, 10, (tx, ty, 0.036), mat=m["sand"], parent=env, bevel=0.0)
    for sx in (-0.24, -0.12, 0.12, 0.24):
        create_cylinder(f"PagodaCol_{sx:.2f}", 0.014, 0.014, 0.24, 8, (sx, 0.08, 0.27), mat=m["wood_red"], parent=core, bevel=0.0)
    create_ribbed_vn_roof("PagodaHeroRoof", width=0.74, depth=0.42, height=0.19, location=(0, 0.24, 0.39), curve_dip=0.24, corner_upturn=0.06, ridge_ratio=0.46, tile_ribs_3d=12, mat_roof=m["hoian_roof"], mat_ridge=m["lime_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    # Lư hương đá giữa sân & Bức bình phong cổ mái ngói hài hòa (thay cho khối hộp trắng trơ)
    create_cylinder("PagodaIncenseUrn", 0.032, 0.042, 0.065, 10, (0.0, -0.09, 0.185), mat=m["bronze"], parent=core, bevel=0.0)
    create_crisp_box("SpiritScreenFrame", (0.16, 0.032, 0.072), (-0.22, -0.08, 0.188), mat=m["ashlar"], parent=core)
    create_crisp_box("SpiritScreenPanel", (0.12, 0.038, 0.048), (-0.22, -0.08, 0.188), mat=m["hoian_pink"], parent=core)
    create_crisp_box("SpiritScreenCap", (0.18, 0.044, 0.016), (-0.22, -0.08, 0.230), mat=m["hoian_roof"], parent=core)
    for ip in range(10):
        py = -0.14 - ip * 0.042
        create_crisp_box(f"PierPlank_{ip}", (0.17, 0.036, 0.018), (-0.22, py, 0.088), mat=m["wood_dark"], parent=core)
    for sx in (-0.28, -0.16):
        create_crisp_box(f"PierStringer_{sx:.2f}", (0.022, 0.42, 0.022), (sx, -0.33, 0.072), mat=m["wood_dark"], parent=core)
        for py in (-0.18, -0.32, -0.46):
            create_cylinder(f"PierPile_{sx:.2f}_{py:.2f}", 0.013, 0.011, 0.085, 8, (sx, py, 0.045), mat=m["wood_dark"], parent=core, bevel=0.0)

    export_highdetail_glb(OUT_LANDMARKS / "da_nang_l1.glb")


# ---------------------------------------------------------------------------
# 9. QUẢNG TRỊ L1 — THÀNH CỔ QUẢNG TRỊ (quang_tri_l1.glb)
# ---------------------------------------------------------------------------
def build_quang_tri_l1():
    from build_arch_scenes_m2 import build_quang_tri_l1 as _build
    return _build()


# ---------------------------------------------------------------------------
# 10. QUẢNG TRỊ L2 — NGHĨA TRANG LIỆT SĨ TRƯỜNG SƠN (quang_tri_l2.glb)
# ---------------------------------------------------------------------------
def build_quang_tri_l2():
    clear_scene()
    m = highdetail_mats()
    root = create_empty("ROOT_QUANG_TRI_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    # Đồi Bến Tắt hữu cơ giật cấp + 48 mộ phần 2 cấp xếp ngay ngắn + rừng thông xanh -> ENV_SURROUND
    create_sculpted_rock_mound("BenTatHillLow", 0.78, 0.62, 0.09, subdivisions=24, noise_scale=1.8, noise_amp=0.10, seed=81, location=(0, 0, 0), mat=m["grass"], parent=env, flat_top_ratio=0.70)
    create_sculpted_rock_mound("BenTatHillUpper", 0.64, 0.42, 0.14, subdivisions=22, noise_scale=2.0, noise_amp=0.10, seed=82, location=(0, 0.18, 0.02), mat=m["grass"], parent=env, flat_top_ratio=0.65)
    # Hàng mộ phần DÃN CÁCH THOÁNG (3 hàng x 3 cột mỗi bên) + Cây thông chóp nhọn Trường Sơn (RV-045 #50)
    for row_y in (-0.42, -0.25, -0.08):
        for sx in (-0.60, -0.42, -0.24, 0.24, 0.42, 0.60):
            create_crisp_box(f"TombPlinth_{sx:.2f}_{row_y:.2f}", (0.056, 0.072, 0.024), (sx, row_y, 0.066), mat=m["stone_dark"], parent=env)
            create_crisp_box(f"TombStone_{sx:.2f}_{row_y:.2f}", (0.038, 0.022, 0.044), (sx, row_y + 0.018, 0.092), mat=m["concrete_white"], parent=env)
    from kitbash_vn_hd_extra import create_pine_tree_hd
    for tx, ty, sd in [(-0.56, 0.36, 85), (0.56, 0.36, 86), (-0.58, 0.08, 87), (0.58, 0.08, 88)]:
        create_pine_tree_hd(f"BenTatPine_{sd}", 0.26, 0.09, (tx, ty, 0.08), m["wood_dark"], m["leaf"], parent=env, seed=sd)

    # Trục nghi lễ: Cầu thang rộng + Lan can con tiện + Vòm lụa đỏ uốn cong che Nhà Bia (theo ref_01.jpg!) + Đài 3 cánh trắng vút -> CORE_MAIN
    create_crisp_box("RitualAvenue", (0.36, 0.46, 0.035), (0, -0.28, 0.070), mat=m["stone"], parent=core)
    create_stepped_stairs("MemorialGrandStairs", 0.38, 0.28, 0.10, steps=6, location=(0, -0.10, 0.075), mat_step=m["stone"], mat_wall=m["concrete_white"], mat_finial=m["gold"], parent=core, with_walls=True)
    create_crisp_box("MainSanctuaryTerrace", (0.78, 0.56, 0.06), (0, 0.24, 0.145), mat=m["stone"], parent=core)
    create_turned_balustrade("TerraceFrontRail", length=0.34, height=0.072, posts=5, location=(0, 0.02, 0.175), mat_rail=m["concrete_white"], mat_baluster=m["stone"], parent=core)

    # Cổng vòm lụa đỏ uốn cong & Nhà bia mái cong đặc trưng giữa nghĩa trang Trường Sơn (như ảnh Wikimedia)
    create_crisp_box("ShrineBase", (0.20, 0.18, 0.09), (0, 0.08, 0.22), mat=m["ashlar"], parent=core)
    create_ribbed_vn_roof("ShrineCurvedRoof", width=0.25, depth=0.23, height=0.09, location=(0, 0.08, 0.265), curve_dip=0.22, corner_upturn=0.032, ridge_ratio=0.38, tile_ribs_3d=10, mat_roof=m["hoian_roof"], mat_ridge=m["lime_white"], add_dragons=True, parent=core)
    create_cylinder("IncenseUrnBronze", 0.042, 0.056, 0.09, 10, (0, -0.02, 0.215), mat=m["bronze"], parent=core, bevel=0.0)
    # Vòng cung đỏ biểu tượng ngọn lửa/nón lá ôm phía sau Nhà bia
    for i in range(9):
        t = -1.0 + 2.0 * i / 8.0
        ax = t * 0.22
        az = 0.34 + 0.11 * math.cos(t * math.pi * 0.5)
        create_crisp_box(f"RedRibbonArch_{i}", (0.072, 0.036, 0.034), (ax, 0.14, az), rotation=(0, t * 0.52, 0), mat=m["wood_red"], parent=core)
    for sx in (-1, 1):
        create_crisp_box(f"RedArchLeg_{sx}", (0.044, 0.044, 0.20), (sx * 0.24, 0.14, 0.26), mat=m["wood_red"], parent=core)

    # Đài Tưởng Niệm Trắng 3 cánh rỗng vươn cao uy nghi phía sau (+Y) + 2 nhà bia phụ
    for wing_ang in (0, 120, 240):
        ra = math.radians(wing_ang)
        wx = math.sin(ra) * 0.12
        wy = 0.34 - math.cos(ra) * 0.12
        create_crisp_box(f"ObeliskFin_{wing_ang}", (0.095, 0.14, 0.86), (wx, wy, 0.58), rotation=(0.12 * math.cos(ra), 0.12 * math.sin(ra), ra), mat=m["concrete_white"], parent=core)
    create_cylinder("ObeliskCrownGold", 0.064, 0.064, 0.032, 5, (0, 0.34, 0.99), rotation=(math.pi * 0.5, 0, 0), mat=m["gold"], parent=core, bevel=0.0)

    export_highdetail_glb(OUT_LANDMARKS / "quang_tri_l2.glb")


# ---------------------------------------------------------------------------
# 11. QUẢNG TRỊ L3 — HANG SƠN ĐOÒNG (quang_tri_l3.glb)
# ---------------------------------------------------------------------------
def build_quang_tri_l3():
    """Cảnh dựng lại theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-9-khoi-nui-da-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_quang_tri_l3()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build Batch 1B High-Detail (3 Extremes + 4 Airports + 4 Landmarks)")
    parser.add_argument("--only", default="", help="Comma-separated IDs")
    args = parser.parse_args(argv)
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    builders = [
        ("cuc_nam", build_cuc_nam),
        ("cuc_tay", build_cuc_tay),
        ("cuc_dong", build_cuc_dong),
        ("sb_noi_bai", build_sb_noi_bai),
        ("sb_da_nang", build_sb_da_nang),
        ("sb_cam_ranh", build_sb_cam_ranh),
        ("sb_tan_son_nhat", build_sb_tan_son_nhat),
        ("da_nang_l1", build_da_nang_l1),
        ("quang_tri_l1", build_quang_tri_l1),
        ("quang_tri_l2", build_quang_tri_l2),
        ("quang_tri_l3", build_quang_tri_l3),
    ]
    built = []
    for bid, fn in builders:
        if only and bid not in only:
            continue
        fn()
        built.append(bid)
    print(f"[build_batch1b_hd] Hoàn tất xuất {len(built)} công trình High-Detail: {', '.join(built)}")


if __name__ == "__main__":
    main()
