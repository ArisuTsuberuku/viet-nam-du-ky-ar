"""
Nâng cấp High-Detail 15 công trình Đợt 5 — Đông Nam Bộ & Tây Nguyên (80 -> 95 / 110):
  1. tay_ninh_l1  — Tháp cổ Bình Thạnh (Óc Eo gạch cam đất · mái bậc cấp · thềm đá · cọ)
  2. tay_ninh_l2  — Tòa Thánh Tây Ninh (2 tháp vàng cao · mái ngói đỏ cong · Thiên Nhãn · vòm xanh)
  3. tay_ninh_l3  — Tượng Phật Bà Tây Bổ Đà Sơn (đỉnh Núi Bà Đen mây trắng · đài sen vàng · tượng đồng cao)
  4. dong_nai_l1  — Văn Miếu Trấn Biên (Tam Quan 3 vòm · biển vàng · lầu Khuê Văn · chính điện son)
  5. dong_nai_l2  — Tượng đài Chiến thắng Đồng Xoài (vòm bê tông cong · nhóm tượng đồng · bậc lễ · 2 cờ)
  6. dong_nai_l3  — Nhà Máy Thủy Điện Trị An (đập cong 6 cửa xả bọt trắng · nhà máy kính · cẩu cam)
  7. lam_dong_l1  — Tháp Chăm Pô Sah Inư (3 tháp gạch Chăm trên đồi đất đỏ ven biển · đá tảng)
  8. lam_dong_l2  — Ga Đà Lạt (3 đỉnh tam giác Langbiang · đồng hồ tròn · mái đón cong · đầu tàu hơi nước)
  9. lam_dong_l3  — Quảng Trường Lâm Viên (Nụ Hoa Atisô kính xanh & Bông Hoa Dã Quỳ kính vàng bên hồ Xuân Hương)
 10. dak_lak_l1   — Tháp Nhạn Tuy Hòa (tháp Chăm 4 tầng cô đọng trên đỉnh núi Nhạn xanh)
 11. dak_lak_l2   — Tháp Nghinh Phong (2 cụm cột đá bazan bất đối xứng chừa khe gió sáng đèn bên bờ biển)
 12. dak_lak_l3   — Bảo Tàng Thế Giới Cà Phê (5 vòm nhà dài Ê-đê nối liền uốn lượn · vườn cà phê đất đỏ)
 13. gia_lai_l1   — Tháp Đôi Quy Nhơn (cặp tháp Chăm-Khmer đứng song song trong công viên xanh)
 14. gia_lai_l2   — Bảo Tàng & Tượng Đài Hoàng Đế Quang Trung (tượng đồng giơ kiếm · chính điện Tây Sơn · trống)
 15. gia_lai_l3   — Nhà Rông Tây Nguyên & Quảng Trường Đại Đoàn Kết (mái tranh lưỡi rìu cao vút · cầu thang · cây nêu)

Chạy bằng Blender 5.1.2 (MSI):
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" --python-exit-code 1 -b -P scripts/blender/build_batch5_southeast_highlands.py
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
    create_bronze_incense_burner,
    create_curved_embankment_dam,
    create_pine_tree_hd,
    create_sculpted_figure_group_hd,
    create_sculpted_karst_islet,
    create_two_sided_vn_gate_hd,
    create_vn_stupa_tier_roof,
    export_hd_batch_glb,
    import_sculpted_statue_prop,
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
RAW_VN_BUDDHA = SKETCHFAB_DIR.parent.parent / "raw_3d" / "da_nang_l2_statue_raw.glb"


def _add_plaque(name: str, w: float, h: float, loc, mat_back, mat_face, parent):
    create_crisp_box(f"{name}_Back", (w + 0.022, 0.020, h + 0.014), (loc[0], loc[1] + 0.011, loc[2]), mat=mat_back, parent=parent)
    create_uv_box(name, (w, 0.012, h), loc, mat=mat_face, parent=parent)


def _add_lamp_post(name: str, loc, h: float, m: dict, parent):
    create_cylinder(f"{name}_Base", 0.015, 0.011, 0.036, 7, (loc[0], loc[1], loc[2] + 0.018), mat=m["stone_dark"], parent=parent, bevel=0.0)
    create_cylinder(f"{name}_Pole", 0.005, 0.004, h, 6, (loc[0], loc[1], loc[2] + 0.036 + h * 0.5), mat=m["stone_dark"], parent=parent, bevel=0.0)
    create_cylinder(f"{name}_Globe", 0.014, 0.014, 0.022, 7, (loc[0], loc[1], loc[2] + 0.036 + h + 0.01), mat=m["led_warm"], parent=parent, bevel=0.0)


def _add_cham_tower(name: str, base_w: float, h: float, loc, m: dict, parent, with_vestibule: bool = True, rounded: bool = False):
    x, y, z0 = loc
    create_crisp_box(f"{name}_Plinth", (base_w * 1.16, base_w * 1.16, 0.055), (x, y, z0 + 0.0275), mat=m["stone_dark"], parent=parent)
    body_h = h * 0.52
    create_crisp_box(f"{name}_Body", (base_w, base_w, body_h), (x, y, z0 + 0.055 + body_h * 0.5), mat=m["cham_brick"], parent=parent)
    for sx in (-1, 1):
        for sy in (-1, 1):
            create_crisp_box(f"{name}_Pil_{sx}_{sy}", (base_w * 0.14, base_w * 0.14, body_h * 1.02), (x + sx * base_w * 0.48, y + sy * base_w * 0.48, z0 + 0.055 + body_h * 0.5), mat=m["terracotta_carved"], parent=parent)
    create_crisp_arched_wall(f"{name}_Door", width=base_w * 0.72, thickness=0.04, height=body_h * 0.74, arch_count=1, arch_height_ratio=0.78, arch_width_ratio=0.46, arch_shape="pointed", location=(x, y - base_w * 0.51, z0 + 0.055), mat_wall=m["cham_brick"], mat_recess=m["dark_void"], parent=parent)
    if with_vestibule:
        create_crisp_box(f"{name}_Vest", (base_w * 0.56, base_w * 0.42, body_h * 0.66), (x, y - base_w * 0.65, z0 + 0.055 + body_h * 0.33), mat=m["cham_brick"], parent=parent)
        create_straight_hip_roof(f"{name}_VestRoof", base_w * 0.62, base_w * 0.48, h * 0.11, location=(x, y - base_w * 0.65, z0 + 0.055 + body_h * 0.66), ridge_ratio=0.55, mat_roof=m["terracotta_carved"], mat_trim=m["stone"], parent=parent)
    cur_z = z0 + 0.055 + body_h
    for ti, (tw_r, th_r) in enumerate([(0.82, 0.16), (0.60, 0.14), (0.38, 0.12)]):
        tw, th = base_w * tw_r, h * th_r
        if rounded:
            create_cylinder(f"{name}_RTier_{ti}", tw * 0.62, tw * 0.54, th, 10, (x, y, cur_z + th * 0.52), mat=m["cham_brick"], parent=parent, bevel=0.0)
        else:
            create_crisp_box(f"{name}_Cornice_{ti}", (tw * 1.12, tw * 1.12, 0.022), (x, y, cur_z + 0.011), mat=m["terracotta_carved"], parent=parent)
            create_crisp_box(f"{name}_Tier_{ti}", (tw, tw, th), (x, y, cur_z + 0.022 + th * 0.5), mat=m["cham_brick"], parent=parent)
        cur_z += (0.016 if rounded else 0.022) + th
    create_cylinder(f"{name}_Finial", base_w * 0.16, 0.012, h * 0.14, 8, (x, y, cur_z + h * 0.07), mat=m["stone"], parent=parent, bevel=0.0)


# ---------------------------------------------------------------------------
# 1. TÂY NINH L1 — THÁP CỔ BÌNH THẠNH (tay_ninh_l1.glb)
# ---------------------------------------------------------------------------
def build_tay_ninh_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_TAY_NINH_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("TN1_Lawn", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("TN1_BrickYard", (0.96, 0.86, 0.032), (0, 0.02, 0.048), mat=m["sandbag_earth"], parent=env)
    palm_src = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.32, target_tris=460, location=(-0.56, -0.34, 0.04),
        parent=env, name_prefix="BT_Palm", include_prefixes=("SM_MZRa_Palm_B081",), drop_prefixes=("Circle_BG",), tex_max_dim=160,
    )
    clone_prop_instance(palm_src, "BT_Palm_R", location=(0.56, -0.34, 0.04), rotation=(0, 0, 1.6), scale=0.94, parent=env)
    for tx, ty in [(-0.58, 0.36), (0.58, 0.36)]:
        create_b2_tree(f"BT_Tree_{tx:.2f}", 0.24, 0.10, (tx, ty, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=int((tx + 2) * 19))

    _add_cham_tower("BinhThanhTower", base_w=0.40, h=0.88, loc=(0, 0.04, 0.062), m=m, parent=core, with_vestibule=True)
    create_stepped_stairs("BT_Steps", 0.26, 0.16, 0.06, steps=3, location=(0, -0.44, 0.04), mat_step=m["stone"], with_walls=True, parent=core)
    create_bronze_incense_burner("BT_Inc", scale=0.72, location=(0, -0.32, 0.062), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "tay_ninh_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 2. TÂY NINH L2 — TÒA THÁNH TÂY NINH (tay_ninh_l2.glb)
# ---------------------------------------------------------------------------
def build_tay_ninh_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_TAY_NINH_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("CD_Plaza", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"CD_Lawn_{sx}", (0.26, 0.88, 0.028), (sx * 0.63, 0.0, 0.046), mat=m["grass"], parent=env)
        create_b2_tree(f"CD_Tree_{sx}", 0.22, 0.095, (sx * 0.63, 0.36, 0.055), m["wood_dark"], m["leaf_moss"], parent=env, seed=21 + sx * 7)
        _add_lamp_post(f"CD_Lamp_{sx}", (sx * 0.34, -0.46, 0.04), 0.14, m, env)

    # Bám sát ảnh ref_01.jpg: 2 tháp vuông cao vút 4 tầng mái đỏ + hiên cột rồng + ban công cong tầng 2 + ô Thiên Nhãn vừa tỷ lệ + vòm Bát Quái xanh ngọc
    create_crisp_box("CD_Plinth", (1.02, 0.84, 0.065), (0, 0.08, 0.072), mat=m["stone"], parent=core)
    create_stepped_stairs("CD_Steps", 0.36, 0.16, 0.065, steps=4, location=(0, -0.42, 0.04), mat_step=m["stone"], with_walls=True, parent=core)

    # Thân Chánh điện dài phía sau + các lớp mái đỏ bậc thang
    create_crisp_box("CD_Body", (0.64, 0.72, 0.38), (0, 0.16, 0.29), mat=m["ochre_french"], parent=core)
    create_crisp_box("CD_SideAisleL", (0.09, 0.66, 0.22), (-0.36, 0.18, 0.21), mat=m["cream"], parent=core)
    create_crisp_box("CD_SideAisleR", (0.09, 0.66, 0.22), (0.36, 0.18, 0.21), mat=m["cream"], parent=core)
    create_crisp_box("CD_SideRoofL", (0.14, 0.68, 0.035), (-0.37, 0.18, 0.335), rotation=(0, 0.28, 0), mat=m["wood_red"], parent=core)
    create_crisp_box("CD_SideRoofR", (0.14, 0.68, 0.035), (0.37, 0.18, 0.335), rotation=(0, -0.28, 0), mat=m["wood_red"], parent=core)
    create_crisp_box("CD_MainRoof", (0.68, 0.70, 0.055), (0, 0.16, 0.50), mat=m["wood_red"], parent=core)

    # Trung tâm mặt tiền: Hiên cột rồng tầng 1 + Ban công bán nguyệt tầng 2 + Thiên Nhãn vuông vừa phải
    create_crisp_arched_wall("CD_Portico", width=0.40, thickness=0.05, height=0.20, arch_count=3, arch_height_ratio=0.76, arch_width_ratio=0.56, location=(0, -0.20, 0.105), mat_wall=m["ochre_french"], mat_recess=m["dark_void"], parent=core)
    for px in (-0.15, -0.055, 0.055, 0.15):
        create_cylinder(f"CD_DragonCol_{px:.3f}", 0.014, 0.013, 0.21, 8, (px, -0.255, 0.21), mat=m["concrete_white"], parent=core, bevel=0.0)
    create_cylinder("CD_BalconySlab", 0.175, 0.175, 0.022, 16, (0, -0.21, 0.315), mat=m["concrete_white"], parent=core, bevel=0.0)
    create_cylinder("CD_BalconyRail", 0.178, 0.178, 0.038, 16, (0, -0.21, 0.342), mat=m["roof_teal"], parent=core, bevel=0.0)
    create_crisp_box("CD_CenterAttic", (0.36, 0.06, 0.18), (0, -0.205, 0.42), mat=m["ochre_french"], parent=core)
    create_uv_box("CD_DivineEye", (0.14, 0.016, 0.14), (0, -0.238, 0.42), mat=m["divine_eye"], parent=core)

    # Đài Bát Quái & Tháp Nghinh Phong Lâm phía hậu cảnh
    create_cylinder("CD_BQDrum", 0.135, 0.125, 0.14, 10, (0, 0.28, 0.59), mat=m["cream"], parent=core, bevel=0.0)
    create_cylinder("CD_TurquoiseDome", 0.145, 0.065, 0.13, 14, (0, 0.28, 0.72), mat=m["roof_teal"], parent=core, bevel=0.0)
    create_cylinder("CD_DomeFinial", 0.022, 0.006, 0.10, 8, (0, 0.28, 0.82), mat=m["gold"], parent=core, bevel=0.0)

    # 2 tháp vuông Lầu Chuông - Lầu Trống CAO VÚT (4 tầng mái đỏ cong vểnh rõ ràng)
    for sx in (-1, 1):
        tx = sx * 0.32
        ty = -0.15
        create_crisp_box(f"CD_TwT1_{sx}", (0.20, 0.20, 0.24), (tx, ty, 0.225), mat=m["ochre_french"], parent=core)
        create_vn_stupa_tier_roof(f"CD_TwE1_{sx}", inner_r=0.10, outer_r=0.185, height=0.042, sides=4, upturn=0.020, location=(tx, ty, 0.345), rot_z=math.pi * 0.25, mat_roof=m["wood_red"], mat_ridge=m["gold"], parent=core)
        create_crisp_box(f"CD_TwT2_{sx}", (0.175, 0.175, 0.22), (tx, ty, 0.465), mat=m["ochre_french"], parent=core)
        create_crisp_box(f"CD_TwWin_{sx}", (0.075, 0.182, 0.14), (tx, ty, 0.465), mat=m["roof_teal"], parent=core)
        create_vn_stupa_tier_roof(f"CD_TwE2_{sx}", inner_r=0.088, outer_r=0.165, height=0.040, sides=4, upturn=0.020, location=(tx, ty, 0.575), rot_z=math.pi * 0.25, mat_roof=m["wood_red"], mat_ridge=m["gold"], parent=core)
        create_crisp_box(f"CD_TwT3_{sx}", (0.15, 0.15, 0.16), (tx, ty, 0.665), mat=m["ochre_french"], parent=core)
        create_vn_stupa_tier_roof(f"CD_TwE3_{sx}", inner_r=0.075, outer_r=0.148, height=0.038, sides=4, upturn=0.020, location=(tx, ty, 0.745), rot_z=math.pi * 0.25, mat_roof=m["wood_red"], mat_ridge=m["gold"], parent=core)
        create_crisp_box(f"CD_TwT4_{sx}", (0.125, 0.125, 0.11), (tx, ty, 0.810), mat=m["ochre_french"], parent=core)
        create_vn_stupa_tier_roof(f"CD_TwTop_{sx}", inner_r=0.055, outer_r=0.135, height=0.058, sides=4, upturn=0.024, location=(tx, ty, 0.865), rot_z=math.pi * 0.25, mat_roof=m["wood_red"], mat_ridge=m["gold"], parent=core)
        create_cylinder(f"CD_Spire_{sx}", 0.015, 0.004, 0.11, 7, (tx, ty, 0.96), mat=m["gold"], parent=core, bevel=0.0)

    export_hd_batch_glb(OUT_LANDMARKS / "tay_ninh_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 3. TÂY NINH L3 — PHẬT BÀ TÂY BỔ ĐÀ SƠN (NÚI BÀ ĐEN) (tay_ninh_l3.glb)
# ---------------------------------------------------------------------------
def build_tay_ninh_l3():
    """Cảnh tượng đài dựng theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-tuong-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_tay_ninh_l3()


