"""
Dựng hoàn chỉnh 3 asset 3D chuẩn Blender 5.1.2 (Headless bpy) cho Bàn Cờ 48 Ô ROKR Fortune Quest:
  1. public/models/board_rokr_48.glb      — Hộp bàn 8 mặt vát góc 45°, hành lang vòm 3D, 44 khay ô có hốc xây nhà, 4 góc, Biển Đông, Đất liền Đông Dương, 2 chồng thẻ & Hoàng Sa / Trường Sa
  2. public/models/vietnam_provinces_34.glb — 34 tỉnh hậu sáp nhập 2025 (node PROV_<id>, tâm pivot tại Polylabel, tách khối để nổi lơ lửng)
  3. public/models/bronze_drum_wheel.glb   — Trống đồng bàn quay bi 14 ô (DRUM_BASE, DRUM_ROTOR, DRUM_KNOB, DRUM_MARBLE)

Chạy bằng lệnh (HOANGLINH-PC):
  & "D:\\Blender\\blender.exe" -b -P scripts/blender/build_rokr_board_48.py
"""
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Matrix

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(THIS_DIR, "..", ".."))
OUT_DIR = os.path.join(REPO_ROOT, "public", "models")
GRAPH_JSON = os.path.join(REPO_ROOT, "data", "board_graph.json")
MAP_JSON = os.path.join(REPO_ROOT, "data", "vn_provinces_34_simplified.json")
PRESET_JSON = os.path.join(REPO_ROOT, "art", "preset.json")

if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from lib_diorama import (
    apply_smooth_diorama,
    clear_scene,
    create_box,
    create_cylinder,
    create_empty,
    create_torus_ring,
    export_glb,
    link_to_parent,
    make_pbr_mat,
)

# Hằng số đồng bộ giữa Board 48 ô & Sa bàn 34 tỉnh (khớp Three.js export_yup=True)
MS = 0.355
MX = -6.9
MZ = 1.35
RAISE = 1.55
CORNER_CHAMFER = 3.2
CABINET_HALF = 25.20  # 50.4 x 50.4


def to_blender_xy(wx, wz):
    """Chuyển tọa độ Three.js (wx, wz) sang Blender XY (bl_x = wx, bl_y = -wz)."""
    return (wx, -wz)


def carto_to_blender_xy(px, py):
    """Chuyển đỉnh Cartogram (s_map_data) sang Blender XY."""
    wx = px * MS + MX
    wz = py * MS + MZ
    return (wx, -wz)


SEA_HALF = 18.95
VN_DIAG_ANGLE_RAD = math.radians(-40.0)  # -40°: tối ưu sa bàn rộng nhất dọc đường chéo
VN_DIAG_COS = math.cos(VN_DIAG_ANGLE_RAD)
VN_DIAG_SIN = math.sin(VN_DIAG_ANGLE_RAD)
VN_DIAG_SCALE = 0.45
VN_BASE_CENTER = (-1.2, 0.8)
VN_DIAG_MID_RX = -1.6907
VN_DIAG_MID_RZ = 1.2671
VN_DIAG_OX = VN_BASE_CENTER[0] - VN_DIAG_MID_RX * VN_DIAG_SCALE
VN_DIAG_OZ = VN_BASE_CENTER[1] - VN_DIAG_MID_RZ * VN_DIAG_SCALE


def init_vn_diag_bounds(map_data):
    """Đồng bộ chính xác tâm xoay -40° từ toàn bộ đỉnh rawPolys của 34 tỉnh."""
    global VN_DIAG_MID_RX, VN_DIAG_MID_RZ, VN_DIAG_OX, VN_DIAG_OZ
    rxs, rzs = [], []
    for prov in map_data.get("provinces", []):
        for poly in prov.get("rawPolys", []):
            for ring in poly:
                for px, py in ring:
                    rxs.append(px * VN_DIAG_COS - py * VN_DIAG_SIN)
                    rzs.append(px * VN_DIAG_SIN + py * VN_DIAG_COS)
    if rxs and rzs:
        VN_DIAG_MID_RX = (min(rxs) + max(rxs)) * 0.5
        VN_DIAG_MID_RZ = (min(rzs) + max(rzs)) * 0.5
        VN_DIAG_OX = VN_BASE_CENTER[0] - VN_DIAG_MID_RX * VN_DIAG_SCALE
        VN_DIAG_OZ = VN_BASE_CENTER[1] - VN_DIAG_MID_RZ * VN_DIAG_SCALE


def raw_diag_to_blender_xy(px, py):
    """Chuyển đỉnh bản đồ thực (rawPolys) xoay -40 độ theo trục chéo bàn cờ sang Blender XY."""
    rx = px * VN_DIAG_COS - py * VN_DIAG_SIN
    rz = px * VN_DIAG_SIN + py * VN_DIAG_COS
    wx = rx * VN_DIAG_SCALE + VN_DIAG_OX
    wz = rz * VN_DIAG_SCALE + VN_DIAG_OZ
    return (wx, -wz)


def assign_sea_planar_uv(obj, sea_half=SEA_HALF):
    """Gán UV phẳng toàn cục [-sea_half..sea_half] -> [0..1] đồng bộ với CENTER_SEA_WELL."""
    mesh = obj.data
    uv_layer = mesh.uv_layers.active or mesh.uv_layers.new(name="UVMap")
    ox, oy = obj.location.x, obj.location.y
    span = 2.0 * sea_half
    for poly in mesh.polygons:
        for loop_idx in poly.loop_indices:
            v = mesh.vertices[mesh.loops[loop_idx].vertex_index].co
            wx = ox + v.x
            wy = oy + v.y
            uv_layer.data[loop_idx].uv = ((wx + sea_half) / span, (wy + sea_half) / span)


def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    return (r, g, b, alpha)


