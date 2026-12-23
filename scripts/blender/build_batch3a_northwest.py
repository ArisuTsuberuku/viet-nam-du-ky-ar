"""
Nâng cấp High-Detail 12 công trình Đợt 3A — Vùng Tây Bắc (38 -> 50 / 110):
  1. son_la_l1    — Cầu Pá Uôn (5 trụ chữ H cao vút · dầm hộp vòm uốn cong · đèn cầu · thung lũng sông Đà)
  2. son_la_l2    — Di Tích Nhà Tù Sơn La & Cây Đào Tô Hiệu (tường đá/gạch đổ tích · tháp canh · hoa đào hồng)
  3. son_la_l3    — Nhà Máy Thủy Điện Sơn La (đập cong 8 cửa xả · 2 cẩu trục cam · 6 tổ máy & ống áp lực)
  4. dien_bien_l1 — Cầu Mường Thanh (cầu dàn thép Bailey 9 nhịp · sông Nậm Rốm · mốc lịch sử)
  5. dien_bien_l2 — Hầm Chỉ Huy Đờ Cát (mái vòm thép Quonset 14 sườn · bao cát xếp lớp · chiến hào · cờ)
  6. dien_bien_l3 — Tượng Đài Chiến Thắng Điện Biên Phủ (Đồi D1 điêu khắc · bệ đá xanh · 3 tượng đồng + cờ đồng)
  7. lai_chau_l1  — Đền Vua Lê Thái Tổ (Nậm Nhùn · Tam Quan biển vàng · Nhà bia Lê Lợi · Chính điện 2 tầng)
  8. lai_chau_l2  — Cầu Kính Rồng Mây (Đèo Ô Quy Hồ · vách đá karst · tháp thang kính · cầu kính & đài tròn)
  9. lai_chau_l3  — Tượng Đài Bác Hồ Với Đồng Bào Lai Châu (phù điêu cánh cung 5 mảng · Bác Hồ & 6 đồng bào)
 10. lao_cai_l1   — Nhà Thờ Đá Sa Pa (Gothic đá chẻ xám · cửa lancet · trụ bổ tường · mái đá phiến · thánh giá)
 11. lao_cai_l2   — Ga Cáp Treo Fansipan (Ga Hoàng Liên 2 cấp · tháp lưới thép · 3 dây cáp · 2 cabin kính)
 12. lao_cai_l3   — Chóp Đỉnh Fansipan 3.143m & Đại Tượng Phật (sàn gỗ · chóp inox · đỗ quyên · Phật CC BY)

Chạy bằng Blender 5.1.2 (MSI):
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" --python-exit-code 1 -b -P scripts/blender/build_batch3a_northwest.py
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
    create_curved_embankment_dam,
    create_pine_tree_hd,
    create_sculpted_figure_group_hd,
    create_sculpted_hillside,
    create_sculpted_karst_islet,
    create_two_sided_vn_gate_hd,
    export_hd_batch_glb,
    import_sculpted_statue_prop,
)
from kitbash_vn_highdetail import (
    OUT_LANDMARKS,
    SKETCHFAB_DIR,
    apply_weighted_smooth,
    clone_prop_instance,
    create_ribbed_vn_roof,
    create_sculpted_rock_mound,
    create_sculpted_wave_sea,
    create_turned_balustrade,
    import_sketchfab_prop,
)
from lib_diorama import clear_scene, create_cylinder, create_empty, link_to_parent, make_pbr_mat


def _delegate_scene(mod_name: str, dict_name: str, lid: str):
    import importlib
    return getattr(importlib.import_module(mod_name), dict_name)[lid]()

SF_ROCKS_PACK = SKETCHFAB_DIR / "prop_rocks_pack" / "3c14c9eb84a94cd1a353849607ea2550.glb"
SF_BUDDHA = SKETCHFAB_DIR / "prop_buddha_seated" / "a98a99cf814842acbaa3c2497581ecb5.glb"


def _add_plaque(name: str, w: float, h: float, loc, mat_back, mat_face, parent):
    create_crisp_box(f"{name}_Back", (w + 0.022, 0.020, h + 0.014), (loc[0], loc[1] + 0.011, loc[2]), mat=mat_back, parent=parent)
    create_uv_box(name, (w, 0.012, h), loc, mat=mat_face, parent=parent)


def _add_lamp_post(name: str, loc, h: float, m: dict, parent):
    create_cylinder(f"{name}_Base", 0.015, 0.011, 0.036, 7, (loc[0], loc[1], loc[2] + 0.018), mat=m["stone_dark"], parent=parent, bevel=0.0)
    create_cylinder(f"{name}_Pole", 0.005, 0.004, h, 6, (loc[0], loc[1], loc[2] + 0.036 + h * 0.5), mat=m["stone_dark"], parent=parent, bevel=0.0)
    create_cylinder(f"{name}_Globe", 0.014, 0.014, 0.022, 7, (loc[0], loc[1], loc[2] + 0.036 + h + 0.01), mat=m["led_warm"], parent=parent, bevel=0.0)


def _add_haunched_girder_span(name: str, x0: float, x1: float, y: float, z_top: float, depth_end: float, depth_mid: float, width: float, mat, parent):
    """Dầm hộp bê tông uốn vòm bụng cong đặc trưng Cầu Pá Uôn."""
    bm = bmesh.new()
    segs = 8
    hw = width * 0.5
    top_l, top_r, bot_l, bot_r = [], [], [], []
    for i in range(segs + 1):
        t = i / segs
        x = x0 + (x1 - x0) * t
        s = abs(t * 2.0 - 1.0) ** 2.1
        d = depth_mid + (depth_end - depth_mid) * s
        top_l.append(bm.verts.new((x, y - hw, z_top)))
        top_r.append(bm.verts.new((x, y + hw, z_top)))
        bot_l.append(bm.verts.new((x, y - hw, z_top - d)))
        bot_r.append(bm.verts.new((x, y + hw, z_top - d)))
    for i in range(segs):
        bm.faces.new((top_l[i], top_l[i + 1], top_r[i + 1], top_r[i]))
        bm.faces.new((bot_r[i], bot_r[i + 1], bot_l[i + 1], bot_l[i]))
        bm.faces.new((bot_l[i], bot_l[i + 1], top_l[i + 1], top_l[i]))
        bm.faces.new((top_r[i], top_r[i + 1], bot_r[i + 1], bot_r[i]))
    bm.faces.new((bot_l[0], top_l[0], top_r[0], bot_r[0]))
    bm.faces.new((bot_r[segs], top_r[segs], top_l[segs], bot_l[segs]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(mat)
    link_to_parent(o, parent)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


# ---------------------------------------------------------------------------
# 1. SƠN LA L1 — CẦU PÁ UÔN (son_la_l1.glb)
# ---------------------------------------------------------------------------
def build_son_la_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_SON_LA_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_sculpted_wave_sea("DaReservoir", 1.56, 1.24, thickness=0.048, seg_x=24, seg_y=18, amp=0.007, location=(0, 0, 0), mat=m["water_jade"], parent=env)

    def _left_slope(u, v):
        return max(0.06, min(1.0, (0.48 - u * 0.58) * (0.78 + 0.22 * math.sin((v + 0.5) * 1.8))))

    def _right_slope(u, v):
        return max(0.06, min(1.0, (0.48 + u * 0.58) * (0.78 + 0.22 * math.cos((v - 0.3) * 1.6))))

    # Lùi sườn đồi sang 2 mép để mở rộng lòng hồ Sông Đà, lộ đủ 5 trụ đôi chữ H thanh cao
    create_sculpted_hillside("PaUonBankL", 0.28, 1.22, 0.62, _left_slope, seg_x=10, seg_y=16, seed=101, location=(-0.64, 0.0, 0.0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    create_sculpted_hillside("PaUonBankR", 0.28, 1.22, 0.62, _right_slope, seg_x=10, seg_y=16, seed=102, location=(0.64, 0.0, 0.0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)

    r_src = import_sketchfab_prop(
        SF_ROCKS_PACK, target_max_dim=0.20, target_tris=420, location=(-0.54, -0.34, 0.03),
        parent=env, name_prefix="PU_Rock", include_prefixes=("Rock01", "Rock02"), tex_max_dim=160,
    )
    clone_prop_instance(r_src, "PU_Rock_R", location=(0.54, 0.30, 0.03), rotation=(0, 0, 1.8), scale=0.92, parent=env)
    for idx, (tx, ty, tz) in enumerate([
        (-0.68, -0.36, 0.42), (-0.68, 0.28, 0.46), (-0.62, 0.44, 0.32),
        (0.68, -0.36, 0.42), (0.68, 0.28, 0.46), (0.62, 0.44, 0.34),
    ]):
        create_pine_tree_hd(f"PU_Pine_{idx}", 0.16, 0.070, (tx, ty, tz), m["wood_dark"], m["leaf"], parent=env, seed=11 + idx * 7)

    # Cầu Pá Uôn: 5 trụ đôi chữ H thanh cao trải dài across mặt hồ + 4 nhịp dầm hộp bụng vòm uốn cong -> CORE_MAIN
    deck_z = 0.66
    create_crisp_box("BridgeRoadDeck", (1.56, 0.22, 0.034), (0, 0, deck_z), mat=m["stone_dark"], parent=core)
    for sx in range(-7, 8):
        create_crisp_box(f"Dash_{sx}", (0.060, 0.012, 0.006), (sx * 0.098, 0, deck_z + 0.020), mat=m["concrete_white"], parent=core)
    for sy in (-0.102, 0.102):
        create_crisp_box(f"Parapet_{sy:.3f}", (1.56, 0.016, 0.040), (0, sy, deck_z + 0.034), mat=m["concrete_white"], parent=core)

    pier_xs = [-0.54, -0.27, 0.0, 0.27, 0.54]
    for i in range(len(pier_xs) - 1):
        _add_haunched_girder_span(f"PU_Span_{i}", pier_xs[i], pier_xs[i + 1], 0.0, deck_z - 0.017, 0.092, 0.032, 0.18, m["concrete_white"], core)
    for sx in (-1, 1):
        create_crisp_box(f"PU_Abut_{sx}", (0.16, 0.24, 0.18), (sx * 0.70, 0, deck_z - 0.09), mat=m["stone"], parent=core)

    for px in pier_xs:
        is_water = abs(px) < 0.35
        base_z = 0.032 if is_water else 0.20
        ph = deck_z - 0.052 - base_z
        create_crisp_box(f"Footing_{px:.2f}", (0.078, 0.19, 0.045), (px, 0, base_z + 0.018), mat=m["stone_dark"], parent=core)
        for sy in (-0.052, 0.052):
            create_crisp_box(f"PierLeg_{px:.2f}_{sy:.2f}", (0.046, 0.040, ph), (px, sy, base_z + ph * 0.5), mat=m["concrete_white"], parent=core)
        for hz in (base_z + ph * 0.34, base_z + ph * 0.68, deck_z - 0.056):
            create_crisp_box(f"PierBrace_{px:.2f}_{hz:.2f}", (0.054, 0.155, 0.024), (px, 0, hz), mat=m["stone"], parent=core)
        _add_lamp_post(f"PU_LampF_{px:.2f}", (px, -0.098, deck_z + 0.052), 0.076, m, core)
        _add_lamp_post(f"PU_LampB_{px:.2f}", (px, 0.098, deck_z + 0.052), 0.076, m, core)

    export_hd_batch_glb(OUT_LANDMARKS / "son_la_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 2. SƠN LA L2 — DI TÍCH NHÀ TÙ SƠN LA & CÂY ĐÀO TÔ HIỆU (son_la_l2.glb)
# ---------------------------------------------------------------------------
def build_son_la_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_SON_LA_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    def _khau_ca(u, v):
        return max(0.08, 0.25 + 0.55 * max(0.0, v + 0.2) * (0.7 + 0.3 * math.cos(u * 1.8)))

    create_sculpted_hillside("KhauCaSlope", 1.54, 1.24, 0.16, _khau_ca, seg_x=18, seg_y=16, noise_amp=0.014, seed=112, location=(0, 0, 0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    create_crisp_box("PrisonGroundPad", (1.16, 0.98, 0.05), (0, 0.0, 0.065), mat=m["sapa_stone"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.62, 0.42), (0.62, 0.42), (0.62, -0.34), (-0.62, -0.34)]):
        create_pine_tree_hd(f"SL_Pine_{idx}", 0.21, 0.085, (tx, ty, 0.06), m["wood_dark"], m["leaf"], parent=env, seed=21 + idx * 7)

    # Tường thành đá chẻ, cổng vòm 2 mặt, phế tích gạch đỏ cổ (đúng ảnh Wikimedia!) & tháp canh -> CORE_MAIN
    create_crisp_box("PrisonCourt", (0.98, 0.84, 0.04), (0, 0.04, 0.10), mat=m["ashlar"], parent=core)
    create_two_sided_vn_gate_hd("PrisonGate", 0.58, 0.13, 0.29, arch_count=1, location=(-0.10, -0.32, 0.12), mat_wall=m["sapa_stone"], mat_recess=m["dark_void"], mat_trim=m["terracotta_carved"], mat_door=m["wood_dark"], parent=core)
    create_crisp_box("WallFL", (0.22, 0.11, 0.25), (-0.42, -0.32, 0.245), mat=m["sapa_stone"], parent=core)
    create_crisp_box("WallFR", (0.30, 0.11, 0.25), (0.33, -0.32, 0.245), mat=m["sapa_stone"], parent=core)
    # Tường gạch đổ tích & trụ gạch đứng đặc trưng ảnh thật
    create_crisp_box("RuinPillarBrick", (0.095, 0.095, 0.34), (-0.34, -0.14, 0.29), mat=m["terracotta_carved"], parent=core)
    create_crisp_box("RuinLowWall1", (0.30, 0.06, 0.12), (-0.08, -0.06, 0.18), mat=m["sapa_stone"], parent=core)
    create_crisp_box("RuinLowWall2", (0.06, 0.24, 0.14), (0.14, 0.02, 0.19), mat=m["sapa_stone"], parent=core)

    # Dãy nhà giam & phòng trưng bày mái ngói rêu + tháp canh
    create_crisp_box("CellWingRear", (0.64, 0.30, 0.25), (-0.12, 0.28, 0.245), mat=m["sapa_stone"], parent=core)
    create_crisp_arched_wall("CellArches", width=0.62, thickness=0.05, height=0.20, arch_count=4, arch_height_ratio=0.70, arch_width_ratio=0.52, location=(-0.12, 0.13, 0.12), mat_wall=m["sapa_stone"], mat_recess=m["dark_void"], parent=core)
    create_ribbed_vn_roof("CellRoof", width=0.72, depth=0.38, height=0.14, location=(-0.12, 0.28, 0.37), curve_dip=0.12, corner_upturn=0.015, ridge_ratio=0.66, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_terracotta"], mat_wood=m["wood_dark"], add_dragons=False, parent=core)

    create_crisp_box("WatchTower", (0.24, 0.24, 0.44), (0.35, 0.28, 0.34), mat=m["sapa_stone"], parent=core)
    create_crisp_box("WT_Win", (0.07, 0.02, 0.09), (0.35, 0.155, 0.46), mat=m["dark_void"], parent=core)
    create_straight_hip_roof("WTRoof", 0.30, 0.30, 0.12, location=(0.35, 0.28, 0.56), ridge_ratio=0.15, mat_roof=m["roof_aged"], mat_trim=m["stone"], parent=core)

    # Cây Đào Tô Hiệu hoa hồng rực rỡ trong bồn đá
    create_crisp_box("PeachPlanter", (0.20, 0.20, 0.06), (-0.30, 0.04, 0.15), mat=m["stone_dark"], parent=core)
    create_b2_tree("ToHieuPeach", height=0.32, crown_r=0.16, location=(-0.30, 0.04, 0.16), mat_trunk=m["wood_dark"], mat_leaf=m["blossom_pink"], parent=core, seed=19)

    export_hd_batch_glb(OUT_LANDMARKS / "son_la_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 3. SƠN LA L3 — NHÀ MÁY THỦY ĐIỆN SƠN LA (son_la_l3.glb)
# ---------------------------------------------------------------------------
def build_son_la_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_SON_LA_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_sculpted_wave_sea("SonLaDownstream", 1.56, 1.24, thickness=0.046, seg_x=22, seg_y=18, amp=0.006, location=(0, 0, 0), mat=m["water_jade"], parent=env)
    create_crisp_box("UpperReservoir", (0.94, 0.34, 0.42), (0, 0.34, 0.22), mat=m["water_sea"], parent=env)

    def _side_h(u, v):
        return max(0.24, min(1.0, 0.72 + 0.28 * math.sin((v + 0.3) * 1.5)))

    def _back_h(u, v):
        return max(0.22, (0.50 + 0.50 * max(0.0, v)) * (0.80 + 0.20 * math.cos(u * 2.1)))

    create_sculpted_hillside("SL_HillL", 0.40, 1.22, 0.58, _side_h, seg_x=12, seg_y=16, seed=120, location=(-0.58, 0.0, 0.0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    create_sculpted_hillside("SL_HillR", 0.40, 1.22, 0.58, _side_h, seg_x=12, seg_y=16, seed=121, location=(0.58, 0.0, 0.0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    create_sculpted_hillside("SL_BackRidge", 1.54, 0.28, 0.60, _back_h, seg_x=20, seg_y=8, seed=122, location=(0.0, 0.50, 0.0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)

    r_src = import_sketchfab_prop(
        SF_ROCKS_PACK, target_max_dim=0.22, target_tris=420, location=(-0.44, -0.34, 0.03),
        parent=env, name_prefix="SL3_Rock", include_prefixes=("Rock01", "Rock02"), tex_max_dim=160,
    )
    clone_prop_instance(r_src, "SL3_Rock_R", location=(0.44, -0.34, 0.03), rotation=(0, 0, 1.7), scale=0.88, parent=env)
    for idx, (tx, ty, tz) in enumerate([
        (-0.64, -0.26, 0.44), (-0.64, 0.28, 0.50), (0.64, -0.26, 0.44), (0.64, 0.28, 0.50),
        (-0.24, 0.55, 0.48), (0.24, 0.55, 0.48),
    ]):
        create_pine_tree_hd(f"SL3_Pine_{idx}", 0.18, 0.075, (tx, ty, tz), m["wood_dark"], m["leaf"], parent=env, seed=31 + idx * 5)

    # Đập trọng lực cong 8 cửa xả tràn + 2 cẩu trục chân dê màu cam (đúng ảnh Wikimedia!) -> CORE_MAIN
    create_curved_embankment_dam("SonLaDam", width=1.02, depth=0.46, height=0.48, spillways=12, location=(0, 0.06, 0.034), mats=m, parent=core)
    create_sculpted_wave_sea("SL_FoamPool", 0.86, 0.24, thickness=0.048, seg_x=20, seg_y=10, amp=0.010, location=(0, -0.22, 0.018), mat=m["foam"], parent=core)
    for cx in (-0.20, 0.18):
        for sx in (-0.045, 0.045):
            create_crisp_box(f"GantryLeg_{cx:.2f}_{sx:.3f}", (0.016, 0.065, 0.18), (cx + sx, 0.06, 0.60), mat=m["crane_orange"], parent=core)
        create_crisp_box(f"GantryBeam_{cx:.2f}", (0.125, 0.085, 0.028), (cx, 0.06, 0.695), mat=m["crane_orange"], parent=core)
        create_crisp_box(f"GantryCab_{cx:.2f}", (0.055, 0.048, 0.034), (cx, 0.04, 0.725), mat=m["crane_orange"], parent=core)
    # Nhà máy 6 tổ máy kính xanh & ống áp lực dưới chân đập
    create_crisp_box("PowerHouseMain", (0.42, 0.18, 0.19), (0.28, -0.22, 0.13), mat=m["stone"], parent=core)
    create_crisp_box("PH_Windows", (0.38, 0.02, 0.065), (0.28, -0.312, 0.16), mat=m["terminal_glass"], parent=core)
    create_crisp_box("PH_RoofMain", (0.45, 0.21, 0.024), (0.28, -0.22, 0.235), mat=m["roof_teal"], parent=core)
    for pi in range(6):
        px = 0.12 + pi * 0.062
        create_cylinder(f"Penstock_{pi}", 0.018, 0.018, 0.22, 8, (px, -0.10, 0.20), rotation=(0.68, 0, 0), mat=m["steel"], parent=core, bevel=0.0)

    export_hd_batch_glb(OUT_LANDMARKS / "son_la_l3.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 4. ĐIỆN BIÊN L1 — CẦU MƯỜNG THANH (dien_bien_l1.glb)
# ---------------------------------------------------------------------------
def build_dien_bien_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_DIEN_BIEN_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("MuongThanhBase", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_sculpted_wave_sea("NamRomRiver", 0.96, 1.22, thickness=0.056, seg_x=18, seg_y=22, amp=0.006, location=(0, 0, 0), mat=m["water_jade"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"Bank_{sx}", (0.32, 1.22, 0.14), (sx * 0.62, 0, 0.09), mat=m["ashlar"], parent=env)
        create_turned_balustrade(f"BankRailN_{sx}", 0.36, 0.065, 5, location=(sx * 0.47, 0.38, 0.16), rotation=(0, 0, math.pi * 0.5), mat_rail=m["stone"], mat_baluster=m["concrete_white"], parent=env)
        create_turned_balustrade(f"BankRailS_{sx}", 0.36, 0.065, 5, location=(sx * 0.47, -0.38, 0.16), rotation=(0, 0, math.pi * 0.5), mat_rail=m["stone"], mat_baluster=m["concrete_white"], parent=env)
        for idx_t, ty in enumerate((-0.40, 0.40)):
            create_b2_tree(f"DB1_Tree_{sx}_{idx_t}", 0.24, 0.11, (sx * 0.63, ty, 0.16), m["wood_dark"], m["leaf_moss"], parent=env, seed=41 + sx * 5 + idx_t * 9)

    galv_steel = make_pbr_mat("MAT_MT_GALV_STEEL", (0.62, 0.65, 0.66, 1.0), roughness=0.42, metallic=0.65)
    create_bailey_truss_bridge("MuongThanhBailey", span_w=1.36, bays=10, width=0.30, deck_z=0.20, truss_h=0.24, location=(0, 0, 0.03), mats={**m, "steel": galv_steel}, parent=core)
    for sx in (-1, 1):
        create_crisp_box(f"Abut_{sx}", (0.14, 0.38, 0.20), (sx * 0.68, 0, 0.13), mat=m["ashlar"], parent=core)
        _add_lamp_post(f"DB1_Lamp_{sx}", (sx * 0.64, -0.17, 0.23), 0.10, m, core)

    export_hd_batch_glb(OUT_LANDMARKS / "dien_bien_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 5. ĐIỆN BIÊN L2 — HẦM CHỈ HUY ĐỜ CÁT (dien_bien_l2.glb)
# ---------------------------------------------------------------------------
def build_dien_bien_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_DIEN_BIEN_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("BasinLawn", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("TrenchEarth", (1.28, 1.00, 0.04), (0, 0, 0.055), mat=m["sandbag_earth"], parent=env)
    # Giao thông hào & rào cọc gỗ chữ X phòng thủ quanh hầm + dây kẽm gai + ụ bao cát góc
    for sx in (-1, 1):
        create_crisp_box(f"Parapet_{sx}", (0.09, 0.90, 0.085), (sx * 0.56, 0.02, 0.105), mat=m["sandbag_earth"], parent=env)
        for py in (-0.30, -0.10, 0.10, 0.30):
            create_crisp_box(f"PostA_{sx}_{py:.2f}", (0.012, 0.012, 0.10), (sx * 0.66, py, 0.09), rotation=(0.55, 0, 0), mat=m["wood_dark"], parent=env)
            create_crisp_box(f"PostB_{sx}_{py:.2f}", (0.012, 0.012, 0.10), (sx * 0.66, py, 0.09), rotation=(-0.55, 0, 0), mat=m["wood_dark"], parent=env)
        for wz in (0.075, 0.11):
            create_crisp_box(f"WireRail_{sx}_{wz:.3f}", (0.006, 0.68, 0.006), (sx * 0.66, 0.0, wz), mat=m["steel"], parent=env)
        for ty_b, sd_b in ((0.44, 51), (-0.44, 61), (0.0, 71)):
            create_b2_tree(f"Bush_{sx}_{ty_b:.2f}", 0.14, 0.078, (sx * 0.68, ty_b, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=sd_b + sx * 7)

    # Mái vòm thép lượn sóng Quonset lộ rõ sườn thép gân nổi + bao cát xếp bên hông -> CORE_MAIN
    quonset_metal = make_pbr_mat("MAT_DC_QUONSET", (0.50, 0.44, 0.39, 1.0), roughness=0.52, metallic=0.60)
    create_crisp_box("BunkerPad", (1.02, 0.84, 0.055), (0, 0.02, 0.085), mat=m["stone_dark"], parent=core)
    create_cylinder("QuonsetVault", 0.26, 0.26, 0.68, 22, (0, 0.02, 0.14), rotation=(math.radians(90), 0, 0), mat=quonset_metal, parent=core, bevel=0.0)
    for k in range(18):
        ry = -0.31 + k * (0.62 / 17.0)
        create_cylinder(f"QuonsetRib_{k}", 0.272, 0.272, 0.018, 22, (0, 0.02 + ry, 0.14), rotation=(math.radians(90), 0, 0), mat=m["steel"], parent=core, bevel=0.0)
    # Bao cát xếp thấp dọc hai sườn để giữ lộ vòm thép bán trụ đặc trưng
    for sx in (-1, 1):
        for tier in range(3):
            off_y = 0.04 if tier % 2 else 0.0
            for bi in range(6):
                by = -0.26 + bi * 0.108 + off_y * 0.4
                create_crisp_box(f"Sandbag_{sx}_{tier}_{bi}", (0.115 - tier * 0.012, 0.095, 0.052), (sx * (0.335 - tier * 0.025), by, 0.14 + tier * 0.052), mat=m["sandbag_earth"], parent=core)
    # 2 cửa hầm sâu trước & sau
    for sy in (-1, 1):
        create_crisp_box(f"Portal_{sy}", (0.24, 0.06, 0.20), (0, 0.02 + sy * 0.34, 0.21), mat=m["stone"], parent=core)
        create_crisp_box(f"DoorDark_{sy}", (0.15, 0.04, 0.16), (0, 0.02 + sy * 0.365, 0.19), mat=m["dark_void"], parent=core)

    create_cylinder("VictoryPole", 0.012, 0.008, 0.50, 8, (0, -0.06, 0.64), mat=m["steel"], parent=core, bevel=0.0)
    create_waving_flag("VictoryFlag", 0.36, 0.23, location=(0.01, -0.06, 0.77), mat=m["flag_vn"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "dien_bien_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 6. ĐIỆN BIÊN L3 — TƯỢNG ĐÀI CHIẾN THẮNG ĐỒI D1 (dien_bien_l3.glb)
# ---------------------------------------------------------------------------
def build_dien_bien_l3():
    """Cảnh tượng đài dựng theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-tuong-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_dien_bien_l3()


