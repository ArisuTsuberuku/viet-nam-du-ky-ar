"""
Dựng lại 23 khối (tượng đài, núi đá, thác, chùa, cầu, hang) theo ảnh thật (22/12/2026) — thay create_sculpted_figure_group_hd (tượng ghép ống/cầu).

Tượng đã tạc sẵn nằm ở art/statues/<id>.glb (lưới nhẹ + normal map + màu nướng AO, xem scripts/blender/statue_sculpt/README.md).
Tệp này chỉ dựng bệ và cảnh quanh tượng rồi xuất public/models/landmarks/<id>.glb (cuc_dong: public/models/specials/).

Chạy bằng Blender 5.1.2:
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" --python-exit-code 1 -b -P scripts/blender/build_statue_scenes.py            (cả 23)
  ... build_statue_scenes.py -- nghe_an_l2 gia_lai_l2                                                                          (một vài khối)
"""
from __future__ import annotations

import math
import os
import random
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import bpy
import bmesh  # noqa: E402  (sau bpy để chạy được cả với gói pip bpy)
from mathutils import Matrix, Vector

from glb_slim import read_images, slim_glb
from kitbash_vn_arch import TMP_TEX_DIR, create_crisp_arched_wall, create_crisp_box, create_stepped_stairs, create_uv_box, create_waving_flag, generate_pilot_textures_with_system_pil, make_textured_pbr_mat
from kitbash_vn_hd_extra import batch2_hd_mats, create_b2_tree, create_pine_tree_hd, create_sculpted_hillside
from kitbash_vn_highdetail import OUT_LANDMARKS, create_ribbed_vn_roof, create_sculpted_rock_mound, create_sculpted_wave_sea, export_highdetail_glb
from lib_diorama import clear_scene, create_cylinder, create_empty, link_to_parent, make_pbr_mat

STATUE_DIR = THIS_DIR.parent.parent / "art" / "statues"
OUT_DIR = Path(os.environ["STATUE_OUT"]) if os.environ.get("STATUE_OUT") else OUT_LANDMARKS


# ---------------------------------------------------------------------------
# Tiện ích
# ---------------------------------------------------------------------------
def place_sculpted_statue(statue_id: str, scale: float, location=(0, 0, 0), yaw_deg: float = 0.0, parent=None):
    """Đặt tượng đã tạc (đơn vị mét, chân ở z=0, mặt hướng -Y) vào sa bàn. Trả về object tượng."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(STATUE_DIR / f"{statue_id}.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    statue = next(o for o in new if o.type == "MESH")
    world = statue.matrix_world.copy()
    statue.parent = None
    statue.data.transform(world)
    statue.matrix_world = Matrix.Identity(4)
    for o in new:
        if o is not statue:
            bpy.data.objects.remove(o, do_unlink=True)
    statue.data.transform(Matrix.Scale(scale, 4))
    statue.name = f"STATUE_{statue_id.upper()}"
    statue.location = location
    statue.rotation_mode = "XYZ"
    statue.rotation_euler = (0, 0, math.radians(yaw_deg))
    link_to_parent(statue, parent)
    return statue


def begin(landmark_id: str):
    clear_scene()
    if not (TMP_TEX_DIR / "vn_flag_2x3.png").exists():
        generate_pilot_textures_with_system_pil()
    m = batch2_hd_mats()
    for key, tex in (("da_hoc", "tex_da_hoc_thanh_mac"), ("lat_da", "tex_duong_lat_da"), ("co_dai", "tex_co_dai")):
        m[key] = make_textured_pbr_mat(f"MAT_HD_{key.upper()}", STATUE_DIR / f"{tex}.png", roughness=0.94)
    m["stele_van_ly"] = make_textured_pbr_mat("MAT_HD_STELE_VAN_LY", STATUE_DIR / "tex_van_ly_hoang_sa.png", roughness=0.86)
    m.update({
        "granite_red": make_pbr_mat("MAT_HD_GRANITE_RED", (0.50, 0.17, 0.11, 1.0), roughness=0.55),
        "granite_brown": make_pbr_mat("MAT_HD_GRANITE_BROWN", (0.27, 0.12, 0.085, 1.0), roughness=0.50),
        "granite_red_plain": make_pbr_mat("MAT_HD_GRANITE_RED_PLAIN", (0.40, 0.17, 0.12, 1.0), roughness=0.70),
        "flower_yellow": make_pbr_mat("MAT_HD_FLOWER_YELLOW", (0.93, 0.68, 0.12, 1.0), roughness=0.88),
        "white_granite": make_pbr_mat("MAT_HD_WHITE_GRANITE", (0.70, 0.67, 0.60, 1.0), roughness=0.82),
        "sand_wall": make_pbr_mat("MAT_HD_SAND_WALL", (0.66, 0.53, 0.35, 1.0), roughness=0.86),
        "green_slab": make_pbr_mat("MAT_HD_GREEN_SLAB", (0.27, 0.37, 0.31, 1.0), roughness=0.68),
        "copper_bowl": make_pbr_mat("MAT_HD_COPPER_BOWL", (0.46, 0.23, 0.10, 1.0), roughness=0.42, metallic=0.55),
        "gold_tier": make_pbr_mat("MAT_HD_GOLD_TIER", (0.80, 0.52, 0.17, 1.0), roughness=0.45, metallic=0.45),
        "lamp_glow": make_pbr_mat("MAT_HD_LAMP_GLOW", (1.0, 0.80, 0.42, 1.0), roughness=0.5, emission=(1.0, 0.72, 0.30, 1.0), emission_strength=1.6),
        "pool_dark": make_pbr_mat("MAT_HD_POOL_DARK", (0.06, 0.15, 0.22, 1.0), roughness=0.12, metallic=0.10),
        "path_ochre": make_pbr_mat("MAT_HD_PATH_OCHRE", (0.55, 0.41, 0.27, 1.0), roughness=0.90),
        "hedge": make_pbr_mat("MAT_HD_HEDGE", (0.12, 0.29, 0.10, 1.0), roughness=0.92),
        "hedge_red": make_pbr_mat("MAT_HD_HEDGE_RED", (0.42, 0.13, 0.10, 1.0), roughness=0.92),
        "concrete_old": make_pbr_mat("MAT_HD_CONCRETE_OLD", (0.50, 0.49, 0.44, 1.0), roughness=0.92),
        "step_dark": make_pbr_mat("MAT_HD_STEP_DARK", (0.20, 0.135, 0.08, 1.0), roughness=0.92),
        "step_brown": make_pbr_mat("MAT_HD_STEP_BROWN", (0.31, 0.215, 0.125, 1.0), roughness=0.92),
        "old_wall": make_pbr_mat("MAT_HD_OLD_WALL", (0.21, 0.20, 0.18, 1.0), roughness=0.92),
    })
    root = create_empty(f"ROOT_{landmark_id.upper()}", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)
    return m, core, env


def merge_group(group_name: str):
    """Gộp mọi mesh cảnh (trừ tượng) trong nhóm thành 1 mesh nhiều vật liệu, giữ nguyên pháp tuyến góc → ít draw call, file nhẹ."""
    import numpy as np
    grp = bpy.data.objects[group_name]
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    objs, stack = [], list(grp.children)
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type == "MESH" and not o.name.startswith("STATUE_"):
            objs.append(o)
    if not objs:
        return None
    co, no, uv, lv, ls, mi, mats, nv, nl = [], [], [], [], [], [], [], 0, 0
    inv = grp.matrix_world.inverted()
    for o in objs:
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        M = np.array(inv @ o.matrix_world)
        N3 = np.linalg.inv(M[:3, :3]).T
        flip = np.linalg.det(M[:3, :3]) < 0
        c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", c)
        n = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", n)
        l = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", l)
        st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", st)
        k = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", k)
        u = np.zeros(len(me.loops) * 2, np.float32)
        if me.uv_layers.active:
            me.uv_layers.active.data.foreach_get("uv", u)
        n, u = n.reshape(-1, 3) @ N3.T, u.reshape(-1, 2)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        if flip:
            ends = np.r_[st[1:], len(l)]
            for a, b in zip(st, ends):
                l[a:b], n[a:b], u[a:b] = l[a:b][::-1].copy(), n[a:b][::-1].copy(), u[a:b][::-1].copy()
        slot = []
        for ms in o.material_slots:
            if ms.material not in mats:
                mats.append(ms.material)
            slot.append(mats.index(ms.material))
        co.append(c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); no.append(n); uv.append(u); lv.append(l + nv); ls.append(st + nl)
        mi.append(np.array(slot, np.int32)[np.minimum(k, len(slot) - 1)])
        nv += len(co[-1]); nl += len(l)
        ev.to_mesh_clear()
    out = bpy.data.meshes.new(f"{group_name}_MERGED_Mesh")
    out.vertices.add(nv); out.vertices.foreach_set("co", np.concatenate(co).astype(np.float32).ravel())
    out.loops.add(nl); out.loops.foreach_set("vertex_index", np.concatenate(lv))
    starts = np.concatenate(ls)
    out.polygons.add(len(starts)); out.polygons.foreach_set("loop_start", starts)
    for mt in mats:
        out.materials.append(mt)
    out.polygons.foreach_set("material_index", np.concatenate(mi))
    out.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate(uv).ravel())
    out.update(calc_edges=True)
    out.normals_split_custom_set([tuple(v) for v in np.concatenate(no)])
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    stack = [o for o in grp.children_recursive if o.type == "EMPTY" and not any(c.type == "MESH" for c in o.children_recursive)]
    for o in stack:
        bpy.data.objects.remove(o, do_unlink=True)
    r = bpy.data.objects.new(f"{group_name}_MERGED", out)
    link_to_parent(r, grp)
    return r


def finish(landmark_id: str, keep: dict | None = None):
    """Giữ ảnh tượng, hạ ảnh cảnh xuống 256 px để dung lượng dồn cho tượng. keep = {tên ảnh: px} cho ảnh có chữ cần nét hơn."""
    for grp in ("CORE_MAIN", "ENV_SURROUND"):
        merge_group(grp)
    statue_imgs = set()
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.name.startswith("STATUE_"):
            for slot in o.material_slots:
                statue_imgs |= {n.image for n in slot.material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
    for img in bpy.data.images:
        w, h = int(img.size[0]), int(img.size[1])
        if img in statue_imgs or w <= 0 or h <= 0 or max(w, h) <= 256:
            continue
        lim = next((v for name, v in (keep or {}).items() if name in img.name), 256)
        if max(w, h) <= lim:
            continue
        k = lim / max(w, h)
        img.scale(max(32, round(w * k)), max(32, round(h * k)))
        img.pack()
    folder = OUT_DIR if os.environ.get("STATUE_OUT") or not landmark_id.startswith(("cuc_", "sb_")) else OUT_LANDMARKS.parent / "specials"
    out = folder / f"{landmark_id}.glb"
    tris, _ = export_highdetail_glb(out, max_kb=900.0)
    raw = out.read_bytes()  # slim_glb chỉ chạy 1 lần trên bản gốc (UV đã nén không nén lại được)
    kb = slim_glb(out)
    # còn dư dung lượng thì trả lại ảnh tượng gốc (nét hơn bản bị trình xuất nén lại)
    originals, light = {}, read_images(out)
    for part in sorted(STATUE_DIR.glob(f"{landmark_id}*.glb")):     # gồm cả khối phụ, ví dụ lao_cai_l3_phat
        originals.update(read_images(part))
    for pick in (("_n", "_col"), ("_n",)):
        chosen = {k: v for k, v in originals.items() if k.endswith(pick)}
        if chosen and kb + sum(len(v) - len(light.get(k, b"")) for k, v in chosen.items()) / 1024 <= 440:
            out.write_bytes(raw)
            kb = slim_glb(out, images=chosen)
            break
    print(f"[statue_scene] {'OK' if tris <= 12000 and kb <= 445 else 'CHECK'} -> {out.name}: {tris} tris | {kb:.1f} KB")
    return tris, kb


def loft(name: str, sections, mat, parent, location=(0, 0, 0), smooth: bool = False):
    """Khối lăng trụ biến thiên: sections = [(z, [(x, y), ...])] cùng số điểm mỗi tầng (ngược chiều kim đồng hồ)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    rings = [[bm.verts.new((x, y, z)) for x, y in pts] for z, pts in sections]
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = smooth
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        for lp in f.loops:
            c = lp.vert.co
            lp[uv].uv = ((c.y if ax == 0 else c.x) * 2.2, (c.y if ax == 2 else c.z) * 2.2)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = location
    me.materials.append(mat)
    link_to_parent(o, parent)
    return o


def rect(w: float, d: float, x: float = 0.0, y: float = 0.0):
    return [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]