def load_materials(preset):
    m = preset.get("materials", {})
    def rough(name, d): return m.get(name, {}).get("roughness", d)
    def metal(name, d): return m.get(name, {}).get("metallic", d)

    return {
        "wood_dark": make_pbr_mat("MAT_WOOD_DARK", (0.20, 0.12, 0.06, 1.0), rough("MAT_WOOD_DARK", 0.52), metal("MAT_WOOD_DARK", 0.06)),
        "wood_mid": make_pbr_mat("MAT_WOOD_MID", (0.45, 0.28, 0.14, 1.0), rough("MAT_WOOD_MID", 0.48), metal("MAT_WOOD_MID", 0.05)),
        "wood_light": make_pbr_mat("MAT_WOOD_LIGHT", (0.76, 0.58, 0.36, 1.0), rough("MAT_WOOD_LIGHT", 0.58), metal("MAT_WOOD_LIGHT", 0.02)),
        "brass": make_pbr_mat("MAT_BRASS_TRIM", (0.85, 0.65, 0.23, 1.0), rough("MAT_BRASS_TRIM", 0.26), metal("MAT_BRASS_TRIM", 0.90)),
        "bronze": make_pbr_mat("MAT_BRONZE_DRUM", (0.69, 0.47, 0.23, 1.0), rough("MAT_BRONZE_DRUM", 0.30), metal("MAT_BRONZE_DRUM", 0.88)),
        "bronze_dark": make_pbr_mat("MAT_BRONZE_DARK", (0.40, 0.25, 0.11, 1.0), rough("MAT_BRONZE_DARK", 0.38), metal("MAT_BRONZE_DARK", 0.82)),
        "steel": make_pbr_mat("MAT_MARBLE_STEEL", (0.91, 0.92, 0.95, 1.0), rough("MAT_MARBLE_STEEL", 0.10), metal("MAT_MARBLE_STEEL", 0.96)),
        "sea": make_pbr_mat("MAT_SEA_WELL", (0.38, 0.72, 0.81, 1.0), rough("MAT_SEA_WELL", 0.22), metal("MAT_SEA_WELL", 0.08)),
        "indochina": make_pbr_mat("MAT_INDOCHINA_LAND", (0.37, 0.32, 0.24, 1.0), rough("MAT_INDOCHINA_LAND", 0.78), metal("MAT_INDOCHINA_LAND", 0.02)),
        "prov_unowned": make_pbr_mat("MAT_PROV_UNOWNED", (0.85, 0.79, 0.67, 1.0), rough("MAT_PROV_UNOWNED", 0.72), metal("MAT_PROV_UNOWNED", 0.02)),
        "island_red": make_pbr_mat("MAT_ISLAND_RED", (0.84, 0.14, 0.24, 1.0), rough("MAT_ISLAND_RED", 0.48), metal("MAT_ISLAND_RED", 0.05)),
        "card_chance": make_pbr_mat("MAT_CARD_CHANCE", (0.78, 0.08, 0.18, 1.0), rough("MAT_CARD_CHANCE", 0.45), metal("MAT_CARD_CHANCE", 0.04)),
        "card_chest": make_pbr_mat("MAT_CARD_CHEST", (0.17, 0.42, 0.56, 1.0), rough("MAT_CARD_CHEST", 0.45), metal("MAT_CARD_CHEST", 0.04)),
        "card_paper": make_pbr_mat("MAT_CARD_PAPER", (0.94, 0.88, 0.76, 1.0), rough("MAT_CARD_PAPER", 0.72), metal("MAT_CARD_PAPER", 0.0)),
        "ruby": make_pbr_mat("MAT_RUBY_KNOB", (0.82, 0.09, 0.16, 1.0), rough("MAT_RUBY_KNOB", 0.22), metal("MAT_RUBY_KNOB", 0.18)),
        "socket_floor": make_pbr_mat("MAT_SOCKET_FLOOR", (0.32, 0.20, 0.10, 1.0), rough("MAT_SOCKET_FLOOR", 0.65), metal("MAT_SOCKET_FLOOR", 0.05)),
        "led_warm": make_pbr_mat("MAT_LED_WARM", (1.0, 0.78, 0.34, 1.0), rough("MAT_LED_WARM", 0.30), 0.0, emission=(1.0, 0.75, 0.28, 1.0), emission_strength=1.1),
        "gold": make_pbr_mat("MAT_GOLD", (0.95, 0.78, 0.22, 1.0), rough("MAT_GOLD", 0.25), metal("MAT_GOLD", 0.85), emission=(0.95, 0.75, 0.2, 1.0), emission_strength=0.25),
    }


def chamfered_rect_pts(hx, hy, c):
    """Tạo danh sách 8 điểm ngược chiều kim đồng hồ cho hình chữ nhật vát góc 45 độ."""
    return [
        (hx - c, -hy),
        (hx, -hy + c),
        (hx, hy - c),
        (hx - c, hy),
        (-hx + c, hy),
        (-hx, hy - c),
        (-hx, -hy + c),
        (-hx + c, -hy),
    ]


def extrude_polygon_prism(bm, pts, z0, z1, include_caps=True):
    """Đùn một đa giác 2D (CCW) từ z0 lên z1 trong bmesh có sẵn."""
    bot = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    top = [bm.verts.new((x, y, z1)) for (x, y) in pts]
    n = len(pts)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((bot[i], bot[ni], top[ni], top[i]))
    if include_caps:
        bm.faces.new(list(reversed(bot)))
        bm.faces.new(top)


def extrude_ring_prism(bm, outer_pts, inner_pts, z0, z1):
    """Đùn vành kín giữa outer_pts (N điểm CCW) và inner_pts (N điểm CCW cùng thứ tự góc)."""
    n = len(outer_pts)
    ob = [bm.verts.new((x, y, z0)) for (x, y) in outer_pts]
    ot = [bm.verts.new((x, y, z1)) for (x, y) in outer_pts]
    ib = [bm.verts.new((x, y, z0)) for (x, y) in inner_pts]
    it = [bm.verts.new((x, y, z1)) for (x, y) in inner_pts]
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((ob[i], ob[ni], ot[ni], ot[i]))
        bm.faces.new((ib[ni], ib[i], it[i], it[ni]))
        bm.faces.new((ot[i], ot[ni], it[ni], it[i]))
        bm.faces.new((ib[i], ib[ni], ob[ni], ob[i]))


def build_mesh_obj(name, bm, mat, parent=None, smooth=True, recalc_normals=True, bevel_w=0.0):
    if recalc_normals:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    if bevel_w > 0:
        apply_smooth_diorama(obj, bevel_width=bevel_w, segments=1)
    elif smooth:
        wn = obj.modifiers.new(name="DioramaWeightedNormal", type="WEIGHTED_NORMAL")
        wn.mode = "FACE_AREA"
        wn.weight = 50
        wn.keep_sharp = False
    return obj


