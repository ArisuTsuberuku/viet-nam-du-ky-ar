"""
Nâng cấp High-Detail 18 công trình Đợt 2 — Đồng Bằng Sông Hồng & Trung Du (38 / 110):
  1. phu_tho_l1    — Tháp Bình Sơn (11 tầng gạch đất nung mái cong 4 góc)
  2. phu_tho_l2    — Đập Thủy Điện Hòa Bình & Tượng Đài Bác Hồ (thân đập cong 7 cửa xả + đồi điêu khắc)
  3. phu_tho_l3    — Đền Hùng (Cổng Đền Hùng 2 tầng mái rãnh 3D · Đồi Nghĩa Lĩnh · Đền Thượng)
  4. bac_ninh_l1   — Chùa Vĩnh Nghiêm (Tam Quan 8 mái · Hồ sen · Vườn tháp · Tòa Tam Bảo)
  5. bac_ninh_l2   — Tháp Hòa Phong · Chùa Dâu (4 vòm cuốn sâu lộ chuông đồng + cặp cừu đá)
  6. bac_ninh_l3   — Đền Đô & Thủy Đình Quan Họ (Hồ Bán Nguyệt sóng nước · 8 mái cong · 3 đỉnh đồng)
  7. hung_yen_l1   — Văn Miếu Xích Đằng (Tam Quan vôi xám cổ · 2 nhà bia tiến sĩ · Đại Bái)
  8. hung_yen_l2   — Đền Đa Hòa (Tứ Trụ biểu · viền xanh lam · Tả Hữu Vu · sông Hồng)
  9. hung_yen_l3   — Gác Chuông Chùa Keo (3 tầng gỗ lim · đấu củng · 12 mái ngói cổ · đại hồng chung)
 10. hai_phong_l1  — Nhà Hát Lớn Hải Phòng (5 vòm tân cổ điển · mái Mansard đá phiến · 4 cây phượng đỏ)
 11. hai_phong_l2  — Đền Kiếp Bạc (Nghi Môn · Giếng Ngọc · núi Trán Rồng điêu khắc)
 12. hai_phong_l3  — Bãi Cọc & Tượng Đài Bạch Đằng Giang (3 tượng anh hùng đồng · 16 cọc lim nhọn)
 13. quang_ninh_l1 — Bảo Tàng Quảng Ninh (3 khối kính đen · cầu kính · khối than đá · cọ biển)
 14. quang_ninh_l2 — Chùa Đồng Yên Tử (đỉnh đá 1.068m · dây xích bậc thang · chùa đồng 2 tầng · mây núi)
 15. quang_ninh_l3 — Hòn Trống Mái & Du Thuyền Vịnh Hạ Long (đá vôi eo sóng xói · buồm cánh dơi)
 16. ninh_binh_l1  — Tháp Phổ Minh (tầng 1 đá xanh chạm sen · 13 tầng gạch mái cong · hàng cau)
 17. ninh_binh_l2  — Bảo Tháp 13 Tầng Chùa Bái Đính (nền lan can con tiện trắng · tháp lục giác mái đồng)
 18. ninh_binh_l3  — Hành Cung Vũ Lâm & Núi Đá Tràng An (hang xuyên thủy · nhũ đá · 2 thuyền nan CC BY)

Chạy bằng Blender 5.1.2 (MSI):
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" --python-exit-code 1 -b -P scripts/blender/build_batch2_red_river_delta.py
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in os.sys.path:
    os.sys.path.insert(0, str(THIS_DIR))

from kitbash_vn_arch import (
    create_crisp_arched_wall,
    create_crisp_box,
    create_curved_lotus_petal,
    create_lotus_pond,
    create_stepped_stairs,
    create_straight_hip_roof,
    create_uv_box,
    create_waving_flag,
)
from kitbash_vn_hd_extra import (
    batch2_hd_mats,
    create_bronze_incense_burner,
    create_curved_embankment_dam,
    create_halong_junk_ship,
    create_karst_peak_hd,
    create_pine_tree_hd,
    create_sculpted_figure_group_hd,
    create_sculpted_hillside,
    create_sculpted_karst_islet,
    create_stone_sheep_statue,
    create_two_sided_vn_gate_hd,
    create_vn_boat_hd,
    create_vn_stupa_tier_roof,
    import_sculpted_statue_prop,
)
from kitbash_vn_highdetail import (
    OUT_LANDMARKS,
    SKETCHFAB_DIR,
    apply_weighted_smooth,
    clone_prop_instance,
    create_detailed_tree,
    create_karst_cavern_shell,
    create_ribbed_vn_roof,
    create_sculpted_rock_mound,
    create_sculpted_wave_sea,
    create_turned_balustrade,
    export_highdetail_glb,
    import_sketchfab_prop,
)
from lib_diorama import clear_scene, create_cylinder, create_empty, link_to_parent, make_pbr_mat


def _delegate_scene(mod_name: str, dict_name: str, lid: str):
    import importlib
    return getattr(importlib.import_module(mod_name), dict_name)[lid]()

SF_ROCKS_PACK = SKETCHFAB_DIR / "prop_rocks_pack" / "3c14c9eb84a94cd1a353849607ea2550.glb"
SF_TROPICAL = SKETCHFAB_DIR / "prop_tropical_plants" / "2f093afb792742438f0f7ba7eaab90f0.glb"
SF_THD_CARVED = SKETCHFAB_DIR / "prop_tran_hung_dao_carved" / "fbaf837e82fe4967bdd7e1b05f9e9ce2.glb"


def _compact_flat_meshes_in_group(group_name: str, joined_name: str):
    """Gộp các mesh phẳng/tĩnh bằng bmesh thuần theo world matrix (tránh tuyệt đối bug join/transform_apply của Blender)."""
    import bmesh
    grp = bpy.data.objects.get(group_name)
    if not grp:
        return
    bpy.context.view_layer.update()
    cands = []
    stack = list(grp.children)
    while stack:
        cur = stack.pop(0)
        if cur.type == "MESH" and cur.data and cur.data.users == 1 and len(cur.data.vertices) > 0:
            if not any(p.use_smooth for p in cur.data.polygons):
                cands.append(cur)
        stack.extend(list(cur.children))
    if len(cands) <= 1:
        return

    deps = bpy.context.evaluated_depsgraph_get()
    grp_inv = grp.matrix_world.inverted()
    mat_list = []
    mat_to_idx = {}
    bm_out = bmesh.new()
    uv_out = bm_out.loops.layers.uv.new("UVMap")

    for o in cands:
        eval_obj = o.evaluated_get(deps)
        me = eval_obj.to_mesh()
        if not me or len(me.polygons) == 0:
            eval_obj.to_mesh_clear()
            continue
        rel_mat = grp_inv @ o.matrix_world
        # Map local material slots -> global mat_list
        slot_map = {}
        for si, m_slot in enumerate(o.material_slots):
            mat = m_slot.material
            if mat is None:
                mat = bpy.data.materials.get("MAT_HD_STONE_GRANITE")
            if mat not in mat_to_idx:
                mat_to_idx[mat] = len(mat_list)
                mat_list.append(mat)
            slot_map[si] = mat_to_idx[mat]
        if not slot_map:
            dmat = bpy.data.materials.get("MAT_HD_STONE_GRANITE")
            if dmat not in mat_to_idx:
                mat_to_idx[dmat] = len(mat_list)
                mat_list.append(dmat)
            slot_map[0] = mat_to_idx[dmat]

        uv_layer_in = me.uv_layers.active.data if me.uv_layers.active else (me.uv_layers[0].data if len(me.uv_layers) > 0 else None)
        v_map = [bm_out.verts.new(rel_mat @ v.co) for v in me.vertices]
        for poly in me.polygons:
            try:
                f = bm_out.faces.new([v_map[vi] for vi in poly.vertices])
            except ValueError:
                continue
            f.smooth = False
            f.material_index = slot_map.get(poly.material_index, 0)
            if uv_layer_in is not None:
                for lp, li in zip(f.loops, poly.loop_indices):
                    lp[uv_out].uv = uv_layer_in[li].uv
        eval_obj.to_mesh_clear()

    if len(bm_out.faces) == 0:
        bm_out.free()
        return

    bmesh.ops.recalc_face_normals(bm_out, faces=bm_out.faces)
    out_mesh = bpy.data.meshes.new(f"{joined_name}_Mesh")
    bm_out.to_mesh(out_mesh)
    bm_out.free()
    for mat in mat_list:
        out_mesh.materials.append(mat)

    out_obj = bpy.data.objects.new(joined_name, out_mesh)
    out_obj.parent = grp
    out_obj.matrix_parent_inverse.identity()
    out_obj.matrix_local.identity()
    bpy.context.scene.collection.objects.link(out_obj)
    for p in out_obj.data.polygons:
        p.use_smooth = False

    # Xóa các object nguồn đã gộp (an toàn không xóa group rỗng có chứa child chưa gộp)
    for o in cands:
        old_data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if old_data and old_data.users == 0:
            bpy.data.meshes.remove(old_data)


def _export_b2_glb(out_path: Path, max_kb: float = 385.0):
    _compact_flat_meshes_in_group("CORE_MAIN", "CORE_FLAT_MERGED")
    _compact_flat_meshes_in_group("ENV_SURROUND", "ENV_FLAT_MERGED")
    return export_highdetail_glb(out_path, max_kb=max_kb, min_tris_warn=3500)


def _create_b2_tree(name: str, height: float = 0.24, crown_r: float = 0.11, location=(0, 0, 0), mat_trunk=None, mat_leaf=None, parent=None, seed=7):
    """Cây tán nhiều tầng tối ưu (~360 tris thay vì ~1.200 tris, giữ dáng phân nhánh tự nhiên)."""
    import bmesh, random
    from mathutils import noise
    grp = create_empty(name, location=location, parent=parent)
    rng = random.Random(seed)
    trunk_h = height * 0.60
    create_cylinder(f"{name}_Trunk", crown_r * 0.17, crown_r * 0.08, trunk_h, 7, (0, 0, trunk_h * 0.5), mat=mat_trunk, parent=grp, bevel=0.0)
    for bi in range(3):
        ba = math.radians(bi * 120 + rng.uniform(-12, 12))
        bx, by = math.cos(ba) * crown_r * 0.22, math.sin(ba) * crown_r * 0.22
        create_cylinder(f"{name}_Br_{bi}", crown_r * 0.075, crown_r * 0.04, trunk_h * 0.44, 5, (bx, by, trunk_h * 0.82), rotation=(-math.sin(ba) * 0.42, math.cos(ba) * 0.42, 0), mat=mat_trunk, parent=grp, bevel=0.0)
    offsets = [(0, 0, trunk_h + crown_r * 0.52, 0.86)]
    for i in range(4):
        a = i * (math.pi * 0.5) + rng.uniform(-0.25, 0.25)
        offsets.append((math.cos(a) * crown_r * 0.52, math.sin(a) * crown_r * 0.52, trunk_h + crown_r * rng.uniform(0.20, 0.44), rng.uniform(0.56, 0.70)))
    bm = bmesh.new()
    for idx, (ox, oy, oz, sc) in enumerate(offsets):
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=crown_r * sc)
        for v in tmp.verts:
            nv = noise.fractal(Vector((v.co.x * 12 + seed + idx, v.co.y * 12, v.co.z * 12)), 0.9, 2.0, 2)
            v.co.x = v.co.x * (1.0 + 0.22 * nv) + ox
            v.co.y = v.co.y * (1.0 + 0.22 * nv) + oy
            v.co.z = v.co.z * (0.74 + 0.16 * nv) + oz
        uv_t = tmp.loops.layers.uv.new("UVMap")
        for f in tmp.faces:
            for lp in f.loops:
                lp[uv_t].uv = (lp.vert.co.x * 3.0 + 0.5, lp.vert.co.y * 3.0 + 0.5)
        me_t = bpy.data.meshes.new("_tmp_c")
        tmp.to_mesh(me_t)
        tmp.free()
        bm.from_mesh(me_t)
        bpy.data.meshes.remove(me_t)
    m_c = bpy.data.meshes.new(f"{name}_CanopyMesh")
    bm.to_mesh(m_c)
    bm.free()
    o = bpy.data.objects.new(f"{name}_Canopy", m_c)
    if mat_leaf:
        o.data.materials.append(mat_leaf)
    link_to_parent(o, grp)
    apply_weighted_smooth(o)
    return grp


def _add_plaque(name: str, w: float, h: float, loc, mat_back, mat_face, parent):
    create_crisp_box(f"{name}_Back", (w + 0.024, 0.022, h + 0.016), (loc[0], loc[1] + 0.012, loc[2]), mat=mat_back, parent=parent)
    create_uv_box(name, (w, 0.012, h), loc, mat=mat_face, parent=parent)


def _add_poinciana_tree(name: str, height: float, crown_r: float, loc, m: dict, parent, seed: int = 1):
    """Cây hoa phượng Hải Phòng: tán xanh kết hợp chùm hoa đỏ rực."""
    grp = _create_b2_tree(name, height, crown_r, loc, m["wood_dark"], m["leaf"], parent=parent, seed=seed)
    for bi in range(5):
        a = bi * (2.0 * math.pi / 5.0) + seed * 0.7
        ox = math.cos(a) * crown_r * 0.45
        oy = math.sin(a) * crown_r * 0.45
        oz = height * 0.62 + crown_r * 0.56 + (bi % 2) * 0.018
        create_sculpted_rock_mound(
            f"{name}_Bloom_{bi}", crown_r * 0.34, crown_r * 0.30, crown_r * 0.24,
            subdivisions=10, noise_amp=0.22, seed=seed + bi * 5,
            location=(ox, oy, oz), mat=m["poinciana_red"], parent=grp,
        )
    return grp


def _add_small_stupa(name: str, loc, scale: float, m: dict, parent):
    s = scale
    create_crisp_box(f"{name}_Base", (0.14 * s, 0.14 * s, 0.05 * s), (loc[0], loc[1], loc[2] + 0.025 * s), mat=m["stone"], parent=parent)
    cz = loc[2] + 0.05 * s
    for t in range(3):
        w = (0.10 - t * 0.022) * s
        h = (0.068 - t * 0.008) * s
        create_crisp_box(f"{name}_T{t}", (w, w, h), (loc[0], loc[1], cz + h * 0.5), mat=m["ashlar"], parent=parent)
        create_vn_stupa_tier_roof(
            f"{name}_R{t}", w * 0.58, w * 0.88, 0.024 * s, sides=4, upturn=0.008 * s, thickness=0.007 * s,
            location=(loc[0], loc[1], cz + h), rot_z=math.pi * 0.25, mat_roof=m["stone_dark"], mat_ridge=m["stone"], parent=parent,
        )
        cz += h + 0.010 * s
    create_cylinder(f"{name}_Top", 0.016 * s, 0.003 * s, 0.045 * s, 6, (loc[0], loc[1], cz + 0.02 * s), mat=m["stone"], parent=parent, bevel=0.0)


def _add_lamp_post(name: str, loc, h: float, m: dict, parent):
    create_cylinder(f"{name}_Base", 0.016, 0.012, 0.04, 8, (loc[0], loc[1], loc[2] + 0.02), mat=m["stone_dark"], parent=parent, bevel=0.0)
    create_cylinder(f"{name}_Pole", 0.006, 0.004, h, 6, (loc[0], loc[1], loc[2] + 0.04 + h * 0.5), mat=m["stone_dark"], parent=parent, bevel=0.0)
    create_cylinder(f"{name}_Globe", 0.015, 0.015, 0.024, 8, (loc[0], loc[1], loc[2] + 0.04 + h + 0.01), mat=m["led_warm"], parent=parent, bevel=0.0)


def _add_stone_stele_pavilion(name: str, loc, m: dict, parent):
    """Nhà bia Tiến Sĩ Văn Miếu: 4 cột đá + rùa đá + bia dựng đứng + mái ngói cong."""
    grp = create_empty(name, location=loc, parent=parent)
    create_crisp_box(f"{name}_Base", (0.20, 0.18, 0.032), (0, 0, 0.016), mat=m["stone"], parent=grp)
    for sx in (-0.075, 0.075):
        for sy in (-0.068, 0.068):
            create_cylinder(f"{name}_Col_{sx:.2f}_{sy:.2f}", 0.010, 0.009, 0.16, 7, (sx, sy, 0.112), mat=m["old_plaster"], parent=grp, bevel=0.0)
    # Rùa đá đội bia
    create_sculpted_rock_mound(f"{name}_Turtle", 0.040, 0.052, 0.026, subdivisions=10, noise_amp=0.10, seed=5, location=(0, 0, 0.030), mat=m["stone_dark"], parent=grp)
    create_crisp_box(f"{name}_Stele", (0.058, 0.020, 0.105), (0, 0, 0.095), mat=m["stone_dark"], parent=grp)
    create_cylinder(f"{name}_SteleCap", 0.029, 0.029, 0.020, 8, (0, 0, 0.148), rotation=(math.pi * 0.5, 0, 0), mat=m["stone_dark"], parent=grp, bevel=0.0)
    create_ribbed_vn_roof(
        f"{name}_Roof", width=0.25, depth=0.22, height=0.095, location=(0, 0, 0.19),
        curve_dip=0.22, corner_upturn=0.036, ridge_ratio=0.26, tile_ribs_3d=10,
        mat_roof=m["roof_aged"], mat_ridge=m["ridge_terracotta"], mat_wood=m["wood_dark"], add_dragons=False, parent=grp,
    )
    return grp


# ---------------------------------------------------------------------------
# 1. PHÚ THỌ L1 — THÁP BÌNH SƠN (phu_tho_l1.glb)
# ---------------------------------------------------------------------------
def build_phu_tho_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_PHU_THO_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("TempleGarden", (1.48, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("BrickCourtyard", (1.06, 0.94, 0.03), (0, 0.04, 0.045), mat=m["terracotta_carved"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"WallSide_{sx}", (0.055, 0.88, 0.12), (sx * 0.52, 0.04, 0.10), mat=m["old_plaster"], parent=env)
        create_crisp_box(f"WallCap_{sx}", (0.072, 0.90, 0.024), (sx * 0.52, 0.04, 0.165), mat=m["terracotta_carved"], parent=env)
        create_crisp_box(f"GatePillar_{sx}", (0.075, 0.075, 0.24), (sx * 0.20, -0.43, 0.16), mat=m["old_plaster"], parent=env)
        create_cylinder(f"GateLotus_{sx}", 0.032, 0.008, 0.06, 8, (sx * 0.20, -0.43, 0.305), mat=m["terracotta_carved"], parent=env, bevel=0.0)
    create_turned_balustrade("FrontRailL", 0.26, 0.08, 4, location=(-0.37, -0.43, 0.06), mat_rail=m["stone"], mat_baluster=m["stone_dark"], parent=env)
    create_turned_balustrade("FrontRailR", 0.26, 0.08, 4, location=(0.37, -0.43, 0.06), mat_rail=m["stone"], mat_baluster=m["stone_dark"], parent=env)
    create_bronze_incense_burner("BS_Incense", scale=0.82, location=(0, -0.34, 0.06), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.59, 0.42), (0.59, 0.42), (-0.59, -0.34), (0.59, -0.34)]):
        _create_b2_tree(f"BS_Tree_{idx}", 0.24, 0.115, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=11 + idx * 7)

    # Bệ đá & bậc tam cấp -> CORE_MAIN
    create_crisp_box("BinhSonPlinth0", (0.68, 0.68, 0.065), (0, 0.04, 0.092), mat=m["ashlar"], parent=core)
    create_crisp_box("BinhSonPlinth1", (0.56, 0.56, 0.060), (0, 0.04, 0.155), mat=m["stone_dark"], parent=core)
    create_stepped_stairs("BinhSonStairs", 0.24, 0.18, 0.125, steps=5, location=(0, -0.36, 0.06), mat_step=m["stone"], with_walls=True, parent=core)

    # 11 tầng gạch đất nung với hốc tường nổi & mái hiên cong vểnh 4 góc
    cur_z = 0.185
    stories = 11
    sh = 0.096
    for st in range(stories):
        t = st / stories
        w = 0.37 * (1.0 - 0.56 * t)
        cur_sh = sh * (1.06 - 0.26 * t)
        body_h = cur_sh * 0.72
        create_crisp_box(f"BS_Body_{st}", (w, w, body_h), (0, 0.04, cur_z + body_h * 0.5), mat=m["terracotta_carved"], parent=core)
        # 4 trụ góc + hốc cửa giả 4 mặt
        for cx in (-1, 1):
            for cy in (-1, 1):
                create_crisp_box(f"BS_Corner_{st}_{cx}_{cy}", (w * 0.14, w * 0.14, body_h), (cx * w * 0.45, 0.04 + cy * w * 0.45, cur_z + body_h * 0.5), mat=m["brick"], parent=core)
        if st == 0:
            create_crisp_arched_wall("BS_DoorArch", width=w * 0.78, thickness=0.04, height=body_h * 0.92, arch_count=1, arch_height_ratio=0.72, arch_width_ratio=0.46, location=(0, 0.04 - w * 0.5 - 0.012, cur_z), mat_wall=m["terracotta_carved"], mat_recess=m["dark_void"], parent=core)
        elif st % 2 == 1:
            for side_y in (-1, 1):
                create_crisp_box(f"BS_NicheY_{st}_{side_y}", (w * 0.26, 0.012, body_h * 0.52), (0, 0.04 + side_y * (w * 0.502), cur_z + body_h * 0.48), mat=m["dark_void"], parent=core)
            for side_x in (-1, 1):
                create_crisp_box(f"BS_NicheX_{st}_{side_x}", (0.012, w * 0.26, body_h * 0.52), (side_x * (w * 0.502), 0.04, cur_z + body_h * 0.48), mat=m["dark_void"], parent=core)
        # Mái hiên gạch cong vểnh 4 góc (diagonal = w / sqrt(2))
        inner_r = w * 0.62
        outer_r = w * 0.92
        create_vn_stupa_tier_roof(
            f"BS_Roof_{st}", inner_r, outer_r, cur_sh * 0.34, sides=4,
            upturn=0.018 * (1.0 - 0.4 * t), thickness=0.011,
            location=(0, 0.04, cur_z + body_h - 0.004), rot_z=math.pi * 0.25,
            mat_roof=m["terracotta_carved"], mat_ridge=m["ridge_terracotta"], parent=core,
        )
        cur_z += cur_sh

    create_cylinder("BS_TopLotus", 0.056, 0.022, 0.075, 10, (0, 0.04, cur_z + 0.032), mat=m["terracotta_carved"], parent=core, bevel=0.0)
    create_cylinder("BS_TopSpire", 0.024, 0.006, 0.095, 8, (0, 0.04, cur_z + 0.11), mat=m["stone"], parent=core, bevel=0.0)
    _export_b2_glb(OUT_LANDMARKS / "phu_tho_l1.glb", max_kb=385.0)


# ---------------------------------------------------------------------------
# 2. PHÚ THỌ L2 — ĐẬP THỦY ĐIỆN HÒA BÌNH & TƯỢNG ĐÀI BÁC HỒ (phu_tho_l2.glb)
# ---------------------------------------------------------------------------
def build_phu_tho_l2():
    """Cảnh dựng lại theo ảnh thật 22/12/2026 nằm ở build_statue_scenes.py (tượng, đập, đồi Ông Tượng)."""
    from build_statue_scenes import build_phu_tho_l2 as build_dam_scene
    return build_dam_scene()


# ---------------------------------------------------------------------------
# 3. PHÚ THỌ L3 — ĐỀN HÙNG: CỔNG ĐỀN & ĐỀN THƯỢNG (phu_tho_l3.glb)
# ---------------------------------------------------------------------------
def build_phu_tho_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_PHU_THO_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    def _nghia_linh(u, v):
        if v < -0.35:
            return 0.08
        if v < 0.18:
            t = (v + 0.35) / 0.53
            return 0.08 + 0.72 * (t ** 1.1) * (0.86 + 0.14 * math.cos(u * 2.2))
        return 0.82 + 0.16 * (1.0 - abs(u) * 0.45)

    create_sculpted_hillside("NghiaLinhHill", 1.56, 1.24, 0.50, _nghia_linh, seg_x=22, seg_y=18, noise_amp=0.028, seed=37, location=(0, 0, 0), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    for idx, (tx, ty, tz) in enumerate([
        (-0.58, -0.38, 0.04), (0.58, -0.38, 0.04), (-0.56, -0.02, 0.24), (0.56, -0.02, 0.24),
        (-0.52, 0.28, 0.40), (0.52, 0.28, 0.40), (-0.42, 0.48, 0.43), (0.42, 0.48, 0.43),
    ]):
        create_pine_tree_hd(f"NL_Pine_{idx}", 0.22, 0.09, (tx, ty, tz), m["wood_dark"], m["leaf"], parent=env, seed=21 + idx * 5)

    # Cổng Đền Hùng + Đường bậc đá + Đền Thượng -> CORE_MAIN
    create_crisp_box("GateCourt", (0.90, 0.38, 0.08), (0, -0.36, 0.05), mat=m["stone"], parent=core)
    create_two_sided_vn_gate_hd("DenHungGate", 0.72, 0.16, 0.29, arch_count=3, location=(0, -0.38, 0.09), mat_wall=m["ochre_french"], mat_recess=m["dark_void"], mat_trim=m["concrete_white"], mat_door=m["wood_red"], parent=core)
    create_ribbed_vn_roof("DenHungGateRoof1", width=0.80, depth=0.28, height=0.13, location=(0, -0.38, 0.38), curve_dip=0.22, corner_upturn=0.048, ridge_ratio=0.45, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], add_dragons=True, parent=core)
    create_crisp_box("DenHungGateUpper", (0.42, 0.14, 0.13), (0, -0.38, 0.51), mat=m["ochre_french"], parent=core)
    create_ribbed_vn_roof("DenHungGateRoof2", width=0.52, depth=0.24, height=0.11, location=(0, -0.38, 0.575), curve_dip=0.22, corner_upturn=0.044, ridge_ratio=0.44, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    _add_plaque("DenHungPlaque", 0.24, 0.068, (0, -0.470, 0.33), m["wood_dark"], m["plq_den_hung"], core)
    create_bronze_incense_burner("DH_IncenseLow", scale=0.80, location=(0, -0.22, 0.09), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)

    # Đường bậc đá có lan can con tiện đá dâng hương lên Đền Thượng
    create_stepped_stairs("PilgrimStairs", 0.32, 0.44, 0.38, steps=11, location=(0, -0.02, 0.09), mat_step=m["stone"], with_walls=True, parent=core)
    for sx in (-1, 1):
        create_turned_balustrade(f"PilgrimRail_{sx}", 0.42, 0.07, 5, location=(sx * 0.175, -0.02, 0.24), rotation=(0.68, 0, math.pi * 0.5), mat_rail=m["stone"], mat_baluster=m["stone_dark"], parent=core)

    create_crisp_box("DenThuongTerrace", (0.78, 0.44, 0.08), (0, 0.34, 0.44), mat=m["stone"], parent=core)
    create_turned_balustrade("DenThuongRailL", 0.22, 0.07, 4, location=(-0.27, 0.14, 0.48), mat_rail=m["stone"], mat_baluster=m["stone_dark"], parent=core)
    create_turned_balustrade("DenThuongRailR", 0.22, 0.07, 4, location=(0.27, 0.14, 0.48), mat_rail=m["stone"], mat_baluster=m["stone_dark"], parent=core)
    create_bronze_incense_burner("DH_IncenseTop", scale=0.85, location=(0, 0.18, 0.48), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)
    create_crisp_box("DenThuongHall", (0.60, 0.28, 0.23), (0, 0.38, 0.595), mat=m["ochre_french"], parent=core)
    for cx in (-0.24, -0.08, 0.08, 0.24):
        create_cylinder(f"DT_Col_{cx:.2f}", 0.015, 0.014, 0.22, 8, (cx, 0.235, 0.59), mat=m["wood_red"], parent=core, bevel=0.0)
    create_crisp_box("DT_Door", (0.14, 0.02, 0.16), (0, 0.238, 0.56), mat=m["dark_void"], parent=core)
    create_ribbed_vn_roof("DenThuongRoof", width=0.72, depth=0.40, height=0.17, location=(0, 0.38, 0.71), curve_dip=0.24, corner_upturn=0.056, ridge_ratio=0.48, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    _export_b2_glb(OUT_LANDMARKS / "phu_tho_l3.glb", max_kb=385.0)


# ---------------------------------------------------------------------------
# 4. BẮC NINH L1 — CHÙA VĨNH NGHIÊM (bac_ninh_l1.glb)
# ---------------------------------------------------------------------------
def build_bac_ninh_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_BAC_NINH_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("PagodaGround", (1.52, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("BrickPaving", (1.16, 1.04, 0.028), (0, 0.02, 0.05), mat=m["terracotta_carved"], parent=env)
    pond = create_lotus_pond("VinhNghiemPond", 0.58, 0.22, 0.072, water_mat=m["water_jade"], bank_mat=m["stone"], leaf_mat=m["leaf"], flower_mat=m["lotus_pink"], parent=env, seed=17)
    pond.location = (0, -0.45, 0.03)
    # Vườn tháp tổ hai bên sân chùa
    _add_small_stupa("VN_StupaL", (-0.50, 0.22, 0.064), 0.92, m, env)
    _add_small_stupa("VN_StupaR", (0.50, 0.22, 0.064), 0.84, m, env)
    for idx, (tx, ty) in enumerate([(-0.62, 0.44), (0.62, 0.44), (-0.60, -0.24), (0.60, -0.24)]):
        _create_b2_tree(f"VN_Tree_{idx}", 0.23, 0.115, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=29 + idx * 9)

    create_crisp_box("CompoundDeck", (0.86, 0.88, 0.04), (0, 0.08, 0.08), mat=m["stone"], parent=core)
    create_two_sided_vn_gate_hd("TamQuanGate", 0.68, 0.14, 0.25, arch_count=3, location=(0, -0.22, 0.10), mat_wall=m["old_plaster"], mat_recess=m["dark_void"], mat_trim=m["stone"], mat_door=m["wood_red"], parent=core)
    create_ribbed_vn_roof("TamQuanRoof1", width=0.76, depth=0.25, height=0.12, location=(0, -0.22, 0.35), curve_dip=0.23, corner_upturn=0.045, ridge_ratio=0.45, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], add_dragons=True, parent=core)
    create_crisp_box("TamQuanBellTier", (0.36, 0.15, 0.13), (0, -0.22, 0.46), mat=m["wood_red"], parent=core)
    create_ribbed_vn_roof("TamQuanRoof2", width=0.46, depth=0.22, height=0.105, location=(0, -0.22, 0.52), curve_dip=0.24, corner_upturn=0.048, ridge_ratio=0.44, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    create_bronze_incense_burner("VN_Incense", scale=0.88, location=(0, -0.02, 0.10), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)

    create_crisp_box("MainSanctuaryWall", (0.78, 0.40, 0.23), (0, 0.26, 0.215), mat=m["wood_dark"], parent=core)
    for cx in (-0.32, -0.16, 0.0, 0.16, 0.32):
        create_cylinder(f"SancCol_{cx:.2f}", 0.017, 0.015, 0.22, 8, (cx, 0.055, 0.21), mat=m["wood_red"], parent=core, bevel=0.0)
    create_crisp_box("SancDoor", (0.16, 0.02, 0.16), (0, 0.06, 0.18), mat=m["dark_void"], parent=core)
    create_ribbed_vn_roof("MainSanctuaryRoof", width=0.90, depth=0.54, height=0.22, location=(0, 0.26, 0.33), curve_dip=0.26, corner_upturn=0.062, ridge_ratio=0.50, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    _export_b2_glb(OUT_LANDMARKS / "bac_ninh_l1.glb", max_kb=385.0)


# ---------------------------------------------------------------------------
# 5. BẮC NINH L2 — THÁP HÒA PHONG · CHÙA DÂU (bac_ninh_l2.glb)
# ---------------------------------------------------------------------------
def build_bac_ninh_l2():
    from build_arch_scenes_m1 import build_bac_ninh_l2 as _build
    return _build()


# ---------------------------------------------------------------------------
# 6. BẮC NINH L3 — ĐỀN ĐÔ & THỦY ĐÌNH QUAN HỌ (bac_ninh_l3.glb)
# ---------------------------------------------------------------------------
def build_bac_ninh_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_BAC_NINH_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("DenDoGround", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_sculpted_wave_sea("BanNguyetLake", 1.38, 0.72, thickness=0.056, seg_x=24, seg_y=14, amp=0.005, location=(0, -0.22, 0.0), mat=m["water_jade"], parent=env)
    create_crisp_box("RearTerraceLawn", (1.42, 0.44, 0.06), (0, 0.36, 0.06), mat=m["ashlar"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.63, 0.42), (0.63, 0.42), (-0.66, -0.34), (0.66, -0.34)]):
        _create_b2_tree(f"QuanHoTree_{idx}", 0.23, 0.115, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=43 + idx * 7)

    # Thủy Đình nổi trên 12 cột son + lan can gỗ + 2 tầng 8 mái đao cong -> CORE_MAIN
    create_crisp_box("ThuyDinhDeck", (0.48, 0.44, 0.042), (0, -0.20, 0.11), mat=m["stone"], parent=core)
    for px in (-0.18, 0.0, 0.18):
        for py in (-0.36, -0.04):
            create_cylinder(f"Stilt_{px:.2f}_{py:.2f}", 0.019, 0.019, 0.10, 8, (px, py, 0.06), mat=m["stone_dark"], parent=core, bevel=0.0)
            create_cylinder(f"LacqCol_{px:.2f}_{py:.2f}", 0.016, 0.015, 0.22, 8, (px, py, 0.23), mat=m["wood_red"], parent=core, bevel=0.0)
    for sx in (-1, 1):
        create_turned_balustrade(f"TD_RailX_{sx}", 0.38, 0.068, 5, location=(sx * 0.21, -0.20, 0.13), rotation=(0, 0, math.pi * 0.5), mat_rail=m["wood_red"], mat_baluster=m["wood_dark"], parent=core)
    create_turned_balustrade("TD_RailF", 0.42, 0.068, 5, location=(0, -0.395, 0.13), mat_rail=m["wood_red"], mat_baluster=m["wood_dark"], parent=core)
    create_ribbed_vn_roof("ThuyDinhRoof1", width=0.62, depth=0.54, height=0.145, location=(0, -0.20, 0.34), curve_dip=0.25, corner_upturn=0.064, ridge_ratio=0.38, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["stone"], mat_wood=m["wood_dark"], add_dragons=True, parent=core)
    create_crisp_box("ThuyDinhNeck", (0.28, 0.24, 0.11), (0, -0.20, 0.49), mat=m["wood_red"], parent=core)
    create_ribbed_vn_roof("ThuyDinhRoof2", width=0.42, depth=0.36, height=0.12, location=(0, -0.20, 0.54), curve_dip=0.26, corner_upturn=0.058, ridge_ratio=0.30, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["stone"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    # Cầu đá + 3 Đỉnh đồng đặc trưng sân Đền Đô
    create_crisp_box("StoneCauseway", (0.20, 0.28, 0.045), (0, 0.08, 0.105), mat=m["stone"], parent=core)
    for sx in (-1, 1):
        create_turned_balustrade(f"CausewayRail_{sx}", 0.24, 0.062, 4, location=(sx * 0.095, 0.08, 0.128), rotation=(0, 0, math.pi * 0.5), mat_rail=m["stone"], mat_baluster=m["stone_dark"], parent=core)
    create_crisp_box("DenDoHallPlinth", (0.88, 0.40, 0.06), (0, 0.35, 0.11), mat=m["ashlar"], parent=core)
    for ix, dx in enumerate((-0.24, 0.0, 0.24)):
        create_bronze_incense_burner(f"DenDoTripod_{ix}", scale=0.72, location=(dx, 0.19, 0.14), mat_bronze=m["bronze_bright"], mat_stone=m["stone"], parent=core)
    create_crisp_box("DenDoHall", (0.78, 0.28, 0.23), (0, 0.37, 0.255), mat=m["ochre_french"], parent=core)
    for cx in (-0.30, -0.15, 0.0, 0.15, 0.30):
        create_cylinder(f"DD_Col_{cx:.2f}", 0.015, 0.014, 0.22, 8, (cx, 0.225, 0.25), mat=m["wood_red"], parent=core, bevel=0.0)
    _add_plaque("DenDoPlaque", 0.26, 0.068, (0, 0.215, 0.34), m["wood_dark"], m["plq_den_do"], core)
    create_ribbed_vn_roof("DenDoRoof", width=0.88, depth=0.40, height=0.17, location=(0, 0.37, 0.37), curve_dip=0.22, corner_upturn=0.052, ridge_ratio=0.50, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["stone"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    _export_b2_glb(OUT_LANDMARKS / "bac_ninh_l3.glb", max_kb=385.0)


# ---------------------------------------------------------------------------
# 7. HƯNG YÊN L1 — VĂN MIẾU XÍCH ĐẰNG (hung_yen_l1.glb)
# ---------------------------------------------------------------------------
def build_hung_yen_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_HUNG_YEN_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("XichDangGround", (1.50, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("BrickCourtyard", (1.10, 0.96, 0.028), (0, 0.02, 0.05), mat=m["terracotta_carved"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"XD_Wall_{sx}", (0.048, 0.86, 0.14), (sx * 0.54, 0.02, 0.11), mat=m["old_plaster"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.62, 0.42), (0.62, 0.42), (-0.62, -0.34), (0.62, -0.34)]):
        _create_b2_tree(f"XD_Tree_{idx}", 0.24, 0.115, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=53 + idx * 7)

    # Tam Quan vôi xám cổ 3 vòm + Lầu 2 tầng 8 mái (đúng ảnh Wikimedia!)
    create_crisp_box("VanMieuPodium", (0.88, 0.88, 0.045), (0, 0.04, 0.082), mat=m["stone"], parent=core)
    create_two_sided_vn_gate_hd("XichDangGate", 0.72, 0.15, 0.28, arch_count=3, location=(0, -0.32, 0.105), mat_wall=m["old_plaster"], mat_recess=m["dark_void"], mat_trim=m["stone_dark"], mat_door=m["wood_dark"], parent=core)
    _add_plaque("XD_Plaque", 0.28, 0.068, (0, -0.415, 0.315), m["stone_dark"], m["plq_xich_dang"], core)
    create_ribbed_vn_roof("XD_GateRoof1", width=0.80, depth=0.25, height=0.115, location=(0, -0.32, 0.385), curve_dip=0.22, corner_upturn=0.046, ridge_ratio=0.45, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], add_dragons=True, parent=core)
    create_crisp_box("XD_GateUpper", (0.36, 0.13, 0.11), (0, -0.32, 0.495), mat=m["old_plaster"], parent=core)
    create_ribbed_vn_roof("XD_GateRoof2", width=0.46, depth=0.21, height=0.10, location=(0, -0.32, 0.55), curve_dip=0.24, corner_upturn=0.045, ridge_ratio=0.42, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    # 2 Nhà bia Tiến Sĩ hai bên + đỉnh đồng ở giữa
    _add_stone_stele_pavilion("XD_SteleL", (-0.29, -0.04, 0.105), m, core)
    _add_stone_stele_pavilion("XD_SteleR", (0.29, -0.04, 0.105), m, core)
    create_bronze_incense_burner("XD_Incense", scale=0.82, location=(0, -0.04, 0.105), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)

    # Điện Đại Bái
    create_crisp_box("DaiBaiHall", (0.78, 0.32, 0.24), (0, 0.27, 0.225), mat=m["wood_red"], parent=core)
    for cx in (-0.30, -0.15, 0.0, 0.15, 0.30):
        create_cylinder(f"DB_Col_{cx:.2f}", 0.015, 0.014, 0.22, 8, (cx, 0.105, 0.22), mat=m["wood_dark"], parent=core, bevel=0.0)
    create_ribbed_vn_roof("DaiBaiRoof", width=0.88, depth=0.44, height=0.185, location=(0, 0.27, 0.345), curve_dip=0.24, corner_upturn=0.056, ridge_ratio=0.48, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    _export_b2_glb(OUT_LANDMARKS / "hung_yen_l1.glb", max_kb=385.0)


# ---------------------------------------------------------------------------
# 8. HƯNG YÊN L2 — ĐỀN ĐA HÒA · CHỬ ĐỒNG TỬ (hung_yen_l2.glb)
# ---------------------------------------------------------------------------
def build_hung_yen_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_HUNG_YEN_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("RedRiverBank", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_sculpted_wave_sea("RedRiverWater", 1.54, 0.26, thickness=0.052, seg_x=22, seg_y=8, amp=0.006, location=(0, -0.49, 0.0), mat=m["water_jade"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.60, 0.42), (0.60, 0.42), (-0.58, -0.14), (0.58, -0.14)]):
        _create_b2_tree(f"DaHoaTree_{idx}", 0.24, 0.115, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=61 + idx * 7)

    # Nghi Môn tứ trụ biểu + cặp nhà cổng phụ viền xanh lam (theo ảnh Wikimedia!) -> CORE_MAIN
    create_crisp_box("DaHoaYard", (0.92, 0.80, 0.05), (0, 0.08, 0.065), mat=m["stone"], parent=core)
    for px, h_p in [(-0.26, 0.34), (-0.11, 0.44), (0.11, 0.44), (0.26, 0.34)]:
        create_crisp_box(f"NghiMonCol_{px:.2f}", (0.046, 0.046, h_p), (px, -0.24, 0.09 + h_p * 0.5), mat=m["old_plaster"], parent=core)
        create_crisp_box(f"NghiMonBand_{px:.2f}", (0.054, 0.054, 0.024), (px, -0.24, 0.09 + h_p * 0.86), mat=m["blue_trim"], parent=core)
        create_cylinder(f"NghiMonBulb_{px:.2f}", 0.032, 0.010, 0.068, 8, (px, -0.24, 0.09 + h_p + 0.035), mat=m["gold"], parent=core, bevel=0.0)
    create_crisp_box("NghiMonArchBeam", (0.28, 0.046, 0.052), (0, -0.24, 0.43), mat=m["wood_red"], parent=core)
    create_bronze_incense_burner("DH2_Incense", scale=0.82, location=(0, -0.02, 0.09), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)

    light_cyan_wall = make_pbr_mat("MAT_DH_LIGHT_CYAN", (0.72, 0.84, 0.81, 1.0), roughness=0.78)
    create_crisp_box("DaHoaMainHall", (0.74, 0.30, 0.24), (0, 0.25, 0.21), mat=light_cyan_wall, parent=core)
    for cx in (-0.28, -0.14, 0.0, 0.14, 0.28):
        create_cylinder(f"DaHoaCol_{cx:.2f}", 0.015, 0.014, 0.22, 8, (cx, 0.095, 0.205), mat=m["wood_red"], parent=core, bevel=0.0)
    create_ribbed_vn_roof("DaHoaMainRoof", width=0.84, depth=0.42, height=0.185, location=(0, 0.25, 0.33), curve_dip=0.25, corner_upturn=0.058, ridge_ratio=0.48, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["stone"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)

    for sx in (-1, 1):
        create_crisp_box(f"SidePav_{sx}", (0.18, 0.34, 0.18), (sx * 0.34, -0.04, 0.18), mat=light_cyan_wall, parent=core)
        create_crisp_box(f"SideTrim_{sx}", (0.195, 0.355, 0.022), (sx * 0.34, -0.04, 0.26), mat=m["blue_trim"], parent=core)
        create_ribbed_vn_roof(f"SideRoof_{sx}", width=0.26, depth=0.42, height=0.105, location=(sx * 0.34, -0.04, 0.27), curve_dip=0.22, corner_upturn=0.038, ridge_ratio=0.38, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["stone"], mat_wood=m["wood_dark"], add_dragons=False, parent=core)
    _export_b2_glb(OUT_LANDMARKS / "hung_yen_l2.glb", max_kb=385.0)


# ---------------------------------------------------------------------------
# 9. HƯNG YÊN L3 — GÁC CHUÔNG CHÙA KEO (hung_yen_l3.glb)
# ---------------------------------------------------------------------------
def build_hung_yen_l3():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_HUNG_YEN_L3", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("KeoGarden", (1.48, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("KeoBrickCourt", (0.98, 0.92, 0.03), (0, 0.02, 0.05), mat=m["terracotta_carved"], parent=env)
    create_sculpted_wave_sea("KeoFrontPond", 0.94, 0.22, thickness=0.052, seg_x=18, seg_y=8, amp=0.004, location=(0, -0.46, 0.0), mat=m["water_jade"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.58, 0.40), (0.58, 0.40), (-0.56, -0.20), (0.56, -0.20)]):
        _create_b2_tree(f"KeoTree_{idx}", 0.24, 0.115, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=71 + idx * 7)

    # Gác Chuông Chùa Keo 3 tầng hoàn toàn bằng gỗ lim + đấu củng + 12 mái ngói cổ sẫm (bám sát ảnh Wikimedia!)
    create_crisp_box("KeoStonePlinth", (0.68, 0.68, 0.09), (0, 0.04, 0.105), mat=m["ashlar"], parent=core)
    create_stepped_stairs("KeoStairs", 0.26, 0.18, 0.09, steps=4, location=(0, -0.36, 0.06), mat_step=m["stone"], with_walls=True, parent=core)
    for sx in (-1, 1):
        create_turned_balustrade(f"KeoRailF_{sx}", 0.19, 0.068, 3, location=(sx * 0.23, -0.29, 0.15), mat_rail=m["stone"], mat_baluster=m["stone_dark"], parent=core)

    tiers = [
        (0, 0.15, 0.29, 0.48, 0.78, 16),
        (1, 0.49, 0.25, 0.35, 0.60, 14),
        (2, 0.78, 0.22, 0.24, 0.44, 12),
    ]
    for tidx, z0, th, span, roof_w, nribs in tiers:
        half = span * 0.44
        pts = [-half, 0.0, half] if tidx == 0 else [-half, half]
        for cx in pts:
            for cy in pts:
                if tidx == 0 and cx == 0.0 and cy == 0.0:
                    continue
                create_cylinder(f"KeoCol_{tidx}_{cx:.2f}_{cy:.2f}", 0.017, 0.015, th, 8, (cx, 0.04 + cy, z0 + th * 0.5), mat=m["wood_dark"], parent=core, bevel=0.0)
        # Con chồng đấu củng ngang dọc dưới mái
        for bz in (z0 + th * 0.76, z0 + th * 0.90):
            for beam_y in (-half, half):
                create_crisp_box(f"KeoBX_{tidx}_{bz:.2f}_{beam_y:.2f}", (span * 1.04, 0.022, 0.020), (0, 0.04 + beam_y, bz), mat=m["wood_dark"], parent=core)
            for beam_x in (-half, half):
                create_crisp_box(f"KeoBY_{tidx}_{bz:.2f}_{beam_x:.2f}", (0.022, span * 1.04, 0.020), (beam_x, 0.04, bz), mat=m["wood_dark"], parent=core)
        if tidx > 0:
            for sx in (-1, 1):
                create_turned_balustrade(f"KeoBalX_{tidx}_{sx}", span * 0.88, 0.056, 4, location=(sx * half, 0.04, z0), rotation=(0, 0, math.pi * 0.5), mat_rail=m["wood_dark"], mat_baluster=m["wood_dark"], parent=core)
                create_turned_balustrade(f"KeoBalY_{tidx}_{sx}", span * 0.88, 0.056, 4, location=(0, 0.04 + sx * half, z0), mat_rail=m["wood_dark"], mat_baluster=m["wood_dark"], parent=core)
        create_ribbed_vn_roof(
            f"KeoRoof_{tidx}", width=roof_w, depth=roof_w, height=0.14 - tidx * 0.015,
            location=(0, 0.04, z0 + th), curve_dip=0.28, corner_upturn=0.068 - tidx * 0.01,
            ridge_ratio=0.18, tile_ribs_3d=nribs,
            mat_roof=m["roof_aged"], mat_ridge=m["ridge_terracotta"], mat_wood=m["wood_dark"],
            mat_gold=m["bronze_bright"] if tidx == 2 else None, add_dragons=(tidx == 2), parent=core,
        )

    # Khánh đá tầng 1 & Đại hồng chung đồng cổ tầng 2
    create_crisp_box("KeoStoneGong", (0.11, 0.018, 0.052), (0, 0.04, 0.28), mat=m["stone_dark"], parent=core)
    create_cylinder("KeoBronzeBell", 0.062, 0.036, 0.15, 14, (0, 0.04, 0.60), mat=m["bronze"], parent=core, bevel=0.0)
    _export_b2_glb(OUT_LANDMARKS / "hung_yen_l3.glb", max_kb=385.0)


# ---------------------------------------------------------------------------
# 10. HẢI PHÒNG L1 — NHÀ HÁT LỚN HẢI PHÒNG (hai_phong_l1.glb)
# ---------------------------------------------------------------------------
def build_hai_phong_l1():
    from build_arch_scenes_m1 import build_hai_phong_l1 as _build
    return _build()


# ---------------------------------------------------------------------------
# 11. HẢI PHÒNG L2 — ĐỀN KIẾP BẠC (hai_phong_l2.glb)
# ---------------------------------------------------------------------------
def build_hai_phong_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_HAI_PHONG_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("KiepBacValley", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_sculpted_wave_sea("LucDauRiver", 1.54, 0.24, thickness=0.052, seg_x=22, seg_y=8, amp=0.005, location=(0, -0.49, 0.0), mat=m["water_jade"], parent=env)

    # Hai dải núi Trán Rồng điêu khắc ôm 2 bên đền (bỏ hình nón cũ)
    def _hill_l(u, v):
        return max(0.0, (1.0 - (u * 0.8 + 0.2) ** 2) * (0.4 + 0.6 * max(0.0, v + 0.3)))

    create_sculpted_hillside("TranRongL", 0.44, 0.78, 0.44, _hill_l, seg_x=14, seg_y=14, seed=21, location=(-0.56, 0.22, 0.03), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    create_sculpted_hillside("TranRongR", 0.44, 0.78, 0.46, _hill_l, seg_x=14, seg_y=14, seed=29, location=(0.56, 0.22, 0.03), mat_grass=m["leaf_moss"], mat_rock=m["karst"], parent=env)
    for idx, (tx, ty, tz) in enumerate([(-0.62, 0.40, 0.32), (-0.54, 0.14, 0.24), (0.62, 0.40, 0.34), (0.54, 0.14, 0.24)]):
        create_pine_tree_hd(f"KB_Pine_{idx}", 0.19, 0.08, (tx, ty, tz), m["wood_dark"], m["leaf"], parent=env, seed=31 + idx * 5)

    # Nghi Môn Đền Kiếp Bạc + Giếng Ngọc bát giác + Điện thờ chính -> CORE_MAIN
    create_crisp_box("KB_Plaza", (0.88, 0.84, 0.05), (0, 0.06, 0.065), mat=m["stone"], parent=core)
    create_two_sided_vn_gate_hd("KB_NghiMon", 0.72, 0.15, 0.29, arch_count=3, location=(0, -0.26, 0.09), mat_wall=m["old_plaster"], mat_recess=m["dark_void"], mat_trim=m["terracotta_carved"], mat_door=m["wood_red"], parent=core)
    _add_plaque("KB_Plaque", 0.24, 0.068, (0, -0.348, 0.335), m["wood_dark"], m["plq_kiep_bac"], core)
    create_ribbed_vn_roof("KB_GateRoof", width=0.80, depth=0.25, height=0.13, location=(0, -0.26, 0.38), curve_dip=0.24, corner_upturn=0.052, ridge_ratio=0.45, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    # Giếng Ngọc bát giác & đỉnh đồng giữa sân
    create_cylinder("KB_WellRim", 0.075, 0.075, 0.045, 8, (-0.26, -0.02, 0.112), mat=m["ashlar"], parent=core, bevel=0.0)
    create_cylinder("KB_WellWater", 0.058, 0.058, 0.046, 8, (-0.26, -0.02, 0.112), mat=m["water_jade"], parent=core, bevel=0.0)
    create_bronze_incense_burner("KB_Incense", scale=0.88, location=(0, -0.02, 0.09), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)

    create_crisp_box("KB_MainSanctuary", (0.74, 0.36, 0.24), (0, 0.26, 0.21), mat=m["ochre_french"], parent=core)
    for cx in (-0.28, -0.14, 0.0, 0.14, 0.28):
        create_cylinder(f"KB_Col_{cx:.2f}", 0.015, 0.014, 0.22, 8, (cx, 0.075, 0.205), mat=m["wood_red"], parent=core, bevel=0.0)
    create_ribbed_vn_roof("KB_SanctuaryRoof", width=0.86, depth=0.48, height=0.20, location=(0, 0.26, 0.33), curve_dip=0.24, corner_upturn=0.058, ridge_ratio=0.48, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], mat_gold=m["gold"], add_dragons=True, parent=core)
    _export_b2_glb(OUT_LANDMARKS / "hai_phong_l2.glb", max_kb=385.0)


# ---------------------------------------------------------------------------
# 12. HẢI PHÒNG L3 — BÃI CỌC & TƯỢNG ĐÀI BẠCH ĐẰNG GIANG (hai_phong_l3.glb)
# ---------------------------------------------------------------------------
def build_hai_phong_l3():
    """Cảnh tượng đài dựng theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-tuong-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_hai_phong_l3()


