"""
Nâng cấp High-Detail 18 công trình Đợt 4 — Vùng Miền Trung (62 -> 80 / 110):
  1. thanh_hoa_l1  — Cầu Hàm Rồng (cầu thép Warren 2 nhịp giữa hẻm núi Rồng · sông Mã · đá tảng)
  2. thanh_hoa_l2  — Chính Điện Cố Đô Lam Kinh (2 tầng mái đao cong · sân gạch · cột son · biển đỏ)
  3. thanh_hoa_l3  — Cổng Nam Thành Nhà Hồ (đá xanh khối lớn 3 vòm cuốn · tường đất cỏ xanh)
  4. nghe_an_l1    — Cổng Tiền Môn Thành Cổ Vinh (cổng gạch Vauban · lầu canh · hào nước & cầu đá)
  5. nghe_an_l2    — Tượng Đài Bác Hồ (Quảng Trường Vinh · phù điêu núi Chung · tượng đồng vàng · cờ)
  6. nghe_an_l3    — Nhà Tranh Làng Sen (Kim Liên · nhà 5 gian mái tranh · hàng rào tre · ao sen · cọ)
  7. ha_tinh_l1    — Khu Lưu Niệm Đại Thi Hào Nguyễn Du (Tam Quan · ao sen · chính điện cổ · đỉnh đồng)
  8. ha_tinh_l2    — Cổng Vòm Chùa Hương Tích (sườn núi Hồng Lĩnh · bậc đá leo cao · Tam Quan & chùa)
  9. ha_tinh_l3    — Tháp Chuông & Đài Tưởng Niệm Ngã Ba Đồng Lộc (tháp chuông trắng · đài chiến thắng)
 10. hue_l1        — Cầu Trường Tiền (6 nhịp vòm thép parabol bạc · sông Hương · thuyền nan)
 11. hue_l2        — Tháp Phước Duyên (Chùa Thiên Mụ · tháp bát giác 7 tầng gạch đỏ mái hoàng lưu ly)
 12. hue_l3        — Ngọ Môn & Lầu Ngũ Phụng (Đại Nội Huế · 5 cửa vòm · mái hoàng lưu ly · hào sen)
 13. quang_ngai_l1 — Nhà Thờ Gỗ Kon Tum (gỗ đen Gothic · cửa hoa hồng · 5 mái nhọn hiên bên · thánh giá)
 14. quang_ngai_l2 — Cổng Tò Vò & Hải Đăng Đảo Lý Sơn (vòm đá bazan đen · sóng biển · hải đăng đỏ-trắng)
 15. quang_ngai_l3 — Tượng Đài Hải Đội Hoàng Sa Kiêm Quản Bắc Hải (3 tượng đồng hướng Biển Đông · cờ VN)
 16. khanh_hoa_l1  — Tháp Chăm Po Klong Garai (3 tháp gạch Chăm cam đất trên đồi đá khô)
 17. khanh_hoa_l2  — Tháp Trầm Hương (Nha Trang · cánh sen hồng vươn cao bên bờ biển xanh & hàng cọ)
 18. khanh_hoa_l3  — Quần Thể Tháp Bà Ponagar (10 cột bát giác Mandapa · bậc đá · 3 tháp gạch Chăm cổ)

Chạy bằng Blender 5.1.2 (MSI):
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" --python-exit-code 1 -b -P scripts/blender/build_batch4_central.py
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in os.sys.path:
    os.sys.path.insert(0, str(THIS_DIR))

from kitbash_vn_arch import (
    create_crisp_arched_wall,
    create_crisp_box,
    create_curved_lotus_petal,
    create_stepped_stairs,
    create_straight_hip_roof,
    create_uv_box,
    create_waving_flag,
)
from kitbash_vn_hd_extra import (
    batch2_hd_mats,
    create_b2_tree,
    create_bailey_truss_bridge,
    create_bronze_incense_burner,
    create_pine_tree_hd,
    create_sculpted_figure_group_hd,
    create_sculpted_hillside,
    create_sculpted_karst_islet,
    create_two_sided_vn_gate_hd,
    create_vn_stupa_tier_roof,
    export_hd_batch_glb,
)
from kitbash_vn_highdetail import (
    OUT_LANDMARKS,
    SKETCHFAB_DIR,
    clone_prop_instance,
    create_ribbed_vn_roof,
    create_sculpted_rock_mound,
    create_sculpted_wave_sea,
    create_turned_balustrade,
    import_sketchfab_prop,
)
from lib_diorama import clear_scene, create_cylinder, create_empty


def _delegate_scene(mod_name: str, dict_name: str, lid: str):
    import importlib
    return getattr(importlib.import_module(mod_name), dict_name)[lid]()

SF_ROCKS_PACK = SKETCHFAB_DIR / "prop_rocks_pack" / "3c14c9eb84a94cd1a353849607ea2550.glb"
SF_TROPICAL = SKETCHFAB_DIR / "prop_tropical_plants" / "2f093afb792742438f0f7ba7eaab90f0.glb"
SF_ROWBOAT = SKETCHFAB_DIR / "prop_rowboat" / "a336c8f713204c6581c2c0b624644b08.glb"


def _add_plaque(name: str, w: float, h: float, loc, mat_back, mat_face, parent):
    create_crisp_box(f"{name}_Back", (w + 0.022, 0.020, h + 0.014), (loc[0], loc[1] + 0.011, loc[2]), mat=mat_back, parent=parent)
    create_uv_box(name, (w, 0.012, h), loc, mat=mat_face, parent=parent)


def _add_lamp_post(name: str, loc, h: float, m: dict, parent):
    create_cylinder(f"{name}_Base", 0.015, 0.011, 0.036, 7, (loc[0], loc[1], loc[2] + 0.018), mat=m["stone_dark"], parent=parent, bevel=0.0)
    create_cylinder(f"{name}_Pole", 0.005, 0.004, h, 6, (loc[0], loc[1], loc[2] + 0.036 + h * 0.5), mat=m["stone_dark"], parent=parent, bevel=0.0)
    create_cylinder(f"{name}_Globe", 0.014, 0.014, 0.022, 7, (loc[0], loc[1], loc[2] + 0.036 + h + 0.01), mat=m["led_warm"], parent=parent, bevel=0.0)


def _add_cham_tower(name: str, base_w: float, h: float, loc, m: dict, parent, with_vestibule: bool = True):
    """Tháp Chăm giật cấp 3 tầng điển hình (Po Klong Garai / Ponagar) bằng gạch Chăm cam đất."""
    x, y, z0 = loc
    create_crisp_box(f"{name}_Plinth", (base_w * 1.16, base_w * 1.16, 0.055), (x, y, z0 + 0.0275), mat=m["stone_dark"], parent=parent)
    body_h = h * 0.52
    create_crisp_box(f"{name}_Body", (base_w, base_w, body_h), (x, y, z0 + 0.055 + body_h * 0.5), mat=m["cham_brick"], parent=parent)
    # 4 trụ góc nổi tạo gờ bóng đổ chuẩn kiến trúc Champa
    for sx in (-1, 1):
        for sy in (-1, 1):
            create_crisp_box(f"{name}_Pil_{sx}_{sy}", (base_w * 0.14, base_w * 0.14, body_h * 1.02), (x + sx * base_w * 0.48, y + sy * base_w * 0.48, z0 + 0.055 + body_h * 0.5), mat=m["terracotta_carved"], parent=parent)
    create_crisp_arched_wall(f"{name}_Door", width=base_w * 0.72, thickness=0.04, height=body_h * 0.74, arch_count=1, arch_height_ratio=0.78, arch_width_ratio=0.46, arch_shape="pointed", location=(x, y - base_w * 0.51, z0 + 0.055), mat_wall=m["cham_brick"], mat_recess=m["dark_void"], parent=parent)
    if with_vestibule:
        create_crisp_box(f"{name}_Vest", (base_w * 0.56, base_w * 0.44, body_h * 0.68), (x, y - base_w * 0.66, z0 + 0.055 + body_h * 0.34), mat=m["cham_brick"], parent=parent)
        create_straight_hip_roof(f"{name}_VestRoof", base_w * 0.62, base_w * 0.50, h * 0.12, location=(x, y - base_w * 0.66, z0 + 0.055 + body_h * 0.68), ridge_ratio=0.55, mat_roof=m["terracotta_carved"], mat_trim=m["stone"], parent=parent)
    # 3 tầng mái giật cấp + 4 góc tháp nhỏ (akalasha)
    cur_z = z0 + 0.055 + body_h
    for ti, (tw_r, th_r) in enumerate([(0.82, 0.16), (0.60, 0.14), (0.38, 0.12)]):
        tw = base_w * tw_r
        th = h * th_r
        create_crisp_box(f"{name}_Cornice_{ti}", (tw * 1.12, tw * 1.12, 0.022), (x, y, cur_z + 0.011), mat=m["terracotta_carved"], parent=parent)
        create_crisp_box(f"{name}_Tier_{ti}", (tw, tw, th), (x, y, cur_z + 0.022 + th * 0.5), mat=m["cham_brick"], parent=parent)
        for sx in (-1, 1):
            for sy in (-1, 1):
                create_cylinder(f"{name}_Corner_{ti}_{sx}_{sy}", tw * 0.13, tw * 0.04, th * 0.90, 6, (x + sx * tw * 0.48, y + sy * tw * 0.48, cur_z + 0.022 + th * 0.45), mat=m["terracotta_carved"], parent=parent, bevel=0.0)
        cur_z += 0.022 + th
    create_cylinder(f"{name}_Finial", base_w * 0.16, 0.012, h * 0.14, 8, (x, y, cur_z + h * 0.07), mat=m["stone"], parent=parent, bevel=0.0)


# ---------------------------------------------------------------------------
# 1. THANH HÓA L1 — CẦU HÀM RỒNG (thanh_hoa_l1.glb)
# ---------------------------------------------------------------------------
def build_thanh_hoa_l1():
    """Cảnh dựng lại theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-9-khoi-nui-da-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_thanh_hoa_l1()


