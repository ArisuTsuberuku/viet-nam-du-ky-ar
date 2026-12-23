"""
Chuẩn hóa mô hình 3D (Sketchfab CC BY / 3D Warehouse / Hunyuan3D / Meshy / Blender) sang chuẩn .glb WebGL:
- Dọn Camera/Light/Empty thừa, tách Multi-user (`make_single_user`) & apply toàn bộ transform
- Loại bỏ mesh nền/backdrop thừa qua `--drop-names`, `--max-footprint`, `--trim-ground-z`, `--drop-tiny-outliers`
- Giữ nguyên normal chuẩn của model nhập (`--auto-smooth-deg 0` mặc định, không nhân đôi đỉnh gây phình KB),
  hoặc tùy chọn `EDGE_SPLIT` khi model thô cần chia cạnh cứng
- Giảm lưới thông minh (Planar Dissolve tùy chọn + Collapse Decimate từ hàng trăm nghìn faces về <= 11.800 tris)
- Tự động đổi ảnh 1-kênh (`depth == 8`) sang 4-kênh RGBA để tránh lỗi `webp does not support 1-channel images`
- Tự động ghép đế cảnh quan Việt Nam (`none|pond|stone|plaza|plaza_compact|hoan_kiem`) với `--sink-plinth`
- Tự động nén lại ảnh texture WebP (ưu tiên giữ nét Base Color, thu gọn Non-Color) để đạt <= `--max-kb` (440 KB)

Ví dụ:
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" -b -P scripts/blender/normalize_landmark.py -- `
    --input art/imports/sketchfab/ha_noi_l1/163964f2b42543e098118939029af406.glb `
    --output public/models/landmarks/ha_noi_l1.glb --drop-names Object_48 --plinth none
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--max-w", type=float, default=1.60)
    p.add_argument("--max-d", type=float, default=1.28)
    p.add_argument("--max-h", type=float, default=1.48)
    p.add_argument("--target-tris", type=int, default=10200)
    p.add_argument("--max-tris-cap", type=int, default=11800)
    p.add_argument("--tex-size", type=int, default=512)
    p.add_argument("--max-kb", type=float, default=440.0)
    p.add_argument("--rot-z", type=float, default=0.0, help="Xoay thêm quanh trục Z (độ)")
    p.add_argument("--planar-deg", type=float, default=0.0, help="Góc planar dissolve trước collapse (0 = tắt)")
    p.add_argument("--auto-smooth-deg", type=float, default=0.0, help="Góc EDGE_SPLIT nếu cần chia cạnh cứng (0 = giữ normal gốc)")
    p.add_argument("--trim-ground-z", type=float, default=None, help="Cắt các mặt nằm dưới (min_z + trim) theo hệ thô")
    p.add_argument("--drop-tiny-outliers", action="store_true", help="Loại bỏ mesh nhỏ lạc xa >3x kích thước lõi chính")
    p.add_argument("--keep-names", default="", help="Chỉ giữ lại các mesh có tên trong danh sách (phân cách bằng dấu phẩy)")
    p.add_argument("--drop-names", default="", help="Danh sách tên mesh cần loại (phân cách bằng dấu phẩy)")
    p.add_argument("--surround-names", default="", help="Danh sách tên mesh ngoại cảnh tách vào ENV_SURROUND (phân cách bằng dấu phẩy)")
    p.add_argument("--max-footprint", type=float, default=None, help="Loại bỏ mesh nền rộng vượt ngưỡng X/Y trước chuẩn hóa")
    p.add_argument("--plinth", choices=["none", "pond", "pond_chua_mot_cot", "stone", "plaza", "plaza_compact", "hoan_kiem"], default="none")
    p.add_argument("--sink-plinth", type=float, default=0.0, help="Độ lún nhẹ vào mặt đế cảnh quan (m)")
    p.add_argument("--strip-noncolor-maps", action="store_true", help="Gỡ texture Non-Color (roughness/normal) nặng khi có quá nhiều ảnh")
    p.add_argument("--albedo-lift", type=float, default=0.0, help="Nâng sáng & giảm rêu đen cho Base Color texture (0.0..1.0, dùng cho Tháp Rùa)")
    p.add_argument("--weld-dist", type=float, default=0.0001, help="Khoảng cách hàn đỉnh trùng trước Decimate (m)")
    return p.parse_args(argv)


def _count_mesh_tris(obj) -> int:
    return sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)


def _world_bounds(meshes):
    from mathutils import Vector

    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    any_v = False
    for m in meshes:
        if m.type != "MESH" or not m.data or len(m.data.vertices) == 0:
            continue
        mw = m.matrix_world
        for v in m.data.vertices:
            wv = mw @ v.co
            min_v.x = min(min_v.x, wv.x)
            min_v.y = min(min_v.y, wv.y)
            min_v.z = min(min_v.z, wv.z)
            max_v.x = max(max_v.x, wv.x)
            max_v.y = max(max_v.y, wv.y)
            max_v.z = max(max_v.z, wv.z)
            any_v = True
    return (min_v, max_v) if any_v else (Vector((0, 0, 0)), Vector((0, 0, 0)))


def _obj_world_bounds(m):
    from mathutils import Vector

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mw = m.matrix_world
    for v in m.data.vertices:
        wv = mw @ v.co
        mn.x = min(mn.x, wv.x)
        mn.y = min(mn.y, wv.y)
        mn.z = min(mn.z, wv.z)
        mx.x = max(mx.x, wv.x)
        mx.y = max(mx.y, wv.y)
        mx.z = max(mx.z, wv.z)
    return mn, mx


def _drop_outliers(meshes):
    import bpy
    from mathutils import Vector

    if len(meshes) <= 2:
        return meshes
    infos = []
    for m in meshes:
        mn, mx = _obj_world_bounds(m)
        ctr = (mn + mx) * 0.5
        ext = (mx - mn).length
        tris = _count_mesh_tris(m)
        infos.append((m, ctr, ext, tris))

    infos.sort(key=lambda x: x[3], reverse=True)
    total = sum(x[3] for x in infos)
    core = []
    acc = 0
    for item in infos:
        core.append(item)
        acc += item[3]
        if acc >= total * 0.75:
            break

    c_min = Vector((min((i[1].x - i[2] * 0.5) for i in core), min((i[1].y - i[2] * 0.5) for i in core), min((i[1].z - i[2] * 0.5) for i in core)))
    c_max = Vector((max((i[1].x + i[2] * 0.5) for i in core), max((i[1].y + i[2] * 0.5) for i in core), max((i[1].z + i[2] * 0.5) for i in core)))
    core_ctr = (c_min + c_max) * 0.5
    core_rad = max(0.01, (c_max - c_min).length * 0.5)

    kept = []
    removed = 0
    for m, ctr, ext, tris in infos:
        dist = (ctr - core_ctr).length
        if dist > core_rad * 3.0 and tris < total * 0.05:
            bpy.data.objects.remove(m, do_unlink=True)
            removed += 1
        else:
            kept.append(m)
    if removed:
        print(f"[normalize_landmark] Da loai bo {removed} mesh vun troi xa.")
    return kept


def _trim_ground(meshes, trim_height: float):
    import bpy
    import bmesh

    mn, _ = _world_bounds(meshes)
    cut_z = mn.z + trim_height
    kept = []
    for m in meshes:
        bm = bmesh.new()
        bm.from_mesh(m.data)
        mw = m.matrix_world
        del_faces = [f for f in bm.faces if all((mw @ v.co).z <= cut_z for v in f.verts)]
        if del_faces:
            bmesh.ops.delete(bm, geom=del_faces, context="FACES")
            bm.to_mesh(m.data)
            m.data.update()
        bm.free()
        if len(m.data.vertices) == 0 or len(m.data.polygons) == 0:
            bpy.data.objects.remove(m, do_unlink=True)
        else:
            kept.append(m)
    return kept


def _decimate_meshes(meshes, target_tris: int, cap_tris: int, planar_deg: float):
    import bpy

    if planar_deg > 0:
        for m in meshes:
            if _count_mesh_tris(m) < 40:
                continue
            bpy.context.view_layer.objects.active = m
            dm = m.modifiers.new("NormPlanar", type="DECIMATE")
            dm.decimate_type = "DISSOLVE"
            dm.angle_limit = math.radians(planar_deg)
            try:
                dm.delimit = {"UV", "MATERIAL", "SEAM"}
            except Exception:
                pass
            bpy.ops.object.modifier_apply(modifier=dm.name)
            tri = m.modifiers.new("NormTri", type="TRIANGULATE")
            bpy.ops.object.modifier_apply(modifier=tri.name)

    def total_t():
        return sum(_count_mesh_tris(m) for m in meshes)

    for pass_idx, tgt in enumerate((target_tris, cap_tris)):
        cur_total = total_t()
        limit = target_tris if pass_idx == 0 else cap_tris
        if cur_total <= limit:
            break
        fixed = sum(_count_mesh_tris(m) for m in meshes if _count_mesh_tris(m) < 80)
        reducible = max(1, cur_total - fixed)
        want_reducible = max(200, tgt - fixed)
        ratio = max(0.004, min(0.98, want_reducible / reducible))
        for m in meshes:
            t = _count_mesh_tris(m)
            if t < 80:
                continue
            bpy.context.view_layer.objects.active = m
            dec = m.modifiers.new(f"NormDec_{pass_idx}", type="DECIMATE")
            dec.decimate_type = "COLLAPSE"
            dec.use_collapse_triangulate = True
            dec.ratio = ratio
            bpy.ops.object.modifier_apply(modifier=dec.name)


def _apply_edge_split(meshes, deg: float):
    import bpy

    if deg <= 0:
        return
    ang = math.radians(deg)
    for m in meshes:
        if len(m.data.polygons) == 0:
            continue
        for p in m.data.polygons:
            p.use_smooth = True
        bpy.context.view_layer.objects.active = m
        es = m.modifiers.new("NormEdgeSplit", type="EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = ang
        bpy.ops.object.modifier_apply(modifier=es.name)


def _sanitize_materials(meshes, strip_noncolor: bool = False):
    import bpy

    default_mat = None
    for m in meshes:
        if len(m.data.materials) == 0 or all(slot.material is None for slot in m.material_slots):
            if default_mat is None:
                default_mat = bpy.data.materials.get("PBR_Default") or bpy.data.materials.new("PBR_Default")
                default_mat.use_nodes = True
            m.data.materials.clear()
            m.data.materials.append(default_mat)
        else:
            for idx in range(len(m.material_slots) - 1, -1, -1):
                if m.material_slots[idx].material is None:
                    m.material_slots[idx].material = default_mat or next(
                        (s.material for s in m.material_slots if s.material is not None),
                        None,
                    )

    if strip_noncolor:
        for mat in bpy.data.materials:
            if not mat.use_nodes or not mat.node_tree:
                continue
            nt = mat.node_tree
            to_del = []
            for node in list(nt.nodes):
                if node.type == "TEX_IMAGE" and node.image is not None:
                    cs = node.image.colorspace_settings.name
                    if cs == "Non-Color":
                        to_del.append(node)
            for node in to_del:
                nt.nodes.remove(node)

    seen_names = set()
    for mat in bpy.data.materials:
        base_name = mat.name
        if not base_name.startswith("MAT_") and not base_name.startswith("PBR_"):
            cand = f"PBR_{base_name}"
        else:
            cand = base_name
        final_name = cand
        i = 1
        while final_name in seen_names and final_name != mat.name:
            final_name = f"{cand}_{i}"
            i += 1
        mat.name = final_name
        seen_names.add(mat.name)


def _fix_1ch_and_pack_images(albedo_lift: float = 0.0):
    """Đổi mọi ảnh 8-bit 1-kênh sang ảnh RGBA 32-bit để glTF WebP không lỗi; tùy chọn nâng sáng Base Color."""
    import bpy
    import numpy as np

    color_imgs = set()
    if albedo_lift > 1e-4:
        for mat in bpy.data.materials:
            if not mat.use_nodes or not mat.node_tree:
                continue
            for link in mat.node_tree.links:
                if link.to_node.type == "BSDF_PRINCIPLED" and link.to_socket.name == "Base Color":
                    n = link.from_node
                    if n.type == "TEX_IMAGE" and n.image is not None:
                        color_imgs.add(n.image)

    replacements = {}
    for img in list(bpy.data.images):
        if img.type in {"RENDER_RESULT", "COMPOSITING"}:
            continue
        w, h = int(img.size[0]), int(img.size[1])
        if w <= 0 or h <= 0:
            continue
        if int(img.depth) == 8 or int(img.channels) < 3:
            px = list(img.pixels)
            new_img = bpy.data.images.new(f"{img.name}_RGBA", width=w, height=h, alpha=True)
            new_img.colorspace_settings.name = img.colorspace_settings.name
            new_img.pixels = px
            try:
                new_img.pack()
            except Exception:
                pass
            replacements[img] = new_img
            if img in color_imgs:
                color_imgs.add(new_img)

    if replacements:
        for mat in bpy.data.materials:
            if not mat.use_nodes or not mat.node_tree:
                continue
            for node in mat.node_tree.nodes:
                if node.type == "TEX_IMAGE" and node.image in replacements:
                    node.image = replacements[node.image]
        for old_img in replacements:
            try:
                bpy.data.images.remove(old_img)
            except Exception:
                pass

    if albedo_lift > 1e-4:
        for img in bpy.data.images:
            if img in color_imgs and int(img.size[0]) > 0 and int(img.size[1]) > 0:
                arr = np.array(img.pixels[:], dtype=np.float32).reshape((-1, 4))
                rgb = arr[:, :3]
                # Giảm rêu đen và nâng sáng về vữa đá xám trắng cổ kính (như ảnh Tháp Rùa thật)
                luma = (rgb[:, 0:1] * 0.299 + rgb[:, 1:2] * 0.587 + rgb[:, 2:3] * 0.114)
                neutral = np.repeat(np.clip(luma * (1.0 - albedo_lift * 0.35) + albedo_lift * 0.62, 0.0, 0.94), 3, axis=1)
                arr[:, :3] = np.clip(rgb * (1.0 - albedo_lift) + neutral * albedo_lift, 0.0, 0.95)
                img.pixels.foreach_set(arr.ravel())
                try:
                    img.pack()
                except Exception:
                    pass


def _downscale_and_pack_images(tex_size: int):
    import bpy

    for img in bpy.data.images:
        if img.type in {"RENDER_RESULT", "COMPOSITING"}:
            continue
        w, h = int(img.size[0]), int(img.size[1])
        if w <= 0 or h <= 0:
            continue
        is_noncolor = img.colorspace_settings.name == "Non-Color"
        limit = max(64, tex_size // 2) if is_noncolor else tex_size
        if w > limit or h > limit:
            sc = limit / max(w, h)
            nw = max(64, int(round(w * sc)))
            nh = max(64, int(round(h * sc)))
            try:
                img.scale(nw, nh)
                img.pack()
            except Exception:
                pass


def _build_plinth(plinth_type: str):
    """Dựng đế cảnh quan Việt Nam và trả về (anchor_x, anchor_y, anchor_z_top, avail_w, avail_d, extra_h)."""
    if plinth_type == "none":
        return 0.0, 0.0, 0.0, None, None, 0.0

    from lib_diorama import create_box, create_cylinder, create_empty, make_pbr_mat
    from kitbash_vn_arch import create_foliage_tree, create_stepped_stairs

    m = {
        "stone": make_pbr_mat("MAT_STONE_GRANITE", (0.58, 0.58, 0.57, 1.0), roughness=0.74),
        "stone_dark": make_pbr_mat("MAT_STONE_DARK", (0.32, 0.34, 0.36, 1.0), roughness=0.80),
        "water_jade": make_pbr_mat("MAT_WATER_JADE", (0.09, 0.42, 0.38, 1.0), roughness=0.14),
        "water_pond": make_pbr_mat("MAT_WATER_LOTUS", (0.10, 0.36, 0.34, 1.0), roughness=0.16),
        "grass": make_pbr_mat("MAT_GRASS_DARK", (0.19, 0.42, 0.19, 1.0), roughness=0.82),
        "leaf": make_pbr_mat("MAT_FOLIAGE_GREEN", (0.15, 0.40, 0.16, 1.0), roughness=0.78),
        "wood_dark": make_pbr_mat("MAT_WOOD_DARK", (0.28, 0.15, 0.08, 1.0), roughness=0.68),
        "wood_red": make_pbr_mat("MAT_WOOD_RED", (0.64, 0.10, 0.09, 1.0), roughness=0.48),
        "plaster_white": make_pbr_mat("MAT_PLASTER_WHITE", (0.86, 0.84, 0.80, 1.0), roughness=0.70),
        "flower_pink": make_pbr_mat("MAT_LOTUS_PINK", (0.90, 0.42, 0.54, 1.0), roughness=0.52),
    }

    root = create_empty(f"PLINTH_{plinth_type.upper()}", (0, 0, 0))

    if plinth_type == "stone":
        create_box("PlinthOuter", (1.28, 1.08, 0.040), (0, 0, 0.020), mat=m["stone_dark"], parent=root, bevel=0.006)
        create_box("PlinthTop", (1.16, 0.98, 0.034), (0, 0, 0.056), mat=m["stone"], parent=root, bevel=0.006)
        return 0.0, 0.0, 0.072, 1.12, 0.94, 0.072

    if plinth_type == "plaza":
        create_box("PlazaCurb", (1.56, 1.24, 0.036), (0, 0, 0.018), mat=m["stone_dark"], parent=root, bevel=0.006)
        create_box("PlazaGrass", (1.48, 1.16, 0.022), (0, 0, 0.044), mat=m["grass"], parent=root, bevel=0.005)
        create_box("PlazaStone", (1.30, 0.96, 0.018), (0, 0, 0.062), mat=m["stone"], parent=root, bevel=0.004)
        create_foliage_tree("PlazaTreeL", 0.14, 0.085, (-0.64, -0.44, 0.055), m["wood_dark"], m["leaf"], parent=root, seed=61)
        create_foliage_tree("PlazaTreeR", 0.14, 0.085, (0.64, -0.44, 0.055), m["wood_dark"], m["leaf"], parent=root, seed=62)
        return 0.0, 0.04, 0.070, 1.38, 1.06, 0.070

    if plinth_type == "plaza_compact":
        create_box("CompCurb", (0.76, 0.66, 0.032), (0, 0, 0.016), mat=m["stone_dark"], parent=root, bevel=0.006)
        create_box("CompGrass", (0.70, 0.60, 0.020), (0, 0, 0.040), mat=m["grass"], parent=root, bevel=0.005)
        create_box("CompPodium", (0.56, 0.48, 0.020), (0, 0, 0.058), mat=m["stone"], parent=root, bevel=0.004)
        create_foliage_tree("ParkTreeL", 0.10, 0.060, (-0.28, -0.22, 0.05), m["wood_dark"], m["leaf"], parent=root, seed=71)
        create_foliage_tree("ParkTreeR", 0.10, 0.060, (0.28, 0.22, 0.05), m["wood_dark"], m["leaf"], parent=root, seed=72)
        return 0.0, 0.0, 0.068, 0.64, 0.56, 0.068

    if plinth_type == "pond":
        w, d, h = 1.54, 1.24, 0.095
        wt = 0.06
        create_box("PondFloor", (w, d, 0.030), (0, 0, 0.015), mat=m["stone_dark"], parent=root, bevel=0.006)
        create_box("PondRimN", (w, wt, h), (0, d * 0.5 - wt * 0.5, h * 0.5), mat=m["stone"], parent=root, bevel=0.005)
        create_box("PondRimS", (w, wt, h), (0, -d * 0.5 + wt * 0.5, h * 0.5), mat=m["stone"], parent=root, bevel=0.005)
        create_box("PondRimW", (wt, d - wt * 2, h), (-w * 0.5 + wt * 0.5, 0, h * 0.5), mat=m["stone"], parent=root, bevel=0.005)
        create_box("PondRimE", (wt, d - wt * 2, h), (w * 0.5 - wt * 0.5, 0, h * 0.5), mat=m["stone"], parent=root, bevel=0.005)
        create_box("PondWater", (w - wt * 1.8, d - wt * 1.8, 0.022), (0, 0, 0.068), mat=m["water_pond"], parent=root, bevel=0.0)
        rng = random.Random(19)
        for idx in range(12):
            ang = idx * (2 * math.pi / 12) + rng.uniform(-0.2, 0.2)
            rx = rng.uniform(0.42, 0.62) * math.cos(ang)
            ry = rng.uniform(0.32, 0.46) * math.sin(ang)
            create_cylinder(f"PondPad_{idx}", 0.052, 0.052, 0.006, 8, (rx, ry, 0.082), mat=m["leaf"], parent=root, bevel=0.0)
            if idx % 3 == 0:
                create_cylinder(f"PondLotus_{idx}", 0.020, 0.004, 0.024, 6, (rx + 0.015, ry, 0.094), mat=m["flower_pink"], parent=root, bevel=0.0)
        return 0.0, 0.0, 0.080, 1.32, 1.04, 0.080

    if plinth_type == "pond_chua_mot_cot":
        from kitbash_vn_arch import create_crisp_box

        # Hồ Linh Chiểu vuông gọn (~nửa bề ngang cũ, KÍN 4 MẶT không hở ô) + lối bậc gạch có tường vịn trắng
        w, d, h = 0.96, 0.96, 0.085
        wt = 0.065
        create_box("YardApron", (1.24, 1.24, 0.026), (0, 0, 0.013), mat=m["stone_dark"], parent=root, bevel=0.005)
        create_box("PondFloor", (w, d, 0.032), (0, 0.04, 0.032), mat=m["stone_dark"], parent=root, bevel=0.004)
        create_box("PondRimN", (w, wt, h), (0, 0.04 + d * 0.5 - wt * 0.5, 0.026 + h * 0.5), mat=m["stone"], parent=root, bevel=0.004)
        create_box("PondRimS", (w, wt, h), (0, 0.04 - d * 0.5 + wt * 0.5, 0.026 + h * 0.5), mat=m["stone"], parent=root, bevel=0.004)
        create_box("PondRimW", (wt, d - wt * 2, h), (-w * 0.5 + wt * 0.5, 0.04, 0.026 + h * 0.5), mat=m["stone"], parent=root, bevel=0.004)
        create_box("PondRimE", (wt, d - wt * 2, h), (w * 0.5 - wt * 0.5, 0.04, 0.026 + h * 0.5), mat=m["stone"], parent=root, bevel=0.004)
        create_box("PondWater", (w - wt * 1.9, d - wt * 1.9, 0.022), (0, 0.04, 0.068), mat=m["water_pond"], parent=root, bevel=0.0)
        rng = random.Random(29)
        for idx in range(10):
            ang = idx * (2 * math.pi / 10)
            rad = 0.28 + (idx % 2) * 0.07
            rx, ry = rad * math.cos(ang), 0.04 + rad * math.sin(ang)
            if abs(rx) < 0.14 and ry < -0.10:
                continue
            create_cylinder(f"LotusPad_{idx}", 0.038, 0.038, 0.006, 8, (rx, ry, 0.082), mat=m["leaf"], parent=root, bevel=0.0)
            if idx % 2 == 0:
                create_cylinder(f"LotusFl_{idx}", 0.015, 0.004, 0.020, 6, (rx, ry, 0.092), mat=m["flower_pink"], parent=root, bevel=0.0)
        # Lối vào bậc đá xám chuẩn ảnh Chùa Một Cột + 2 tường vịn vữa trắng bên thành cầu thang (RV-045 #75)
        create_stepped_stairs("CMC_BrickStairs", 0.22, 0.42, 0.30, steps=9, location=(0, -0.34, 0.06), mat_step=m["stone"], mat_wall=m["plaster_white"], with_walls=True, parent=root)
        create_crisp_box("CMC_EntryThreshold", (0.28, 0.10, 0.06), (0, -0.53, 0.048), mat=m["stone_dark"], parent=root)
        for sx in (-1, 1):
            create_foliage_tree(f"CMC_Tree_{sx}", 0.18, 0.10, (sx * 0.50, 0.44, 0.026), m["wood_dark"], m["leaf"], parent=root, seed=40 + sx)
        return 0.0, 0.06, 0.055, 0.94, 0.94, 0.055

    # hoan_kiem: Tách hoàn toàn 2 đảo — Cầu Thê Húc dẫn vào Đảo Ngọc (Đền Ngọc Sơn), Tháp Rùa đứng ĐỘC LẬP giữa hồ!
    from kitbash_vn_arch import create_vn_curved_roof

    roof_tile_m = make_pbr_mat("MAT_NS_ROOF", (0.48, 0.19, 0.13, 1.0), roughness=0.68)
    create_box("LakeBed", (1.56, 1.24, 0.036), (0, 0, 0.018), mat=m["stone_dark"], parent=root, bevel=0.006)
    create_box("LakeWater", (1.48, 1.16, 0.026), (0, 0, 0.044), mat=m["water_jade"], parent=root, bevel=0.003)

    # Bờ Tây (-X/-Y) mở rộng liền mạch đón đầu Cầu Thê Húc (RV-045 #76)
    create_box("WestBank", (0.28, 0.56, 0.092), (-0.64, -0.30, 0.052), mat=m["grass"], parent=root, bevel=0.010)
    create_foliage_tree("BankTree1", 0.15, 0.09, (-0.64, -0.48, 0.09), m["wood_dark"], m["leaf"], parent=root, seed=41)
    create_foliage_tree("BankTree2", 0.16, 0.09, (-0.62, 0.42, 0.05), m["wood_dark"], m["leaf"], parent=root, seed=42)

    # Đảo Ngọc + Đền Ngọc Sơn ở góc trái-sau (tối giản tris để giữ >8.000 tris cho Tháp Rùa)
    jx, jy = -0.34, 0.28
    create_cylinder("JadeIslandRim", 0.25, 0.25, 0.042, 12, (jx, jy, 0.045), mat=m["stone_dark"], parent=root, bevel=0.0)
    create_cylinder("JadeIsland", 0.23, 0.21, 0.072, 12, (jx, jy, 0.068), mat=m["grass"], parent=root, bevel=0.0)
    create_box("NgocSonWall", (0.20, 0.14, 0.10), (jx, jy + 0.02, 0.145), mat=m["wood_red"], parent=root, bevel=0.002)
    create_cylinder("NgocSonRoof", 0.16, 0.03, 0.085, 4, (jx, jy + 0.02, 0.238), rotation=(0, 0, math.pi * 0.25), mat=roof_tile_m, parent=root, bevel=0.0)
    create_foliage_tree("JadeBanyan", 0.15, 0.08, (jx - 0.14, jy + 0.09, 0.09), m["wood_dark"], m["leaf"], parent=root, seed=47)

    # Cầu Thê Húc sơn đỏ cong hình con tôm nhiều nhịp nối liền Bờ Tây <-> Đảo Ngọc (KHÔNG chạm Gò Rùa!)
    bx0, by0 = -0.64, -0.24
    bx1, by1 = -0.30, 0.14
    segs = 14
    bw = 0.105
    yaw_br = math.atan2(by1 - by0, bx1 - bx0)
    seg_span = math.hypot(bx1 - bx0, by1 - by0) / segs
    for i in range(segs):
        tm = (i + 0.5) / segs
        xm = bx0 + tm * (bx1 - bx0)
        ym = by0 + tm * (by1 - by0)
        az = 0.092 + 0.075 * math.sin(tm * math.pi)
        pitch = math.atan2(0.075 * math.pi * math.cos(tm * math.pi), math.hypot(bx1 - bx0, by1 - by0))
        create_box(f"BridgeDeck_{i}", (seg_span * 1.12, bw, 0.020), (xm, ym, az), rotation=(0, -pitch, yaw_br), mat=m["wood_red"], parent=root, bevel=0.0)
        for sy in (-bw * 0.46, bw * 0.46):
            rx = xm - sy * math.sin(yaw_br)
            ry = ym + sy * math.cos(yaw_br)
            create_box(f"BridgeRail_{i}_{sy:.2f}", (seg_span * 1.12, 0.013, 0.042), (rx, ry, az + 0.028), rotation=(0, -pitch, yaw_br), mat=m["wood_red"], parent=root, bevel=0.0)
            if i < segs - 1 and i % 2 == 0:
                px = xm - (sy * 0.90) * math.sin(yaw_br)
                py = ym + (sy * 0.90) * math.cos(yaw_br)
                create_cylinder(f"BridgePile_{i}_{sy:.2f}", 0.009, 0.007, az - 0.022, 5, (px, py, (az + 0.028) * 0.5), mat=m["wood_red"], parent=root, bevel=0.0)
                create_cylinder(f"PileCollar_{i}_{sy:.2f}", 0.012, 0.011, 0.018, 5, (px, py, 0.052), mat=m["plaster_white"], parent=root, bevel=0.0)

    # Gò Rùa đứng ĐỘC LẬP giữa mặt hồ bên phải (tuyệt đối không có cầu nối vào)
    tx, ty = 0.36, 0.04
    create_cylinder("TurtleIslandRim", 0.35, 0.35, 0.044, 14, (tx, ty, 0.046), mat=m["stone_dark"], parent=root, bevel=0.0)
    create_cylinder("TurtleIsland", 0.33, 0.30, 0.078, 14, (tx, ty, 0.068), mat=m["grass"], parent=root, bevel=0.0)
    create_stepped_stairs("IslandSteps", 0.12, 0.07, 0.045, steps=3, location=(tx, ty - 0.24, 0.076), mat_step=m["stone"], with_walls=False, parent=root)

    return tx, ty, 0.105, 0.48, 0.38, 0.105


def _cleanup_mesh_attributes(meshes, weld_dist: float):
    """Chỉ giữ tối đa 1 UV layer đang dùng, bỏ color attributes thừa và hàn đỉnh trùng trước khi Decimate."""
    import bmesh

    for m in meshes:
        used_uvs = set()
        uses_vcol = False
        for slot in m.material_slots:
            mat = slot.material
            if mat and mat.use_nodes and mat.node_tree:
                for node in mat.node_tree.nodes:
                    if node.type == "UVMAP" and node.uv_map:
                        used_uvs.add(node.uv_map)
                    elif node.type in {"VERTEX_COLOR", "ATTRIBUTE"}:
                        uses_vcol = True

        if len(m.data.uv_layers) > 1:
            keep = next((uv for uv in m.data.uv_layers if uv.name in used_uvs), None)
            if keep is None:
                keep = m.data.uv_layers.active or m.data.uv_layers[0]
            keep.active = True
            keep.active_render = True
            for uv in list(m.data.uv_layers):
                if uv != keep:
                    m.data.uv_layers.remove(uv)

        if not uses_vcol and hasattr(m.data, "color_attributes"):
            while len(m.data.color_attributes) > 0:
                m.data.color_attributes.remove(m.data.color_attributes[-1])

        if weld_dist > 0 and len(m.data.vertices) > 0:
            bm = bmesh.new()
            bm.from_mesh(m.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld_dist)
            bm.to_mesh(m.data)
            bm.free()
            m.data.update()


def main():
    import bpy

    args = parse_args()
    in_path = Path(args.input).resolve()
    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(in_path))

    for obj in list(bpy.context.scene.objects):
        if obj.type not in {"MESH", "EMPTY", "ARMATURE"}:
            bpy.data.objects.remove(obj, do_unlink=True)

    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError(f"Khong co mesh trong {in_path}")

    bpy.ops.object.select_all(action="DESELECT")
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    try:
        bpy.ops.object.make_single_user(object=True, obdata=True, material=False, animation=False)
    except Exception:
        pass
    try:
        bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    except Exception:
        pass

    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)

    # Xoa mesh rong, ten trong --drop-names / ngoai --keep-names hoac --max-footprint
    keep_set = {x.strip() for x in args.keep_names.split(",") if x.strip()}
    drop_set = {x.strip() for x in args.drop_names.split(",") if x.strip()}
    kept = []
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH":
            continue
        if len(o.data.vertices) == 0 or len(o.data.polygons) == 0 or o.name in drop_set:
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if keep_set and o.name not in keep_set:
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if args.max_footprint is not None:
            mn, mx = _obj_world_bounds(o)
            sz = mx - mn
            if max(sz.x, sz.y) > args.max_footprint:
                bpy.data.objects.remove(o, do_unlink=True)
                continue
        kept.append(o)
    meshes = kept
    if not meshes:
        raise RuntimeError(f"Khong con mesh sau khi loc drop-names/max-footprint trong {in_path}")

    bpy.ops.object.select_all(action="DESELECT")
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    if abs(args.rot_z) > 1e-4:
        for m in meshes:
            m.rotation_euler.z += math.radians(args.rot_z)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)

    if args.trim_ground_z is not None:
        meshes = _trim_ground(meshes, args.trim_ground_z)
    if args.drop_tiny_outliers:
        meshes = _drop_outliers(meshes)
    if not meshes:
        raise RuntimeError(f"Khong con mesh hop le sau khi lam sach {in_path}")

    # Xoa du lieu mo coi (nhu sky texture cua mesh da bi xoa) truoc khi do ảnh
    try:
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception:
        pass

    raw_tris = sum(_count_mesh_tris(m) for m in meshes)

    ax, ay, az, fit_w, fit_d, extra_h = _build_plinth(args.plinth)
    avail_w = fit_w if fit_w is not None else args.max_w
    avail_d = fit_d if fit_d is not None else args.max_d
    avail_h = max(0.30, args.max_h - extra_h)

    min_v, max_v = _world_bounds(meshes)
    size = max_v - min_v
    cx = (min_v.x + max_v.x) * 0.5
    cy = (min_v.y + max_v.y) * 0.5
    scale = min(
        avail_w / max(1e-4, size.x),
        avail_d / max(1e-4, size.y),
        avail_h / max(1e-4, size.z),
    )

    z_embed = max(0.0, args.sink_plinth)
    for m in meshes:
        for v in m.data.vertices:
            v.co.x = (v.co.x - cx) * scale + ax
            v.co.y = (v.co.y - cy) * scale + ay
            v.co.z = (v.co.z - min_v.z) * scale + (az - z_embed)
        m.data.update()

    all_scene_meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    plinth_meshes = [o for o in all_scene_meshes if o not in meshes]
    plinth_tris = sum(_count_mesh_tris(o) for o in plinth_meshes)
    target_for_main = max(1200, args.target_tris - plinth_tris)
    cap_for_main = max(1500, args.max_tris_cap - plinth_tris)

    _cleanup_mesh_attributes(meshes, args.weld_dist)
    _decimate_meshes(meshes, target_for_main, cap_for_main, args.planar_deg)

    if args.auto_smooth_deg > 0:
        _apply_edge_split(meshes, args.auto_smooth_deg)

    _sanitize_materials(all_scene_meshes, strip_noncolor=args.strip_noncolor_maps)

    def _make_empty(name):
        emp = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(emp)
        emp.location = (0, 0, 0)
        return emp

    core_root = _make_empty("CORE_MAIN")
    env_root = _make_empty("ENV_SURROUND")
    surround_tokens = {s.strip() for s in args.surround_names.split(",") if s.strip()}

    def _is_surround_name(name):
        return any(name == tok or name.startswith(tok + ".") for tok in surround_tokens)

    def _reparent_keep_world(obj, parent_empty):
        mw = obj.matrix_world.copy()
        obj.parent = parent_empty
        obj.matrix_parent_inverse.identity()
        obj.matrix_world = mw

    plinth_roots = [
        o for o in bpy.context.scene.objects
        if o.type == "EMPTY" and o.name.startswith("PLINTH_")
    ]
    for pr in plinth_roots:
        _reparent_keep_world(pr, env_root)

    for pm in plinth_meshes:
        if pm.parent is None or pm.parent not in plinth_roots:
            _reparent_keep_world(pm, env_root)

    for m in meshes:
        if _is_surround_name(m.name):
            _reparent_keep_world(m, env_root)
        else:
            _reparent_keep_world(m, core_root)
    try:
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception:
        pass
    _fix_1ch_and_pack_images(albedo_lift=args.albedo_lift)

    ladder = [
        (args.tex_size, 82, None),
        (args.tex_size, 72, None),
        (min(args.tex_size, 384), 72, None),
        (min(args.tex_size, 256), 68, None),
        (min(args.tex_size, 256), 56, 6800),
        (min(args.tex_size, 192), 50, 5600),
    ]

    keep_vcol = any(hasattr(o.data, "color_attributes") and len(o.data.color_attributes) > 0 for o in all_scene_meshes)
    final_kb = 0.0
    final_tris = 0
    for tex_sz, qual, extra_tris in ladder:
        if extra_tris is not None and sum(_count_mesh_tris(o) for o in all_scene_meshes) > extra_tris:
            _decimate_meshes(meshes, max(1000, extra_tris - plinth_tris), max(1200, extra_tris - plinth_tris), 0.0)
        _downscale_and_pack_images(tex_sz)
        bpy.ops.export_scene.gltf(
            filepath=str(out_path),
            export_format="GLB",
            export_yup=True,
            export_apply=True,
            export_tangents=False,
            export_attributes=False,
            export_unused_images=False,
            export_unused_textures=False,
            export_vertex_color="MATERIAL" if keep_vcol else "NONE",
            export_image_format="WEBP",
            export_image_quality=qual,
        )
        final_kb = out_path.stat().st_size / 1024.0
        final_tris = sum(_count_mesh_tris(o) for o in all_scene_meshes)
        if final_kb <= args.max_kb:
            break

    mn_f, mx_f = _world_bounds(all_scene_meshes)
    dims = mx_f - mn_f
    print(
        f"[normalize_landmark] {out_path.name}: {raw_tris} -> {final_tris} tris | "
        f"{final_kb:.1f} KB | dims={dims.x:.3f}x{dims.y:.3f}x{dims.z:.3f} (z0={mn_f.z:.3f}) | "
        f"mats={len(bpy.data.materials)} | imgs={len(bpy.data.images)}"
    )


if __name__ == "__main__":
    main()
