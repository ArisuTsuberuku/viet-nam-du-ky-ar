"""
Nâng cấp High-Detail 12 công trình Đợt 3B — Vùng Đông Bắc (50 -> 62 / 110):
  1. tuyen_quang_l1 — Thành Nhà Mạc Tuyên Quang (cổng gạch cổ rêu phong · vòm cuốn · lỗ châu mai · cây đa)
  2. tuyen_quang_l2 — Dinh Thự Vua Mèo Họ Vương (khu dinh 4 dãy khép kín · tường đá · ngói âm dương · tháp canh)
  3. tuyen_quang_l3 — Đình Tân Trào & Lán Nà Nưa (đình sàn mái tranh rộng · lán nứa · bia đá · rừng tre xanh)
  4. cao_bang_l1    — Chùa Phật Tích Trúc Lâm Bản Giốc (Tam Quan · gác chuông · chính điện mái đao trên sườn núi)
  5. cao_bang_l2    — Thác Bản Giốc 3 Tầng (vách đá vôi 3 bậc · màn bọt trắng xóa · hồ ngọc bích · thuyền nan)
  6. cao_bang_l3    — Khu Di Tích Pác Bó (Hang Cốc Bó · Suối Lê-nin xanh ngọc · bàn đá Bác Hồ · núi Các Mác)
  7. thai_nguyen_l1 — Bảo Tàng Văn Hóa Các Dân Tộc Việt Nam (mặt tiền tranh phù điêu trống đồng · 2 cánh · cầu thang)
  8. thai_nguyen_l2 — Khu Di Tích ATK Định Hóa (Nhà Tưởng Niệm Bác Hồ trên Đèo De · Lán Tỉn Keo · đồi rừng)
  9. thai_nguyen_l3 — Đảo Bà Góa & Hồ Ba Bể (hồ xanh ngọc bao quanh núi karst · đảo rừng · 2 thuyền nan)
 10. lang_son_l1    — Đền & Cầu Kỳ Cùng (cầu vòm đỏ-trắng 5 nhịp · đền cổ bên sông Kỳ Cùng · bến đá)
 11. lang_son_l2    — Thành Nhà Mạc & Nàng Tô Thị (cổng đá leo sườn núi · tượng đá Nàng Tô Thị bồng con trên đỉnh)
 12. lang_son_l3    — Cửa Khẩu Quốc Tế Hữu Nghị (Cổng Quốc Môn 3 vòm uy nghi · Quốc huy · quảng trường cờ · làn xe)

Chạy bằng Blender 5.1.2 (MSI):
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" --python-exit-code 1 -b -P scripts/blender/build_batch3b_northeast.py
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
    create_stepped_stairs,
    create_straight_hip_roof,
    create_uv_box,
    create_waving_flag,
)
from kitbash_vn_hd_extra import (
    batch2_hd_mats,
    create_b2_tree,
    create_bronze_incense_burner,
    create_karst_peak_hd,
    create_pine_tree_hd,
    create_sculpted_figure_group_hd,
    create_sculpted_hillside,
    create_sculpted_karst_islet,
    create_two_sided_vn_gate_hd,
    create_vn_boat_hd,
    create_vn_stupa_tier_roof,
    create_waterfall_curtain_hd,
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
from lib_diorama import clear_scene, create_cylinder, create_empty, make_pbr_mat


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


def _add_bamboo_cluster(name: str, loc, count: int, h: float, m: dict, parent, seed: int = 1):
    for i in range(count):
        ang = i * (2.0 * math.pi / max(1, count)) + seed * 0.37
        r = 0.028 + (i % 2) * 0.026
        sh = h * (0.82 + 0.28 * ((i * 7 + seed) % 5) / 4.0)
        bx = loc[0] + math.cos(ang) * r
        by = loc[1] + math.sin(ang) * r
        create_cylinder(f"{name}_Stalk_{i}", 0.007, 0.0045, sh, 6, (bx, by, loc[2] + sh * 0.5), rotation=(math.sin(ang) * 0.09, -math.cos(ang) * 0.09, 0), mat=m["leaf_moss"], parent=parent, bevel=0.0)
        if i % 2 == 0:
            create_cylinder(f"{name}_Top_{i}", 0.032, 0.004, 0.068, 6, (bx, by, loc[2] + sh + 0.015), mat=m["leaf"], parent=parent, bevel=0.0)


# ---------------------------------------------------------------------------
# 1. TUYÊN QUANG L1 — THÀNH NHÀ MẠC TUYÊN QUANG (tuyen_quang_l1.glb)
# ---------------------------------------------------------------------------
def build_tuyen_quang_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_TUYEN_QUANG_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("TQ1_Lawn", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("TQ1_Path", (0.42, 1.20, 0.024), (0, 0, 0.042), mat=m["stone"], parent=env)
    r_src = import_sketchfab_prop(
        SF_ROCKS_PACK, target_max_dim=0.20, target_tris=420, location=(-0.54, -0.34, 0.04),
        parent=env, name_prefix="TQ1_Rock", include_prefixes=("Rock01", "Rock02"), tex_max_dim=160,
    )
    clone_prop_instance(r_src, "TQ1_Rock_R", location=(0.54, -0.34, 0.04), rotation=(0, 0, 1.9), scale=0.88, parent=env)
    for idx, (tx, ty, ht) in enumerate([(-0.60, 0.28, 0.34), (0.60, 0.28, 0.30), (-0.56, -0.10, 0.22), (0.56, -0.10, 0.24), (-0.42, 0.44, 0.26), (0.42, 0.44, 0.26), (-0.20, 0.46, 0.28), (0.20, 0.46, 0.28)]):
        create_b2_tree(f"TQ1_Tree_{idx}", ht, ht * 0.44, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"] if idx % 2 else m["leaf"], parent=env, seed=11 + idx * 9)
    for sx in (-1, 1):
        create_pine_tree_hd(f"TQ1_Pine_{sx}", 0.28, 0.095, (sx * 0.64, 0.46, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=91 + sx * 7)
        _add_lamp_post(f"TQ1_Lamp_{sx}", (sx * 0.22, -0.38, 0.04), 0.12, m, env)
        create_crisp_box(f"TQ1_Buttress_{sx}", (0.09, 0.10, 0.26), (sx * 0.56, -0.02, 0.17), mat=m["stone_dark"], parent=core)

    # Cổng gạch & đá ong cổ phong hóa chuẩn ảnh thật Thành Nhà Mạc Tuyên Quang (KHÔNG có khối răng cưa bay lơ lửng!) -> CORE_MAIN
    create_crisp_box("GatePlinth", (1.06, 0.50, 0.055), (0, 0.06, 0.065), mat=m["stone_dark"], parent=core)
    create_two_sided_vn_gate_hd(
        "MacGateMain", 0.52, 0.30, 0.38, arch_count=1, location=(0, 0.06, 0.09),
        mat_wall=m["terracotta_carved"], mat_recess=m["dark_void"], mat_trim=m["ho_granite"], mat_door=m["wood_dark"], parent=core,
    )
    # Bề mặt đỉnh tường bằng phẳng hơi rêu phong (chỉ gờ coping gắn khít, KHÔNG có răng cưa/khối bay phía trên!)
    create_crisp_box("GateTopFlush", (0.54, 0.32, 0.026), (0, 0.06, 0.478), mat=m["ho_granite"], parent=core)
    create_crisp_box("GateTopMoss", (0.48, 0.24, 0.016), (0, 0.06, 0.494), mat=m["leaf_moss"], parent=core)
    # Bảng chữ đá "Tây Môn" gắn khít mặt gạch trên vòm cổng
    create_crisp_box("GateStoneTablet", (0.14, 0.024, 0.065), (0, -0.092, 0.415), mat=m["stone"], parent=core)
    for sx in (-1, 1):
        create_crisp_box(f"WingWall_{sx}", (0.34, 0.20, 0.26), (sx * 0.42, 0.06, 0.22), mat=m["terracotta_carved"], parent=core)
        create_crisp_box(f"WingCap_{sx}", (0.36, 0.22, 0.022), (sx * 0.42, 0.06, 0.358), mat=m["ho_granite"], parent=core)
        create_crisp_box(f"WingMoss_{sx}", (0.30, 0.16, 0.014), (sx * 0.42, 0.06, 0.372), mat=m["leaf_moss"], parent=core)
    create_crisp_box("SteleStone", (0.09, 0.032, 0.16), (-0.30, -0.24, 0.12), mat=m["stone_dark"], parent=core)
    create_crisp_box("SteleCap", (0.11, 0.046, 0.022), (-0.30, -0.24, 0.205), mat=m["stone"], parent=core)
    create_stepped_stairs("GateSteps", 0.30, 0.16, 0.055, steps=3, location=(0, -0.28, 0.04), mat_step=m["stone"], with_walls=True, parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "tuyen_quang_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 2. TUYÊN QUANG L2 — DINH THỰ VUA MÈO HỌ VƯƠNG (tuyen_quang_l2.glb)
# ---------------------------------------------------------------------------
def build_tuyen_quang_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_TUYEN_QUANG_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("SaPhinValley", (1.56, 1.24, 0.045), (0, 0, 0.0225), mat=m["grass"], parent=env)
    for sx in (-1, 1):
        create_sculpted_rock_mound(f"ValleyHill_{sx}", 0.28, 0.22, 0.24, subdivisions=14, noise_amp=0.14, seed=21 + sx, location=(sx * 0.62, 0.42, 0.04), mat=m["karst"], parent=env)
    for idx, (tx, ty, pink) in enumerate([(-0.62, -0.30, True), (0.62, -0.30, True), (-0.64, 0.08, False), (0.64, 0.08, False), (-0.34, -0.48, False), (0.34, -0.48, False)]):
        create_b2_tree(f"VM_Tree_{idx}", 0.19, 0.085, (tx, ty, 0.045), m["wood_dark"], m["blossom_pink"] if pink else m["leaf_moss"], parent=env, seed=31 + idx * 7)

    # Tường thành đá bao quanh 4 mặt + Cổng tam quan đá cong -> CORE_MAIN
    create_crisp_box("VM_Court", (0.98, 0.84, 0.055), (0, 0.04, 0.068), mat=m["ashlar"], parent=core)
    create_stepped_stairs("VM_Steps", 0.26, 0.14, 0.055, steps=3, location=(0, -0.44, 0.042), mat_step=m["stone"], with_walls=True, parent=core)
    # Khối nhà Tiền dinh, Hậu dinh và 2 dãy Tả-Hữu (mở trống sân trong Tứ Hợp Viện + cây Sa Mộc sau lưng)
    create_crisp_box("FrontWing", (0.92, 0.20, 0.22), (0, -0.26, 0.20), mat=m["sapa_stone"], parent=core)
    create_crisp_arched_wall("FrontPortalArch", width=0.30, thickness=0.215, height=0.20, arch_count=1, arch_height_ratio=0.76, arch_width_ratio=0.58, location=(0, -0.26, 0.095), mat_wall=m["sapa_stone"], mat_recess=m["dark_void"], parent=core)
    create_ribbed_vn_roof("FrontRoof", width=1.00, depth=0.28, height=0.11, location=(0, -0.26, 0.31), curve_dip=0.18, corner_upturn=0.032, ridge_ratio=0.68, tile_ribs_3d=10, mat_roof=m["slate_mansard"], mat_ridge=m["stone"], mat_wood=m["wood_dark"], add_dragons=False, parent=core)
    _add_plaque("VM_Plaque", 0.26, 0.068, (0, -0.368, 0.275), m["wood_dark"], m["plq_vua_meo"], core)

    create_crisp_box("BackWing", (0.94, 0.22, 0.30), (0, 0.32, 0.24), mat=m["wood_dark"], parent=core)
    create_crisp_box("BackLowerEave", (0.64, 0.08, 0.018), (0, 0.19, 0.245), rotation=(0.30, 0, 0), mat=m["slate_mansard"], parent=core)
    create_ribbed_vn_roof("BackRoof", width=1.02, depth=0.30, height=0.13, location=(0, 0.32, 0.39), curve_dip=0.20, corner_upturn=0.036, ridge_ratio=0.70, tile_ribs_3d=10, mat_roof=m["slate_mansard"], mat_ridge=m["stone"], mat_wood=m["wood_dark"], add_dragons=True, parent=core)
    for sx in (-1, 1):
        create_crisp_box(f"SideWing_{sx}", (0.18, 0.42, 0.24), (sx * 0.37, 0.03, 0.21), mat=m["sapa_stone"], parent=core)
        create_crisp_box(f"SideInnerEave_{sx}", (0.07, 0.36, 0.018), (sx * 0.26, 0.03, 0.235), rotation=(0, sx * -0.30, 0), mat=m["slate_mansard"], parent=core)
        create_crisp_box(f"SideWin_{sx}", (0.20, 0.28, 0.07), (sx * 0.37, 0.03, 0.24), mat=m["dark_void"], parent=core)
        create_straight_hip_roof(f"SideRoof_{sx}", 0.25, 0.50, 0.11, location=(sx * 0.37, 0.03, 0.33), ridge_ratio=0.68, mat_roof=m["slate_mansard"], mat_trim=m["stone"], parent=core)
        create_cylinder(f"Blockhouse_{sx}", 0.088, 0.082, 0.34, 10, (sx * 0.46, 0.40, 0.24), mat=m["sapa_stone"], parent=core, bevel=0.0)
        create_straight_hip_roof(f"BH_Roof_{sx}", 0.20, 0.20, 0.08, location=(sx * 0.46, 0.40, 0.41), ridge_ratio=0.05, mat_roof=m["slate_mansard"], mat_trim=m["stone"], parent=core)
    # Hàng cây Sa Mộc cao sau hậu dinh (chuẩn ảnh Wikimedia ref_01.jpg)
    for idx_p, px in enumerate((-0.34, -0.12, 0.12, 0.34)):
        create_pine_tree_hd(f"SaMoc_{idx_p}", 0.44, 0.10, (px, 0.50, 0.045), m["wood_dark"], m["leaf"], parent=env, seed=61 + idx_p * 7)

    export_hd_batch_glb(OUT_LANDMARKS / "tuyen_quang_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 3. TUYÊN QUANG L3 — ĐÌNH TÂN TRÀO & LÁN NÀ NƯA (tuyen_quang_l3.glb)
# ---------------------------------------------------------------------------
def build_tuyen_quang_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_TUYEN_QUANG_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("TT_Meadow", (1.56, 1.24, 0.045), (0, 0, 0.0225), mat=m["grass"], parent=env)
    create_sculpted_rock_mound("TT_HillBack", 0.56, 0.34, 0.18, subdivisions=16, noise_amp=0.10, seed=42, location=(0.40, 0.30, 0.04), mat=m["leaf_moss"], parent=env, flat_top_ratio=0.45)
    for idx, (bx, by, bz) in enumerate([(-0.62, 0.34, 0.04), (-0.48, 0.44, 0.04), (0.62, 0.34, 0.10), (0.58, -0.34, 0.04), (-0.60, -0.34, 0.04)]):
        _add_bamboo_cluster(f"TT_Bamboo_{idx}", (bx, by, bz), 6, 0.34, m, env, seed=11 + idx * 7)
    create_b2_tree("BanyanHero", 0.42, 0.24, (-0.52, 0.14, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=88)
    create_b2_tree("BanyanHero2", 0.36, 0.22, (-0.42, 0.24, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=188)
    for rx, ry in ((-0.58, 0.10), (-0.46, 0.18), (-0.49, 0.06)):
        create_cylinder(f"BanyanRoot_{rx:.2f}", 0.011, 0.016, 0.24, 6, (rx, ry, 0.15), mat=m["wood_dark"], parent=env, bevel=0.0)

    # Đình Tân Trào (nhà sàn gỗ 3 gian 2 chái ĐỂ TRỐNG KHÔNG VÁCH + mái tranh lớn) -> CORE_MAIN
    create_crisp_box("DinhBase", (0.62, 0.42, 0.045), (-0.16, 0.0, 0.065), mat=m["stone"], parent=core)
    for sx in (-0.25, -0.09, 0.07):
        for sy in (-0.15, 0.0, 0.15):
            create_cylinder(f"Stilt_{sx:.2f}_{sy:.2f}", 0.014, 0.014, 0.16, 7, (-0.07 + sx, sy, 0.165), mat=m["wood_dark"], parent=core, bevel=0.0)
            create_cylinder(f"DinhPost_{sx:.2f}_{sy:.2f}", 0.012, 0.012, 0.14, 7, (-0.07 + sx, sy, 0.315), mat=m["wood_dark"], parent=core, bevel=0.0)
    create_crisp_box("DinhFloor", (0.60, 0.38, 0.028), (-0.16, 0.0, 0.24), mat=m["wood_dark"], parent=core)
    create_stepped_stairs("DinhLadder", 0.12, 0.16, 0.18, steps=5, location=(-0.16, -0.22, 0.06), mat_step=m["wood_dark"], with_walls=False, parent=core)
    create_ribbed_vn_roof("DinhThatchRoof", width=0.78, depth=0.56, height=0.22, location=(-0.16, 0.0, 0.38), curve_dip=0.14, corner_upturn=0.020, ridge_ratio=0.52, tile_ribs_3d=10, mat_roof=m["thatch_roof"], mat_ridge=m["wood_dark"], mat_wood=m["wood_dark"], add_dragons=False, parent=core)

    # Lán Nà Nưa nứa tranh đơn sơ trên gò đất cao bên phải
    create_crisp_box("NaNuaBase", (0.36, 0.28, 0.04), (0.38, 0.20, 0.19), mat=m["sandbag_earth"], parent=core)
    for sx in (-0.13, 0.13):
        for sy in (-0.09, 0.09):
            create_cylinder(f"NNPost_{sx:.2f}_{sy:.2f}", 0.008, 0.007, 0.13, 6, (0.38 + sx, 0.20 + sy, 0.27), mat=m["wood_dark"], parent=core, bevel=0.0)
    create_crisp_box("NNWall", (0.26, 0.16, 0.10), (0.38, 0.22, 0.26), mat=m["sandbag_earth"], parent=core)
    create_straight_hip_roof("NNRoof", 0.38, 0.30, 0.10, location=(0.38, 0.20, 0.33), ridge_ratio=0.68, mat_roof=m["thatch_roof"], mat_trim=m["wood_dark"], parent=core)
    create_cylinder("TTFlagPole", 0.009, 0.006, 0.44, 7, (0.30, -0.26, 0.26), mat=m["steel"], parent=core, bevel=0.0)
    create_waving_flag("TTFlag", 0.24, 0.16, location=(0.31, -0.26, 0.38), mat=m["flag_vn"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "tuyen_quang_l3.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 4. CAO BẰNG L1 — CHÙA PHẬT TÍCH TRÚC LÂM BẢN GIỐC (cao_bang_l1.glb)
# ---------------------------------------------------------------------------
def build_cao_bang_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_CAO_BANG_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    def _phien_nham(u, v):
        return max(0.14, 0.36 + 0.64 * max(0.0, v + 0.32))

    create_sculpted_hillside("PhienNhamHill", 1.56, 1.24, 0.26, _phien_nham, seg_x=18, seg_y=14, seed=55, location=(0, 0, 0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    for idx, (tx, ty, tz) in enumerate([(-0.62, 0.38, 0.18), (0.62, 0.38, 0.18), (-0.60, -0.28, 0.06), (0.60, -0.28, 0.06)]):
        create_pine_tree_hd(f"CB1_Pine_{idx}", 0.22, 0.088, (tx, ty, tz), m["wood_dark"], m["leaf"], parent=env, seed=51 + idx * 7)

    create_crisp_box("CB1_Terrace1", (0.94, 0.56, 0.07), (0, -0.10, 0.09), mat=m["ashlar"], parent=core)
    create_crisp_box("CB1_Terrace2", (0.86, 0.44, 0.12), (0, 0.28, 0.16), mat=m["stone"], parent=core)
    create_stepped_stairs("CB1_Steps1", 0.28, 0.20, 0.09, steps=4, location=(0, -0.44, 0.04), mat_step=m["stone"], with_walls=True, parent=core)
    create_stepped_stairs("CB1_Steps2", 0.24, 0.18, 0.10, steps=4, location=(0, 0.04, 0.12), mat_step=m["stone"], with_walls=True, parent=core)
    create_two_sided_vn_gate_hd("CB1_Gate", 0.62, 0.13, 0.22, arch_count=3, location=(0, -0.24, 0.125), mat_wall=m["ochre_french"], mat_recess=m["dark_void"], mat_trim=m["concrete_white"], mat_door=m["wood_red"], parent=core)
    _add_plaque("CB1_Plaque", 0.25, 0.064, (0, -0.318, 0.30), m["wood_dark"], m["plq_ban_gioc"], core)
    create_ribbed_vn_roof("CB1_GateRoof", width=0.70, depth=0.22, height=0.11, location=(0, -0.24, 0.345), curve_dip=0.23, corner_upturn=0.044, ridge_ratio=0.44, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    # Chính điện Tam Bảo trên đỉnh đồi
    create_crisp_box("CB1_MainHall", (0.68, 0.30, 0.22), (0, 0.28, 0.32), mat=m["ochre_french"], parent=core)
    for cx in (-0.24, -0.12, 0.0, 0.12, 0.24):
        create_cylinder(f"CB1_Col_{cx:.2f}", 0.013, 0.012, 0.21, 7, (cx, 0.13, 0.315), mat=m["wood_red"], parent=core, bevel=0.0)
    create_ribbed_vn_roof("CB1_MainRoof", width=0.80, depth=0.42, height=0.18, location=(0, 0.28, 0.43), curve_dip=0.24, corner_upturn=0.056, ridge_ratio=0.48, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    create_bronze_incense_burner("CB1_Inc", scale=0.74, location=(0.24, -0.04, 0.125), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)
    # Lầu chuông góc phải
    create_crisp_box("CB1_BellBase", (0.18, 0.18, 0.14), (-0.30, -0.04, 0.19), mat=m["ochre_french"], parent=core)
    create_ribbed_vn_roof("CB1_BellRoof", width=0.24, depth=0.24, height=0.085, location=(-0.30, -0.04, 0.26), curve_dip=0.22, corner_upturn=0.032, ridge_ratio=0.18, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], add_dragons=False, parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "cao_bang_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 5. CAO BẰNG L2 — THÁC BẢN GIỐC 3 TẦNG (cao_bang_l2.glb)
# ---------------------------------------------------------------------------
def build_cao_bang_l2():
    """Cảnh dựng lại theo ảnh thật 22/12/2026 nằm ở build_statue_scenes.py; hàm cũ lưu ở archive/2026-12-22-4-khoi-cu/."""
    from build_statue_scenes import build_cao_bang_l2 as build_scene
    return build_scene()


# ---------------------------------------------------------------------------
# 6. CAO BẰNG L3 — KHU DI TÍCH PÁC BÓ · HANG CỐC BÓ (cao_bang_l3.glb)
# ---------------------------------------------------------------------------
def build_cao_bang_l3():
    """Cảnh dựng lại theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-9-khoi-nui-da-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_cao_bang_l3()