# ---------------------------------------------------------------------------
# 2. THANH HÓA L2 — CHÍNH ĐIỆN CỐ ĐÔ LAM KINH (thanh_hoa_l2.glb)
# ---------------------------------------------------------------------------
def build_thanh_hoa_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_THANH_HOA_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("LK_Grass", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("LK_Court", (1.16, 0.96, 0.03), (0, 0.02, 0.048), mat=m["ashlar"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.62, 0.42), (0.62, 0.42), (-0.64, 0.04), (0.64, 0.04), (-0.60, -0.34), (0.60, -0.34)]):
        create_b2_tree(f"LK_Lim_{idx}", 0.26, 0.105, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"] if idx % 2 else m["leaf"], parent=env, seed=31 + idx * 7)

    create_crisp_box("LK_Base", (0.98, 0.64, 0.09), (0, 0.12, 0.09), mat=m["stone"], parent=core)
    create_stepped_stairs("LK_Steps", 0.34, 0.20, 0.085, steps=4, location=(0, -0.28, 0.05), mat_step=m["stone"], with_walls=True, parent=core)
    for sx in (-1, 1):
        create_turned_balustrade(f"LK_Rail_{sx}", 0.30, 0.068, 4, location=(sx * 0.32, -0.18, 0.135), mat_rail=m["stone"], mat_baluster=m["concrete_white"], parent=core)
    create_crisp_box("LK_HallBody", (0.86, 0.46, 0.24), (0, 0.14, 0.255), mat=m["wood_red"], parent=core)
    for cx in (-0.34, -0.20, -0.07, 0.07, 0.20, 0.34):
        create_cylinder(f"LK_Col_{cx:.2f}", 0.015, 0.014, 0.23, 8, (cx, -0.095, 0.25), mat=m["wood_red"], parent=core, bevel=0.0)
    _add_plaque("LK_Plaque", 0.30, 0.072, (0, -0.106, 0.35), m["wood_dark"], m["plq_lam_kinh"], core)
    create_ribbed_vn_roof("LK_Roof1", width=1.04, depth=0.62, height=0.16, location=(0, 0.14, 0.375), curve_dip=0.24, corner_upturn=0.058, ridge_ratio=0.56, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    create_ribbed_vn_roof("LK_Roof2", width=0.68, depth=0.40, height=0.13, location=(0, 0.14, 0.52), curve_dip=0.22, corner_upturn=0.044, ridge_ratio=0.46, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    create_bronze_incense_burner("LK_Inc", scale=0.78, location=(0, -0.44, 0.062), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "thanh_hoa_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 3. THANH HÓA L3 — CỔNG NAM THÀNH NHÀ HỒ (thanh_hoa_l3.glb)
# ---------------------------------------------------------------------------
def build_thanh_hoa_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_THANH_HOA_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("TH3_Lawn", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("TH3_Road", (0.48, 1.22, 0.018), (0, 0, 0.044), mat=m["sandbag_earth"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"TH3_Rampart_{sx}", (0.28, 0.30, 0.19), (sx * 0.64, 0.06, 0.13), mat=m["ho_granite"], parent=env)
        create_crisp_box(f"TH3_RampGrass_{sx}", (0.28, 0.28, 0.045), (sx * 0.64, 0.06, 0.24), mat=m["leaf_moss"], parent=env)
        create_b2_tree(f"TH3_TreeF_{sx}", 0.22, 0.095, (sx * 0.56, -0.34, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=41 + sx * 9)
        create_b2_tree(f"TH3_TreeB_{sx}", 0.24, 0.10, (sx * 0.52, 0.44, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=51 + sx * 7)
    r_src = import_sketchfab_prop(
        SF_ROCKS_PACK, target_max_dim=0.22, target_tris=420, location=(-0.38, -0.40, 0.04),
        parent=env, name_prefix="TH3_Rock", include_prefixes=("Rock01", "Rock02"), tex_max_dim=160,
    )
    clone_prop_instance(r_src, "TH3_Rock_R", location=(0.38, -0.40, 0.04), rotation=(0, 0, 1.9), scale=0.88, parent=env)

    # Cổng Nam Thành Nhà Hồ chuẩn ảnh thật: 3 vòm cuốn đá xanh với vòm giữa CAO & RỘNG hơn hẳn 2 vòm bên, đỉnh tường phẳng cổ kính (KHÔNG đặt khối rời trên đỉnh)
    ht = 0.18
    for side, sy, rz in (("F", -ht * 0.5, 0.0), ("B", ht * 0.5, math.pi)):
        create_crisp_arched_wall(
            f"HoGateC_{side}", width=0.42, thickness=ht, height=0.40, arch_count=1,
            arch_height_ratio=0.78, arch_width_ratio=0.60, arch_shape="round",
            location=(0.0, 0.06 + sy, 0.04), rotation=(0, 0, rz),
            mat_wall=m["ho_granite"], mat_recess=m["dark_void"], parent=core,
        )
        for sgn in (-1, 1):
            create_crisp_arched_wall(
                f"HoGateS_{side}_{sgn}", width=0.31, thickness=ht, height=0.40, arch_count=1,
                arch_height_ratio=0.58, arch_width_ratio=0.48, arch_shape="round",
                location=(sgn * 0.365, 0.06 + sy, 0.04), rotation=(0, 0, rz),
                mat_wall=m["ho_granite"], mat_recess=m["dark_void"], parent=core,
            )
    # Trụ góc & phân khoang đá xanh nguyên khối + gờ đỉnh phẳng phong hóa tự nhiên
    for px in (-0.52, -0.21, 0.21, 0.52):
        create_crisp_box(f"HoPier_{px:.2f}", (0.068, 0.40, 0.39), (px, 0.06, 0.235), mat=m["ho_granite"], parent=core)
        for ci, cz in enumerate((0.12, 0.24, 0.36)):
            create_crisp_box(f"HoPierCourse_{px:.2f}_{ci}", (0.082, 0.415, 0.065), (px, 0.06, cz), mat=m["stone_dark"] if ci % 2 else m["ho_granite"], parent=core)
    crest_blocks = [
        (-0.46, 0.20, 0.056, 0.448),
        (-0.24, 0.21, 0.044, 0.442),
        (0.00, 0.24, 0.052, 0.446),
        (0.24, 0.20, 0.042, 0.441),
        (0.46, 0.20, 0.058, 0.450),
    ]
    for bi, (bx, bw, bh, bz) in enumerate(crest_blocks):
        create_crisp_box(f"HoTopBlock_{bi}", (bw, 0.40, bh), (bx, 0.06, bz), mat=m["ho_granite"] if bi % 2 == 0 else m["stone_dark"], parent=core)
    _add_plaque("TH3_Plaque", 0.28, 0.066, (-0.36, -0.26, 0.095), m["stone_dark"], m["plq_thanh_nha_ho"], core)

    export_hd_batch_glb(OUT_LANDMARKS / "thanh_hoa_l3.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 4. NGHỆ AN L1 — CỔNG TIỀN MÔN THÀNH CỔ VINH (nghe_an_l1.glb)
# ---------------------------------------------------------------------------
def build_nghe_an_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_NGHE_AN_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("NA1_Lawn", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_sculpted_wave_sea("VinhMoat", 1.54, 0.36, thickness=0.044, seg_x=22, seg_y=10, amp=0.005, location=(0, -0.34, 0.008), mat=m["water_jade"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.62, 0.42), (0.62, 0.42), (-0.64, 0.06), (0.64, 0.06), (-0.58, -0.50), (0.58, -0.50)]):
        create_b2_tree(f"NA1_Tree_{idx}", 0.22, 0.095, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"] if idx % 2 else m["leaf"], parent=env, seed=61 + idx * 7)

    create_crisp_box("MoatBridgeDeck", (0.34, 0.44, 0.036), (0, -0.34, 0.056), mat=m["stone"], parent=core)
    for sx in (-0.16, 0.16):
        create_turned_balustrade(f"MoatRail_{sx:.2f}", 0.40, 0.062, 5, location=(sx, -0.34, 0.072), rotation=(0, 0, math.pi * 0.5), mat_rail=m["stone"], mat_baluster=m["concrete_white"], parent=core)
    create_two_sided_vn_gate_hd("VinhGate", 0.62, 0.30, 0.36, arch_count=1, location=(0, 0.08, 0.04), mat_wall=m["terracotta_carved"], mat_recess=m["dark_void"], mat_trim=m["old_plaster"], mat_door=m["wood_red"], parent=core)
    for sx in (-1, 1):
        create_crisp_box(f"VinhWing_{sx}", (0.32, 0.20, 0.26), (sx * 0.46, 0.08, 0.17), mat=m["terracotta_carved"], parent=core)
        create_crisp_box(f"VinhWingCap_{sx}", (0.34, 0.22, 0.024), (sx * 0.46, 0.08, 0.31), mat=m["stone"], parent=core)
    create_crisp_box("VinhPavWall", (0.42, 0.26, 0.18), (0, 0.08, 0.49), mat=m["ochre_french"], parent=core)
    create_ribbed_vn_roof("VinhPavRoof", width=0.54, depth=0.36, height=0.14, location=(0, 0.08, 0.58), curve_dip=0.24, corner_upturn=0.048, ridge_ratio=0.46, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "nghe_an_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 5. NGHỆ AN L2 — TƯỢNG ĐÀI BÁC HỒ (QUẢNG TRƯỜNG VINH) (nghe_an_l2.glb)
# ---------------------------------------------------------------------------
def build_nghe_an_l2():
    """Cảnh tượng đài dựng theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-tuong-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_nghe_an_l2()


# ---------------------------------------------------------------------------
# 6. NGHỆ AN L3 — NHÀ TRANH LÀNG SEN (KIM LIÊN) (nghe_an_l3.glb)
# ---------------------------------------------------------------------------
def build_nghe_an_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_NGHE_AN_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("LS_Yard", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_sculpted_wave_sea("LotusPond", 0.72, 0.34, thickness=0.042, seg_x=16, seg_y=10, amp=0.004, location=(0.24, -0.38, 0.008), mat=m["water_jade"], parent=env)
    for lx, ly in [(0.08, -0.36), (0.24, -0.40), (0.40, -0.35), (0.30, -0.30)]:
        create_cylinder(f"LotusPad_{lx:.2f}", 0.036, 0.036, 0.008, 8, (lx, ly, 0.052), mat=m["leaf_moss"], parent=env, bevel=0.0)
        create_cylinder(f"LotusFl_{lx:.2f}", 0.014, 0.006, 0.018, 6, (lx, ly, 0.062), mat=m["blossom_pink"], parent=env, bevel=0.0)
    palm_src = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.30, target_tris=480, location=(-0.56, -0.34, 0.04),
        parent=env, name_prefix="LS_Palm", include_prefixes=("SM_MZRa_Palm_B081",), drop_prefixes=("Circle_BG",), tex_max_dim=160,
    )
    clone_prop_instance(palm_src, "LS_Palm_R", location=(0.60, 0.30, 0.04), rotation=(0, 0, 1.6), scale=0.95, parent=env)
    for idx, (tx, ty) in enumerate([(-0.60, 0.36), (-0.34, 0.44), (0.28, 0.46), (0.60, -0.14)]):
        create_b2_tree(f"LS_Tree_{idx}", 0.22, 0.095, (tx, ty, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=91 + idx * 7)

    # Nhà tranh 5 gian gỗ nâu mái rơm dày + hàng rào tre/giậu râm bụt -> CORE_MAIN
    create_crisp_box("LS_Plinth", (0.86, 0.42, 0.055), (-0.04, 0.08, 0.065), mat=m["sandbag_earth"], parent=core)
    create_crisp_box("LS_HouseWall", (0.74, 0.30, 0.18), (-0.04, 0.10, 0.18), mat=m["wood_dark"], parent=core)
    for wx in (-0.28, -0.14, 0.0, 0.14, 0.28):
        create_crisp_box(f"LS_Door_{wx:.2f}", (0.065, 0.02, 0.13), (-0.04 + wx, -0.052, 0.16), mat=m["dark_void"], parent=core)
    create_ribbed_vn_roof("LS_ThatchRoof", width=0.96, depth=0.50, height=0.20, location=(-0.04, 0.08, 0.27), curve_dip=0.14, corner_upturn=0.018, ridge_ratio=0.62, tile_ribs_3d=10, mat_roof=m["thatch_roof"], mat_ridge=m["wood_dark"], mat_wood=m["wood_dark"], add_dragons=False, parent=core)
    # Hàng rào tre quanh sân
    for fi in range(11):
        fx = -0.58 + fi * 0.116
        if abs(fx + 0.32) > 0.14:
            create_crisp_box(f"FenceP_{fi}", (0.024, 0.024, 0.11), (fx, -0.18, 0.09), mat=m["sandbag_earth"], parent=core)
    create_crisp_box("FenceRailL", (0.20, 0.014, 0.014), (-0.48, -0.18, 0.11), mat=m["wood_dark"], parent=core)
    create_crisp_box("FenceRailR", (0.72, 0.014, 0.014), (0.22, -0.18, 0.11), mat=m["wood_dark"], parent=core)
    _add_plaque("LS_Plaque", 0.28, 0.066, (-0.32, -0.18, 0.19), m["wood_dark"], m["plq_lang_sen"], core)

    export_hd_batch_glb(OUT_LANDMARKS / "nghe_an_l3.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 7. HÀ TĨNH L1 — KHU LƯU NIỆM ĐẠI THI HÀO NGUYỄN DU (ha_tinh_l1.glb)
# ---------------------------------------------------------------------------
def build_ha_tinh_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_HA_TINH_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("HT1_Base", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("HT1_Court", (1.06, 0.96, 0.03), (0, 0.02, 0.048), mat=m["ashlar"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.62, 0.42), (0.62, 0.42), (-0.62, -0.34), (0.62, -0.34), (-0.64, 0.04), (0.64, 0.04)]):
        create_b2_tree(f"HT1_Tree_{idx}", 0.24, 0.095, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"] if idx % 2 else m["leaf"], parent=env, seed=101 + idx * 7)

    create_two_sided_vn_gate_hd("HT1_Gate", 0.62, 0.13, 0.22, arch_count=3, location=(0, -0.34, 0.06), mat_wall=m["ochre_french"], mat_recess=m["dark_void"], mat_trim=m["concrete_white"], mat_door=m["wood_red"], parent=core)
    create_ribbed_vn_roof("HT1_GateRoof", width=0.70, depth=0.22, height=0.11, location=(0, -0.34, 0.28), curve_dip=0.23, corner_upturn=0.044, ridge_ratio=0.44, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    create_bronze_incense_burner("HT1_Inc", scale=0.74, location=(0, -0.06, 0.062), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)
    create_crisp_box("HT1_MainHall", (0.76, 0.34, 0.22), (0, 0.26, 0.17), mat=m["ochre_french"], parent=core)
    for cx in (-0.28, -0.14, 0.0, 0.14, 0.28):
        create_cylinder(f"HT1_Col_{cx:.2f}", 0.013, 0.012, 0.21, 7, (cx, 0.09, 0.165), mat=m["wood_red"], parent=core, bevel=0.0)
    create_ribbed_vn_roof("HT1_MainRoof", width=0.88, depth=0.46, height=0.16, location=(0, 0.26, 0.28), curve_dip=0.24, corner_upturn=0.056, ridge_ratio=0.52, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "ha_tinh_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 8. HÀ TĨNH L2 — CỔNG VÒM CHÙA HƯƠNG TÍCH (ha_tinh_l2.glb)
# ---------------------------------------------------------------------------
def build_ha_tinh_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_HA_TINH_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    def _hong_linh(u, v):
        return max(0.14, 0.32 + 0.68 * max(0.0, v + 0.34))

    create_sculpted_hillside("HongLinhHill", 1.56, 1.24, 0.30, _hong_linh, seg_x=18, seg_y=14, seed=111, location=(0, 0, 0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    for idx, (tx, ty, tz) in enumerate([(-0.62, 0.36, 0.20), (0.62, 0.36, 0.20), (-0.60, -0.26, 0.06), (0.60, -0.26, 0.06)]):
        create_pine_tree_hd(f"HT2_Pine_{idx}", 0.22, 0.088, (tx, ty, tz), m["wood_dark"], m["leaf"], parent=env, seed=111 + idx * 7)

    create_stepped_stairs("HT2_Steps", 0.28, 0.44, 0.20, steps=7, location=(0, -0.28, 0.045), mat_step=m["stone"], with_walls=True, parent=core)
    create_crisp_box("HT2_Plat", (0.86, 0.56, 0.08), (0, 0.20, 0.22), mat=m["ashlar"], parent=core)
    create_two_sided_vn_gate_hd("HT2_Gate", 0.64, 0.14, 0.22, arch_count=3, location=(0, -0.02, 0.26), mat_wall=m["ochre_french"], mat_recess=m["dark_void"], mat_trim=m["concrete_white"], mat_door=m["wood_red"], parent=core)
    create_ribbed_vn_roof("HT2_GateRoof", width=0.74, depth=0.24, height=0.11, location=(0, -0.02, 0.48), curve_dip=0.23, corner_upturn=0.044, ridge_ratio=0.44, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    create_crisp_box("HT2_Hall", (0.58, 0.26, 0.20), (0, 0.30, 0.36), mat=m["ochre_french"], parent=core)
    create_ribbed_vn_roof("HT2_HallRoof", width=0.70, depth=0.38, height=0.15, location=(0, 0.30, 0.46), curve_dip=0.24, corner_upturn=0.052, ridge_ratio=0.48, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "ha_tinh_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 9. HÀ TĨNH L3 — THÁP CHUÔNG & ĐÀI TƯỞNG NIỆM NGÃ BA ĐỒNG LỘC (ha_tinh_l3.glb)
# ---------------------------------------------------------------------------
def build_ha_tinh_l3():
    """Cảnh dựng lại theo ảnh thật 22/12/2026 nằm ở build_statue_scenes.py; hàm cũ lưu ở archive/2026-12-22-4-khoi-cu/."""
    from build_statue_scenes import build_ha_tinh_l3 as build_scene
    return build_scene()


# ---------------------------------------------------------------------------
# 10. HUẾ L1 — CẦU TRƯỜNG TIỀN (hue_l1.glb)
# ---------------------------------------------------------------------------
def build_hue_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_HUE_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_sculpted_wave_sea("HuongRiver", 1.56, 1.24, thickness=0.056, seg_x=24, seg_y=18, amp=0.006, location=(0, 0, 0), mat=m["water_jade"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"HR_Bank_{sx}", (0.22, 1.24, 0.11), (sx * 0.67, 0, 0.055), mat=m["grass"], parent=env)
        create_b2_tree(f"HR_Flamboy_{sx}", 0.20, 0.095, (sx * 0.68, 0.36, 0.11), m["wood_dark"], m["poinciana_red"], parent=env, seed=131 + sx * 5)
        create_b2_tree(f"HR_Willow_{sx}", 0.18, 0.088, (sx * 0.68, -0.36, 0.11), m["wood_dark"], m["leaf_moss"], parent=env, seed=141 + sx * 7)
    import_sketchfab_prop(
        SF_ROWBOAT, target_max_dim=0.28, target_tris=1100, location=(-0.18, -0.36, 0.044),
        rotation=(0, 0, math.radians(18)), parent=env, name_prefix="Huong_Boat", drop_prefixes=("Oarlock",), tex_max_dim=160,
    )

    # 6 nhịp vòm thép parabol bạc Cầu Trường Tiền đặc trưng xứ Huế -> CORE_MAIN
    span_total = 1.28
    spans = 6
    sw = span_total / spans
    create_crisp_box("TT_Deck", (1.36, 0.24, 0.028), (0, 0.0, 0.16), mat=m["stone"], parent=core)
    for si in range(spans + 1):
        px = -span_total * 0.5 + si * sw
        create_crisp_box(f"TT_Pier_{si}", (0.042, 0.27, 0.14), (px, 0.0, 0.075), mat=m["concrete_white"], parent=core)
        _add_lamp_post(f"TT_Lamp_{si}", (px, -0.11, 0.175), 0.07, m, core)
    for si in range(spans):
        cx = -span_total * 0.5 + (si + 0.5) * sw
        for sy in (-0.105, 0.105):
            # Vòm thép cong parabol từ 6 đoạn thép + 5 thanh treo thẳng đứng
            segs = 6
            for k in range(segs):
                u0, u1 = -1.0 + 2.0 * k / segs, -1.0 + 2.0 * (k + 1) / segs
                x0, x1 = cx + u0 * sw * 0.46, cx + u1 * sw * 0.46
                z0, z1 = 0.175 + 0.155 * (1.0 - u0 * u0), 0.175 + 0.155 * (1.0 - u1 * u1)
                ln = math.hypot(x1 - x0, z1 - z0)
                ang = -math.atan2(z1 - z0, x1 - x0)
                create_crisp_box(f"TT_Arch_{si}_{sy:.2f}_{k}", (ln, 0.012, 0.016), ((x0 + x1) * 0.5, sy, (z0 + z1) * 0.5), rotation=(0, ang, 0), mat=m["steel"], parent=core)
            for k in range(1, segs):
                uk = -1.0 + 2.0 * k / segs
                xk = cx + uk * sw * 0.46
                zk = 0.175 + 0.155 * (1.0 - uk * uk)
                h_h = zk - 0.175
                if h_h > 0.02:
                    create_crisp_box(f"TT_Hang_{si}_{sy:.2f}_{k}", (0.006, 0.006, h_h), (xk, sy, 0.175 + h_h * 0.5), mat=m["steel"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "hue_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 11. HUẾ L2 — THÁP PHƯỚC DUYÊN (CHÙA THIÊN MỤ) (hue_l2.glb)
# ---------------------------------------------------------------------------
def build_hue_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_HUE_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("TM_Lawn", (1.48, 1.24, 0.045), (0, 0, 0.0225), mat=m["grass"], parent=env)
    create_crisp_box("TM_Yard", (0.86, 0.84, 0.032), (0, 0.02, 0.052), mat=m["ashlar"], parent=env)
    for sx in (-1, 1):
        create_turned_balustrade(f"TM_FenceF_{sx}", 0.30, 0.068, 4, location=(sx * 0.28, -0.38, 0.065), mat_rail=m["stone"], mat_baluster=m["concrete_white"], parent=env)
        create_turned_balustrade(f"TM_FenceS_{sx}", 0.72, 0.068, 7, location=(sx * 0.42, 0.02, 0.065), rotation=(0, 0, math.pi * 0.5), mat_rail=m["stone"], mat_baluster=m["concrete_white"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.56, 0.38), (0.56, 0.38), (-0.54, -0.26), (0.54, -0.26)]):
        create_b2_tree(f"TM_Frangipani_{idx}", 0.26, 0.125, (tx, ty, 0.045), m["wood_dark"], m["leaf_moss"] if idx % 2 else m["leaf"], parent=env, seed=151 + idx * 7)

    # Tháp Phước Duyên 7 tầng bát giác gạch cổ mái ngói hoàng lưu ly (chuẩn ảnh Wikimedia ref_01.jpg!) -> CORE_MAIN
    create_cylinder("TM_Base", 0.28, 0.26, 0.08, 8, (0, 0.02, 0.105), mat=m["stone_dark"], parent=core, bevel=0.0)
    cur_z = 0.145
    for ti in range(7):
        r = 0.215 * (1.0 - ti * 0.095)
        th = 0.145 - ti * 0.008
        create_cylinder(f"TM_Body_{ti}", r, r * 0.96, th, 8, (0, 0.02, cur_z + th * 0.5), mat=m["terracotta_carved"], parent=core, bevel=0.0)
        # Cửa vòm đen mặt trước/sau & cửa tròn mặt bên
        create_crisp_box(f"TM_DoorF_{ti}", (r * 0.50, 0.022, th * 0.62), (0, 0.02 - r * 0.93, cur_z + th * 0.36), mat=m["dark_void"], parent=core)
        create_crisp_box(f"TM_DoorB_{ti}", (r * 0.50, 0.022, th * 0.62), (0, 0.02 + r * 0.93, cur_z + th * 0.36), mat=m["dark_void"], parent=core)
        create_vn_stupa_tier_roof(f"TM_Eave_{ti}", inner_r=r * 0.88, outer_r=r * 1.24, height=0.036, sides=8, upturn=0.014, location=(0, 0.02, cur_z + th), mat_roof=m["imperial_yellow_tile"], mat_ridge=m["ridge_white"], parent=core)
        cur_z += th + 0.012
    create_cylinder("TM_Spire", 0.042, 0.008, 0.14, 8, (0, 0.02, cur_z + 0.07), mat=m["bronze_bright"], parent=core, bevel=0.0)

    export_hd_batch_glb(OUT_LANDMARKS / "hue_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 12. HUẾ L3 — NGỌ MÔN & LẦU NGŨ PHỤNG (ĐẠI NỘI HUẾ) (hue_l3.glb)
# ---------------------------------------------------------------------------
def build_hue_l3():
    from build_arch_scenes_m1 import build_hue_l3 as _build
    return _build()


# ---------------------------------------------------------------------------
# 13. QUẢNG NGÃI L1 — NHÀ THỜ GỖ KON TUM (quang_ngai_l1.glb)
# ---------------------------------------------------------------------------
def build_quang_ngai_l1():
    from build_arch_scenes_m1 import build_quang_ngai_l1 as _build
    return _build()


# ---------------------------------------------------------------------------
# 14. QUẢNG NGÃI L2 — CỔNG TÒ VÒ & HẢI ĐĂNG ĐẢO LÝ SƠN (quang_ngai_l2.glb)
# ---------------------------------------------------------------------------
def build_quang_ngai_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_QUANG_NGAI_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_sculpted_wave_sea("LySonSea", 1.56, 1.24, thickness=0.056, seg_x=24, seg_y=18, amp=0.010, location=(0, 0, 0), mat=m["water_jade"], parent=env)
    r_src = import_sketchfab_prop(
        SF_ROCKS_PACK, target_max_dim=0.24, target_tris=420, location=(-0.50, -0.28, 0.035),
        parent=env, name_prefix="LSN_Rock", include_prefixes=("Rock01", "Rock02"), tex_max_dim=160,
    )
    clone_prop_instance(r_src, "LSN_Rock_R", location=(0.50, -0.28, 0.035), rotation=(0, 0, 1.9), scale=0.92, parent=env)
    palm_src = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.28, target_tris=480, location=(0.54, 0.30, 0.24),
        parent=env, name_prefix="LSN_Palm", include_prefixes=("SM_MZRa_Palm_B081",), drop_prefixes=("Circle_BG",), tex_max_dim=160,
    )
    clone_prop_instance(palm_src, "LSN_Palm_2", location=(0.24, 0.38, 0.24), rotation=(0, 0, 1.2), scale=0.88, parent=env)

    # Cổng Tò Vò đá bazan đen RỖNG THÔNG SUỐT giữa sóng biển (thấy biển xuyên qua vòm!) -> CORE_MAIN
    create_sculpted_rock_mound("ToVoPillarL", 0.13, 0.13, 0.30, subdivisions=14, noise_amp=0.20, seed=169, location=(-0.47, -0.10, 0.03), mat=m["basalt_stone"], parent=core)
    create_sculpted_rock_mound("ToVoPillarR", 0.13, 0.13, 0.30, subdivisions=14, noise_amp=0.20, seed=170, location=(0.03, -0.10, 0.03), mat=m["basalt_stone"], parent=core)
    for k in range(7):
        ang = math.pi * (0.08 + 0.84 * k / 6.0)
        ax = -0.22 + math.cos(ang) * 0.24
        az = 0.25 + math.sin(ang) * 0.16
        create_sculpted_rock_mound(f"ToVoArchStone_{k}", 0.10, 0.11, 0.085, subdivisions=12, noise_amp=0.18, seed=171 + k, location=(ax, -0.10, az), mat=m["basalt_stone"], parent=core)
    # Đồi đảo Lý Sơn & Hải đăng đỏ-trắng vươn cao bên phải
    create_sculpted_karst_islet("LySonHill", [(0.0, 0, 0, 0.38, 0.34), (0.18, 0, 0, 0.32, 0.28), (0.26, 0, 0, 0.28, 0.24)], segs=22, seed=177, location=(0.36, 0.24, 0.03), mat_rock=m["basalt_stone"], mat_moss=m["leaf_moss"], moss_z_ratio=0.55, parent=core)
    create_cylinder("LSN_LH_Base", 0.11, 0.095, 0.14, 12, (0.36, 0.24, 0.33), mat=m["concrete_white"], parent=core, bevel=0.0)
    for ti in range(4):
        create_cylinder(f"LSN_LH_{ti}", 0.072 - ti * 0.008, 0.064 - ti * 0.008, 0.11, 12, (0.36, 0.24, 0.45 + ti * 0.11), mat=m["wood_red"] if ti % 2 else m["concrete_white"], parent=core, bevel=0.0)
    create_cylinder("LSN_LH_Glass", 0.052, 0.052, 0.08, 12, (0.36, 0.24, 0.87), mat=m["led_warm"], parent=core, bevel=0.0)
    create_cylinder("LSN_LH_Dome", 0.058, 0.008, 0.06, 12, (0.36, 0.24, 0.94), mat=m["wood_red"], parent=core, bevel=0.0)

    export_hd_batch_glb(OUT_LANDMARKS / "quang_ngai_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 15. QUẢNG NGÃI L3 — TƯỢNG ĐÀI HẢI ĐỘI HOÀNG SA (quang_ngai_l3.glb)
# ---------------------------------------------------------------------------
def build_quang_ngai_l3():
    """Cảnh tượng đài dựng theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-tuong-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_quang_ngai_l3()


# ---------------------------------------------------------------------------
# 16. KHÁNH HÒA L1 — THÁP CHĂM PO KLONG GARAI (khanh_hoa_l1.glb)
# ---------------------------------------------------------------------------
def build_khanh_hoa_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_KHANH_HOA_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("PKG_Base", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["sandbag_earth"], parent=env)
    create_sculpted_rock_mound("PKG_Hill", 0.72, 0.54, 0.20, subdivisions=20, noise_amp=0.14, seed=191, location=(0, 0.06, 0.03), mat=m["sandbag_earth"], parent=env, flat_top_ratio=0.58)
    r_src = import_sketchfab_prop(
        SF_ROCKS_PACK, target_max_dim=0.22, target_tris=420, location=(-0.54, -0.34, 0.04),
        parent=env, name_prefix="PKG_Rock", include_prefixes=("Rock01", "Rock02"), tex_max_dim=160,
    )
    clone_prop_instance(r_src, "PKG_Rock_R", location=(0.54, -0.34, 0.04), rotation=(0, 0, 1.4), scale=0.90, parent=env)
    for tx, ty in [(-0.62, 0.36), (0.62, 0.36), (-0.56, -0.02)]:
        create_b2_tree(f"PKG_Tree_{tx:.2f}", 0.18, 0.088, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=int((tx + 2) * 19))

    # 3 tháp gạch Chăm cam đất rực rỡ trên đồi Trầu (bám sát ảnh Wikimedia ref_01.jpg!) -> CORE_MAIN
    create_stepped_stairs("PKG_Steps", 0.24, 0.24, 0.18, steps=6, location=(0, -0.38, 0.04), mat_step=m["stone"], with_walls=True, parent=core)
    _add_cham_tower("PKG_KalanMain", base_w=0.34, h=0.72, loc=(0.14, 0.12, 0.22), m=m, parent=core, with_vestibule=True)
    _add_cham_tower("PKG_Gopura", base_w=0.22, h=0.40, loc=(-0.26, -0.08, 0.22), m=m, parent=core, with_vestibule=False)
    _add_cham_tower("PKG_FireTower", base_w=0.20, h=0.34, loc=(-0.24, 0.26, 0.22), m=m, parent=core, with_vestibule=False)

    export_hd_batch_glb(OUT_LANDMARKS / "khanh_hoa_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 17. KHÁNH HÒA L2 — THÁP TRẦM HƯƠNG (NHA TRANG) (khanh_hoa_l2.glb)
# ---------------------------------------------------------------------------
def build_khanh_hoa_l2():
    from build_arch_scenes_m1 import build_khanh_hoa_l2 as _build
    return _build()


# ---------------------------------------------------------------------------
# 18. KHÁNH HÒA L3 — QUẦN THỂ THÁP BÀ PONAGAR (khanh_hoa_l3.glb)
# ---------------------------------------------------------------------------
def build_khanh_hoa_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_KHANH_HOA_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("PN_Base", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("PN_UpperDeck", (1.06, 0.62, 0.18), (0, 0.22, 0.13), mat=m["stone"], parent=env)
    palm_src = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.28, target_tris=460, location=(-0.60, -0.34, 0.04),
        parent=env, name_prefix="PN_Palm", include_prefixes=("SM_MZRa_Palm_B081",), drop_prefixes=("Circle_BG",), tex_max_dim=160,
    )
    clone_prop_instance(palm_src, "PN_Palm_R", location=(0.60, -0.34, 0.04), rotation=(0, 0, 1.7), scale=0.96, parent=env)
    for tx, ty in [(-0.62, 0.34), (0.62, 0.34)]:
        create_b2_tree(f"PN_Tree_{tx:.2f}", 0.22, 0.10, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=int((tx + 2) * 19))

    # Khu Mandapa phía trước gồm 10 cột bát giác gạch Chăm cổ + bậc thang đá lên 3 tháp Ponagar -> CORE_MAIN
    create_crisp_box("PN_MandapaPad", (0.76, 0.32, 0.045), (0, -0.30, 0.062), mat=m["ashlar"], parent=core)
    for row_y in (-0.38, -0.22):
        for ci in range(5):
            cx = -0.28 + ci * 0.14
            create_cylinder(f"PN_Col_{row_y:.2f}_{ci}", 0.026, 0.022, 0.20, 8, (cx, row_y, 0.185), mat=m["cham_brick"], parent=core, bevel=0.0)
    create_stepped_stairs("PN_Stairs", 0.24, 0.18, 0.16, steps=5, location=(0, -0.10, 0.06), mat_step=m["stone"], with_walls=True, parent=core)
    _add_cham_tower("PN_MainTower", base_w=0.34, h=0.76, loc=(0.0, 0.24, 0.22), m=m, parent=core, with_vestibule=True)
    _add_cham_tower("PN_SideL", base_w=0.22, h=0.48, loc=(-0.34, 0.26, 0.22), m=m, parent=core, with_vestibule=False)
    _add_cham_tower("PN_SideR", base_w=0.22, h=0.44, loc=(0.34, 0.26, 0.22), m=m, parent=core, with_vestibule=False)

    export_hd_batch_glb(OUT_LANDMARKS / "khanh_hoa_l3.glb", max_kb=370.0)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build Batch 4 High-Detail (18 Central Vietnam Landmarks)")
    parser.add_argument("--only", default="", help="Comma-separated IDs")
    args = parser.parse_args(argv)
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    builders = [
        ("thanh_hoa_l1", build_thanh_hoa_l1),
        ("thanh_hoa_l2", lambda: _delegate_scene("build_arch_scenes_m1_d4", "ARCH_M1_D4_SCENES", "thanh_hoa_l2")),
        ("thanh_hoa_l3", build_thanh_hoa_l3),
        ("nghe_an_l1", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "nghe_an_l1")),
        ("nghe_an_l2", build_nghe_an_l2),
        ("nghe_an_l3", build_nghe_an_l3),
        ("ha_tinh_l1", lambda: _delegate_scene("build_arch_scenes_m1_d4", "ARCH_M1_D4_SCENES", "ha_tinh_l1")),
        ("ha_tinh_l2", lambda: _delegate_scene("build_arch_scenes_m1_d4", "ARCH_M1_D4_SCENES", "ha_tinh_l2")),
        ("ha_tinh_l3", build_ha_tinh_l3),
        ("hue_l1", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "hue_l1")),
        ("hue_l2", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "hue_l2")),
        ("hue_l3", build_hue_l3),
        ("quang_ngai_l1", build_quang_ngai_l1),
        ("quang_ngai_l2", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "quang_ngai_l2")),
        ("quang_ngai_l3", build_quang_ngai_l3),
        ("khanh_hoa_l1", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "khanh_hoa_l1")),
        ("khanh_hoa_l2", build_khanh_hoa_l2),
        ("khanh_hoa_l3", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "khanh_hoa_l3")),
    ]
    ran = []
    for bid, fn in builders:
        if only and bid not in only:
            continue
        fn()
        ran.append(bid)
    print(f"[build_batch4_hd] Hoàn tất xuất {len(ran)} công trình: {', '.join(ran)}")


if __name__ == "__main__":
    main()