# ---------------------------------------------------------------------------
# 13. QUẢNG NINH L1 — BẢO TÀNG QUẢNG NINH · KHỐI THAN ĐÁ (quang_ninh_l1.glb)
# ---------------------------------------------------------------------------
def build_quang_ninh_l1():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_QUANG_NINH_L1", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("CoastalEsplanade", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["stone"], parent=env)
    create_sculpted_wave_sea("HaLongEdgeWater", 1.54, 0.24, thickness=0.052, seg_x=22, seg_y=8, amp=0.005, location=(0, -0.49, 0.0), mat=m["water_sea"], parent=env)
    palm_src = import_sketchfab_prop(
        SF_TROPICAL, target_max_dim=0.28, target_tris=520, location=(-0.64, -0.28, 0.04),
        parent=env, name_prefix="QN_Palm", include_prefixes=("SM_MZRa_Palm_B081",), drop_prefixes=("Circle_BG",), tex_max_dim=160,
    )
    clone_prop_instance(palm_src, "QN_Palm_2", location=(-0.44, -0.32, 0.04), rotation=(0, 0, 1.1), scale=0.88, parent=env)
    clone_prop_instance(palm_src, "QN_Palm_3", location=(0.46, -0.30, 0.04), rotation=(0, 0, 2.3), scale=0.92, parent=env)
    clone_prop_instance(palm_src, "QN_Palm_4", location=(0.64, -0.28, 0.04), rotation=(0, 0, 3.8), scale=0.84, parent=env)

    # Đế đá trắng & 3 khối kính đen Bảo tàng Quảng Ninh -> CORE_MAIN
    create_crisp_box("MuseumPodium", (1.30, 0.66, 0.06), (0, 0.08, 0.07), mat=m["concrete_white"], parent=core)
    create_stepped_stairs("MuseumSteps", 0.36, 0.14, 0.06, steps=3, location=(-0.26, -0.28, 0.04), mat_step=m["stone"], with_walls=False, parent=core)

    # Khối Chính (Bảo Tàng) + Hệ đố nhôm 3D thật 4 mặt + chữ nổi "BẢO TÀNG / QUẢNG NINH"
    create_crisp_box("BlackCoalCube", (0.58, 0.46, 0.50), (-0.26, 0.08, 0.35), mat=m["black_curtain"], parent=core)
    create_crisp_box("CubeRoofTrim", (0.60, 0.48, 0.024), (-0.26, 0.08, 0.606), mat=m["steel"], parent=core)
    for mx in (-0.54, -0.40, -0.26, -0.12, 0.02):
        create_crisp_box(f"EdgeRibB_{mx:.2f}", (0.014, 0.020, 0.50), (mx, 0.312, 0.35), mat=m["steel"], parent=core)
    for mx in (-0.54, 0.02):
        create_crisp_box(f"EdgeRib_{mx:.2f}", (0.020, 0.48, 0.50), (mx, 0.08, 0.35), mat=m["steel"], parent=core)
    for my in (-0.06, 0.08, 0.22):
        create_crisp_box(f"SideRibL_{my:.2f}", (0.018, 0.014, 0.50), (-0.552, my, 0.35), mat=m["steel"], parent=core)
        create_crisp_box(f"SideRibR_{my:.2f}", (0.018, 0.014, 0.50), (0.032, my, 0.35), mat=m["steel"], parent=core)
    for hz in (0.24, 0.36, 0.48):
        create_crisp_box(f"CubeBeltB_{hz:.2f}", (0.59, 0.016, 0.010), (-0.26, 0.312, hz), mat=m["mullion_alu"], parent=core)
        create_crisp_box(f"CubeBeltL_{hz:.2f}", (0.016, 0.47, 0.010), (-0.552, 0.08, hz), mat=m["mullion_alu"], parent=core)
    create_uv_box("MuseumSignFacade", (0.52, 0.016, 0.28), (-0.26, -0.156, 0.39), mat=m["sign_bao_tang_qn"], parent=core)
    create_crisp_box("EntranceCanopy", (0.32, 0.16, 0.020), (-0.26, -0.22, 0.20), mat=m["concrete_white"], parent=core)
    for cx in (-0.39, -0.13):
        create_cylinder(f"CanopyCol_{cx:.2f}", 0.010, 0.010, 0.10, 8, (cx, -0.28, 0.15), mat=m["steel"], parent=core, bevel=0.0)
    create_turned_balustrade("QN_CoastRailL", 0.38, 0.068, 6, location=(-0.50, -0.35, 0.04), mat_rail=m["steel"], mat_baluster=m["mullion_alu"], parent=env)
    create_turned_balustrade("QN_CoastRailR", 0.38, 0.068, 6, location=(0.50, -0.35, 0.04), mat_rail=m["steel"], mat_baluster=m["mullion_alu"], parent=env)
    create_bronze_incense_burner("QN_Sculpture", scale=0.60, location=(0.38, -0.24, 0.10), mat_bronze=m["steel"], mat_stone=m["stone_dark"], parent=core)

    # Khối trưng bày Hội thảo (giữa sau) & Cầu kính trên cao nối sang Thư viện
    create_crisp_box("ConfCube", (0.24, 0.30, 0.36), (0.14, 0.22, 0.28), mat=m["black_curtain"], parent=core)
    for cx in (0.04, 0.14, 0.24):
        create_crisp_box(f"ConfRib_{cx:.2f}", (0.012, 0.312, 0.36), (cx, 0.22, 0.28), mat=m["steel"], parent=core)
    create_crisp_box("GlassSkyBridge", (0.34, 0.13, 0.10), (0.16, 0.04, 0.39), mat=m["terminal_glass"], parent=core)
    for bx in (0.05, 0.16, 0.27):
        create_crisp_box(f"BridgeRib_{bx:.2f}", (0.012, 0.14, 0.11), (bx, 0.04, 0.39), mat=m["steel"], parent=core)

    create_crisp_box("LibraryCube", (0.42, 0.42, 0.42), (0.40, 0.08, 0.31), mat=m["black_curtain"], parent=core)
    create_crisp_box("LibraryRoofTrim", (0.44, 0.44, 0.022), (0.40, 0.08, 0.526), mat=m["steel"], parent=core)
    for ix in (-0.18, -0.09, 0.0, 0.09, 0.18):
        create_crisp_box(f"LibFinF_{ix:.2f}", (0.014, 0.020, 0.40), (0.40 + ix, -0.138, 0.31), mat=m["steel"], parent=core)
        create_crisp_box(f"LibFinB_{ix:.2f}", (0.014, 0.020, 0.40), (0.40 + ix, 0.298, 0.31), mat=m["steel"], parent=core)
    for iy in (-0.08, 0.08, 0.22):
        create_crisp_box(f"LibFinR_{iy:.2f}", (0.018, 0.014, 0.40), (0.618, iy, 0.31), mat=m["steel"], parent=core)
    for hz in (0.24, 0.38):
        create_crisp_box(f"LibBelt_{hz:.2f}", (0.436, 0.436, 0.010), (0.40, 0.08, hz), mat=m["mullion_alu"], parent=core)

    # Khối Than Đá Khổng Lồ trưng bày trước sân (Rock01 override vật liệu than đá anthracite bóng!)
    import_sketchfab_prop(
        SF_ROCKS_PACK, target_max_dim=0.25, target_tris=1800, location=(0.14, -0.22, 0.10),
        parent=core, name_prefix="CoalBoulder", include_prefixes=("Rock01",), override_mat=m["coal_anthracite"],
    )
    create_crisp_box("CoalDisplayPed", (0.22, 0.18, 0.03), (0.14, -0.22, 0.095), mat=m["stone_dark"], parent=core)
    # 2 cây cọ biển Sculpted bổ sung cạnh lối đi để tăng chi tiết thật không bị clone miss trong audit_glb
    create_pine_tree_hd("QN_SeaPineL", 0.20, 0.075, (-0.64, 0.38, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=31)
    create_pine_tree_hd("QN_SeaPineR", 0.20, 0.075, (0.64, 0.38, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=37)
    _export_b2_glb(OUT_LANDMARKS / "quang_ninh_l1.glb", max_kb=385.0)


# ---------------------------------------------------------------------------
# 14. QUẢNG NINH L2 — CHÙA ĐỒNG YÊN TỬ (quang_ninh_l2.glb)
# ---------------------------------------------------------------------------
def build_quang_ninh_l2():
    """Cảnh dựng lại theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-9-khoi-nui-da-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_quang_ninh_l2()


# ---------------------------------------------------------------------------
# 15. QUẢNG NINH L3 — HÒN TRỐNG MÁI & DU THUYỀN HẠ LONG (quang_ninh_l3.glb)
# ---------------------------------------------------------------------------
def build_quang_ninh_l3():
    """Cảnh dựng lại theo ảnh thật 22/12/2026 nằm ở build_statue_scenes.py; hàm cũ lưu ở archive/2026-12-22-4-khoi-cu/."""
    from build_statue_scenes import build_quang_ninh_l3 as build_scene
    return build_scene()


# ---------------------------------------------------------------------------
# 16. NINH BÌNH L1 — THÁP PHỔ MINH (ninh_binh_l1.glb)
# ---------------------------------------------------------------------------
def build_ninh_binh_l1():
    import build_statue_scenes as S

    m, core, env = S.begin("ninh_binh_l1")
    weathered_stone = S.mat9("pm_weathered", (0.42, 0.41, 0.38), 0.90)
    dark_grey_tier = S.mat9("pm_dark_tier", (0.28, 0.27, 0.26), 0.92)
    dark_eave = S.mat9("pm_dark_eave", (0.16, 0.16, 0.155), 0.90)
    rail_grey = S.mat9("pm_rail", (0.54, 0.53, 0.50), 0.86)
    yard_grey = S.mat9("pm_yard", (0.46, 0.42, 0.38), 0.90)

    create_crisp_box("PhoMinhGarden", (1.48, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("BrickCourtyard", (1.02, 0.98, 0.028), (0, 0.02, 0.050), mat=yard_grey, parent=env)
    for k, (px, py, ph) in enumerate(((-0.34, -0.34, 0.28), (0.34, -0.34, 0.28), (-0.36, -0.10, 0.26), (0.36, -0.10, 0.26))):
        S.create_palm(f"PM_Palm_{k}", ph, (px, py, 0.064), m["wood_dark"], m["leaf"], env, seed=450 + k, fronds=7)
    create_bronze_incense_burner("PM_Incense", scale=0.72, location=(0, -0.38, 0.064), mat_bronze=m["bronze"], mat_stone=rail_grey, parent=env)
    for idx, (tx, ty) in enumerate(((-0.56, 0.40), (0.56, 0.40), (-0.56, -0.34), (0.56, -0.34))):
        S.bushy_tree(f"PM_Tree_{idx}", 0.24, 0.115, (tx, ty, 0.040), m, env, seed=47 + idx * 9, leaf=m["leaf_moss"] if idx % 2 else m["leaf"])

    # Hàng rào đá xám đầu búp sen bao quanh bệ Tháp Phổ Minh (đúng ảnh ninh_binh_l1/ref_01.jpg!)
    S.railing("PM_StoneRail", [(-0.37, -0.30, 0.064), (0.37, -0.30, 0.064), (0.37, 0.42, 0.064), (-0.37, 0.42, 0.064)], 0.088, rail_grey, core, step=0.14, w=0.014, mids=1, closed=True)
    for cx_p in (-0.37, 0.37):
        for cy_p in (-0.30, 0.42):
            create_crisp_box(f"PM_Post_{cx_p:.2f}_{cy_p:.2f}", (0.036, 0.036, 0.12), (cx_p, cy_p, 0.124), mat=rail_grey, parent=core)

    # Bệ đá xanh thời Trần + Tầng 1 đá khối xám + 13 tầng xám sẫm mái cong + ô cửa nhỏ mỗi mặt
    create_crisp_box("LotusStoneBase0", (0.64, 0.64, 0.068), (0, 0.06, 0.094), mat=weathered_stone, parent=core)
    create_crisp_box("LotusStoneBase1", (0.52, 0.52, 0.060), (0, 0.06, 0.158), mat=dark_eave, parent=core)
    create_crisp_box("StoneGroundTier", (0.38, 0.38, 0.140), (0, 0.06, 0.258), mat=weathered_stone, parent=core)
    for side in range(4):
        yaw = side * math.pi * 0.5
        dx = math.sin(yaw) * 0.194
        dy = -math.cos(yaw) * 0.194
        create_crisp_box(f"PM_GroundArch_{side}", (0.095, 0.016, 0.105), (dx, 0.06 + dy, 0.240), rotation=(0, 0, yaw), mat=m["dark_void"], parent=core)
    create_vn_stupa_tier_roof("PM_StoneRoof", 0.22, 0.35, 0.030, sides=4, upturn=0.016, thickness=0.012, location=(0, 0.06, 0.326), rot_z=math.pi * 0.25, mat_roof=dark_eave, mat_ridge=rail_grey, parent=core)

    cur_z = 0.345
    for st in range(13):
        t = st / 13.0
        w = 0.305 * (1.0 - 0.64 * t)
        sh = 0.068 * (1.02 - 0.24 * t)
        bh = sh * 0.72
        tier_mat = weathered_stone if st % 3 == 0 else dark_grey_tier
        create_crisp_box(f"PM_Tier_{st}", (w, w, bh), (0, 0.06, cur_z + bh * 0.5), mat=tier_mat, parent=core)
        # Hai ô cửa nhỏ tối màu trên 4 mặt các tầng dưới, thu về 1 ô ở tầng cao (bám ref_01)
        win_offs = (-w * 0.22, w * 0.22) if st < 9 else (0.0,)
        for ox in win_offs:
            for side in range(4):
                yaw = side * math.pi * 0.5
                wx = math.cos(yaw) * ox + math.sin(yaw) * (w * 0.506)
                wy = math.sin(yaw) * ox - math.cos(yaw) * (w * 0.506)
                create_crisp_box(f"PM_Win_{st}_{side}_{ox:.2f}", (w * 0.16, 0.008, bh * 0.56), (wx, 0.06 + wy, cur_z + bh * 0.48), rotation=(0, 0, yaw), mat=m["dark_void"], parent=core)
        create_vn_stupa_tier_roof(
            f"PM_Eave_{st}", w * 0.57, w * 0.88, sh * 0.30, sides=4,
            upturn=0.011 * (1.0 - 0.4 * t), thickness=0.008,
            location=(0, 0.06, cur_z + bh - 0.003), rot_z=math.pi * 0.25,
            mat_roof=dark_eave, mat_ridge=dark_grey_tier, parent=core,
        )
        cur_z += sh

    create_cylinder("PM_LotusBud", 0.042, 0.015, 0.065, 10, (0, 0.06, cur_z + 0.030), mat=dark_grey_tier, parent=core, bevel=0.0)
    create_cylinder("PM_Spire", 0.017, 0.004, 0.084, 8, (0, 0.06, cur_z + 0.100), mat=dark_grey_tier, parent=core, bevel=0.0)
    return S.finish("ninh_binh_l1")


# ---------------------------------------------------------------------------
# 17. NINH BÌNH L2 — BẢO THÁP 13 TẦNG CHÙA BÁI ĐÍNH (ninh_binh_l2.glb)
# ---------------------------------------------------------------------------
def build_ninh_binh_l2():
    clear_scene()
    m = batch2_hd_mats()
    root = create_empty("ROOT_NINH_BINH_L2", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    create_crisp_box("BaiDinhPark", (1.50, 1.24, 0.04), (0, 0, 0.02), mat=m["grass"], parent=env)
    create_crisp_box("BaiDinhLawn", (1.16, 0.96, 0.03), (0, 0.02, 0.05), mat=m["ashlar"], parent=env)
    for idx, (tx, ty) in enumerate([(-0.59, 0.42), (0.59, 0.42), (-0.57, -0.36), (0.57, -0.36)]):
        _create_b2_tree(f"BD_Bodhi_{idx}", 0.24, 0.115, (tx, ty, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=61 + idx * 7)

    # Nền đá granite trắng rộng có lan can con tiện trắng 4 mặt -> CORE_MAIN
    create_crisp_box("BD_Terrace0", (0.86, 0.80, 0.068), (0, 0.04, 0.084), mat=m["ashlar"], parent=core)
    create_crisp_box("BD_Terrace1", (0.70, 0.66, 0.06), (0, 0.04, 0.148), mat=m["concrete_white"], parent=core)
    create_stepped_stairs("BD_FrontSteps", 0.26, 0.18, 0.10, steps=4, location=(0, -0.40, 0.05), mat_step=m["stone"], with_walls=True, parent=core)
    for sx in (-1, 1):
        create_turned_balustrade(f"BD_RailF_{sx}", 0.24, 0.072, 4, location=(sx * 0.27, -0.32, 0.118), mat_rail=m["concrete_white"], mat_baluster=m["concrete_white"], parent=core)
        create_turned_balustrade(f"BD_RailS_{sx}", 0.62, 0.072, 6, location=(sx * 0.39, 0.04, 0.118), rotation=(0, 0, math.pi * 0.5), mat_rail=m["concrete_white"], mat_baluster=m["concrete_white"], parent=core)
        create_bronze_incense_burner(f"BD_Inc_{sx}", scale=0.62, location=(sx * 0.24, -0.22, 0.178), mat_bronze=m["bronze"], mat_stone=m["stone"], parent=core)

    # Bảo Tháp Lục Giác 13 tầng thân gạch đất nung + mái đồng cong vểnh 6 góc
    create_cylinder("BD_HexPlinth", 0.33, 0.30, 0.06, 6, (0, 0.04, 0.208), mat=m["stone"], parent=core, bevel=0.0)
    cur_z = 0.238
    stories = 13
    avail_h = 0.96
    sh = avail_h / stories
    for st in range(stories):
        t = st / stories
        r = 0.26 * (1.0 - 0.56 * t)
        bh = sh * 0.72
        create_cylinder(f"BD_S{st}", r, r * 0.94, bh, 6, (0, 0.04, cur_z + bh * 0.5), mat=m["terracotta_carved"], parent=core, bevel=0.0)
        if st == 0:
            create_crisp_box("BD_MainDoor", (0.09, 0.04, bh * 0.80), (0, 0.04 - r * 0.92, cur_z + bh * 0.40), mat=m["dark_void"], parent=core)
        create_vn_stupa_tier_roof(
            f"BD_R{st}", r * 0.86, r * 1.24, sh * 0.32, sides=6,
            upturn=0.015 * (1.0 - 0.35 * t), thickness=0.008,
            location=(0, 0.04, cur_z + bh - 0.003), rot_z=0.0,
            mat_roof=m["bronze"], mat_ridge=m["gold"], parent=core,
        )
        cur_z += sh

    create_cylinder("BD_SpireBase", 0.056, 0.032, 0.048, 10, (0, 0.04, cur_z + 0.022), mat=m["gold"], parent=core, bevel=0.0)
    create_cylinder("BD_SpireMid", 0.030, 0.012, 0.072, 10, (0, 0.04, cur_z + 0.080), mat=m["gold"], parent=core, bevel=0.0)
    create_cylinder("BD_SpireTip", 0.010, 0.003, 0.058, 8, (0, 0.04, cur_z + 0.145), mat=m["gold"], parent=core, bevel=0.0)
    _export_b2_glb(OUT_LANDMARKS / "ninh_binh_l2.glb", max_kb=385.0)


# ---------------------------------------------------------------------------
# 18. NINH BÌNH L3 — HÀNH CUNG VŨ LÂM & NÚI ĐÁ TRÀNG AN (ninh_binh_l3.glb)
# ---------------------------------------------------------------------------
def build_ninh_binh_l3():
    """Cảnh dựng lại theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-9-khoi-nui-da-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_ninh_binh_l3()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build Batch 2 High-Detail (18 Northern Delta & Midlands Landmarks)")
    parser.add_argument("--only", default="", help="Comma-separated IDs")
    args = parser.parse_args(argv)
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    builders = [
        ("phu_tho_l1", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "phu_tho_l1")),
        ("phu_tho_l2", build_phu_tho_l2),
        ("phu_tho_l3", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "phu_tho_l3")),
        ("bac_ninh_l1", lambda: _delegate_scene("build_arch_scenes_m1_d4", "ARCH_M1_D4_SCENES", "bac_ninh_l1")),
        ("bac_ninh_l2", build_bac_ninh_l2),
        ("bac_ninh_l3", build_bac_ninh_l3),
        ("hung_yen_l1", lambda: _delegate_scene("build_arch_scenes_m1_d3", "ARCH_M1_D3_SCENES", "hung_yen_l1")),
        ("hung_yen_l2", build_hung_yen_l2),
        ("hung_yen_l3", build_hung_yen_l3),
        ("hai_phong_l1", build_hai_phong_l1),
        ("hai_phong_l2", lambda: _delegate_scene("build_arch_scenes_m1_d3", "ARCH_M1_D3_SCENES", "hai_phong_l2")),
        ("hai_phong_l3", build_hai_phong_l3),
        ("quang_ninh_l1", build_quang_ninh_l1),
        ("quang_ninh_l2", build_quang_ninh_l2),
        ("quang_ninh_l3", build_quang_ninh_l3),
        ("ninh_binh_l1", build_ninh_binh_l1),
        ("ninh_binh_l2", lambda: _delegate_scene("build_arch_scenes_m2", "ARCH_M2_SCENES", "ninh_binh_l2")),
        ("ninh_binh_l3", build_ninh_binh_l3),
    ]
    ran = []
    for bid, fn in builders:
        if only and bid not in only:
            continue
        fn()
        ran.append(bid)
    print(f"[build_batch2_hd] Hoàn tất xuất {len(ran)} công trình: {', '.join(ran)}")


if __name__ == "__main__":
    main()