# ---------------------------------------------------------------------------
# 4. ĐỒNG NAI L1 — VĂN MIẾU TRẤN BIÊN (dong_nai_l1.glb)
# ---------------------------------------------------------------------------
def build_dong_nai_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_DONG_NAI_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("TB_Base", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("TB_Court", (1.06, 0.96, 0.03), (0, 0.02, 0.048), mat=m["ashlar"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.62, 0.42), (0.62, 0.42), (-0.62, -0.34), (0.62, -0.34), (-0.64, 0.04), (0.64, 0.04)]):
        create_b2_tree(f"TB_Tree_{idx}", 0.22, 0.095, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"] if idx % 2 else m["leaf"], parent=env, seed=51 + idx * 7)

    create_two_sided_vn_gate_hd("TB_Gate", 0.68, 0.14, 0.24, arch_count=3, location=(0, -0.34, 0.06), mat_wall=m["ochre_french"], mat_recess=m["dark_void"], mat_trim=m["wood_red"], mat_door=m["wood_red"], parent=core)
    _add_plaque("TB_Plaque", 0.28, 0.066, (0, -0.422, 0.25), m["wood_red"], m["plq_tran_bien"], core)
    create_ribbed_vn_roof("TB_GateRoof", width=0.78, depth=0.24, height=0.11, location=(0, -0.34, 0.30), curve_dip=0.23, corner_upturn=0.046, ridge_ratio=0.46, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    create_bronze_incense_burner("TB_Inc", scale=0.74, location=(0, -0.06, 0.062), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)
    create_crisp_box("TB_MainHall", (0.80, 0.36, 0.22), (0, 0.26, 0.17), mat=m["wood_red"], parent=core)
    create_ribbed_vn_roof("TB_MainRoof", width=0.92, depth=0.48, height=0.17, location=(0, 0.26, 0.28), curve_dip=0.24, corner_upturn=0.056, ridge_ratio=0.52, tile_ribs_3d=10, mat_roof=m["roof_teal"], mat_ridge=m["gold"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "dong_nai_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 5. ĐỒNG NAI L2 — TƯỢNG ĐÀI CHIẾN THẮNG ĐỒNG XOÀI (dong_nai_l2.glb)
# ---------------------------------------------------------------------------
def build_dong_nai_l2():
    """Cảnh tượng đài dựng theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-tuong-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_dong_nai_l2()


# ---------------------------------------------------------------------------
# 6. ĐỒNG NAI L3 — NHÀ MÁY THỦY ĐIỆN TRỊ AN (dong_nai_l3.glb)
# ---------------------------------------------------------------------------
def build_dong_nai_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_DONG_NAI_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("TA_Base", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_sculpted_wave_sea("TA_Lake", 1.54, 0.44, thickness=0.052, seg_x=22, seg_y=10, amp=0.006, location=(0, 0.38, 0.06), mat=m["water_jade"], parent=env)
    create_sculpted_wave_sea("TA_River", 1.54, 0.40, thickness=0.046, seg_x=22, seg_y=10, amp=0.008, location=(0, -0.40, 0.01), mat=m["water_jade"], parent=env)
    r_src = import_sketchfab_prop(
        SF_ROCKS_PACK, target_max_dim=0.22, target_tris=420, location=(-0.54, -0.26, 0.03),
        parent=env, name_prefix="TA_Rock", include_prefixes=("Rock01", "Rock02"), tex_max_dim=160,
    )
    clone_prop_instance(r_src, "TA_Rock_R", location=(0.54, -0.26, 0.03), rotation=(0, 0, 1.7), scale=0.90, parent=env)
    for sx in (-1, 1):
        create_pine_tree_hd(f"TA_Pine_{sx}", 0.22, 0.088, (sx * 0.62, 0.04, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=81 + sx * 5)

    create_curved_embankment_dam("TriAnDam", width=1.06, depth=0.42, height=0.38, spillways=8, location=(0, 0.06, 0.034), mats=m, parent=core)
    create_crisp_box("TA_CraneLegL", (0.018, 0.06, 0.16), (-0.18, 0.06, 0.49), mat=m["crane_orange"], parent=core)
    create_crisp_box("TA_CraneLegR", (0.018, 0.06, 0.16), (-0.08, 0.06, 0.49), mat=m["crane_orange"], parent=core)
    create_crisp_box("TA_CraneTop", (0.14, 0.08, 0.028), (-0.13, 0.06, 0.58), mat=m["crane_orange"], parent=core)
    create_crisp_box("TA_Power", (0.44, 0.18, 0.18), (0.24, -0.20, 0.13), mat=m["stone"], parent=core)
    create_crisp_box("TA_PowerWin", (0.38, 0.02, 0.06), (0.24, -0.292, 0.15), mat=m["terminal_glass"], parent=core)
    create_crisp_box("TA_PowerRoof", (0.48, 0.22, 0.024), (0.24, -0.20, 0.23), mat=m["roof_teal"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "dong_nai_l3.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 7. LÂM ĐỒNG L1 — THÁP CHĂM PÔ SAH INƯ (lam_dong_l1.glb)
# ---------------------------------------------------------------------------
def build_lam_dong_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_LAM_DONG_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("PSI_Base", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["sandbag_earth"], parent=env)
    create_sculpted_rock_mound("PSI_Hill", 0.72, 0.54, 0.18, subdivisions=18, noise_amp=0.14, seed=91, location=(0, 0.06, 0.03), mat=m["sandbag_earth"], parent=env, flat_top_ratio=0.58)
    r_src = import_sketchfab_prop(
        SF_ROCKS_PACK, target_max_dim=0.22, target_tris=420, location=(-0.54, -0.34, 0.04),
        parent=env, name_prefix="PSI_Rock", include_prefixes=("Rock01", "Rock02"), tex_max_dim=160,
    )
    clone_prop_instance(r_src, "PSI_Rock_R", location=(0.54, -0.34, 0.04), rotation=(0, 0, 1.6), scale=0.90, parent=env)
    for tx, ty in [(-0.62, 0.36), (0.62, 0.36)]:
        create_b2_tree(f"PSI_Tree_{tx:.2f}", 0.20, 0.095, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=int((tx + 2) * 19))

    create_stepped_stairs("PSI_Steps", 0.24, 0.22, 0.16, steps=5, location=(0, -0.36, 0.04), mat_step=m["stone"], with_walls=True, parent=core)
    _add_cham_tower("PSI_Main", base_w=0.34, h=0.68, loc=(-0.18, 0.10, 0.20), m=m, parent=core, with_vestibule=True)
    _add_cham_tower("PSI_Mid", base_w=0.24, h=0.48, loc=(0.24, -0.02, 0.20), m=m, parent=core, with_vestibule=False)
    _add_cham_tower("PSI_Small", base_w=0.18, h=0.34, loc=(0.24, 0.28, 0.20), m=m, parent=core, with_vestibule=False)

    export_hd_batch_glb(OUT_LANDMARKS / "lam_dong_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 8. LÂM ĐỒNG L2 — GA ĐÀ LẠT (GA XE LỬA CỔ) (lam_dong_l2.glb)
# ---------------------------------------------------------------------------
def build_lam_dong_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_LAM_DONG_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("DL_Yard", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"DL_Lawn_{sx}", (0.28, 0.56, 0.028), (sx * 0.62, 0.26, 0.046), mat=m["grass"], parent=env)
        create_pine_tree_hd(f"DL_Pine_{sx}", 0.28, 0.095, (sx * 0.62, 0.34, 0.055), m["wood_dark"], m["leaf"], parent=env, seed=101 + sx * 7)
        create_pine_tree_hd(f"DL_PineB_{sx}", 0.22, 0.085, (sx * 0.62, -0.34, 0.045), m["wood_dark"], m["leaf"], parent=env, seed=111 + sx * 5)
    # Đường ray xe lửa trước ga
    for ry in (-0.42, -0.34):
        create_crisp_box(f"DL_Rail_{ry:.2f}", (1.42, 0.014, 0.014), (0, ry, 0.046), mat=m["steel"], parent=env)

    # Ga Đà Lạt — 3 đỉnh mái tam giác dốc mô phỏng dãy Langbiang (bám sát ảnh Wikimedia ref_01.jpg!)
    create_crisp_box("DL_MainBody", (0.96, 0.44, 0.26), (0, 0.14, 0.17), mat=m["ochre_french"], parent=core)
    create_crisp_box("DL_Canopy", (0.98, 0.22, 0.026), (0, -0.14, 0.22), mat=m["concrete_white"], parent=core)
    create_crisp_box("DL_CanopyEdge", (1.00, 0.03, 0.036), (0, -0.25, 0.22), mat=m["terracotta_carved"], parent=core)
    for cx in (-0.40, -0.14, 0.14, 0.40):
        create_cylinder(f"DL_CanCol_{cx:.2f}", 0.016, 0.016, 0.18, 8, (cx, -0.20, 0.13), mat=m["wood_red"], parent=core, bevel=0.0)
    # 3 chóp mái tam giác Langbiang dốc đứng
    for px in (-0.30, 0.0, 0.30):
        create_straight_hip_roof(f"DL_Peak_{px:.2f}", 0.30, 0.48, 0.26, location=(px, 0.14, 0.30), ridge_ratio=0.08, mat_roof=m["terracotta_carved"], mat_trim=m["concrete_white"], parent=core)
        create_crisp_box(f"DL_GableWin_{px:.2f}", (0.12, 0.04, 0.14), (px, -0.075, 0.32), mat=m["concrete_white"], parent=core)
    create_uv_box("DL_ClockFace", (0.13, 0.018, 0.13), (0.0, -0.105, 0.41), mat=m["dalat_clock"], parent=core)
    create_cylinder("DL_FlagPole", 0.008, 0.005, 0.28, 7, (0.0, -0.08, 0.68), mat=m["steel"], parent=core, bevel=0.0)
    create_waving_flag("DL_Flag", 0.18, 0.12, location=(0.01, -0.08, 0.76), mat=m["flag_vn"], parent=core)
    # Đầu máy xe lửa hơi nước cổ điển chi tiết (bánh nan hoa đỏ · thanh truyền · buồng đốt · chuông đồng · toa than)
    create_crisp_box("LocoChassis", (0.36, 0.105, 0.024), (0.20, -0.38, 0.088), mat=m["stone_dark"], parent=core)
    create_crisp_box("LocoPilotNose", (0.048, 0.095, 0.032), (0.015, -0.38, 0.072), rotation=(0, 0.45, 0), mat=m["wood_red"], parent=core)
    create_cylinder("LocoSmokebox", 0.048, 0.048, 0.075, 14, (0.075, -0.38, 0.138), rotation=(0, math.pi * 0.5, 0), mat=m["steel"], parent=core, bevel=0.0)
    create_cylinder("LocoBoiler", 0.045, 0.045, 0.16, 14, (0.19, -0.38, 0.136), rotation=(0, math.pi * 0.5, 0), mat=m["stone_dark"], parent=core, bevel=0.0)
    create_cylinder("LocoSteamDome", 0.022, 0.018, 0.032, 10, (0.18, -0.38, 0.185), mat=m["gold"], parent=core, bevel=0.0)
    create_cylinder("LocoStack", 0.014, 0.022, 0.068, 10, (0.072, -0.38, 0.198), mat=m["stone_dark"], parent=core, bevel=0.0)
    create_cylinder("LocoHeadlamp", 0.014, 0.014, 0.018, 8, (0.032, -0.38, 0.155), rotation=(0, math.pi * 0.5, 0), mat=m["led_warm"], parent=core, bevel=0.0)
    create_crisp_box("LocoCabBody", (0.105, 0.115, 0.115), (0.32, -0.38, 0.155), mat=m["wood_red"], parent=core)
    create_crisp_box("LocoCabWin", (0.055, 0.119, 0.042), (0.32, -0.38, 0.175), mat=m["terminal_glass"], parent=core)
    create_crisp_box("LocoCabRoof", (0.135, 0.132, 0.014), (0.32, -0.38, 0.218), mat=m["stone_dark"], parent=core)
    create_crisp_box("TenderChassis", (0.14, 0.105, 0.052), (0.46, -0.38, 0.112), mat=m["stone_dark"], parent=core)
    create_crisp_box("TenderCoal", (0.11, 0.088, 0.024), (0.46, -0.38, 0.146), mat=m["dark_void"], parent=core)
    for wx in (0.065, 0.145, 0.225, 0.305, 0.43, 0.49):
        wr = 0.024 if wx in (0.145, 0.225) else 0.018
        for sy in (-0.056, 0.056):
            create_cylinder(f"LocoWheel_{wx:.2f}_{sy:.2f}", wr, wr, 0.010, 12, (wx, -0.38 + sy, 0.042 + wr * 0.5), rotation=(math.pi * 0.5, 0, 0), mat=m["wood_red"], parent=core, bevel=0.0)
    for sy in (-0.062, 0.062):
        create_crisp_box(f"LocoRod_{sy:.2f}", (0.18, 0.006, 0.008), (0.185, -0.38 + sy, 0.062), mat=m["steel"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "lam_dong_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 9. LÂM ĐỒNG L3 — QUẢNG TRƯỜNG LÂM VIÊN (NỤ HOA ATISÔ & DÃ QUỲ) (lam_dong_l3.glb)
# ---------------------------------------------------------------------------
def build_lam_dong_l3():
    from build_arch_scenes_m1 import build_lam_dong_l3 as _build
    return _build()


# ---------------------------------------------------------------------------
# 10. ĐẮK LẮK L1 — THÁP NHẠN TUY HÒA (dak_lak_l1.glb)
# ---------------------------------------------------------------------------
def build_dak_lak_l1():
    from build_arch_scenes_m1_d2 import build_dak_lak_l1 as _build
    return _build()


# ---------------------------------------------------------------------------
# 11. ĐẮK LẮK L2 — THÁP NGHINH PHONG (dak_lak_l2.glb)
# ---------------------------------------------------------------------------
def build_dak_lak_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_DAK_LAK_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("NP_Sand", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["sandbag_earth"], parent=env)
    create_sculpted_wave_sea("NP_Sea", 1.54, 0.34, thickness=0.044, seg_x=22, seg_y=10, amp=0.007, location=(0, -0.45, 0.008), mat=m["water_jade"], parent=env)
    create_crisp_box("NP_Plaza", (1.16, 0.72, 0.032), (0, 0.14, 0.052), mat=m["ashlar"], parent=env)
    palm_src = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.28, target_tris=460, location=(-0.54, 0.28, 0.06),
        parent=env, name_prefix="NP_Palm", include_prefixes=("SM_MZRa_Palm_B081",), drop_prefixes=("Circle_BG",), tex_max_dim=160,
    )
    clone_prop_instance(palm_src, "NP_Palm_R", location=(0.54, 0.28, 0.06), rotation=(0, 0, 1.7), scale=0.95, parent=env)

    # Hai cụm cột đá bazan lục giác bất đối xứng tạo khe đón gió sáng đèn vàng
    create_cylinder("NP_StepBase", 0.42, 0.38, 0.06, 14, (0, 0.10, 0.095), mat=m["stone"], parent=core, bevel=0.0)
    heights_l = [0.76, 0.64, 0.52, 0.40, 0.28]
    for i, h in enumerate(heights_l):
        create_cylinder(f"NP_ColL_{i}", 0.052, 0.046, h, 6, (-0.11 - i * 0.068, 0.10 + (i % 2) * 0.05, 0.125 + h * 0.5), mat=m["basalt_stone"], parent=core, bevel=0.0)
    heights_r = [0.66, 0.54, 0.44, 0.32, 0.22]
    for i, h in enumerate(heights_r):
        create_cylinder(f"NP_ColR_{i}", 0.052, 0.046, h, 6, (0.11 + i * 0.068, 0.10 - (i % 2) * 0.05, 0.125 + h * 0.5), mat=m["stone_dark"], parent=core, bevel=0.0)
    create_crisp_box("NP_LightGap", (0.04, 0.10, 0.62), (0.0, 0.10, 0.43), mat=m["led_warm"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "dak_lak_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 12. ĐẮK LẮK L3 — BẢO TÀNG THẾ GIỚI CÀ PHÊ (dak_lak_l3.glb)
# ---------------------------------------------------------------------------
def build_dak_lak_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_DAK_LAK_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("CF_Ground", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("CF_RedPath", (0.52, 1.18, 0.02), (0, 0, 0.044), mat=m["terracotta_carved"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.62, 0.42), (0.62, 0.42), (-0.62, -0.34), (0.62, -0.34), (-0.42, 0.48), (0.42, 0.48)]):
        create_b2_tree(f"CF_Coffee_{idx}", 0.20, 0.095, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"] if idx % 2 else m["leaf"], parent=env, seed=151 + idx * 7)

    # 5 khối mái cong lấy cảm hứng Nhà dài Ê-đê nối liền uốn lượn
    pav_specs = [(-0.42, 0.04, 0.22, 0.36, 0.24, -0.20), (-0.20, 0.14, 0.24, 0.40, 0.30, -0.08), (0.04, 0.08, 0.28, 0.44, 0.36, 0.04), (0.28, 0.12, 0.22, 0.38, 0.28, 0.16), (0.46, 0.0, 0.20, 0.32, 0.22, 0.28)]
    for pi, (px, py, pw, pd, ph, rz) in enumerate(pav_specs):
        create_crisp_box(f"CF_Wall_{pi}", (pw, pd, ph * 0.56), (px, py, 0.04 + ph * 0.28), rotation=(0, 0, rz), mat=m["concrete_white"], parent=core)
        create_crisp_box(f"CF_Win_{pi}", (pw * 0.72, pd + 0.015, ph * 0.34), (px, py, 0.04 + ph * 0.26), rotation=(0, 0, rz), mat=m["terminal_glass"], parent=core)
        _rf = create_straight_hip_roof(f"CF_Roof_{pi}", pw * 1.18, pd * 1.14, ph * 0.80, location=(px, py, 0.04 + ph * 0.56), ridge_ratio=0.72, mat_roof=m["slate_mansard"], mat_trim=m["wood_dark"], parent=core)
        _rf.rotation_euler = (0, 0, rz)

    export_hd_batch_glb(OUT_LANDMARKS / "dak_lak_l3.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 13. GIA LAI L1 — THÁP ĐÔI QUY NHƠN (gia_lai_l1.glb)
# ---------------------------------------------------------------------------
def build_gia_lai_l1():
    from build_arch_scenes_m1_d2 import build_gia_lai_l1 as _build
    return _build()


# ---------------------------------------------------------------------------
# 14. GIA LAI L2 — BẢO TÀNG & TƯỢNG ĐÀI HOÀNG ĐẾ QUANG TRUNG (gia_lai_l2.glb)
# ---------------------------------------------------------------------------
def build_gia_lai_l2():
    """Cảnh tượng đài dựng theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-tuong-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_gia_lai_l2()


# ---------------------------------------------------------------------------
# 15. GIA LAI L3 — NHÀ RÔNG TÂY NGUYÊN & QUẢNG TRƯỜNG ĐẠI ĐOÀN KẾT (gia_lai_l3.glb)
# ---------------------------------------------------------------------------
def build_gia_lai_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_GIA_LAI_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("NR_Earth", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["sandbag_earth"], parent=env)
    for sx in (-1, 1):
        create_b2_tree(f"NR_Tree_{sx}", 0.26, 0.11, (sx * 0.62, 0.34, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=171 + sx * 7)
        create_b2_tree(f"NR_TreeF_{sx}", 0.22, 0.095, (sx * 0.62, -0.32, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=181 + sx * 5)
    create_cylinder("NR_GongPlaza", 0.34, 0.36, 0.028, 16, (0, -0.28, 0.052), mat=m["stone"], parent=env, bevel=0.0)

    # Bám sát ảnh ref_01.jpg: Sàn cọc gỗ + vách phên nứa + mái tranh lưỡi rìu CAO VÚT 2.5x thân nhà!
    for sx in (-0.28, -0.10, 0.10, 0.28):
        for sy in (-0.14, 0.04, 0.22):
            create_cylinder(f"NR_Stilt_{sx:.2f}_{sy:.2f}", 0.016, 0.015, 0.18, 7, (sx, sy + 0.08, 0.13), mat=m["wood_dark"], parent=core, bevel=0.0)
    create_crisp_box("NR_Floor", (0.70, 0.44, 0.028), (0, 0.12, 0.225), mat=m["wood_dark"], parent=core)
    create_crisp_box("NR_Wall", (0.60, 0.34, 0.16), (0, 0.12, 0.315), mat=m["sandbag_earth"], parent=core)
    create_crisp_box("NR_Door", (0.12, 0.04, 0.13), (0, -0.052, 0.30), mat=m["dark_void"], parent=core)
    create_stepped_stairs("NR_Ladder", 0.12, 0.18, 0.20, steps=6, location=(0, -0.16, 0.04), mat_step=m["wood_dark"], with_walls=False, parent=core)
    # Mái tranh hình lưỡi rìu dựng đứng siêu cao
    create_straight_hip_roof("NR_AxeRoof", 0.80, 0.56, 0.78, location=(0, 0.12, 0.39), ridge_ratio=0.84, mat_roof=m["thatch_roof"], mat_trim=m["wood_dark"], parent=core)
    # Cây nêu lễ hội truyền thống trước sân cồng chiêng
    create_cylinder("CayNeuPole", 0.010, 0.005, 0.62, 7, (-0.36, -0.26, 0.35), mat=m["sandbag_earth"], parent=core, bevel=0.0)
    create_cylinder("CayNeuRing1", 0.055, 0.022, 0.04, 8, (-0.36, -0.26, 0.58), mat=m["wood_red"], parent=core, bevel=0.0)
    create_cylinder("CayNeuRing2", 0.042, 0.012, 0.05, 8, (-0.36, -0.26, 0.65), mat=m["gold"], parent=core, bevel=0.0)

    export_hd_batch_glb(OUT_LANDMARKS / "gia_lai_l3.glb", max_kb=370.0)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build Batch 5 High-Detail (15 SE & Highlands Landmarks)")
    parser.add_argument("--only", default="", help="Comma-separated IDs")
    args = parser.parse_args(argv)
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    builders = [
        ("tay_ninh_l1", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "tay_ninh_l1")),
        ("tay_ninh_l2", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "tay_ninh_l2")),
        ("tay_ninh_l3", build_tay_ninh_l3),
        ("dong_nai_l1", lambda: _delegate_scene("build_arch_scenes_m1_d3", "ARCH_M1_D3_SCENES", "dong_nai_l1")),
        ("dong_nai_l2", build_dong_nai_l2),
        ("dong_nai_l3", build_dong_nai_l3),
        ("lam_dong_l1", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "lam_dong_l1")),
        ("lam_dong_l2", build_lam_dong_l2),
        ("lam_dong_l3", build_lam_dong_l3),
        ("dak_lak_l1", build_dak_lak_l1),
        ("dak_lak_l2", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "dak_lak_l2")),
        ("dak_lak_l3", lambda: _delegate_scene("build_arch_scenes_m1_d4", "ARCH_M1_D4_SCENES", "dak_lak_l3")),
        ("gia_lai_l1", build_gia_lai_l1),
        ("gia_lai_l2", build_gia_lai_l2),
        ("gia_lai_l3", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "gia_lai_l3")),
    ]
    ran = []
    for bid, fn in builders:
        if only and bid not in only:
            continue
        fn()
        ran.append(bid)
    print(f"[build_batch5_hd] Hoàn tất xuất {len(ran)} công trình: {', '.join(ran)}")


if __name__ == "__main__":
    main()
