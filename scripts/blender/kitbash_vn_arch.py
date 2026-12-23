"""
Thư viện Kiến trúc Việt Nam tinh xảo (bmesh + procedural PIL PBR textures) cho Blender 5.1.2:
- Mái đao cong 4 phía có sóng ngói âm dương nổi, bờ nóc & lưỡng long chầu nguyệt
- Tường vòm cuốn khoét sâu thật (vòm tròn & vòm nhọn Gothic/Đông Dương)
- Cầu thang đá/gạch nhiều bậc có tường vịn & cột trụ búp sen
- Lan can con tiện gỗ/đá chạy quanh sàn
- Cầu cong hình con tôm (Cầu Thê Húc, Chùa Cầu)
- Hồ sen (lá sen khuyết chữ V, hoa sen nhiều cánh, mặt nước phản chiếu) & cây tán hữu cơ
- Bộ sinh texture sắc nét bằng PIL (Mặt đồng hồ La Mã, Cờ Tổ quốc tỷ lệ 2:3, Mặt trống đồng, Kính curtain-wall, Gạch rêu cổ)
"""
from __future__ import annotations

import math
import os
import random
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parent.parent
TMP_TEX_DIR = REPO_ROOT / "art" / "tmp_tex"

try:
    import bpy
    import bmesh
    from mathutils import Vector
    if str(THIS_DIR) not in os.sys.path:
        os.sys.path.insert(0, str(THIS_DIR))
    from lib_diorama import apply_smooth_diorama, create_box, create_cylinder, create_empty, link_to_parent, make_pbr_mat
    HAS_BPY = True
except ImportError:
    bpy = None
    bmesh = None
    Vector = None
    HAS_BPY = False


# ---------------------------------------------------------------------------
# 1. Bộ sinh Texture PBR sắc nét bằng PIL (nhúng trực tiếp WebP vào .glb)
# ---------------------------------------------------------------------------

def _ensure_pil():
    try:
        from PIL import Image, ImageDraw
        return Image, ImageDraw
    except ImportError:
        # Blender Python không có PIL mặc định -> thêm site-packages của system python nếu cần,
        # hoặc gọi system python sinh sẵn vào art/tmp_tex trước khi chạy Blender.
        return None, None


