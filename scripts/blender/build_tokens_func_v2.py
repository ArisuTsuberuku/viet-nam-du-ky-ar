"""Quân cờ và mẫu ô chức năng bản 2 (23/12/2026).

- public/models/tokens.glb: 4 quân cờ TOKEN_0..3 (cô gái áo dài nón lá, thuyền buồm, trống đồng, đèn lồng Hội An).
- public/models/houses_kit.glb: thay ruột FUNC_AIRPORT, FUNC_CHANCE, FUNC_CHEST, sao trên FUNC_EXTREME, bịt đầu hồi HOUSE_STAGE_1/2; giữ nguyên phần còn lại.
Vật liệu tên MAT_FIX_* giữ màu riêng, vật liệu khác của quân cờ được scene3d.js nhuộm theo màu người chơi.
Chạy: blender --python-exit-code 1 -b -P scripts/blender/build_tokens_func_v2.py
"""
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "public" / "models"
FONT = REPO / "art" / "fonts" / "BeVietnamPro-Bold.ttf"
TAU = math.tau


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, rgb, rough=0.55, metal=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    return m


def empty(name, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def mesh(name, verts, faces, material, parent, smooth=True, angle=40, xf=None):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        if len(set(f)) > 2:
            bm.faces.new([vs[i] for i in dict.fromkeys(f)])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if xf is not None:
        bmesh.ops.transform(bm, matrix=xf, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(angle))
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def lathe(name, prof, n, material, parent, sx=1.0, sy=1.0, xf=None, angle=40, wave=None, cap=True):
    """Khối tròn xoay quanh Z: prof = [(bán kính, z)] từ dưới lên."""
    v, f = [], []
    for r, z in prof:
        for k in range(n):
            a = k * TAU / n
            q = r * (wave(a, z) if wave else 1)
            v.append((q * math.cos(a) * sx, q * math.sin(a) * sy, z))
    for j in range(len(prof) - 1):
        for k in range(n):
            f.append((j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k))
    if cap:
        f += [tuple(range(n))[::-1], tuple(range((len(prof) - 1) * n, len(prof) * n))]
    return mesh(name, v, f, material, parent, angle=angle, xf=xf)


def ball(name, c, r, material, parent, n=14, m=9):
    p = [(math.sin(math.pi * j / m), -math.cos(math.pi * j / m)) for j in range(m + 1)]
    return lathe(name, p, n, material, parent, xf=Matrix.Translation(c) @ Matrix.Diagonal((*r, 1)), angle=80)


def tube(name, pts, radii, n, material, parent):
    """Ống thuôn theo đường gấp khúc."""
    v, f = [], []
    pts = [Vector(p) for p in pts]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
        b = t.cross(a)
        v += [tuple(p + (a * math.cos(k * TAU / n) + b * math.sin(k * TAU / n)) * radii[i]) for k in range(n)]
    for j in range(len(pts) - 1):
        f += [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for k in range(n)]
    f += [tuple(range(n)), tuple(range((len(pts) - 1) * n, len(pts) * n))]
    return mesh(name, v, f, material, parent, angle=70)


def prism(name, outline, y0, y1, material, parent, xf=None):
    """Đa giác (x, z) đẩy dày theo Y."""
    n = len(outline)
    v = [(x, y0, z) for x, z in outline] + [(x, y1, z) for x, z in outline]
    f = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    return mesh(name, v, f, material, parent, smooth=False, xf=xf)


def box(name, size, c, material, parent, xf=None):
    x, y, z = size
    t = Matrix.Translation(c)
    return prism(name, [(-x / 2, -z / 2), (x / 2, -z / 2), (x / 2, z / 2), (-x / 2, z / 2)], -y / 2, y / 2, material, parent, xf=t @ xf if xf else t)


def star(r, k=0.40, n=5, cx=0.0, cz=0.0):
    return [(cx + (r if i % 2 == 0 else r * k) * math.sin(i * math.pi / n), cz + (r if i % 2 == 0 else r * k) * math.cos(i * math.pi / n)) for i in range(2 * n)]


def budget(root, limit, keep=()):
    """Giảm lưới từng mảnh cho cả quân không quá `limit` tam giác (audit: tokens 4.000, houses_kit 6.000); mảnh dưới 24 tam giác và mảnh tên bắt đầu bằng `keep` giữ nguyên."""
    cnt = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    objs = [o for o in root.children if o.type == "MESH"]
    big = [o for o in objs if cnt(o) > 24 and not o.name.startswith(tuple(keep) or ("\0",))]
    total, small = sum(map(cnt, objs)), sum(cnt(o) for o in objs if o not in big)
    if total <= limit:
        return
    k = (limit - small) / (total - small)
    for o in big:
        me = o.data
        tri = bmesh.new(); tri.from_mesh(me); bmesh.ops.triangulate(tri, faces=tri.faces); tri.to_mesh(me); tri.free()
        md = o.modifiers.new("Giam", "DECIMATE")
        md.ratio = max(k, 16 / cnt(o))
        new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear()
        o.data = new
        new.shade_smooth()
        new.set_sharp_from_angle(angle=math.radians(55))


def bake_parts(root):
    """Gộp các mảnh cùng vật liệu của một quân để ít lượt vẽ."""
    groups = {}
    for o in [c for c in root.children if c.type == "MESH"]:
        groups.setdefault(o.data.materials[0].name, []).append(o)
    for name, objs in groups.items():
        if len(objs) < 2:
            continue
        with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
            bpy.ops.object.join()


def base(i, root):
    """Đế tròn màu người chơi, viền vàng."""
    p, g = mat(f"MAT_TOKEN_{i}", (0.8, 0.8, 0.8), 0.25, 0.35), mat("MAT_FIX_GOLD", (0.83, 0.58, 0.18), 0.35, 0.6)
    lathe(f"T{i}_De", [(0.264, 0), (0.270, 0.045), (0.250, 0.062)], 20, p, root, cap=False)
    lathe(f"T{i}_Vien", [(0.248, 0.060), (0.240, 0.077)], 20, g, root)
    return p, g


def tokens():
    clear()
    R = empty("ROOT_TOKENS")
    skin, hair = mat("MAT_FIX_DA", (0.86, 0.60, 0.44), 0.7), mat("MAT_FIX_TOC", (0.035, 0.028, 0.03), 0.6)
    white, straw = mat("MAT_FIX_TRANG", (0.90, 0.89, 0.85), 0.7), mat("MAT_FIX_LA", (0.87, 0.74, 0.46), 0.8)
    wood = mat("MAT_FIX_GO", (0.26, 0.13, 0.06), 0.65)
    # 0. Cô gái áo dài, nón lá
    t = empty("TOKEN_0", R)
    p, g = base(0, t)
    pink, green, red = mat("MAT_FIX_HONG", (0.93, 0.50, 0.60), 0.7), mat("MAT_FIX_XANH", (0.10, 0.36, 0.14), 0.8), mat("MAT_FIX_DO", (0.75, 0.10, 0.08), 0.6)
    for s in (-1, 1):                                      # quần lụa trắng ống rộng
        tube(f"Quan_{s}", [(s * 0.034, 0, 0.076), (s * 0.030, 0, 0.36)], (0.050, 0.036), 8, white, t)
    # thân áo ôm, chít eo, cổ đứng
    lathe("AoDai", [(0.069, 0.345), (0.058, 0.392), (0.071, 0.462), (0.066, 0.508), (0.030, 0.545), (0.027, 0.576)], 12, p, t, sy=0.78, angle=70)

    def panel(name, side):
        """Một tà áo cong, xẻ từ eo, gấu bay nhẹ; side = -1 trước, 1 sau."""
        rows, cols, v, f = 4, 4, [], []
        for lay in (0, 0.007):
            for i in range(rows):
                q = i / (rows - 1)
                w, z = 0.064 + 0.044 * q, 0.366 - 0.266 * q
                y0 = 0.046 + 0.028 * q + 0.022 * q * q * (1 if side < 0 else 1.5)
                for j in range(cols):
                    u = 2 * j / (cols - 1) - 1
                    v.append((u * w + 0.010 * q * q, side * (y0 + lay - 0.026 * u * u), z - 0.010 * q * u * side))
        n = rows * cols
        for i in range(rows - 1):
            for j in range(cols - 1):
                k = i * cols + j
                f += [(k, k + 1, k + cols + 1, k + cols), (n + k, n + k + 1, n + k + cols + 1, n + k + cols)]
        rim = [j for j in range(cols)] + [i * cols + cols - 1 for i in range(1, rows)] + [(rows - 1) * cols + j for j in range(cols - 2, -1, -1)] + [i * cols for i in range(rows - 2, 0, -1)]
        f += [(rim[i], rim[(i + 1) % len(rim)], n + rim[(i + 1) % len(rim)], n + rim[i]) for i in range(len(rim))]
        mesh(name, v, f, p, t, angle=60)
    panel("TaTruoc", -1); panel("TaSau", 1)
    for k, (x, z, y, q) in enumerate(((0.006, 0.165, -0.092, 0.0), (-0.014, 0.160, -0.091, 0.7), (0.026, 0.160, -0.091, -0.7))):   # hoa thêu
        prism(f"Theu_{k}", [(0, -0.020), (0.009, 0.0), (0, 0.024), (-0.009, 0.0)], -0.006, 0.004, white, t, xf=Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(-10), 4, "X") @ Matrix.Rotation(-q, 4, "Y"))
    # tay phải ôm sen, tay trái vịn vành nón
    tube("Tay_-1", [(-0.050, 0, 0.514), (-0.100, -0.010, 0.420), (-0.030, -0.092, 0.418)], (0.027, 0.026, 0.026), 7, p, t)
    tube("Tay_1", [(0.050, 0, 0.514), (0.112, -0.002, 0.496), (0.138, -0.010, 0.524), (0.138, -0.030, 0.640)], (0.027, 0.025, 0.024, 0.025), 7, p, t)
    ball("BanTay_-1", (-0.016, -0.106, 0.420), (0.020, 0.018, 0.020), skin, t, 6, 4)
    ball("BanTay_1", (0.137, -0.036, 0.655), (0.016, 0.015, 0.024), skin, t, 6, 4)
    for k, (x, z, q) in enumerate(((-0.052, 0.520, 1.0), (0.010, 0.500, 0.8))):
        tube(f"CuongSen_{k}", [(-0.010 - x * 0.3, -0.112, 0.345), (x, -0.112, z)], (0.0055, 0.0055), 3, green, t)
        lathe(f"HoaSen_{k}", [(0.006, 0), (0.023, 0.016), (0.019, 0.034), (0.003, 0.050)], 6, pink, t, angle=20, xf=Matrix.Translation((x, -0.112, z - 0.004)) @ Matrix.Scale(q, 4))
    # đầu nghiêng nhẹ, tóc rẽ ngôi, tóc dài sau lưng
    H = Matrix.Translation((0, 0, 0.575)) @ Matrix.Rotation(math.radians(5), 4, "Y") @ Matrix.Translation((0, 0, -0.575))
    first = set(bpy.data.objects)
    ball("Dau", (0, -0.004, 0.642), (0.061, 0.062, 0.071), skin, t, 12, 7)
    ball("Toc", (0, 0.016, 0.656), (0.069, 0.064, 0.070), hair, t, 10, 5)
    for s in (-1, 1):
        tube(f"MaiToc_{s}", [(s * 0.010, -0.050, 0.700), (s * 0.050, -0.040, 0.668), (s * 0.063, -0.014, 0.590)], (0.016, 0.018, 0.007), 5, hair, t)
        ball(f"Mat_{s}", (s * 0.024, -0.0625, 0.638), (0.0085, 0.005, 0.0125), hair, t, 6, 4)
        box(f"May_{s}", (0.019, 0.005, 0.0035), (s * 0.025, -0.061, 0.661), hair, t, Matrix.Rotation(s * 0.18, 4, "Y"))
        tube(f"Quai_{s}", [(s * 0.064, -0.018, 0.690), (s * 0.040, -0.034, 0.590), (0, -0.040, 0.571)], (0.004, 0.004, 0.004), 3, pink, t)
    prism("Moi", [(-0.013, 0.004), (0, -0.007), (0.013, 0.004), (0, 0.0)], -0.0645, -0.050, red, t, xf=Matrix.Translation((0, 0, 0.608)))
    # nón lá sống cong nhẹ, ngả ra sau để lộ mặt
    lathe("Non", [(0.166, 0.0), (0.168, 0.005), (0.112, 0.050), (0.054, 0.093), (0.002, 0.128)], 16, straw, t, angle=30, xf=Matrix.Translation((0, 0.012, 0.684)) @ Matrix.Rotation(math.radians(-9), 4, "X"))
    lathe("VienNon", [(0.1135, 0.0475), (0.1095, 0.0535)], 16, wood, t, cap=False, xf=Matrix.Translation((0, 0.012, 0.6845)) @ Matrix.Rotation(math.radians(-9), 4, "X"))
    for o in set(bpy.data.objects) - first:
        o.data.transform(H)
    tube("TocDai", [(0, 0.050, 0.680), (0, 0.066, 0.56), (0.004, 0.070, 0.44), (0.012, 0.074, 0.36)], (0.052, 0.046, 0.036, 0.008), 7, hair, t)
    # 1. Thuyền buồm
    t = empty("TOKEN_1", R)
    p, g = base(1, t)
    lathe("Song", [(0.215, 0.076), (0.205, 0.092), (0.17, 0.100), (0.001, 0.102)], 24, mat("MAT_FIX_NUOC", (0.10, 0.42, 0.55), 0.25), t, wave=lambda a, z: 1 + 0.05 * math.cos(9 * a))
    st = [(-0.265, 0.030, 0.150, 0.235), (-0.18, 0.082, 0.105, 0.190), (-0.05, 0.100, 0.090, 0.172), (0.08, 0.090, 0.092, 0.178), (0.19, 0.050, 0.115, 0.205), (0.280, 0.004, 0.165, 0.260)]
    v, f = [], []
    for x, w, k0, k1 in st:
        v += [(x, -w, k1), (x, -w * 0.72, (k0 + k1) / 2 - 0.012), (x, 0, k0), (x, w * 0.72, (k0 + k1) / 2 - 0.012), (x, w, k1), (x, w * 0.80, k1 - 0.018), (x, -w * 0.80, k1 - 0.018)]
    for j in range(5):
        f += [(j * 7 + k, j * 7 + (k + 1) % 7, (j + 1) * 7 + (k + 1) % 7, (j + 1) * 7 + k) for k in range(7)]
    f += [tuple(range(7)), tuple(range(35, 42))]
    mesh("Than", v, f, p, t, angle=35)
    for s in (-1, 1):
        tube(f"MepThuyen_{s}", [(x, s * w, k1 + 0.004) for x, w, k0, k1 in st], [0.009] * 6, 6, g, t)
        ball(f"MatThuyen_{s}", (0.205, s * 0.045, 0.190), (0.018, 0.007, 0.013), white, t, 8, 6)
        ball(f"ConNguoi_{s}", (0.207, s * 0.051, 0.190), (0.008, 0.005, 0.008), hair, t, 6, 5)
    lathe("Khoang", [(0.055, -0.055), (0.055, 0.055)], 14, straw, t, xf=Matrix.Translation((-0.14, 0, 0.190)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    for name, x, h, w, z0 in (("Lon", -0.015, 0.47, 0.250, 0.235), ("Mui", 0.165, 0.32, 0.160, 0.255)):
        tube(f"Cot{name}", [(x, 0, 0.12), (x, 0, z0 + h)], (0.010, 0.006), 6, wood, t)
        rows, v, f = 7, [], []
        for j in range(rows):
            q = j / (rows - 1)
            z = z0 + q * (h - 0.05)
            back, front = x - w * (0.74 - 0.34 * q ** 1.6), x + w * (0.30 - 0.20 * q)
            for k in range(5):
                u = k / 4
                v.append((back + (front - back) * u, -0.012 - 0.045 * math.sin(math.pi * u) * (1 - 0.4 * q), z + 0.05 * (1 - u) * q))
        for j in range(rows - 1):
            for k in range(4):
                a = j * 5 + k
                f.append((a, a + 1, a + 6, a + 5))
        o = mesh(f"Buom{name}", v, f, straw, t, angle=70)
        o.modifiers.new("Day", "SOLIDIFY").thickness = 0.006
        for j in range(rows):
            tube(f"Nep{name}_{j}", [Vector(v[j * 5 + k]) + Vector((0, -0.005, 0)) for k in range(0, 5, 2)], [0.0050] * 3, 3, wood, t)
        prism(f"Co{name}", [(x, z0 + h - 0.045), (x + 0.085, z0 + h - 0.022), (x, z0 + h)], -0.003, 0.003, p, t)
    # 2. Trống đồng Đông Sơn: tang phình, thân thắt, chân choãi, mặt có sao 14 cánh và 4 tượng cóc
    t = empty("TOKEN_2", R)
    p, g = base(2, t)
    lathe("Trong", [(0.222, 0.076), (0.205, 0.135), (0.166, 0.215), (0.164, 0.315), (0.215, 0.365), (0.238, 0.410), (0.222, 0.475)], 18, p, t, angle=50, cap=False)
    for k, (r, z) in enumerate(((0.223, 0.090), (0.163, 0.280), (0.238, 0.410))):
        lathe(f"Dai_{k}", [(r + 0.004, z - 0.009), (r + 0.004, z + 0.009)], 18, g, t, angle=20, cap=False)
    lathe("MatTrong", [(0.246, 0.470), (0.254, 0.478), (0.250, 0.490)], 20, g, t)
    lathe("MatMau", [(0.200, 0.488), (0.200, 0.4935)], 20, p, t)
    lathe("Vanh", [(0.128, 0.492), (0.128, 0.4975), (0.112, 0.4975)], 20, mat("MAT_FIX_GOLD", (0, 0, 0)), t)
    up = Matrix.Translation((0, 0, 0.492)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    prism("Sao14", star(0.104, 0.40, 14), 0.0, 0.010, g, t, xf=up)
    for k in range(8):
        a = k * TAU / 8
        prism(f"Chim_{k}", [(-0.016, -0.006), (0.004, -0.010), (0.020, 0.002), (0.004, 0.012)], 0.0, 0.006, g, t, xf=Matrix.Translation((0.165 * math.cos(a), 0.165 * math.sin(a), 0.4925)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for k in range(4):
        a = (k + 0.5) * TAU / 4
        c, s = math.cos(a), math.sin(a)
        ball(f"Coc_{k}", (0.216 * c, 0.216 * s, 0.505), (0.027, 0.027, 0.019), g, t, 6, 4)
        ball(f"DauCoc_{k}", (0.216 * c - 0.020 * s, 0.216 * s + 0.020 * c, 0.519), (0.016, 0.016, 0.013), g, t, 5, 3)
    for s in (-1, 1):
        for d in (-0.024, 0.024):
            tube(f"Quai_{s}_{d}", [(s * 0.215, d, 0.375), (s * 0.248, d, 0.330), (s * 0.166, d, 0.262)], (0.011, 0.011, 0.011), 4, g, t)
    # 3. Đèn lồng Hội An treo trên giá gỗ
    t = empty("TOKEN_3", R)
    p, g = base(3, t)
    tube("CotGia", [(0.0, 0.165, 0.07), (0.0, 0.180, 0.48), (0.0, 0.165, 0.70), (0.0, 0.100, 0.775), (0.0, 0.0, 0.780), (0.0, -0.040, 0.755)], (0.024, 0.019, 0.017, 0.015, 0.012, 0.008), 8, wood, t)
    n = 12
    q = [(0.055 + 0.150 * math.sin(math.pi * j / 10) ** 0.80, 0.270 + 0.330 * j / 10) for j in range(11)]
    lathe("Long", q, n * 2, p, t, angle=75, wave=lambda a, z: 1 - 0.040 * abs(math.cos(a * n / 2)))
    for k in range(n):
        a = (k + 0.5) * TAU / n
        tube(f"Nan_{k}", [(r * 1.004 * math.cos(a), r * 1.004 * math.sin(a), z) for r, z in q[::2]], [0.0050] * 6, 3, g, t)
    for k, (z, s) in enumerate(((0.270, -1), (0.600, 1))):
        lathe(f"Nap_{k}", sorted([(0.075, z), (0.078, z + s * 0.012), (0.050, z + s * 0.030), (0.001, z + s * 0.030)], key=lambda e: e[1]), 18, g, t)
    tube("DayTreo", [(0, 0, 0.625), (0, 0, 0.780)], (0.006, 0.006), 5, g, t)
    ball("HatTua", (0, 0, 0.222), (0.022, 0.022, 0.022), g, t, 9, 6)
    lathe("Tua", [(0.036, 0.096), (0.030, 0.150), (0.014, 0.205)], 12, mat("MAT_FIX_DO", (0.75, 0.10, 0.08), 0.6), t, wave=lambda a, z: 1 + 0.12 * math.cos(6 * a))
    for o in list(bpy.data.objects):
        if o.modifiers:
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            o.modifiers.clear()
            o.data = me
    for i in range(4):
        budget(bpy.data.objects[f"TOKEN_{i}"], (9999, 600, 9999, 560)[i], (f"T{i}_", *(("Dai_", "Sao14", "Trong", "MatTrong", "MatMau", "Vanh", "Coc", "DauCoc") if i == 2 else ())))
        bake_parts(bpy.data.objects[f"TOKEN_{i}"])
    export("tokens.glb")


def drop(o):
    for c in list(o.children_recursive):
        bpy.data.objects.remove(c, do_unlink=True)


def bbox(o):
    P = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector(map(min, zip(*P))), Vector(map(max, zip(*P)))


def houses():
    clear()
    bpy.ops.import_scene.gltf(filepath=str(OUT / "houses_kit.glb"))
    bpy.context.view_layer.update()
    D = bpy.data.objects
    gold, dark = mat("MAT_KIT_GOLD", (0.83, 0.58, 0.18), 0.38, 0.55), mat("MAT_KIT_NAVY", (0.05, 0.10, 0.20), 0.5)
    white, red = mat("MAT_KIT_WHITE", (0.92, 0.92, 0.90), 0.45), mat("MAT_KIT_RED", (0.78, 0.06, 0.05), 0.55)
    yellow, wood = mat("MAT_KIT_YELLOW", (0.98, 0.78, 0.08), 0.6), mat("MAT_KIT_WOOD", (0.36, 0.17, 0.07), 0.65)
    # máy bay
    r = D["FUNC_AIRPORT"]; drop(r)
    lathe("FA_De", [(0.001, 0), (0.42, 0), (0.44, 0.02), (0.44, 0.06), (0.40, 0.09), (0.001, 0.09)], 32, dark, r)
    lathe("FA_VienDe", [(0.36, 0.088), (0.36, 0.100), (0.33, 0.100), (0.33, 0.088)], 32, gold, r)
    tube("FA_Tru", [(0, 0.02, 0.09), (0, 0.02, 0.40)], (0.030, 0.020), 10, gold, r)
    X = Matrix.Translation((0, 0, 0.46)) @ Matrix.Rotation(math.radians(6), 4, "X")
    lathe("FA_Than", [(0.004, -0.50), (0.040, -0.475), (0.066, -0.42), (0.076, -0.34), (0.076, 0.16), (0.060, 0.32), (0.030, 0.46), (0.008, 0.52)], 20, white, r, xf=X @ Matrix.Rotation(-math.pi / 2, 4, "X"), angle=60)
    flat = X @ Matrix.Rotation(-math.pi / 2, 4, "X")       # (x, z) → (x, y): mũi ở -Y
    for s in (-1, 1):
        prism(f"FA_Canh_{s}", [(s * 0.05, 0.14), (s * 0.05, -0.12), (s * 0.52, -0.27), (s * 0.52, -0.20)], 0.010, 0.030, white, r, xf=X @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(1, 4))
        prism(f"FA_CanhDuoi_{s}", [(s * 0.02, -0.36), (s * 0.02, -0.46), (s * 0.20, -0.52), (s * 0.20, -0.47)], -0.030, -0.018, white, r, xf=X @ Matrix.Rotation(math.pi / 2, 4, "X"))
        lathe(f"FA_DongCo_{s}", [(0.026, -0.12), (0.034, -0.10), (0.034, 0.0), (0.020, 0.05)], 12, dark, r, xf=X @ Matrix.Translation((s * 0.21, -0.02, -0.055)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
        prism(f"FA_Vach_{s}", [(-0.40, -0.006), (0.30, -0.006), (0.30, 0.010), (-0.40, 0.010)], s * 0.074, s * 0.0785, dark, r, xf=X @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    prism("FA_Duoi", [(0.30, 0.05), (0.50, 0.03), (0.56, 0.25), (0.47, 0.25)], -0.010, 0.010, red, r, xf=X @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    prism("FA_SaoDuoi", star(0.042, cx=0.475, cz=0.150), -0.013, 0.013, yellow, r, xf=X @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    # thẻ Cơ hội: thẻ bài đỏ viền vàng có dấu hỏi hai mặt
    r = D["FUNC_CHANCE"]; drop(r)
    lathe("FC_De", [(0.001, 0), (0.40, 0), (0.42, 0.02), (0.42, 0.05), (0.38, 0.08), (0.001, 0.08)], 32, dark, r)
    lathe("FC_Vien", [(0.33, 0.078), (0.33, 0.092), (0.001, 0.092)], 32, gold, r)
    c, w, h = 0.05, 0.25, 0.64
    rr = [(sx * (w - c) + c * math.cos(a), z + c * math.sin(a)) for sx, z, a0 in ((1, 0.09 + c, -90), (1, h + 0.09 - c, 0), (-1, h + 0.09 - c, 90), (-1, 0.09 + c, 180)) for a in [math.radians(a0 + 22.5 * k) for k in range(5)]]
    prism("FC_The", rr, -0.030, 0.030, gold, r)
    cz = 0.09 + h / 2
    prism("FC_Long", [(x * 0.86, cz + (z - cz) * 0.93) for x, z in rr], -0.036, 0.036, red, r)
    for s in (0, 1):
        cu = bpy.data.curves.new("q", "FONT")
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.resolution_u = "?", 0.52, 0.006, "CENTER", "CENTER", 3
        cu.font = bpy.data.fonts.load(str(FONT), check_existing=True)
        tmp = bpy.data.objects.new("q", cu); bpy.context.scene.collection.objects.link(tmp); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp)
        me.transform(Matrix.Rotation(math.pi * s, 4, "Z") @ Matrix.Translation((0, -0.040, cz)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        me.materials.clear(); me.materials.append(yellow)
        o = bpy.data.objects.new(f"FC_DauHoi_{s}", me); bpy.context.scene.collection.objects.link(o); o.parent = r
    # rương Khí vận: thân và nắp vòm rỗng ghép ván, nẹp đồng, xu vàng vun trong lòng rương; mặt trước hướng -Y
    r = D["FUNC_CHEST"]; drop(r)
    mid = mat("MAT_WOOD_MID", (0.50, 0.25, 0.10), 0.55)
    lathe("FK_De", [(0.440, 0.0), (0.440, 0.035), (0.425, 0.050)], 22, dark, r)
    lathe("FK_VienDe", [(0.405, 0.049), (0.400, 0.058)], 22, gold, r)
    X, Y, Z0, Z1 = 0.320, 0.205, 0.060, 0.330                # nửa rộng, nửa sâu, đáy, miệng thân

    def frame(tag, x, y, z0, z1, t, m):
        zc, h = (z0 + z1) / 2, z1 - z0
        for k in (-1, 1):
            box(f"{tag}_n{k}", (2 * x, t, h), (0, k * (y - t / 2), zc), m, r)
            box(f"{tag}_d{k}", (t, 2 * (y - t), h), (k * (x - t / 2), 0, zc), m, r)
    frame("FK_Lot", X - 0.008, Y - 0.008, Z0, Z1, 0.022, wood)
    for k in range(3):
        h = (Z1 - Z0) / 3
        frame(f"FK_Van{k}", X, Y, Z0 + k * h + 0.004, Z0 + (k + 1) * h - 0.004, 0.010, mid)
    frame("FK_VienDuoi", X + 0.014, Y + 0.014, Z0 - 0.002, Z0 + 0.036, 0.016, gold)
    frame("FK_VienTren", X + 0.014, Y + 0.014, Z1 - 0.030, Z1 + 0.006, 0.036, gold)
    for x in (-1, 1):
        for y in (-1, 1):
            box(f"FK_Goc{x}{y}", (0.050, 0.050, Z1 - Z0), (x * (X - 0.015), y * (Y - 0.015), (Z0 + Z1) / 2), gold, r)
        box(f"FK_Nep{x}", (0.042, 0.012, Z1 - Z0), (x * 0.165, -Y - 0.003, (Z0 + Z1) / 2), gold, r)
        for z in (0.135, 0.255):
            ball(f"FK_Dinh{x}{z}", (x * 0.165, -Y - 0.010, z), (0.012, 0.008, 0.012), yellow, r, 5, 3)
    # ổ khoá hình khiên
    prism("FK_Khoa", [(-0.050, 0.315), (-0.050, 0.225), (0.0, 0.185), (0.050, 0.225), (0.050, 0.315)], -Y - 0.030, -Y - 0.002, yellow, r)
    prism("FK_LoKhoa", [(-0.011, 0.222), (0.011, 0.222), (0.006, 0.252), (0.014, 0.264), (0.008, 0.280), (-0.008, 0.280), (-0.014, 0.264), (-0.006, 0.252)], -Y - 0.034, -Y - 0.028, dark, r)
    # nắp vòm: (x, z) của prism → (y, z), bản lề ở mép sau
    L = Matrix.Translation((0, Y, Z1 + 0.010)) @ Matrix.Rotation(math.radians(-68), 4, "X") @ Matrix.Translation((0, -Y, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z")
    RY, RZ, M = Y + 0.004, 0.165, 6
    pt = lambda t, d: (-(RY + d) * math.cos(t), (RZ + d) * math.sin(t))

    def shell(name, t0, t1, n, d0, d1, x0, x1, m):
        ts = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
        prism(name, [pt(t, d1) for t in ts] + [pt(t, d0) for t in ts[::-1]], x0, x1, m, r, xf=L)
    shell("FK_NapLot", 0, math.pi, M, -0.024, -0.008, -X, X, wood)
    for k in range(M):
        shell(f"FK_NapVan{k}", math.pi * k / M + 0.018, math.pi * (k + 1) / M - 0.018, 1, -0.008, 0.0, -X, X, mid)
    for x in (-1, 1):
        prism(f"FK_NapHoi{x}", [pt(math.pi * k / 8, -0.006) for k in range(9)], x * X - 0.012, x * X + 0.012, mid, r, xf=L)
        shell(f"FK_NapVien{x}", 0, math.pi, 8, -0.026, 0.012, x * X - 0.020, x * X + 0.020, gold)
        shell(f"FK_NapNep{x}", 0, math.pi, 6, -0.006, 0.010, x * 0.165 - 0.021, x * 0.165 + 0.021, gold)
        prism(f"FK_NapMep{x}", [(x * (RY - 0.012) - 0.020, -0.004), (x * (RY - 0.012) + 0.020, -0.004), (x * (RY - 0.012) + 0.020, 0.030), (x * (RY - 0.012) - 0.020, 0.030)], -X, X, gold, r, xf=L)
    # xu: mô xu vun cao, xu nằm nghiêng theo mặt mô
    c, R = Vector((0, 0, 0.275)), Vector((0.275, 0.168, 0.140))
    ball("FK_Mo", c, R, gold, r, 12, 5)
    for k in range(18):
        q, a = math.sqrt((k + 0.3) / 18) * 0.90, k * 2.39996
        d = Vector((q * math.cos(a), q * math.sin(a), math.sqrt(1 - q * q)))
        nrm = Vector((d.x / R.x, d.y / R.y, d.z / R.z)).normalized()
        nrm = (nrm + Vector((0.35 * math.sin(k * 1.9), 0.35 * math.cos(k * 2.7), 0.5))).normalized()
        lathe(f"FK_Xu_{k}", [(0.049, -0.008), (0.049, 0.008)], 8, yellow, r, angle=30, xf=Matrix.Translation(c + Vector((d.x * R.x, d.y * R.y, d.z * R.z + 0.006))) @ nrm.to_track_quat("Z", "Y").to_matrix().to_4x4())
    for k, (x, y, z, m) in enumerate(((0.105, -0.085, 0.425, red), (-0.120, -0.060, 0.425, dark))):
        lathe(f"FK_Ngoc_{k}", [(0.004, -0.034), (0.034, 0.004), (0.020, 0.022)], 6, m, r, angle=10, xf=Matrix.Translation((x, y, z)) @ Matrix.Rotation(0.4, 4, "X"))
    # sao năm cánh đúng hình trên cờ cực
    fl, st = D["FE_Flag"], D["FE_Star"]
    a, b = bbox(fl); r = D["FUNC_EXTREME"]; inv = r.matrix_world.inverted()
    bpy.data.objects.remove(st, do_unlink=True)
    c = (a + b) / 2
    prism("FE_Star", star((b.z - a.z) * 0.32), a.y - 0.006, b.y + 0.006, yellow, r, xf=inv @ Matrix.Translation((c.x, 0, c.z)))
    # bịt đầu hồi nhà cấp 1, cấp 2
    for tag in ("H1", "H2"):
        rt = D["HOUSE_STAGE_" + tag[1]]
        if f"{tag}_Gable" in D:
            bpy.data.objects.remove(D[f"{tag}_Gable"], do_unlink=True)
        w, z, top, y0, y1 = (0.585, 0.650, 1.070, -0.365, 0.485) if tag == "H1" else (0.525, 1.130, 1.560, -0.315, 0.475)
        h = top - z
        wall = next(m for m in bpy.data.materials if m.name.startswith("MAT_HOUSE_WALL"))
        prism(f"{tag}_Gable", [(-w, z), (w, z), (w * 0.5, z + h * 0.40), (0, z + h * 0.88), (-w * 0.5, z + h * 0.40)], y0, y1, wall, rt, xf=rt.matrix_world.inverted())
    for i in ("FUNC_AIRPORT", "FUNC_CHANCE", "FUNC_CHEST"):
        budget(D[i], 1000 if i != "FUNC_CHEST" else 2400)
        bake_parts(D[i])
    export("houses_kit.glb")


def export(name):
    bpy.ops.export_scene.gltf(filepath=str(OUT / name), export_format="GLB", export_apply=True, export_yup=True, export_animations=False)
    n = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)
    print(f"[tokens_func] {name}: {n} tris | {(OUT / name).stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    tokens()
    houses()