def blob(name: str, r, loc, mat, parent, seg=9, rings=5, squash=1.0):
    """Tán cây cắt tỉa / bụi tròn nhẹ (~70 tam giác)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    for v in bm.verts:
        v.co.z *= squash
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    me.materials.append(mat)
    link_to_parent(o, parent)
    return o


def topiary(name: str, loc, h: float, m: dict, parent, tiers: int = 4, pot: bool = True):
    """Cây cảnh cắt tầng trong chậu."""
    x, y, z = loc
    if pot:
        create_cylinder(f"{name}_Pot", 0.022, 0.030, 0.034, 8, (x, y, z + 0.017), mat=m["granite_red"], parent=parent, bevel=0.0)
        z += 0.034
    create_cylinder(f"{name}_Trunk", 0.007, 0.005, h * 0.9, 5, (x, y, z + h * 0.45), mat=m["wood_dark"], parent=parent, bevel=0.0)
    for k in range(tiers):
        t = k / max(1, tiers - 1)
        blob(f"{name}_T{k}", h * (0.34 - 0.17 * t), (x + 0.012 * math.sin(k * 2.4), y, z + h * (0.26 + 0.70 * t)), m["hedge"] if k % 2 else m["leaf"], parent, squash=0.45)


def lamp(name: str, loc, h: float, m: dict, parent):
    x, y, z = loc
    create_cylinder(f"{name}_Pole", 0.006, 0.004, h, 6, (x, y, z + h / 2), mat=m["steel"], parent=parent, bevel=0.0)
    for s in (-1, 1):
        blob(f"{name}_G{s}", 0.013, (x + s * 0.018, y, z + h), m["lamp_glow"], parent, seg=6, rings=4)


def flag_pole(name: str, loc, h: float, m: dict, parent, w: float = 0.10):
    x, y, z = loc
    create_cylinder(f"{name}_Pole", 0.005, 0.0035, h, 6, (x, y, z + h / 2), mat=m["steel"], parent=parent, bevel=0.0)
    create_waving_flag(f"{name}_Flag", w, w * 0.66, location=(x + 0.004, y, z + h - w * 0.60), mat=m["flag_vn"], parent=parent)


# ---------------------------------------------------------------------------
# 1. NGHỆ AN L2 — Quảng trường Hồ Chí Minh, Vinh
# ---------------------------------------------------------------------------
def build_nghe_an_l2():
    m, core, env = begin("nghe_an_l2")
    create_crisp_box("Square", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    # rừng cây xanh phía sau (núi Chung), không có tường phù điêu
    rng = random.Random(4)
    for k in range(7):
        create_b2_tree(f"Forest_{k}", 0.27 + rng.uniform(-0.03, 0.04), 0.125, (-0.66 + k * 0.22, 0.49 + 0.05 * (k % 2), 0.04), m["wood_dark"], m["leaf_moss"] if k % 2 else m["leaf"], parent=env, seed=11 + k * 5)
    # bậc thềm rất rộng dẫn lên sân tượng
    create_stepped_stairs("Steps", 1.16, 0.34, 0.16, steps=9, location=(0, -0.27, 0.04), mat_step=m["stone"], with_walls=False, with_posts=False, parent=core)
    create_crisp_box("Terrace", (1.30, 0.42, 0.16), (0, 0.11, 0.12), mat=m["stone"], parent=core)
    for s in (-1, 1):
        for k in range(4):
            create_crisp_box(f"StepWall_{s}_{k}", (0.055, 0.10, 0.05 + 0.04 * k), (s * 0.61, -0.40 + k * 0.095, 0.065 + 0.02 * k), mat=m["white_granite"], parent=core)
        for k, x in enumerate((0.25, 0.42, 0.58)):
            topiary(f"Topiary_{s}_{k}", (s * x, 0.12 + 0.03 * k, 0.20), 0.17 - 0.012 * k, m, env, tiers=5 if k != 1 else 3)
        lamp(f"Lamp_{s}", (s * 0.70, -0.30, 0.04), 0.24, m, env)
        create_crisp_box(f"Lawn_{s}", (0.10, 0.46, 0.02), (s * 0.715, -0.02, 0.05), mat=m["grass"], parent=env)
    # khối đá đỏ thấp + bệ granite nhỏ có biển vàng
    create_crisp_box("RedBase", (0.32, 0.26, 0.062), (0, 0.12, 0.231), mat=m["granite_red"], parent=core)
    create_crisp_box("Plinth", (0.235, 0.185, 0.052), (0, 0.12, 0.288), mat=m["white_granite"], parent=core)
    create_crisp_box("Tablet", (0.075, 0.008, 0.030), (0, 0.025, 0.290), mat=m["gold"], parent=core)
    place_sculpted_statue("nghe_an_l2", 0.545, (0, 0.12, 0.318), 0, core)
    # cột cờ nhỏ ở phía trước quảng trường
    create_crisp_box("FlagBase", (0.13, 0.10, 0.018), (-0.40, -0.53, 0.049), mat=m["granite_red"], parent=env)
    flag_pole("Flag", (-0.40, -0.53, 0.058), 0.42, m, env, 0.095)
    for k in range(9):
        if abs(-0.68 + k * 0.17 + 0.40) > 0.07:
            blob(f"FlowerRow_{k}", 0.021, (-0.68 + k * 0.17, -0.47, 0.055), m["poinciana_red"] if k % 3 == 0 else m["hedge"], env, seg=7, rings=4)
    return finish("nghe_an_l2")


# ---------------------------------------------------------------------------
# 2. LAI CHÂU L3 — Tượng đài Bác Hồ với đồng bào các dân tộc Lai Châu
# ---------------------------------------------------------------------------
def build_lai_chau_l3():
    m, core, env = begin("lai_chau_l3")
    stone = make_pbr_mat("MAT_HD_LC_STONE", (0.29, 0.325, 0.35, 1.0), roughness=0.88)
    dark = make_pbr_mat("MAT_HD_LC_STONE_DARK", (0.20, 0.225, 0.245, 1.0), roughness=0.92)
    create_crisp_box("Plaza", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    for s in (-1, 1):
        create_crisp_box(f"Lawn_{s}", (0.26, 1.0, 0.024), (s * 0.63, 0.05, 0.045), mat=m["grass"], parent=env)
        for k in range(3):
            create_b2_tree(f"Tree_{s}_{k}", 0.24, 0.10, (s * (0.62 + 0.04 * (k % 2)), 0.46 - k * 0.36, 0.05), m["wood_dark"], m["leaf"] if k % 2 else m["leaf_moss"], parent=env, seed=31 + k * 7 + s)
    create_stepped_stairs("Steps", 0.72, 0.22, 0.10, steps=5, location=(0, -0.45, 0.04), mat_step=m["stone"], with_walls=False, with_posts=False, parent=core)
    create_crisp_box("Terrace", (1.06, 0.78, 0.10), (0, 0.05, 0.09), mat=m["stone"], parent=core)
    # bệ đá tự nhiên mấp mô
    create_sculpted_rock_mound("RockBase", 0.53, 0.27, 0.115, subdivisions=26, noise_scale=5.0, noise_amp=0.13, seed=8, location=(0, -0.06, 0.135), mat=stone, parent=core, flat_top_ratio=0.80)
    # khối núi đá phía sau: tháp giữa thuôn cao, hai vai thấp dần, khối đá xây nhô ra
    loft("Tower", [(0.12, rect(0.56, 0.24, 0.02, 0.235)), (0.62, rect(0.37, 0.18, 0.03, 0.24)), (1.12, rect(0.215, 0.125, 0.04, 0.245)), (1.16, rect(0.18, 0.11, 0.04, 0.245))], stone, core)
    for s, w0 in ((-1, 0.30), (1, 0.42)):
        x = 0.02 + s * 0.30
        loft(f"Shoulder_{s}", [(0.12, rect(w0, 0.22, x, 0.23)), (0.36, rect(w0 * 0.92, 0.19, x - s * 0.015, 0.235)), (0.52, rect(w0 * 0.62, 0.15, x - s * 0.06, 0.24)), (0.59, rect(w0 * 0.30, 0.12, x - s * 0.10, 0.24))], stone, core)
    # phiến đá xây nhô ngang ở hai mép tháp và vai (cắm sâu vào thân, không hở)
    rng = random.Random(9)
    for k in range(24):
        z = 0.20 + 0.84 * (k + rng.uniform(0.1, 0.9)) / 24
        half = 0.215 - 0.155 * (z - 0.46) if z > 0.54 else 0.43 - 0.62 * max(0.0, z - 0.34)
        s = 1 if k % 2 else -1
        w = rng.uniform(0.09, 0.15)
        create_crisp_box(f"Block_{k}", (w, rng.uniform(0.10, 0.15), rng.uniform(0.028, 0.050)), (0.03 + s * (half - w * 0.26), 0.235 + rng.uniform(-0.03, 0.02), z), rotation=(0, rng.uniform(-0.06, 0.06), rng.uniform(-0.16, 0.16)), mat=dark if k % 3 else stone, parent=core)
    base = bpy.data.objects["RockBase"]
    bpy.context.view_layer.update()
    tops = [c.z for c in (base.matrix_world @ v.co for v in base.data.vertices) if abs(c.x) < 0.40 and -0.16 < c.y < 0.05 and c.z > 0.14]
    print("[lai_chau] mặt đá", min(tops), max(tops))
    place_sculpted_statue("lai_chau_l3", 0.292, (0.0, -0.06, sorted(tops)[len(tops) // 2] - 0.002), 0, core)
    for s in (-1, 1):
        lamp(f"Lamp_{s}", (s * 0.44, -0.50, 0.04), 0.20, m, env)
    return finish("lai_chau_l3")


# ---------------------------------------------------------------------------
# 3. HẢI PHÒNG L3 — Khu di tích Bạch Đằng Giang: Lê Hoàn · Ngô Quyền · Trần Hưng Đạo
# ---------------------------------------------------------------------------
def build_hai_phong_l3():
    m, core, env = begin("hai_phong_l3")
    create_crisp_box("Yard", (1.56, 0.86, 0.06), (0, 0.19, 0.03), mat=m["granite_brown"], parent=env)
    create_sculpted_wave_sea("BachDangRiver", 1.56, 0.40, thickness=0.040, seg_x=22, seg_y=8, amp=0.006, location=(0, -0.42, 0.0), mat=m["water_jade"], parent=env)
    create_crisp_box("Quay", (1.56, 0.035, 0.085), (0, -0.235, 0.0425), mat=m["stone"], parent=env)
    sc = 0.292
    for tag, x, w, h in (("Le", -1.45, 0.30, 0.20), ("Ngo", 0.0, 0.33, 0.20), ("Tran", 1.55, 0.36, 0.20)):
        cx = x * sc
        create_crisp_box(f"{tag}_Foot", (w + 0.05, 0.36, 0.035), (cx, 0.12, 0.077), mat=m["granite_brown"], parent=core)
        create_crisp_box(f"{tag}_Body", (w, 0.31, h - 0.055), (cx, 0.12, 0.095 + (h - 0.055) / 2), mat=m["granite_red_plain"], parent=core)
        create_crisp_box(f"{tag}_Cap", (w + 0.03, 0.34, 0.024), (cx, 0.12, 0.052 + h), mat=m["granite_brown"], parent=core)
        create_crisp_box(f"{tag}_Tablet", (w * 0.66, 0.012, 0.062), (cx, -0.038, 0.170), mat=m["granite_brown"], parent=core)
        create_crisp_box(f"{tag}_Title", (w * 0.52, 0.006, 0.018), (cx, -0.046, 0.174), mat=m["gold"], parent=core)
        create_crisp_box(f"{tag}_Altar", (w * 0.8, 0.07, 0.05), (cx, -0.095, 0.085), mat=m["granite_brown"], parent=core)
        for k in range(3):
            blob(f"{tag}_Flower_{k}", 0.021, (cx + (k - 1) * 0.075, -0.095, 0.122), m["flower_yellow"] if k != 1 else m["poinciana_red"], core, seg=7, rings=4)
    place_sculpted_statue("hai_phong_l3", sc, (0, 0.12, 0.264), 0, core)
    # đèn đá giữa các bệ
    for k, x in enumerate((-0.665, -0.215, 0.225, 0.68)):
        create_cylinder(f"Lantern_{k}_P", 0.020, 0.016, 0.10, 8, (x, -0.13, 0.11), mat=m["granite_brown"], parent=core, bevel=0.0)
        create_crisp_box(f"Lantern_{k}_B", (0.044, 0.044, 0.036), (x, -0.13, 0.178), mat=m["granite_red_plain"], parent=core)
        create_cylinder(f"Lantern_{k}_R", 0.044, 0.004, 0.032, 4, (x, -0.13, 0.212), rotation=(0, 0, math.pi / 4), mat=m["granite_brown"], parent=core, bevel=0.0)
    for k, x in enumerate((-0.66, -0.22, 0.22, 0.68)):
        topiary(f"CloudPine_{k}", (x, 0.47, 0.06), 0.30, m, env, tiers=5, pot=False)
    # bãi cọc gỗ lim nhọn đầu trên sông
    rng = random.Random(1288)
    for k in range(20):
        x, y, h = -0.70 + (k % 10) * 0.155 + rng.uniform(-0.04, 0.04), -0.34 - 0.15 * (k // 10) + rng.uniform(-0.035, 0.035), rng.uniform(0.09, 0.15)
        tilt = (rng.uniform(-0.22, 0.10), rng.uniform(-0.15, 0.15), 0)
        create_cylinder(f"Stake_{k}", 0.0115, 0.0100, h, 6, (x, y, 0.02 + h / 2), rotation=tilt, mat=m["wood_dark"], parent=core, bevel=0.0)
        top = Vector((x, y, 0.02 + h / 2)) + Matrix.Rotation(tilt[1], 3, "Y") @ Matrix.Rotation(tilt[0], 3, "X") @ Vector((0, 0, h / 2 + 0.014))
        create_cylinder(f"StakeTip_{k}", 0.0100, 0.0008, 0.030, 6, tuple(top), rotation=tilt, mat=m["wood_dark"], parent=core, bevel=0.0)
    return finish("hai_phong_l3")


# ---------------------------------------------------------------------------
# 4. GIA LAI L2 — Tượng Hoàng đế Quang Trung & Bảo tàng Quang Trung (Tây Sơn)
# ---------------------------------------------------------------------------
def build_gia_lai_l2():
    m, core, env = begin("gia_lai_l2")
    create_crisp_box("Yard", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    for s in (-1, 1):
        create_crisp_box(f"Lawn_{s}", (0.24, 0.60, 0.026), (s * 0.65, -0.24, 0.045), mat=m["grass"], parent=env)
        loft(f"TallTree_{s}", [(0.05, [(math.cos(a) * 0.10, math.sin(a) * 0.10) for a in [k * math.pi / 5 for k in range(10)]]), (0.24, [(math.cos(a) * 0.125, math.sin(a) * 0.125) for a in [k * math.pi / 5 for k in range(10)]]), (0.44, [(math.cos(a) * 0.085, math.sin(a) * 0.085) for a in [k * math.pi / 5 for k in range(10)]]), (0.58, [(math.cos(a) * 0.02, math.sin(a) * 0.02) for a in [k * math.pi / 5 for k in range(10)]])], m["hedge"], env, (s * 0.655, 0.02, 0), smooth=True)
        for k in range(2):
            create_b2_tree(f"Tree_{s}_{k}", 0.17, 0.075, (s * 0.65, -0.24 - 0.22 * k, 0.05), m["wood_dark"], m["leaf_moss"], parent=env, seed=61 + k * 5 + s)
    # bảo tàng hai tầng mái ngói đỏ cong, bờ nóc trắng
    create_crisp_box("Museum_Base", (1.30, 0.42, 0.045), (0, 0.36, 0.060), mat=m["stone"], parent=core)
    create_crisp_box("Museum_Wall", (1.10, 0.27, 0.16), (0, 0.38, 0.16), mat=m["concrete_white"], parent=core)
    for k in range(9):
        x = -0.52 + k * 0.13
        create_cylinder(f"Museum_Col_{k}", 0.012, 0.012, 0.16, 7, (x, 0.205, 0.16), mat=m["wood_red"], parent=core, bevel=0.0)
        if k < 8:
            create_crisp_box(f"Museum_Door_{k}", (0.075, 0.012, 0.115), (x + 0.065, 0.243, 0.142), mat=m["wood_dark"], parent=core)
    create_ribbed_vn_roof("Museum_Roof1", width=1.34, depth=0.50, height=0.13, location=(0, 0.36, 0.24), curve_dip=0.22, corner_upturn=0.045, ridge_ratio=0.62, tile_ribs_3d=12, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], add_dragons=False, parent=core)
    create_crisp_box("Museum_Upper", (0.46, 0.17, 0.13), (0, 0.38, 0.385), mat=m["concrete_white"], parent=core)
    for k in range(5):
        create_crisp_box(f"Museum_Win_{k}", (0.058, 0.010, 0.060), (-0.17 + k * 0.085, 0.292, 0.405), mat=m["wood_dark"], parent=core)
    create_ribbed_vn_roof("Museum_Roof2", width=0.64, depth=0.33, height=0.13, location=(0, 0.38, 0.45), curve_dip=0.24, corner_upturn=0.048, ridge_ratio=0.52, tile_ribs_3d=10, mat_roof=m["roof_aged"], mat_ridge=m["ridge_white"], mat_wood=m["wood_dark"], add_dragons=False, parent=core)
    # bệ đá đen bóng cao
    create_crisp_box("Ped_Step", (0.46, 0.40, 0.030), (0, -0.17, 0.055), mat=m["stone_dark"], parent=core)
    loft("Ped", [(0.070, rect(0.325, 0.285, 0, -0.17)), (0.430, rect(0.300, 0.265, 0, -0.17))], m["black_granite_polished"], core)
    create_crisp_box("Ped_Cap", (0.325, 0.285, 0.022), (0, -0.17, 0.441), mat=m["black_granite_polished"], parent=core)
    create_uv_box("Ped_Plaque", (0.150, 0.010, 0.115), (0, -0.312, 0.285), mat=m["plq_quang_trung_black"], parent=core)
    place_sculpted_statue("gia_lai_l2", 0.475, (0.0, -0.17, 0.452), 0, core)
    for s in (-1, 1):
        lamp(f"Lamp_{s}", (s * 0.40, -0.42, 0.04), 0.20, m, env)
        for k in range(3):
            blob(f"Flower_{s}_{k}", 0.026, (s * (0.27 + 0.055 * k), -0.33, 0.055), m["flower_yellow"] if k % 2 == 0 else m["poinciana_red"], env, seg=7, rings=4)
    return finish("gia_lai_l2")


# ---------------------------------------------------------------------------
# 5. QUẢNG NGÃI L3 — Tượng đài Hải đội Hoàng Sa kiêm quản Bắc Hải (Lý Sơn)
# ---------------------------------------------------------------------------
def build_quang_ngai_l3():
    m, core, env = begin("quang_ngai_l3")
    create_crisp_box("Yard", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    for s in (-1, 1):
        create_crisp_box(f"Lawn_{s}", (0.30, 0.92, 0.026), (s * 0.61, 0.10, 0.045), mat=m["grass"], parent=env)
        for k in range(3):
            create_b2_tree(f"Tree_{s}_{k}", 0.22, 0.10, (s * 0.63, 0.44 - k * 0.33, 0.05), m["wood_dark"], m["leaf"] if k % 2 else m["leaf_moss"], parent=env, seed=71 + 3 * k + s)
    create_stepped_stairs("Steps", 0.62, 0.20, 0.11, steps=5, location=(0, -0.42, 0.04), mat_step=m["white_granite"], with_walls=False, with_posts=False, parent=core)
    create_crisp_box("Terrace", (0.98, 0.72, 0.11), (0, 0.04, 0.095), mat=m["sand_wall"], parent=core)
    create_crisp_box("StatueBase", (0.80, 0.46, 0.085), (0, 0.01, 0.1925), mat=m["sand_wall"], parent=core)
    # mảng tường cao thuôn, mặt cắt chéo phía sau nhóm tượng
    loft("Slab", [(0.15, rect(0.74, 0.13, 0.01, 0.255)), (1.06, rect(0.54, 0.10, 0.01, 0.262)), (1.16, rect(0.51, 0.095, 0.01, 0.262))], m["sand_wall"], core)
    loft("SlabSide", [(0.15, rect(0.50, 0.10, 0.01, 0.35)), (0.98, rect(0.33, 0.07, 0.01, 0.335))], m["sand_wall"], core)
    for s in (-1, 1):
        create_crisp_box(f"SideStele_{s}", (0.085, 0.040, 0.30), (s * 0.43, 0.16, 0.29), mat=m["sand_wall"], parent=core)
        create_crisp_box(f"SideSteleCap_{s}", (0.105, 0.052, 0.022), (s * 0.43, 0.16, 0.441), mat=m["sand_wall"], parent=core)
    sc = 0.40
    place_sculpted_statue("quang_ngai_l3", sc, (-0.025, 0.02, 0.235), 0, core)
    import json
    hand = json.loads((STATUE_DIR / "quang_ngai_l3.json").read_text(encoding="utf-8"))["hand"]
    hx, hy, hz = (-0.025 + (hand[0] + 0.02) * sc, 0.02 + (hand[1] - 0.02) * sc, 0.235)
    create_uv_box("SteleFace", (0.27 * sc, 0.004, (hand[2] - 0.30) * sc), (hx, hy - 0.047 * sc - 0.001, hz + (hand[2] / 2 + 0.03) * sc), mat=m["stele_van_ly"], parent=core)
    for s in (-1, 1):
        lamp(f"Lamp_{s}", (s * 0.42, -0.48, 0.04), 0.20, m, env)
    return finish("quang_ngai_l3")


# ---------------------------------------------------------------------------
# 6. ĐIỆN BIÊN L3 — Tượng đài Chiến thắng Điện Biên Phủ (đồi D1)
# ---------------------------------------------------------------------------
def build_dien_bien_l3():
    m, core, env = begin("dien_bien_l3")
    create_crisp_box("Yard", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    for s in (-1, 1):
        create_crisp_box(f"Lawn_{s}", (0.16, 1.16, 0.024), (s * 0.69, 0, 0.045), mat=m["grass"], parent=env)
        for k in range(3):
            create_pine_tree_hd(f"Pine_{s}_{k}", 0.24, 0.085, (s * 0.69, 0.42 - k * 0.40, 0.05), m["wood_dark"], m["leaf"], parent=env, seed=41 + k * 7 + s)
        lamp(f"Lamp_{s}", (s * 0.56, -0.44, 0.04), 0.30, m, env)
    # ba tầng bệ đá xanh lục, bồn cây chạy quanh từng tầng
    y = 0.08
    for k, (w, d, z0, h) in enumerate(((1.06, 0.84, 0.04, 0.085), (0.88, 0.67, 0.125, 0.085), (0.70, 0.50, 0.21, 0.095))):
        create_crisp_box(f"Tier_{k}", (w, d, h), (0, y, z0 + h / 2), mat=m["green_slab"], parent=core)
        if k < 2:
            create_crisp_box(f"Planter_{k}", (w - 0.035, d - 0.035, 0.020), (0, y, z0 + h + 0.008), mat=m["hedge"] if k == 0 else m["hedge_red"], parent=core)
    rng = random.Random(7)
    for k in range(14):
        a = k % 7
        blob(f"Bush_{k}", 0.022 + rng.uniform(-0.004, 0.006), (-0.42 + a * 0.14, y - (0.38 if k < 7 else 0.292), 0.140 if k < 7 else 0.224), m["leaf"] if k % 2 else m["hedge"], core, seg=7, rings=4)
    place_sculpted_statue("dien_bien_l3", 0.285, (0.01, y, 0.312), 0, core)
    return finish("dien_bien_l3")


# ---------------------------------------------------------------------------
# 7. ĐỒNG NAI L2 — Tượng đài Chiến thắng Đồng Xoài
# ---------------------------------------------------------------------------
def build_dong_nai_l2():
    m, core, env = begin("dong_nai_l2")
    create_crisp_box("Yard", (1.56, 1.24, 0.04), (0, 0, 0.02), mat=m["ashlar"], parent=env)
    create_cylinder("Disc1", 0.52, 0.52, 0.030, 40, (0, 0.10, 0.055), mat=m["white_granite"], parent=core, bevel=0.0)
    create_cylinder("Disc2", 0.44, 0.44, 0.030, 40, (0, 0.10, 0.085), mat=m["white_granite"], parent=core, bevel=0.0)
    wg = m["white_granite"]

    def octo(w, d, y, c=0.24):
        cx, cy = w * c, d * c
        return [(-w / 2 + cx, y - d / 2), (w / 2 - cx, y - d / 2), (w / 2, y - d / 2 + cy), (w / 2, y + d / 2 - cy), (w / 2 - cx, y + d / 2), (-w / 2 + cx, y + d / 2), (-w / 2, y + d / 2 - cy), (-w / 2, y - d / 2 + cy)]

    # tháp loe chân cong
    secs = []
    for k in range(11):
        t = k / 10
        w = 0.105 + 0.045 * (1 - t) + 0.27 * (1 - t) ** 4.2
        secs.append((0.30 + 0.90 * t, octo(w, w * 0.72, 0.20)))
    secs.append((1.245, octo(0.030, 0.024, 0.20)))
    loft("Tower", secs, wg, core)
    # ba chân đế xoè ra ôm vòm trống phía trước
    for s in (-1, 1):
        loft(f"Leg_{s}", [(0.09, [(s * 0.40, 0.02), (s * 0.40, 0.26), (s * 0.24, 0.30), (s * 0.20, 0.02)][:: 1 if s > 0 else -1]), (0.20, [(s * 0.29, 0.03), (s * 0.29, 0.26), (s * 0.12, 0.29), (s * 0.105, 0.03)][:: 1 if s > 0 else -1]), (0.31, [(s * 0.24, 0.05), (s * 0.24, 0.27), (0.0, 0.29), (0.0, 0.05)][:: 1 if s > 0 else -1])], wg, core)
        loft(f"FrontLeg_{s}", [(0.09, rect(0.085, 0.10, s * 0.150, -0.10)), (0.24, rect(0.075, 0.11, s * 0.090, -0.055)), (0.285, rect(0.13, 0.13, s * 0.065, -0.045))], wg, core)
    create_crisp_box("BackVoid", (0.26, 0.02, 0.19), (0, 0.15, 0.185), mat=m["dark_void"], parent=core)
    loft("Ledge", [(0.275, [(-0.16, -0.12), (0.16, -0.12), (0.30, 0.02), (0.24, 0.26), (-0.24, 0.26), (-0.30, 0.02)]), (0.320, [(-0.20, -0.135), (0.20, -0.135), (0.33, 0.0), (0.25, 0.27), (-0.25, 0.27), (-0.33, 0.0)])], wg, core)
    place_sculpted_statue("dong_nai_l2", 0.180, (0, 0.0, 0.315), 0, core)
    # hai cánh phù điêu
    for s in (-1, 1):
        for k in range(4):
            a0 = 0.10 + k * 0.17
            x, y = s * (0.50 + 0.058 * k), 0.24 - 0.10 * k
            create_crisp_box(f"Wing_{s}_{k}", (0.050, 0.125, 0.125 + 0.012 * k), (x, y, 0.10 + 0.006 * k), rotation=(0, 0, s * (0.35 + 0.12 * k)), mat=wg, parent=core)
            for j in range(2):
                rx, ry = x - s * 0.022, y - 0.030 + 0.055 * j
                h = 0.062 + 0.010 * ((j + k) % 2)
                create_cylinder(f"Relief_{s}_{k}_{j}", 0.017, 0.011, h, 6, (rx, ry, 0.050 + h / 2), rotation=(0.18 * (1 if j else -1), 0, 0), mat=wg, parent=core, bevel=0.0)
                blob(f"ReliefHead_{s}_{k}_{j}", 0.0125, (rx - s * 0.002, ry + (0.006 if j else -0.006), 0.058 + h), wg, core, seg=6, rings=3)
    for k, (x, h) in enumerate(((-0.70, 0.52), (-0.60, 0.48), (0.56, 0.48), (0.64, 0.50), (0.72, 0.52))):
        flag_pole(f"Flag_{k}", (x - (0.09 if x < 0 else 0.03), -0.32 + 0.03 * k, 0.04), h, m, env, 0.085)
    for k, x in enumerate((-0.44, -0.22, 0.22, 0.44)):
        topiary(f"Bonsai_{k}", (x, -0.44 + 0.05 * (k in (0, 3)), 0.04), 0.115, m, env, tiers=3)
    for s in (-1, 1):
        create_crisp_box(f"Lawn_{s}", (0.34, 0.16, 0.022), (s * 0.58, 0.51, 0.045), mat=m["grass"], parent=env)
        create_b2_tree(f"Tree_{s}", 0.24, 0.11, (s * 0.60, 0.50, 0.05), m["wood_dark"], m["leaf"], parent=env, seed=81 + s)
    return finish("dong_nai_l2")


# ---------------------------------------------------------------------------
# 8. TÂY NINH L3 — Tượng Phật Bà Tây Bổ Đà Sơn (đỉnh núi Bà Đen)
# ---------------------------------------------------------------------------
def build_tay_ninh_l3():
    m, core, env = begin("tay_ninh_l3")
    create_crisp_box("Plaza", (1.56, 1.24, 0.030), (0, 0, 0.015), mat=m["ashlar"], parent=env)
    create_cylinder("PoolRim", 0.600, 0.600, 0.030, 48, (0, 0, 0.040), mat=m["stone_dark"], parent=env, bevel=0.0)
    create_cylinder("Pool", 0.585, 0.585, 0.012, 48, (0, 0, 0.056), mat=m["pool_dark"], parent=env, bevel=0.0)
    create_cylinder("BlackDisc", 0.315, 0.345, 0.038, 40, (0, 0, 0.078), mat=m["black_granite_polished"], parent=core, bevel=0.0)
    create_cylinder("GlassHall", 0.235, 0.235, 0.090, 28, (0, 0, 0.140), mat=m["concrete_white"], parent=core, bevel=0.0)
    for k in range(14):
        a = k * math.tau / 14
        create_crisp_box(f"HallGlass_{k}", (0.070, 0.008, 0.062), (0.237 * math.sin(a), -0.237 * math.cos(a), 0.140), rotation=(0, 0, a), mat=m["lamp_glow"] if k % 2 == 0 else m["dark_void"], parent=core)
    create_cylinder("CopperBowl", 0.250, 0.440, 0.075, 48, (0, 0, 0.222), mat=m["copper_bowl"], parent=core, bevel=0.0)
    z = 0.2595
    for k, r in enumerate((0.435, 0.365, 0.300, 0.240, 0.185)):
        h = 0.040
        create_cylinder(f"Tier_{k}", r, r * 0.975, h, 44, (0, 0, z + h / 2), mat=m["gold_tier"], parent=core, bevel=0.0)
        create_cylinder(f"TierGlow_{k}", r * 0.985, r * 0.985, 0.008, 44, (0, 0, z + 0.004), mat=m["lamp_glow"], parent=core, bevel=0.0)
        n = 16 - 2 * k
        for j in range(n):
            a = j * math.tau / n
            create_cylinder(f"Post_{k}_{j}", 0.0055, 0.0030, 0.026, 4, ((r - 0.012) * math.cos(a), (r - 0.012) * math.sin(a), z + h + 0.012), mat=m["gold_tier"], parent=core, bevel=0.0)
        z += h
    # đài sen
    for ring, (cnt, rr, tilt) in enumerate(((16, 0.150, 0.95), (12, 0.118, 0.55))):
        for j in range(cnt):
            a = (j + 0.5 * ring) * math.tau / cnt
            o = blob(f"Lotus_{ring}_{j}", 0.034, (rr * math.cos(a), rr * math.sin(a), z + 0.012 + 0.012 * ring), m["copper_bowl"], core, seg=7, rings=4, squash=0.38)
            o.rotation_euler = (0, -tilt * 0.55, a)
    create_cylinder("LotusCore", 0.128, 0.115, 0.042, 28, (0, 0, z + 0.021), mat=m["copper_bowl"], parent=core, bevel=0.0)
    place_sculpted_statue("tay_ninh_l3", 0.415, (0, 0.012, z + 0.040), 0, core)
    # hai cánh cầu thang có đèn hai bên
    for s in (-1, 1):
        o = create_stepped_stairs(f"WingStair_{s}", 0.13, 0.30, 0.19, steps=8, location=(s * 0.565, 0.10, 0.055), rotation=(0, 0, s * math.pi / 2), mat_step=m["concrete_white"], with_walls=True, with_posts=False, parent=core)
        for k in range(4):
            blob(f"StairLamp_{s}_{k}", 0.012, (s * (0.45 + 0.075 * k), 0.022, 0.285 - 0.047 * k), m["lamp_glow"], core, seg=6, rings=4)
        for k in range(2):
            create_b2_tree(f"Tree_{s}_{k}", 0.17, 0.080, (s * 0.69, 0.50 - 1.0 * k, 0.03), m["wood_dark"], m["leaf_moss"], parent=env, seed=91 + k * 3 + s)
    for k in range(6):
        a = math.radians(-150 + k * 24)
        blob(f"PoolLotus_{k}", 0.026, (0.47 * math.cos(a), 0.47 * math.sin(a), 0.066), m["gold"], env, seg=7, rings=4, squash=0.55)
    return finish("tay_ninh_l3")


# ---------------------------------------------------------------------------
# 9. LẠNG SƠN L2 — Thành nhà Mạc & núi Tô Thị
# ---------------------------------------------------------------------------
def rubble_block(name, outline, thick, mat, parent, location=(0, 0, 0), yaw=0.0, tile=0.27, jitter=0.0035, seed=1, inner=None):
    """Khối tường đá hộc: đa giác (x, z) ngược chiều kim đồng hồ, đẩy dày theo Y, mép hơi gồ ghề, UV theo kích thước thật.
    inner = lỗ hình chữ nhật (x0, x1, z0, z1) xuyên suốt (lỗ châu mai)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    ou, ov = rng.random(), rng.random()

    def ring(pts, y, j):
        return [bm.verts.new((x + rng.uniform(-j, j), y + rng.uniform(-j, j), z + rng.uniform(-j, j))) for x, z in pts]

    pts = []
    for (x0, z0), (x1, z1) in zip(outline, outline[1:] + outline[:1]):   # chia nhỏ cạnh dài để mép không thẳng băng
        n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 0.055))
        pts += [(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n) for k in range(n)]
    h = thick / 2
    F, B = ring(pts, -h, jitter), ring(pts, h, jitter)
    faces = [bm.faces.new((F[k], B[k], B[(k + 1) % len(F)], F[(k + 1) % len(F)])) for k in range(len(F))]
    caps = []
    if inner:
        x0, x1, z0, z1 = inner
        hole = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        hf, hb = ring(hole, -h, 0), ring(hole, h, 0)
        faces += [bm.faces.new((hf[(k + 1) % 4], hb[(k + 1) % 4], hb[k], hf[k])) for k in range(4)]
        for outer, inn in ((F, hf), (B, hb)):
            edges = [bm.edges.get((outer[k], outer[(k + 1) % len(outer)])) for k in range(len(outer))] + [bm.edges.get((inn[k], inn[(k + 1) % 4])) for k in range(4)]
            caps += [f for f in bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)["geom"] if isinstance(f, bmesh.types.BMFace)]
    else:
        caps = [bm.faces.new(F), bm.faces.new(B[::-1])]
        for f in caps:
            f.normal_update()
        caps = bmesh.ops.triangulate(bm, faces=caps, ngon_method="EAR_CLIP")["faces"]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        n = f.normal
        for lp in f.loops:
            c = lp.vert.co
            a, b = (c.x, c.z) if abs(n.y) > 0.6 else ((c.y, c.z) if abs(n.x) > abs(n.z) else (c.x, c.y))
            lp[uv].uv = (a / tile + ou, b / tile + ov)
    me = bpy.data.meshes.new(f"{name}_Mesh"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.data.materials.append(mat); o.location = location; o.rotation_euler = (0, 0, math.radians(yaw))
    link_to_parent(o, parent)
    return o


def height_terrain(name, w, d, fn, mats, parent, nx=24, ny=20, tile=0.42, rock_slope=0.40, tri_uv=False):
    """Địa hình theo hàm độ cao fn(x, y); mặt dốc gán đá, còn lại gán cỏ; có thành bên kín tới z=0. tri_uv: vách dốc chiếu vân theo hướng mặt, không bị kéo dài."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    V = [[bm.verts.new((-w / 2 + w * i / nx, -d / 2 + d * j / ny, fn(-w / 2 + w * i / nx, -d / 2 + d * j / ny))) for j in range(ny + 1)] for i in range(nx + 1)]
    top = [bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1])) for i in range(nx) for j in range(ny)]
    rim = [V[i][0] for i in range(nx + 1)] + [V[nx][j] for j in range(1, ny + 1)] + [V[i][ny] for i in range(nx - 1, -1, -1)] + [V[0][j] for j in range(ny - 1, 0, -1)]
    side_top = [bm.verts.new(v.co) for v in rim]
    low = [bm.verts.new((v.co.x, v.co.y, 0.0)) for v in rim]
    side = [bm.faces.new((low[k], low[(k + 1) % len(rim)], side_top[(k + 1) % len(rim)], side_top[k])) for k in range(len(rim))]
    for f in top:
        f.normal_update(); f.smooth = True
        f.material_index = 1 if f.normal.z < rock_slope else 0
    for f in side:
        f.normal_update(); f.material_index = 2
    for f in bm.faces:
        for lp in f.loops:
            c = lp.vert.co
            lp[uv].uv = (c.x / tile, (c.y + c.z * 0.6) / tile) if f.material_index != 2 else ((c.x + c.y) / tile, c.z / tile)
            if tri_uv and f.material_index != 2 and max(abs(f.normal.x), abs(f.normal.y)) > 0.55:
                lp[uv].uv = ((c.y if abs(f.normal.x) > abs(f.normal.y) else c.x) / tile, c.z / tile)
    me = bpy.data.meshes.new(f"{name}_Mesh"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    for mt in mats:
        o.data.materials.append(mt)
    link_to_parent(o, parent)
    return o


def create_palm(name, height, location, mat_trunk, mat_leaf, parent, seed=1, fronds=9):
    """Cây cau vua cạnh cổng thành (ảnh thật nhìn từ trong thành)."""
    rng = random.Random(seed)
    x, y, z = location
    create_cylinder(f"{name}_Trunk", height * 0.050, height * 0.028, height, 7, (x, y, z + height / 2), mat=mat_trunk, parent=parent, bevel=0.0)
    bm = bmesh.new()
    for k in range(fronds):
        a = 2 * math.pi * k / fronds + rng.uniform(-0.2, 0.2)
        up, L = rng.uniform(0.25, 1.0), height * rng.uniform(0.50, 0.62)
        c, s = math.cos(a), math.sin(a)
        mid, L_, R_ = [], [], []
        for i in range(6):
            t = i / 5
            r, zz = L * t * (1 - 0.18 * t), L * (up * t - (0.55 + up) * t * t)
            wd = L * 0.17 * math.sin(math.pi * min(1, t * 0.92 + 0.08)) + 0.002
            mid.append(bm.verts.new((x + c * r, y + s * r, z + height + zz)))
            L_.append(bm.verts.new((x + c * r - s * wd, y + s * r + c * wd, z + height + zz - wd * 0.7)))
            R_.append(bm.verts.new((x + c * r + s * wd, y + s * r - c * wd, z + height + zz - wd * 0.7)))
        for i in range(5):
            for q in ((mid[i], mid[i + 1], L_[i + 1], L_[i]), (R_[i], R_[i + 1], mid[i + 1], mid[i])):
                bm.faces.new(q)
                bm.faces.new([bm.verts.new(v.co) for v in reversed(q)])
    me = bpy.data.meshes.new(f"{name}_Mesh"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(f"{name}_Fronds", me); o.data.materials.append(mat_leaf)
    link_to_parent(o, parent)


def karst_spikes(name, location, r, h, mat, parent, seed=1, n=4):
    """Cụm đá vôi tai mèo: vài khối lồi nhọn, cạnh sắc (~100 tam giác)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for k in range(n):
        a, d = rng.uniform(0, 6.28), (0 if k == 0 else r * rng.uniform(0.45, 0.85))
        cx, cy, hh, rr = math.cos(a) * d, math.sin(a) * d, h * (1.0 if k == 0 else rng.uniform(0.45, 0.8)), r * (0.62 if k == 0 else rng.uniform(0.35, 0.5))
        lx, ly = rng.uniform(-0.3, 0.3) * rr, rng.uniform(-0.3, 0.3) * rr
        vs = []
        for t, m_ in ((0.0, 1.0), (0.40, 0.92), (0.74, 0.62), (1.0, 0.22)):
            for q in range(6):
                b = q * math.pi / 3 + rng.uniform(-0.35, 0.35)
                w = rr * m_ * rng.uniform(0.72, 1.12)
                vs.append(bm.verts.new((cx + lx * t + math.cos(b) * w, cy + ly * t + math.sin(b) * w, hh * t * rng.uniform(0.9, 1.06) - (0.03 if t == 0 else 0))))
        res = bmesh.ops.convex_hull(bm, input=vs)
        bmesh.ops.delete(bm, geom=[g for g in set(res["geom_interior"]) if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        for lp in f.loops:
            c = lp.vert.co
            lp[uv].uv = ((c.x + c.y) * 2.2, c.z * 2.2)
    me = bpy.data.meshes.new(f"{name}_Mesh"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.data.materials.append(mat); o.location = location
    link_to_parent(o, parent)


def build_lang_son_l2():
    """Mặt trước: nhìn từ ngoài thành, bậc thang có lan can lên cổng vòm. Mặt sau: đường lát đá đổ về cổng. Bên phải: đá Tô Thị trên mỏm núi, dưới chân là ruộng lúa."""
    from mathutils import noise
    m, core, env = begin("lang_son_l2")
    gx, gy, sill = -0.30, 0.02, 0.215            # tâm cổng, độ cao ngưỡng cửa
    sx, sy, sz, sc = 0.41, -0.15, 0.415, 0.315   # chân đá Tô Thị và tỉ lệ
    smooth = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, t)))

    def axis(y):   # trục đường: thấp ở ngoài, tới ngưỡng cổng, rồi thoải lên phía trong thành
        return 0.050 + (sill - 0.050) * max(0.0, min(1.0, (y + 0.60) / 0.55)) + 0.035 * max(0.0, y - 0.06) / 0.56

    def ground(x, y):
        z = axis(y)
        lat = max(0.0, abs(x - gx) - 0.135)
        z += (0.50 if x < gx else 0.20) * lat ** 0.92 * (0.55 + 0.45 * smooth((y + 0.62) / 0.7))
        z += 0.13 * smooth((x - 0.15) / 0.45) * smooth((y - 0.06) / 0.40)                                   # sườn núi sau tượng
        z += 0.05 * math.exp(-(((x - sx) / 0.27) ** 2 + ((y - sy - 0.05) / 0.25) ** 2))                      # gò đỡ mỏm đá
        flat = smooth((x + 0.12) / 0.16) * smooth((-0.36 - y) / 0.13)                                      # ruộng lúa ở góc trước phải
        z = z * (1 - flat) + 0.052 * flat
        if lat > 0:
            z += 0.030 * noise.fractal(Vector((x * 5, y * 5, 2.7)), 0.9, 2.0, 3) * min(1.0, lat * 9) * (1 - flat)
        return max(0.045, z - (0.012 if lat == 0 else 0.0))

    height_terrain("Terrain", 1.56, 1.24, ground, (m["co_dai"], m["karst"], m["leaf_moss"]), env)

    # ruộng lúa: các thửa xanh vàng ngăn bằng bờ
    for k, (x0, x1, y0, y1) in enumerate(((0.06, 0.25, -0.60, -0.50), (0.27, 0.50, -0.60, -0.52), (0.52, 0.76, -0.60, -0.50))):
        create_crisp_box(f"Paddy_{k}", (x1 - x0, y1 - y0, 0.008), ((x0 + x1) / 2, (y0 + y1) / 2, 0.056), mat=m["leaf"] if k % 2 else m["grass"], parent=env)

    # --- bậc thang ngoài thành và lan can bê tông có trụ nghiêng
    n, y0, y1, half = 11, -0.605, gy - 0.045, 0.092
    for k in range(n):
        a, b = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
        z = 0.052 + (sill - 0.052) * (k + 1) / n
        create_crisp_box(f"Step_{k}", (half * 2, b - a + 0.004, 0.030), (gx, (a + b) / 2, z - 0.015), mat=m["step_brown"] if k % 2 else m["step_dark"], parent=core)
    run, rise = y1 - y0, sill - 0.052
    ang = math.atan2(rise, run)
    L = math.hypot(run, rise)
    for s in (-1, 1):
        x = gx + s * (half + 0.012)
        cy, cz = (y0 + y1) / 2, 0.052 + rise / 2
        create_crisp_box(f"String_{s}", (0.024, L, 0.040), (x, cy, cz + 0.004), rotation=(ang, 0, 0), mat=m["concrete_old"], parent=core)
        create_crisp_box(f"Rail_{s}", (0.026, L, 0.016), (x, cy, cz + 0.082), rotation=(ang, 0, 0), mat=m["concrete_old"], parent=core)
        for k in range(9):
            t = (k + 0.4) / 9
            create_crisp_box(f"Post_{s}_{k}", (0.017, 0.017, 0.070), (x, y0 + run * t, 0.052 + rise * t + 0.048), rotation=(-0.22, 0, 0), mat=m["concrete_old"], parent=core)

    # --- đường lát đá trong thành (mặt sau) và hai bờ
    for k in range(7):
        a = gy + 0.045 + k * 0.080
        create_uv_box(f"Path_{k}", (0.170 + 0.010 * k, 0.084, 0.024), (gx, a + 0.040, axis(a + 0.04) + 0.002), mat=m["lat_da"], parent=core, uv_scale=(0.9, 0.42))
    for s in (-1, 1):
        create_crisp_box(f"InnerKerb_{s}", (0.022, 0.560, 0.046), (gx + s * 0.118, gy + 0.325, axis(gy + 0.325) + 0.014), rotation=(math.atan2(0.035, 0.56), 0, -s * 0.060), mat=m["granite_brown"], parent=core)

    # --- cổng vòm và tường thành đá hộc
    wall, th = m["da_hoc"], 0.082
    r, spring, top = 0.050, 0.108, 0.222          # bán kính vòm, chân vòm, mặt tường (tính từ ngưỡng cửa)
    arch = [(r * math.cos(math.radians(a)), spring + r * 1.05 * math.sin(math.radians(a))) for a in range(0, 181, 20)]
    outline = [(-0.150, -0.05), (-r, -0.05)] + arch[::-1] + [(r, -0.05), (0.150, -0.05), (0.150, top), (-0.150, top)]
    rubble_block("Gate", outline, th, wall, core, (gx, gy, sill), seed=3)
    rubble_block("GateMerlon", [(-0.083, 0), (0.083, 0), (0.080, 0.108), (0.030, 0.112), (-0.081, 0.114)], th, wall, core, (gx, gy, sill + top - 0.004), seed=5, inner=(-0.008, 0.008, 0.048, 0.090))
    # tường hai cánh: mỗi đoạn (điểm đầu, điểm cuối, cao đầu, cao cuối, có ụ bắn hay không); leo theo sườn núi
    legs = (
        ((-0.150, 0.0), (-0.315, 0.012), top, top, True), ((-0.315, 0.012), (-0.480, 0.085), top + 0.020, top + 0.110, False),
        ((0.150, 0.0), (0.315, 0.030), top, top, True), ((0.315, 0.030), (0.470, 0.120), top, top + 0.010, True),
        ((0.470, 0.120), (0.640, 0.250), top + 0.015, top + 0.050, True), ((0.640, 0.250), (0.850, 0.370), top + 0.060, top + 0.135, False), ((0.850, 0.370), (1.050, 0.440), top + 0.135, top + 0.190, False),
    )
    for k, (p, q, h0, h1, merlon) in enumerate(legs):
        dx, dy = q[0] - p[0], q[1] - p[1]
        ln, yaw = math.hypot(dx, dy) + 0.012, math.degrees(math.atan2(dy, dx))
        if dx < 0:
            p, q, h0, h1, yaw = q, p, h1, h0, yaw + 180
        cx, cy = gx + (p[0] + q[0]) / 2, gy + (p[1] + q[1]) / 2
        g0, g1 = ground(gx + p[0], gy + p[1]) - 0.06 - sill, ground(gx + q[0], gy + q[1]) - 0.06 - sill
        rubble_block(f"Wall_{k}", [(-ln / 2, g0), (ln / 2, g1), (ln / 2, h1), (-ln / 2, h0)], th * 0.95, wall, core, (cx, cy, sill), yaw, seed=20 + k)
        if merlon:
            hm = (h0 + h1) / 2 - 0.012 - abs(h1 - h0) * 0.18
            rubble_block(f"Merlon_{k}", [(-0.063, 0), (0.063, 0), (0.060, 0.106), (-0.061, 0.112)], th * 0.95, wall, core, (cx, cy, sill + hm), yaw, seed=40 + k, inner=(-0.008, 0.008, 0.046, 0.086))

    # --- đá Nàng Tô Thị bồng con trên mỏm núi đá vôi
    place_sculpted_statue("lang_son_l2", sc, (sx, sy, sz), 0, core)
    for k, (x, y, r_, h, n_) in enumerate(((-0.66, 0.44, 0.13, 0.20, 5), (0.62, 0.50, 0.14, 0.20, 5), (0.68, 0.16, 0.08, 0.13, 4), (0.09, -0.10, 0.07, 0.10, 4), (0.70, -0.20, 0.07, 0.14, 4))):
        karst_spikes(f"Karst_{k}", (x, y, ground(x, y) - 0.01), r_, h, m["karst"], env, seed=31 + k * 7, n=n_)

    # --- cây: cau vua trong thành, cây ven bậc thang, bụi trên sườn
    create_palm("Palm", 0.30, (gx + 0.165, gy + 0.235, ground(gx + 0.165, gy + 0.235) - 0.01), m["wood_dark"], m["leaf"], env, seed=4)
    for k, (tx, ty, h) in enumerate(((-0.52, -0.42, 0.17), (-0.08, -0.36, 0.13), (0.05, 0.42, 0.17))):
        create_b2_tree(f"Bush_{k}", h, h * 0.52, (tx, ty, ground(tx, ty) - 0.012), m["wood_dark"], m["leaf_moss"] if k % 2 else m["leaf"], parent=env, seed=101 + k * 3)
    return finish("lang_son_l2")


# ---------------------------------------------------------------------------
# 10. PHÚ THỌ L2 — Tượng đài Bác Hồ trên đồi Ông Tượng & đập thuỷ điện Hoà Bình (dựng lại theo 2 ảnh thật Linh gửi 22/12/2026)
# ---------------------------------------------------------------------------
def quads(name, faces, mat, parent, smooth=False):
    """faces = [(4 điểm, 4 uv hoặc None)] → 1 mesh."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for pts, uvs in faces:
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        f.smooth = smooth
        for lp, t in zip(f.loops, uvs or ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uv].uv = t
    if smooth:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name + "_Mesh"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    link_to_parent(o, parent)
    return o


def bushy_tree(name, h, r, loc, m, parent, seed=1, leaf=None):
    """Cây rừng tán liền khối, mặt tán gồ ghề (~140 tam giác)."""
    rng = random.Random(seed)
    x, y, z = loc
    create_cylinder(f"{name}_Trunk", r * 0.13, r * 0.08, h * 0.55, 4, (x, y, z + h * 0.27), mat=m["wood_dark"], parent=parent, bevel=0.0)
    bm = bmesh.new()
    for k in range(3):
        a, q = k * 2.1 + rng.uniform(-0.4, 0.4), 0.0 if k == 0 else r * rng.uniform(0.42, 0.58)
        rr = r * (0.82 if k == 0 else rng.uniform(0.50, 0.66))
        c = Vector((x + q * math.cos(a), y + q * math.sin(a), z + h * (0.66 if k == 0 else rng.uniform(0.34, 0.56))))
        seg, rg = (7, 5) if k == 0 else (6, 4)
        g = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rg, radius=rr)
        for v in g["verts"]:
            v.co = Vector((v.co.x * rng.uniform(0.74, 1.24), v.co.y * rng.uniform(0.74, 1.24), v.co.z * rng.uniform(0.70, 1.12))) + c
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        f.smooth = True
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x * 5 + lp.vert.co.y * 3, lp.vert.co.z * 6)
    me = bpy.data.meshes.new(f"{name}_Canopy_Mesh"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(f"{name}_Canopy", me)
    me.materials.append(leaf or m["leaf"])
    link_to_parent(o, parent)
    return o


def build_phu_tho_l2():
    m, core, env = begin("phu_tho_l2")
    for key, tex, ro in (("mai_dap", "mai_dap", 0.95), ("be_tong", "be_tong", 0.92), ("mang_tran", "mang_tran", 0.80), ("san_tron", "san_tron", 0.85), ("lan_can", "lan_can", 0.80), ("vach_da", "vach_da", 0.95)):
        m[key] = make_textured_pbr_mat(f"MAT_HD_HB_{key.upper()}", STATUE_DIR / f"tex_hb_{tex}.png", roughness=ro)
    river = make_pbr_mat("MAT_HD_HB_RIVER", (0.21, 0.24, 0.20, 1.0), roughness=0.20)
    lake = make_pbr_mat("MAT_HD_HB_LAKE", (0.20, 0.36, 0.38, 1.0), roughness=0.16)
    gate = make_pbr_mat("MAT_HD_HB_GATE", (0.72, 0.12, 0.06, 1.0), roughness=0.55)
    dark = make_pbr_mat("MAT_HD_HB_OUTLET", (0.025, 0.03, 0.035, 1.0), roughness=0.9)
    conc = make_pbr_mat("MAT_HD_HB_CONCRETE", (0.46, 0.45, 0.42, 1.0), roughness=0.92)
    brick = make_pbr_mat("MAT_HD_HB_TERRACE", (0.52, 0.29, 0.20, 1.0), roughness=0.86)
    white = make_pbr_mat("MAT_HD_HB_WHITE", (0.74, 0.72, 0.66, 1.0), roughness=0.78)
    leaf_a = m["leaf_moss"]
    leaf_b = make_pbr_mat("MAT_HD_HB_LEAF_B", (0.13, 0.225, 0.06, 1.0), roughness=0.92)
    crane = make_pbr_mat("MAT_HD_HB_CRANE", (0.78, 0.24, 0.06, 1.0), roughness=0.55)
    ss = lambda t: max(0.0, min(1.0, t)) ** 2 * (3 - 2 * max(0.0, min(1.0, t)))
    top = 0.385                                          # cao độ đỉnh đập
    crest = lambda x: 0.235 + 0.10 * max(0.0, -(x + 0.05)) ** 1.6   # đỉnh đập hơi cong
    sx0, sx1 = 0.185, 0.535                              # đoạn đập tràn bê tông

    # --- sông hạ lưu và hồ thượng lưu
    create_sculpted_wave_sea("Song_Da", 1.56, 0.92, thickness=0.036, seg_x=14, seg_y=8, amp=0.005, location=(0, -0.16, 0), mat=river, parent=env)
    create_crisp_box("Ho_Hoa_Binh", (1.37, 0.36, top - 0.05), (-0.095, 0.44, (top - 0.05) / 2), mat=lake, parent=env)

    # --- mái hạ lưu đập đá đổ: mặt cong dài, có chữ
    toe_y, nx = -0.115, 14
    xs = [-0.78 + (sx0 + 0.78) * i / nx for i in range(nx + 1)]
    face, crest_f = [], []
    for x0, x1 in zip(xs, xs[1:]):
        for t0, t1 in ((0, 0.5), (0.5, 1)):
            P = lambda x, t: (x, (crest(x) - 0.03) + (toe_y - crest(x) + 0.03) * t, top - (top - 0.035) * t)
            U = lambda x, t: ((x + 0.78) / (sx0 + 0.78), 1 - t)
            face.append(((P(x0, t1), P(x1, t1), P(x1, t0), P(x0, t0)), (U(x0, t1), U(x1, t1), U(x1, t0), U(x0, t0))))
        a, b = crest(x0), crest(x1)
        crest_f += [(((x0, a - 0.032, top + 0.004), (x1, b - 0.032, top + 0.004), (x1, b + 0.032, top + 0.004), (x0, a + 0.032, top + 0.004)), None),
                    (((x0, a - 0.032, top - 0.012), (x1, b - 0.032, top - 0.012), (x1, b - 0.032, top + 0.004), (x0, a - 0.032, top + 0.004)), None),
                    (((x1, b + 0.032, top - 0.06), (x0, a + 0.032, top - 0.06), (x0, a + 0.032, top + 0.004), (x1, b + 0.032, top + 0.004)), None)]
    quads("Dap_Mai_Ha_Luu", face, m["mai_dap"], core, smooth=True)
    quads("Dap_Duong_Dinh", crest_f, conc, core)
    quads("Dap_Thanh_Phai", [(((sx0, toe_y, 0), (sx0, crest(sx0) + 0.032, 0), (sx0, crest(sx0) + 0.032, top), (sx0, crest(sx0) - 0.03, top), (sx0, toe_y, 0.035)), ((0, 0), (1, 0), (1, 1), (0.8, 1), (0, 0.1)))], conc, core)
    quads("Dap_Thanh_Ben", [(((-0.78, crest(-0.78) + 0.03, 0), (-0.78, toe_y, 0), (-0.78, toe_y, 0.035), (-0.78, crest(-0.78) - 0.03, top)), None), (((-0.78, crest(-0.78) + 0.03, 0), (-0.78, crest(-0.78) - 0.03, top), (-0.78, crest(-0.78) + 0.032, top), (-0.78, crest(-0.78) + 0.032, 0.0)), None)], m["be_tong"], core)
    for k in range(9):                                   # hàng trụ nhỏ trên đỉnh đập
        x = -0.75 + k * 0.112
        create_crisp_box(f"Tru_Dinh_{k}", (0.010, 0.010, 0.022), (x, crest(x) - 0.026, top + 0.014), mat=dark, parent=core)

    # --- đập tràn bê tông: 6 cửa van đỏ, trụ pin, hàng cửa xả đáy, máng xả loang nâu, hàng mố tiêu năng
    w = sx1 - sx0
    cx = (sx0 + sx1) / 2
    n, bay = 6, (w - 0.075) / 6
    create_crisp_box("Tran_Than_Sau", (w, 0.10, top), (cx, 0.262, top / 2), mat=m["be_tong"], parent=core, uv_scale=(2, 1))
    slope = []
    for k in range(n):
        x0, x1 = sx0 + 0.008 + k * bay, sx0 + 0.008 + (k + 1) * bay
        xm = (x0 + x1) / 2
        slope.append((((x0, 0.105, 0.150), (x1, 0.105, 0.150), (x1, 0.196, 0.300), (x0, 0.196, 0.300)), ((k * 0.3, 0), (k * 0.3 + 0.3, 0), (k * 0.3 + 0.3, 1), (k * 0.3, 1))))
        create_crisp_box(f"Cua_Van_{k}", (bay * 0.80, 0.016, 0.052), (xm, 0.190, 0.322), rotation=(0.20, 0, 0), mat=gate, parent=core)
        create_crisp_box(f"Khe_Van_{k}", (bay * 0.84, 0.010, 0.024), (xm, 0.206, 0.360), mat=dark, parent=core)
        create_crisp_box(f"Cua_Xa_Day_{k}", (bay * 0.70, 0.012, 0.040), (xm, 0.099, 0.118), mat=dark, parent=core)
    quads("Tran_Mat_Doc", slope, m["be_tong"], core)
    create_crisp_box("Tran_Chan", (w, 0.12, 0.150), (cx, 0.160, 0.075), mat=m["be_tong"], parent=core, uv_scale=(2, 0.6))
    for k in range(n + 1):                               # trụ pin hình thang nhô ra trước
        x = sx0 + 0.008 + k * bay
        loft(f"Tru_Pin_{k}", [(0.09, rect(0.011, 0.150, x, 0.150)), (0.20, rect(0.011, 0.120, x, 0.165)), (top - 0.004, rect(0.011, 0.075, x, 0.187))], conc, core)
    create_crisp_box("Tran_Khoi_Dau", (0.060, 0.13, top), (sx1 - 0.032, 0.180, top / 2), mat=m["be_tong"], parent=core)
    create_crisp_box("Tran_Noi_Vai", (0.10, 0.030, top - 0.004), (sx1 + 0.045, 0.245, top / 2), mat=m["be_tong"], parent=core)
    create_crisp_box("Tran_Cau_Dinh", (w + 0.03, 0.110, 0.022), (cx, 0.205, top + 0.006), mat=conc, parent=core)
    apron = []
    prof = [(0.100, 0.098), (0.02, 0.092), (-0.07, 0.074), (-0.155, 0.050)]
    for (y0, z0), (y1, z1), v0, v1 in zip(prof, prof[1:], (0, 0.33, 0.66), (0.33, 0.66, 1)):
        apron.append((((sx0, y1, z1), (sx1 - 0.02, y1, z1), (sx1 - 0.02, y0, z0), (sx0, y0, z0)), ((0, 1 - v1), (1.6, 1 - v1), (1.6, 1 - v0), (0, 1 - v0))))
    quads("Mang_Xa", apron, m["mang_tran"], core, smooth=True)
    create_crisp_box("Mang_Mep", (w - 0.02, 0.022, 0.052), (cx - 0.01, -0.163, 0.026), mat=m["be_tong"], parent=core)
    for k in range(6):
        loft(f"Mo_Tieu_Nang_{k}", [(0.0, rect(0.034, 0.030, sx0 + 0.03 + k * 0.054, -0.187)), (0.058, rect(0.016, 0.012, sx0 + 0.03 + k * 0.054, -0.180))], conc, core)
    loft("Tuong_Dan_Trai", [(0.0, rect(0.016, 0.31, sx0 - 0.004, -0.02)), (0.135, rect(0.012, 0.24, sx0 - 0.004, 0.015))], conc, core)
    loft("Tuong_Dan_Phai", [(0.0, rect(0.030, 0.36, sx1 - 0.004, -0.035)), (0.185, rect(0.016, 0.20, sx1 + 0.004, 0.045))], m["be_tong"], core)
    loft("Tran_Tuong_Trai", [(0.0, rect(0.014, 0.21, sx0 - 0.002, 0.160)), (top, rect(0.012, 0.11, sx0 - 0.002, 0.205))], conc, core)
    # cẩu trục khung cam trên đỉnh tràn
    gx = sx1 - 0.075
    for a in (-1, 1):
        for b in (-1, 1):
            create_crisp_box(f"Cau_Chan_{a}_{b}", (0.009, 0.009, 0.085), (gx + a * 0.028, 0.205 + b * 0.026, top + 0.058), mat=crane, parent=core)
    create_crisp_box("Cau_Dam", (0.074, 0.068, 0.020), (gx, 0.205, top + 0.108), mat=crane, parent=core)
    create_crisp_box("Cau_Cabin", (0.060, 0.056, 0.014), (gx, 0.205, top + 0.125), mat=m["steel"], parent=core)
    create_crisp_box("Cau_Phu", (0.050, 0.044, 0.028), (gx - 0.075, 0.205, top + 0.030), mat=crane, parent=core)

    # --- vai phải: đồi rừng và vách đá trắng lộ sau khi bạt núi
    def right_hill(x, y):
        X, Y = x + 0.65, y + 0.0
        g = 0.30 * ss((X - 0.500) / 0.16) * (0.55 + 0.45 * ss((Y + 0.55) / 0.5)) + 0.30 * ss((X - 0.52) / 0.24) * ss((Y + 0.30) / 0.40)
        bench = 0.045 * math.sin(Y * 9 + X * 4) * ss((X - 0.56) / 0.12)
        return max(0.03, 0.03 + g + bench)
    hill = height_terrain("Vai_Phai", 0.25, 1.23, lambda x, y: right_hill(x, y), (m["leaf_moss"], m["vach_da"], m["vach_da"]), env, nx=7, ny=17, tile=0.34, rock_slope=0.52, tri_uv=True)
    hill.location = (0.65, 0, 0)
    zr = lambda x, y: right_hill(x - 0.65, y)
    # đồi, đảo trong lòng hồ phía sau
    rng = random.Random(21)
    for k, (x, y, a, b, h) in enumerate(((-0.60, 0.545, 0.17, 0.070, 0.15), (-0.16, 0.525, 0.14, 0.075, 0.11), (0.24, 0.55, 0.18, 0.065, 0.17))):
        lean, wob = rng.uniform(-0.35, 0.35), [rng.uniform(0.80, 1.20) for _ in range(12)]
        loft(f"Dao_{k}", [(top - 0.06 + h * z, [(x + a * lean * z + a * r * math.cos(t) * wob[i] * rng.uniform(0.90, 1.10), min(0.618, y + b * r * math.sin(t) * wob[i] * rng.uniform(0.90, 1.10))) for i, t in enumerate(2 * math.pi * i / 12 for i in range(12))]) for z, r in ((0, 1.0), (0.32, 0.86), (0.62, 0.60), (0.86, 0.34), (1.0, 0.12))], m["leaf_moss"], env, smooth=True)

    # --- đồi Ông Tượng: sân tròn trên đỉnh, tường kè, bậc thang rộng đi xuống
    px, py, pr, pz = -0.528, -0.190, 0.245, 0.300
    face_yaw = 34.0                                      # tượng nhìn chếch về lòng sông trước đập
    fa = math.radians(face_yaw)
    fx, fy = math.sin(fa), -math.cos(fa)                 # hướng mặt tượng
    run, z_low = 0.166, 0.150

    def left_hill(x, y):
        X, Y = x - 0.445, y - 0.235
        d = math.hypot(X - px, Y - py)
        e = 0.27 * (1 - ss((d - pr - 0.005) / 0.16))
        along, across = (X - px) * fx + (Y - py) * fy, abs((X - px) * fy * -1 + (Y - py) * fx)
        if along > 0 and across < 0.14:                  # nền dưới bậc thang
            e = min(e, max(0.0, 0.235 - 0.17 * max(0.0, (along - pr + 0.05) / run)))
        rim = min(1.0, (0.78 - abs(X)) / 0.02 + 0.55, (0.62 - abs(Y)) / 0.02 + 0.55)
        return max(0.020, 0.02 + e * rim * 1.035 + 0.012 * math.sin(X * 23) * math.sin(Y * 19) * ss((d - pr - 0.03) / 0.08) * ss(e / 0.04))
    lh = height_terrain("Doi_Ong_Tuong", 0.66, 0.76, left_hill, (m["leaf_moss"], m["leaf_moss"], m["leaf_moss"]), env, nx=15, ny=16, tile=0.24, rock_slope=0.55, tri_uv=True)
    lh.location = (-0.445, -0.235, 0)
    zl = lambda x, y: left_hill(x + 0.445, y + 0.235)

    seg = 40
    ang = [2 * math.pi * i / seg for i in range(seg)]
    ring = lambda r, z: [(px + r * math.cos(t), py + r * math.sin(t), z) for t in ang]
    disc, wall_f, rail = [], [], []
    A_, B_, C_ = ring(pr, pz), ring(pr, pz - 0.085), ring(pr - 0.006, pz + 0.034)
    uvp = lambda p: ((p[0] - px) / (2 * pr) * 0.97 + 0.5, (p[1] - py) / (2 * pr) * 0.97 + 0.5)
    stair_half = 0.092
    for i in range(seg):
        j = (i + 1) % seg
        c0 = (px, py, pz)
        if i % 2 == 0:
            j2 = (i + 2) % seg
            disc.append(((c0, A_[i], A_[j], A_[j2]), (uvp(c0), uvp(A_[i]), uvp(A_[j]), uvp(A_[j2]))))
        wall_f.append(((B_[i], B_[j], A_[j], A_[i]), ((i * 0.34, 0), (i * 0.34 + 0.34, 0), (i * 0.34 + 0.34, 0.45), (i * 0.34, 0.45))))
        t = ang[i] + math.pi / seg
        off = pr * math.sin(t - math.atan2(fy, fx))
        if abs(off) < stair_half and math.cos(t - math.atan2(fy, fx)) > 0:
            continue                                     # chừa lối ra bậc thang
        u0, u1 = (i % 2) * 0.5, (i % 2) * 0.5 + 0.5
        In0, In1 = (C_[i][0], C_[i][1], pz), (C_[j][0], C_[j][1], pz)
        O0, O1 = (A_[i][0], A_[i][1], pz + 0.034), (A_[j][0], A_[j][1], pz + 0.034)
        rail += [((A_[i], A_[j], O1, O0), ((u0, 0), (u1, 0), (u1, 1), (u0, 1))), ((In1, In0, C_[i], C_[j]), ((u1, 0), (u0, 0), (u0, 1), (u1, 1))), ((O0, O1, C_[j], C_[i]), ((u0, 0.93), (u1, 0.93), (u1, 1), (u0, 1)))]
    quads("San_Tron", disc, m["san_tron"], core)
    quads("Tuong_Ke", wall_f, m["da_hoc"], core)
    quads("Lan_Can", rail, m["lan_can"], core)

    # bậc thang rộng màu gạch, hai bên lan can trắng giật cấp
    side = (-fy, fx)
    st = lambda a, b, z: (px + fx * a + side[0] * b, py + fy * a + side[1] * b, z)
    steps, ns = [], 9
    for k in range(ns):
        a0, a1 = pr - 0.012 + run * k / ns, pr - 0.012 + run * (k + 1) / ns
        z0, z1 = pz - (pz - z_low) * k / ns, pz - (pz - z_low) * (k + 1) / ns
        steps += [((st(a0, -stair_half, z1), st(a0, stair_half, z1), st(a0, stair_half, z0), st(a0, -stair_half, z0)), None), ((st(a1, -stair_half, z1), st(a1, stair_half, z1), st(a0, stair_half, z1), st(a0, -stair_half, z1)), None)]
    quads("Bac_Thang", steps, brick, core)
    a_end = pr - 0.012 + run
    loft("Chieu_Nghi", [(0.03, [st(a, b, 0)[:2] for a, b in ((a_end + 0.034, -0.103), (a_end + 0.034, 0.103), (a_end - 0.02, 0.103), (a_end - 0.02, -0.103))]), (z_low, [st(a, b, 0)[:2] for a, b in ((a_end + 0.031, -0.100), (a_end + 0.031, 0.100), (a_end - 0.02, 0.100), (a_end - 0.02, -0.100))])], m["da_hoc"], core)
    quads("Chieu_Nghi_Mat", [((st(a_end + 0.030, -0.099, z_low + 0.002), st(a_end + 0.030, 0.099, z_low + 0.002), st(a_end - 0.002, 0.099, z_low + 0.002), st(a_end - 0.002, -0.099, z_low + 0.002)), None)], brick, core)
    for s in (-1, 1):
        for k in range(4):
            a = pr + 0.002 + run * (k + 0.5) / 4
            zt = pz - (pz - z_low) * k / 4 + 0.030
            create_crisp_box(f"Lan_Can_Bac_{s}_{k}", (0.012, run / 4 + 0.002, 0.110), st(a, s * (stair_half + 0.004), zt - 0.055), rotation=(0, 0, fa), mat=white, parent=core)
        # cờ đỏ dọc bậc thang
        for k in range(3):
            q = st(pr + 0.02 + run * k / 2.2, s * (stair_half + 0.004), pz - (pz - z_low) * k / 2.2 * 0.92 + 0.02)
            create_crisp_box(f"Co_Can_{s}_{k}", (0.0035, 0.0035, 0.062), (q[0], q[1], q[2] + 0.031), mat=m["steel"], parent=env)
            quads(f"Co_Do_{s}_{k}", [(((q[0], q[1], q[2] + 0.036), (q[0] + 0.030, q[1] - 0.004, q[2] + 0.032), (q[0] + 0.030, q[1] - 0.004, q[2] + 0.056), (q[0], q[1], q[2] + 0.060)), None), (((q[0] + 0.030, q[1] - 0.003, q[2] + 0.032), (q[0], q[1] + 0.001, q[2] + 0.036), (q[0], q[1] + 0.001, q[2] + 0.060), (q[0] + 0.030, q[1] - 0.003, q[2] + 0.056)), None)], m["poinciana_red"], env)

    # --- tượng Bác (art/statues/phu_tho_l2.glb: tượng, cuộn sóng, bệ đá và nước là một khối tạc)
    sc = 0.300
    statue_at = (px - fx * 0.035, py - fy * 0.035)
    place_sculpted_statue("phu_tho_l2", sc, (*statue_at, pz + 0.640 * sc), face_yaw, core)
    q = (statue_at[0] - math.cos(fa) * 0.322 * sc, statue_at[1] - math.sin(fa) * 0.322 * sc)   # biển đồng ở mặt phải bệ
    create_crisp_box("Bien_Dong", (0.006, 0.034, 0.024), (q[0], q[1], pz + 0.115), rotation=(0, 0, fa), mat=m["granite_brown"], parent=core)

    # --- chậu cây cảnh quanh sân, hoa trước tượng
    for k, deg in enumerate((20, 75, 130, 185, 235)):
        t = math.radians(deg)
        x, y = px + (pr - 0.030) * math.cos(t), py + (pr - 0.030) * math.sin(t)
        create_cylinder(f"Chau_{k}", 0.010, 0.015, 0.016, 7, (x, y, pz + 0.008), mat=white, parent=env, bevel=0.0)
        blob(f"Cay_Canh_{k}", 0.021, (x, y, pz + 0.036), m["hedge"], env, seg=7, rings=5, squash=0.95)
    for k, b in enumerate((-0.035, 0.035)):
        h_ = st(pr - 0.040, b, pz)
        blob(f"Hoa_{k}", 0.011, (h_[0], h_[1], pz + 0.009), m["flower_yellow"] if k else m["poinciana_red"], env, seg=6, rings=4)

    # --- rừng cây quanh đồi và vai đập
    trees = ((-0.72, 0.085, 0.17, 0.072), (-0.575, 0.105, 0.19, 0.080), (-0.425, 0.090, 0.16, 0.070), (-0.330, 0.085, 0.12, 0.058), (-0.225, -0.110, 0.11, 0.054), (-0.175, -0.215, 0.12, 0.056), (-0.715, -0.505, 0.13, 0.060), (-0.600, -0.550, 0.12, 0.056), (-0.470, -0.530, 0.11, 0.052), (-0.735, -0.02, 0.13, 0.058), (-0.205, -0.330, 0.10, 0.048))
    for k, (x, y, h, r) in enumerate(trees):
        bushy_tree(f"Cay_{k}", h, r, (x, y, zl(x, y) - 0.020), m, env, seed=5 + k * 3, leaf=leaf_b if k % 3 == 1 else leaf_a)
    for k, (x, y, h, r) in enumerate(((0.725, 0.50, 0.12, 0.062), (0.735, 0.30, 0.13, 0.064), (0.725, 0.03, 0.12, 0.058), (0.715, -0.22, 0.12, 0.060), (0.725, -0.45, 0.11, 0.056))):
        bushy_tree(f"Cay_P_{k}", h, r, (x, y, zr(x, y) - 0.015), m, env, seed=61 + k * 3, leaf=leaf_a if k % 2 else leaf_b)
    # cột điện cao thế trên đỉnh vai phải
    tx, ty = 0.690, 0.40
    tz, th = zr(tx, ty) - 0.01, 0.23
    for a in (-1, 1):
        for b in (-1, 1):
            create_cylinder(f"Cot_Dien_{a}_{b}", 0.0028, 0.0018, th, 4, (tx + a * 0.010, ty + b * 0.010, tz + th / 2), rotation=(b * 0.075, -a * 0.075, 0), mat=m["steel"], parent=env, bevel=0.0)
    for k, (z, w_) in enumerate(((0.62, 0.080), (0.78, 0.066), (0.94, 0.050))):
        create_crisp_box(f"Xa_Dien_{k}", (w_, 0.005, 0.005), (tx, ty, tz + th * z), mat=m["steel"], parent=env)
    return finish("phu_tho_l2", keep={"tex_hb_mai_dap": 768, "tex_hb_san_tron": 320})


def bush(name, r, loc, mat, parent, seed=1):
    """Bụi cây bám vách đá: 2-3 khối tán gồ ghề (90-140 tam giác)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    for k in range(3 if r > 0.03 else 2):
        g = bmesh.ops.create_uvsphere(bm, u_segments=7 if k == 0 else 6, v_segments=5 if k == 0 else 4, radius=r * (1 - 0.24 * k))
        off = Vector(((0, -0.85, 0.80)[k] * r * (1 if r > 0.03 else rng.choice((-1, 1))), rng.uniform(-0.2, 0.2) * r, (0, -0.42, -0.15)[k] * r))
        for v in g["verts"]:
            v.co = Vector((v.co.x * rng.uniform(0.78, 1.25), v.co.y * rng.uniform(0.75, 1.2), v.co.z * rng.uniform(0.60, 0.98))) + off + Vector(loc)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name + "_Mesh"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    link_to_parent(o, parent)


def boat_hull(name, L, B, stations, mat, parent, loc, yaw):
    """Thân thuyền dọc trục X: stations = [(t -1..1, nửa bề rộng 0..1, z sống thuyền, z mạn)]; trả về khung toạ độ để đặt đồ lên thuyền."""
    grp = create_empty(name, location=loc, parent=parent)
    grp.rotation_euler = (0, 0, math.radians(yaw))
    P = [[(t * L / 2, -b * B / 2, zd), (t * L / 2, -b * B * 0.36, zk + (zd - zk) * 0.30), (t * L / 2, 0, zk), (t * L / 2, b * B * 0.36, zk + (zd - zk) * 0.30), (t * L / 2, b * B / 2, zd)] for t, b, zk, zd in stations]
    F = [((a[k + 1], b[k + 1], b[k], a[k]), None) for a, b in zip(P, P[1:]) for k in range(4)]
    deck = [((a[0], b[0], b[4], a[4]), None) for a, b in zip(P, P[1:])]
    quads(f"{name}_Hull", F, mat, grp, smooth=True)
    return grp, deck


def junk_sail(name, x, z0, w, h, mat, spar, parent, lean=0.0):
    """Buồm cánh dơi: mép sau lượn sóng theo từng nẹp, hai mặt, có nẹp ngang."""
    n, F = 6, []
    row = lambda t: (x - w * (0.30 + 0.05 * t), x + w * (0.70 - 0.42 * t ** 2.2) + lean * t * w)
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        a0, b0 = row(t0)
        a1, b1 = row(t1)
        tm = (t0 + t1) / 2
        am, bm_ = row(tm)
        bm_ -= w * 0.055                                 # mép sau võng vào giữa hai nẹp
        z = lambda t, u: z0 + h * t + u * h * 0.10 * t
        y = lambda u: -0.10 * w * math.sin(math.pi * u)
        for (ta, xa0, xb0), (tb, xa1, xb1) in (((t0, a0, b0), (tm, am, bm_)), ((tm, am, bm_), (t1, a1, b1))):
            for u0, u1 in ((0, 0.5), (0.5, 1)):
                q = [(xa0 + (xb0 - xa0) * u0, y(u0), z(ta, u0)), (xa0 + (xb0 - xa0) * u1, y(u1), z(ta, u1)), (xa1 + (xb1 - xa1) * u1, y(u1), z(tb, u1)), (xa1 + (xb1 - xa1) * u0, y(u0), z(tb, u0))]
                F += [(q, None), ([(p[0], p[1] + 0.0015, p[2]) for p in reversed(q)], None)]
    quads(f"{name}_Vai", F, mat, parent)
    for k in range(n + 1):
        t = k / n
        a, b = row(t)
        z = z0 + h * t
        create_crisp_box(f"{name}_Nep_{k}", (b - a, 0.0035, 0.0035), ((a + b) / 2, -0.05 * w - 0.002, z + h * 0.05 * t), rotation=(0, -math.atan2(h * 0.10 * t, b - a), 0), mat=spar, parent=parent)
    create_cylinder(f"{name}_Cot", 0.0042, 0.0028, h * 1.16 + z0 - 0.03, 5, (x, 0.004, 0.03 + (h * 1.16 + z0 - 0.03) / 2), mat=spar, parent=parent, bevel=0.0)


def build_quang_ninh_l3():
    m, core, env = begin("quang_ninh_l3")
    sea = make_pbr_mat("MAT_HD_HL_SEA", (0.035, 0.175, 0.185, 1.0), roughness=0.16)
    wood = make_pbr_mat("MAT_HD_HL_WOOD", (0.20, 0.075, 0.035, 1.0), roughness=0.60)
    sail = make_pbr_mat("MAT_HD_HL_SAIL", (0.86, 0.36, 0.055, 1.0), roughness=0.80)
    white = make_pbr_mat("MAT_HD_HL_WHITE", (0.80, 0.80, 0.76, 1.0), roughness=0.55)
    glass = make_pbr_mat("MAT_HD_HL_GLASS", (0.035, 0.055, 0.075, 1.0), roughness=0.20)
    leaf2 = make_pbr_mat("MAT_HD_HL_LEAF_B", (0.045, 0.105, 0.022, 1.0), roughness=0.92)
    deck_m = make_pbr_mat("MAT_HD_HL_DECK", (0.52, 0.32, 0.16, 1.0), roughness=0.75)
    leaf = make_pbr_mat("MAT_HD_HL_LEAF", (0.085, 0.165, 0.030, 1.0), roughness=0.92)
    create_sculpted_wave_sea("Vinh_Ha_Long", 1.56, 1.24, thickness=0.046, seg_x=26, seg_y=20, amp=0.008, location=(0, 0, 0), mat=sea, parent=env)

    # --- hòn Trống Mái và các đảo phía sau (art/statues/quang_ninh_l3.glb), toạ độ (px, py) là điểm ảnh trên ảnh thật
    sc, at = 0.62, (0.03, -0.055, 0.044)
    st = place_sculpted_statue("quang_ninh_l3", sc, at, 0.0, core)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith("STATUE_")]
    bpy.context.view_layer.update()

    def on_rock(px, py):
        x, z = (px - 780 + (15 if px > 780 else 0)) / 775 * sc + at[0], (890 - py) / 775 * sc + at[2]
        for o in meshes:
            inv = o.matrix_world.inverted()
            a, b = inv @ Vector((x, -1, z)), inv @ Vector((x, 0.12, z))
            ok, p, *_ = o.ray_cast(a, (b - a).normalized(), distance=(b - a).length)
            if ok:
                return o.matrix_world @ p
        return Vector((x, at[1], z))
    for k, (px, py, r, up) in enumerate(((455, 175, 0.060, 0.012), (365, 240, 0.050, 0.0), (530, 172, 0.036, 0.004), (430, 330, 0.022, 0), (345, 345, 0.020, 0), (712, 245, 0.020, 0),
                                         (940, 180, 0.028, 0.006), (1085, 350, 0.050, 0), (1012, 470, 0.034, 0), (915, 290, 0.022, 0), (1470, 610, 0.026, 0), (1325, 478, 0.015, 0), (1098, 655, 0.012, 0))):
        p = on_rock(px, py)
        bush(f"Bui_{k}", r, (p.x, p.y + r * 0.25 + (0.05 if k < 3 else 0), p.z + up), leaf if k % 2 else leaf2, core, seed=3 + k * 5)
    # vệt sóng quanh chân đá
    foam = []
    for cx, cy, a, b in ((-0.250, -0.050, 0.190, 0.175), (0.312, -0.055, 0.155, 0.125)):
        N = 22
        rg = random.Random(int(a * 1000))
        ro = [rg.uniform(1.02, 1.12) for _ in range(N)]
        for i in range(N):
            j = (i + 1) % N
            pt = lambda q, i_: (cx + a * q * math.cos(2 * math.pi * i_ / N), cy + b * q * math.sin(2 * math.pi * i_ / N), 0.0515)
            foam.append(((pt(0.8, i), pt(ro[i], i), pt(ro[j], j), pt(0.8, j)), None))
    quads("Bot_Song", foam, make_pbr_mat("MAT_HD_HL_FOAM", (0.42, 0.58, 0.56, 1.0), roughness=0.6), env)

    # --- thuyền buồm gỗ ba cánh buồm vàng cam (ảnh thật tm07)
    L = 0.40
    g, dk = boat_hull("Thuyen_Buom", L, 0.105, [(-1.0, 0.50, 0.034, 0.094), (-0.82, 0.80, 0.008, 0.080), (-0.4, 1.0, 0.0, 0.066), (0.2, 0.98, 0.0, 0.064), (0.62, 0.74, 0.006, 0.072), (0.86, 0.36, 0.022, 0.084), (1.0, 0.04, 0.050, 0.098)], wood, env, (-0.47, -0.475, 0.030), 12)
    quads("Thuyen_Buom_San", dk, deck_m, g)
    for lv, (x, w, d, z, h) in enumerate(((-0.025, 0.260, 0.078, 0.064, 0.030), (-0.045, 0.195, 0.066, 0.100, 0.026))):
        create_crisp_box(f"TB_Khoang_{lv}", (w, d, h), (x, 0, z + h / 2), mat=wood, parent=g)
        for k in range(int(w / 0.032)):
            xx = x - w / 2 + 0.020 + k * 0.032
            create_crisp_box(f"TB_Cua_{lv}_{k}", (0.018, d + 0.003, h * 0.46), (xx, 0, z + h * 0.56), mat=m["lamp_glow"] if (k + lv) % 3 == 0 else glass, parent=g)
        create_crisp_box(f"TB_Mai_{lv}", (w + 0.022, d + 0.018, 0.006), (x, 0, z + h + 0.003), mat=deck_m, parent=g)
    for s in (-1, 1):
        create_crisp_box(f"TB_LanCan_{s}", (0.170, 0.002, 0.008), (-0.045, s * 0.034, 0.138), mat=wood, parent=g)
    for k, (x, w, h, z) in enumerate(((-0.140, 0.095, 0.150, 0.142), (-0.025, 0.125, 0.200, 0.146), (0.118, 0.100, 0.165, 0.094))):
        junk_sail(f"TB_Buom_{k}", x, z, w, h, sail, m["wood_dark"], g)

    # --- tàu tham quan màu trắng
    g, dk = boat_hull("Tau_Tham_Quan", 0.27, 0.080, [(-1.0, 0.86, 0.004, 0.046), (0.1, 1.0, 0.0, 0.044), (0.6, 0.72, 0.004, 0.052), (1.0, 0.05, 0.030, 0.066)], white, env, (0.56, -0.36, 0.032), 158)
    quads("Tau_San", dk, deck_m, g)
    create_crisp_box("Tau_Vach", (0.272 * 0.60, 0.0815, 0.006), (-0.045, 0, 0.028), mat=make_pbr_mat("MAT_HD_HL_BLUE", (0.03, 0.12, 0.33, 1.0), roughness=0.5), parent=g)
    create_crisp_box("Tau_Khoang", (0.165, 0.062, 0.036), (-0.035, 0, 0.062), mat=white, parent=g)
    create_crisp_box("Tau_Kinh", (0.150, 0.0645, 0.015), (-0.035, 0, 0.066), mat=glass, parent=g)
    create_crisp_box("Tau_Mai_1", (0.185, 0.074, 0.005), (-0.035, 0, 0.082), mat=white, parent=g)
    create_crisp_box("Tau_Lai", (0.046, 0.044, 0.026), (0.018, 0, 0.097), mat=white, parent=g)
    create_crisp_box("Tau_Lai_Kinh", (0.048, 0.046, 0.011), (0.018, 0, 0.100), mat=glass, parent=g)
    for a in (-0.115, -0.055, 0.0):
        for s in (-1, 1):
            create_crisp_box(f"Tau_Cot_{a}_{s}", (0.003, 0.003, 0.030), (a, s * 0.030, 0.099), mat=white, parent=g)
    create_crisp_box("Tau_Bat", (0.135, 0.070, 0.004), (-0.058, 0, 0.116), mat=make_pbr_mat("MAT_HD_HL_AWNING", (0.05, 0.20, 0.42, 1.0), roughness=0.7), parent=g)
    flag_pole("Tau_Co", (-0.125, 0, 0.044), 0.105, m, g, w=0.040)

    # --- thuyền nan bán hoa quả
    g, dk = boat_hull("Thuyen_Nan", 0.150, 0.044, [(-1.0, 0.25, 0.014, 0.030), (-0.6, 0.85, 0.0, 0.020), (0.5, 0.9, 0.0, 0.020), (1.0, 0.15, 0.018, 0.034)], m["wood_dark"], env, (0.10, -0.49, 0.042), 8)
    quads("Nan_San", dk, deck_m, g)
    for k, (x, c) in enumerate(((-0.004, "flower_yellow"), (0.020, "poinciana_red"), (0.040, "hedge"))):
        create_crisp_box(f"Nan_Qua_{k}", (0.019, 0.026, 0.009), (x, 0, 0.024), mat=m[c], parent=g)
    create_cylinder("Nan_Nguoi", 0.0095, 0.0050, 0.026, 6, (-0.040, 0, 0.034), mat=make_pbr_mat("MAT_HD_HL_SHIRT", (0.10, 0.20, 0.42, 1.0), roughness=0.85), parent=g, bevel=0.0)
    create_cylinder("Nan_Non", 0.0145, 0.001, 0.010, 8, (-0.040, 0, 0.053), mat=m["cream"], parent=g, bevel=0.0)
    create_cylinder("Nan_Cheo", 0.0014, 0.0014, 0.085, 4, (-0.048, -0.020, 0.030), rotation=(0.9, 0.5, 0), mat=deck_m, parent=g, bevel=0.0)
    return finish("quang_ninh_l3")