def add_local_box(bm, cx, cy, cz, sx, sy, sz, rot_z=0.0):
    """Thêm khối hộp đã xoay quanh Z vào bmesh hợp nhất."""
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    local = [
        (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
        (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
    ]
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    verts = []
    for x, y, z in local:
        rx = x * ca - y * sa + cx
        ry = x * sa + y * ca + cy
        verts.append(bm.verts.new((rx, ry, z + cz)))
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5),
        (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    for f in faces:
        bm.faces.new([verts[i] for i in f])


def add_arch_bay_to_bm(bm, span, bay_h, depth, z0, arch_r_ratio=0.36, segs=6, rot_z=0.0, center_xy=(0.0, 0.0)):
    """Dựng 1 khoang cột + vòm cung 3D thật (hai trụ đứng + vòm cong khép phía trên)."""
    half = span * 0.5
    pillar_w = span * 0.14
    arch_r = half - pillar_w
    spring_z = z0 + bay_h * arch_r_ratio
    top_z = z0 + bay_h

    # Xây dải mặt trước (outer) và mặt sau (inner = 0) dọc theo X cục bộ, sau đó xoay theo rot_z + dịch tới center_xy
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    def xf(lx, ly, lz):
        return (lx * ca - ly * sa + center_xy[0], lx * sa + ly * ca + center_xy[1], lz)

    # Trụ trái, phải và mặt vòm nối: tạo lưới đơn giản khép kín
    # Các điểm viền trong của vòm (từ đáy chân cột trái lên vòm sang đáy chân cột phải)
    inner_arch = [(-arch_r, z0), (-arch_r, spring_z)]
    for k in range(1, segs):
        ang = math.pi - math.pi * (k / segs)
        inner_arch.append((arch_r * math.cos(ang), spring_z + arch_r * math.sin(ang)))
    inner_arch.append((arch_r, spring_z))
    inner_arch.append((arch_r, z0))

    outer_edge = [(-half, z0), (-half, top_z)]
    for k in range(1, segs):
        lx = -arch_r + (2.0 * arch_r) * (k / segs)
        outer_edge.append((lx, top_z))
    outer_edge.append((half, top_z))
    outer_edge.append((half, z0))

    # Tạo dải khối dày depth theo hướng +Y (hướng ra ngoài mặt tường)
    m = len(inner_arch)
    vf_in = [bm.verts.new(xf(x, depth, z)) for (x, z) in inner_arch]
    vb_in = [bm.verts.new(xf(x, 0.0, z)) for (x, z) in inner_arch]
    vf_out = [bm.verts.new(xf(x, depth, z)) for (x, z) in outer_edge]
    vb_out = [bm.verts.new(xf(x, 0.0, z)) for (x, z) in outer_edge]

    for i in range(m - 1):
        # Mặt trước (hướng +Y outward)
        bm.faces.new((vf_in[i], vf_out[i], vf_out[i + 1], vf_in[i + 1]))
        # Mặt sau (hướng -Y)
        bm.faces.new((vb_in[i + 1], vb_out[i + 1], vb_out[i], vb_in[i]))
        # Lòng trong vòm (nhìn rõ từ góc nghiêng)
        bm.faces.new((vb_in[i], vf_in[i], vf_in[i + 1], vb_in[i + 1]))
        # Mặt ngoài / đỉnh
        bm.faces.new((vf_out[i], vb_out[i], vb_out[i + 1], vf_out[i + 1]))

    # Nắp đáy hai chân cột
    bm.faces.new((vb_out[0], vb_in[0], vf_in[0], vf_out[0]))
    bm.faces.new((vf_out[-1], vf_in[-1], vb_in[-1], vb_out[-1]))


def curve_2d_extrude(name, rings_xy, z0, depth, bevel_depth, mat, parent=None, fill_mode="BOTH", bevel_res=1):
    """Dùng đường cong 2D của Blender tạo đa giác có lỗ thủng & bo viền tự nhiên, sau đó convert Mesh."""
    curve_data = bpy.data.curves.new(name + "_Curve", type="CURVE")
    curve_data.dimensions = "2D"
    curve_data.fill_mode = fill_mode
    curve_data.extrude = depth * 0.5
    curve_data.bevel_depth = bevel_depth
    curve_data.bevel_resolution = bevel_res

    for ring in rings_xy:
        if len(ring) < 3:
            continue
        # Loại bỏ đỉnh trùng sát nhau để tránh lỗi triangulate
        cleaned = []
        for x, y in ring:
            if not cleaned or math.hypot(x - cleaned[-1][0], y - cleaned[-1][1]) > 1e-4:
                cleaned.append((x, y))
        if len(cleaned) >= 2 and math.hypot(cleaned[0][0] - cleaned[-1][0], cleaned[0][1] - cleaned[-1][1]) <= 1e-4:
            cleaned.pop()
        if len(cleaned) < 3:
            continue

        spline = curve_data.splines.new("POLY")
        spline.points.add(len(cleaned) - 1)
        for idx, (x, y) in enumerate(cleaned):
            spline.points[idx].co = (x, y, 0.0, 1.0)
        spline.use_cyclic_u = True

    obj = bpy.data.objects.new(name, curve_data)
    obj.location = (0.0, 0.0, z0 + depth * 0.5)
    link_to_parent(obj, parent)

    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    wn = obj.modifiers.new(name="DioramaWeightedNormal", type="WEIGHTED_NORMAL")
    wn.mode = "FACE_AREA"
    wn.weight = 50
    wn.keep_sharp = False
    return obj


def dedup_and_smooth_chaikin(pts, iterations=1):
    """Làm mượt nhẹ đường gấp khúc bằng Chaikin, giữ nguyên các điểm đầu-cuối."""
    res = list(pts)
    for _ in range(iterations):
        if len(res) < 3:
            break
        nxt = [res[0]]
        for i in range(len(res) - 1):
            p0, p1 = res[i], res[i + 1]
            if i > 0:
                nxt.append((0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]))
            if i < len(res) - 2:
                nxt.append((0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1]))
        nxt.append(res[-1])
        res = nxt
    return res