# ---------------------------------------------------------------------------
# 7. LAI CHÂU L1 — ĐỀN VUA LÊ THÁI TỔ · NẬM NHÙN (lai_chau_l1.glb)
# ---------------------------------------------------------------------------
def build_lai_chau_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_LAI_CHAU_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_sculpted_wave_sea("FrontDaStream", 1.56, 0.34, thickness=0.048, seg_x=22, seg_y=10, amp=0.006, location=(0, -0.45, 0.0), mat=m["water_jade"], parent=env)

    def _nam_nhun(u, v):
        return max(0.18, 0.45 + 0.55 * max(0.0, v + 0.35))

    create_sculpted_hillside("NamNhunTerrace", 1.56, 1.04, 0.18, _nam_nhun, seg_x=20, seg_y=14, noise_amp=0.014, seed=133, location=(0, 0.10, 0.0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.60, 0.44), (0.60, 0.44), (-0.58, -0.14), (0.58, -0.14)]):
        create_pine_tree_hd(f"LC1_Pine_{idx}", 0.21, 0.085, (tx, ty, 0.12), m["wood_dark"], m["leaf"], parent=env, seed=29 + idx * 9)

    create_crisp_box("LC1_Plaza", (0.94, 0.86, 0.06), (0, 0.08, 0.13), mat=m["ashlar"], parent=core)
    create_stepped_stairs("TempleSteps", 0.30, 0.24, 0.12, steps=5, location=(0, -0.34, 0.04), mat_step=m["stone"], with_walls=True, parent=core)
    create_two_sided_vn_gate_hd("LeThaiToGate", 0.62, 0.13, 0.24, arch_count=3, location=(0, -0.18, 0.16), mat_wall=m["ochre_french"], mat_recess=m["dark_void"], mat_trim=m["concrete_white"], mat_door=m["wood_red"], parent=core)
    _add_plaque("LeLoiPlaque", 0.25, 0.064, (0, -0.258, 0.36), m["wood_dark"], m["plq_le_loi"], core)
    create_ribbed_vn_roof("LeGateRoof", width=0.70, depth=0.22, height=0.11, location=(0, -0.18, 0.40), curve_dip=0.23, corner_upturn=0.046, ridge_ratio=0.44, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    # Nhà Bia Bảo Vật Quốc Gia Lê Lợi
    create_crisp_box("StelePavBase", (0.22, 0.22, 0.04), (-0.25, 0.04, 0.18), mat=m["stone"], parent=core)
    for sx in (-0.08, 0.08):
        for sy in (-0.08, 0.08):
            create_cylinder(f"StCol_{sx:.2f}_{sy:.2f}", 0.010, 0.009, 0.15, 7, (-0.25 + sx, 0.04 + sy, 0.275), mat=m["wood_red"], parent=core, bevel=0.0)
    create_crisp_box("LeLoiSteleSlab", (0.095, 0.032, 0.13), (-0.25, 0.04, 0.265), mat=m["stone_dark"], parent=core)
    create_ribbed_vn_roof("StelePavRoof", width=0.28, depth=0.28, height=0.085, location=(-0.25, 0.04, 0.35), curve_dip=0.24, corner_upturn=0.036, ridge_ratio=0.20, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=False, parent=core)
    create_bronze_incense_burner("LC1_Inc", scale=0.72, location=(0.14, 0.04, 0.16), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)

    # Chính Điện Đền Vua Lê Thái Tổ
    create_crisp_box("SanctuaryHall", (0.68, 0.28, 0.22), (0.04, 0.30, 0.27), mat=m["ochre_french"], parent=core)
    for cx in (-0.22, -0.09, 0.04, 0.17, 0.30):
        create_cylinder(f"SancCol_{cx:.2f}", 0.014, 0.013, 0.21, 8, (cx, 0.155, 0.265), mat=m["wood_red"], parent=core, bevel=0.0)
    create_ribbed_vn_roof("SanctuaryRoof", width=0.80, depth=0.40, height=0.165, location=(0.04, 0.30, 0.38), curve_dip=0.24, corner_upturn=0.056, ridge_ratio=0.48, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "lai_chau_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 8. LAI CHÂU L2 — CẦU KÍNH RỒNG MÂY · ĐÈO Ô QUY HỒ (lai_chau_l2.glb)
# ---------------------------------------------------------------------------
def build_lai_chau_l2():
    """Cảnh dựng lại theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-9-khoi-nui-da-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_lai_chau_l2()


# ---------------------------------------------------------------------------
# 9. LAI CHÂU L3 — TƯỢNG ĐÀI BÁC HỒ VỚI ĐỒNG BÀO LAI CHÂU (lai_chau_l3.glb)
# ---------------------------------------------------------------------------
def build_lai_chau_l3():
    """Cảnh tượng đài dựng theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-tuong-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_lai_chau_l3()


# ---------------------------------------------------------------------------
# 10. LÀO CAI L1 — NHÀ THỜ ĐÁ SA PA (lao_cai_l1.glb)
# ---------------------------------------------------------------------------
def build_lao_cai_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_LAO_CAI_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("SapaSquare", (1.54, 1.24, 0.04), (0, 0, 0.02), mat=m["stone"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"Lawn_{sx}", (0.34, 0.88, 0.032), (sx * 0.55, 0.02, 0.05), mat=m["grass"], parent=env)
        _add_lamp_post(f"SP_Lamp_{sx}", (sx * 0.30, -0.46, 0.04), 0.15, m, env)
    for idx, (tx, ty) in enumerate([(-0.58, 0.38), (0.58, 0.38), (-0.58, 0.0), (0.58, 0.0), (-0.58, -0.34), (0.58, -0.34)]):
        create_pine_tree_hd(f"SP_Pine_{idx}", 0.25, 0.088, (tx, ty, 0.05), m["wood_dark"], m["leaf"], parent=env, seed=19 + idx * 7)

    # Nhà Thờ Đá Sa Pa Gothic bằng đá chẻ xám & ngói đá phiến xám sẫm (bám sát ảnh Wikimedia!)
    create_crisp_box("ChurchPlinth", (0.68, 0.96, 0.065), (0, 0.04, 0.072), mat=m["stone_dark"], parent=core)
    create_stepped_stairs("ChurchSteps", 0.26, 0.14, 0.065, steps=4, location=(0, -0.48, 0.04), mat_step=m["stone"], with_walls=True, parent=core)

    create_crisp_box("NaveBody", (0.46, 0.64, 0.34), (0, 0.14, 0.275), mat=m["sapa_stone"], parent=core)
    create_straight_hip_roof("NaveRoof", 0.52, 0.68, 0.24, location=(0, 0.14, 0.445), ridge_ratio=0.72, mat_roof=m["slate_mansard"], mat_trim=m["stone"], parent=core)
    # Cánh ngang chữ thập (transept)
    create_crisp_box("Transept", (0.62, 0.22, 0.30), (0, 0.20, 0.255), mat=m["sapa_stone"], parent=core)
    create_straight_hip_roof("TranseptRoof", 0.66, 0.26, 0.16, location=(0, 0.20, 0.405), ridge_ratio=0.66, mat_roof=m["slate_mansard"], mat_trim=m["stone"], parent=core)
    for sx in (-1, 1):
        create_crisp_arched_wall(f"NaveWin_{sx}", width=0.58, thickness=0.04, height=0.26, arch_count=4, arch_height_ratio=0.68, arch_width_ratio=0.40, arch_shape="pointed", location=(sx * 0.23, 0.14, 0.14), rotation=(0, 0, sx * math.pi * 0.5), mat_wall=m["sapa_stone"], mat_recess=m["dark_void"], parent=core)
        for by in (-0.12, 0.04, 0.34):
            create_crisp_box(f"Buttress_{sx}_{by:.2f}", (0.055, 0.055, 0.28), (sx * 0.25, by, 0.24), mat=m["stone_dark"], parent=core)

    # Tháp chuông 3 tầng đá chẻ + cửa vòm nhọn Gothic + hoa hồng đá + cửa lancet + mái nhọn & Thánh giá
    create_crisp_box("BellTowerBase", (0.30, 0.28, 0.52), (0, -0.26, 0.36), mat=m["sapa_stone"], parent=core)
    create_crisp_arched_wall("PortalGothic", width=0.26, thickness=0.04, height=0.22, arch_count=1, arch_height_ratio=0.80, arch_width_ratio=0.48, arch_shape="pointed", location=(0, -0.40, 0.105), mat_wall=m["sapa_stone"], mat_recess=m["dark_void"], parent=core)
    create_cylinder("RoseWindowFrame", 0.068, 0.068, 0.022, 16, (0, -0.402, 0.44), rotation=(math.pi * 0.5, 0, 0), mat=m["stone"], parent=core, bevel=0.0)
    create_cylinder("RoseWindowDark", 0.050, 0.050, 0.026, 16, (0, -0.404, 0.44), rotation=(math.pi * 0.5, 0, 0), mat=m["dark_void"], parent=core, bevel=0.0)
    for ri in range(6):
        ra = ri * math.pi / 3.0
        create_crisp_box(f"RoseSpoke_{ri}", (0.098, 0.024, 0.008), (0, -0.406, 0.44), rotation=(0, ra, 0), mat=m["stone"], parent=core)
    for sx in (-1, 1):
        create_turned_balustrade(f"SP_SideRail_{sx}", 0.54, 0.065, 5, location=(sx * 0.36, -0.24, 0.04), rotation=(0, 0, math.pi * 0.5), mat_rail=m["stone"], mat_baluster=m["stone_dark"], parent=env)
        create_b2_tree(f"SP_BackTree_{sx}", 0.20, 0.095, (sx * 0.42, 0.50, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=83 + sx * 7)
    create_crisp_box("BellCornice1", (0.33, 0.31, 0.026), (0, -0.26, 0.62), mat=m["stone"], parent=core)
    create_crisp_box("BellTowerUpper", (0.26, 0.26, 0.24), (0, -0.26, 0.74), mat=m["sapa_stone"], parent=core)
    for rot_a, lx, ly in [(0, 0, -0.13), (math.pi, 0, 0.13), (-math.pi * 0.5, -0.13, 0), (math.pi * 0.5, 0.13, 0)]:
        create_crisp_arched_wall(f"Lancet_{rot_a:.2f}", width=0.20, thickness=0.03, height=0.20, arch_count=1, arch_height_ratio=0.82, arch_width_ratio=0.38, arch_shape="pointed", location=(lx, -0.26 + ly, 0.64), rotation=(0, 0, rot_a), mat_wall=m["sapa_stone"], mat_recess=m["dark_void"], parent=core)
    create_straight_hip_roof("BellSpire", 0.28, 0.28, 0.30, location=(0, -0.26, 0.86), ridge_ratio=0.04, mat_roof=m["slate_mansard"], mat_trim=m["stone"], parent=core)
    create_crisp_box("CrossV", (0.020, 0.020, 0.12), (0, -0.26, 1.21), mat=m["gold"], parent=core)
    create_crisp_box("CrossH", (0.078, 0.020, 0.018), (0, -0.26, 1.23), mat=m["gold"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "lao_cai_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 11. LÀO CAI L2 — GA CÁP TREO FANSIPAN · GA HOÀNG LIÊN (lao_cai_l2.glb)
# ---------------------------------------------------------------------------
def build_lao_cai_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_LAO_CAI_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    def _muong_hoa(u, v):
        return max(0.08, 0.24 + 0.56 * max(0.0, u + 0.25) * (0.72 + 0.28 * max(0.0, v + 0.3)))

    create_sculpted_hillside("MuongHoaSlope", 1.56, 1.24, 0.42, _muong_hoa, seg_x=18, seg_y=16, seed=141, location=(0, 0, 0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    for idx, (tx, ty, tz, pink) in enumerate([
        (-0.62, 0.38, 0.08, False), (-0.60, -0.34, 0.06, True), (0.60, -0.34, 0.20, False), (0.20, 0.42, 0.24, True),
        (-0.24, 0.44, 0.16, False), (0.34, -0.40, 0.16, True),
    ]):
        create_b2_tree(f"HL_Tree_{idx}", 0.20, 0.095, (tx, ty, tz), m["wood_dark"], m["blossom_pink"] if pink else m["leaf_moss"], parent=env, seed=51 + idx * 7)

    # Ga Hoàng Liên kiến trúc Pháp-Đông Dương tường vàng dài 7 vòm + 2 cấp mái đá phiến -> CORE_MAIN
    yellow_st = make_pbr_mat("MAT_HL_YELLOW", (0.88, 0.74, 0.36, 1.0), roughness=0.72)
    create_crisp_box("StPlinth", (0.84, 0.58, 0.08), (-0.24, -0.08, 0.08), mat=m["sapa_stone"], parent=core)
    create_stepped_stairs("StSteps", 0.30, 0.12, 0.06, steps=3, location=(-0.24, -0.41, 0.06), mat_step=m["stone"], with_walls=True, parent=core)
    create_crisp_box("StBody", (0.76, 0.46, 0.28), (-0.24, -0.08, 0.26), mat=yellow_st, parent=core)
    create_crisp_arched_wall("StArches", width=0.74, thickness=0.05, height=0.22, arch_count=7, arch_height_ratio=0.72, arch_width_ratio=0.54, location=(-0.24, -0.31, 0.12), mat_wall=yellow_st, mat_recess=m["dark_void"], parent=core)
    create_straight_hip_roof("StRoof", 0.82, 0.52, 0.15, location=(-0.24, -0.08, 0.40), ridge_ratio=0.66, mat_roof=m["slate_mansard"], mat_trim=m["concrete_white"], parent=core)
    for dx in (-0.44, -0.24, -0.04):
        create_crisp_box(f"StDormer_{dx:.2f}", (0.048, 0.048, 0.056), (dx, -0.27, 0.45), mat=m["concrete_white"], parent=core)
    create_crisp_box("StUpperTier", (0.48, 0.28, 0.12), (-0.24, -0.04, 0.48), mat=yellow_st, parent=core)
    create_straight_hip_roof("StUpperRoof", 0.54, 0.34, 0.10, location=(-0.24, -0.04, 0.54), ridge_ratio=0.60, mat_roof=m["slate_mansard"], mat_trim=m["concrete_white"], parent=core)

    # Tháp trụ giàn thép lưới có thanh giằng chữ X + 3 dây cáp + 2 cabin kính toàn cảnh
    create_crisp_box("PylonBase", (0.18, 0.18, 0.14), (0.46, 0.24, 0.26), mat=m["stone_dark"], parent=core)
    for lx in (-0.04, 0.04):
        for ly in (-0.04, 0.04):
            create_crisp_box(f"PylLeg_{lx:.2f}_{ly:.2f}", (0.016, 0.016, 0.66), (0.46 + lx, 0.24 + ly, 0.66), mat=m["steel"], parent=core)
    for bi in range(4):
        bz = 0.42 + bi * 0.15
        create_crisp_box(f"PylCross_{bi}", (0.10, 0.10, 0.014), (0.46, 0.24, bz), mat=m["steel"], parent=core)
        for sd in (-1, 1):
            create_crisp_box(f"PylX_{bi}_{sd}", (0.115, 0.010, 0.010), (0.46, 0.24 + sd * 0.042, bz - 0.075), rotation=(0, 0.85, 0), mat=m["steel"], parent=core)
            create_crisp_box(f"PylXB_{bi}_{sd}", (0.115, 0.010, 0.010), (0.46, 0.24 + sd * 0.042, bz - 0.075), rotation=(0, -0.85, 0), mat=m["steel"], parent=core)
    create_crisp_box("PylonCrossArm", (0.05, 0.28, 0.042), (0.46, 0.24, 0.98), rotation=(0, 0, math.radians(-24)), mat=m["steel"], parent=core)
    create_pine_tree_hd("HL_PineA", 0.20, 0.08, (0.08, 0.42, 0.18), m["wood_dark"], m["leaf"], parent=env, seed=67)
    create_pine_tree_hd("HL_PineB", 0.22, 0.085, (0.62, 0.08, 0.24), m["wood_dark"], m["leaf"], parent=env, seed=71)
    create_pine_tree_hd("HL_PineC", 0.21, 0.08, (-0.66, 0.06, 0.08), m["wood_dark"], m["leaf"], parent=env, seed=79)
    create_turned_balustrade("StRailL", 0.22, 0.06, 4, location=(-0.50, -0.36, 0.08), mat_rail=m["stone"], mat_baluster=m["concrete_white"], parent=core)
    create_turned_balustrade("StRailR", 0.22, 0.06, 4, location=(0.02, -0.36, 0.08), mat_rail=m["stone"], mat_baluster=m["concrete_white"], parent=core)

    for dy_off in (-0.09, 0.0, 0.09):
        dx = 0.46 - 0.04
        dy = 0.24 - (-0.04)
        dz = 0.98 - 0.42
        horiz = math.hypot(dx, dy)
        ln = math.hypot(horiz, dz)
        yaw = math.atan2(dy, dx)
        pitch = -math.atan2(dz, horiz)
        create_crisp_box(f"Cable_{dy_off:.2f}", (ln, 0.007, 0.007), (0.25, 0.10 + dy_off, 0.70), rotation=(0, pitch, yaw), mat=m["stone_dark"], parent=core)

    for idx, (cx, cy, cz) in enumerate([(0.12, 0.04 - 0.08, 0.56), (0.32, 0.16 + 0.08, 0.80)]):
        create_crisp_box(f"Hanger_{idx}", (0.014, 0.014, 0.07), (cx, cy, cz - 0.035), mat=m["steel"], parent=core)
        create_crisp_box(f"GondCap_{idx}", (0.135, 0.100, 0.032), (cx, cy, cz - 0.072), mat=m["wood_red"], parent=core)
        create_crisp_box(f"GondGlass_{idx}", (0.132, 0.095, 0.072), (cx, cy, cz - 0.124), mat=m["terminal_glass"], parent=core)
        create_crisp_box(f"GondBase_{idx}", (0.128, 0.090, 0.024), (cx, cy, cz - 0.170), mat=m["stone_dark"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "lao_cai_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 12. LÀO CAI L3 — CHÓP ĐỈNH FANSIPAN 3.143M & ĐẠI TƯỢNG PHẬT (lao_cai_l3.glb)
# ---------------------------------------------------------------------------
def build_lao_cai_l3():
    """Cảnh dựng lại theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-9-khoi-nui-da-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_lao_cai_l3()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build Batch 3A High-Detail (12 Northwest Landmarks)")
    parser.add_argument("--only", default="", help="Comma-separated IDs")
    args = parser.parse_args(argv)
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    builders = [
        ("son_la_l1", build_son_la_l1),
        ("son_la_l2", lambda: _delegate_scene("build_arch_scenes_m1_d3", "ARCH_M1_D3_SCENES", "son_la_l2")),
        ("son_la_l3", build_son_la_l3),
        ("dien_bien_l1", build_dien_bien_l1),
        ("dien_bien_l2", build_dien_bien_l2),
        ("dien_bien_l3", build_dien_bien_l3),
        ("lai_chau_l1", lambda: _delegate_scene("build_arch_scenes_m1_d4", "ARCH_M1_D4_SCENES", "lai_chau_l1")),
        ("lai_chau_l2", build_lai_chau_l2),
        ("lai_chau_l3", build_lai_chau_l3),
        ("lao_cai_l1", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "lao_cai_l1")),
        ("lao_cai_l2", build_lao_cai_l2),
        ("lao_cai_l3", build_lao_cai_l3),
    ]
    ran = []
    for bid, fn in builders:
        if only and bid not in only:
            continue
        fn()
        ran.append(bid)
    print(f"[build_batch3a_hd] Hoàn tất xuất {len(ran)} công trình: {', '.join(ran)}")


if __name__ == "__main__":
    main()