# ---------------------------------------------------------------------------
# 7. THÁI NGUYÊN L1 — BẢO TÀNG VĂN HÓA CÁC DÂN TỘC VN (thai_nguyen_l1.glb)
# ---------------------------------------------------------------------------
def build_thai_nguyen_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_THAI_NGUYEN_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("TN1_Plaza", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"TN1_Lawn_{sx}", (0.30, 0.46, 0.028), (sx * 0.56, -0.30, 0.046), mat=m["grass"], parent=env)
        _add_lamp_post(f"TN1_Lamp_{sx}", (sx * 0.30, -0.44, 0.04), 0.14, m, env)
        create_b2_tree(f"TN1_Tree_{sx}", 0.22, 0.095, (sx * 0.60, 0.36, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=81 + sx * 9)
        create_b2_tree(f"TN1_TreeF_{sx}", 0.18, 0.082, (sx * 0.60, -0.34, 0.05), m["wood_dark"], m["leaf_moss"], parent=env, seed=91 + sx * 7)

    # Khối bảo tàng 2 cánh rộng + khối giữa cao mang bức phù điêu Trống Đồng + cầu thang hoành tráng -> CORE_MAIN
    # Bảo tàng Văn hóa Các Dân tộc (bám sát ref_01.jpg): đá hồng phấn · hiên 4 cột vuông · bức hoành đỏ · 2 tháp góc
    mus_rose = make_pbr_mat("MAT_TN_ROSE_STONE", (0.76, 0.60, 0.56, 1.0), roughness=0.82)
    mus_rose_trim = make_pbr_mat("MAT_TN_ROSE_TRIM", (0.64, 0.48, 0.44, 1.0), roughness=0.84)
    create_crisp_box("MusPlinth", (1.08, 0.64, 0.08), (0, 0.12, 0.08), mat=m["stone_dark"], parent=core)
    create_stepped_stairs("MusSteps", 0.54, 0.24, 0.08, steps=5, location=(0, -0.30, 0.04), mat_step=m["stone"], with_walls=True, parent=core)
    create_crisp_box("MusCenter", (0.58, 0.48, 0.34), (0, 0.14, 0.29), mat=mus_rose, parent=core)
    create_crisp_box("MusRecess", (0.46, 0.06, 0.22), (0, -0.095, 0.23), mat=m["dark_void"], parent=core)
    for cx in (-0.21, -0.07, 0.07, 0.21):
        create_crisp_box(f"MusPorticoCol_{cx:.2f}", (0.038, 0.044, 0.24), (cx, -0.115, 0.24), mat=mus_rose, parent=core)
    create_crisp_box("MusFrieze", (0.58, 0.055, 0.065), (0, -0.112, 0.39), mat=mus_rose_trim, parent=core)
    create_crisp_box("MusBanner", (0.42, 0.014, 0.028), (0, -0.138, 0.335), mat=m["wood_red"], parent=core)
    create_uv_box("MusMural", (0.46, 0.016, 0.062), (0, -0.138, 0.425), mat=m["museum_mural"], parent=core)
    create_crisp_box("MusParapet", (0.60, 0.50, 0.042), (0, 0.14, 0.48), mat=mus_rose_trim, parent=core)
    for sx in (-1, 1):
        create_crisp_box(f"MusCornerTower_{sx}", (0.20, 0.48, 0.40), (sx * 0.36, 0.14, 0.32), mat=mus_rose, parent=core)
        create_crisp_box(f"MusCornerCap_{sx}", (0.22, 0.50, 0.046), (sx * 0.36, 0.14, 0.54), mat=mus_rose_trim, parent=core)
        create_crisp_box(f"MusWing_{sx}", (0.14, 0.38, 0.24), (sx * 0.49, 0.16, 0.24), mat=mus_rose, parent=core)
        create_crisp_box(f"MusWingWin_{sx}", (0.10, 0.02, 0.08), (sx * 0.49, -0.032, 0.27), mat=m["terminal_glass"], parent=core)
        create_crisp_box(f"MusWingParapet_{sx}", (0.16, 0.40, 0.032), (sx * 0.49, 0.16, 0.37), mat=mus_rose_trim, parent=core)
        create_cylinder(f"TN1_Pole_{sx}", 0.009, 0.006, 0.42, 7, (sx * 0.38, -0.26, 0.25), mat=m["steel"], parent=core, bevel=0.0)
    create_waving_flag("TN1_Flag", 0.24, 0.15, location=(0.39, -0.26, 0.38), mat=m["flag_vn"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "thai_nguyen_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 8. THÁI NGUYÊN L2 — KHU DI TÍCH ATK ĐỊNH HÓA (thai_nguyen_l2.glb)
# ---------------------------------------------------------------------------
def build_thai_nguyen_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_THAI_NGUYEN_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    def _deo_de(u, v):
        return max(0.14, 0.34 + 0.66 * max(0.0, v + 0.30))

    create_sculpted_hillside("DeoDeSlope", 1.56, 1.24, 0.26, _deo_de, seg_x=18, seg_y=14, seed=77, location=(0, 0, 0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    for idx, (bx, by, bz) in enumerate([(-0.62, 0.34, 0.16), (0.62, 0.34, 0.16), (-0.58, -0.24, 0.06)]):
        _add_bamboo_cluster(f"ATK_Bamboo_{idx}", (bx, by, bz), 5, 0.32, m, env, seed=41 + idx * 7)
    create_pine_tree_hd("ATK_PineR", 0.22, 0.088, (0.60, -0.24, 0.06), m["wood_dark"], m["leaf"], parent=env, seed=49)

    create_crisp_box("ATK_Terrace", (0.86, 0.54, 0.07), (0, 0.20, 0.19), mat=m["ashlar"], parent=core)
    create_stepped_stairs("ATK_Steps", 0.28, 0.34, 0.18, steps=6, location=(0, -0.24, 0.045), mat_step=m["stone"], with_walls=True, parent=core)
    # Nhà Tưởng Niệm Chủ Tịch Hồ Chí Minh mái đao cong 2 tầng
    atk_cream = make_pbr_mat("MAT_ATK_CREAM", (0.86, 0.80, 0.68, 1.0), roughness=0.80)
    create_crisp_box("MemHall", (0.58, 0.32, 0.22), (-0.06, 0.22, 0.335), mat=atk_cream, parent=core)
    for cx in (-0.28, -0.14, 0.0, 0.14):
        create_cylinder(f"MemCol_{cx:.2f}", 0.015, 0.014, 0.21, 7, (cx, 0.055, 0.33), mat=m["wood_red"], parent=core, bevel=0.0)
    create_ribbed_vn_roof("MemRoof1", width=0.72, depth=0.44, height=0.14, location=(-0.06, 0.22, 0.445), curve_dip=0.24, corner_upturn=0.052, ridge_ratio=0.52, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["stone"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    create_ribbed_vn_roof("MemRoof2", width=0.44, depth=0.28, height=0.11, location=(-0.06, 0.22, 0.57), curve_dip=0.22, corner_upturn=0.038, ridge_ratio=0.40, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["stone"], mat_wood=m["wood_dark"], add_dragons=True, parent=core)
    create_bronze_incense_burner("ATK_Inc", scale=0.76, location=(0.24, 0.0, 0.225), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)
    # Lán Tỉn Keo nhà sàn mái tranh cọ đặc trưng trên sườn đồi bên phải (ref_01.jpg)
    for tx in (0.28, 0.48):
        for ty in (-0.32, -0.20):
            create_cylinder(f"TinKeoStilt_{tx:.2f}_{ty:.2f}", 0.009, 0.009, 0.09, 6, (tx, ty, 0.09), mat=m["wood_dark"], parent=core, bevel=0.0)
    create_crisp_box("TinKeoWall", (0.26, 0.16, 0.085), (0.38, -0.26, 0.165), mat=m["sandbag_earth"], parent=core)
    create_straight_hip_roof("TinKeoRoof", 0.36, 0.28, 0.11, location=(0.38, -0.26, 0.205), ridge_ratio=0.66, mat_roof=m["thatch_roof"], mat_trim=m["wood_dark"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "thai_nguyen_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 9. THÁI NGUYÊN L3 — ĐẢO BÀ GÓA & HỒ BA BỂ (thai_nguyen_l3.glb)
# ---------------------------------------------------------------------------
def build_thai_nguyen_l3():
    """Cảnh dựng lại theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-9-khoi-nui-da-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_thai_nguyen_l3()


# ---------------------------------------------------------------------------
# 10. LẠNG SƠN L1 — ĐỀN & CẦU KỲ CÙNG (lang_son_l1.glb)
# ---------------------------------------------------------------------------
def build_lang_son_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_LANG_SON_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    # Sông Kỳ Cùng chảy theo trục Y giữa bờ Tây (x=-0.62) và bờ Đông (x=+0.52)
    create_sculpted_wave_sea("KyCungRiver", 0.78, 1.24, thickness=0.056, seg_x=16, seg_y=22, amp=0.006, location=(-0.14, 0, 0), mat=m["water_jade"], parent=env)
    create_crisp_box("KC_BankW", (0.34, 1.24, 0.12), (-0.62, 0, 0.06), mat=m["ashlar"], parent=env)
    create_crisp_box("KC_BankE", (0.54, 1.24, 0.12), (0.52, 0, 0.06), mat=m["ashlar"], parent=env)
    for tx, ty in [(-0.64, 0.38), (-0.64, -0.44), (0.64, 0.48), (0.64, -0.46)]:
        create_b2_tree(f"KC_Tree_{tx:.2f}_{ty:.2f}", 0.22, 0.095, (tx, ty, 0.12), m["wood_dark"], m["leaf_moss"], parent=env, seed=int((tx + 2) * 23 + ty * 7))

    # Cầu Kỳ Cùng đỏ-trắng bắc nối bờ Tây <-> bờ Đông tại y=-0.22 -> CORE_MAIN
    create_crisp_box("KC_Deck", (1.06, 0.22, 0.036), (-0.12, -0.22, 0.18), mat=m["stone"], parent=core)
    create_crisp_box("KC_ArchBeam", (1.00, 0.20, 0.022), (-0.12, -0.22, 0.205), mat=m["wood_red"], parent=core)
    for sy_off in (-0.105, 0.105):
        create_turned_balustrade(f"KC_Rail_{sy_off:.3f}", 0.96, 0.068, 10, location=(-0.12, -0.22 + sy_off, 0.198), mat_rail=m["wood_red"], mat_baluster=m["concrete_white"], parent=core)
    for px in (-0.42, -0.22, -0.02, 0.18):
        create_crisp_box(f"KC_Pier_{px:.2f}", (0.056, 0.25, 0.16), (px, -0.22, 0.08), mat=m["concrete_white"], parent=core)
        _add_lamp_post(f"KC_Lamp_{px:.2f}", (px, -0.32, 0.198), 0.09, m, core)

    # Đền Kỳ Cùng bờ Đông (bám sát ảnh thật ref_01.jpg: mặt tiền 3 vòm vàng kem + 2 tháp vuông 2 tầng có cửa sổ tròn + mái đao cong)
    create_crisp_box("KC_TempleBase", (0.50, 0.44, 0.045), (0.42, 0.26, 0.14), mat=m["stone"], parent=core)
    create_crisp_box("KC_TempleBody", (0.36, 0.30, 0.20), (0.42, 0.29, 0.26), mat=m["ochre_french"], parent=core)
    create_crisp_arched_wall("KC_Facade3Arch", width=0.34, thickness=0.045, height=0.20, arch_count=3, arch_height_ratio=0.72, arch_width_ratio=0.58, location=(0.42, 0.14, 0.16), mat_wall=m["ochre_french"], mat_recess=m["dark_void"], parent=core)
    _add_plaque("KC_Plaque", 0.22, 0.058, (0.42, 0.106, 0.33), m["wood_red"], m["plq_ky_cung"], core)
    create_ribbed_vn_roof("KC_TempleRoof", width=0.40, depth=0.32, height=0.11, location=(0.42, 0.29, 0.36), curve_dip=0.22, corner_upturn=0.036, ridge_ratio=0.46, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["stone"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    for sx in (-1, 1):
        tx = 0.42 + sx * 0.21
        create_crisp_box(f"KC_TowerBase_{sx}", (0.125, 0.14, 0.28), (tx, 0.16, 0.30), mat=m["ochre_french"], parent=core)
        for px_off in (-0.058, 0.058):
            create_crisp_box(f"KC_TowerPil_{sx}_{px_off:.3f}", (0.018, 0.018, 0.285), (tx + px_off, 0.090, 0.30), mat=m["wood_red"], parent=core)
        create_crisp_box(f"KC_TowerRedBand_{sx}", (0.138, 0.152, 0.022), (tx, 0.16, 0.265), mat=m["wood_red"], parent=core)
        create_crisp_box(f"KC_TowerTrim_{sx}", (0.145, 0.16, 0.022), (tx, 0.16, 0.445), mat=m["wood_red"], parent=core)
        create_crisp_box(f"KC_TowerTop_{sx}", (0.115, 0.12, 0.14), (tx, 0.16, 0.52), mat=m["ochre_french"], parent=core)
        create_crisp_box(f"KC_TowerTopRed_{sx}", (0.068, 0.014, 0.088), (tx, 0.098, 0.52), mat=m["wood_red"], parent=core)
        create_cylinder(f"KC_OculusRim_{sx}", 0.036, 0.036, 0.022, 12, (tx, 0.092, 0.37), rotation=(math.pi * 0.5, 0, 0), mat=m["wood_red"], parent=core, bevel=0.0)
        create_cylinder(f"KC_OculusDark_{sx}", 0.024, 0.024, 0.026, 12, (tx, 0.090, 0.37), rotation=(math.pi * 0.5, 0, 0), mat=m["dark_void"], parent=core, bevel=0.0)
        create_vn_stupa_tier_roof(f"KC_TowerRoof_{sx}", inner_r=0.055, outer_r=0.115, height=0.075, sides=4, upturn=0.020, location=(tx, 0.16, 0.59), rot_z=math.pi * 0.25, mat_roof=m["roof_aged"], mat_ridge=m["stone"], parent=core)
    create_bronze_incense_burner("KC_Inc", scale=0.68, location=(0.42, 0.01, 0.12), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)
    create_cylinder("KC_FlagPole", 0.008, 0.006, 0.38, 7, (0.42, 0.12, 0.55), mat=m["steel"], parent=core, bevel=0.0)
    create_waving_flag("KC_Flag", 0.18, 0.12, location=(0.43, 0.12, 0.66), mat=m["flag_vn"], parent=core)
    create_stepped_stairs("KC_WharfSteps", 0.20, 0.18, 0.10, steps=4, location=(0.24, 0.24, 0.02), rotation=(0, 0, -math.pi * 0.5), mat_step=m["stone"], with_walls=True, parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "lang_son_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 11. LẠNG SƠN L2 — THÀNH NHÀ MẠC & NÀNG TÔ THỊ (lang_son_l2.glb)
# ---------------------------------------------------------------------------
def build_lang_son_l2():
    """Cảnh tượng đài dựng theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-tuong-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_lang_son_l2()


# ---------------------------------------------------------------------------
# 12. LẠNG SƠN L3 — CỬA KHẨU QUỐC TẾ HỮU NGHỊ (lang_son_l3.glb)
# ---------------------------------------------------------------------------
def build_lang_son_l3():
    import build_statue_scenes as S

    m, core, env = S.begin("lang_son_l3")
    qm_grey_white = S.mat9("qm_grey_white", (0.82, 0.81, 0.76), 0.78)
    qm_cream = S.mat9("qm_cream", (0.88, 0.85, 0.75), 0.82)
    qm_glass = S.mat9("qm_dark_glass", (0.14, 0.17, 0.21), 0.18, metal=0.45)
    qm_crimson = S.mat9("qm_crimson", (0.58, 0.10, 0.12), 0.56)
    qm_road = S.mat9("qm_road", (0.28, 0.29, 0.30), 0.90)

    # Đại lộ rộng vạch trắng đi xuyên qua cổng Quốc Môn
    create_crisp_box("HN_Asphalt", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=qm_road, parent=env)
    for lx in (-0.18, 0.18):
        for dy in (-0.40, -0.15, 0.15, 0.40):
            create_crisp_box(f"HN_Lane_{lx:.2f}_{dy:.2f}", (0.018, 0.14, 0.005), (lx, dy, 0.042), mat=qm_grey_white, parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"HN_Sidewalk_{sx}", (0.26, 1.18, 0.022), (sx * 0.65, 0, 0.050), mat=qm_grey_white, parent=env)
        for ty in (-0.38, -0.10, 0.28):
            S.bushy_tree(f"HN_Tree_{sx}_{ty:.2f}", 0.18, 0.085, (sx * 0.66, ty, 0.060), m, env, seed=int((ty + 3) * 19 + sx))

    # Dãy núi biên giới phía sau (dáng đồi đá vôi tự nhiên, không lồi xuống dưới đáy sân)
    create_sculpted_rock_mound("HN_CragL", 0.34, 0.17, 0.30, subdivisions=14, noise_amp=0.10, seed=97, location=(-0.44, 0.47, 0.040), mat=m["karst"], parent=env, flat_top_ratio=0.35)
    create_sculpted_rock_mound("HN_CragC", 0.42, 0.16, 0.38, subdivisions=14, noise_amp=0.12, seed=98, location=(0.0, 0.49, 0.040), mat=m["leaf_moss"], parent=env, flat_top_ratio=0.30)
    create_sculpted_rock_mound("HN_CragR", 0.34, 0.17, 0.32, subdivisions=14, noise_amp=0.10, seed=99, location=(0.44, 0.47, 0.040), mat=m["karst"], parent=env, flat_top_ratio=0.35)
    for idx_t, (tx, ty, tz) in enumerate(((-0.56, 0.46, 0.24), (-0.18, 0.50, 0.30), (0.22, 0.50, 0.30), (0.56, 0.46, 0.24))):
        S.bushy_tree(f"HN_HillTree_{idx_t}", 0.16, 0.08, (tx, ty, tz), m, env, seed=140 + idx_t, leaf=m["leaf_moss"] if idx_t % 2 else m["leaf"])

    # TÒA NHÀ NGANG DÀI XÁM TRẮNG VẮT NGANG ĐẠI LỘ + GIỮA CÓ MÁI ĐỎ NHỌN (bám sát lang_son_l3/ref_01.jpg)
    # 1) Hai trụ chân đế chữ V nghiêng màu xám trắng nâng nhịp dầm ngang (thông thoáng 3 làn đường)
    for sx in (-1, 1):
        px_base = sx * 0.34
        create_crisp_box(f"QM_PierBot_{sx}", (0.14, 0.24, 0.040), (px_base, 0.02, 0.060), mat=qm_grey_white, parent=core)
        create_crisp_box(f"QM_PierLegIn_{sx}", (0.075, 0.18, 0.16), (px_base - sx * 0.025, 0.02, 0.145), rotation=(0, sx * 0.26, 0), mat=qm_grey_white, parent=core)
        create_crisp_box(f"QM_PierLegOut_{sx}", (0.085, 0.20, 0.16), (px_base + sx * 0.055, 0.02, 0.145), rotation=(0, -sx * 0.20, 0), mat=qm_grey_white, parent=core)
        # Trạm đón kính nhỏ hai bên hông dưới cánh
        create_crisp_box(f"QM_WingBase_{sx}", (0.28, 0.20, 0.12), (sx * 0.56, 0.02, 0.100), mat=qm_grey_white, parent=core)
        create_crisp_box(f"QM_WingGateGlass_{sx}", (0.12, 0.206, 0.075), (sx * 0.56, 0.02, 0.088), mat=qm_glass, parent=core)

    # 2) Dầm cầu bê tông xám trắng ngang dài suốt tòa nhà (W=1.36) + hàng lỗ bầu dục (portholes)
    create_crisp_box("QM_MainBeam", (1.36, 0.22, 0.074), (0, 0.02, 0.222), mat=qm_cream, parent=core)
    for ox in (-0.54, -0.44, -0.26, -0.17, -0.08, 0.0, 0.08, 0.17, 0.26, 0.44, 0.54):
        create_cylinder(f"QM_Porthole_{ox:.2f}", 0.016, 0.016, 0.228, 8, (ox, 0.02, 0.222), rotation=(math.pi * 0.5, 0, 0), mat=m["dark_void"], parent=core, bevel=0.0)

    # 3) Dải hành lang kính xám đen dài ngang toàn bộ tầng trên (2 đầu vát chéo lên như cánh mở rộng)
    S.loft("QM_GlassGallery", [
        (0.258, [(-0.67, -0.095), (0.67, -0.095), (0.67, 0.135), (-0.67, 0.135)]),
        (0.355, [(-0.74, -0.095), (0.74, -0.095), (0.74, 0.135), (-0.74, 0.135)]),
    ], qm_glass, core)
    # Thanh đố kính dọc xám trắng tạo nhịp cửa sổ dài (đúng ref_01)
    for mx in (-0.64, -0.52, -0.40, -0.28, -0.16, 0.16, 0.28, 0.40, 0.52, 0.64):
        create_crisp_box(f"QM_Mullion_{mx:.2f}", (0.010, 0.198, 0.098), (mx, 0.02, 0.306), mat=qm_grey_white, parent=core)

    # 4) Khối kính tam giác & Quốc huy ở chính giữa + Mái đỏ sẫm chạy ngang có CHÓP TAM GIÁC NHỌN GIỮA
    S.quads("QM_CenterTriGlass", [
        ([(-0.18, -0.096, 0.355), (0.18, -0.096, 0.355), (0.0, -0.096, 0.515)], None),
        ([(0.18, 0.136, 0.355), (-0.18, 0.136, 0.355), (0.0, 0.136, 0.515)], None),
    ], qm_glass, core)
    create_crisp_box("QM_CenterRoofTrim", (0.36, 0.23, 0.010), (0, 0.02, 0.360), mat=qm_grey_white, parent=core)

    # Hai cánh mái đỏ ngang dài + 2 mái dốc nhọn chính giữa
    create_crisp_box("QM_RedWingL", (0.58, 0.25, 0.024), (-0.45, 0.02, 0.372), rotation=(0, 0.055, 0), mat=qm_crimson, parent=core)
    create_crisp_box("QM_RedWingR", (0.58, 0.25, 0.024), (0.45, 0.02, 0.372), rotation=(0, -0.055, 0), mat=qm_crimson, parent=core)
    create_crisp_box("QM_CenterPeakL", (0.245, 0.255, 0.028), (-0.095, 0.02, 0.448), rotation=(0, -0.78, 0), mat=qm_crimson, parent=core)
    create_crisp_box("QM_CenterPeakR", (0.245, 0.255, 0.028), (0.095, 0.02, 0.448), rotation=(0, 0.78, 0), mat=qm_crimson, parent=core)
    # Quốc huy vàng tròn chính giữa tam giác kính (rõ mặt trước & sau)
    create_cylinder("NationalEmblem", 0.044, 0.044, 0.016, 16, (0.0, -0.100, 0.425), rotation=(math.pi * 0.5, 0, 0), mat=m["gold"], parent=core, bevel=0.0)

    # 5) Thanh chắn trạm kiểm soát nhỏ & cột cờ
    for sx in (-1, 1):
        create_crisp_box(f"BarrierBox_{sx}", (0.035, 0.035, 0.075), (sx * 0.44, -0.34, 0.078), mat=qm_crimson, parent=core)
        create_crisp_box(f"BarrierArm_{sx}", (0.24, 0.012, 0.012), (sx * 0.32, -0.34, 0.102), mat=qm_grey_white, parent=core)
    S.flag_pole("HN_Flag", (-0.54, -0.22, 0.040), 0.36, m, core, w=0.10)
    return S.finish("lang_son_l3")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build Batch 3B High-Detail (12 Northeast Landmarks)")
    parser.add_argument("--only", default="", help="Comma-separated IDs")
    args = parser.parse_args(argv)
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    builders = [
        ("tuyen_quang_l1", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "tuyen_quang_l1")),
        ("tuyen_quang_l2", build_tuyen_quang_l2),
        ("tuyen_quang_l3", build_tuyen_quang_l3),
        ("cao_bang_l1", lambda: _delegate_scene("build_arch_scenes_m1_d3", "ARCH_M1_D3_SCENES", "cao_bang_l1")),
        ("cao_bang_l2", build_cao_bang_l2),
        ("cao_bang_l3", build_cao_bang_l3),
        ("thai_nguyen_l1", build_thai_nguyen_l1),
        ("thai_nguyen_l2", build_thai_nguyen_l2),
        ("thai_nguyen_l3", build_thai_nguyen_l3),
        ("lang_son_l1", build_lang_son_l1),
        ("lang_son_l2", build_lang_son_l2),
        ("lang_son_l3", build_lang_son_l3),
    ]
    ran = []
    for bid, fn in builders:
        if only and bid not in only:
            continue
        fn()
        ran.append(bid)
    print(f"[build_batch3b_hd] Hoàn tất xuất {len(ran)} công trình: {', '.join(ran)}")


if __name__ == "__main__":
    main()