def build_board_rokr_48(graph_data, map_data, preset):
    clear_scene()
    mats = load_materials(preset)
    root = create_empty("ROOT_BOARD_ROKR_48", (0.0, 0.0, 0.0))

    # =========================================================================
    # 1. THÂN HỘP GỖ 8 MẶT VÁT GÓC 45° & HÀNH LANG VÒM CỘT ROKR 3D THẬT
    # =========================================================================
    cab_parent = create_empty("BOARD_CABINET", (0.0, 0.0, 0.0), parent=root)

    # Đế đồng dưới cùng (chân viền 8 mặt)
    bm_brass = bmesh.new()
    extrude_polygon_prism(bm_brass, chamfered_rect_pts(25.45, 25.45, 3.30), -2.62, -2.36)
    # Chỉ đồng trang trí kẹp tầng hành lang (trên và dưới dãy vòm)
    extrude_ring_prism(
        bm_brass,
        chamfered_rect_pts(24.92, 24.92, 3.12),
        chamfered_rect_pts(24.48, 24.48, 2.95),
        -1.92, -1.78,
    )
    extrude_ring_prism(
        bm_brass,
        chamfered_rect_pts(25.00, 25.00, 3.15),
        chamfered_rect_pts(24.48, 24.48, 2.95),
        1.12, 1.28,
    )
    # Gờ đồng bo quanh mép ngoài trên cùng
    extrude_ring_prism(
        bm_brass,
        chamfered_rect_pts(24.62, 24.62, 3.00),
        chamfered_rect_pts(24.24, 24.24, 2.86),
        1.55, 1.84,
    )
    build_mesh_obj("CABINET_BRASS_TRIMS", bm_brass, mats["brass"], parent=cab_parent, smooth=False, bevel_w=0.0)

    # Phào gỗ tối + đáy hộp dưới lòng biển + vành lõi rỗng bao quanh lòng bàn 36x36 + gờ ngoài cùng
    bm_dark = bmesh.new()
    extrude_polygon_prism(bm_dark, chamfered_rect_pts(25.15, 25.15, 3.20), -2.36, -1.92)
    extrude_polygon_prism(bm_dark, chamfered_rect_pts(24.36, 24.36, 2.90), -1.78, -0.06)
    extrude_ring_prism(
        bm_dark,
        chamfered_rect_pts(24.36, 24.36, 2.90),
        chamfered_rect_pts(18.02, 18.02, 0.08),
        -0.06, 1.28,
    )
    # Vành bao ngoài nhô cao 0.28 quanh cả 8 cạnh (hướng vát góc 45 độ)
    extrude_ring_prism(
        bm_dark,
        chamfered_rect_pts(CABINET_HALF, CABINET_HALF, CORNER_CHAMFER),
        chamfered_rect_pts(24.62, 24.62, 3.00),
        1.28, 1.82,
    )
    build_mesh_obj("CABINET_WOOD_DARK", bm_dark, mats["wood_dark"], parent=cab_parent, smooth=False, bevel_w=0.0)

    # Sàn gỗ trung đỡ 48 ô (từ 18.0 đến 25.25, tại z = 1.28..1.55)
    bm_mid = bmesh.new()
    extrude_ring_prism(
        bm_mid,
        chamfered_rect_pts(25.25, 25.25, 3.24),
        chamfered_rect_pts(18.00, 18.00, 0.08),
        1.28, 1.55,
    )
    build_mesh_obj("CABINET_DECK_RING", bm_mid, mats["wood_mid"], parent=cab_parent, smooth=False, bevel_w=0.0)

    # Dải LED vàng ấm nằm lọt bên trong hốc vòm cột (phát sáng dịu khi bật đêm)
    bm_led = bmesh.new()
    extrude_ring_prism(
        bm_led,
        chamfered_rect_pts(24.44, 24.44, 2.93),
        chamfered_rect_pts(24.36, 24.36, 2.90),
        0.55, 0.92,
    )
    build_mesh_obj("CABINET_LED_BACKLIGHT", bm_led, mats["led_warm"], parent=cab_parent, smooth=False, bevel_w=0.0)

    # =========================================================================
    # 2. COLONNADE_ARCHES — DÃY VÒM CỘT 3D CHẠY ĐỦ 8 MẶT HỘP ROKR
    # =========================================================================
    bm_arch = bmesh.new()
    pts_core = chamfered_rect_pts(24.46, 24.46, 2.94)
    # Mỗi cạnh (i -> i+1) xây các vòm cung hướng pháp tuyến ra ngoài
    for i in range(8):
        p0 = pts_core[i]
        p1 = pts_core[(i + 1) % 8]
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        edge_len = math.hypot(dx, dy)
        # Hướng tiếp tuyến và pháp tuyến ngoài (khi CCW: normal ngoài là (dy, -dx)/len)
        rot_z = math.atan2(dy, dx)
        # Kiểm tra pháp tuyến ngoài của (rot_z): local +Y sau khi xoay sẽ thành (-sin(rot_z), cos(rot_z)) = (-dy, dx)/len
        # Vì pts_core là CCW nên ngoài là (+dy, -dx). Nếu muốn local +Y hướng ra ngoài, rot_z phải xoay thêm pi!
        rot_out = rot_z + math.pi
        num_bays = 13 if edge_len > 20.0 else 2
        bay_span = edge_len / num_bays
        for k in range(num_bays):
            t = (k + 0.5) / num_bays
            cx = p0[0] + dx * t
            cy = p0[1] + dy * t
            add_arch_bay_to_bm(
                bm_arch,
                span=bay_span * 0.985,
                bay_h=2.88,
                depth=0.34,
                z0=-1.76,
                arch_r_ratio=0.40,
                segs=6,
                rot_z=rot_out,
                center_xy=(cx, cy),
            )
    # 8 trụ đứng bo góc nối tiếp giữa cạnh thẳng và vát 45°
    for (vx, vy) in pts_core:
        add_local_box(bm_arch, vx, vy, -0.32, 0.56, 0.56, 2.92, rot_z=math.pi / 4)
    build_mesh_obj("COLONNADE_ARCHES", bm_arch, mats["wood_mid"], parent=root, smooth=True, bevel_w=0.0)

    # =========================================================================
    # 3. INNER_COURTYARD_RIM — THÀNH TRONG LÒNG BIỂN 36x36 + 4 ĐẦU CỔNG CHỈ HƯỚNG
    # =========================================================================
    rim_parent = create_empty("INNER_COURTYARD_RIM", (0.0, 0.0, 0.0), parent=root)
    bm_inner_wood = bmesh.new()
    bm_inner_brass = bmesh.new()
    sq_out = [(-18.08, -18.08), (18.08, -18.08), (18.08, 18.08), (-18.08, 18.08)]
    sq_in = [(-17.75, -17.75), (17.75, -17.75), (17.75, 17.75), (-17.75, 17.75)]
    extrude_ring_prism(bm_inner_wood, sq_out, sq_in, 0.0, 1.54)
    # 4 cầu cổng trang trí kiểu ROKR tại trung tâm 4 cạnh lòng bàn
    for (cx, cy, sx, sy) in [
        (0.0, 17.45, 3.8, 0.9),
        (0.0, -17.45, 3.8, 0.9),
        (17.45, 0.0, 0.9, 3.8),
        (-17.45, 0.0, 0.9, 3.8),
    ]:
        add_local_box(bm_inner_wood, cx, cy, 0.72, sx, sy, 1.44)
        add_local_box(bm_inner_brass, cx, cy, 1.52, sx * 0.9, sy * 0.9, 0.14)
    extrude_ring_prism(
        bm_inner_brass,
        [(-18.14, -18.14), (18.14, -18.14), (18.14, 18.14), (-18.14, 18.14)],
        [(-17.80, -17.80), (17.80, -17.80), (17.80, 17.80), (-17.80, 17.80)],
        1.54, 1.66,
    )
    build_mesh_obj("INNER_WALL_WOOD", bm_inner_wood, mats["wood_dark"], parent=rim_parent, smooth=False, bevel_w=0.0)
    build_mesh_obj("INNER_WALL_BRASS", bm_inner_brass, mats["brass"], parent=rim_parent, smooth=False, bevel_w=0.0)

    # =========================================================================
    # 4. 4 GÓC BÁT GIÁC VÁT CẠNH & 44 KHAY Ô CÓ HỐC XÂY NHÀ 3D
    # =========================================================================
    bm_trays_dark = bmesh.new()
    bm_sockets_floor = bmesh.new()
    bm_sockets_brass = bmesh.new()

    for node in graph_data["nodes"]:
        wx = node["coords"]["x"]
        wz = node["coords"]["z"]
        bx, by = to_blender_xy(wx, wz)
        lay = node["layout"]

        if lay["isCorner"]:
            # Hình vuông 6.0x6.0 vát góc ngoài khớp với chamfer 45 độ của tủ bàn
            hx, hy = 2.98, 2.98
            ci = lay["cornerIndex"]
            # Vát góc đúng đỉnh ngoài cùng hướng ra góc bàn:
            # Blender XY: NW (ci=0) ở (-21.1, +21.1) -> góc ngoài (-hx, +hy)
            # NE (ci=1) ở (+21.1, +21.1) -> (+hx, +hy); SE (ci=2) ở (+21.1, -21.1) -> (+hx, -hy); SW (ci=3) ở (-21.1, -21.1) -> (-hx, -hy)
            pts = [
                (bx - hx, by - hy),
                (bx + hx, by - hy),
                (bx + hx, by + hy),
                (bx - hx, by + hy),
            ]
            c_cut = 1.65
            if ci == 0:  # NW: góc (-hx, +hy)
                pts = [(bx - hx, by - hy), (bx + hx, by - hy), (bx + hx, by + hy), (bx - hx + c_cut, by + hy), (bx - hx, by + hy - c_cut)]
            elif ci == 1:  # NE: góc (+hx, +hy)
                pts = [(bx - hx, by - hy), (bx + hx, by - hy), (bx + hx, by + hy - c_cut), (bx + hx - c_cut, by + hy), (bx - hx, by + hy)]
            elif ci == 2:  # SE: góc (+hx, -hy)
                pts = [(bx - hx, by - hy), (bx + hx - c_cut, by - hy), (bx + hx, by - hy + c_cut), (bx + hx, by + hy), (bx - hx, by + hy)]
            else:  # SW: góc (-hx, -hy)
                pts = [(bx - hx + c_cut, by - hy), (bx + hx, by - hy), (bx + hx, by + hy), (bx - hx, by + hy), (bx - hx, by - hy + c_cut)]

            extrude_polygon_prism(bm_trays_dark, pts, RAISE, RAISE + 0.34)
            # Vòng chỉ đồng bát giác căn đúng tâm góc (bx, by) ôm trọn ô góc
            for k in range(8):
                a0 = k * math.pi / 4 + math.pi / 8
                a1 = (k + 1) * math.pi / 4 + math.pi / 8
                add_local_box(
                    bm_sockets_brass,
                    bx + math.cos((a0 + a1) * 0.5) * 2.42,
                    by + math.sin((a0 + a1) * 0.5) * 2.42,
                    RAISE + 0.39,
                    0.16, 1.92, 0.08,
                    rot_z=(a0 + a1) * 0.5,
                )
        else:
            w = lay["width"] - 0.12
            d = lay["depth"] - 0.12
            # Đế khay ô
            add_local_box(bm_trays_dark, bx, by, RAISE + 0.14, w, d, 0.28)

            # Hốc lõm xây nhà tại socketPos (nửa trong ô)
            sbx, sby = to_blender_xy(node["socketPos"]["x"], node["socketPos"]["z"])
            side = lay["side"]
            vert = (side % 2 == 0)
            sw = (w - 0.44) if vert else 2.15
            sd = 2.15 if vert else (d - 0.44)

            add_local_box(bm_sockets_floor, sbx, sby, RAISE + 0.36, sw, sd, 0.08)
            # 4 thành đồng bo quanh hốc xây nhà
            rail_h = 0.14
            rail_z = RAISE + 0.44
            add_local_box(bm_sockets_brass, sbx, sby + sd * 0.5 + 0.04, rail_z, sw + 0.16, 0.09, rail_h)
            add_local_box(bm_sockets_brass, sbx, sby - sd * 0.5 - 0.04, rail_z, sw + 0.16, 0.09, rail_h)
            add_local_box(bm_sockets_brass, sbx - sw * 0.5 - 0.04, sby, rail_z, 0.09, sd, rail_h)
            add_local_box(bm_sockets_brass, sbx + sw * 0.5 + 0.04, sby, rail_z, 0.09, sd, rail_h)

    build_mesh_obj("TILE_FRAMES_44", bm_trays_dark, mats["wood_dark"], parent=root, smooth=False, bevel_w=0.0)
    build_mesh_obj("TILE_SOCKETS_FLOOR", bm_sockets_floor, mats["socket_floor"], parent=root, smooth=False, bevel_w=0.0)
    build_mesh_obj("TILE_SOCKETS_BRASS", bm_sockets_brass, mats["brass"], parent=root, smooth=False, bevel_w=0.0)

    # =========================================================================
    # 5. CENTER_SEA_WELL — ĐÁY LÒNG BIỂN ĐÔNG (36x36 CÓ UV PHẲNG CHUẨN)
    # =========================================================================
    bm_sea = bmesh.new()
    nx, ny = 8, 8
    verts_grid = []
    for ix in range(nx + 1):
        row = []
        tx = ix / nx
        for iy in range(ny + 1):
            ty = iy / ny
            row.append(bm_sea.verts.new((-17.95 + tx * 35.9, -17.95 + ty * 35.9, 0.0)))
        verts_grid.append(row)
    uv_layer = bm_sea.loops.layers.uv.new("UVMap")
    for ix in range(nx):
        for iy in range(ny):
            f = bm_sea.faces.new((
                verts_grid[ix][iy],
                verts_grid[ix + 1][iy],
                verts_grid[ix + 1][iy + 1],
                verts_grid[ix][iy + 1],
            ))
            for loop in f.loops:
                vx, vy, _ = loop.vert.co
                loop[uv_layer].uv = ((vx + 17.95) / 35.9, (vy + 17.95) / 35.9)
    build_mesh_obj("CENTER_SEA_WELL", bm_sea, mats["sea"], parent=root, smooth=False, bevel_w=0.0)

    # =========================================================================
    # 6. INDOCHINA_LAND — ĐẤT LIỀN ĐÔNG DƯƠNG TRẦM ÔM KHÍT BIÊN GIỚI BẮC & TÂY
    # =========================================================================
    indo_world = [
        (-17.90, -17.90),
        (1.65, -17.90),
        (1.05, -15.00),
        (0.35, -12.80),
        (-0.35, -11.30),
        (-1.60, -10.80),
        (-3.20, -12.00),
        (-4.40, -14.10),
        (-7.80, -13.90),
        (-9.20, -12.30),
        (-12.30, -13.50),
        (-12.30, -11.80),
        (-10.80, -10.80),
        (-8.50, -8.50),
        (-7.50, -6.60),
        (-8.50, -5.40),
        (-7.30, -3.70),
        (-5.50, -1.20),
        (-3.80, 0.40),
        (-2.90, 2.20),
        (-3.10, 3.90),
        (-2.40, 5.20),
        (-2.50, 6.90),
        (-3.10, 9.20),
        (-4.70, 9.20),
        (-7.00, 9.20),
        (-8.20, 11.60),
        (-9.90, 11.70),
        (-11.20, 11.10),
        (-13.20, 10.30),
        (-15.80, 10.20),
        (-17.90, 11.10),
    ]
    indo_smooth_bl = [to_blender_xy(wx, wz) for (wx, wz) in dedup_and_smooth_chaikin(indo_world, iterations=1)]
    curve_2d_extrude(
        "INDOCHINA_LAND",
        [indo_smooth_bl],
        z0=0.0,
        depth=0.11,
        bevel_depth=0.015,
        mat=mats["indochina"],
        parent=root,
        bevel_res=1,
    )

    # Tầng cao nguyên Đông Dương giật nhẹ cấp 2 ở sát góc Tây Bắc
    plateau_world = [
        (-17.90, -17.90),
        (-2.00, -17.90),
        (-4.50, -15.50),
        (-11.00, -14.80),
        (-13.80, -12.60),
        (-12.20, -8.80),
        (-10.80, -4.50),
        (-8.20, 0.50),
        (-6.20, 5.20),
        (-9.50, 8.60),
        (-14.20, 8.20),
        (-17.90, 9.00),
    ]
    plateau_bl = [to_blender_xy(wx, wz) for (wx, wz) in plateau_world]
    curve_2d_extrude(
        "INDOCHINA_PLATEAU",
        [plateau_bl],
        z0=0.10,
        depth=0.11,
        bevel_depth=0.02,
        mat=mats["indochina"],
        parent=root,
        bevel_res=1,
    )

    # =========================================================================
    # 7. HAI CHỒNG THẺ CƠ HỘI & KHÍ VẬN + KHUNG ĐẢO HOÀNG SA & TRƯỜNG SA
    # =========================================================================
    def add_card_deck_tray(name_prefix, wx, wz, card_mat):
        bx, by = to_blender_xy(wx, wz)
        bm_t = bmesh.new()
        add_local_box(bm_t, bx, by, 0.08, 3.7, 4.9, 0.14)
        for (ox, oy) in [(0, 2.38), (0, -2.38)]:
            add_local_box(bm_t, bx + ox, by + oy, 0.24, 3.7, 0.18, 0.34)
        for (ox, oy) in [(-1.78, 0), (1.78, 0)]:
            add_local_box(bm_t, bx + ox, by + oy, 0.24, 0.18, 4.9, 0.34)
        build_mesh_obj(f"{name_prefix}_TRAY", bm_t, mats["wood_mid"], parent=root, smooth=False, bevel_w=0.0)

        # 4 trụ đồng góc
        bm_p = bmesh.new()
        for sx in (-1.78, 1.78):
            for sy in (-2.38, 2.38):
                add_local_box(bm_p, bx + sx, by + sy, 0.28, 0.26, 0.26, 0.48)
        build_mesh_obj(f"{name_prefix}_POSTS", bm_p, mats["brass"], parent=root, smooth=False, bevel_w=0.0)

        # Chồng 5 lá bài giấy
        bm_stack = bmesh.new()
        for k in range(5):
            add_local_box(bm_stack, bx + (k % 2 - 0.5) * 0.04, by + (k % 3 - 1) * 0.03, 0.18 + k * 0.06, 2.85, 3.95, 0.055, rot_z=(k - 2) * 0.015)
        build_mesh_obj(f"{name_prefix}_STACK", bm_stack, mats["card_paper"], parent=root, smooth=False, bevel_w=0.0)

        # Lá bài trên cùng có UV [0..1]x[0..1] để scene3d gắn CanvasTexture sắc nét
        bm_top = bmesh.new()
        hw, hd = 1.44, 1.98
        z_t = 0.50
        v = [
            bm_top.verts.new((bx - hw, by - hd, z_t)),
            bm_top.verts.new((bx + hw, by - hd, z_t)),
            bm_top.verts.new((bx + hw, by + hd, z_t)),
            bm_top.verts.new((bx - hw, by + hd, z_t)),
        ]
        f = bm_top.faces.new(v)
        uv_l = bm_top.loops.layers.uv.new("UVMap")
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        for loop, uv in zip(f.loops, uvs):
            loop[uv_l].uv = uv
        build_mesh_obj(f"{name_prefix}_TOP", bm_top, card_mat, parent=root, smooth=False, bevel_w=0.0)

    add_card_deck_tray("CARD_CHANCE", 4.6, -12.0, mats["card_chance"])
    add_card_deck_tray("CARD_CHEST", 4.6, 12.0, mats["card_chest"])

    def add_archipelago_frame(name_prefix, island_key, wx, wz, w, d):
        bx, by = to_blender_xy(wx, wz)
        bm_fr = bmesh.new()
        add_local_box(bm_fr, bx, by + d * 0.5, 0.14, w + 0.36, 0.16, 0.28)
        add_local_box(bm_fr, bx, by - d * 0.5, 0.14, w + 0.36, 0.16, 0.28)
        add_local_box(bm_fr, bx - w * 0.5, by, 0.14, 0.16, d, 0.28)
        add_local_box(bm_fr, bx + w * 0.5, by, 0.14, 0.16, d, 0.28)
        build_mesh_obj(f"{name_prefix}_FRAME", bm_fr, mats["brass"], parent=root, smooth=False, bevel_w=0.0)

        # Nền hải đồ có UV [0..1]x[0..1] để hiện tên Hoàng Sa / Trường Sa rõ ràng
        bm_bg = bmesh.new()
        hw, hd = w * 0.48, d * 0.48
        v = [
            bm_bg.verts.new((bx - hw, by - hd, 0.08)),
            bm_bg.verts.new((bx + hw, by - hd, 0.08)),
            bm_bg.verts.new((bx + hw, by + hd, 0.08)),
            bm_bg.verts.new((bx - hw, by + hd, 0.08)),
        ]
        f = bm_bg.faces.new(v)
        uv_l = bm_bg.loops.layers.uv.new("UVMap")
        for loop, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            loop[uv_l].uv = uv
        build_mesh_obj(f"{name_prefix}_CHART", bm_bg, mats["sea"], parent=root, smooth=False, bevel_w=0.0)

        # Các đảo đỏ đùn 3D thật từ Cartogram
        rings = map_data["islands"][island_key]
        all_pts = [pt for r in rings for pt in r]
        min_px = min(p[0] for p in all_pts)
        max_px = max(p[0] for p in all_pts)
        min_py = min(p[1] for p in all_pts)
        max_py = max(p[1] for p in all_pts)
        bw = max(0.01, max_px - min_px)
        bh = max(0.01, max_py - min_py)
        s = min((w - 1.1) / bw, (d - 1.6) / bh)
        rings_bl = []
        for r in rings:
            pts_bl = []
            for px, py in r:
                ix = bx - (bw * s) * 0.5 + (px - min_px) * s
                # py tăng -> Nam (-by)
                iy = by + (bh * s) * 0.5 - (py - min_py) * s + 0.15
                pts_bl.append((ix, iy))
            if len(pts_bl) >= 3:
                rings_bl.append(pts_bl)
        if rings_bl:
            curve_2d_extrude(
                f"{name_prefix}_ISLANDS",
                rings_bl,
                z0=0.08,
                depth=0.16,
                bevel_depth=0.01,
                mat=mats["island_red"],
                parent=root,
                bevel_res=0,
            )

    add_archipelago_frame("HOANG_SA", "hoangSaCarto", 12.8, -11.6, 5.8, 4.6)
    add_archipelago_frame("TRUONG_SA", "truongSaCarto", 12.8, 12.0, 5.8, 5.0)

    export_glb(os.path.join(OUT_DIR, "board_rokr_48.glb"))