def bamboo_raft(name, L, loc, yaw, m, roof, parent, people=3):
    """Bè tre chở khách có mái che như ở chân thác Bản Giốc."""
    g = create_empty(name, location=loc, parent=parent)
    g.rotation_euler = (0, 0, math.radians(yaw))
    W = L * 0.34
    for k in range(5):
        create_cylinder(f"{name}_Tre_{k}", W * 0.105, W * 0.095, L * (1.0 - 0.04 * abs(k - 2)), 5, (0, (k - 2) * W * 0.205, 0), rotation=(0, math.pi / 2, 0), mat=m["bamboo_y"], parent=g, bevel=0.0)
    for a in (-0.26, 0.26):
        for s in (-1, 1):
            create_crisp_box(f"{name}_Cot_{a}_{s}", (0.003, 0.003, 0.046), (a * L, s * W * 0.42, 0.026), mat=m["wood_dark"], parent=g)
    F = []
    for k in range(5):
        t0, t1 = -1 + 2 * k / 5, -1 + 2 * (k + 1) / 5
        p = lambda x, t: (x, t * W * 0.56, 0.049 + 0.011 * (1 - t * t))
        q = [p(-0.32 * L, t0), p(0.32 * L, t0), p(0.32 * L, t1), p(-0.32 * L, t1)]
        F += [(q, None), ([(x, y, z - 0.002) for x, y, z in reversed(q)], None)]
    quads(f"{name}_Mai", F, roof, g)
    rng = random.Random(int(L * 1000) + people)
    for k in range(people):
        c = m[("poinciana_red", "raft_shirt", "white_granite", "flower_yellow")[k % 4]]
        x = (-0.40 if k == 0 else -0.16 + 0.14 * k) * L
        h = 0.030 if k == 0 else 0.020
        create_cylinder(f"{name}_Nguoi_{k}", 0.0062, 0.0042, h, 5, (x, rng.uniform(-0.2, 0.2) * W, 0.006 + h / 2), mat=c, parent=g, bevel=0.0)
        blob(f"{name}_Dau_{k}", 0.0048, (x, 0, 0.010 + h), m["wood_dark"], g, seg=5, rings=4)


