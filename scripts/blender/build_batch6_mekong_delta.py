"""
Nâng cấp High-Detail 15 công trình Đợt 6 — Đồng Bằng Sông Cửu Long (95 -> 110 / 110 — HOÀN TẤT 100%!):
  1. ca_mau_l1     — Nhà Công tử Bạc Liêu (biệt thự Pháp 2 tầng · loggia khoét sâu · cửa chớp 360° · cọ nhiệt đới)
  2. ca_mau_l2     — Cánh đồng Điện gió Bạc Liêu (4 tua-bin gió biển 3 cánh thuôn gọn không chạm nhau · cầu dẫn bê tông)
  3. ca_mau_l3     — Chùa Xiêm Cán (chính điện Khmer · mái vàng cam đỏ · cổng tam quan Naga · cửa gỗ vòm)
  4. an_giang_l1   — Cổng Tam Quan Rạch Giá (3 vòm vàng kem bắc qua đại lộ · mái ngói cong · biển đỏ vàng)
  5. an_giang_l2   — Miếu Bà Chúa Xứ Núi Sam (3 tầng mái ngói xanh ngọc · tựa vách núi Sam · đỉnh đồng)
  6. an_giang_l3   — Cầu Hôn & Tháp Đồng Hồ Phú Quốc (2 nhánh cầu cong liền mạch chừa khe hở lãng mạn · tháp đồng hồ)
  7. can_tho_l1    — Nhà cổ Bình Thủy (biệt thự Pháp-Việt 1870 · 5 vòm khoét sâu · cầu thang đôi · cửa chớp 360°)
  8. can_tho_l2    — Chùa Dơi (Chùa Mã Tộc · mái vàng cam · 2 bảo tháp · rừng cổ thụ dày bao quanh)
  9. can_tho_l3    — Chợ Nổi Cái Răng & Cầu Đi Bộ Ninh Kiều (3 ghe cây bẹo · cầu cong chữ S liền mạch 2 bến + 2 đài sen)
 10. vinh_long_l1  — Lò Gạch Cổ Mang Thít (4 lò gạch nón cụt đai thép · lán xưởng · kênh gạch · thuyền hàng)
 11. vinh_long_l2  — Chùa Âng Trà Vinh (chính điện Khmer cổ · hào sen · cầu Naga · 2 bảo tháp Angkor)
 12. vinh_long_l3  — Cầu Mỹ Thuận (cầu dây văng 2 trụ tháp chữ H · dây cáp quạt nối khít đỉnh tháp xuống mặt cầu)
 13. dong_thap_l1  — Chùa Vĩnh Tràng (mặt tiền Á-Âu 2 tầng 7 vòm · 2 đầu hồi phào nổi · cầu thang đôi · 3 lầu mái Á)
 14. dong_thap_l2  — Nhà cổ Huỳnh Thủy Lê (nhà phố Hoa-Pháp · 3 vòm khoét sâu ven sông Sa Đéc · chậu hoa kiểng)
 15. dong_thap_l3  — Lăng Cụ Phó bảng Nguyễn Sinh Sắc (vòm cánh sen trắng uốn khum ôm lăng mộ · phù điêu gắn khít bệ)

Chạy bằng Blender 5.1.2 (MSI):
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" --python-exit-code 1 -b -P scripts/blender/build_batch6_mekong_delta.py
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

import bmesh
import bpy
from mathutils import Vector

from kitbash_vn_arch import (
    create_crisp_arched_wall,
    create_crisp_box,
    create_curved_lotus_petal,
    create_stepped_stairs,
    create_straight_hip_roof,
    create_uv_box,
)
from kitbash_vn_hd_extra import (
    batch2_hd_mats,
    create_b2_tree,
    create_bronze_incense_burner,
    create_sculpted_karst_islet,
    create_two_sided_vn_gate_hd,
    export_hd_batch_glb,
)
from kitbash_vn_highdetail import (
    OUT_LANDMARKS,
    SKETCHFAB_DIR,
    clone_prop_instance,
    create_ribbed_vn_roof,
    create_sculpted_wave_sea,
    create_turned_balustrade,
    import_sketchfab_prop,
)
from lib_diorama import clear_scene, create_cylinder, create_empty, link_to_parent, make_pbr_mat


def _delegate_scene(mod_name: str, dict_name: str, lid: str):
    import importlib
    return getattr(importlib.import_module(mod_name), dict_name)[lid]()

SF_TROPICAL = SKETCHFAB_DIR / "prop_tropical_plants" / "2f093afb792742438f0f7ba7eaab90f0.glb"
SF_ROWBOAT = SKETCHFAB_DIR / "prop_rowboat" / "a336c8f713204c6581c2c0b624644b08.glb"


def _add_plaque(name: str, w: float, h: float, loc, mat_back, mat_face, parent):
    create_crisp_box(f"{name}_Back", (w + 0.022, 0.020, h + 0.014), (loc[0], loc[1] + 0.011, loc[2]), mat=mat_back, parent=parent)
    create_uv_box(name, (w, 0.012, h), loc, mat=mat_face, parent=parent)


def _add_strut(name: str, p0: Vector, p1: Vector, sy: float, sz: float, mat, parent):
    """Tạo thanh dầm/dây cáp nối chính xác tuyệt đối từ p0 tới p1 bằng quaternion tracking."""
    diff = p1 - p0
    ln = diff.length
    if ln < 1e-4:
        return
    mid = (p0 + p1) * 0.5
    rot = diff.to_track_quat("X", "Z").to_euler()
    create_crisp_box(name, (ln, sy, sz), (mid.x, mid.y, mid.z), rotation=(rot.x, rot.y, rot.z), mat=mat, parent=parent)


def _add_onion_dome(name: str, rad: float, height: float, loc, mat_dome, mat_gold, parent):
    """Tạo mái vòm củ hành / hoa sen uốn lượn mượt bằng lathe bmesh (thay cho hình nón cụt)."""
    profile = [
        (0.00, rad * 0.72),
        (0.14, rad * 0.96),
        (0.32, rad * 1.02),
        (0.50, rad * 0.86),
        (0.66, rad * 0.56),
        (0.80, rad * 0.28),
        (0.92, rad * 0.11),
        (1.00, rad * 0.03),
    ]
    segs = 14
    bm = bmesh.new()
    rings = []
    for t, r in profile:
        z = t * height
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for ir in range(len(rings) - 1):
        r0, r1 = rings[ir], rings[ir + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    if mat_dome:
        obj.data.materials.append(mat_dome)
    link_to_parent(obj, parent)
    for p in obj.data.polygons:
        p.use_smooth = True
    # Đỉnh sen mạ vàng trên chóp vòm
    create_cylinder(f"{name}_Finial", rad * 0.12, rad * 0.02, height * 0.26, 8, (loc[0], loc[1], loc[2] + height + height * 0.11), mat=mat_gold, parent=parent, bevel=0.0)


def _add_window_row(name: str, xs, y: float, z: float, w: float, h: float, axis: str, mat_frame, mat_inner, parent):
    """Gắn dãy cửa chớp / cửa sổ cổ điển lên mặt tường hông hoặc mặt sau (tránh tường trơn 360°)."""
    for idx, pos in enumerate(xs):
        if axis == "y":
            create_crisp_box(f"{name}_Fr_{idx}", (w + 0.018, 0.016, h + 0.018), (pos, y, z), mat=mat_frame, parent=parent)
            create_crisp_box(f"{name}_In_{idx}", (w, 0.020, h), (pos, y + (-0.004 if y < 0 else 0.004), z), mat=mat_inner, parent=parent)
        else:
            create_crisp_box(f"{name}_Fr_{idx}", (0.016, w + 0.018, h + 0.018), (y, pos, z), mat=mat_frame, parent=parent)
            create_crisp_box(f"{name}_In_{idx}", (0.020, w, h), (y + (-0.004 if y < 0 else 0.004), pos, z), mat=mat_inner, parent=parent)


def _add_tapered_blade(name: str, length: float, root_w: float, tip_w: float, thick: float, loc, rot_y: float, mat, parent):
    """Tạo 1 cánh tua-bin điện gió thuôn nhọn khí động học."""
    bm = bmesh.new()
    pts = [
        (0.0, -thick * 0.5, -root_w * 0.5),
        (0.0, -thick * 0.5, root_w * 0.5),
        (length, -thick * 0.35, tip_w * 0.5),
        (length, -thick * 0.35, -tip_w * 0.5),
        (0.0, thick * 0.5, -root_w * 0.5),
        (0.0, thick * 0.5, root_w * 0.5),
        (length, thick * 0.35, tip_w * 0.5),
        (length, thick * 0.35, -tip_w * 0.5),
    ]
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
    bm.faces.new((vs[7], vs[6], vs[5], vs[4]))
    bm.faces.new((vs[0], vs[4], vs[5], vs[1]))
    bm.faces.new((vs[3], vs[2], vs[6], vs[7]))
    bm.faces.new((vs[1], vs[5], vs[6], vs[2]))
    bm.faces.new((vs[0], vs[3], vs[7], vs[4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = (0.0, rot_y, 0.0)
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)


def _add_khmer_stupa(name: str, loc, scale: float, mat_body, mat_trim, mat_gold, parent):
    """Bảo tháp Khmer (Chedei) nhiều bậc vuông thuôn nhọn đặc trưng chùa Nam Bộ."""
    x, y, z0 = loc
    s = scale
    create_crisp_box(f"{name}_B0", (0.14 * s, 0.14 * s, 0.06 * s), (x, y, z0 + 0.03 * s), mat=mat_body, parent=parent)
    create_crisp_box(f"{name}_B1", (0.105 * s, 0.105 * s, 0.08 * s), (x, y, z0 + 0.10 * s), mat=mat_trim, parent=parent)
    create_cylinder(f"{name}_Bell", 0.048 * s, 0.022 * s, 0.11 * s, 8, (x, y, z0 + 0.195 * s), mat=mat_body, parent=parent, bevel=0.0)
    create_cylinder(f"{name}_Ring", 0.028 * s, 0.012 * s, 0.045 * s, 8, (x, y, z0 + 0.27 * s), mat=mat_gold, parent=parent, bevel=0.0)
    create_cylinder(f"{name}_Spire", 0.014 * s, 0.003 * s, 0.12 * s, 8, (x, y, z0 + 0.35 * s), mat=mat_gold, parent=parent, bevel=0.0)


def _add_khmer_wat(name: str, loc, scale: float, m: dict, parent, variant: str = "xiem_can"):
    """Chính điện Khmer nhiều tầng mái · phân biệt rõ 3 chùa Xiêm Cán / Chùa Dơi / Chùa Âng."""
    x, y, z0 = loc
    s = scale
    if variant == "xiem_can":
        mat_wall, mat_roof, mat_trim, mat_col = m["cream"], m["khmer_gold_roof"], m["gold"], m["wood_red"]
        mat_base = m["ashlar"]
    elif variant == "chua_doi":
        mat_wall, mat_roof, mat_trim, mat_col = m["ochre_french"], m["imperial_yellow_tile"], m["gold"], m["wood_red"]
        mat_base = m["stone"]
    else:  # chua_ang
        mat_wall, mat_roof, mat_trim, mat_col = m["cream"], m["roof_aged"], m["gold"], m["terracotta_carved"]
        mat_base = m["ho_granite"]

    create_crisp_box(f"{name}_Base", (0.76 * s, 0.92 * s, 0.10 * s), (x, y, z0 + 0.05 * s), mat=mat_base, parent=parent)
    create_crisp_box(f"{name}_BaseTrim", (0.78 * s, 0.94 * s, 0.016 * s), (x, y, z0 + 0.10 * s), mat=mat_trim, parent=parent)
    create_stepped_stairs(f"{name}_Steps", 0.24 * s, 0.18 * s, 0.10 * s, steps=4, location=(x, y - 0.52 * s, z0), mat_step=mat_base, mat_wall=mat_wall, mat_finial=m["gold"], parent=parent)
    create_crisp_box(f"{name}_Body", (0.54 * s, 0.72 * s, 0.28 * s), (x, y + 0.02 * s, z0 + 0.24 * s), mat=mat_wall, parent=parent)

    # Cửa chính gỗ sơn son viền vàng mặt trước + cửa hậu + cửa sổ hai hông có khung vàng
    create_crisp_box(f"{name}_DoorFr", (0.17 * s, 0.026 * s, 0.21 * s), (x, y - 0.348 * s, z0 + 0.205 * s), mat=mat_trim, parent=parent)
    create_crisp_box(f"{name}_Door", (0.13 * s, 0.030 * s, 0.185 * s), (x, y - 0.352 * s, z0 + 0.195 * s), mat=m["wood_red"], parent=parent)
    create_crisp_box(f"{name}_BackDoorFr", (0.14 * s, 0.024 * s, 0.18 * s), (x, y + 0.388 * s, z0 + 0.19 * s), mat=mat_trim, parent=parent)
    create_crisp_box(f"{name}_BackDoor", (0.10 * s, 0.028 * s, 0.155 * s), (x, y + 0.392 * s, z0 + 0.182 * s), mat=m["dark_void"], parent=parent)
    for sx in (-1, 1):
        for wy in (-0.18, 0.02, 0.22):
            create_crisp_box(f"{name}_WinFr_{sx}_{wy:.2f}", (0.020 * s, 0.095 * s, 0.14 * s), (x + sx * 0.275 * s, y + wy * s, z0 + 0.245 * s), mat=mat_trim, parent=parent)
            create_crisp_box(f"{name}_Win_{sx}_{wy:.2f}", (0.024 * s, 0.068 * s, 0.11 * s), (x + sx * 0.280 * s, y + wy * s, z0 + 0.245 * s), mat=m["dark_void"], parent=parent)
    # Cột hành lang xung quanh
    for sx in (-0.285, 0.285):
        for cy in (-0.28, -0.09, 0.09, 0.28):
            create_cylinder(f"{name}_Col_{sx:.2f}_{cy:.2f}", 0.016 * s, 0.014 * s, 0.28 * s, 7, (x + sx * s, y + (cy + 0.02) * s, z0 + 0.24 * s), mat=mat_col, parent=parent, bevel=0.0)
            create_cylinder(f"{name}_Cap_{sx:.2f}_{cy:.2f}", 0.022 * s, 0.015 * s, 0.024 * s, 7, (x + sx * s, y + (cy + 0.02) * s, z0 + 0.372 * s), mat=mat_trim, parent=parent, bevel=0.0)
    # 3 tầng mái chóp tam giác Khmer + 2 mái hiên trước giật cấp
    for ti, (tw, td, th, tz) in enumerate([(0.72, 0.90, 0.17, 0.38), (0.52, 0.70, 0.15, 0.50), (0.34, 0.50, 0.13, 0.60)]):
        create_straight_hip_roof(f"{name}_Roof_{ti}", tw * s, td * s, th * s, location=(x, y + 0.02 * s, z0 + tz * s), ridge_ratio=0.68, mat_roof=mat_roof, mat_trim=mat_trim, parent=parent)
    # Hiên tam giác trước/sau đặc trưng Khmer
    for sy_p, dy_p in [(-1, -0.36), (1, 0.40)]:
        create_straight_hip_roof(f"{name}_Portico_{sy_p}", 0.40 * s, 0.24 * s, 0.11 * s, location=(x, y + dy_p * s, z0 + 0.37 * s), ridge_ratio=0.22, mat_roof=mat_roof, mat_trim=mat_trim, parent=parent)
    create_cylinder(f"{name}_Spire", 0.036 * s, 0.005 * s, 0.24 * s, 8, (x, y + 0.02 * s, z0 + 0.81 * s), mat=m["gold"], parent=parent, bevel=0.0)
    for sy_f in (-0.43, 0.47):
        create_cylinder(f"{name}_Chofah_{sy_f:.2f}", 0.015 * s, 0.004 * s, 0.12 * s, 6, (x, y + sy_f * s, z0 + 0.55 * s), mat=m["gold"], parent=parent, bevel=0.0)


# ---------------------------------------------------------------------------
# 1. CÀ MAU L1 — NHÀ CÔNG TỬ BẠC LIÊU (ca_mau_l1.glb)
# ---------------------------------------------------------------------------
def build_ca_mau_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_CA_MAU_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("BL1_Base", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("BL1_Yard", (1.18, 0.98, 0.03), (0, 0.0, 0.048), mat=m["ashlar"], parent=env)
    palm_src = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.32, target_tris=460, location=(-0.58, -0.34, 0.04),
        parent=env, name_prefix="BL1_Palm", include_prefixes=("SM_MZRa_Palm_B081",), drop_prefixes=("Circle_BG",), tex_max_dim=160,
    )
    clone_prop_instance(palm_src, "BL1_Palm_R", location=(0.58, -0.34, 0.04), rotation=(0, 0, 1.6), scale=0.96, parent=env)
    for tx, ty in [(-0.62, 0.36), (0.62, 0.36)]:
        create_b2_tree(f"BL1_Tree_{tx:.2f}", 0.22, 0.10, (tx, ty, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=int((tx + 2) * 19))

    create_crisp_box("BL1_Plinth", (0.96, 0.64, 0.065), (0, 0.08, 0.072), mat=m["stone"], parent=core)
    create_stepped_stairs("BL1_Steps", 0.34, 0.14, 0.065, steps=3, location=(0, -0.29, 0.04), mat_step=m["stone"], with_walls=True, parent=core)
    # Đẩy BL1_Body lùi lại +0.025 (mặt trước tại y = -0.155) để hành lang vòm BL1_Loggia ở y = -0.18 khoét sâu thật!
    create_crisp_box("BL1_Body", (0.86, 0.49, 0.42), (0, 0.09, 0.315), mat=m["cream"], parent=core)
    create_crisp_box("BL1_CorniceMid", (0.90, 0.56, 0.022), (0, 0.06, 0.31), mat=m["concrete_white"], parent=core)
    create_crisp_box("BL1_CorniceTop", (0.91, 0.57, 0.024), (0, 0.06, 0.52), mat=m["concrete_white"], parent=core)
    create_crisp_arched_wall("BL1_Loggia1", width=0.86, thickness=0.05, height=0.20, arch_count=5, arch_height_ratio=0.78, arch_width_ratio=0.60, location=(0, -0.18, 0.105), mat_wall=m["concrete_white"], mat_recess=m["dark_void"], parent=core)
    create_crisp_arched_wall("BL1_Loggia2", width=0.86, thickness=0.05, height=0.20, arch_count=5, arch_height_ratio=0.78, arch_width_ratio=0.60, location=(0, -0.18, 0.315), mat_wall=m["concrete_white"], mat_recess=m["dark_void"], parent=core)
    create_turned_balustrade("BL1_BalcRail", 0.80, 0.056, 8, location=(0, -0.21, 0.315), mat_rail=m["concrete_white"], mat_baluster=m["concrete_white"], parent=core)
    # Cửa sổ chớp xanh Pháp ở mặt sau và hai hông (360° không trống!)
    for fz in (0.205, 0.415):
        _add_window_row(f"BL1_BackWin_{fz:.2f}", (-0.28, -0.10, 0.10, 0.28), 0.338, fz, 0.085, 0.12, "y", m["concrete_white"], m["roof_teal"], core)
        for sx in (-1, 1):
            _add_window_row(f"BL1_SideWin_{sx}_{fz:.2f}", (-0.02, 0.18), sx * 0.432, fz, 0.085, 0.12, "x", m["concrete_white"], m["roof_teal"], core)
    # Cột trụ góc trắng
    for sx in (-0.43, 0.43):
        create_crisp_box(f"BL1_Pil_{sx:.2f}", (0.036, 0.036, 0.42), (sx, 0.332, 0.315), mat=m["concrete_white"], parent=core)
    create_straight_hip_roof("BL1_Roof", 1.00, 0.66, 0.19, location=(0, 0.06, 0.53), ridge_ratio=0.54, mat_roof=m["terracotta_carved"], mat_trim=m["concrete_white"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "ca_mau_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 2. CÀ MAU L2 — CÁNH ĐỒNG ĐIỆN GIÓ BẠC LIÊU (ca_mau_l2.glb)
# ---------------------------------------------------------------------------
def build_ca_mau_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_CA_MAU_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_sculpted_wave_sea("BL2_Sea", 1.56, 1.24, thickness=0.056, seg_x=22, seg_y=18, amp=0.008, location=(0, 0, 0), mat=m["water_jade"], parent=env)
    create_crisp_box("BL2_Shore", (1.56, 0.24, 0.08), (0, 0.50, 0.04), mat=m["leaf_moss"], parent=env)
    for tx in (-0.56, -0.18, 0.18, 0.56):
        create_b2_tree(f"BL2_Mangrove_{tx:.2f}", 0.16, 0.088, (tx, 0.50, 0.08), m["wood_dark"], m["leaf_moss"], parent=env, seed=int((tx + 2) * 23))

    # Cầu dẫn bê tông + gờ an toàn + 4 tua-bin cách đều 0.40, cánh dài 0.175 -> đường kính 0.35 < 0.40 (TUYỆT ĐỐI KHÔNG CHẠM NHAU!)
    create_crisp_box("BL2_PierWalk", (1.38, 0.10, 0.028), (0, 0.0, 0.10), mat=m["concrete_white"], parent=core)
    for sy_r in (-0.046, 0.046):
        create_crisp_box(f"BL2_Curb_{sy_r:.3f}", (1.38, 0.010, 0.018), (0, sy_r, 0.122), mat=m["stone"], parent=core)
    create_crisp_box("BL2_ConnWalk", (0.10, 0.44, 0.028), (0.0, 0.24, 0.10), mat=m["concrete_white"], parent=core)
    for i, (tx, ty, phase) in enumerate([(-0.585, 0.0, 0.35), (-0.195, 0.0, 1.35), (0.195, 0.0, 2.25), (0.585, 0.0, 0.85)]):
        create_cylinder(f"WT_Base_{i}", 0.064, 0.052, 0.10, 10, (tx, ty, 0.06), mat=m["stone"], parent=core, bevel=0.0)
        create_cylinder(f"WT_Mast_{i}", 0.028, 0.014, 0.68, 10, (tx, ty, 0.44), mat=m["concrete_white"], parent=core, bevel=0.0)
        create_crisp_box(f"WT_Nacelle_{i}", (0.046, 0.115, 0.046), (tx, ty - 0.01, 0.785), mat=m["concrete_white"], parent=core)
        create_cylinder(f"WT_Hub_{i}", 0.026, 0.008, 0.046, 10, (tx, ty - 0.076, 0.785), rotation=(math.pi * 0.5, 0, 0), mat=m["concrete_white"], parent=core, bevel=0.0)
        for bi in range(3):
            ang = phase + bi * (2.0 * math.pi / 3.0)
            _add_tapered_blade(f"WT_Blade_{i}_{bi}", 0.172, 0.022, 0.006, 0.008, (tx, ty - 0.072, 0.785), -ang, m["concrete_white"], core)

    export_hd_batch_glb(OUT_LANDMARKS / "ca_mau_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 3. CÀ MAU L3 — CHÙA XIÊM CÁN (ca_mau_l3.glb)
# ---------------------------------------------------------------------------
def build_ca_mau_l3():
    from build_arch_scenes_m1_d2 import build_ca_mau_l3 as _build
    return _build()


# ---------------------------------------------------------------------------
# 4. AN GIANG L1 — CỔNG TAM QUAN RẠCH GIÁ (an_giang_l1.glb)
# ---------------------------------------------------------------------------
def build_an_giang_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_AN_GIANG_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("RG_Road", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["stone_dark"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"RG_Lawn_{sx}", (0.28, 1.18, 0.028), (sx * 0.64, 0, 0.046), mat=m["grass"], parent=env)
        for ty in (-0.34, 0.34):
            create_b2_tree(f"RG_Tree_{sx}_{ty:.2f}", 0.20, 0.095, (sx * 0.64, ty, 0.055), m["wood_dark"], m["leaf_moss"], parent=env, seed=int((ty + 2) * 19 + sx))

    create_two_sided_vn_gate_hd("RG_MainGate", 1.12, 0.26, 0.38, arch_count=3, location=(0, 0.0, 0.04), mat_wall=m["ochre_french"], mat_recess=m["dark_void"], mat_trim=m["concrete_white"], parent=core)
    _add_plaque("RG_Plaque", 0.38, 0.072, (0, -0.145, 0.36), m["wood_red"], m["plq_rach_gia"], core)
    create_ribbed_vn_roof("RG_MainRoof", width=0.58, depth=0.34, height=0.14, location=(0, 0.0, 0.42), curve_dip=0.22, corner_upturn=0.044, ridge_ratio=0.46, tile_ribs_3d=10, mat_roof=m["imperial_yellow_tile"], mat_ridge=m["gold"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    for sx in (-1, 1):
        create_ribbed_vn_roof(f"RG_SideRoof_{sx}", width=0.36, depth=0.30, height=0.11, location=(sx * 0.40, 0.0, 0.39), curve_dip=0.22, corner_upturn=0.036, ridge_ratio=0.42, tile_ribs_3d=10, mat_roof=m["imperial_yellow_tile"], mat_ridge=m["gold"], mat_wood=m["wood_dark"], add_dragons=False, parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "an_giang_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 5. AN GIANG L2 — MIẾU BÀ CHÚA XỨ NÚI SAM (an_giang_l2.glb)
# ---------------------------------------------------------------------------
def build_an_giang_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_AN_GIANG_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("BCX_Base", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    create_sculpted_karst_islet("NuiSamBack", [(0.0, 0, 0, 0.62, 0.24), (0.30, 0, 0, 0.48, 0.18), (0.56, 0, 0, 0.30, 0.14)], segs=22, seed=41, location=(0, 0.44, 0.03), mat_rock=m["karst"], mat_moss=m["leaf_moss"], parent=env)
    for sx in (-1, 1):
        create_b2_tree(f"BCX_Tree_{sx}", 0.22, 0.095, (sx * 0.62, -0.22, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=51 + sx * 7)

    create_crisp_box("BCX_Plinth", (0.94, 0.68, 0.075), (0, -0.02, 0.078), mat=m["stone"], parent=core)
    create_stepped_stairs("BCX_Steps", 0.34, 0.14, 0.075, steps=4, location=(0, -0.44, 0.04), mat_step=m["stone"], with_walls=True, parent=core)
    create_crisp_box("BCX_Hall", (0.80, 0.56, 0.24), (0, -0.02, 0.235), mat=m["ochre_french"], parent=core)
    for cx in (-0.32, -0.16, 0.0, 0.16, 0.32):
        create_cylinder(f"BCX_Col_{cx:.2f}", 0.015, 0.014, 0.23, 8, (cx, -0.305, 0.23), mat=m["wood_red"], parent=core, bevel=0.0)
    jade_tile = make_pbr_mat("MAT_BCX_JADE", (0.07, 0.42, 0.31, 1.0), roughness=0.42)
    _add_plaque("BCX_Plaque", 0.30, 0.068, (0, -0.32, 0.32), jade_tile, m["plq_ba_chua_xu"], core)
    create_ribbed_vn_roof("BCX_Roof1", width=0.98, depth=0.72, height=0.15, location=(0, -0.02, 0.355), curve_dip=0.22, corner_upturn=0.046, ridge_ratio=0.52, tile_ribs_3d=10, mat_roof=jade_tile, mat_ridge=m["gold"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    create_ribbed_vn_roof("BCX_Roof2", width=0.68, depth=0.50, height=0.13, location=(0, -0.02, 0.49), curve_dip=0.20, corner_upturn=0.038, ridge_ratio=0.40, tile_ribs_3d=10, mat_roof=jade_tile, mat_ridge=m["gold"], mat_wood=m["wood_dark"], add_dragons=True, parent=core)
    create_ribbed_vn_roof("BCX_Roof3", width=0.40, depth=0.30, height=0.11, location=(0, -0.02, 0.61), curve_dip=0.18, corner_upturn=0.028, ridge_ratio=0.20, tile_ribs_3d=10, mat_roof=jade_tile, mat_ridge=m["gold"], mat_wood=m["wood_dark"], add_dragons=False, parent=core)
    create_bronze_incense_burner("BCX_Inc", scale=0.76, location=(0, -0.52, 0.04), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "an_giang_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 6. AN GIANG L3 — CẦU HÔN & THÁP ĐỒNG HỒ PHÚ QUỐC (an_giang_l3.glb)
# ---------------------------------------------------------------------------
def build_an_giang_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_AN_GIANG_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_sculpted_wave_sea("PQ_Sea", 1.56, 1.24, thickness=0.056, seg_x=24, seg_y=18, amp=0.008, location=(0, 0, 0), mat=m["water_jade"], parent=env)
    create_crisp_box("PQ_Quay", (1.56, 0.34, 0.11), (0, 0.45, 0.055), mat=m["ashlar"], parent=env)
    palm_src = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.28, target_tris=460, location=(-0.54, 0.46, 0.11),
        parent=env, name_prefix="PQ_Palm", include_prefixes=("SM_MZRa_Palm_B081",), drop_prefixes=("Circle_BG",), tex_max_dim=160,
    )
    clone_prop_instance(palm_src, "PQ_Palm_R", location=(0.56, 0.46, 0.11), rotation=(0, 0, 1.5), scale=0.92, parent=env)

    # Cầu Hôn: 2 nhánh cầu cong nối từ bờ kè Sunset Town vươn ra mặt biển phía trước (-Y), mũi tròn chừa khe hôn sắc nét
    def _kiss_pt(sx: int, t: float) -> Vector:
        bx = sx * (0.68 - t * 0.625)
        by = 0.28 - 0.54 * math.sin(t * math.pi * 0.58)
        bz = 0.115 + 0.145 * math.sin(t * math.pi * 0.54)
        return Vector((bx, by, bz))

    n_seg = 16
    for sx in (-1, 1):
        create_crisp_box(f"KissAbut_{sx}", (0.14, 0.18, 0.12), (sx * 0.68, 0.28, 0.065), mat=m["stone"], parent=core)
        for k in range(n_seg):
            p0 = _kiss_pt(sx, k / n_seg)
            p1 = _kiss_pt(sx, (k + 1) / n_seg)
            d = (p1 - p0).normalized()
            _add_strut(f"KissSeg_{sx}_{k}", p0 - d * 0.006, p1 + d * 0.006, 0.082, 0.026, m["concrete_white"], core)
            for r_off in (-0.038, 0.038):
                _add_strut(f"KissRail_{sx}_{k}_{r_off:.3f}", Vector((p0.x, p0.y + r_off, p0.z + 0.026)), Vector((p1.x, p1.y + r_off, p1.z + 0.026)), 0.007, 0.012, m["gold"], core)
        for pt_t in (0.34, 0.68):
            pm = _kiss_pt(sx, pt_t)
            create_cylinder(f"KissPier_{sx}_{pt_t:.2f}", 0.032, 0.026, pm.z, 8, (pm.x, pm.y, pm.z * 0.5), mat=m["stone"], parent=core, bevel=0.0)
        pe = _kiss_pt(sx, 0.99)
        create_cylinder(f"KissTipDeck_{sx}", 0.042, 0.038, 0.024, 12, (pe.x, pe.y, pe.z), mat=m["concrete_white"], parent=core, bevel=0.0)
        create_cylinder(f"KissTipPost_{sx}", 0.008, 0.006, 0.08, 6, (pe.x, pe.y - 0.018, pe.z + 0.05), mat=m["gold"], parent=core, bevel=0.0)

    # Tháp Đồng Hồ Venetian gạch đỏ bên bờ biển Sunset Town
    create_crisp_box("ClockBase", (0.24, 0.24, 0.10), (0.0, 0.42, 0.16), mat=m["stone"], parent=core)
    create_crisp_box("ClockShaft", (0.19, 0.19, 0.56), (0.0, 0.42, 0.49), mat=m["terracotta_carved"], parent=core)
    create_uv_box("PQ_ClockFace", (0.12, 0.018, 0.12), (0.0, 0.32, 0.68), mat=m["dalat_clock"], parent=core)
    create_crisp_box("ClockBelfry", (0.21, 0.21, 0.12), (0.0, 0.42, 0.83), mat=m["concrete_white"], parent=core)
    create_straight_hip_roof("ClockSpire", 0.22, 0.22, 0.18, location=(0.0, 0.42, 0.89), ridge_ratio=0.04, mat_roof=m["roof_teal"], mat_trim=m["gold"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "an_giang_l3.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 7. CẦN THƠ L1 — NHÀ CỔ BÌNH THỦY (can_tho_l1.glb)
# ---------------------------------------------------------------------------
def build_can_tho_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_CAN_THO_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("BTH_Base", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("BTH_Yard", (1.18, 0.98, 0.03), (0, 0.0, 0.048), mat=m["ashlar"], parent=env)
    for tx, ty in [(-0.62, 0.36), (0.62, 0.36), (-0.60, -0.34), (0.60, -0.34)]:
        create_b2_tree(f"BTH_Tree_{tx:.2f}_{ty:.2f}", 0.22, 0.095, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"] if ty > 0 else m["leaf"], parent=env, seed=int((tx + 2) * 19 + ty * 7))

    create_crisp_box("BTH_Plinth", (0.96, 0.64, 0.11), (0, 0.08, 0.095), mat=m["stone"], parent=core)
    for sx in (-1, 1):
        create_stepped_stairs(f"BTH_Step_{sx}", 0.18, 0.16, 0.10, steps=4, location=(sx * 0.22, -0.30, 0.045), mat_step=m["stone"], with_walls=True, parent=core)
    # Đẩy BTH_Body lùi lại +0.028 để 5 vòm khoét sâu lộ nền xanh ngọc đậm!
    create_crisp_box("BTH_Body", (0.86, 0.47, 0.28), (0, 0.095, 0.29), mat=m["ochre_french"], parent=core)
    create_crisp_box("BTH_Cornice", (0.90, 0.56, 0.024), (0, 0.06, 0.42), mat=m["concrete_white"], parent=core)
    create_crisp_arched_wall("BTH_Facade", width=0.86, thickness=0.05, height=0.26, arch_count=5, arch_height_ratio=0.78, arch_width_ratio=0.58, location=(0, -0.175, 0.15), mat_wall=m["concrete_white"], mat_recess=m["roof_teal"], parent=core)
    # Cửa sổ chớp mặt sau & hông + cột góc
    _add_window_row("BTH_BackWin", (-0.28, -0.10, 0.10, 0.28), 0.334, 0.285, 0.085, 0.15, "y", m["concrete_white"], m["wood_dark"], core)
    for sx in (-1, 1):
        _add_window_row(f"BTH_SideWin_{sx}", (-0.02, 0.18), sx * 0.434, 0.285, 0.085, 0.15, "x", m["concrete_white"], m["wood_dark"], core)
        create_crisp_box(f"BTH_Pil_{sx}", (0.036, 0.036, 0.28), (sx * 0.43, 0.326, 0.29), mat=m["concrete_white"], parent=core)
    create_straight_hip_roof("BTH_Roof", 1.00, 0.64, 0.19, location=(0, 0.06, 0.43), ridge_ratio=0.56, mat_roof=m["roof_aged"], mat_trim=m["concrete_white"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "can_tho_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 8. CẦN THƠ L2 — CHÙA DƠI (CHÙA MÃ TỘC) (can_tho_l2.glb)
# ---------------------------------------------------------------------------
def build_can_tho_l2():
    from build_arch_scenes_m1_d2 import build_can_tho_l2 as _build
    return _build()


# ---------------------------------------------------------------------------
# 9. CẦN THƠ L3 — CHỢ NỔI CÁI RĂNG & CẦU ĐI BỘ NINH KIỀU (can_tho_l3.glb)
# ---------------------------------------------------------------------------
def build_can_tho_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_CAN_THO_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_sculpted_wave_sea("HauRiver", 1.56, 1.24, thickness=0.056, seg_x=22, seg_y=18, amp=0.007, location=(0, 0, 0), mat=m["water_jade"], parent=env)
    # 2 mố bờ kè bê tông hai bên để cầu đi bộ Ninh Kiều gối khít đất liền
    for sx in (-1, 1):
        create_crisp_box(f"NK_Bank_{sx}", (0.16, 0.34, 0.14), (sx * 0.70, 0.22, 0.07), mat=m["stone"], parent=env)

    b_src = import_sketchfab_prop(
        SF_ROWBOAT, target_max_dim=0.30, target_tris=1100, location=(-0.38, -0.34, 0.044),
        rotation=(0, 0, math.radians(24)), parent=core, name_prefix="CR_Boat", drop_prefixes=("Oarlock",), tex_max_dim=160,
    )
    clone_prop_instance(b_src, "CR_Boat_2", location=(0.04, -0.40, 0.044), rotation=(0, 0, math.radians(-18)), scale=0.92, parent=core)
    clone_prop_instance(b_src, "CR_Boat_3", location=(0.42, -0.30, 0.044), rotation=(0, 0, math.radians(42)), scale=0.88, parent=core)
    for idx, (px, py, col) in enumerate([(-0.38, -0.34, m["crane_orange"]), (0.04, -0.40, m["poinciana_red"]), (0.42, -0.30, m["gold"])]):
        create_cylinder(f"BeoPole_{idx}", 0.006, 0.004, 0.28, 6, (px, py, 0.19), mat=m["sandbag_earth"], parent=core, bevel=0.0)
        create_cylinder(f"BeoFruit_{idx}", 0.032, 0.028, 0.055, 8, (px + 0.02, py, 0.30), mat=col, parent=core, bevel=0.0)

    # Cầu đi bộ Ninh Kiều cong chữ S liền mạch 20 nhịp bằng Vector tracking + lan can vàng mảnh
    def _nk_pt(t: float) -> Vector:
        bx = -0.68 + t * 1.36
        by = 0.22 + 0.10 * math.sin(t * math.pi * 2.0)
        bz = 0.14 + 0.085 * math.sin(t * math.pi)
        return Vector((bx, by, bz))

    n_seg = 20
    for k in range(n_seg):
        p0 = _nk_pt(k / n_seg)
        p1 = _nk_pt((k + 1) / n_seg)
        d = (p1 - p0).normalized()
        _add_strut(f"NK_Seg_{k}", p0 - d * 0.008, p1 + d * 0.008, 0.135, 0.024, m["concrete_white"], core)
        for r_off in (-0.064, 0.064):
            _add_strut(f"NK_Rail_{k}_{r_off:.3f}", Vector((p0.x, p0.y + r_off, p0.z + 0.026)), Vector((p1.x, p1.y + r_off, p1.z + 0.026)), 0.007, 0.012, m["gold"], core)
    # 2 trụ + đài sen vàng đặt đúng vị trí mặt cầu (t = 0.295 và 0.705)
    for sx, tt in [(-1, 0.295), (1, 0.705)]:
        pp = _nk_pt(tt)
        create_crisp_box(f"NK_Pier_{sx}", (0.062, 0.135, pp.z), (pp.x, pp.y, pp.z * 0.5), mat=m["stone"], parent=core)
        create_cylinder(f"NK_Stem_{sx}", 0.024, 0.018, 0.08, 8, (pp.x, pp.y, pp.z + 0.045), mat=m["gold"], parent=core, bevel=0.0)
        for pi in range(6):
            pa = pi * math.pi / 3.0
            create_curved_lotus_petal(f"NK_Lotus_{sx}_{pi}", 0.068, 0.145, 0.018, location=(pp.x + math.cos(pa) * 0.058, pp.y + math.sin(pa) * 0.058, pp.z + 0.07), rotation=(0.42, 0, pa - math.pi * 0.5), mat=m["gold"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "can_tho_l3.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 10. VĨNH LONG L1 — LÒ GẠCH CỔ MANG THÍT (vinh_long_l1.glb)
# ---------------------------------------------------------------------------
def build_vinh_long_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_VINH_LONG_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("MT_Base", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_sculpted_wave_sea("MT_Canal", 1.54, 0.36, thickness=0.044, seg_x=22, seg_y=10, amp=0.006, location=(0, -0.44, 0.008), mat=m["water_jade"], parent=env)
    import_sketchfab_prop(
        SF_ROWBOAT, target_max_dim=0.30, target_tris=1100, location=(-0.22, -0.44, 0.044),
        rotation=(0, 0, math.radians(10)), parent=env, name_prefix="MT_Boat", drop_prefixes=("Oarlock",), tex_max_dim=160,
    )
    palm_src = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.30, target_tris=460, location=(-0.60, 0.36, 0.04),
        parent=env, name_prefix="MT_Palm", include_prefixes=("SM_MZRa_Palm_B081",), drop_prefixes=("Circle_BG",), tex_max_dim=160,
    )
    clone_prop_instance(palm_src, "MT_Palm_R", location=(0.60, 0.36, 0.04), rotation=(0, 0, 1.7), scale=0.92, parent=env)

    # 4 lò gạch hình nón cụt đất nung kèm đai sắt gia cố & khung cửa vòm gạch nổi
    for i, (kx, ky, kr, kh) in enumerate([(-0.36, 0.14, 0.17, 0.56), (-0.02, 0.24, 0.19, 0.66), (0.34, 0.14, 0.16, 0.52), (0.16, -0.08, 0.13, 0.42)]):
        create_cylinder(f"KilnBody_{i}", kr, kr * 0.42, kh, 14, (kx, ky, 0.04 + kh * 0.5), mat=m["cham_brick"], parent=core, bevel=0.0)
        for bt in (0.28, 0.56, 0.82):
            rb = kr * (1.0 - bt * 0.58) + 0.004
            create_cylinder(f"KilnBand_{i}_{bt:.2f}", rb, rb, 0.012, 14, (kx, ky, 0.04 + kh * bt), mat=m["steel"], parent=core, bevel=0.0)
        create_cylinder(f"KilnRim_{i}", kr * 0.45, kr * 0.43, 0.036, 14, (kx, ky, 0.04 + kh), mat=m["stone_dark"], parent=core, bevel=0.0)
        create_crisp_box(f"KilnDoorFr_{i}", (kr * 0.58, 0.048, 0.135), (kx, ky - kr * 0.86, 0.105), mat=m["terracotta_carved"], parent=core)
        create_crisp_box(f"KilnDoor_{i}", (kr * 0.42, 0.056, 0.115), (kx, ky - kr * 0.89, 0.098), mat=m["dark_void"], parent=core)
    # Lán phơi gạch mái nghiêng ven kênh + chồng gạch nung đỏ
    for px, py in [(-0.46, -0.18), (-0.18, -0.18), (-0.46, -0.02), (-0.18, -0.02)]:
        create_cylinder(f"ShedPost_{px:.2f}_{py:.2f}", 0.010, 0.010, 0.16, 6, (px, py, 0.12), mat=m["wood_dark"], parent=core, bevel=0.0)
    create_crisp_box("ShedRoof", (0.34, 0.22, 0.016), (-0.32, -0.10, 0.205), rotation=(0.14, 0, 0), mat=m["roof_aged"], parent=core)
    for si in range(3):
        create_crisp_box(f"BrickLayer_{si}", (0.24 - si * 0.03, 0.11, 0.032), (-0.32, -0.10, 0.056 + si * 0.033), mat=m["terracotta_carved"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "vinh_long_l1.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 11. VĨNH LONG L2 — CHÙA ÂNG (TRÀ VINH) (vinh_long_l2.glb)
# ---------------------------------------------------------------------------
def build_vinh_long_l2():
    from build_arch_scenes_m1_d2 import build_vinh_long_l2 as _build
    return _build()


# ---------------------------------------------------------------------------
# 12. VĨNH LONG L3 — CẦU MỸ THUẬN (vinh_long_l3.glb)
# ---------------------------------------------------------------------------
def build_vinh_long_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_VINH_LONG_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_sculpted_wave_sea("TienRiver", 1.56, 1.24, thickness=0.056, seg_x=24, seg_y=18, amp=0.006, location=(0, 0, 0), mat=m["water_jade"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"MT3_Bank_{sx}", (0.18, 1.24, 0.10), (sx * 0.69, 0, 0.05), mat=m["grass"], parent=env)
        create_b2_tree(f"MT3_Tree_{sx}", 0.18, 0.085, (sx * 0.69, 0.36, 0.10), m["wood_dark"], m["leaf_moss"], parent=env, seed=91 + sx * 5)

    # Cầu dây văng Mỹ Thuận: 2 tháp chữ H bê tông trắng + dây cáp quạt Vector tracking nối khít 100%!
    create_crisp_box("MT3_Deck", (1.54, 0.22, 0.028), (0, 0, 0.19), mat=m["stone"], parent=core)
    for sy_r in (-0.104, 0.104):
        create_crisp_box(f"MT3_DeckRail_{sy_r:.3f}", (1.54, 0.010, 0.020), (0, sy_r, 0.214), mat=m["concrete_white"], parent=core)
    for sx in (-1, 1):
        tx = sx * 0.36
        create_crisp_box(f"MT3_PierCap_{sx}", (0.09, 0.30, 0.08), (tx, 0, 0.045), mat=m["stone"], parent=core)
        for sy in (-0.11, 0.11):
            create_crisp_box(f"MT3_Leg_{sx}_{sy:.2f}", (0.044, 0.042, 0.78), (tx, sy, 0.42), mat=m["concrete_white"], parent=core)
        for tz in (0.48, 0.76):
            create_crisp_box(f"MT3_Beam_{sx}_{tz:.2f}", (0.038, 0.26, 0.034), (tx, 0, tz), mat=m["concrete_white"], parent=core)
        # Dây cáp quạt 8 cặp mỗi bên nối chính xác từ neo trên tháp xuống mép dầm cầu
        for k in range(1, 9):
            anchor_z = 0.76 - 0.024 * (k - 1)
            for dir_x in (-1, 1):
                end_x = max(-0.74, min(0.74, tx + dir_x * (0.044 * k)))
                for sy in (-0.105, 0.105):
                    _add_strut(f"MT3_Stay_{sx}_{dir_x}_{k}_{sy:.2f}", Vector((tx, sy, anchor_z)), Vector((end_x, sy, 0.202)), 0.005, 0.005, m["steel"], core)

    export_hd_batch_glb(OUT_LANDMARKS / "vinh_long_l3.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 13. ĐỒNG THÁP L1 — CHÙA VĨNH TRÀNG (dong_thap_l1.glb)
# ---------------------------------------------------------------------------
def build_dong_thap_l1():
    """Cảnh dựng lại theo ảnh thật 22/12/2026 nằm ở build_statue_scenes.py; hàm cũ lưu ở archive/2026-12-22-4-khoi-cu/."""
    from build_statue_scenes import build_dong_thap_l1 as build_scene
    return build_scene()


# ---------------------------------------------------------------------------
# 14. ĐỒNG THÁP L2 — NHÀ CỔ HUỲNH THỦY LÊ (dong_thap_l2.glb)
# ---------------------------------------------------------------------------
def build_dong_thap_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_DONG_THAP_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("HTL_Ground", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    create_sculpted_wave_sea("SaDecCanal", 1.54, 0.30, thickness=0.042, seg_x=22, seg_y=8, amp=0.005, location=(0, -0.47, 0.008), mat=m["water_jade"], parent=env)
    for sx in (-1, 1):
        create_b2_tree(f"HTL_Tree_{sx}", 0.22, 0.095, (sx * 0.60, 0.34, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=101 + sx * 7)
        for fx in (sx * 0.38, sx * 0.52):
            create_cylinder(f"Pot_{fx:.2f}", 0.036, 0.028, 0.045, 8, (fx, -0.24, 0.062), mat=m["terracotta_carved"], parent=env, bevel=0.0)
            create_cylinder(f"Flower_{fx:.2f}", 0.044, 0.018, 0.045, 8, (fx, -0.24, 0.10), mat=m["blossom_pink"] if abs(fx) > 0.45 else m["poinciana_red"], parent=env, bevel=0.0)

    # Đẩy HTL_Body lùi lại +0.030 để 3 vòm gỗ mặt tiền khoét sâu rõ nét!
    create_crisp_box("HTL_Body", (0.82, 0.53, 0.28), (0, 0.115, 0.18), mat=m["ochre_french"], parent=core)
    create_crisp_arched_wall("HTL_Facade", width=0.82, thickness=0.052, height=0.25, arch_count=3, arch_height_ratio=0.78, arch_width_ratio=0.58, location=(0, -0.18, 0.04), mat_wall=m["ochre_french"], mat_recess=m["wood_dark"], parent=core)
    # Cửa sổ chớp mặt sau & hông
    _add_window_row("HTL_BackWin", (-0.24, 0.0, 0.24), 0.382, 0.18, 0.090, 0.145, "y", m["concrete_white"], m["wood_dark"], core)
    for sx in (-1, 1):
        _add_window_row(f"HTL_SideWin_{sx}", (-0.01, 0.21), sx * 0.412, 0.18, 0.088, 0.145, "x", m["concrete_white"], m["wood_dark"], core)
    create_crisp_box("HTL_Cornice", (0.88, 0.62, 0.036), (0, 0.08, 0.335), mat=m["concrete_white"], parent=core)
    create_straight_hip_roof("HTL_Roof", 0.90, 0.64, 0.19, location=(0, 0.08, 0.35), ridge_ratio=0.62, mat_roof=m["roof_aged"], mat_trim=m["concrete_white"], parent=core)

    export_hd_batch_glb(OUT_LANDMARKS / "dong_thap_l2.glb", max_kb=370.0)


# ---------------------------------------------------------------------------
# 15. ĐỒNG THÁP L3 — LĂNG CỤ PHÓ BẢNG NGUYỄN SINH SẮC (dong_thap_l3.glb)
# ---------------------------------------------------------------------------
def build_dong_thap_l3():
    import build_statue_scenes as S

    m, core, env = S.begin("dong_thap_l3")
    pure_white = S.mat9("nss_white", (0.93, 0.93, 0.91), 0.72)
    rib_grey = S.mat9("nss_rib", (0.78, 0.79, 0.77), 0.80)
    green_granite = S.mat9("nss_granite", (0.14, 0.28, 0.20), 0.42, metal=0.06)
    pave_concrete = S.mat9("nss_pave", (0.64, 0.62, 0.56), 0.88)

    # Nền cỏ + sân bê tông lớn có dải cỏ cắt chéo đồng tâm giống dong_thap_l3/ref_01 & ref_02
    create_crisp_box("NSS_GrassBase", (1.56, 1.24, 0.036), (0, 0, 0.018), mat=m["grass"], parent=env)
    create_crisp_box("NSS_Plaza", (1.44, 1.12, 0.014), (0, -0.02, 0.043), mat=pave_concrete, parent=env)
    for gi, (gy, gw) in enumerate(((-0.49, 1.10), (-0.37, 0.96), (-0.25, 0.82))):
        create_crisp_box(f"NSS_GrassStrip_{gi}", (gw, 0.016, 0.006), (0, gy, 0.050), mat=m["grass"], parent=env)

    # Đài hương/đài nước đá tròn phía trước trái sân + cây cảnh bonsai chậu + cây cao hậu cảnh
    fx, fy = -0.44, -0.34
    create_cylinder("NSS_FountainStep", 0.088, 0.095, 0.018, 12, (fx, fy, 0.058), mat=pure_white, parent=env, bevel=0.0)
    create_cylinder("NSS_FountainShaft", 0.026, 0.034, 0.078, 10, (fx, fy, 0.105), mat=rib_grey, parent=env, bevel=0.0)
    create_cylinder("NSS_FountainBowl", 0.072, 0.028, 0.036, 12, (fx, fy, 0.155), mat=pure_white, parent=env, bevel=0.0)
    create_cylinder("NSS_FountainOrb", 0.036, 0.036, 0.024, 12, (fx, fy, 0.180), mat=rib_grey, parent=env, bevel=0.0)
    S.flag_pole("NSS_Flag", (-0.58, -0.10, 0.050), 0.36, m, env, w=0.09)

    for k, (tx, ty, ht, tr) in enumerate((
        (-0.62, 0.42, 0.34, 0.14), (0.62, 0.42, 0.36, 0.15), (-0.64, 0.14, 0.28, 0.12), (0.64, 0.14, 0.30, 0.13),
    )):
        create_b2_tree(f"NSS_BigTree_{k}", ht, tr, (tx, ty, 0.050), m["wood_dark"], m["leaf_moss"] if k % 2 else m["leaf"], parent=env, seed=111 + k * 7)
    for k, (bx, by) in enumerate(((-0.52, -0.06), (-0.42, -0.16), (0.48, -0.12), (0.56, -0.22), (0.34, -0.24))):
        S.topiary(f"NSS_Bonsai_{k}", (bx, by, 0.050), 0.125, m, env, tiers=3)

    # Nền tam cấp trắng rộng 5 bậc thấp trải ngang & lăng mộ đá granite xanh bên dưới mái
    z0 = 0.050
    for st in range(5):
        sw = 0.96 - st * 0.048
        sd = 0.64 - st * 0.044
        create_crisp_box(f"NSS_Step_{st}", (sw, sd, 0.016), (0, 0.12 + st * 0.008, z0 + 0.008 + st * 0.016), mat=pure_white, parent=core)
    zf = z0 + 0.080
    # 2 cột vuông trắng đỡ mép trước mái vòm + 2 trụ gân đỡ phía sau
    for sx in (-1, 1):
        create_crisp_box(f"NSS_FrontCol_{sx}", (0.046, 0.046, 0.205), (sx * 0.31, -0.06, zf + 0.102), mat=pure_white, parent=core)
        create_crisp_box(f"NSS_RearWing_{sx}", (0.042, 0.19, 0.135), (sx * 0.25, 0.22, zf + 0.068), rotation=(0.18, 0, sx * 0.36), mat=pure_white, parent=core)

    # Mộ đá granite xanh + bia trước & lư hương
    create_crisp_box("NSS_TombBase", (0.32, 0.20, 0.024), (0, 0.14, zf + 0.012), mat=rib_grey, parent=core)
    create_crisp_box("NSS_Tomb", (0.26, 0.16, 0.082), (0, 0.14, zf + 0.065), mat=green_granite, parent=core)
    create_crisp_box("NSS_TombCap", (0.28, 0.18, 0.016), (0, 0.14, zf + 0.114), mat=green_granite, parent=core)
    create_crisp_box("NSS_TombPlaque", (0.085, 0.012, 0.055), (0, 0.056, zf + 0.072), mat=m["gold"], parent=core)
    create_bronze_incense_burner("NSS_Inc", scale=0.58, location=(0, -0.02, zf), mat_bronze=m["bronze"], mat_stone=rib_grey, parent=core)

    # MÁI CÁNH SEN ÚP THẤP 9 MÚI ĐẶC TRƯNG (vòm thấp, mép rủ xuống ngang đỉnh cột, 9 đầu cánh chạm trắng nhô ngang)
    bm = bmesh.new()
    cx, cy, z_apex = 0.0, 0.14, zf + 0.305
    n_ang = 36   # 9 múi x 4 nhịp = 36 bước góc từ -112° đến +112° quanh hướng trước (-Y)
    n_rad = 8
    top_rings, bot_rings = [], []
    thick = 0.018
    for ir in range(n_rad + 1):
        u = ir / n_rad
        r_base = 0.02 + u * 0.45
        # Đường cong úp thấp: đỉnh cong vồng rồi rủ cụp xuống hai bên (mép thấp ở zf + 0.185..0.22)
        z_curve = z_apex - 0.115 * (u ** 1.75)
        tr_row, br_row = [], []
        for ia in range(n_ang + 1):
            ang = math.radians(-112.0 + 224.0 * (ia / n_ang))
            # Tạo 9 gân sống cánh sen nhô rõ trên mặt mái
            petal_phase = (ia / n_ang) * 9.0
            rib = abs(math.sin(petal_phase * math.pi)) ** 0.7
            ridge_bump = 0.024 * math.sin(u * math.pi * 0.9) * (1.0 - rib)
            # Ở rìa ngoài cùng (u=1), mỗi mũi cánh sen nhô nhẹ ra và uốn ngang
            r_u = r_base * (1.0 + 0.08 * (u ** 2) * (1.0 - rib))
            if abs(math.degrees(ang)) > 82:
                # Kéo rộng hai cánh trước để ôm trọn sảnh lăng
                r_u *= 1.06
            px = cx + math.sin(ang) * r_u
            py = cy - math.cos(ang) * r_u * 0.76
            pz = z_curve + ridge_bump - 0.032 * (abs(math.sin(ang)) ** 1.8) * u
            tr_row.append(bm.verts.new((px, py, pz)))
            br_row.append(bm.verts.new((px, py, pz - thick)))
        top_rings.append(tr_row)
        bot_rings.append(br_row)

    for ir in range(n_rad):
        for ia in range(n_ang):
            bm.faces.new((top_rings[ir][ia], top_rings[ir][ia + 1], top_rings[ir + 1][ia + 1], top_rings[ir + 1][ia]))
            bm.faces.new((bot_rings[ir][ia], bot_rings[ir + 1][ia], bot_rings[ir + 1][ia + 1], bot_rings[ir][ia + 1]))
    # Bịt mép viền mái ngoài (u = 1) và hai cạnh hông sau
    for ia in range(n_ang):
        bm.faces.new((top_rings[-1][ia], top_rings[-1][ia + 1], bot_rings[-1][ia + 1], bot_rings[-1][ia]))
    for ir in range(n_rad):
        bm.faces.new((top_rings[ir][0], top_rings[ir + 1][0], bot_rings[ir + 1][0], bot_rings[ir][0]))
        bm.faces.new((top_rings[ir][-1], bot_rings[ir][-1], bot_rings[ir + 1][-1], top_rings[ir + 1][-1]))
    bm.faces.new((top_rings[0][0], bot_rings[0][0], bot_rings[0][-1], top_rings[0][-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    roof_mesh = bpy.data.meshes.new("NSS_LotusCanopy_Mesh")
    bm.to_mesh(roof_mesh); bm.free()
    for p in roof_mesh.polygons:
        p.use_smooth = True
    roof_obj = bpy.data.objects.new("NSS_LotusCanopy", roof_mesh)
    roof_obj.data.materials.append(pure_white)
    link_to_parent(roof_obj, core)

    # 9 đầu rồng / gờ mũi cánh sen trắng nhô ngang dọc viền mái + 9 sườn dầm nan quạt bên dưới
    rib_segs = []
    for k in range(9):
        ang = math.radians(-100.0 + 200.0 * (k / 8.0))
        rx = math.sin(ang) * 0.45 * (1.06 if abs(math.degrees(ang)) > 82 else 1.0) * 1.05
        ry = -math.cos(ang) * 0.45 * 0.76 * 1.05
        rz = z_apex - 0.115 - 0.032 * (abs(math.sin(ang)) ** 1.8)
        create_crisp_box(f"NSS_PetalFinial_{k}", (0.036, 0.056, 0.042), (cx + rx, cy + ry, rz + 0.008), rotation=(0.12, 0, ang), mat=pure_white, parent=core)
        rib_segs.append(((cx, cy + 0.08, zf + 0.12), (cx + rx * 0.90, cy + ry * 0.90, rz - 0.015)))
    S.bars("NSS_FanRibs", rib_segs, 0.014, rib_grey, core, h=0.022)

    return S.finish("dong_thap_l3")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build Batch 6 High-Detail (15 Mekong Delta Landmarks — FINAL!)")
    parser.add_argument("--only", default="", help="Comma-separated IDs")
    args = parser.parse_args(argv)
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    builders = [
        ("ca_mau_l1", build_ca_mau_l1),
        ("ca_mau_l2", build_ca_mau_l2),
        ("ca_mau_l3", build_ca_mau_l3),
        ("an_giang_l1", build_an_giang_l1),
        ("an_giang_l2", build_an_giang_l2),
        ("an_giang_l3", build_an_giang_l3),
        ("can_tho_l1", build_can_tho_l1),
        ("can_tho_l2", build_can_tho_l2),
        ("can_tho_l3", build_can_tho_l3),
        ("vinh_long_l1", build_vinh_long_l1),
        ("vinh_long_l2", build_vinh_long_l2),
        ("vinh_long_l3", build_vinh_long_l3),
        ("dong_thap_l1", build_dong_thap_l1),
        ("dong_thap_l2", build_dong_thap_l2),
        ("dong_thap_l3", build_dong_thap_l3),
    ]
    redirects = {
        "vinh_long_l2": ("build_arch_scenes_m1_d2", "ARCH_M1_D2_SCENES"),
        "can_tho_l2": ("build_arch_scenes_m1_d2", "ARCH_M1_D2_SCENES"),
        "ca_mau_l3": ("build_arch_scenes_m1_d2", "ARCH_M1_D2_SCENES"),
        "ca_mau_l1": ("build_arch_scenes_m1_d4", "ARCH_M1_D4_SCENES"),
        "vinh_long_l1": ("build_arch_scenes_m1_d4", "ARCH_M1_D4_SCENES"),
        "an_giang_l1": ("build_arch_scenes_m1_d3", "ARCH_M1_D3_SCENES"),
        "can_tho_l1": ("build_arch_scenes_m1_d3", "ARCH_M1_D3_SCENES"),
        "can_tho_l3": ("build_arch_scenes_m1_d3", "ARCH_M1_D3_SCENES"),
        "dong_thap_l2": ("build_arch_scenes_m1_d3", "ARCH_M1_D3_SCENES"),
    }
    ran = []
    for bid, fn in builders:
        if only and bid not in only:
            continue
        if bid in redirects:
            _delegate_scene(*redirects[bid], bid)
        else:
            fn()
        ran.append(bid)
    print(f"[build_batch6_hd] Hoàn tất xuất {len(ran)} công trình: {', '.join(ran)}")


if __name__ == "__main__":
    main()