def build_vietnam_provinces_34(map_data, preset):
    clear_scene()
    init_vn_diag_bounds(map_data)
    mats = load_materials(preset)
    root = create_empty("ROOT_VIETNAM_34", (0.0, 0.0, 0.0))

    highland_clusters = {"tay_bac", "viet_bac", "tay_nguyen"}

    for prov in map_data["provinces"]:
        pid = prov["id"]
        cx_r, cy_r = prov["centerRaw"]
        piv_x, piv_y = raw_diag_to_blender_xy(cx_r, cy_r)
        depth = 0.44 if prov.get("cluster") in highland_clusters else 0.36

        rings_rel = []
        for poly in prov["rawPolys"]:
            for ring in poly:
                pts = []
                for px, py in ring:
                    bx, by = raw_diag_to_blender_xy(px, py)
                    pts.append((bx - piv_x, by - piv_y))
                if len(pts) >= 3:
                    rings_rel.append(pts)

        obj = curve_2d_extrude(
            f"PROV_{pid}",
            rings_rel,
            z0=0.0,
            depth=depth,
            bevel_depth=0.014,
            mat=mats["prov_unowned"],
            parent=root,
            bevel_res=1,
        )
        obj.location = (piv_x, piv_y, 0.0)
        assign_sea_planar_uv(obj)

    export_glb(os.path.join(OUT_DIR, "vietnam_provinces_34.glb"))