def build_cao_bang_l2():
    m, core, env = begin("cao_bang_l2")
    pool = make_textured_pbr_mat("MAT_HD_BG_POOL", STATUE_DIR / "tex_bg_ho.png", roughness=0.22)
    m["bamboo_y"] = make_pbr_mat("MAT_HD_BG_BAMBOO", (0.50, 0.34, 0.14, 1.0), roughness=0.80)
    m["raft_shirt"] = make_pbr_mat("MAT_HD_BG_SHIRT", (0.06, 0.16, 0.42, 1.0), roughness=0.85)
    side = make_pbr_mat("MAT_HD_BG_WATER_SIDE", (0.030, 0.200, 0.175, 1.0), roughness=0.30)
    # --- mặt sông Quây Sơn: ảnh vẽ từ chân thác (bọt trắng, nước xanh ngọc), lưới gợn nhẹ
    nx, ny, z0 = 16, 9, 0.044
    X = [-0.78 + 1.56 * i / nx for i in range(nx + 1)]
    Y = [-0.62 + 0.82 * j / ny for j in range(ny + 1)]
    Z = lambda i, j: z0 + (0.0035 * math.sin(i * 1.9 + j * 1.1) if 0 < i < nx and 0 < j < ny else 0)
    face = [([(X[a], Y[b], Z(a, b)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], [((X[a] + 0.78) / 1.56, (Y[b] + 0.62) / 0.82) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]) for i in range(nx) for j in range(ny)]
    quads("Song_Quay_Son", face, pool, env, smooth=True)
    quads("Song_Thanh", [(((-0.78, -0.62, 0), (0.78, -0.62, 0), (0.78, -0.62, z0), (-0.78, -0.62, z0)), None), (((0.78, -0.62, 0), (0.78, 0.2, 0), (0.78, 0.2, z0), (0.78, -0.62, z0)), None), (((-0.78, 0.2, 0), (-0.78, -0.62, 0), (-0.78, -0.62, z0), (-0.78, 0.2, z0)), None)], side, env)
    create_crisp_box("Day", (1.55, 1.21, 0.024), (0, 0.008, 0.012), mat=m["old_wall"], parent=env)
    # --- thác, rừng, núi xa (art/statues/cao_bang_l2.glb)
    place_sculpted_statue("cao_bang_l2", 1.0, (0, 0, 0), 0.0, core)
    leaf = make_pbr_mat("MAT_HD_BG_LEAF", (0.050, 0.098, 0.018, 1.0), roughness=0.92)
    # --- đá lở có rêu dưới chân thác bên phải và trước bãi cát
    for k, (x, y, r, h) in enumerate(((0.36, -0.275, 0.030, 0.050), (0.43, -0.245, 0.036, 0.062), (0.27, -0.285, 0.020, 0.030), (0.50, -0.30, 0.026, 0.034), (0.57, -0.36, 0.022, 0.026), (-0.60, -0.27, 0.024, 0.024), (-0.69, -0.36, 0.028, 0.022), (-0.52, -0.52, 0.020, 0.018))):
        karst_spikes(f"Da_Lo_{k}", (x, y, z0 - 0.010), r, h, m["karst"], env, seed=11 + k, n=2)
        if k in (0, 1, 3, 6):
            bush(f"Reu_{k}", r * 0.62, (x, y + 0.006, z0 + h * 0.62), leaf, env, seed=k + 2)
    # --- bè chở khách
    blue = make_pbr_mat("MAT_HD_BG_ROOF_BLUE", (0.05, 0.22, 0.46, 1.0), roughness=0.75)
    brown = make_pbr_mat("MAT_HD_BG_ROOF_BROWN", (0.22, 0.12, 0.06, 1.0), roughness=0.85)
    bamboo_raft("Be_1", 0.150, (0.10, -0.400, 0.052), 8, m, blue, env, 4)
    bamboo_raft("Be_2", 0.135, (0.34, -0.500, 0.052), -24, m, brown, env, 3)
    bamboo_raft("Be_3", 0.115, (-0.17, -0.530, 0.052), 38, m, blue, env, 3)
    # --- cây lớn ở rìa để đường chân trời có nhịp
    for k, (x, y, z, h, r) in enumerate(((-0.385, -0.150, 0.435, 0.105, 0.052), (-0.420, 0.02, 0.450, 0.110, 0.055), (0.385, 0.215, 0.335, 0.095, 0.042), (0.690, -0.02, 0.36, 0.12, 0.056), (0.655, -0.18, 0.13, 0.10, 0.050), (0.10, 0.425, 0.445, 0.090, 0.046), (-0.14, 0.420, 0.445, 0.085, 0.044))):
        bushy_tree(f"Cay_{k}", h, r, (x, y, z), m, env, seed=31 + k * 4, leaf=leaf)
    return finish("cao_bang_l2", keep={"tex_bg_ho": 320})


def curved_roof(name, eave, top, z_eave, z_top, upturn, mats, parent, nu=4, nv=2, sag=0.45, soffit=0.012, hip=0.006, horn=0.0, tile=26.0, flare=0.0):
    """Mái ngói cong vểnh góc trên đa giác bất kỳ (4 cạnh, 8 cạnh...): eave/top = các góc [(x, y)] ngược chiều kim đồng hồ.
    mats = (ngói, viền trắng, gầm mái). horn = chiều dài đầu đao ở góc. Trả về object đã đủ mái + gờ nóc + gầm."""
    n = len(eave)
    cx, cy = sum(p[0] for p in eave) / n, sum(p[1] for p in eave) / n
    tiles, under, white = [], [], []

    def pt(k, u, v):
        a, b, c, d = eave[k], eave[(k + 1) % n], top[k], top[(k + 1) % n]
        e = (2 * u - 1) ** 2
        ex, ey = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        ex, ey = cx + (ex - cx) * (1 + flare * e * e), cy + (ey - cy) * (1 + flare * e * e)
        tx, ty = c[0] + (d[0] - c[0]) * u, c[1] + (d[1] - c[1]) * u
        return (ex + (tx - ex) * v, ey + (ty - ey) * v, z_eave + (z_top - z_eave) * ((1 - sag) * v + sag * v * v) + upturn * e * e * (1 - v) ** 2)

    for k in range(n):
        L = math.dist(eave[k], eave[(k + 1) % n])
        for i in range(nu):
            for j in range(nv):
                q = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]
                tiles.append(([pt(k, *w) for w in q], [(w[0] * L * tile, w[1] * L * tile * 0.5) for w in q]))
            a, b = pt(k, i / nu, 0), pt(k, (i + 1) / nu, 0)
            under.append(([(a[0], a[1], a[2] - soffit), (b[0], b[1], b[2] - soffit), b, a], None))
        rim = [pt(k, i / nu, 0) for i in range(nu, -1, -1)]
        ta, tb = pt(k, 0, 0.75), pt(k, 1, 0.75)
        under.append(([(ta[0], ta[1], z_eave - soffit), (tb[0], tb[1], z_eave - soffit)] + [(q[0], q[1], q[2] - soffit) for q in rim], [(0, 0)] * (nu + 3)))
        # gờ trắng chạy theo sống mái + đầu đao
        rid = [Vector(pt(k, 0, j / nv)) for j in range(nv + 1)]
        side = Vector((-(rid[0].y - cy), rid[0].x - cx, 0)).normalized() * hip * 0.5
        up = Vector((0, 0, hip))
        for a, b in zip(rid, rid[1:]):
            white += [([a - side, b - side, b + up, a + up], None), ([a + up, b + up, b + side, a + side], None)]
        if horn:
            o = Vector((rid[0].x - cx, rid[0].y - cy, 0)).normalized()
            tip = rid[0] + o * horn * 0.55 + Vector((0, 0, horn))
            back = rid[0] - o * horn * 0.9 + Vector((0, 0, hip * 1.4))
            white += [([rid[0] - side, tip, back], None), ([rid[0] + side, back, tip], None)]
    for f, mt, tag in ((tiles, mats[0], "Ngoi"), (white, mats[1], "Go"), (under, mats[2], "Gam")):
        quads(f"{name}_{tag}", [(p, uv or [(0, 0), (1, 0), (1, 1), (0, 1)][:len(p)]) for p, uv in f], mt, parent)