def make_textured_pbr_mat(name: str, image_path: Path, roughness=0.45, metallic=0.0, emission_strength=0.0, pack=True):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    nodes.clear()

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    out = nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if image_path and Path(image_path).exists():
        img = bpy.data.images.load(str(Path(image_path).resolve()), check_existing=True)
        if pack:
            try:
                img.pack()
            except Exception:
                pass
        tex_node = nodes.new("ShaderNodeTexImage")
        tex_node.image = img
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
        if emission_strength > 0 and "Emission Color" in bsdf.inputs:
            nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def generate_pilot_textures_with_system_pil():
    """Sinh các texture 512x512 sắc nét bằng PIL vào art/tmp_tex/ (chạy từ system Python hoặc trong Blender nếu có PIL)."""
    Image, ImageDraw = _ensure_pil()
    if Image is None:
        return False
    from PIL import ImageFont

    TMP_TEX_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Cờ đỏ sao vàng chuẩn tỷ lệ 2:3 (512x340)
    w, h = 512, 340
    flag = Image.new("RGB", (w, h), (218, 37, 29))
    draw = ImageDraw.Draw(flag)
    cx, cy = w * 0.5, h * 0.5
    r_out = h * 0.30
    r_in = r_out * math.sin(math.radians(18)) / math.sin(math.radians(54))
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=(255, 255, 0))
    flag.save(TMP_TEX_DIR / "vn_flag_2x3.png")

    # 2. Phù điêu Trống Đồng Đông Sơn (512x512)
    drum = Image.new("RGB", (512, 512), (112, 78, 36))
    dd = ImageDraw.Draw(drum)
    dc = 256
    for rad, col, width in [(242, (196, 152, 62), 6), (210, (176, 130, 48), 4), (168, (205, 162, 68), 5), (112, (186, 140, 56), 4), (62, (218, 175, 76), 5)]:
        dd.ellipse([dc - rad, dc - rad, dc + rad, dc + rad], outline=col, width=width)
    for i in range(12):
        a = i * 2 * math.pi / 12
        a_l = a - 0.10
        a_r = a + 0.10
        dd.polygon([
            (dc + 60 * math.cos(a_l), dc + 60 * math.sin(a_l)),
            (dc + 60 * math.cos(a_r), dc + 60 * math.sin(a_r)),
            (dc + 110 * math.cos(a), dc + 110 * math.sin(a)),
        ], fill=(224, 184, 82))
    for i in range(24):
        a = i * 2 * math.pi / 24
        x0, y0 = dc + 185 * math.cos(a), dc + 185 * math.sin(a)
        dd.ellipse([x0 - 8, y0 - 4, x0 + 8, y0 + 4], fill=(215, 170, 70))
    dd.ellipse([dc - 32, dc - 32, dc + 32, dc + 32], fill=(230, 188, 86))
    drum.save(TMP_TEX_DIR / "bronze_drum_panel.png")

    # 3. Mặt đồng hồ La Mã xanh ngọc lam Chợ Bến Thành (512x512, ref_01)
    clk = Image.new("RGB", (512, 512), (247, 245, 238))
    cd = ImageDraw.Draw(clk)
    cd.ellipse([14, 14, 498, 498], outline=(24, 118, 178), width=26)
    cd.ellipse([48, 48, 464, 464], outline=(22, 108, 168), width=8)
    cd.ellipse([96, 96, 416, 416], outline=(38, 134, 192), width=4)
    for i in range(60):
        a = i * 2 * math.pi / 60 - math.pi / 2
        if i % 5 == 0:
            r0, r1, w_line = 126, 200, 12 if i % 15 == 0 else 8
        else:
            r0, r1, w_line = 186, 202, 3
        cd.line([(256 + r0 * math.cos(a), 256 + r0 * math.sin(a)), (256 + r1 * math.cos(a), 256 + r1 * math.sin(a))], fill=(20, 102, 162), width=w_line)
    # Kim giờ & kim phút xanh đậm kiểu Chợ Bến Thành (10:10)
    cd.line([(256, 256), (174, 198)], fill=(18, 92, 150), width=16)
    cd.line([(256, 256), (344, 154)], fill=(18, 92, 150), width=11)
    cd.ellipse([238, 238, 274, 274], fill=(22, 108, 168))
    clk.save(TMP_TEX_DIR / "clock_face.png")

    # 4. Mặt kính Curtain-Wall Landmark 81 (512x512)
    glass = Image.new("RGB", (512, 512), (48, 114, 158))
    gd = ImageDraw.Draw(glass)
    for y in range(512):
        t = y / 511.0
        r = int(38 + 42 * (1 - t))
        g = int(102 + 78 * (1 - t))
        b = int(148 + 75 * (1 - t))
        gd.line([(0, y), (512, y)], fill=(r, g, b))
    # Khung nhôm ngang từng tầng & dọc
    for y in range(0, 512, 16):
        col = (24, 58, 86) if y % 64 != 0 else (188, 214, 232)
        gd.line([(0, y), (512, y)], fill=col, width=2 if y % 64 != 0 else 3)
    for x in range(0, 512, 32):
        gd.line([(x, 0), (x, 512)], fill=(196, 222, 238), width=2)
    # Điểm nhấn cửa kính phản chiếu ngẫu nhiên nhẹ
    rng = random.Random(81)
    for gy in range(0, 512, 16):
        for gx in range(0, 512, 32):
            if rng.random() < 0.22:
                gd.rectangle([gx + 2, gy + 2, gx + 29, gy + 13], fill=(115, 192, 226))
    glass.save(TMP_TEX_DIR / "landmark81_glass.png")

    # 5. Ngói âm dương / Ngói mũi hài Việt Nam (512x512)
    roof = Image.new("RGB", (512, 512), (122, 42, 28))
    rd = ImageDraw.Draw(roof)
    rng2 = random.Random(42)
    rows, cols = 20, 16
    cw, rh = 512 / cols, 512 / rows
    for r_idx in range(rows):
        for c_idx in range(cols):
            x0 = int(c_idx * cw)
            y0 = int(r_idx * rh)
            x1 = int((c_idx + 1) * cw)
            y1 = int((r_idx + 1) * rh)
            delta = rng2.randint(-18, 18)
            base_c = (max(40, min(200, 134 + delta)), max(20, min(120, 48 + delta // 2)), max(15, min(90, 32 + delta // 3)))
            rd.rectangle([x0, y0, x1, y1], fill=base_c)
            rd.line([(x0, y1 - 2), (x1, y1 - 2)], fill=(58, 18, 12), width=2)
            rd.line([(x0, y0), (x0, y1)], fill=(75, 25, 16), width=2)
    roof.save(TMP_TEX_DIR / "vn_roof_tiles.png")

    # 6. Tường gạch vôi rêu cổ (Tháp Rùa / Hội An) (512x512)
    aged = Image.new("RGB", (512, 512), (186, 176, 158))
    ad = ImageDraw.Draw(aged)
    rng3 = random.Random(101)
    for _ in range(900):
        px = rng3.randint(0, 511)
        py = rng3.randint(0, 511)
        rad = rng3.randint(3, 18)
        if rng3.random() < 0.45:
            col = (rng3.randint(105, 145), rng3.randint(112, 145), rng3.randint(85, 115))  # rêu
        else:
            col = (rng3.randint(155, 205), rng3.randint(145, 192), rng3.randint(128, 172))  # vữa cổ
        ad.ellipse([px - rad, py - rad, px + rad, py + rad], fill=col)
    aged.save(TMP_TEX_DIR / "aged_stone_moss.png")

    # 7. Biển chữ "CHỢ BẾN THÀNH" xanh lục trên nền vôi kem vàng (512x128) & Phù điêu Biên Hòa (256x256)
    font_bold = REPO_ROOT / "art" / "fonts" / "BeVietnamPro-Bold.ttf"
    f_bt = ImageFont.truetype(str(font_bold), 48) if font_bold.exists() else ImageFont.load_default()
    bt_sign = Image.new("RGB", (512, 128), (242, 226, 186))
    bd = ImageDraw.Draw(bt_sign)
    bd.rectangle([6, 6, 506, 122], outline=(202, 180, 134), width=5)
    bd.text((256, 64), "CHỢ BẾN THÀNH", fill=(14, 92, 62), font=f_bt, anchor="mm")
    bt_sign.save(TMP_TEX_DIR / "ben_thanh_sign.png")

    bull = Image.new("RGB", (256, 256), (222, 204, 162))
    buld = ImageDraw.Draw(bull)
    buld.rectangle([0, 0, 255, 255], outline=(24, 94, 62), width=18)
    buld.rectangle([22, 22, 234, 234], outline=(168, 126, 68), width=5)
    # Phù điêu đầu bò cách điệu màu gốm Biên Hòa
    buld.ellipse([78, 84, 178, 184], fill=(166, 98, 52), outline=(92, 48, 26), width=4)
    buld.arc([48, 44, 122, 118], start=130, end=310, fill=(242, 224, 176), width=14)
    buld.arc([134, 44, 208, 118], start=230, end=50, fill=(242, 224, 176), width=14)
    buld.polygon([(102, 162), (154, 162), (140, 206), (116, 206)], fill=(142, 78, 40))
    bull.save(TMP_TEX_DIR / "bt_relief_bull.png")

    # 8. Bộ texture Chùa Cầu Hội An & Mây xanh Sơn Trà (ref_02/ref_01)
    hr = Image.new("RGB", (512, 512), (138, 62, 46))
    hrd = ImageDraw.Draw(hr)
    rng_hr = random.Random(73)
    cols_hr = 14
    col_w = 512 / cols_hr
    for c_i in range(cols_hr):
        x0 = int(c_i * col_w)
        x1 = int((c_i + 1) * col_w)
        xc = (x0 + x1) // 2
        d_col = rng_hr.randint(-12, 12)
        hrd.rectangle([x0, 0, x1, 511], fill=(max(90, 142 + d_col), max(40, 66 + d_col // 2), max(28, 48 + d_col // 2)))
        # Đường vôi trắng chạy dọc luống ngói âm dương đặc trưng Chùa Cầu (ref_02)
        hrd.rectangle([xc - 5, 0, xc + 5, 511], fill=(214, 204, 190))
        hrd.line([(xc - 6, 0), (xc - 6, 511)], fill=(86, 36, 26), width=2)
    for ry in range(0, 512, 28):
        hrd.line([(0, ry), (511, ry)], fill=(96, 44, 34), width=2)
    hr.save(TMP_TEX_DIR / "hoian_tiled_roof.png")

    hp = Image.new("RGB", (512, 512), (164, 70, 64))
    hpd = ImageDraw.Draw(hp)
    rng_hp = random.Random(91)
    for _ in range(700):
        px, py = rng_hp.randint(0, 511), rng_hp.randint(0, 511)
        rr = rng_hp.randint(6, 28)
        if rng_hp.random() < 0.32:
            col = (rng_hp.randint(122, 148), rng_hp.randint(52, 68), rng_hp.randint(48, 62))
        else:
            col = (rng_hp.randint(158, 188), rng_hp.randint(74, 96), rng_hp.randint(66, 88))
        hpd.ellipse([px - rr, py - rr, px + rr, py + rr], fill=col)
    hp.save(TMP_TEX_DIR / "hoian_pink_plaster.png")

    hs = Image.new("RGB", (512, 512), (112, 106, 96))
    hsd = ImageDraw.Draw(hs)
    rng_hs = random.Random(55)
    for r_y in range(0, 512, 32):
        offset = 24 if (r_y // 32) % 2 else 0
        for b_x in range(-offset, 512, 56):
            shade = rng_hs.randint(102, 146)
            col = (shade + rng_hs.randint(0, 14), shade + rng_hs.randint(-4, 8), shade - rng_hs.randint(6, 16))
            hsd.rectangle([b_x + 2, r_y + 2, b_x + 54, r_y + 30], fill=col, outline=(62, 60, 52), width=2)
    hs.save(TMP_TEX_DIR / "hoian_ashlar_stone.png")

    sc = Image.new("RGB", (512, 256), (92, 138, 196))
    scd = ImageDraw.Draw(sc)
    for k in range(10):
        cx_k = int((k + 0.5) * 512 / 10)
        for dx_c, dy_c, rad_c, fcol in [
            (0, 18, 34, (176, 198, 224)),
            (-18, 6, 26, (226, 232, 240)),
            (18, 8, 26, (226, 232, 240)),
            (0, -10, 30, (242, 245, 250)),
            (0, -10, 16, (186, 206, 228)),
            (0, -10, 9, (244, 246, 250)),
        ]:
            scd.ellipse([cx_k + dx_c - rad_c, 128 + dy_c - rad_c, cx_k + dx_c + rad_c, 128 + dy_c + rad_c], fill=fcol)
    sc.save(TMP_TEX_DIR / "sontra_clouds.png")

    # 8. Hoành phi sơn son chữ vàng (Khuê Văn Các / Thê Húc / Chùa Cầu)
    f_hp = ImageFont.truetype(str(font_bold), 42) if font_bold.exists() else ImageFont.load_default()
    for fname, txt in [
        ("plaque_khue_van_cac.png", "KHUÊ VĂN CÁC"),
        ("plaque_the_huc.png", "THÊ HÚC KIỀU"),
        ("plaque_chua_cau.png", "LAI VIỄN KIỀU"),
    ]:
        plq = Image.new("RGB", (512, 128), (148, 22, 20))
        pd = ImageDraw.Draw(plq)
        pd.rectangle([6, 6, 506, 122], outline=(232, 186, 62), width=6)
        pd.text((256, 64), txt, fill=(248, 208, 72), font=f_hp, anchor="mm")
        plq.save(TMP_TEX_DIR / fname)

    return True


def make_group(name: str, location=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0), parent=None):
    g = create_empty(name, location=location, parent=parent)
    g.rotation_euler = rotation
    return g


def create_uv_box(name: str, size=(1.0, 1.0, 1.0), location=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0), mat=None, parent=None, uv_scale=(1.0, 1.0)):
    """Tạo hộp có sẵn UVMap chuẩn trên cả 6 mặt (dùng cho tường gạch, kính curtain wall, biển hiệu)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    sx, sy, sz = size
    for f in bm.faces:
        n = f.normal
        for lp in f.loops:
            co = lp.vert.co
            if abs(n.z) > 0.7:
                u = (co.x / max(sx, 1e-4) + 0.5) * uv_scale[0]
                v = (co.y / max(sy, 1e-4) + 0.5) * uv_scale[1]
            elif abs(n.y) > 0.7:
                u = (co.x / max(sx, 1e-4) + 0.5) * uv_scale[0]
                v = (co.z / max(sz, 1e-4) + 0.5) * uv_scale[1]
            else:
                u = (co.y / max(sy, 1e-4) + 0.5) * uv_scale[0]
                v = (co.z / max(sz, 1e-4) + 0.5) * uv_scale[1]
            lp[uv_layer].uv = (u, v)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def create_uv_disc(name: str, radius: float, depth: float, vertices: int = 24, location=(0, 0, 0), rotation=(0, 0, 0), mat=None, parent=None):
    """Tạo đĩa tròn có UVMap planar mặt nắp (dùng cho mặt đồng hồ La Mã, trống đồng)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=vertices, radius1=radius, radius2=radius, depth=depth)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            co = lp.vert.co
            lp[uv_layer].uv = (co.x / (2.0 * radius) + 0.5, co.y / (2.0 * radius) + 0.5)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def create_waving_flag(name: str, width: float, height: float, location=(0, 0, 0), mat=None, parent=None):
    """Tạo lá cờ 3D uốn sóng mềm có UVMap 2 mặt chuẩn tỷ lệ 2:3."""
    bm = bmesh.new()
    nx, nz = 12, 6
    verts_f, verts_b = [], []
    thick = 0.008
    for ix in range(nx + 1):
        u = ix / nx
        x = u * width
        wave = 0.032 * u * math.sin(u * math.pi * 2.2)
        col_f, col_b = [], []
        for iz in range(nz + 1):
            v = iz / nz
            z = (v - 0.5) * height - 0.015 * (u ** 1.4)
            col_f.append(bm.verts.new((x, wave - thick * 0.5, z)))
            col_b.append(bm.verts.new((x, wave + thick * 0.5, z)))
        verts_f.append(col_f)
        verts_b.append(col_b)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for ix in range(nx):
        for iz in range(nz):
            u0, u1 = ix / nx, (ix + 1) / nx
            v0, v1 = iz / nz, (iz + 1) / nz
            f1 = bm.faces.new((verts_f[ix][iz], verts_f[ix + 1][iz], verts_f[ix + 1][iz + 1], verts_f[ix][iz + 1]))
            f1.loops[0][uv_layer].uv = (u0, v0)
            f1.loops[1][uv_layer].uv = (u1, v0)
            f1.loops[2][uv_layer].uv = (u1, v1)
            f1.loops[3][uv_layer].uv = (u0, v1)

            f2 = bm.faces.new((verts_b[ix][iz], verts_b[ix][iz + 1], verts_b[ix + 1][iz + 1], verts_b[ix + 1][iz]))
            f2.loops[0][uv_layer].uv = (u0, v0)
            f2.loops[1][uv_layer].uv = (u0, v1)
            f2.loops[2][uv_layer].uv = (u1, v1)
            f2.loops[3][uv_layer].uv = (u1, v0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


# ---------------------------------------------------------------------------
# 2. Mái đao cong Việt Nam (4 mái / 2 mái / có gờ ngói & lưỡng long chầu nguyệt)
# ---------------------------------------------------------------------------

def create_vn_curved_roof(
    name: str,
    width: float,
    depth: float,
    height: float,
    location=(0.0, 0.0, 0.0),
    curve_dip: float = 0.24,
    corner_upturn: float = 0.09,
    ridge_ratio: float = 0.34,
    tile_ribs: int = 9,
    mat_roof=None,
    mat_ridge=None,
    mat_gold=None,
    add_dragons: bool = False,
    parent=None,
):
    """Dựng mái đao Việt Nam 4 phía có độ võng lòng máng, đầu đao vút cong & sóng ngói nổi."""
    grp = create_empty(name, location=location, parent=parent)
    nx, ny = max(8, tile_ribs * 2), max(8, tile_ribs * 2)
    hw, hd = width * 0.5, depth * 0.5
    thick = max(0.022, height * 0.14)

    def roof_z(u: float, v: float) -> float:
        # u, v trong [-1, 1]; bờ nóc theo trục X (khi width >= depth)
        rx = ridge_ratio if width >= depth else 0.0
        ry = ridge_ratio if depth > width else 0.0
        dx = max(0.0, (abs(u) - rx) / max(1e-4, 1.0 - rx))
        dy = max(0.0, (abs(v) - ry) / max(1e-4, 1.0 - ry))
        d = max(dx, dy)
        # Độ võng lõm kiểu mái đình/chùa VN: ở giữa d=0 là đỉnh, d=1 là diềm mái
        sag = (1.0 - d) ** (1.0 + curve_dip * 2.4)
        # Góc đầu đao vút lên rõ rệt khi cả |u| và |v| cùng gần 1
        corner_factor = (abs(u) * abs(v)) ** 3.2
        return height * sag + corner_upturn * corner_factor

    bm = bmesh.new()
    top_grid = []
    bot_grid = []
    for ix in range(nx + 1):
        u = -1.0 + 2.0 * ix / nx
        t_row, b_row = [], []
        for iy in range(ny + 1):
            v = -1.0 + 2.0 * iy / ny
            # Diềm mái hơi loe nhẹ ở 4 góc đao
            flare = 1.0 + 0.06 * ((abs(u) * abs(v)) ** 3.0)
            x = u * hw * flare
            y = v * hd * flare
            z = roof_z(u, v)
            t_row.append(bm.verts.new((x, y, z)))
            b_row.append(bm.verts.new((x, y, z - thick)))
        top_grid.append(t_row)
        bot_grid.append(b_row)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for ix in range(nx):
        for iy in range(ny):
            f1 = bm.faces.new((top_grid[ix][iy], top_grid[ix + 1][iy], top_grid[ix + 1][iy + 1], top_grid[ix][iy + 1]))
            for lp in f1.loops:
                co = lp.vert.co
                lp[uv_layer].uv = ((co.x / max(width, 1e-3)) + 0.5, (co.y / max(depth, 1e-3)) + 0.5)
            f2 = bm.faces.new((bot_grid[ix][iy], bot_grid[ix][iy + 1], bot_grid[ix + 1][iy + 1], bot_grid[ix + 1][iy]))
            for lp in f2.loops:
                co = lp.vert.co
                lp[uv_layer].uv = ((co.x / max(width, 1e-3)) + 0.5, (co.y / max(depth, 1e-3)) + 0.5)

    # Khép 4 cạnh diềm mái
    for ix in range(nx):
        bm.faces.new((bot_grid[ix][0], bot_grid[ix + 1][0], top_grid[ix + 1][0], top_grid[ix][0]))
        bm.faces.new((top_grid[ix][ny], top_grid[ix + 1][ny], bot_grid[ix + 1][ny], bot_grid[ix][ny]))
    for iy in range(ny):
        bm.faces.new((top_grid[0][iy], top_grid[0][iy + 1], bot_grid[0][iy + 1], bot_grid[0][iy]))
        bm.faces.new((bot_grid[nx][iy], bot_grid[nx][iy + 1], top_grid[nx][iy + 1], top_grid[nx][iy]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_RoofMesh")
    bm.to_mesh(mesh)
    bm.free()

    roof_obj = bpy.data.objects.new(name + "_Tiles", mesh)
    if mat_roof:
        roof_obj.data.materials.append(mat_roof)
    link_to_parent(roof_obj, grp)
    for p in roof_obj.data.polygons:
        p.use_smooth = True

    # Sống gờ 4 bờ góc (đao mái) vút cong nổi rõ
    if mat_ridge is None:
        mat_ridge = mat_roof
    for sx in (-1, 1):
        for sy in (-1, 1):
            rx = (ridge_ratio * hw) if width >= depth else 0.0
            ry = (ridge_ratio * hd) if depth > width else 0.0
            p0 = Vector((sx * rx, sy * ry, height + 0.008))
            p1 = Vector((sx * hw * 1.05, sy * hd * 1.05, corner_upturn + 0.015))
            mid = p0.lerp(p1, 0.52)
            mid.z -= height * 0.14
            seg_pts = [p0, mid, p1]
            bm_r = bmesh.new()
            # Sống gờ 4 bờ góc (đao mái) vút cong nổi gọn
            for k in range(len(seg_pts) - 1):
                a, b = seg_pts[k], seg_pts[k + 1]
                dv = b - a
                ln = dv.length
                if ln < 1e-4:
                    continue
                c = (a + b) * 0.5
                r_box = bmesh.ops.create_cube(bm_r, size=1.0)
                bmesh.ops.scale(bm_r, vec=(0.017, ln * 1.03, 0.020), verts=r_box["verts"])
                rot_m = dv.to_track_quat("Y", "Z").to_matrix().to_4x4()
                bmesh.ops.transform(bm_r, matrix=rot_m, verts=r_box["verts"])
                bmesh.ops.translate(bm_r, vec=c, verts=r_box["verts"])
            rm = bpy.data.meshes.new(f"{name}_Hip_{sx}_{sy}")
            bm_r.to_mesh(rm)
            bm_r.free()
            ro = bpy.data.objects.new(f"{name}_Hip_{sx}_{sy}", rm)
            if mat_ridge:
                ro.data.materials.append(mat_ridge)
            link_to_parent(ro, grp)

            # Đầu đao cong vút tại góc mái
            create_cylinder(
                f"{name}_CornerHorn_{sx}_{sy}",
                0.016,
                0.004,
                0.068,
                6,
                (p1.x, p1.y, p1.z + 0.024),
                rotation=(sy * -0.45, sx * 0.45, 0.0),
                mat=mat_ridge,
                parent=grp,
                bevel=0.0,
            )

    # Bờ nóc chính trên đỉnh
    if width >= depth:
        ridge_len = max(0.06, width * ridge_ratio)
        create_box(f"{name}_Ridge", (ridge_len + 0.03, 0.032, 0.034), (0, 0, height + 0.016), mat=mat_ridge, parent=grp, bevel=0.005)
    else:
        ridge_len = max(0.06, depth * ridge_ratio)
        create_box(f"{name}_Ridge", (0.032, ridge_len + 0.03, 0.034), (0, 0, height + 0.016), mat=mat_ridge, parent=grp, bevel=0.005)

    if add_dragons:
        sun_mat = mat_gold or mat_ridge
        create_cylinder(f"{name}_SunOrb", 0.032, 0.032, 0.018, 12, (0, 0, height + 0.072), rotation=(math.radians(90), 0, 0), mat=sun_mat, parent=grp, bevel=0.003)
        for sx in (-1, 1):
            dx = sx * min(0.11, width * 0.16)
            create_box(f"{name}_Dragon_{sx}", (0.075, 0.022, 0.052), (dx, 0, height + 0.062), rotation=(0, sx * -0.25, 0), mat=mat_ridge, parent=grp, bevel=0.006)
            create_cylinder(f"{name}_DragonCrest_{sx}", 0.018, 0.006, 0.05, 6, (dx + sx * 0.035, 0, height + 0.095), rotation=(0, sx * 0.35, 0), mat=mat_ridge, parent=grp, bevel=0.0)

    return grp


# ---------------------------------------------------------------------------
# 3. Tường có lỗ vòm cuốn khoét sâu thật (round hoặc pointed Gothic/VN)
# ---------------------------------------------------------------------------

def apply_crisp_arch(obj, split_deg: float = 35.0):
    """Giữ sắc nét cạnh vuông kiến trúc trong khi mặt vòm vẫn mịn bằng Edge Split."""
    if obj.type != "MESH":
        return
    for p in obj.data.polygons:
        p.use_smooth = True
    es = obj.modifiers.new(name="ArchEdgeSplit", type="EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(split_deg)


def create_crisp_box(name: str, size=(1.0, 1.0, 1.0), location=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0), mat=None, parent=None, uv_scale=(1.0, 1.0)):
    """Tạo khối hộp kiến trúc sắc cạnh hoàn toàn phẳng (không bo tròn nhũn cạnh vuông)."""
    return create_uv_box(name, size=size, location=location, rotation=rotation, mat=mat, parent=parent, uv_scale=uv_scale)


def create_arched_wall_panel(
    name: str,
    width: float,
    thickness: float,
    height: float,
    arch_count: int = 3,
    arch_shape: str = "pointed",
    arch_height_ratio: float = 0.72,
    arch_width_ratio: float = 0.62,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mat_wall=None,
    mat_recess=None,
    parent=None,
    crisp: bool = False,
):
    """Dựng 1 mảng tường có các ô vòm khoét thật (bán nguyệt hoặc vòm nhọn kiểu Tháp Rùa)."""
    grp = make_group(name, location=location, rotation=rotation, parent=parent)
    seg_w = width / max(1, arch_count)
    bm = bmesh.new()
    arch_segs = 8

    for idx in range(arch_count):
        cx = -width * 0.5 + (idx + 0.5) * seg_w
        x_left = cx - seg_w * 0.5
        x_right = cx + seg_w * 0.5
        aw = seg_w * arch_width_ratio
        ax0 = cx - aw * 0.5
        ax1 = cx + aw * 0.5
        spring_z = height * (arch_height_ratio * 0.58)
        apex_z = height * arch_height_ratio

        # Trụ trái & trụ phải (2D mặt trước -> extrude theo Y thickness)
        # Sinh các điểm viền vòm từ ax0 -> apex -> ax1
        arch_pts = []
        for s in range(arch_segs + 1):
            t = s / arch_segs
            if arch_shape == "pointed":
                if t <= 0.5:
                    u = t * 2.0
                    px = ax0 + (cx - ax0) * math.sin(u * math.pi * 0.5) ** 0.85
                    pz = spring_z + (apex_z - spring_z) * (u ** 0.72)
                else:
                    u = (t - 0.5) * 2.0
                    px = cx + (ax1 - cx) * (1.0 - math.cos(u * math.pi * 0.5) ** 0.85)
                    pz = apex_z - (apex_z - spring_z) * (u ** 1.38)
            else:
                ang = math.pi * (1.0 - t)
                px = cx + (aw * 0.5) * math.cos(ang)
                pz = spring_z + (apex_z - spring_z) * math.sin(ang)
            arch_pts.append((px, pz))

        # Mặt trước (y = -thickness/2) và mặt sau (y = +thickness/2)
        hy = thickness * 0.5
        # Phần trụ trái & phải dưới spring_z
        for x_a, x_b in [(x_left, ax0), (ax1, x_right)]:
            if x_b - x_a < 1e-4:
                continue
            pts_f = [bm.verts.new((x_a, -hy, 0)), bm.verts.new((x_b, -hy, 0)), bm.verts.new((x_b, -hy, height)), bm.verts.new((x_a, -hy, height))]
            pts_b = [bm.verts.new((x_a, hy, 0)), bm.verts.new((x_b, hy, 0)), bm.verts.new((x_b, hy, height)), bm.verts.new((x_a, hy, height))]
            bm.faces.new(pts_f)
            bm.faces.new(list(reversed(pts_b)))
            bm.faces.new((pts_f[0], pts_b[0], pts_b[3], pts_f[3]))
            bm.faces.new((pts_f[1], pts_f[2], pts_b[2], pts_b[1]))
            bm.faces.new((pts_f[3], pts_b[3], pts_b[2], pts_f[2]))
            bm.faces.new((pts_f[0], pts_f[1], pts_b[1], pts_b[0]))

        # Phần trán vòm phía trên từ ax0..ax1 nối lên height
        f_top_l = bm.verts.new((ax0, -hy, height))
        f_top_r = bm.verts.new((ax1, -hy, height))
        b_top_l = bm.verts.new((ax0, hy, height))
        b_top_r = bm.verts.new((ax1, hy, height))

        f_arch_v = [bm.verts.new((px, -hy, pz)) for (px, pz) in arch_pts]
        b_arch_v = [bm.verts.new((px, hy, pz)) for (px, pz) in arch_pts]

        for s in range(arch_segs):
            t_mid = (s + 0.5) / arch_segs
            f_tl = f_top_l if t_mid < 0.5 else f_top_r
            b_tl = b_top_l if t_mid < 0.5 else b_top_r
            # Mặt trán trước & sau
            if f_arch_v[s].co.x < f_arch_v[s + 1].co.x - 1e-5:
                bm.faces.new((f_arch_v[s], f_arch_v[s + 1], f_tl))
                bm.faces.new((b_arch_v[s + 1], b_arch_v[s], b_tl))
            # Lòng vòm bên trong
            bm.faces.new((f_arch_v[s], b_arch_v[s], b_arch_v[s + 1], f_arch_v[s + 1]))

        # Tam giác giữa đỉnh nóc vòm
        mid_i = arch_segs // 2
        bm.faces.new((f_top_l, f_arch_v[mid_i], f_top_r))
        bm.faces.new((b_top_r, b_arch_v[mid_i], b_top_l))
        bm.faces.new((f_top_l, f_top_r, b_top_r, b_top_l))

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    wall_obj = bpy.data.objects.new(name + "_Wall", mesh)
    if mat_wall:
        wall_obj.data.materials.append(mat_wall)
    link_to_parent(wall_obj, grp)
    if crisp:
        apply_crisp_arch(wall_obj, split_deg=35.0)
    else:
        apply_smooth_diorama(wall_obj, bevel_width=0.0, segments=0)

    if mat_recess:
        create_box(f"{name}_Recess", (width * 0.92, thickness * 0.35, height * 0.92), (0, thickness * 0.35, height * 0.46), mat=mat_recess, parent=grp, bevel=0.0, segments=0)

    return grp


def create_crisp_arched_wall(
    name: str,
    width: float,
    thickness: float,
    height: float,
    arch_count: int = 1,
    arch_height_ratio: float = 0.72,
    arch_width_ratio: float = 0.52,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mat_wall=None,
    mat_recess=None,
    parent=None,
    arch_shape: str = "round",
):
    return create_arched_wall_panel(
        name,
        width=width,
        thickness=thickness,
        height=height,
        arch_count=arch_count,
        arch_shape=arch_shape,
        arch_height_ratio=arch_height_ratio,
        arch_width_ratio=arch_width_ratio,
        location=location,
        rotation=rotation,
        mat_wall=mat_wall,
        mat_recess=mat_recess,
        parent=parent,
        crisp=True,
    )


def create_straight_hip_roof(
    name: str,
    width: float,
    depth: float,
    height: float,
    location=(0.0, 0.0, 0.0),
    ridge_ratio: float = 0.70,
    overhang_fascia: bool = True,
    mat_roof=None,
    mat_trim=None,
    parent=None,
):
    """Dựng mái dốc thẳng 4 mặt kiểu Đông Dương / Pháp thuộc (cạnh sắc phẳng, không võng đao chùa)."""
    grp = create_empty(name, location=location, parent=parent)
    hw, hd = width * 0.5, depth * 0.5
    thick = 0.022
    rx = ridge_ratio * hw if width >= depth else 0.0
    ry = ridge_ratio * hd if depth > width else 0.0

    bm = bmesh.new()
    # 4 đáy góc trên + dưới
    top_eave = [
        bm.verts.new((-hw, -hd, 0.0)),
        bm.verts.new((hw, -hd, 0.0)),
        bm.verts.new((hw, hd, 0.0)),
        bm.verts.new((-hw, hd, 0.0)),
    ]
    bot_eave = [
        bm.verts.new((-hw, -hd, -thick)),
        bm.verts.new((hw, -hd, -thick)),
        bm.verts.new((hw, hd, -thick)),
        bm.verts.new((-hw, hd, -thick)),
    ]
    r0 = bm.verts.new((-rx, -ry, height))
    r1 = bm.verts.new((rx, ry, height))

    uv_layer = bm.loops.layers.uv.new("UVMap")
    slopes = [
        ((top_eave[0], top_eave[1], r1, r0), "x"),  # Mặt trước (-Y)
        ((top_eave[1], top_eave[2], r1), "y"),      # Hông phải (+X)
        ((top_eave[2], top_eave[3], r0, r1), "x"),  # Mặt sau (+Y)
        ((top_eave[3], top_eave[0], r0), "y"),      # Hông trái (-X)
    ]
    for verts_f, axis in slopes:
        f = bm.faces.new(verts_f)
        for lp in f.loops:
            co = lp.vert.co
            u = (co.x / max(width, 1e-3)) if axis == "x" else (co.y / max(depth, 1e-3))
            v = co.z / max(height, 1e-3)
            lp[uv_layer].uv = (u + 0.5, v)

    # Đáy kín & diềm đứng dày 2.2cm
    f_bot = bm.faces.new(list(reversed(bot_eave)))
    for lp in f_bot.loops:
        lp[uv_layer].uv = (0.0, 0.0)
    for idx in range(4):
        n_idx = (idx + 1) % 4
        fe = bm.faces.new((bot_eave[idx], bot_eave[n_idx], top_eave[n_idx], top_eave[idx]))
        for lp in fe.loops:
            lp[uv_layer].uv = (0.0, 0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    rmesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(rmesh)
    bm.free()

    robj = bpy.data.objects.new(name + "_Slope", rmesh)
    if mat_roof:
        robj.data.materials.append(mat_roof)
    link_to_parent(robj, grp)
    for p in robj.data.polygons:
        p.use_smooth = False

    trim_mat = mat_trim or mat_roof
    if overhang_fascia and trim_mat:
        create_crisp_box(f"{name}_Fascia", (width + 0.016, depth + 0.016, 0.022), (0, 0, -0.010), mat=trim_mat, parent=grp)
    if trim_mat:
        if width >= depth:
            create_crisp_box(f"{name}_Ridge", (max(0.04, width * ridge_ratio + 0.02), 0.026, 0.022), (0, 0, height + 0.008), mat=trim_mat, parent=grp)
        else:
            create_crisp_box(f"{name}_Ridge", (0.026, max(0.04, depth * ridge_ratio + 0.02), 0.022), (0, 0, height + 0.008), mat=trim_mat, parent=grp)
    return grp


def create_curved_lotus_petal(
    name: str,
    width: float,
    height: float,
    curl: float = 0.22,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mat=None,
    parent=None,
):
    """Dựng 1 cánh sen cong khum vút nhọn tinh xảo bằng lưới bmesh 2 mặt."""
    bm = bmesh.new()
    rows, cols = 4, 3
    thick = 0.012
    f_grid, b_grid = [], []
    for ir in range(rows + 1):
        t = ir / rows
        w_t = width * 0.5 * (0.28 + 0.72 * math.sin(math.pi * (0.12 + 0.88 * t))) * (1.0 - 0.86 * (t ** 2.4))
        z = t * height
        out_y = -curl * height * (0.35 * math.sin(math.pi * t) - 0.28 * (t ** 2.0))
        frow, brow = [], []
        for ic in range(cols + 1):
            u = -1.0 + 2.0 * ic / cols
            cup = 0.022 * (1.0 - u * u) * math.sin(math.pi * t)
            x = u * w_t
            y = out_y - cup
            frow.append(bm.verts.new((x, y - thick * 0.5, z)))
            brow.append(bm.verts.new((x, y + thick * 0.5, z)))
        f_grid.append(frow)
        b_grid.append(brow)

    for ir in range(rows):
        for ic in range(cols):
            bm.faces.new((f_grid[ir][ic], f_grid[ir][ic + 1], f_grid[ir + 1][ic + 1], f_grid[ir + 1][ic]))
            bm.faces.new((b_grid[ir][ic], b_grid[ir + 1][ic], b_grid[ir + 1][ic + 1], b_grid[ir][ic + 1]))
    for ic in range(cols):
        bm.faces.new((b_grid[0][ic], b_grid[0][ic + 1], f_grid[0][ic + 1], f_grid[0][ic]))
        bm.faces.new((f_grid[rows][ic], f_grid[rows][ic + 1], b_grid[rows][ic + 1], b_grid[rows][ic]))
    for ir in range(rows):
        bm.faces.new((b_grid[ir][0], f_grid[ir][0], f_grid[ir + 1][0], b_grid[ir + 1][0]))
        bm.faces.new((f_grid[ir][cols], b_grid[ir][cols], b_grid[ir + 1][cols], f_grid[ir + 1][cols]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


# ---------------------------------------------------------------------------
# 4. Cầu thang đá / gạch nhiều bậc có lan can & trụ sen
# ---------------------------------------------------------------------------

def create_stepped_stairs(
    name: str,
    width: float,
    length: float,
    height: float,
    steps: int = 9,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mat_step=None,
    mat_wall=None,
    mat_finial=None,
    parent=None,
    with_walls: bool = True,
    with_posts: bool = True,
):
    grp = make_group(name, location=location, rotation=rotation, parent=parent)
    step_d = length / steps
    step_h = height / steps
    for i in range(steps):
        h_cur = step_h * (i + 1)
        y_cur = -length * 0.5 + (i + 0.5) * step_d
        create_box(f"{name}_S{i}", (width, step_d * 1.04, h_cur), (0, y_cur, h_cur * 0.5), mat=mat_step, parent=grp, bevel=0.004)

    if not with_walls:
        return grp

    # Hai thành lan can vát nghiêng bên hông
    wall_mat = mat_wall or mat_step
    for sx in (-1, 1):
        wx = sx * (width * 0.5 + 0.028)
        bm = bmesh.new()
        hw = 0.022
        hy = length * 0.5
        rail_h = 0.085
        verts = [
            bm.verts.new((wx - hw, -hy, 0)),
            bm.verts.new((wx + hw, -hy, 0)),
            bm.verts.new((wx + hw, hy, 0)),
            bm.verts.new((wx - hw, hy, 0)),
            bm.verts.new((wx - hw, -hy, step_h + rail_h)),
            bm.verts.new((wx + hw, -hy, step_h + rail_h)),
            bm.verts.new((wx + hw, hy, height + rail_h)),
            bm.verts.new((wx - hw, hy, height + rail_h)),
        ]
        bm.faces.new((verts[0], verts[1], verts[5], verts[4]))
        bm.faces.new((verts[2], verts[3], verts[7], verts[6]))
        bm.faces.new((verts[1], verts[2], verts[6], verts[5]))
        bm.faces.new((verts[3], verts[0], verts[4], verts[7]))
        bm.faces.new((verts[4], verts[5], verts[6], verts[7]))
        bm.faces.new((verts[3], verts[2], verts[1], verts[0]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        wm = bpy.data.meshes.new(f"{name}_Wall_{sx}")
        bm.to_mesh(wm)
        bm.free()
        wo = bpy.data.objects.new(f"{name}_Wall_{sx}", wm)
        if wall_mat:
            wo.data.materials.append(wall_mat)
        link_to_parent(wo, grp)

        if with_posts:
            # Trụ cổng chân cầu thang + búp sen
            post_h = step_h + rail_h + 0.045
            create_box(f"{name}_Post_{sx}", (0.060, 0.060, post_h), (wx, -hy - 0.015, post_h * 0.5), mat=wall_mat, parent=grp, bevel=0.005)
            if mat_finial:
                create_cylinder(f"{name}_Lotus_{sx}", 0.028, 0.006, 0.048, 8, (wx, -hy - 0.015, post_h + 0.024), mat=mat_finial, parent=grp, bevel=0.004)
    return grp


# ---------------------------------------------------------------------------
# 5. Lan can con tiện quanh sàn & cây xanh / hồ sen
# ---------------------------------------------------------------------------

def create_balustrade_segment(name: str, length: float, height: float, posts: int, location=(0, 0, 0), rotation=(0, 0, 0), mat=None, parent=None):
    grp = make_group(name, location=location, rotation=rotation, parent=parent)
    create_box(f"{name}_TopRail", (length, 0.034, 0.026), (0, 0, height - 0.013), mat=mat, parent=grp, bevel=0.004)
    create_box(f"{name}_BotRail", (length, 0.030, 0.022), (0, 0, 0.011), mat=mat, parent=grp, bevel=0.004)
    for i in range(posts):
        t = 0.0 if posts <= 1 else (-0.5 + i / (posts - 1))
        px = t * (length - 0.04)
        create_cylinder(f"{name}_B{i}", 0.012, 0.010, height - 0.02, 6, (px, 0, height * 0.5), mat=mat, parent=grp, bevel=0.0)
    return grp


def create_foliage_tree(name: str, trunk_h=0.22, crown_r=0.14, location=(0, 0, 0), mat_trunk=None, mat_leaf=None, parent=None, seed=7):
    grp = create_empty(name, location=location, parent=parent)
    create_cylinder(f"{name}_Trunk", trunk_h * 0.14, trunk_h * 0.09, trunk_h, 7, (0, 0, trunk_h * 0.5), mat=mat_trunk, parent=grp, bevel=0.0)
    rng = random.Random(seed)
    offsets = [(0, 0, trunk_h + crown_r * 0.55, 1.0)]
    for i in range(4):
        a = i * math.pi * 0.5 + rng.uniform(-0.3, 0.3)
        offsets.append((math.cos(a) * crown_r * 0.55, math.sin(a) * crown_r * 0.55, trunk_h + crown_r * 0.32, 0.74))
    for idx, (ox, oy, oz, sc) in enumerate(offsets):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=crown_r * sc)
        for v in bm.verts:
            v.co.x *= rng.uniform(0.88, 1.15)
            v.co.y *= rng.uniform(0.88, 1.15)
            v.co.z *= rng.uniform(0.76, 1.05)
        m = bpy.data.meshes.new(f"{name}_Crown_{idx}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"{name}_Crown_{idx}", m)
        o.location = (ox, oy, oz)
        if mat_leaf:
            o.data.materials.append(mat_leaf)
        link_to_parent(o, grp)
        for p in o.data.polygons:
            p.use_smooth = True
    return grp


def create_lotus_pond(name: str, size_x: float, size_y: float, z_top: float, water_mat, bank_mat, leaf_mat, flower_mat, parent=None, seed=11):
    grp = create_empty(name, location=(0, 0, 0), parent=parent)
    wall_t = 0.065
    # Kè đá 4 cạnh hồ
    create_box(f"{name}_BankN", (size_x, wall_t, z_top), (0, size_y * 0.5 - wall_t * 0.5, z_top * 0.5), mat=bank_mat, parent=grp, bevel=0.006)
    create_box(f"{name}_BankS", (size_x, wall_t, z_top), (0, -size_y * 0.5 + wall_t * 0.5, z_top * 0.5), mat=bank_mat, parent=grp, bevel=0.006)
    create_box(f"{name}_BankW", (wall_t, size_y - wall_t * 2, z_top), (-size_x * 0.5 + wall_t * 0.5, 0, z_top * 0.5), mat=bank_mat, parent=grp, bevel=0.006)
    create_box(f"{name}_BankE", (wall_t, size_y - wall_t * 2, z_top), (size_x * 0.5 - wall_t * 0.5, 0, z_top * 0.5), mat=bank_mat, parent=grp, bevel=0.006)

    water_z = z_top * 0.72
    create_box(f"{name}_Water", (size_x - wall_t * 1.8, size_y - wall_t * 1.8, 0.025), (0, 0, water_z), mat=water_mat, parent=grp, bevel=0.0)

    rng = random.Random(seed)
    for idx in range(10):
        px = rng.uniform(-size_x * 0.34, size_x * 0.34)
        py = rng.uniform(-size_y * 0.34, size_y * 0.34)
        if abs(px) < 0.20 and abs(py) < 0.20:
            continue
        pad_r = rng.uniform(0.042, 0.068)
        create_cylinder(f"{name}_Pad_{idx}", pad_r, pad_r, 0.006, 9, (px, py, water_z + 0.016), mat=leaf_mat, parent=grp, bevel=0.0)
        if idx % 3 == 0:
            create_cylinder(f"{name}_Flower_{idx}", 0.022, 0.004, 0.026, 6, (px + 0.02, py, water_z + 0.028), mat=flower_mat, parent=grp, bevel=0.0)
    return grp