def build_bronze_drum_wheel(preset):
    clear_scene()
    mats = load_materials(preset)
    root = create_empty("ROOT_BRONZE_DRUM_WHEEL", (0.0, 0.0, 0.0))

    # =========================================================================
    # 1. DRUM_BASE — LÒNG CHẢO GỖ TIỆN DỐC 40° + VÀNH TRÊN HOA VĂN ĐÔNG SƠN
    # =========================================================================
    drum_base = create_empty("DRUM_BASE", (0.0, 0.0, 0.0), parent=root)

    # Mặt cắt tiện của lòng chảo (R_ngoài = 4.95, R_bên trong rãnh = 3.50)
    bowl_prof = [
        (0.0, 0.0),
        (4.95, 0.0),
        (4.95, 0.25),
        (4.90, 1.92),
        (4.72, 2.05),
        (4.38, 1.98),
        (4.28, 1.76),
        (3.55, 1.06),
        (3.40, 0.96),
        (0.0, 0.96),
    ]
    bm_bowl = bmesh.new()
    segs = 64
    rings = []
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm_bowl.verts.new((r * ca, r * sa, z)) for (r, z) in bowl_prof])
    for k in range(segs):
        nk = (k + 1) % segs
        for p in range(len(bowl_prof) - 1):
            bm_bowl.faces.new((rings[k][p], rings[nk][p], rings[nk][p + 1], rings[k][p + 1]))
    build_mesh_obj("DRUM_BOWL_WOOD", bm_bowl, mats["wood_mid"], parent=drum_base, smooth=True, bevel_w=0.0)

    # Vành trên mặt trống đồng (có UV phẳng để dán hoa văn chim Lạc + răng cưa)
    bm_rim = bmesh.new()
    r_in, r_out, z_rim = 4.38, 4.92, 2.06
    uv_rim = bm_rim.loops.layers.uv.new("UVMap")
    ring_in = [bm_rim.verts.new((r_in * math.cos(2 * math.pi * k / segs), r_in * math.sin(2 * math.pi * k / segs), z_rim)) for k in range(segs)]
    ring_out = [bm_rim.verts.new((r_out * math.cos(2 * math.pi * k / segs), r_out * math.sin(2 * math.pi * k / segs), z_rim)) for k in range(segs)]
    for k in range(segs):
        nk = (k + 1) % segs
        f = bm_rim.faces.new((ring_in[k], ring_out[k], ring_out[nk], ring_in[nk]))
        for loop in f.loops:
            vx, vy, _ = loop.vert.co
            loop[uv_rim].uv = (0.5 + 0.5 * (vx / r_out), 0.5 + 0.5 * (vy / r_out))
    build_mesh_obj("DRUM_RIM_TOP", bm_rim, mats["bronze"], parent=drum_base, smooth=True, bevel_w=0.0)

    # Gờ chỉ đồng đường chạy bi
    create_torus_ring("DRUM_BRASS_RACEWAY", major_r=4.34, minor_r=0.06, major_seg=64, minor_seg=6, z=1.80, mat=mats["brass"], parent=drum_base)

    # 8 chướng ngại hất bi hình thoi/xuồng bằng đồng (bốn dọc hướng tâm, bốn ngang tiếp tuyến xen kẽ) trên thành dốc 43.8°
    bm_def = bmesh.new()
    slope_len = math.hypot(0.73, 0.70)
    cos_s, sin_s = 0.73 / slope_len, 0.70 / slope_len
    r_mid, z_mid = 3.915, 1.41
    for k in range(8):
        az = k * math.pi * 0.25
        sa, ca = math.sin(az), math.cos(az)
        bx, by, bz = r_mid * sa, r_mid * ca, z_mid

        def to_world_def(us, ut, un):
            # us: hướng dọc thành dốc (lên/ra), ut: tiếp tuyến, un: pháp tuyến nhô khỏi mặt gỗ
            wx = bx + us * (cos_s * sa) + ut * ca + un * (-sin_s * sa)
            wy = by + us * (cos_s * ca) - ut * sa + un * (-sin_s * ca)
            wz = bz + us * sin_s + un * cos_s
            return (wx, wy, wz)

        if k % 2 == 0:
            # Thanh ngang kiểu xuồng roulette
            hs, ht, ch = 0.10, 0.30, 0.105
            base_pts = [(-hs, -ht * 0.65), (hs, -ht * 0.65), (0.0, -ht), (hs, ht * 0.65), (-hs, ht * 0.65), (0.0, ht)]
            b_verts = [bm_def.verts.new(to_world_def(u, v, -0.04)) for (u, v) in (
                (-hs, -ht * 0.65), (0.0, -ht), (hs, -ht * 0.65), (hs, ht * 0.65), (0.0, ht), (-hs, ht * 0.65)
            )]
            t_s = bm_def.verts.new(to_world_def(0.0, -ht * 0.45, ch))
            t_n = bm_def.verts.new(to_world_def(0.0, ht * 0.45, ch))
            bm_def.faces.new((b_verts[0], b_verts[1], t_s))
            bm_def.faces.new((b_verts[1], b_verts[2], t_s))
            bm_def.faces.new((b_verts[2], b_verts[3], t_n, t_s))
            bm_def.faces.new((b_verts[3], b_verts[4], t_n))
            bm_def.faces.new((b_verts[4], b_verts[5], t_n))
            bm_def.faces.new((b_verts[5], b_verts[0], t_s, t_n))
            bm_def.faces.new(list(reversed(b_verts)))
        else:
            # Thanh thoi dọc theo chiều dốc
            hs, ht, ch = 0.27, 0.10, 0.105
            b_verts = [bm_def.verts.new(to_world_def(u, v, -0.04)) for (u, v) in (
                (-hs, 0.0), (-hs * 0.65, -ht), (hs * 0.65, -ht), (hs, 0.0), (hs * 0.65, ht), (-hs * 0.65, ht)
            )]
            t_lo = bm_def.verts.new(to_world_def(-hs * 0.42, 0.0, ch))
            t_hi = bm_def.verts.new(to_world_def(hs * 0.42, 0.0, ch))
            bm_def.faces.new((b_verts[0], b_verts[1], t_lo))
            bm_def.faces.new((b_verts[1], b_verts[2], t_hi, t_lo))
            bm_def.faces.new((b_verts[2], b_verts[3], t_hi))
            bm_def.faces.new((b_verts[3], b_verts[4], t_hi))
            bm_def.faces.new((b_verts[4], b_verts[5], t_lo, t_hi))
            bm_def.faces.new((b_verts[5], b_verts[0], t_lo))
            bm_def.faces.new(list(reversed(b_verts)))
    build_mesh_obj("DRUM_DEFLECTORS", bm_def, mats["brass"], parent=drum_base, smooth=False, bevel_w=0.0)

    # Mũi tên chỉ số phía Nam / 6 giờ (-Y trong Blender = +Z trong Three.js — sát mép trước camera, không bị trục giữa che)
    bm_ptr = bmesh.new()
    v1 = bm_ptr.verts.new((0.0, -4.20, 2.26))
    v2 = bm_ptr.verts.new((-0.34, -4.88, 2.26))
    v3 = bm_ptr.verts.new((0.34, -4.88, 2.26))
    v4 = bm_ptr.verts.new((0.0, -4.20, 2.08))
    v5 = bm_ptr.verts.new((-0.34, -4.88, 2.08))
    v6 = bm_ptr.verts.new((0.34, -4.88, 2.08))
    bm_ptr.faces.new((v1, v3, v2))
    bm_ptr.faces.new((v6, v4, v5))
    bm_ptr.faces.new((v1, v4, v5, v2))
    bm_ptr.faces.new((v2, v5, v6, v3))
    bm_ptr.faces.new((v3, v6, v4, v1))
    bmesh.ops.recalc_face_normals(bm_ptr, faces=bm_ptr.faces)
    build_mesh_obj("DRUM_SOUTH_POINTER", bm_ptr, mats["ruby"], parent=drum_base, smooth=False, bevel_w=0.0)

    # =========================================================================
    # 2. DRUM_ROTOR — MÂM 14 Ô SỐ NGHIÊNG + 14 VÁCH NGĂN + CHÓP & 4 TAY GẠT BI
    # =========================================================================
    drum_rotor = create_empty("DRUM_ROTOR", (0.0, 0.0, 0.0), parent=root)

    bm_dial = bmesh.new()
    uv_dial = bm_dial.loops.layers.uv.new("UVMap")
    d_segs = 56
    r_d_in, r_d_out = 2.22, 3.55
    # Vành nghiêng lên về phía tâm: ngoài z=0.98, trong z=1.18
    di_in = [bm_dial.verts.new((r_d_in * math.cos(2 * math.pi * k / d_segs), r_d_in * math.sin(2 * math.pi * k / d_segs), 1.18)) for k in range(d_segs)]
    di_out = [bm_dial.verts.new((r_d_out * math.cos(2 * math.pi * k / d_segs), r_d_out * math.sin(2 * math.pi * k / d_segs), 0.98)) for k in range(d_segs)]
    for k in range(d_segs):
        nk = (k + 1) % d_segs
        f = bm_dial.faces.new((di_in[k], di_out[k], di_out[nk], di_in[nk]))
        for loop in f.loops:
            vx, vy, _ = loop.vert.co
            loop[uv_dial].uv = (0.5 + 0.5 * (vx / r_d_out), 0.5 + 0.5 * (vy / r_d_out))
    build_mesh_obj("DRUM_DIAL_PLATE", bm_dial, mats["wood_light"], parent=drum_rotor, smooth=True, bevel_w=0.0)

    # 14 vách ngăn hốc bi bằng đồng (khe giữa các số tại (i + 0.5) * 2π / 14 tính từ Bắc +Y)
    bm_div = bmesh.new()
    for i in range(14):
        az = (i + 0.5) * (2.0 * math.pi / 14.0)
        mid_r = 2.88
        cx = mid_r * math.sin(az)
        cy = mid_r * math.cos(az)
        # Xoay hộp dọc bán kính: tăng nhẹ chiều cao vách lên 0.28 để bi nảy rành mạch hơn
        add_local_box(bm_div, cx, cy, 1.22, 0.068, 1.28, 0.28, rot_z=-az)
    # 4 tay gạt đồng trên chóp nón trung tâm
    for i in range(4):
        a = i * math.pi * 0.5 + math.pi * 0.25
        add_local_box(bm_div, math.cos(a) * 1.25, math.sin(a) * 1.25, 1.62, 1.65, 0.14, 0.12, rot_z=a)
    build_mesh_obj("DRUM_DIVIDERS", bm_div, mats["brass"], parent=drum_rotor, smooth=True, bevel_w=0.0)

    # Vành đồng chặn bi mảnh phía trong giúp giữ bi gọn trong hốc ở mép r = 2.22
    create_torus_ring("DRUM_INNER_CATCH_RING", major_r=2.22, minor_r=0.045, major_seg=56, minor_seg=6, z=1.22, mat=mats["brass"], parent=drum_rotor)

    # Chóp nón đồng trung tâm trên rotor
    cone_prof = [(2.26, 1.15), (1.75, 1.42), (1.05, 1.72), (0.36, 1.88), (0.0, 1.90)]
    bm_cone = bmesh.new()
    c_segs = 40
    c_rings = []
    for k in range(c_segs):
        a = 2.0 * math.pi * k / c_segs
        ca, sa = math.cos(a), math.sin(a)
        c_rings.append([bm_cone.verts.new((r * ca, r * sa, z)) for (r, z) in cone_prof])
    for k in range(c_segs):
        nk = (k + 1) % c_segs
        for p in range(len(cone_prof) - 1):
            bm_cone.faces.new((c_rings[k][p], c_rings[nk][p], c_rings[nk][p + 1], c_rings[k][p + 1]))
    build_mesh_obj("DRUM_CENTER_CONE", bm_cone, mats["bronze"], parent=drum_rotor, smooth=True, bevel_w=0.0)

    # =========================================================================
    # 3. DRUM_KNOB — TRỤ XOAY + TRỐNG ĐỒNG NGỌC LŨ MINI + 4 TƯỢNG CÓC + TAY VẶN ĐỎ
    # =========================================================================
    drum_knob = create_empty("DRUM_KNOB", (0.0, 0.0, 0.0), parent=root)

    create_cylinder("DRUM_SHAFT", radius1=0.22, radius2=0.16, depth=1.05, vertices=20, location=(0.0, 0.0, 2.35), mat=mats["brass"], parent=drum_knob, bevel=0.0)

    # Thân trống đồng thắt eo
    mini_prof = [
        (0.0, 2.82), (0.76, 2.82), (0.76, 2.88), (0.60, 3.00),
        (0.48, 3.16), (0.48, 3.30), (0.58, 3.44), (0.66, 3.55), (0.66, 3.60), (0.0, 3.60),
    ]
    bm_mini = bmesh.new()
    m_segs = 36
    m_rings = []
    for k in range(m_segs):
        a = 2.0 * math.pi * k / m_segs
        ca, sa = math.cos(a), math.sin(a)
        m_rings.append([bm_mini.verts.new((r * ca, r * sa, z)) for (r, z) in mini_prof])
    for k in range(m_segs):
        nk = (k + 1) % m_segs
        for p in range(len(mini_prof) - 1):
            bm_mini.faces.new((m_rings[k][p], m_rings[nk][p], m_rings[nk][p + 1], m_rings[k][p + 1]))
    build_mesh_obj("DRUM_MINI_BODY", bm_mini, mats["bronze"], parent=drum_knob, smooth=True, bevel_w=0.0)

    # Mặt trống đồng trên đỉnh có UV [0..1] để dán hoa văn mặt trời 14 cánh
    bm_sun = bmesh.new()
    uv_sun = bm_sun.loops.layers.uv.new("UVMap")
    s_segs = 36
    r_sun = 0.65
    center_v = bm_sun.verts.new((0.0, 0.0, 3.61))
    rim_v = [bm_sun.verts.new((r_sun * math.cos(2 * math.pi * k / s_segs), r_sun * math.sin(2 * math.pi * k / s_segs), 3.61)) for k in range(s_segs)]
    for k in range(s_segs):
        nk = (k + 1) % s_segs
        f = bm_sun.faces.new((center_v, rim_v[k], rim_v[nk]))
        for loop in f.loops:
            vx, vy, _ = loop.vert.co
            loop[uv_sun].uv = (0.5 + 0.5 * (vx / r_sun), 0.5 + 0.5 * (vy / r_sun))
    build_mesh_obj("DRUM_SUN_FACE", bm_sun, mats["bronze"], parent=drum_knob, smooth=True, bevel_w=0.0)

    # 4 tượng cóc Đông Sơn trên vành mặt trống + 4 tay vặn chữ thập
    bm_frogs = bmesh.new()
    bm_knobs_red = bmesh.new()
    for i in range(4):
        a = i * math.pi * 0.5 + math.pi * 0.25
        fx = math.cos(a) * 0.52
        fy = math.sin(a) * 0.52
        # Thân cóc + đầu cóc khối gọn đẹp
        add_local_box(bm_frogs, fx, fy, 3.66, 0.14, 0.18, 0.09, rot_z=a + math.pi * 0.5)
        add_local_box(bm_frogs, fx + math.cos(a + math.pi * 0.5) * 0.08, fy + math.sin(a + math.pi * 0.5) * 0.08, 3.69, 0.09, 0.09, 0.07, rot_z=a + math.pi * 0.5)

        # Tay cầm vặn ở lưng chừng trục + đầu bi đỏ
        ha = i * math.pi * 0.5
        add_local_box(bm_frogs, math.cos(ha) * 0.44, math.sin(ha) * 0.44, 3.38, 0.88, 0.09, 0.09, rot_z=ha)
        bmesh.ops.create_icosphere(bm_knobs_red, subdivisions=2, radius=0.11, matrix=Matrix.Translation((math.cos(ha) * 0.88, math.sin(ha) * 0.88, 3.38)))
    build_mesh_obj("DRUM_FROGS_AND_CROSS", bm_frogs, mats["bronze_dark"], parent=drum_knob, smooth=True, bevel_w=0.008)
    build_mesh_obj("DRUM_RUBY_TIPS", bm_knobs_red, mats["ruby"], parent=drum_knob, smooth=True, bevel_w=0.0)

    # =========================================================================
    # 4. DRUM_MARBLE — BI THÉP BÓNG (ORIGIN TẠI TÂM 0,0,0 ĐỂ SCRIPT DI CHUYỂN TỰ DO)
    # =========================================================================
    bm_ball = bmesh.new()
    bmesh.ops.create_icosphere(bm_ball, subdivisions=2, radius=0.20)
    build_mesh_obj("DRUM_MARBLE", bm_ball, mats["steel"], parent=root, smooth=True, bevel_w=0.0)

    export_glb(os.path.join(OUT_DIR, "bronze_drum_wheel.glb"))