def ngon(n, r, x=0.0, y=0.0, a0=0.0):
    return [(x + r * math.cos(a0 + 2 * math.pi * k / n), y + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def ring_wall(name, r0, r1, a0, a1, z0, h0, h1, n, mat, parent, c=(0, 0), tile=4.0):
    """Tường/vành cong: mặt trong bán kính r0 cao h0, mặt ngoài r1 cao h1 (góc tính bằng độ)."""
    f = []
    P = lambda r, a, z: (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)
    for k in range(n):
        a, b = (math.radians(a0 + (a1 - a0) * q / n) for q in (k, k + 1))
        ua, ub = a * r1 * tile, b * r1 * tile
        f += [([P(r0, b, z0), P(r0, a, z0), P(r0, a, z0 + h0), P(r0, b, z0 + h0)], [(ub, 0), (ua, 0), (ua, h0 * tile), (ub, h0 * tile)]),
              ([P(r1, a, z0), P(r1, b, z0), P(r1, b, z0 + h1), P(r1, a, z0 + h1)], [(ua, 0), (ub, 0), (ub, h1 * tile), (ua, h1 * tile)]),
              ([P(r0, a, z0 + h0), P(r1, a, z0 + h1), P(r1, b, z0 + h1), P(r0, b, z0 + h0)], [(ua, 0), (ua, (r1 - r0) * tile), (ub, (r1 - r0) * tile), (ub, 0)])]
    if a1 - a0 < 359:
        for a, s in ((math.radians(a0), 1), (math.radians(a1), -1)):
            q = [P(r0, a, z0), P(r1, a, z0), P(r1, a, z0 + h1), P(r0, a, z0 + h0)]
            f.append((q if s > 0 else q[::-1], None))
    quads(name, f, mat, parent)


def build_ha_tinh_l3():
    m, core, env = begin("ha_tinh_l3")
    park = make_textured_pbr_mat("MAT_HD_DL_PARK", STATUE_DIR / "tex_dl_mat_bang.png", roughness=0.94)
    door = make_textured_pbr_mat("MAT_HD_DL_DOOR", STATUE_DIR / "tex_dl_thap_cua.png", roughness=0.80)
    marble = make_textured_pbr_mat("MAT_HD_DL_MARBLE", STATUE_DIR / "tex_dl_da_trang.png", roughness=0.78)
    tile = make_pbr_mat("MAT_HD_DL_TILE", (0.36, 0.070, 0.036, 1.0), roughness=0.80)
    white = make_pbr_mat("MAT_HD_DL_WHITE", (0.70, 0.68, 0.63, 1.0), roughness=0.78)
    under = make_pbr_mat("MAT_HD_DL_UNDER", (0.085, 0.050, 0.040, 1.0), roughness=0.90)
    relief = make_pbr_mat("MAT_HD_DL_RELIEF", (0.150, 0.175, 0.200, 1.0), roughness=0.88)
    paving = make_pbr_mat("MAT_HD_DL_PAVING", (0.40, 0.40, 0.43, 1.0), roughness=0.88)
    soil = make_pbr_mat("MAT_HD_DL_SOIL", (0.165, 0.105, 0.055, 1.0), roughness=0.95)
    leaf = make_pbr_mat("MAT_HD_DL_LEAF", (0.050, 0.105, 0.020, 1.0), roughness=0.92)
    # --- mặt bằng công viên + thân sa bàn
    z0 = 0.0425
    quads("Mat_Bang", [(((-0.78, -0.62, z0), (0.78, -0.62, z0), (0.78, 0.02, z0), (-0.78, 0.02, z0)), ((0, 0), (1, 0), (1, 1), (0, 1)))], park, env)
    quads("Than_Sa_Ban", [(((-0.78, -0.62, 0), (0.78, -0.62, 0), (0.78, -0.62, z0), (-0.78, -0.62, z0)), None), (((0.78, -0.62, 0), (0.78, 0.02, 0), (0.78, 0.02, z0), (0.78, -0.62, z0)), None), (((-0.78, 0.02, 0), (-0.78, -0.62, 0), (-0.78, -0.62, z0), (-0.78, 0.02, z0)), None)], soil, env)
    create_crisp_box("Day", (1.55, 1.22, 0.024), (0, 0, 0.012), mat=soil, parent=env)
    place_sculpted_statue("ha_tinh_l3_doi", 1.0, (0, 0, 0), 0.0, env)

    # --- Tượng đài Chiến thắng: vành đá trắng thoải, tường phù điêu đá xám cong ôm phía sau, bệ giật cấp, cột ốp đá, cụm tượng
    mx, my = -0.02, -0.155
    c = (mx, my)
    loft("San_Tron", [(z0 - 0.002, ngon(28, 0.205, mx, my)), (z0 + 0.006, ngon(28, 0.202, mx, my))], paving, core)
    ring_wall("Vanh_Trang", 0.178, 0.236, 22, 158, z0, 0.030, 0.006, 16, white, core, c)
    ring_wall("Phu_Dieu", 0.158, 0.178, 12, 168, z0, 0.052, 0.052, 16, relief, core, c)
    rng = random.Random(8)
    for k in range(12):                                     # mảng khắc nổi trên tường phù điêu
        a = math.radians(22 + k * 12.4)
        h = rng.uniform(0.020, 0.036)
        create_crisp_box(f"Khac_{k}", (0.004, 0.024, h), (mx + 0.1575 * math.cos(a), my + 0.1575 * math.sin(a), z0 + 0.010 + h / 2), mat=relief, parent=core).rotation_euler = (0, 0, a)
    for k, (r, h) in enumerate(((0.100, 0.010), (0.078, 0.010))):
        loft(f"Bac_Tron_{k}", [(z0 + 0.004, ngon(20, r, mx, my)), (z0 + 0.006 + (k + 1) * h, ngon(20, r, mx, my))], white, core)
    zb = z0 + 0.026
    loft("Be_Dai", [(zb - 0.002, rect(0.112, 0.104, mx, my)), (zb + 0.020, rect(0.112, 0.104, mx, my)), (zb + 0.020, rect(0.090, 0.086, mx, my)), (zb + 0.034, rect(0.086, 0.082, mx, my))], white, core)
    create_crisp_box("Lu_Huong", (0.026, 0.016, 0.018), (mx, my - 0.062, z0 + 0.034), mat=white, parent=core)
    w, ch = 0.0365, 0.335
    zc = zb + 0.032
    side = [((-w, -w), (w, -w)), ((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w))]
    quads("Cot_Dai", [([(mx + a[0], my + a[1], zc), (mx + b[0], my + b[1], zc), (mx + b[0] * 0.965, my + b[1] * 0.965, zc + ch), (mx + a[0] * 0.965, my + a[1] * 0.965, zc + ch)], [(0, 0), (0.667, 0), (0.667, 2.5), (0, 2.5)]) for a, b in side], marble, core)
    create_crisp_box("Mu_Cot", (0.086, 0.086, 0.016), (mx, my, zc + ch + 0.007), mat=white, parent=core)
    create_crisp_box("Bien_Ten", (0.034, 0.003, 0.018), (mx, my - w - 0.0012, zc + 0.052), mat=m["granite_brown"], parent=core)
    create_crisp_box("Bien_Chu", (0.026, 0.002, 0.003), (mx, my - w - 0.0028, zc + 0.052), mat=m["gold"], parent=core)
    place_sculpted_statue("ha_tinh_l3", 0.0875, (mx, my, zc + ch + 0.015), 0.0, core)

    # --- Tháp chuông 7 tầng 8 mái trên đồi (lăng trụ bát giác đều, không thu nhỏ dần)
    tx, ty, tz, a0 = 0.40, 0.325, 0.178, math.pi / 8
    loft("Be_Thap", [(tz, ngon(8, 0.140, tx, ty, a0)), (tz + 0.012, ngon(8, 0.140, tx, ty, a0)), (tz + 0.012, ngon(8, 0.128, tx, ty, a0)), (tz + 0.024, ngon(8, 0.128, tx, ty, a0))], white, core)
    rb, re, step, zt = 0.100, 0.139, 0.0665, tz + 0.024
    P = ngon(8, rb, tx, ty, a0)
    for k in range(7):
        z1 = zt + k * step
        hh = step - 0.012 if k < 6 else step + 0.006
        quads(f"Tang_{k}", [([(*P[i], z1), (*P[(i + 1) % 8], z1), (*P[(i + 1) % 8], z1 + hh), (*P[i], z1 + hh)], None) for i in range(8)], door, core)
        curved_roof(f"Mai_{k}", ngon(8, re, tx, ty, a0), ngon(8, rb + 0.003, tx, ty, a0), z1 + step - 0.020, z1 + step + 0.001, 0.0070, (tile, white, under), core, nu=2 if k == 0 else 3, nv=1, soffit=0.005, hip=0.006, horn=0.013)
    z2 = zt + 7 * step
    for i in range(8):                                     # tầng chuông thoáng dưới mái chóp
        create_cylinder(f"Tru_Chuong_{i}", 0.006, 0.006, 0.026, 4, (tx + 0.088 * math.cos(a0 + i * math.pi / 4), ty + 0.088 * math.sin(a0 + i * math.pi / 4), z2 + 0.013), mat=under, parent=core, bevel=0.0)
    create_cylinder("Chuong", 0.026, 0.016, 0.028, 8, (tx, ty, z2 + 0.016), mat=m["copper_bowl"], parent=core, bevel=0.0)
    curved_roof("Mai_Chop", ngon(8, 0.127, tx, ty, a0), ngon(8, 0.010, tx, ty, a0), z2 + 0.022, z2 + 0.076, 0.0075, (tile, white, under), core, nu=3, nv=2, sag=0.15, soffit=0.005, hip=0.006, horn=0.013)
    loft("Chan_Chop", [(z2 + 0.070, ngon(8, 0.013, tx, ty)), (z2 + 0.077, ngon(8, 0.013, tx, ty)), (z2 + 0.079, ngon(8, 0.008, tx, ty)), (z2 + 0.087, ngon(8, 0.006, tx, ty))], white, core)
    blob("Bi_Chop", 0.0066, (tx, ty, z2 + 0.092), under, core, seg=7, rings=5)
    create_cylinder("Cot_Loi", 0.0032, 0.0010, 0.062, 5, (tx, ty, z2 + 0.128), mat=under, parent=core, bevel=0.0)

    # --- Khu mộ 10 nữ thanh niên xung phong: sân nhiều bậc, bình phong mái đỏ, hai hàng mộ trắng (6 + 4)
    gx, gz = -0.475, 0.052
    loft("San_Mo_1", [(gz - 0.004, [(gx - 0.20, 0.105), (gx - 0.155, 0.065), (gx + 0.155, 0.065), (gx + 0.20, 0.105), (gx + 0.20, 0.40), (gx - 0.20, 0.40)]), (gz + 0.018, [(gx - 0.20, 0.120), (gx - 0.150, 0.080), (gx + 0.150, 0.080), (gx + 0.20, 0.120), (gx + 0.20, 0.40), (gx - 0.20, 0.40)])], paving, core)
    for k in range(3):
        create_crisp_box(f"Bac_Mo_{k}", (0.30, 0.012, 0.005), (gx, 0.070 + 0.006 * k, gz + 0.0035 + 0.0055 * k), mat=white, parent=core)
    z1 = gz + 0.018
    create_crisp_box("San_Mo_2", (0.38, 0.125, 0.012), (gx, 0.3375, z1 + 0.005), mat=paving, parent=core)
    create_crisp_box("San_Mo_3", (0.30, 0.058, 0.014), (gx, 0.370, z1 + 0.017), mat=paving, parent=core)
    for row, (n, y, z) in enumerate(((6, 0.312, z1 + 0.011), (4, 0.372, z1 + 0.024))):
        for k in range(n):
            x = gx + (k - (n - 1) / 2) * 0.052
            loft(f"Mo_{row}_{k}", [(z, rect(0.030, 0.042, x, y - 0.004)), (z + 0.009, rect(0.028, 0.040, x, y - 0.004))], white, core)
            loft(f"Bia_{row}_{k}", [(z, rect(0.026, 0.007, x, y + 0.017)), (z + 0.018, rect(0.026, 0.006, x, y + 0.021)), (z + 0.024, rect(0.016, 0.006, x, y + 0.022))], white, core)
            blob(f"Hoa_{row}_{k}", 0.0065, (x, y - 0.016, z + 0.012), m["flower_yellow"] if (k + row) % 2 else white, core, seg=5, rings=3)
    sy = 0.225                                              # bình phong ba khoang
    for s, ww, h in ((0, 0.080, 0.074), (-1, 0.066, 0.058), (1, 0.066, 0.058)):
        x = gx + s * 0.069
        create_crisp_box(f"Binh_Phong_{s}", (ww, 0.020 if s else 0.026, h), (x, sy, z1 + h / 2), mat=white, parent=core)
        hw, hd = ww / 2 + 0.012, 0.030 if s else 0.034
        curved_roof(f"Mai_BP_{s}", rect(2 * hw, 2 * hd, x, sy), rect(2 * hw - 0.034, 0.003, x, sy), z1 + h, z1 + h + 0.024, 0.009, (tile, white, white), core, nu=4, nv=2, soffit=0.004, hip=0.005, horn=0.009)
        create_crisp_box(f"Noc_BP_{s}", (2 * hw - 0.030, 0.005, 0.006), (x, sy, z1 + h + 0.026), mat=white, parent=core)
    quads("O_Vom", [([(gx + a, sy - 0.0136, z1 + b) for a, b in ((-0.021, 0.014), (0.021, 0.014), (0.021, 0.046), (0.013, 0.055), (0.0, 0.058), (-0.013, 0.055), (-0.021, 0.046))], [(0, 0)] * 7)], m["granite_brown"], core)
    create_crisp_box("Ban_Tho", (0.060, 0.016, 0.012), (gx, sy - 0.026, z1 + 0.006), mat=white, parent=core)
    create_cylinder("Lu_Huong_Mo", 0.006, 0.008, 0.012, 7, (gx, sy - 0.050, z1 + 0.006), mat=m["copper_bowl"], parent=core, bevel=0.0)
    for s in (-1, 1):                                       # cây cắt tỉa hình nón, tường thấp mũ đỏ
        for k, (dx, y, h) in enumerate(((0.165, 0.215, 0.060), (0.215, 0.090, 0.074), (0.190, 0.030, 0.056))):
            z = z1 if k == 0 else gz
            loft(f"Cay_Non_{s}_{k}", [(z, ngon(7, h * 0.34, gx + s * dx, y)), (z + h * 0.30, ngon(7, h * 0.40, gx + s * dx, y)), (z + h * 0.75, ngon(7, h * 0.24, gx + s * dx, y)), (z + h, ngon(7, h * 0.05, gx + s * dx, y))], leaf, env, smooth=True)
        create_crisp_box(f"Tuong_Thap_{s}", (0.150, 0.007, 0.020), (gx + s * 0.170, 0.004, gz + 0.008), mat=white, parent=env)
        create_crisp_box(f"Mu_Tuong_{s}", (0.154, 0.011, 0.004), (gx + s * 0.170, 0.004, gz + 0.020), mat=tile, parent=env)
        create_crisp_box(f"Tru_Cong_{s}", (0.014, 0.014, 0.038), (gx + s * 0.092, 0.004, gz + 0.016), mat=white, parent=env)
    # --- cây lớn quanh hồ, dọc đường
    for k, (x, y, h, r) in enumerate(((-0.385, -0.245, 0.095, 0.046), (-0.475, -0.365, 0.090, 0.044), (0.44, -0.185, 0.085, 0.040), (0.67, -0.09, 0.100, 0.048), (0.69, -0.36, 0.090, 0.044), (0.31, -0.505, 0.066, 0.034), (-0.27, -0.515, 0.066, 0.034))):
        bushy_tree(f"Cay_{k}", h, r, (x, y, z0), m, env, seed=31 + k * 4, leaf=leaf)
    return finish("ha_tinh_l3", keep={"tex_dl_mat_bang": 640})


VT_ROW = {"parapet": (0, 72), "frieze": (72, 96), "pilaster": (96, 128), "balus": (128, 192), "relief": (192, 288), "sanh": (288, 384), "door": (384, 512)}  # dải trong tex_vt_trang_tri.png


def vt_v(row, t):
    """t = 0 ở mép dưới dải, 1 ở mép trên → toạ độ v của ảnh"""
    a, b = VT_ROW[row]
    return 1 - (b + (a - b) * t) / 512


def sweep(name, path, profile, mats, parent, tile=0.104):
    """Phào chạy theo đường gấp khúc hở. path = [(x, y)] đi ngược chiều kim đồng hồ quanh nhà (mặt ngoài ở bên phải hướng đi);
    profile = [(đua ra, cao, vật liệu của đoạn đi tới điểm kế, dải hoa văn hoặc None)]."""
    n = len(path)
    off = []
    for k in range(n):
        d0 = (Vector(path[k]) - Vector(path[k - 1])).normalized() if k else None
        d1 = (Vector(path[k + 1]) - Vector(path[k])).normalized() if k < n - 1 else None
        n0, n1 = (Vector((d.y, -d.x)) if d else None for d in (d0, d1))
        if n0 is None or n1 is None:
            off.append(n1 if n0 is None else n0)
        else:
            b = n0 + n1
            off.append(b / b.dot(n0))
    s = [0.0]
    for a, b in zip(path, path[1:]):
        s.append(s[-1] + math.dist(a, b))
    groups = {}
    for (o0, z0, mt, row), (o1, z1, _, _) in zip(profile, profile[1:]):
        for k in range(n - 1):
            P = lambda i, o, z: (path[i][0] + off[i].x * o, path[i][1] + off[i].y * o, z)
            L = max(1, round((s[k + 1] - s[k]) / tile)) if row else 1
            uv = [(0, vt_v(row, 0)), (L, vt_v(row, 0)), (L, vt_v(row, 1)), (0, vt_v(row, 1))] if row else None
            groups.setdefault(mt, []).append(([P(k, o0, z0), P(k + 1, o0, z0), P(k + 1, o1, z1), P(k, o1, z1)], uv))
    for i, (mt, f) in enumerate(groups.items()):
        quads(f"{name}_{i}", f, mats[mt], parent)


ARCH_BIG = [(-1, 0), (-0.95, 0.34), (-0.80, 0.56), (-0.64, 0.60), (-0.60, 0.80), (-0.40, 0.97), (0, 1), (0.40, 0.97), (0.60, 0.80), (0.64, 0.60), (0.80, 0.56), (0.95, 0.34), (1, 0)]
ARCH_SMALL = [(math.cos(math.pi * (1 - k / 5)), math.sin(math.pi * (1 - k / 5))) for k in range(6)]


def arcade(name, a, b, z0, zs, zt, openings, mats, parent, thick=0.012, trim=0.0045, columns=True):
    """Tường vòm chạy từ a đến b (mặt ngoài bên phải hướng đi). openings = [(tâm 0..1, nửa rộng, cao vòm, hình)];
    z0 sàn, zs chân vòm, zt đỉnh tường. mats = (tường, viền vòm, cột, mũ cột)."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    d = (b - a) / L
    nrm = Vector((d.y, -d.x))
    P = lambda u, z, o=0.0: (a.x + d.x * u + nrm.x * o, a.y + d.y * u + nrm.y * o, z)
    wall, tr, edge = [], [], 0.0
    piers = []
    for c, w, h, shape in openings:
        c *= L
        pts = [(c + x * w, zs + y * h) for x, y in shape]
        piers.append((edge, pts[0][0]))
        wall.append(([P(edge, zs), P(pts[0][0], zs), P(pts[0][0], zt), P(edge, zt)], None))
        for q, r in zip(pts, pts[1:]):
            wall.append(([P(*q), P(*r), P(r[0], zt), P(q[0], zt)], None))
            wall.append(([P(*q), P(*q, -thick), P(*r, -thick), P(*r)], None))
        out = [(c + (x * (w + trim)), zs + y * h + (trim if y > 0 else 0)) for x, y in shape]
        for q, r, q1, r1 in zip(pts, pts[1:], out, out[1:]):
            tr.append(([P(*q, 0.002), P(*r, 0.002), P(*r1, 0.002), P(*q1, 0.002)], None))
        edge = pts[-1][0]
    piers.append((edge, L))
    wall.append(([P(edge, zs), P(L, zs), P(L, zt), P(edge, zt)], None))
    quads(f"{name}_Tuong", wall, mats[0], parent)
    quads(f"{name}_Vien", tr, mats[1], parent)
    if columns:
        for k, (u0, u1) in enumerate(piers[1:-1]):
            x, y, _ = P((u0 + u1) / 2, 0, -thick / 2)
            create_cylinder(f"{name}_Cot_{k}", 0.0042, 0.0038, zs - z0, 6, (x, y, (z0 + zs) / 2), mat=mats[2], parent=parent, bevel=0.0)
            create_cylinder(f"{name}_Mu_{k}", 0.0042, 0.0078, 0.009, 4, (x, y, zs - 0.0045), mat=mats[3], parent=parent, bevel=0.0)


def plate(name, outline, y, thick, mats, parent, x0=0.0, z0=0.0, row="relief", k=8.0, h=None, yaw=0.0):
    """Mảng đắp nổi dựng đứng theo đường bao [(x, z)] (ngược chiều kim đồng hồ nhìn từ trước), hoa văn lấy từ dải `row`."""
    h = h or max(z for _, z in outline)
    c, s = math.cos(yaw), math.sin(yaw)
    Q = lambda x, z, o: (x0 + c * x - s * o, y + s * x + c * o, z0 + z)
    uv = [(x * k, vt_v(row, min(1, max(0, z / h)))) for x, z in outline]
    quads(f"{name}_Mat", [([Q(x, z, -thick / 2) for x, z in outline], uv), ([Q(x, z, thick / 2) for x, z in reversed(outline)], uv[::-1])], mats[0], parent)
    n = len(outline)
    quads(f"{name}_Canh", [([Q(*outline[i], -thick / 2), Q(*outline[i], thick / 2), Q(*outline[(i + 1) % n], thick / 2), Q(*outline[(i + 1) % n], -thick / 2)], None) for i in range(1, n)], mats[1], parent)


def tex_wall(name, a, b, z0, z1, row, reps, mat, parent, off=0.0):
    """Một mặt tường phẳng dán dải hoa văn (có thể dốc: z0, z1 là cặp (đầu a, đầu b))."""
    z0, z1 = (z0 if isinstance(z0, tuple) else (z0, z0)), (z1 if isinstance(z1, tuple) else (z1, z1))
    quads(name, [([(a[0], a[1], z0[0]), (b[0], b[1], z0[1]), (b[0], b[1], z1[1]), (a[0], a[1], z1[0])], [(off, vt_v(row, 0)), (off + reps, vt_v(row, 0)), (off + reps, vt_v(row, 1)), (off, vt_v(row, 1))])], mat, parent)


def urn(name, x, y, z, h, mat, parent):
    """Bình/búp sen trên đầu trụ."""
    r = h * 0.30
    loft(name, [(z, ngon(5, r * 0.55, x, y)), (z + h * 0.18, ngon(5, r * 0.45, x, y)), (z + h * 0.52, ngon(5, r, x, y)), (z + h * 0.72, ngon(5, r * 0.55, x, y)), (z + h, ngon(5, r * 0.08, x, y))], mat, parent, smooth=True)


def build_dong_thap_l1():
    m, core, env = begin("dong_thap_l1")
    hv = make_textured_pbr_mat("MAT_HD_VT_ORNAMENT", STATUE_DIR / "tex_vt_trang_tri.png", roughness=0.72)
    be = make_textured_pbr_mat("MAT_HD_VT_PLINTH", STATUE_DIR / "tex_vt_be_di_lac.png", roughness=0.85)
    kem = make_pbr_mat("MAT_HD_VT_CREAM", (0.68, 0.50, 0.225, 1.0), roughness=0.82)
    ochre = make_pbr_mat("MAT_HD_VT_OCHRE", (0.46, 0.275, 0.085, 1.0), roughness=0.80)
    white = make_pbr_mat("MAT_HD_VT_WHITE", (0.72, 0.67, 0.56, 1.0), roughness=0.78)
    red = make_pbr_mat("MAT_HD_VT_RED", (0.26, 0.035, 0.022, 1.0), roughness=0.70)
    tile = make_textured_pbr_mat("MAT_HD_VT_TILE", STATUE_DIR / "tex_vt_ngoi.png", roughness=0.92)
    san = make_textured_pbr_mat("MAT_HD_VT_PAVING", STATUE_DIR / "tex_vt_san.png", roughness=0.92)
    cam = make_pbr_mat("MAT_HD_VT_TOWER", (0.62, 0.33, 0.10, 1.0), roughness=0.80)
    ngoi_cam = make_pbr_mat("MAT_HD_VT_TOWER_ROOF", (0.50, 0.15, 0.045, 1.0), roughness=0.80)
    dark = make_pbr_mat("MAT_HD_VT_DARK", (0.045, 0.034, 0.028, 1.0), roughness=0.92)
    pot = make_pbr_mat("MAT_HD_VT_POT", (0.62, 0.46, 0.07, 1.0), roughness=0.60)
    leaf = make_pbr_mat("MAT_HD_VT_LEAF", (0.045, 0.115, 0.018, 1.0), roughness=0.92)
    leaf2 = make_pbr_mat("MAT_HD_VT_LEAF2", (0.105, 0.170, 0.030, 1.0), roughness=0.92)
    co = make_pbr_mat("MAT_HD_VT_GRASS", (0.105, 0.175, 0.040, 1.0), roughness=0.95)
    M4 = (kem, ochre, white, red)
    g0 = 0.040
    create_crisp_box("Dat", (1.56, 1.24, g0 - 0.001), (0, 0, (g0 - 0.001) / 2), mat=m["old_wall"], parent=env)
    quads("San_Gach", [([(-0.78, -0.62, g0), (0.78, -0.62, g0), (0.78, 0.62, g0), (-0.78, 0.62, g0)], [(0, 0), (6.5, 0), (6.5, 5.17), (0, 5.17)])], san, env)
    create_crisp_box("Vuon_Trai", (0.10, 0.92, 0.006), (-0.725, 0.12, g0 + 0.003), mat=co, parent=env)
    create_crisp_box("Vuon_Sau", (1.54, 0.055, 0.006), (0, 0.585, g0 + 0.003), mat=co, parent=env)
    create_crisp_box("Vuon_Giua", (0.115, 0.60, 0.006), (-0.218, 0.20, g0 + 0.003), mat=co, parent=env)

    # ------------------------------------------------------------------ Chánh điện
    bx, by = 0.255, -0.075
    X = lambda x: bx + x
    Y = lambda y: by + y
    zf, zs, zt = g0 + 0.046, g0 + 0.100, g0 + 0.142          # sàn, chân vòm, đỉnh tường vòm
    HW, PW, PD, DEP = 0.410, 0.150, 0.060, 0.600              # nửa rộng, rộng khối đầu hồi, độ nhô, chiều sâu nhà
    foot = [(-HW, DEP), (-HW, -PD), (-HW + PW, -PD), (-HW + PW, 0), (HW - PW, 0), (HW - PW, -PD), (HW, -PD), (HW, DEP)]
    foot = [(X(x), Y(y)) for x, y in foot]
    sweep("Be_Nha", foot, [(0.012, g0, "o", None), (0.012, g0 + 0.008, "o", None), (0.004, g0 + 0.011, "k", None), (0.004, zf - 0.007, "o", None), (0.011, zf - 0.005, "o", None), (0.011, zf, "o", None), (-0.030, zf, "o", None)], {"k": kem, "o": ochre}, core)
    for k in range(5):                                        # ô thông gió hoa văn ở chân tường
        x = X(-0.208 + 0.104 * k)
        if k != 2:
            tex_wall(f"O_Chan_{k}", (x - 0.022, Y(-0.0046)), (x + 0.022, Y(-0.0046)), g0 + 0.014, zf - 0.010, "relief", 0.4, hv, core)
    # vòm: mỗi gian một vòm lớn nhiều cánh kẹp giữa hai vòm nhỏ
    B = 0.104
    ops = []
    for k in range(5):
        c = (k + 0.5) / 5
        ops += [(c - 0.334 / 5, 0.0098, 0.013, ARCH_SMALL), (c, 0.0215, 0.027, ARCH_BIG), (c + 0.334 / 5, 0.0098, 0.013, ARCH_SMALL)]
    arcade("Hien", foot[3], foot[4], zf, zs, zt, ops, M4, core)
    side3 = [(0.19, 0.0125, 0.014, ARCH_SMALL), (0.5, 0.0260, 0.028, ARCH_BIG), (0.81, 0.0125, 0.014, ARCH_SMALL)]
    arcade("Hoi_T", foot[1], foot[2], zf, zs, zt, side3, M4, core)
    arcade("Hoi_P", foot[5], foot[6], zf, zs, zt, side3, M4, core)
    for tag, a, b in (("T", foot[2], foot[3]), ("P", foot[4], foot[5])):
        arcade(f"Hong_{tag}", a, b, zf, zs, zt, [(0.5, 0.017, 0.022, ARCH_BIG)], M4, core, columns=False)
    out = 0.075
    for tag, a, b in (("T", (X(-HW), Y(out)), foot[1]), ("P", foot[6], (X(HW), Y(out)))):
        arcade(f"Ben_{tag}", a, b, zf, zs, zt, [(0.27, 0.020, 0.024, ARCH_BIG), (0.73, 0.020, 0.024, ARCH_BIG)], M4, core)
    tex_wall("Cua_Trong", (X(-HW + 0.01), Y(0.045)), (X(HW - 0.01), Y(0.045)), zf, zt, "door", 8, hv, core, off=0.0)
    create_crisp_box("Tran_Hien", (2 * HW - 0.02, 0.040, 0.003), (bx, Y(0.024), zt - 0.002), mat=dark, parent=core)
    for s in (-1, 1):
        create_crisp_box(f"Tran_Hoi_{s}", (PW - 0.02, 0.054, 0.003), (X(s * (HW - PW / 2)), Y(-0.026), zt - 0.002), mat=dark, parent=core)
    for s, (a, b) in enumerate(((foot[0], (X(-HW), Y(out))), ((X(HW), Y(out)), foot[7]))):
        quads(f"Tuong_Ben_{s}", [([(*a, zf), (*b, zf), (*b, zt), (*a, zt)], None)], kem, core)
        for k in range(5):
            y0 = Y(out + 0.045 + 0.100 * k)
            sgn = -1 if s == 0 else 1
            q = [(X(sgn * (HW + 0.0015)), y0 + 0.030), (X(sgn * (HW + 0.0015)), y0 - 0.030)]
            tex_wall(f"Cua_So_{s}_{k}", *(q if s == 0 else q[::-1]), zf + 0.012, zt - 0.020, "door", 0.5, hv, core, off=0.75)
    quads("Tuong_Sau", [([(*foot[7], g0), (*foot[0], g0), (*foot[0], zt + 0.03), (*foot[7], zt + 0.03)], None)], kem, core)
    for k in range(6):
        tex_wall(f"Cua_Sau_{k}", (X(0.33 - 0.12 * k), Y(DEP + 0.0015)), (X(0.27 - 0.12 * k), Y(DEP + 0.0015)), zf - 0.02, zt - 0.02, "door", 0.5, hv, core, off=0.25)
    # trụ khảm sứ xanh, mũ đỏ
    for k, (x, y) in enumerate([(-HW, -PD), (-HW + PW, -PD), (HW - PW, -PD), (HW, -PD)] + [(-0.156 + 0.104 * q, 0) for q in range(4)]):
        w = 0.0075 if k < 4 else 0.0058
        cx, cy = X(x), Y(y) - (0 if k < 4 else 0.001)
        quads(f"Tru_{k}", [([(cx + p[0] * w, cy + p[1] * w, zf), (cx + q[0] * w, cy + q[1] * w, zf), (cx + q[0] * w, cy + q[1] * w, zt - 0.008), (cx + p[0] * w, cy + p[1] * w, zt - 0.008)], [(0, vt_v("pilaster", 0)), (0, vt_v("pilaster", 1)), (0.8, vt_v("pilaster", 1)), (0.8, vt_v("pilaster", 0))]) for p, q in (((-1, 1), (-1, -1)), ((-1, -1), (1, -1)), ((1, -1), (1, 1)))], hv, core)
        create_crisp_box(f"Mu_Tru_{k}", (w * 2.7, w * 2.7, 0.009), (cx, cy, zt - 0.004), mat=red, parent=core)
    # dải ô trám, phào đua nhiều lớp, tường chắn mái khảm sứ
    zc = zt + 0.034
    MT = {"k": kem, "o": ochre, "h": hv, "w": white}
    sweep("Phao", foot, [(0.002, zt - 0.001, "h", "frieze"), (0.002, zt + 0.008, "o", None), (0.010, zt + 0.013, "k", None), (0.013, zt + 0.019, "o", None), (0.023, zt + 0.025, "k", None), (0.026, zc, "k", None), (0.004, zc + 0.002, "h", "parapet"), (0.004, zc + 0.028, "o", None), (0.009, zc + 0.030, "o", None), (0.009, zc + 0.034, "k", None), (-0.010, zc + 0.034, "k", None), (-0.010, zc - 0.004, "k", None)], MT, core)
    zp = zc + 0.034
    # hai khối đầu hồi: thêm một tầng ô khảm, đỉnh cong hoa văn, bình ở bốn góc
    crest = [(-0.050, 0), (0.050, 0), (0.050, 0.010), (0.040, 0.014), (0.031, 0.032), (0.014, 0.040), (0.007, 0.050), (-0.007, 0.050), (-0.014, 0.040), (-0.031, 0.032), (-0.040, 0.014), (-0.050, 0.010)]
    for s in (-1, 1):
        cx = X(s * (HW - PW / 2))
        q = [(cx - PW / 2 + 0.002, Y(0.080)), (cx - PW / 2 + 0.002, Y(-PD + 0.002)), (cx + PW / 2 - 0.002, Y(-PD + 0.002)), (cx + PW / 2 - 0.002, Y(0.080)), (cx - PW / 2 + 0.002, Y(0.080))]
        sweep(f"Tang_Hoi_{s}", q, [(0.0, zp, "h", "parapet"), (0.0, zp + 0.027, "o", None), (0.005, zp + 0.029, "o", None), (0.005, zp + 0.033, "k", None), (-0.012, zp + 0.033, "k", None)], MT, core, tile=0.146)
        create_crisp_box(f"Nap_Hoi_{s}", (PW - 0.02, 0.126, 0.004), (cx, Y(0.010), zp + 0.030), mat=ochre, parent=core)
        plate(f"Dinh_Hoi_{s}", crest, Y(-PD + 0.008), 0.010, (hv, ochre), core, x0=cx, z0=zp + 0.033, k=7.0, h=0.062)
        for u, v in ((-1, -PD + 0.008), (1, -PD + 0.008), (-1, 0.072), (1, 0.072)):
            urn(f"Binh_{s}_{u}_{v:.2f}", cx + u * (PW / 2 - 0.009), Y(v), zp + 0.033, 0.030, kem, core)
        for q in (1, 2):                                      # cánh cuộn + búp trên tường chắn mái
            urn(f"Bup_{s}_{q}", X(s * (0.156 + 0.052 * (q - 1) * 1.0)), Y(-0.001), zp, 0.024, ochre, core)
            sx = s * (0.156 + 0.052) + (q - 1.5) * 0.050
            t = 1 if q == 1 else -1
            plate(f"Cuon_{s}_{q}", [(-0.018, 0), (0.018, 0), (0.016, 0.016), (0.006, 0.026), (0.001, 0.020), (-0.008, 0.008)][::1] if t > 0 else [(-0.018, 0), (0.018, 0), (0.008, 0.008), (-0.001, 0.020), (-0.006, 0.026), (-0.016, 0.016)], Y(-0.001), 0.007, (hv, ochre), core, x0=X(sx), z0=zp, k=9.0, h=0.040)
    # giữa nóc: bức hoành ba ô, hai mảng đắp giật cấp, tháp nhỏ mái ngói đỏ
    q = [(X(-0.054), Y(0.05)), (X(-0.054), Y(-0.002)), (X(0.054), Y(-0.002)), (X(0.054), Y(0.05))]
    sweep("Hoanh", q, [(0.0, zp - 0.002, "h", "parapet"), (0.0, zp + 0.020, "o", None), (0.004, zp + 0.022, "o", None), (0.004, zp + 0.025, "k", None), (-0.05, zp + 0.025, "k", None)], MT, core, tile=0.108)
    pile = [(0.0, 0), (0.092, 0), (0.090, 0.008), (0.078, 0.013), (0.070, 0.024), (0.056, 0.030), (0.048, 0.043), (0.034, 0.048), (0.0, 0.050)]
    plate("Dap_P", pile, Y(0.004), 0.010, (hv, ochre), core, x0=X(0.054), z0=zp, k=6.0, h=0.066)
    plate("Dap_T", [(-x, z) for x, z in reversed(pile)], Y(0.004), 0.010, (hv, ochre), core, x0=X(-0.054), z0=zp, k=6.0, h=0.066)
    zq = zp + 0.024
    create_crisp_box("Than_Thap", (0.066, 0.070, 0.050), (bx, Y(0.044), zq + 0.025), mat=kem, parent=core)
    create_crisp_box("Hoc_Thap", (0.040, 0.004, 0.026), (bx, Y(0.0085), zq + 0.034), mat=dark, parent=core)
    plate("Dap_Thap", [(-0.030, 0), (0.030, 0), (0.026, 0.012), (0.012, 0.020), (0, 0.030), (-0.012, 0.020), (-0.026, 0.012)], Y(0.004), 0.007, (hv, ochre), core, x0=bx, z0=zq, k=8.0, h=0.044)
    for s in (-1, 1):
        for y in (0.011, 0.077):
            create_crisp_box(f"Tru_Thap_{s}_{y}", (0.008, 0.008, 0.050), (X(s * 0.032), Y(y), zq + 0.025), mat=m["ceramic_blue"] if "ceramic_blue" in m else white, parent=core)
            urn(f"Binh_Thap_{s}_{y}", X(s * 0.034), Y(y), zq + 0.058, 0.022, kem, core)
    create_crisp_box("Phao_Thap", (0.084, 0.088, 0.008), (bx, Y(0.044), zq + 0.054), mat=ochre, parent=core)
    zg = zq + 0.058
    quads("Mai_Thap", [([(X(s * 0.036), Y(0.004), zg), (X(s * 0.036), Y(0.084), zg), (X(0), Y(0.084), zg + 0.048), (X(0), Y(0.004), zg + 0.048)], [(0, 0), (2, 0), (2, 1.5), (0, 1.5)]) for s in (-1, 1)], tile, core)
    for y in (0.006, 0.082):
        quads(f"Hoi_Thap_{y}", [([(X(-0.034), Y(y), zg), (X(0.034), Y(y), zg), (X(0), Y(y), zg + 0.045)], None)], red, core)
    plate("Hoa_Thap", [(-0.026, 0), (0.026, 0), (0.018, 0.012), (0, 0.022), (-0.018, 0.012)], Y(0.003), 0.004, (hv, ochre), core, x0=bx, z0=zg, k=9.0, h=0.034)
    for s in (-1, 1):
        quads(f"Bo_Thap_{s}", [([(X(s * 0.041), Y(0.000), zg - 0.002), (X(s * 0.034), Y(0.000), zg - 0.002), (X(0), Y(0.000), zg + 0.046), (X(0), Y(0.000), zg + 0.055)], None)], kem, core)
    urn("Chop_Thap", bx, Y(0.004), zg + 0.048, 0.030, ochre, core)
    # mái ngói nhiều lớp nối nhau phía sau (tiền điện, chánh điện, nhà tổ)
    for k, (y0, y1, hw, h) in enumerate(((0.012, 0.205, 0.395, 0.060), (0.200, 0.395, 0.385, 0.076), (0.390, 0.600, 0.385, 0.062))):
        z1 = zc + 0.006 if k == 0 else zc + 0.012
        curved_roof(f"Mai_{k}", rect(2 * hw, y1 - y0, bx, Y((y0 + y1) / 2)), rect(2 * hw - 0.17, 0.006, bx, Y((y0 + y1) / 2)), z1, z1 + h, 0.006 if k else 0.0, (tile, ochre, dark), core, nu=4, nv=2, soffit=0.005, hip=0.007)
        create_crisp_box(f"Noc_{k}", (2 * hw - 0.165, 0.008, 0.009), (bx, Y((y0 + y1) / 2), z1 + h + 0.002), mat=ochre, parent=core)
    # cầu thang đôi: chiếu nghỉ ở giữa, hai vế lên từ hai bên, lan can con tiện
    yl, wl, ln = Y(-0.052), 0.046, 0.072
    create_crisp_box("Chieu_Nghi", (2 * wl, 0.056, 0.046), (bx, Y(-0.024), g0 + 0.023), mat=kem, parent=core)
    for s in (-1, 1):
        for k in range(5):
            h = 0.046 * (5 - k) / 6
            create_crisp_box(f"Bac_{s}_{k}", (ln / 5, 0.044, h), (X(s * (wl + ln * (k + 0.5) / 5)), Y(-0.030), g0 + h / 2), mat=white, parent=core)
        a, b = (X(s * wl), yl), (X(s * (wl + ln)), yl)
        quads(f"Ma_Thang_{s}", [([(a[0], yl - 0.001, g0), (b[0], yl - 0.001, g0), (b[0], yl - 0.001, g0 + 0.008), (a[0], yl - 0.001, zf)], None)], ochre, core)
        tex_wall(f"Lan_Can_{s}", (a[0], yl - 0.0012), (b[0], yl - 0.0012), (zf, g0 + 0.008), (zf + 0.026, g0 + 0.034), "balus", 0.55, hv, core)
        for k, (x, z) in enumerate(((wl, zf + 0.030), (wl + ln, g0 + 0.040))):
            create_crisp_box(f"Tru_LC_{s}_{k}", (0.011, 0.011, z - g0), (X(s * x), yl, (z + g0) / 2), mat=ochre, parent=core)
            urn(f"Bup_LC_{s}_{k}", X(s * x), yl, z, 0.016, ochre, core)
    tex_wall("Lan_Can_G", (X(-wl), yl - 0.0012), (X(wl), yl - 0.0012), zf, zf + 0.026, "balus", 0.7, hv, core)

    # ------------------------------------------------------------------ Tượng Phật Di Lặc
    dx, dy = -0.480, 0.150
    w, dpt, h1 = 0.400, 0.300, 0.122
    x0, x1, y0, y1 = dx - w / 2, dx + w / 2, dy - dpt / 2, dy + dpt / 2
    quads("Be_Di_Lac", [([(x0, y0, g0), (x1, y0, g0), (x1, y0, g0 + h1), (x0, y0, g0 + h1)], [(0, 0), (1, 0), (1, 1), (0, 1)])] + [([(*a, g0), (*b, g0), (*b, g0 + h1), (*a, g0 + h1)], [(0, 0.45), (0.12, 0.45), (0.12, 0.98), (0, 0.98)]) for a, b in (((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))], be, core)
    create_crisp_box("Mat_Be", (w + 0.012, dpt + 0.012, 0.008), (dx, dy, g0 + h1 + 0.003), mat=cam, parent=core)
    create_crisp_box("San_Be", (0.34, 0.090, 0.010), (dx, y0 - 0.045, g0 + 0.005), mat=m["granite_red_plain"], parent=core)
    create_crisp_box("Mat_San", (0.346, 0.094, 0.004), (dx, y0 - 0.046, g0 + 0.011), mat=white, parent=core)
    for k in range(2):
        create_crisp_box(f"Bac_DL_{k}", (0.13, 0.011, 0.0085 - 0.0040 * k), (dx, y0 - 0.0975 - 0.011 * k, g0 + 0.00425 - 0.0020 * k), mat=white, parent=core)
    place_sculpted_statue("dong_thap_l1", 0.262, (dx - 0.004, dy + 0.010, g0 + h1 + 0.006), 0.0, core)

    # ------------------------------------------------------------------ Tháp bảy tầng phía sau
    tx, ty, z = -0.205, 0.500, g0
    for k in range(7):
        r, hh = 0.050 - 0.0032 * k, 0.047 - 0.0015 * k
        P = ngon(6, r, tx, ty)
        quads(f"Tang_Thap_{k}", [([(*P[i], z), (*P[(i + 1) % 6], z), (*P[(i + 1) % 6], z + hh), (*P[i], z + hh)], None) for i in range(6)], cam, env)
        quads(f"Cua_Thap_{k}", [([tuple(Vector((*P[i], 0)).lerp(Vector((*P[(i + 1) % 6], 0)), t) * 1 + Vector((((P[i][0] + P[(i + 1) % 6][0]) / 2 - tx) * 0.03, ((P[i][1] + P[(i + 1) % 6][1]) / 2 - ty) * 0.03, z + zz))) for t, zz in ((0.32, 0.008), (0.68, 0.008), (0.68, hh * 0.62), (0.32, hh * 0.62))], None) for i in range(6)], dark, env)
        z += hh
        curved_roof(f"Mai_Thap_{k}", ngon(6, r + 0.015, tx, ty), ngon(6, r - 0.004 if k < 6 else 0.004, tx, ty), z - 0.009, z + (0.001 if k < 6 else 0.028), 0.004, (ngoi_cam, cam, ochre), env, nu=2, nv=1, soffit=0.003, hip=0.003)
    create_cylinder("Chop_Thap_7", 0.004, 0.0008, 0.040, 5, (tx, ty, z + 0.045), mat=ochre, parent=env, bevel=0.0)

    # ------------------------------------------------------------------ Cổng tam quan khảm sành và tường rào phía trước
    fy = -0.585
    sanh = (hv, ochre)
    for tag, cx in (("A", 0.025), ("B", 0.500)):
        w1, zg1, zg2 = 0.066, g0 + 0.060, g0 + 0.098
        F = lambda x: cx + x
        for s in (-1, 1):
            for y in (-0.016, 0.016):
                a, b = (F(s * 0.052 - 0.014), fy + y), (F(s * 0.052 + 0.014), fy + y)
                tex_wall(f"Tru_Cong_{tag}_{s}_{y}", *((a, b) if y < 0 else (b, a)), g0, zg2, "sanh", 0.30, hv, core, off=0.1 * s)
            for e in (-0.014, 0.014):
                a, b = (F(s * 0.052 + e), fy - 0.016), (F(s * 0.052 + e), fy + 0.016)
                tex_wall(f"Tru_Canh_{tag}_{s}_{e}", *((b, a) if e < 0 else (a, b)), g0, zg2, "sanh", 0.30, hv, core)
            create_crisp_box(f"Chan_Tru_{tag}_{s}", (0.036, 0.040, 0.018), (F(s * 0.052), fy, g0 + 0.009), mat=pot, parent=core)
        for y, sg in ((-0.015, 1), (0.015, -1)):
            pts = [(-0.038 * math.cos(t), zg1 + 0.028 * math.sin(t)) for t in (math.pi * q / 8 for q in range(9))]
            f = [([(F(p[0] * sg), fy + y, p[1]), (F(r[0] * sg), fy + y, r[1]), (F(r[0] * sg), fy + y, zg2), (F(p[0] * sg), fy + y, zg2)], [(q[0] * 9, vt_v("sanh", (q[1] - zg1) / 0.042)) for q in (p, r, (r[0], zg2), (p[0], zg2))]) for p, r in zip(pts, pts[1:])]
            quads(f"Vom_Cong_{tag}_{sg}", f, hv, core)
            if sg == 1:
                quads(f"Long_Vom_{tag}", [([(F(p[0]), fy - 0.015, p[1]), (F(p[0]), fy + 0.015, p[1]), (F(r[0]), fy + 0.015, r[1]), (F(r[0]), fy - 0.015, r[1])], None) for p, r in zip(pts, pts[1:])], ochre, core)
        create_crisp_box(f"Phao_Cong_{tag}", (0.150, 0.048, 0.006), (cx, fy, zg2 + 0.003), mat=ochre, parent=core)
        create_crisp_box(f"Lan_Cong_{tag}", (0.140, 0.040, 0.008), (cx, fy, zg2 + 0.010), mat=kem, parent=core)
        z2 = zg2 + 0.014
        box4 = [(F(-0.046), fy - 0.014), (F(0.046), fy - 0.014), (F(0.046), fy + 0.014), (F(-0.046), fy + 0.014)]
        for q in range(4):
            tex_wall(f"Tang2_{tag}_{q}", box4[q], box4[(q + 1) % 4], z2, z2 + 0.050, "sanh", 0.55 if q % 2 == 0 else 0.2, hv, core)
        create_crisp_box(f"Hoc_Tuong_{tag}", (0.024, 0.003, 0.036), (cx, fy - 0.0145, z2 + 0.022), mat=dark, parent=core)
        loft(f"Tuong_Cong_{tag}", [(z2 + 0.004, ngon(6, 0.0055, cx, fy - 0.0175)), (z2 + 0.022, ngon(6, 0.0048, cx, fy - 0.0175)), (z2 + 0.028, ngon(6, 0.0022, cx, fy - 0.0175)), (z2 + 0.034, ngon(6, 0.0028, cx, fy - 0.0175))], white, core, smooth=True)
        for q, (ww, zz) in enumerate(((0.108, z2 + 0.050), (0.090, z2 + 0.066))):
            create_crisp_box(f"Mai_Cong_{tag}_{q}", (ww, 0.044 - 0.006 * q, 0.006), (cx, fy, zz + 0.003), mat=ochre, parent=core)
            if q == 0:
                for t, sg in ((-0.013, 1), (0.013, -1)):
                    tex_wall(f"Co_Cong_{tag}_{sg}", (F(-0.040 * sg), fy + t), (F(0.040 * sg), fy + t), zz + 0.006, zz + 0.016, "relief", 0.7, hv, core)
        plate(f"Rong_{tag}", [(-0.042, 0), (0.042, 0), (0.044, 0.016), (0.034, 0.010), (0.022, 0.013), (0.010, 0.011), (0, 0.022), (-0.010, 0.011), (-0.022, 0.013), (-0.034, 0.010), (-0.044, 0.016)], fy, 0.008, sanh, core, x0=cx, z0=z2 + 0.072, row="sanh", k=8.0, h=0.03)
        for s in (-1, 1):
            urn(f"Bup_Cong_{tag}_{s}", F(s * 0.062), fy, zg2 + 0.014, 0.020, kem, core)
    segs = ((-0.765, -0.048), (0.098, 0.427), (0.573, 0.765))
    for k, (a, b) in enumerate(segs):
        create_crisp_box(f"Chan_Rao_{k}", (b - a, 0.012, 0.010), ((a + b) / 2, fy, g0 + 0.005), mat=pot, parent=env)
        tex_wall(f"Rao_{k}", (a, fy - 0.002), (b, fy - 0.002), g0 + 0.010, g0 + 0.034, "balus", round((b - a) * 7), hv, env)
        create_crisp_box(f"Mu_Rao_{k}", (b - a, 0.008, 0.004), ((a + b) / 2, fy, g0 + 0.036), mat=pot, parent=env)
        n = max(1, round((b - a) / 0.18))
        for q in range(n + 1):
            create_crisp_box(f"Tru_Rao_{k}_{q}", (0.014, 0.016, 0.046), (a + (b - a) * q / n, fy, g0 + 0.023), mat=pot, parent=env)

    # ------------------------------------------------------------------ Sân kiểng: chậu vàng hai hàng dẫn vào chánh điện, vườn cây
    for s in (-1, 1):
        for k in range(4):
            x, y = X(s * (0.118 + 0.012 * k)), -0.215 - 0.082 * k
            r = 0.021 + 0.0015 * k
            create_cylinder(f"Chau_{s}_{k}", r * 0.55, r, 0.020, 8, (x, y, g0 + 0.010), mat=pot, parent=env, bevel=0.0)
            blob(f"Kieng_{s}_{k}", r * 1.12, (x, y, g0 + 0.036), leaf if (k + s) % 2 else leaf2, env, seg=6, rings=5, squash=0.78)
        for k in range(3):                                    # cây cắt tầng sát thềm
            blob(f"Tang_Cay_{s}_{k}", 0.024 - 0.005 * k, (X(s * 0.155), Y(-0.045), g0 + 0.018 + 0.026 * k), leaf, env, seg=6, rings=4, squash=0.55)
    for k, (x, y, h, r, mt) in enumerate(((-0.715, -0.115, 0.120, 0.055, leaf), (-0.330, -0.280, 0.085, 0.042, leaf2), (0.690, -0.330, 0.130, 0.058, leaf2), (-0.225, 0.100, 0.100, 0.044, leaf), (-0.215, 0.300, 0.110, 0.046, leaf2), (-0.380, 0.545, 0.140, 0.055, leaf), (-0.640, 0.530, 0.150, 0.062, leaf))):
        bushy_tree(f"Cay_{k}", h, r, (x, y, g0), m, env, seed=51 + k * 3, leaf=mt)
    for k, (x, y, h) in enumerate(((-0.255, -0.440, 0.190), (-0.690, -0.400, 0.180))):
        create_palm(f"Cau_{k}", h, (x, y, g0), m["wood_dark"], leaf, env, seed=k + 2, fronds=7)
    return finish("dong_thap_l1", keep={"tex_vt_trang_tri": 512, "tex_vt_be_di_lac": 768})


# ===========================================================================
# 9 khối núi đá (22/12/2026, RV-043 nhóm 2). Địa hình tạc sẵn: statue_sculpt/terrains.py
# ===========================================================================
def mat9(key, color, rough=0.8, metal=0.0, glow=0.0, alpha=1.0):
    mt = make_pbr_mat(f"MAT_HD_N9_{key.upper()}", (*color, 1.0), roughness=rough, metallic=metal, emission=(*color, 1.0) if glow else (0, 0, 0, 1), emission_strength=glow)
    if alpha < 1:
        mt.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
        mt.surface_render_method = "BLENDED"
    return mt


def tex9(key, tex, rough=0.8, metal=0.0):
    return make_textured_pbr_mat(f"MAT_HD_N9_{key.upper()}", STATUE_DIR / f"{tex}.png", roughness=rough, metallic=metal)


def world_uv(*mats, k=3.0):
    """Trải lại UV theo kích thước thật cho mọi mặt dùng các vật liệu gạch/đá này (vân đều nhau dù hộp to nhỏ). Gọi ngay trước finish()."""
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not any(s.material in mats for s in o.material_slots):
            continue
        me, M = o.data, o.matrix_world
        uv = me.uv_layers.active or me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            if o.material_slots[p.material_index].material not in mats:
                continue
            n = M.to_3x3() @ p.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            for li in p.loop_indices:
                c = M @ me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = ((c.y if ax == 0 else c.x) * k, (c.y if ax == 2 else c.z) * k)


def gable_roof(name, W, L, z_eave, z_ridge, roof, wall, parent, loc=(0.0, 0.0), axis="y", over=0.02, thick=0.014):
    """Mái hai dốc kín: nóc chạy theo `axis`, hai đầu hồi có tường tam giác."""
    f = (lambda a, b, z: (loc[0] + a, loc[1] + b, z)) if axis == "y" else (lambda a, b, z: (loc[0] - b, loc[1] + a, z))
    w, l, W2, L2 = W / 2, L / 2, W / 2 + over, L / 2 + over
    ze = z_eave - (z_ridge - z_eave) * over / w
    quads(name + "_Hoi", [([f(-w, -l, z_eave), f(w, -l, z_eave), f(0, -l, z_ridge)], None), ([f(w, l, z_eave), f(-w, l, z_eave), f(0, l, z_ridge)], None)], wall, parent)
    fs = []
    for s in (-1, 1):
        a, b, c, d = (s * W2, -L2, ze), (s * W2, L2, ze), (0, L2, z_ridge), (0, -L2, z_ridge)
        up = [(x, y, z + thick) for x, y, z in (a, b, c, d)]
        q = [up, [d, c, b, a], [a, b, up[1], up[0]], [d, a, up[0], up[3]], [b, c, up[2], up[1]]]
        fs += [([f(*p) for p in (r if s > 0 else r[::-1])], None) for r in q]
    quads(name, fs, roof, parent)


def terrain(landmark_id, core, yaw=0.0):
    return place_sculpted_statue(landmark_id, 1.0, (0, 0, 0), yaw, core)


def bars(name, segs, w, mat, parent, h=None):
    """Thanh thép/gỗ thẳng: segs = [(điểm đầu, điểm cuối)], tiết diện w × h, không nắp (8 tam giác mỗi thanh)."""
    h = h or w
    f = []
    for a, b in segs:
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        s = d.cross(Vector((0, 0, 1)))
        s = (s if s.length > 1e-3 else Vector((1, 0, 0))).normalized() * w / 2
        u = s.cross(d).normalized() * h / 2
        c = [-s - u, s - u, s + u, -s + u]
        for k in range(4):
            p, q = c[k], c[(k + 1) % 4]
            f.append(([a + p, a + q, b + q, b + p], None))
    quads(name, f, mat, parent)
    o = bpy.data.objects[name]
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o


def railing(name, path, h, mat, parent, step=0.04, w=0.004, mids=1, closed=False):
    """Lan can theo đường gấp khúc 3D: cột + tay vịn + thanh giữa."""
    pts = [Vector(p) for p in path] + ([Vector(path[0])] if closed else [])
    seg, up = [], Vector((0, 0, 1))
    for a, b in zip(pts, pts[1:]):
        n = max(1, round((b - a).length / step))
        for k in range(1, mids + 2):
            seg.append((a + up * h * k / (mids + 1), b + up * h * k / (mids + 1)))
        for k in range(n + (0 if closed else 1)):
            p = a.lerp(b, k / n)
            seg.append((p, p + up * h * 1.06))
    return bars(name, seg, w, mat, parent)


def person(name, loc, h, shirt, m, parent, hat=None, trousers=None):
    """Người nhỏ: quần, áo, đầu, có thể đội nón lá (~50 tam giác)."""
    x, y, z = loc
    if trousers:
        create_cylinder(f"{name}_Q", h * 0.10, h * 0.11, h * 0.46, 5, (x, y, z + h * 0.23), mat=trousers, parent=parent, bevel=0.0)
    z0, hh = (z + h * 0.44, h * 0.40) if trousers else (z, h * 0.80)
    create_cylinder(f"{name}_A", h * 0.15, h * 0.10, hh, 5, (x, y, z0 + hh / 2), mat=shirt, parent=parent, bevel=0.0)
    blob(f"{name}_D", h * 0.10, (x, y, z + h * 0.90), m["wood_dark"], parent, seg=5, rings=4)
    if hat:
        create_cylinder(f"{name}_N", h * 0.24, h * 0.01, h * 0.13, 7, (x, y, z + h * 1.0), mat=hat, parent=parent, bevel=0.0)


def temple_roof(name, W, D, z_eave, z_ridge, ridge, mats, parent, loc=(0, 0), v_gable=0.52, upturn=0.05, nu=8, nv=4, sag=0.55, flare=0.05, thick=0.007, hip=0.010, horn=0.05, tile=22.0, finial=0.0):
    """Mái nhà rường kiểu hiết sơn (hai mái chảy + hai chái, đầu hồi tam giác), bốn góc cong vút đầu đao.
    W × D = giọt gianh theo x, y; ridge = nửa chiều dài bờ nóc; mats = (ngói, bờ nóc, gầm + đầu hồi)."""
    X0, Y0 = loc
    prof = lambda v: z_eave + (z_ridge - z_eave) * ((1 - sag) * v + sag * v * v)
    edge = lambda v: W / 2 + (ridge - W / 2) * min(1.0, v / v_gable)
    lift = lambda u, v: upturn * abs(u) ** 3.2 * max(0.0, 1 - v / v_gable) ** 1.7
    fl = lambda u, v: 1 + flare * abs(u) ** 4 * max(0.0, 1 - v / v_gable) ** 2

    def front(s, u, v):
        k = fl(u, v)
        return Vector((X0 + edge(v) * u * k, Y0 - s * D / 2 * (1 - v) * k, prof(v) + lift(u, v)))

    def side(s, w, v):
        k = fl(w, v)
        return Vector((X0 + s * edge(v) * k, Y0 + s * D / 2 * (1 - v) * w * k, prof(v) + lift(w, v)))
    down = Vector((0, 0, -thick))
    tiles, under, trim = [], [], []
    us = [-1 + 2 * i / nu for i in range(nu + 1)]
    vs = sorted({round(v_gable * k / 2, 4) for k in range(3)} | {round(v_gable + (1 - v_gable) * k / max(1, nv - 2), 4) for k in range(nv - 1)})
    for s in (1, -1):
        for fn, span, vv in ((front, W, vs), (side, D, [v for v in vs if v <= v_gable + 1e-6])):
            for a, b in zip(us, us[1:]):
                for c, d in zip(vv, vv[1:]):
                    q = [(a, c), (b, c), (b, d), (a, d)]
                    tiles.append(([fn(s, *t) for t in q], [((t[0] * span / 2) * tile, t[1] * D / 2 * tile * 1.15) for t in q]))
                    if c < v_gable * 0.55:
                        under.append(([fn(s, *t) + down for t in reversed(q)], None))
                trim.append(([fn(s, a, 0) + down * 1.6, fn(s, b, 0) + down * 1.6, fn(s, b, 0), fn(s, a, 0)], None))
        g = [Vector((X0 + s * ridge * 0.97, Y0 + t * D / 2 * (1 - v), prof(v) - thick * 0.5)) for t, v in ((-1, v_gable), (1, v_gable))]
        top = Vector((X0 + s * ridge * 0.97, Y0, z_ridge))
        under.append((([g[0], g[1], top] if s > 0 else [g[1], g[0], top]), [(0, 0), (1, 0), (0.5, 1)]))
    quads(f"{name}_Ngoi", tiles, mats[0], parent, smooth=True)
    quads(f"{name}_Gam", under, mats[2], parent)
    quads(f"{name}_Diem", trim, mats[1], parent)
    # bờ nóc, bờ chảy, bờ góc vút thành đầu đao
    seg = []
    n = 6
    rid = [Vector((X0 - ridge * 1.02 + 2.04 * ridge * k / n, Y0, z_ridge + hip * 0.4 + upturn * 0.30 * abs(2 * k / n - 1) ** 3)) for k in range(n + 1)]
    seg += list(zip(rid, rid[1:]))
    for s in (1, -1):
        for u in (-1, 1):
            gable = [front(s, u, v) for v in vs if v >= v_gable - 1e-6]
            corner = [front(s, u, v) for v in sorted(vs, reverse=True) if v <= v_gable + 1e-6]
            out = Vector((corner[-1].x - X0, corner[-1].y - Y0, 0)).normalized()
            seg += list(zip(gable, gable[1:])) + list(zip(corner, corner[1:]))
            p0, p1 = corner[-1], corner[-1] + out * horn * 0.55 + Vector((0, 0, horn * 0.40))
            p2 = p1 + out * horn * 0.12 + Vector((0, 0, horn * 0.62))
            quads(f"{name}_Dao_{s}_{u}", _taper([p0 - out * hip, p1, p2, p2 - out * horn * 0.22 + Vector((0, 0, horn * 0.10))], [hip, hip * 0.85, hip * 0.55, hip * 0.15]), mats[1], parent, smooth=True)
    bars(f"{name}_Bo", [(a, b) for a, b in seg], hip * 0.8, mats[1], parent, h=hip * 1.5)
    if finial:
        for s in (-1, 1):
            b = Vector((X0 + s * ridge * 0.97, Y0, z_ridge + upturn * 0.28))
            quads(f"{name}_Kim_{s}", _taper([b, b + Vector((s * finial * 0.22, 0, finial * 0.45)), b + Vector((s * finial * 0.02, 0, finial * 0.85)), b + Vector((-s * finial * 0.28, 0, finial * 0.92))], [finial * 0.30, finial * 0.24, finial * 0.17, finial * 0.04]), mats[1], parent, smooth=True)


def _taper(path, radii, n=5):
    """Ống thuôn theo đường gấp khúc (đầu đao, kìm nóc)."""
    rings = []
    for i, (p, r) in enumerate(zip(path, radii)):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        a = d.cross(Vector((0.31, 0.95, 0.02))).normalized()
        b = d.cross(a)
        rings.append([p + a * r * math.cos(2 * math.pi * k / n) + b * r * math.sin(2 * math.pi * k / n) for k in range(n)])
    f = [([r0[k], r1[k], r1[(k + 1) % n], r0[(k + 1) % n]], None) for r0, r1 in zip(rings, rings[1:]) for k in range(n)]
    f.append((list(rings[-1]), [(0, 0)] * n))
    return f


def letters(name, text, size, loc, mat, parent, depth=0.004, tilt=0.0):
    """Chữ nổi 3D (phông Be Vietnam Pro) quay mặt ra trước."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.extrude, cu.resolution_u = text, size, depth, 1
    cu.align_x, cu.align_y = "CENTER", "BOTTOM_BASELINE"
    cu.font = bpy.data.fonts.load(str(STATUE_DIR.parent / "fonts" / "BeVietnamPro-Bold.ttf"), check_existing=True)
    tmp = bpy.data.objects.new(name + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True)
    me.materials.clear(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.location, o.rotation_euler = loc, (math.pi / 2 - tilt, 0, 0)
    link_to_parent(o, parent)
    return o


def prism_stone(name, face_mat, side_mat, base, h, loc, parent, sides=3, yaw=0.0):
    """Chóp tam giác/tứ giác có một mặt chữ quay ra trước (mặt đầu tiên)."""
    a0 = -math.pi / 2 - math.pi / sides + yaw
    r = base / (2 * math.sin(math.pi / sides))
    P = [Vector((loc[0] + r * math.cos(a0 + 2 * math.pi * k / sides), loc[1] + r * math.sin(a0 + 2 * math.pi * k / sides), loc[2])) for k in range(sides)]
    top = Vector((loc[0], loc[1], loc[2] + h))
    quads(f"{name}_Chu", [([P[0], P[1], top], [(0, 0), (1, 0), (0.5, 1)])], face_mat, parent)
    quads(f"{name}_Ben", [([P[k], P[(k + 1) % sides], top], [(0, 0), (1, 0), (0.5, 1)]) for k in range(1, sides)], side_mat, parent)


SAMPAN = [(-1.0, 0.34, 0.012, 0.022), (-0.72, 0.74, 0.002, 0.018), (0.0, 1.0, 0.0, 0.015), (0.72, 0.74, 0.002, 0.018), (1.0, 0.30, 0.014, 0.024)]


def sampan(name, L, loc, yaw, hull, inside, m, parent, crew):
    """Thuyền nan/thuyền tôn chở khách: crew = [(t dọc thuyền, màu áo, nón hoặc None)]; người chèo ở đuôi."""
    k = L / 0.17
    g, deck = boat_hull(name, L, L * 0.27, [(t, b, zk * k, zd * k) for t, b, zk, zd in SAMPAN], hull, parent, loc, yaw)
    quads(f"{name}_Long", [([(x, y * 0.86, z - 0.004 * k) for x, y, z in q], None) for q, _ in deck], inside, g)
    for i, (t, shirt, hat) in enumerate(crew):
        person(f"{name}_K{i}", (t * L / 2, 0.0, 0.010 * k), 0.034 * k, shirt, m, g, hat=hat)
    bars(f"{name}_Cheo", [((crew[0][0] * L / 2, s * L * 0.06, 0.030 * k), (crew[0][0] * L / 2 - 0.02 * k, s * L * 0.30, 0.004 * k)) for s in (-1, 1)], 0.0026 * k, m["wood_dark"], g)
    return g


# ---------------------------------------------------------------------------
# NINH BÌNH L3 — Tràng An, hành cung Vũ Lâm
# ---------------------------------------------------------------------------
def build_ninh_binh_l3():
    m, core, env = begin("ninh_binh_l3")
    water = mat9("nuoc_trang_an", (0.035, 0.090, 0.050), 0.10)
    roof, stone, dark = tex9("ngoi_sam", "tex_mai_ngoi_sam", 0.80), mat9("da_thuy_dinh", (0.150, 0.150, 0.140), 0.85), mat9("bo_noc", (0.085, 0.088, 0.085), 0.85)
    vest, non = mat9("ao_phao", (0.85, 0.20, 0.03), 0.8), mat9("non_la", (0.78, 0.66, 0.42), 0.9)
    create_crisp_box("LakeBed", (1.555, 1.235, 0.030), (0, 0, 0.015), mat=mat9("day_ho", (0.045, 0.060, 0.032), 0.95), parent=env)
    create_sculpted_wave_sea("Lake", 1.55, 1.23, thickness=0.044, seg_x=18, seg_y=14, amp=0.0022, mat=water, parent=env)
    terrain("ninh_binh_l3", core)
    # thuỷ đình hai tầng mái: bệ đá thấp giữa nước, để trống bốn phía
    x, y = -0.10, -0.10
    create_crisp_box("TD_Be", (0.290, 0.240, 0.028), (x, y, 0.052), mat=stone, parent=core)
    create_crisp_box("TD_San", (0.262, 0.212, 0.012), (x, y, 0.072), mat=stone, parent=core)
    for i, a in enumerate((-0.105, -0.042, 0.042, 0.105)):
        for j, b in enumerate((-0.080, -0.028, 0.028, 0.080)):
            if i in (0, 3) or j in (0, 3):
                create_cylinder(f"TD_Cot_{i}_{j}", 0.0078, 0.0070, 0.120, 6, (x + a, y + b, 0.136), mat=stone, parent=core, bevel=0.0)
    create_crisp_box("TD_Xa", (0.236, 0.186, 0.014), (x, y, 0.194), mat=dark, parent=core)
    temple_roof("TD_Mai1", 0.345, 0.285, 0.200, 0.282, 0.085, (roof, dark, dark), core, (x, y), v_gable=0.70, upturn=0.026, horn=0.034, hip=0.0075, sag=0.5)
    create_crisp_box("TD_CoDiem", (0.150, 0.110, 0.070), (x, y, 0.264), mat=stone, parent=core)
    for k in range(6):
        create_crisp_box(f"TD_CuaSo_{k}", (0.016, 0.004, 0.026), (x - 0.055 + k * 0.022, y - 0.056, 0.274), mat=dark, parent=core)
    temple_roof("TD_Mai2", 0.250, 0.200, 0.290, 0.372, 0.066, (roof, dark, dark), core, (x, y), v_gable=0.50, upturn=0.024, horn=0.030, hip=0.0075, sag=0.5, finial=0.026)
    hull, inside = mat9("thuyen_xanh", (0.050, 0.110, 0.085), 0.6), mat9("long_thuyen", (0.30, 0.22, 0.13), 0.9)
    blue = mat9("ao_cheo", (0.10, 0.34, 0.38), 0.85)
    for k, (bx, by, yaw, n) in enumerate(((0.36, -0.34, 172, 4), (-0.40, -0.42, 20, 4), (0.12, -0.50, 200, 3), (0.30, -0.12, 150, 3))):
        crew = [(-0.72, blue, non)] + [(-0.25 + 0.36 * j, vest, non if (j + k) % 2 else None) for j in range(n - 1)]
        sampan(f"Thuyen_{k}", 0.165, (bx, by, 0.040), yaw, hull, inside, m, env, crew)
    return finish("ninh_binh_l3")


# ---------------------------------------------------------------------------
# THÁI NGUYÊN L3 — Hồ Ba Bể, đảo Bà Góa
# ---------------------------------------------------------------------------
def build_thai_nguyen_l3():
    m, core, env = begin("thai_nguyen_l3")
    create_crisp_box("LakeBed", (1.555, 1.235, 0.030), (0, 0, 0.015), mat=mat9("day_ho", (0.03, 0.10, 0.07), 0.95), parent=env)
    create_sculpted_wave_sea("Lake", 1.55, 1.23, thickness=0.044, seg_x=18, seg_y=14, amp=0.0024, mat=mat9("nuoc_ba_be", (0.030, 0.190, 0.115), 0.10), parent=env)
    terrain("thai_nguyen_l3", core)
    wood, cham = mat9("doc_moc", (0.28, 0.17, 0.09), 0.85), mat9("ao_cham", (0.025, 0.030, 0.060), 0.9)
    dug = [(-1.0, 0.25, 0.016, 0.021), (-0.80, 0.80, 0.003, 0.016), (0.0, 1.0, 0.0, 0.013), (0.80, 0.80, 0.003, 0.016), (1.0, 0.20, 0.018, 0.023)]
    for k, (x, y, yaw) in enumerate(((-0.42, -0.40, -6), (-0.28, -0.30, -4))):
        g, deck = boat_hull(f"DocMoc_{k}", 0.30, 0.026, dug, wood, env, (x, y, 0.041), yaw)
        quads(f"DocMoc_{k}_Long", [([(a, b * 0.8, c - 0.004) for a, b, c in q], None) for q, _ in deck], m["wood_dark"], g)
        person(f"DocMoc_{k}_Nguoi", (-0.115, 0, 0.012), 0.068, cham, m, g, trousers=cham)
        bars(f"DocMoc_{k}_Sao", [((-0.105, 0.012, 0.072), (-0.135, 0.030, -0.004))], 0.003, wood, g)
    # thuyền máy chở khách: thân xanh dương, mái bạt trắng
    navy, white, vest = mat9("than_xanh", (0.030, 0.085, 0.330), 0.5), mat9("mai_bat", (0.82, 0.84, 0.86), 0.7), mat9("ao_phao", (0.85, 0.20, 0.03), 0.8)
    for k, (x, y, yaw, L) in enumerate(((0.47, -0.38, 184, 0.26), (0.46, -0.10, 170, 0.20))):
        s = L / 0.26
        g, deck = boat_hull(f"ThuyenMay_{k}", L, 0.054 * s, [(-1.0, 0.70, 0.004 * s, 0.024 * s), (-0.6, 1.0, 0.0, 0.022 * s), (0.35, 1.0, 0.0, 0.023 * s), (0.75, 0.62, 0.006 * s, 0.028 * s), (1.0, 0.08, 0.022 * s, 0.036 * s)], navy, env, (x, y, 0.040), yaw)
        quads(f"ThuyenMay_{k}_San", [([(a, b * 0.90, c - 0.005 * s) for a, b, c in q], None) for q, _ in deck], inside_mat(), g)
        F = []
        for j in range(4):
            t0, t1 = -1 + j / 2, -0.5 + j / 2
            p = lambda u, t: (u * L, t * 0.030 * s, (0.066 + 0.008 * (1 - t * t)) * s)
            q = [p(-0.44, t0), p(0.26, t0), p(0.26, t1), p(-0.44, t1)]
            F += [(q, None), ([(a, b, c - 0.0025) for a, b, c in reversed(q)], None)]
        quads(f"ThuyenMay_{k}_Mai", F, white, g)
        bars(f"ThuyenMay_{k}_Cot", [((u * L, t * 0.025 * s, 0.020 * s), (u * L, t * 0.025 * s, 0.068 * s)) for u in (-0.42, -0.08, 0.24) for t in (-1, 1)], 0.0028 * s, white, g)
        for j in range(4):
            person(f"ThuyenMay_{k}_Khach_{j}", ((-0.32 + 0.15 * j) * L, (-1) ** j * 0.010 * s, 0.018 * s), 0.036 * s, vest, m, g)
    return finish("thai_nguyen_l3")


def inside_mat():
    return mat9("long_thuyen", (0.30, 0.22, 0.13), 0.9)


# ---------------------------------------------------------------------------
# CAO BẰNG L3 — Pác Bó: suối Lê-nin, hang Cốc Bó, bàn đá
# ---------------------------------------------------------------------------
def build_cao_bang_l3():
    m, core, env = begin("cao_bang_l3")
    rng = random.Random(1941)
    jade, foam = mat9("suoi_le_nin", (0.020, 0.230, 0.215), 0.08), mat9("bot_nuoc", (0.80, 0.90, 0.90), 0.6)
    pave, stone, wood = mat9("ke_da", (0.42, 0.37, 0.28), 0.92), mat9("ban_da", (0.33, 0.32, 0.29), 0.90), mat9("phan_go", (0.24, 0.13, 0.06), 0.85)
    create_crisp_box("Bed", (1.555, 1.235, 0.030), (0, 0, 0.015), mat=mat9("day_suoi", (0.05, 0.16, 0.13), 0.95), parent=env)
    # mặt nước trên đập và dưới đập
    X = 0.36
    f = []
    for a, b, z in ((-0.775, X, 0.058), (X + 0.022, 0.775, 0.040)):
        n = 10 if a < 0 else 5
        for i in range(n):
            for j in range(8):
                P = lambda i, j: (a + (b - a) * i / n, -0.615 + 0.80 * j / 8, z + 0.0016 * math.sin(i * 2.1 + j * 1.3))
                f.append(([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], None))
        f.append(([(a, -0.615, 0.0), (b, -0.615, 0.0), (b, -0.615, z), (a, -0.615, z)], None))
    f += [([(-0.775, 0.185, 0), (-0.775, -0.615, 0), (-0.775, -0.615, 0.058), (-0.775, 0.185, 0.058)], None), ([(0.775, -0.615, 0), (0.775, 0.185, 0), (0.775, 0.185, 0.040), (0.775, -0.615, 0.040)], None)]
    quads("Suoi", f, jade, env, smooth=False)
    create_crisp_box("Dap", (0.020, 0.52, 0.060), (X + 0.012, -0.20, 0.031), mat=stone, parent=env)
    fall = []
    for j in range(18):
        y0, y1 = -0.475 + j * 0.029, -0.475 + (j + 1) * 0.029
        fall += [([(X - 0.004, y1, 0.0600), (X - 0.004, y0, 0.0600), (X + 0.024, y0, 0.0625), (X + 0.024, y1, 0.0625)], None), ([(X + 0.024, y1, 0.0625), (X + 0.024, y0, 0.0625), (X + 0.034 + 0.005 * math.sin(j * 1.7), y0, 0.0400), (X + 0.034 + 0.005 * math.sin((j + 1) * 1.7), y1, 0.0400)], None)]
    quads("Thac", fall, foam, env)
    for k in range(16):
        blob(f"Bot_{k}", rng.uniform(0.009, 0.017), (X + rng.uniform(0.036, 0.075), -0.45 + k * 0.031, 0.040), foam, env, seg=6, rings=4, squash=0.45)
    terrain("cao_bang_l3", core)
    # bờ kè lát đá bên này suối, dải cỏ sát mép trước
    edge = [(-0.775 + 1.55 * k / 26, -0.478 + 0.010 * math.sin(k * 1.9) + 0.007 * math.sin(k * 4.3)) for k in range(27)]
    f, g_ = [], []
    for (xa, ya), (xb, yb) in zip(edge, edge[1:]):
        f += [([(xa, -0.585, 0.072), (xb, -0.585, 0.072), (xb, yb, 0.072), (xa, ya, 0.072)], [(xa * 3.2, 0), (xb * 3.2, 0), (xb * 3.2, (yb + 0.585) * 3.2), (xa * 3.2, (ya + 0.585) * 3.2)]),
              ([(xb, yb, 0.030), (xa, ya, 0.030), (xa, ya, 0.072), (xb, yb, 0.072)], [(xb * 3.2, 0), (xa * 3.2, 0), (xa * 3.2, 0.14), (xb * 3.2, 0.14)])]
        g_.append(([(xa, -0.616, 0.074), (xb, -0.616, 0.074), (xb, -0.584 + 0.006 * math.sin(xb * 37), 0.074), (xa, -0.584 + 0.006 * math.sin(xa * 37), 0.074)], None))
    g_ += [([(-0.775, -0.616, 0), (0.775, -0.616, 0), (0.775, -0.616, 0.074), (-0.775, -0.616, 0.074)], None)] + [(q, None) for q in ([(-0.776, -0.48, 0), (-0.776, -0.616, 0), (-0.776, -0.616, 0.073), (-0.776, -0.48, 0.073)], [(0.776, -0.616, 0), (0.776, -0.48, 0), (0.776, -0.48, 0.073), (0.776, -0.616, 0.073)])]
    quads("Ke_LatDa", f, m["lat_da"], env)
    bushes = (mat9("bui_1", (0.040, 0.095, 0.022), 0.95), mat9("bui_2", (0.075, 0.140, 0.030), 0.95))
    quads("Ke_Co", g_, mat9("co_bo_ke", (0.085, 0.165, 0.045), 0.95), env)
    for k in range(9):
        bush(f"BuiCo_{k}", rng.uniform(0.020, 0.032), (-0.70 + k * 0.175 + rng.uniform(-0.03, 0.03), -0.600, 0.080), bushes[k % 2], env, seed=k)
    # chữ vàng ở chân vách
    letters("Chu_SuoiLeNin", "SUỐI LÊ-NIN", 0.066, (0.150, -0.010, 0.070), mat9("chu_vang", (0.90, 0.62, 0.10), 0.5, 0.0, 0.25), core, depth=0.005)
    create_crisp_box("Chu_Be", (0.420, 0.026, 0.026), (0.150, -0.005, 0.058), mat=stone, parent=core)
    # bàn đá Bác Hồ làm việc: phiến đá phẳng kê trên hòn đá, hai ghế đá
    bx, by, bz = -0.42, -0.440, 0.078
    loft("BanDa_ThemDa", [(0.030, ngon(9, 0.128, bx, by)), (bz, ngon(9, 0.118, bx, by))], stone, core)
    for s in (-1, 1):
        loft(f"BanDa_Chan_{s}", [(bz, ngon(6, 0.019, bx + s * 0.034, by, 0.4)), (bz + 0.036, ngon(6, 0.015, bx + s * 0.034, by, 0.4))], stone, core)
    top = [(bx + (0.074 + 0.007 * math.sin(k * 2.3)) * math.cos(k * math.pi / 5), by + (0.044 + 0.006 * math.cos(k * 1.7)) * math.sin(k * math.pi / 5)) for k in range(10)]
    slab = mat9("mat_ban_da", (0.47, 0.45, 0.40), 0.85)
    loft("BanDa_Mat", [(bz + 0.036, top), (bz + 0.048, top)], slab, core)
    for k, (dx, dy, r) in enumerate(((0.0, 0.074, 0.022), (-0.098, 0.004, 0.019))):
        loft(f"BanDa_Ghe_{k}", [(bz, ngon(7, r, bx + dx, by + dy, k)), (bz + 0.024, ngon(7, r * 0.88, bx + dx, by + dy, k))], stone, core)
    # bậc đá lên cửa hang, phản gỗ trong hang
    for k in range(4):
        create_crisp_box(f"BacHang_{k}", (0.105 - 0.010 * k, 0.022, 0.016), (-0.19 + 0.004 * (-1) ** k, -0.052 + 0.020 * k, 0.058 + 0.013 * k), mat=pave, parent=core)
    create_crisp_box("PhanGo", (0.066, 0.030, 0.005), (-0.178, 0.118, 0.122), mat=wood, parent=core)
    bars("PhanGo_Chan", [((-0.178 + a, 0.118 + b, 0.098), (-0.178 + a, 0.118 + b, 0.121)) for a in (-0.028, 0.028) for b in (-0.011, 0.011)], 0.004, wood, core)
    shirts = [mat9("ao_vang", (0.75, 0.55, 0.15), 0.85), mat9("ao_xanh", (0.20, 0.35, 0.60), 0.85), mat9("ao_trang", (0.80, 0.80, 0.78), 0.85)]
    trou = mat9("quan_sam", (0.05, 0.06, 0.09), 0.9)
    for k, (px, py) in enumerate(((0.04, -0.545), (0.085, -0.535), (-0.13, 0.030), (0.58, -0.545))):
        person(f"Khach_{k}", (px, py, 0.074 if py < -0.1 else 0.098), 0.060, shirts[k % 3], m, env, trousers=trou)
    return finish("cao_bang_l3")


# ---------------------------------------------------------------------------
# LAI CHÂU L2 — Cầu kính Rồng Mây, đèo Ô Quy Hồ
# ---------------------------------------------------------------------------
def build_lai_chau_l2():
    m, core, env = begin("lai_chau_l2")
    terrain("lai_chau_l2", core)
    steel, blue, dark = mat9("thep_xam", (0.50, 0.53, 0.55), 0.45, 0.35), mat9("thep_xanh", (0.10, 0.36, 0.50), 0.5, 0.2), mat9("san_thep", (0.16, 0.18, 0.20), 0.6, 0.2)
    glass, box = mat9("kinh", (0.45, 0.78, 0.88), 0.05, 0.1), mat9("hop_thang", (0.40, 0.43, 0.46), 0.6)
    y, x0, z0, zd = -0.02, -0.16, 0.100, 0.570
    # tháp thang máy giàn thép
    w, d = 0.044, 0.040
    legs = [(-w, -d), (w, -d), (w, d), (-w, d)]
    seg, thin, n = [((x0 + a, y + b, z0), (x0 + a, y + b, zd + 0.045)) for a, b in legs], [], 9
    for k in range(n):
        a, b = z0 + (zd - z0) * k / n, z0 + (zd - z0) * (k + 1) / n
        for i in range(4):
            p, q = legs[i], legs[(i + 1) % 4]
            thin += [((x0 + p[0], y + p[1], b), (x0 + q[0], y + q[1], b)), ((x0 + (p if k % 2 else q)[0], y + (p if k % 2 else q)[1], a), (x0 + (q if k % 2 else p)[0], y + (q if k % 2 else p)[1], b))]
    bars("Thap_Cot", seg, 0.0085, steel, core)
    bars("Thap_Giang", thin, 0.0042, steel, core)
    create_crisp_box("Thap_Be", (0.150, 0.140, 0.030), (x0, y, 0.108), mat=m["concrete_old"], parent=core)
    create_crisp_box("Thap_GiengThang", (0.030, 0.028, zd - z0), (x0, y, (zd + z0) / 2), mat=box, parent=core)
    create_crisp_box("Thap_HopMay", (0.094, 0.086, 0.105), (x0, y, zd + 0.092), mat=box, parent=core)
    # cầu giàn từ sườn núi ra tháp, mái vòm xanh
    xa, xb, h, hw = x0 + w, 0.555, 0.062, 0.036
    np_ = 11
    main, web = [], []
    xs = [xa + (xb - xa) * k / np_ for k in range(np_ + 1)]
    for s in (-1, 1):
        for z in (zd - 0.030, zd + h - 0.030):
            main.append(((xa, y + s * hw, z), (xb, y + s * hw, z)))
        for k in range(np_ + 1):
            web.append(((xs[k], y + s * hw, zd - 0.030), (xs[k], y + s * hw, zd + h - 0.030)))
            if k < np_:
                a, b = (zd - 0.030, zd + h - 0.030) if k % 2 else (zd + h - 0.030, zd - 0.030)
                web.append(((xs[k], y + s * hw, a), (xs[k + 1], y + s * hw, b)))
    for k in range(np_ + 1):
        web.append(((xs[k], y - hw, zd - 0.030), (xs[k], y + hw, zd - 0.030)))
    bars("Cau_Bien", main, 0.0080, steel, core)
    bars("Cau_Giang", web, 0.0042, blue, core)
    create_crisp_box("Cau_San", (xb - xa + 0.05, hw * 1.8, 0.005), ((xa + xb) / 2 + 0.02, y, zd - 0.022), mat=dark, parent=core)
    vom = []
    for k in range(5):
        a, b = math.pi * k / 5, math.pi * (k + 1) / 5
        P = lambda x, t: (x, y - math.cos(t) * hw * 1.05, zd + h - 0.030 + math.sin(t) * 0.022)
        vom += [([P(xa, b), P(xb, b), P(xb, a), P(xa, a)], None), ([(c, d_, e - 0.003) for c, d_, e in (P(xa, a), P(xb, a), P(xb, b), P(xa, b))], None)]
    quads("Cau_Mai", vom, blue, core)
    # sàn kính vươn ra vực
    gx0, gx1, gw = x0 - 0.300, x0 - w, 0.066
    create_crisp_box("SanKinh_Khung", (gx1 - gx0, gw * 2, 0.007), ((gx0 + gx1) / 2, y, zd - 0.027), mat=steel, parent=core)
    for i in range(5):
        for j in range(2):
            create_crisp_box(f"SanKinh_{i}_{j}", (0.043, 0.054, 0.004), (gx0 + 0.030 + i * 0.0495, y - 0.031 + j * 0.062, zd - 0.0215), mat=glass, parent=core)
    railing("SanKinh_LanCan", [(gx1, y - gw, zd - 0.022), (gx0, y - gw, zd - 0.022), (gx0, y + gw, zd - 0.022), (gx1, y + gw, zd - 0.022)], 0.030, steel, core, step=0.030, w=0.0028)
    brace = []
    for s in (-1, 1):
        a, b, c = Vector((gx0 + 0.055, y + s * gw * 0.8, zd - 0.030)), Vector((x0 - w, y + s * d, zd - 0.215)), Vector((x0 - w, y + s * d, zd - 0.030))
        a2 = a + Vector((0.055, 0, 0))
        b2 = b + Vector((0, 0, 0.055))
        brace += [(a, b), (a2, b2)] + [(a.lerp(b, k / 6), a2.lerp(b2, (k + 0.5) / 6)) for k in range(6)] + [(a2.lerp(b2, (k + 0.5) / 6), a.lerp(b, (k + 1) / 6)) for k in range(6)]
    bars("SanKinh_Chong", brace, 0.0046, steel, core)
    # chân chống giàn xiên phía sườn núi
    st = []
    for s in (-1, 1):
        a, b = Vector((0.125, y + s * hw, zd - 0.032)), Vector((0.345, y + s * hw * 1.4, 0.255))
        a2, b2 = a + Vector((0.055, 0, 0)), b + Vector((0.040, 0, 0.012))
        st += [(a, b), (a2, b2)] + [(a.lerp(b, k / 8), a2.lerp(b2, (k + 0.5) / 8)) for k in range(8)] + [(a2.lerp(b2, (k + 0.5) / 8), a.lerp(b, (k + 1) / 8)) for k in range(8)]
    bars("ChanXien", st, 0.0046, steel, core)
    create_crisp_box("ChanXien_Mong", (0.085, 0.125, 0.030), (0.365, y, 0.252), mat=m["concrete_old"], parent=core)
    # nhà ga đầu cầu trên sườn núi
    create_crisp_box("NhaGa", (0.150, 0.110, 0.060), (0.635, y, zd + 0.010), mat=m["concrete_white"], parent=core)
    create_crisp_box("NhaGa_Kinh", (0.110, 0.004, 0.030), (0.635, y - 0.057, zd + 0.012), mat=dark, parent=core)
    create_crisp_box("NhaGa_Mai", (0.170, 0.130, 0.010), (0.635, y, zd + 0.045), mat=blue, parent=core)
    cols = [mat9("ao_do", (0.75, 0.07, 0.05), 0.85), mat9("ao_vang", (0.85, 0.60, 0.12), 0.85), mat9("ao_trang", (0.80, 0.80, 0.78), 0.85)]
    trou = mat9("quan_sam", (0.05, 0.06, 0.09), 0.9)
    for k, (a, b) in enumerate(((-0.27, -0.05), (-0.245, -0.04), (-0.20, 0.03), (-0.14, -0.045), (-0.09, 0.02), (-0.225, 0.045))):
        person(f"Khach_{k}", (x0 + a, y + b, zd - 0.020), 0.032, cols[k % 3], m, env, trousers=trou)
    return finish("lai_chau_l2")


# ---------------------------------------------------------------------------
# QUẢNG NINH L2 — Chùa Đồng, đỉnh Yên Tử
# ---------------------------------------------------------------------------
def build_quang_ninh_l2():
    m, core, env = begin("quang_ninh_l2")
    terrain("quang_ninh_l2", core)
    bronze, roof = mat9("dong_sam", (0.105, 0.085, 0.062), 0.48, 0.40), tex9("ngoi_dong", "tex_mai_ngoi_sam", 0.55, 0.30)
    wall, base = tex9("vach_song", "tex_yt_vach_song", 0.6, 0.25), mat9("be_da", (0.23, 0.215, 0.185), 0.92)
    x, y, z = 0.02, 0.150, 0.405
    loft("Be_Da", [(z - 0.03, rect(0.470, 0.372, x, y)), (z + 0.050, rect(0.455, 0.360, x, y))], base, core)
    create_crisp_box("Be_Dong1", (0.480, 0.385, 0.012), (x, y, z + 0.056), mat=bronze, parent=core)
    create_crisp_box("Be_Dong2", (0.455, 0.362, 0.022), (x, y, z + 0.073), mat=bronze, parent=core)
    zf, hc = z + 0.084, 0.118
    W, D = 0.395, 0.305                      # 4 cột x 3 cột
    cx, cy = (-W / 2, -W / 6, W / 6, W / 2), (-D / 2, -D / 6, D / 6, D / 2)
    for i, a in enumerate(cx):
        for j, b in enumerate(cy):
            if i in (0, 3) or j in (0, 3) or j == 1:
                create_cylinder(f"Cot_{i}_{j}", 0.0085, 0.0078, hc, 7, (x + a, y + b, zf + hc / 2), mat=bronze, parent=core, bevel=0.0)
    f = []
    P = lambda a, b, h: (x + a, y + b, zf + h)
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for i in range(3):                       # vách sau 3 gian, vách trước lùi vào sau hàng cột hiên, để trống gian giữa
        f.append(([P(cx[i + 1], cy[3], 0), P(cx[i], cy[3], 0), P(cx[i], cy[3], hc), P(cx[i + 1], cy[3], hc)], uv))
        if i != 1:
            f.append(([P(cx[i], cy[1], 0), P(cx[i + 1], cy[1], 0), P(cx[i + 1], cy[1], hc), P(cx[i], cy[1], hc)], uv))
    for j in range(1, 3):
        for s in (-1, 1):
            a = s * W / 2
            q = [P(a, cy[j + 1], 0), P(a, cy[j], 0), P(a, cy[j], hc), P(a, cy[j + 1], hc)]
            f.append((q if s < 0 else [q[1], q[0], q[3], q[2]], uv))
    quads("Vach", f, wall, core)
    create_crisp_box("LongToi", (W * 0.98, D * 0.60, hc * 0.96), (x, y + D * 0.185, zf + hc * 0.48), mat=mat9("long_toi", (0.012, 0.010, 0.008), 0.9), parent=core)
    for s in (-1, 1):
        create_crisp_box(f"Xa_{s}", (W + 0.030, 0.012, 0.012), (x, y + s * D / 2, zf + hc - 0.004), mat=bronze, parent=core)
        create_crisp_box(f"XaH_{s}", (0.012, D + 0.030, 0.012), (x + s * W / 2, y, zf + hc - 0.004), mat=bronze, parent=core)
    temple_roof("Mai", 0.560, 0.462, zf + hc - 0.012, zf + hc + 0.142, 0.168, (roof, bronze, bronze), core, (x, y), v_gable=0.66, upturn=0.044, nu=10, nv=5, horn=0.062, hip=0.0105, sag=0.55, flare=0.055, tile=15.0, finial=0.050)
    # ban thờ trước chùa: hoa, quả, lư hương
    create_crisp_box("BanTho", (0.190, 0.040, 0.030), (x, y - D / 2 - 0.004, zf + 0.015), mat=bronze, parent=core)
    gold, fl = m["gold_tier"], (m["flower_yellow"], m["poinciana_red"], m["flower_yellow"])
    for k in range(7):
        blob(f"HoaQua_{k}", 0.0105 if k % 2 else 0.0135, (x - 0.081 + k * 0.027, y - D / 2 - 0.006, zf + 0.039), fl[k % 3], core, seg=6, rings=4)
    create_cylinder("LuHuong", 0.012, 0.016, 0.022, 8, (x, y - D / 2 - 0.040, z + 0.095), mat=gold, parent=core, bevel=0.0)
    for s in (-1, 1):
        create_cylinder(f"LoHoa_{s}", 0.008, 0.012, 0.026, 6, (x + s * 0.125, y - D / 2 - 0.006, zf + 0.013), mat=mat9("lo_men", (0.12, 0.25, 0.50), 0.3), parent=core, bevel=0.0)
        blob(f"LoHoa_{s}_H", 0.020, (x + s * 0.125, y - D / 2 - 0.006, zf + 0.042), m["flower_yellow"], core, seg=7, rings=4)
    # chuông (trái) và khánh (phải) treo giá gỗ hai bên
    wood = mat9("gia_go", (0.20, 0.075, 0.040), 0.7)
    for s in (-1, 1):
        gx, gy, gz = x + s * 0.292, y - 0.085, 0.408
        bars(f"Gia_{s}", [((gx, gy - 0.036, gz), (gx, gy - 0.036, gz + 0.115)), ((gx, gy + 0.036, gz), (gx, gy + 0.036, gz + 0.115)), ((gx, gy - 0.048, gz + 0.112), (gx, gy + 0.048, gz + 0.112)), ((gx, gy - 0.036, gz + 0.022), (gx, gy + 0.036, gz + 0.022))], 0.0085, wood, core)
        if s < 0:
            create_cylinder("Chuong", 0.021, 0.014, 0.052, 9, (gx, gy, gz + 0.074), mat=bronze, parent=core, bevel=0.0)
            blob("Chuong_Dinh", 0.0140, (gx, gy, gz + 0.099), bronze, core, seg=9, rings=4, squash=0.6)
        else:
            quads("Khanh", [([(gx + o, gy + a, gz + b) for a, b in q], None) for o, pts in ((-0.003, 1), (0.003, -1)) for q in [[(-0.024, 0.062), (0.0, 0.050), (0.024, 0.062), (0.017, 0.092), (0.0, 0.099), (-0.017, 0.092)][::pts]]], bronze, core)
    # lan can bên lối lên và quanh mặt bằng phía sau
    rail = mat9("lan_can", (0.30, 0.24, 0.15), 0.8)
    railing("LanCanSau", [(-0.300, 0.320, 0.410), (-0.300, 0.385, 0.410), (0.340, 0.385, 0.410), (0.340, 0.300, 0.410)], 0.042, rail, env, step=0.064, w=0.0052)
    trou, shirts = mat9("quan_sam", (0.05, 0.06, 0.09), 0.9), [mat9("ao_do", (0.75, 0.07, 0.05), 0.85), mat9("ao_nau", (0.36, 0.20, 0.09), 0.9), mat9("ao_xanh", (0.20, 0.35, 0.60), 0.85)]
    for k, (a, b, c) in enumerate(((-0.10, -0.085, 0.414), (0.175, -0.080, 0.414), (0.215, -0.060, 0.414))):
        person(f"Khach_{k}", (a, b, c), 0.115 * 0.72, shirts[k % 3], m, env, trousers=trou)
    return finish("quang_ninh_l2")


# ---------------------------------------------------------------------------
# THANH HOÁ L1 — Cầu Hàm Rồng qua sông Mã
# ---------------------------------------------------------------------------
def build_thanh_hoa_l1():
    m, core, env = begin("thanh_hoa_l1")
    create_crisp_box("RiverBed", (1.555, 1.235, 0.030), (0, 0, 0.015), mat=mat9("day_song", (0.16, 0.11, 0.07), 0.95), parent=env)
    create_sculpted_wave_sea("SongMa", 1.55, 1.23, thickness=0.044, seg_x=18, seg_y=14, amp=0.0028, mat=mat9("nuoc_song_ma", (0.270, 0.190, 0.120), 0.16), parent=env)
    terrain("thanh_hoa_l1", core)
    steel, conc, road, dark = mat9("thep_sang", (0.66, 0.70, 0.71), 0.5, 0.15), mat9("be_tong", (0.36, 0.33, 0.28), 0.92), mat9("mat_duong", (0.20, 0.20, 0.20), 0.92), mat9("ray", (0.10, 0.085, 0.075), 0.8)
    y, zd, L, h, hw = -0.06, 0.205, 0.545, 0.118, 0.044
    # dầm mặt cầu: đường sắt ở giữa, đường bộ hai bên ngoài giàn
    create_crisp_box("Dam", (2 * L + 0.02, 0.080, 0.014), (0, y, zd - 0.010), mat=conc, parent=core)
    for s in (-1, 1):
        create_crisp_box(f"DuongBo_{s}", (1.555, 0.034, 0.008), (0, y + s * 0.066, zd - 0.001), mat=road, parent=core)
        bars(f"Ray_{s}", [((-0.775, y + s * 0.011, zd + 0.002), (0.775, y + s * 0.011, zd + 0.002))], 0.0036, dark, core)
        railing(f"LanCan_{s}", [(-0.775, y + s * 0.084, zd), (0.775, y + s * 0.084, zd)], 0.022, steel, core, step=0.052, w=0.0028)
    bars("TaVet", [((-0.76 + k * 0.040, y - 0.020, zd - 0.0015), (-0.76 + k * 0.040, y + 0.020, zd - 0.0015)) for k in range(39)], 0.006, dark, core, h=0.003)
    # giàn thép: biên trên nằm ngang, hai đầu cầu có thanh xiên, thanh đứng + xiên đổi chiều
    n = 16
    xs = [-L + 2 * L * k / n for k in range(n + 1)]
    big, thin = [], []
    for s in (-1, 1):
        q = y + s * hw
        big += [((-L, q, zd), (L, q, zd)), ((xs[1], q, zd + h), (xs[-2], q, zd + h)), ((xs[0], q, zd), (xs[1], q, zd + h)), ((xs[-1], q, zd), (xs[-2], q, zd + h))]
        for k in range(1, n):
            thin.append(((xs[k], q, zd), (xs[k], q, zd + h)))
            if k < n - 1:
                a, b = (zd, zd + h) if k % 2 == 0 else (zd + h, zd)
                big.append(((xs[k], q, a), (xs[k + 1], q, b)))
    for k in range(1, n):
        thin.append(((xs[k], y - hw, zd + h), (xs[k], y + hw, zd + h)))
        if k < n - 1:
            thin.append(((xs[k], y + (hw if k % 2 else -hw), zd + h), (xs[k + 1], y + (-hw if k % 2 else hw), zd + h)))
    bars("Gian_Chinh", big, 0.0100, steel, core)
    bars("Gian_Phu", thin, 0.0056, steel, core)
    # một trụ giữa sông + hai mố
    pier = lambda a, b: [(a * math.cos(t) * (1 if abs(math.cos(t)) < 0.5 else 1), y + b * math.sin(t)) for t in (math.pi / 8 + k * math.pi / 4 for k in range(8))]
    loft("Tru_De", [(0.020, pier(0.070, 0.135)), (0.072, pier(0.070, 0.135))], conc, core)
    loft("Tru_Than", [(0.072, pier(0.050, 0.105)), (0.176, pier(0.042, 0.092))], conc, core)
    create_crisp_box("Tru_Mu", (0.105, 0.180, 0.016), (0, y, 0.184), mat=conc, parent=core)
    for s in (-1, 1):
        create_crisp_box(f"Mo_{s}", (0.060, 0.185, 0.150), (s * (L + 0.012), y, 0.120), mat=conc, parent=core)
    flag_pole("CoDinhNuiNgoc", (-0.54, 0.36, 0.505), 0.150, m, core, 0.085)
    # sà lan chở cát + xe trên cầu
    hull, sand = mat9("sa_lan", (0.17, 0.075, 0.045), 0.7), mat9("cat", (0.55, 0.42, 0.25), 0.95)
    g, deck = boat_hull("SaLan", 0.250, 0.062, [(-1.0, 0.85, 0.004, 0.022), (-0.8, 1.0, 0.0, 0.019), (0.7, 1.0, 0.0, 0.019), (1.0, 0.45, 0.008, 0.026)], hull, env, (-0.12, -0.42, 0.041), 14)
    quads("SaLan_San", [([(a, b, c - 0.002) for a, b, c in q], None) for q, _ in deck], hull, g)
    loft("SaLan_Cat", [(0.015, rect(0.140, 0.046, 0.022)), (0.036, rect(0.090, 0.014, 0.022))], sand, g)
    create_crisp_box("SaLan_Cabin", (0.032, 0.036, 0.030), (-0.094, 0, 0.034), mat=mat9("cabin", (0.25, 0.45, 0.55), 0.7), parent=g)
    for k, (cx, s, c) in enumerate(((-0.36, -1, (0.75, 0.10, 0.06)), (0.10, 1, (0.80, 0.80, 0.78)), (0.40, -1, (0.10, 0.25, 0.55)), (0.66, 1, (0.75, 0.55, 0.10)))):
        cm = mat9(f"xe_{k}", c, 0.4)
        create_crisp_box(f"Xe_{k}", (0.036, 0.017, 0.010), (cx, y + s * 0.066, zd + 0.010), mat=cm, parent=env)
        create_crisp_box(f"Xe_{k}_K", (0.020, 0.015, 0.008), (cx - 0.002, y + s * 0.066, zd + 0.018), mat=dark, parent=env)
    return finish("thanh_hoa_l1")


# ---------------------------------------------------------------------------
# QUẢNG TRỊ L3 — Hang Sơn Đoòng (Quảng Bình cũ)
# ---------------------------------------------------------------------------
def build_quang_tri_l3():
    m, core, env = begin("quang_tri_l3")
    create_crisp_box("Bed", (1.555, 1.235, 0.030), (0, 0, 0.015), mat=mat9("day_hang", (0.045, 0.050, 0.035), 0.95), parent=env)
    create_sculpted_wave_sea("HoNgam", 1.55, 1.23, thickness=0.044, seg_x=16, seg_y=12, amp=0.0014, mat=mat9("nuoc_hang", (0.030, 0.085, 0.080), 0.06), parent=env)
    terrain("quang_tri_l3", core)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()

    def ground(x, y, low=0.046):              # dò mặt cát từ dưới trần hang để lều và người không lún, không lơ lửng
        hit, loc, *_ = bpy.context.scene.ray_cast(deps, Vector((x, y, 0.150)), Vector((0, 0, -1)))
        return max(low, loc.z) if hit else low

    # luồng nắng chiếu xiên từ giếng trời xuống bệ đá
    for k, (r0, r1, al, dx) in enumerate(((0.105, 0.150, 0.13, 0.0), (0.055, 0.085, 0.16, 0.02))):
        a, b = Vector((-0.13 + dx, 0.13, 0.80)), Vector((0.21 + dx, -0.10, 0.070))
        mt = mat9(f"luong_sang_{k}", (1.0, 0.93, 0.74), 1.0, 0.0, 0.55, al)
        f = []
        for i in range(12):
            t0, t1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
            P = lambda c, r, t: (c.x + r * math.cos(t), c.y + r * 0.8 * math.sin(t), c.z)
            f.append(([P(b, r1, t0), P(b, r1, t1), P(a, r0, t1), P(a, r0, t0)], None))
        quads(f"LuongSang_{k}", f, mt, core, smooth=True)
    red, trou, tent = mat9("ao_do", (0.80, 0.10, 0.04), 0.85), mat9("quan_sam", (0.05, 0.06, 0.09), 0.9), mat9("leu", (0.90, 0.36, 0.05), 0.75)
    person("NguoiDungDuoiNang", (0.350, -0.160, ground(0.350, -0.160) - 0.001), 0.062, red, m, core, trousers=trou)
    vest = mat9("ao_xanh_non", (0.55, 0.80, 0.08), 0.85)
    for k, (a, b) in enumerate(((-0.225, -0.240), (-0.185, -0.250), (-0.145, -0.240))):
        person(f"Doan_{k}", (a, b, ground(a, b) - 0.001), 0.052, vest, m, env, trousers=trou)
    for k, (a, b, yaw) in enumerate(((0.095, -0.232, 0.2), (0.175, -0.240, -0.3), (0.010, -0.235, 0.5))):
        c, s = math.cos(yaw), math.sin(yaw)
        zl = min(ground(a + du, b + dv) for du in (-0.022, 0.022) for dv in (-0.026, 0.026)) - 0.001
        Q = lambda u, v, z: (a + c * u - s * v, b + s * u + c * v, zl + z)
        W, D, H = 0.026, 0.032, 0.036
        quads(f"Leu_{k}", [([Q(-W, -D, 0), Q(-W, D, 0), Q(0, D, H), Q(0, -D, H)][::-1], None), ([Q(W, -D, 0), Q(W, D, 0), Q(0, D, H), Q(0, -D, H)], None), ([Q(-W, -D, 0), Q(W, -D, 0), Q(0, -D, H)], [(0, 0)] * 3), ([Q(W, D, 0), Q(-W, D, 0), Q(0, D, H)], [(0, 0)] * 3)], tent, env)
    rng = random.Random(5)
    for k in range(7):                       # cây rừng mọc quanh miệng giếng trời
        t = k * 0.9
        bushy_tree(f"CayMiengHo_{k}", rng.uniform(0.09, 0.13), 0.045, (-0.17 + 0.29 * math.cos(t), 0.19 + 0.26 * math.sin(t), 0.800 - 0.05 * abs(math.sin(t)) - (0.04 if math.cos(t) < -0.3 else 0)), m, env, seed=60 + k, leaf=mat9("la_rung", (0.070, 0.130, 0.022), 0.95))
    return finish("quang_tri_l3")


# ---------------------------------------------------------------------------
# LÀO CAI L3 — Đỉnh Fansipan, tượng Phật A Di Đà
# ---------------------------------------------------------------------------
FANSIPAN_STEPS = [(0.20, -0.20, 0.262), (0.10, -0.12, 0.300), (0.13, -0.02, 0.375), (0.04, 0.05, 0.450), (0.05, 0.13, 0.530), (-0.02, 0.19, 0.588)]


def cloud_sea(name, parent, mat, reach, step=0.026, seed=4):
    """Biển mây: một tấm mây liền, phồng thành múi tròn mượt, phủ từ mép trước vào; reach(x) = mây lấn sâu tới đâu.

    Không nướng chung với núi vì đường giao mây/núi sẽ lốm đốm; ô nào chìm dưới núi thì bỏ để tiết kiệm tam giác.
    """
    rng = random.Random(seed)
    puffs = [(rng.uniform(-0.84, 0.84), rng.uniform(-0.70, 0.40), rng.uniform(0.060, 0.125)) for _ in range(210)]
    x0, x1, y0 = -0.782, 0.782, -0.622
    nx, ny = round((x1 - x0) / step), round(1.0 / step)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()

    def ground(x, y):
        x, y = max(-0.775, min(0.775, x)), max(-0.615, min(0.615, y))
        hit, loc, *_ = bpy.context.scene.ray_cast(deps, Vector((x, y, 3)), Vector((0, 0, -1)))
        return loc.z if hit else 0.0

    def height(x, y):
        q = (y - y0) / reach(x)
        if q >= 1.25:
            return 0.028                  # chìm hẳn dưới núi
        top = 0.0
        for cx, cy, r in puffs:
            d = ((x - cx) ** 2 + (y - cy) ** 2) / (r * r)
            if d < 1:
                top = max(top, r * (1 - d) ** 0.6)
        return max(0.028, 0.046 + 0.026 * (1 - q) + 0.92 * top * (1 - max(0.0, q - 0.35) ** 2 * 1.25))

    hs, gs, pos = {}, {}, {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            jx = 0 if i in (0, nx) else rng.uniform(-0.25, 0.25) * step
            jy = 0 if j == 0 else rng.uniform(-0.25, 0.25) * step
            x, y = x0 + (x1 - x0) * i / nx + jx, y0 + step * j + jy
            pos[i, j], hs[i, j], gs[i, j] = (x, y), height(x, y), ground(x, y)
    index, verts, faces = {}, [], []

    def vert(key, co):
        if key not in index:
            index[key] = len(verts)
            verts.append(co)
        return index[key]

    for i in range(nx):
        for j in range(ny):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if max(hs[k] - gs[k] for k in c) <= 0.0:
                continue
            faces.append([vert(k, (*pos[k], hs[k])) for k in c])
            for a, b, on in ((c[0], c[1], j == 0), (c[3], c[0], i == 0), (c[1], c[2], i == nx - 1)):
                if on:                        # thành mây ở mép đế
                    faces.append([vert((*a, "d"), (*pos[a], 0.030)), vert((*b, "d"), (*pos[b], 0.030)), vert(b, (0, 0, 0)), vert(a, (0, 0, 0))])
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    for f in me.polygons:
        f.use_smooth = True
    return o


def build_lao_cai_l3():
    m, core, env = begin("lao_cai_l3")
    terrain("lao_cai_l3", core)
    cloud_sea("BienMay", env, mat9("may", (0.66, 0.70, 0.76), 1.0), lambda x: 0.27 + 0.06 * math.sin(x * 7 + 0.6) + 0.03 * math.sin(x * 17) + (0.50 * min(1, max(0, (-x - 0.44) / 0.22)) if x < -0.44 else 0) - 0.09 * (0.12 < x < 0.62))
    wood, wood2, stone, rail = mat9("san_go", (0.235, 0.125, 0.080), 0.85), mat9("lan_can_go", (0.120, 0.070, 0.045), 0.85), mat9("da_san", (0.42, 0.42, 0.40), 0.88), mat9("lan_can_da", (0.50, 0.50, 0.48), 0.88)
    x, y, z = -0.17, 0.26, 0.590
    for k in range(11):
        create_crisp_box(f"SanGo_{k}", (0.400, 0.0262, 0.012), (x, y - 0.145 + k * 0.029, z + 0.006), mat=wood, parent=core)
    create_crisp_box("SanGo_Khung", (0.396, 0.316, 0.010), (x, y, z - 0.001), mat=wood2, parent=core)
    zf, a, b = z + 0.012, 0.194, 0.152
    railing("LanCanGo", [(x + 0.075, y - b, zf), (x - a, y - b, zf), (x - a, y + b, zf), (x + a, y + b, zf), (x + a, y - 0.03, zf)], 0.044, wood2, core, step=0.062, w=0.0062, mids=2)
    # chóp Fansipan trên khối đá nhỏ + cột cờ trên bệ đá
    loft("Chop_Da", [(zf, ngon(9, 0.078, x - 0.045, y - 0.035)), (zf + 0.024, ngon(9, 0.064, x - 0.045, y - 0.035, 0.2))], stone, core)
    prism_stone("Chop", tex9("chop_fansipan", "tex_fs_chop", 0.42, 0.35), mat9("inox", (0.52, 0.50, 0.47), 0.35, 0.6), 0.100, 0.128, (x - 0.045, y - 0.035, zf + 0.022), core)
    loft("BeCo", [(zf, ngon(8, 0.066, x + 0.090, y + 0.060, 0.4)), (zf + 0.018, ngon(8, 0.066, x + 0.090, y + 0.060, 0.4)), (zf + 0.018, ngon(8, 0.040, x + 0.090, y + 0.060, 0.4)), (zf + 0.040, ngon(8, 0.034, x + 0.090, y + 0.060, 0.4))], stone, core)
    flag_pole("CotCo", (x + 0.090, y + 0.060, zf + 0.040), 0.330, m, core, 0.140)
    # sân đá và tượng Phật ngồi trên đài sen
    px, py, pz = 0.36, -0.17, 0.262
    create_crisp_box("SanPhat", (0.392, 0.392, 0.012), (px, py, pz + 0.004), mat=stone, parent=core)
    zf2 = pz + 0.010
    q = 0.190
    railing("LanCanDa", [(px - q, py - 0.075, zf2), (px - q, py - q, zf2), (px + q, py - q, zf2), (px + q, py + q, zf2), (px - q, py + q, zf2), (px - q, py + 0.030, zf2)], 0.034, rail, core, step=0.054, w=0.0088)
    carved = mat9("be_dong", (0.115, 0.080, 0.052), 0.55, 0.35)
    loft("Phat_Be1", [(zf2, ngon(8, 0.150, px, py + 0.015, math.pi / 8)), (zf2 + 0.026, ngon(8, 0.150, px, py + 0.015, math.pi / 8))], stone, core)
    loft("Phat_Be2", [(zf2 + 0.026, ngon(8, 0.122, px, py + 0.015, math.pi / 8)), (zf2 + 0.036, ngon(8, 0.112, px, py + 0.015, math.pi / 8)), (zf2 + 0.062, ngon(8, 0.112, px, py + 0.015, math.pi / 8)), (zf2 + 0.072, ngon(8, 0.126, px, py + 0.015, math.pi / 8))], carved, core)
    place_sculpted_statue("lao_cai_l3_phat", 0.355, (px, py + 0.015, zf2 + 0.071), 0, core)
    # bậc đá nối sân Phật lên đỉnh
    pts = [Vector(p) for p in FANSIPAN_STEPS]
    curve = []
    for k in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(k - 1, 0)], pts[k], pts[k + 1], pts[min(k + 2, len(pts) - 1)]
        for i in range(5):
            t = i / 5
            curve.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    curve.append(pts[-1])
    side = {-1: [], 1: []}
    for k, p in enumerate(curve):
        d = (curve[min(k + 1, len(curve) - 1)] - curve[max(k - 1, 0)]); d.z = 0; d.normalize()
        create_crisp_box(f"Bac_{k}", (0.026, 0.050, 0.022), tuple(p + Vector((0, 0, 0.001))), rotation=(0, 0, math.atan2(d.y, d.x)), mat=stone, parent=core)
        for s in (-1, 1):
            side[s].append(p + Vector((-d.y * s * 0.028, d.x * s * 0.028, 0.006)))
    for s in (-1, 1):
        railing(f"Bac_LanCan_{s}", side[s][::4] + [side[s][-1]], 0.026, rail, core, step=0.06, w=0.0055, mids=0)
    trou, shirts = mat9("quan_sam", (0.05, 0.06, 0.09), 0.9), [mat9("ao_do", (0.75, 0.07, 0.05), 0.85), mat9("ao_vang", (0.85, 0.60, 0.12), 0.85), mat9("ao_xanh", (0.20, 0.35, 0.60), 0.85)]
    for k, p in enumerate(((x + 0.03, y - 0.09, zf), (x + 0.055, y - 0.10, zf), (x - 0.14, y + 0.05, zf), (px - 0.13, py - 0.13, zf2), (px + 0.12, py - 0.14, zf2), (0.115, -0.05, 0.360))):
        person(f"Khach_{k}", p, 0.044, shirts[k % 3], m, env, trousers=trou)
    return finish("lao_cai_l3", keep={"tex_fs_chop": 288})


# ---------------------------------------------------------------------------
# CỰC ĐÔNG — Mũi Đôi, Khánh Hoà (xuất vào public/models/specials)
# ---------------------------------------------------------------------------
def build_cuc_dong():
    m, core, env = begin("cuc_dong")
    sea = mat9("bien_van_phong", (0.025, 0.215, 0.300), 0.12)
    foam = mat9("bot_bien", (0.78, 0.88, 0.90), 0.6)
    create_sculpted_wave_sea("BienDong", 1.56, 1.24, thickness=0.036, seg_x=26, seg_y=20, amp=0.0085, mat=sea, parent=env)
    rng = random.Random(109)
    shallow = mat9("nuoc_nong", (0.075, 0.360, 0.400), 0.15)
    rng_w = lambda t, a, b: 1 + a * math.sin(t * 5) + b * math.sin(t * 11 + 1) + b * 0.8 * math.sin(t * 23 + 2)
    P = lambda t, r, z: (0.02 + 0.555 * r * math.cos(t), 0.08 + 0.395 * r * math.sin(t), z)
    n = 72                                    # nước nông quanh ghềnh rồi tới viền sóng vỡ trắng đứt quãng
    ts = [2 * math.pi * k / n for k in range(n + 1)]
    quads("NuocNong", [([P(a, 0.80, 0.0452), P(a, 1.10 * rng_w(a, 0.05, 0.02), 0.0448), P(b, 1.10 * rng_w(b, 0.05, 0.02), 0.0448), P(b, 0.80, 0.0452)], None) for a, b in zip(ts, ts[1:])], shallow, env)
    rim = []
    for a, b in zip(ts, ts[1:]):
        ra, rb = 1.00 * rng_w(a, 0.05, 0.03), 1.00 * rng_w(b, 0.05, 0.03)
        rim.append(([P(a, 0.84, 0.050), P(a, ra, 0.0462), P(b, rb, 0.0462), P(b, 0.84, 0.050)], None))
        if math.sin(a * 3 + 0.5) > -0.2:      # đợt sóng thứ hai ở ngoài
            wa, wb = 0.016 * max(0.0, math.sin(a * 3 + 0.5) + 0.2), 0.016 * max(0.0, math.sin(b * 3 + 0.5) + 0.2)
            rim.append(([P(a, ra + 0.075, 0.0462), P(a, ra + 0.075 + wa, 0.0460), P(b, rb + 0.075 + wb, 0.0460), P(b, rb + 0.075, 0.0462)], None))
    quads("SongVo", rim, foam, env)
    terrain("cuc_dong", core)
    # chóp đá tam giác khắc chữ vàng trên tảng đá lớn
    pad = mat9("vua", (0.36, 0.35, 0.33), 0.92)
    loft("Mong", [(0.285, ngon(10, 0.128, 0.0, -0.02)), (0.326, ngon(10, 0.112, 0.0, -0.02, 0.2))], pad, core)
    stone = mat9("da_mai", (0.085, 0.088, 0.086), 0.55)
    prism_stone("ChopDa", tex9("chop_mui_doi", "tex_md_chop", 0.55), stone, 0.200, 0.215, (0.0, -0.02, 0.322), core)
    # chóp inox cũ (2012) trên tảng đá bên cạnh
    loft("Inox_Mong", [(0.225, ngon(8, 0.050, -0.285, 0.02)), (0.262, ngon(8, 0.042, -0.285, 0.02))], pad, core)
    create_cylinder("ChopInox2012", 0.040, 0.002, 0.072, 4, (-0.285, 0.02, 0.297), rotation=(0, 0, math.pi / 4), mat=mat9("inox", (0.62, 0.64, 0.66), 0.25, 0.75), parent=core, bevel=0.0)
    flag_pole("QuocKy", (0.215, 0.150, 0.250), 0.390, m, core, 0.190)
    trou, shirts = mat9("quan_sam", (0.05, 0.06, 0.09), 0.9), [mat9("ao_do", (0.80, 0.08, 0.05), 0.85), mat9("ao_cam", (0.88, 0.38, 0.05), 0.85)]
    for k, p in enumerate(((0.150, -0.055, 0.285), (-0.055, 0.215, 0.385))):
        person(f"NguoiLeo_{k}", p, 0.066, shirts[k], m, env, trousers=trou)
    # ghe cá miền Trung
    hull, red, deckm = mat9("ghe_xanh", (0.030, 0.150, 0.360), 0.5), mat9("ghe_do", (0.62, 0.06, 0.04), 0.6), inside_mat()
    g, deck = boat_hull("Ghe", 0.270, 0.088, [(-1.0, 0.62, 0.012, 0.048), (-0.6, 0.94, 0.0, 0.040), (0.0, 1.0, -0.002, 0.038), (0.5, 0.80, 0.002, 0.045), (0.82, 0.42, 0.014, 0.060), (1.0, 0.06, 0.034, 0.078)], hull, env, (0.52, -0.42, 0.030), 157)
    quads("Ghe_San", [([(a, b * 0.92, c - 0.010) for a, b, c in q], None) for q, _ in deck], deckm, g)
    railing("Ghe_Vien", [(-0.135, -0.027, 0.046), (0.0, -0.044, 0.036), (0.110, -0.019, 0.058)], 0.006, red, g, step=0.4, w=0.004, mids=0)
    railing("Ghe_Vien2", [(-0.135, 0.027, 0.046), (0.0, 0.044, 0.036), (0.110, 0.019, 0.058)], 0.006, red, g, step=0.4, w=0.004, mids=0)
    create_crisp_box("Ghe_Cabin", (0.068, 0.050, 0.044), (-0.075, 0, 0.056), mat=mat9("cabin", (0.25, 0.45, 0.55), 0.7), parent=g)
    create_crisp_box("Ghe_Cua", (0.004, 0.036, 0.016), (-0.040, 0, 0.064), mat=trou, parent=g)
    create_crisp_box("Ghe_Mai", (0.090, 0.062, 0.006), (-0.072, 0, 0.081), mat=red, parent=g)
    bars("Ghe_Cot", [((0.02, 0, 0.030), (0.02, 0, 0.135)), ((0.02, 0, 0.130), (0.125, 0, 0.074)), ((0.02, 0, 0.130), (-0.12, 0, 0.082))], 0.0032, m["wood_dark"], g)
    create_waving_flag("Ghe_Co", 0.036, 0.024, location=(-0.110, 0, 0.098), mat=m["flag_vn"], parent=g)
    bars("Ghe_CotCo", [((-0.110, 0, 0.080), (-0.110, 0, 0.124))], 0.0028, m["wood_dark"], g)
    return finish("cuc_dong", keep={"tex_md_chop": 384})


SCENES = {n: globals()[f"build_{n}"] for n in ("nghe_an_l2", "lai_chau_l3", "hai_phong_l3", "gia_lai_l2", "quang_ngai_l3", "dien_bien_l3", "dong_nai_l2", "tay_ninh_l3", "lang_son_l2", "phu_tho_l2", "quang_ninh_l3", "cao_bang_l2", "ha_tinh_l3", "dong_thap_l1", "ninh_binh_l3", "thai_nguyen_l3", "cao_bang_l3", "lai_chau_l2", "quang_ninh_l2", "thanh_hoa_l1", "quang_tri_l3", "lao_cai_l3", "cuc_dong")}

sys.modules.setdefault("build_statue_scenes", sys.modules[__name__])
for _mod, _attr in (("build_arch_scenes_m1", "ARCH_M1_SCENES"), ("build_arch_scenes_m1_d2", "ARCH_M1_D2_SCENES"), ("build_arch_scenes_m1_d3", "ARCH_M1_D3_SCENES"), ("build_arch_scenes_m1_d4", "ARCH_M1_D4_SCENES"), ("build_arch_scenes_m2", "ARCH_M2_SCENES")):
    _m = __import__(_mod)
    if hasattr(_m, _attr):
        SCENES.update(getattr(_m, _attr))

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for lid in (args or SCENES):
        SCENES[lid]()