def main():
    import sys

    only_target = None
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        if "--only" in args:
            idx = args.index("--only")
            if idx + 1 < len(args):
                only_target = args[idx + 1].strip().lower()

    with open(PRESET_JSON, "r", encoding="utf-8") as f:
        preset = json.load(f)
    with open(GRAPH_JSON, "r", encoding="utf-8") as f:
        graph_data = json.load(f)
    with open(MAP_JSON, "r", encoding="utf-8") as f:
        map_data = json.load(f)

    if only_target:
        targets = {t.strip() for t in only_target.split(",") if t.strip()}
        if "board" in targets:
            build_board_rokr_48(graph_data, map_data, preset)
        if "vietnam" in targets:
            build_vietnam_provinces_34(map_data, preset)
        if "drum" in targets:
            build_bronze_drum_wheel(preset)
        print(f"[build_rokr_board_48] Đã xuất riêng {sorted(targets)} theo cấu hình -40° mới!")
        return

    # 1. Bàn cờ ROKR 48 ô + Lòng biển + Đất liền Đông Dương + Thẻ + Đảo
    build_board_rokr_48(graph_data, map_data, preset)

    # 2. Sa bàn 34 tỉnh lơ lửng độc lập
    build_vietnam_provinces_34(map_data, preset)

    # 3. Trống đồng bàn quay bi 14 ô
    build_bronze_drum_wheel(preset)

    print("[build_rokr_board_48] Đã xuất thành công 3 tệp GLB mới trong public/models/!")


if __name__ == "__main__":
    main()
