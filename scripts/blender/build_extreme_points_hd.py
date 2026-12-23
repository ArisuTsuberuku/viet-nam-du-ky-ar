"""
Tái dựng 4 Điểm Cực Tổ Quốc chuẩn High-Detail bám sát ảnh thật nhiều góc độ:
  1. public/models/specials/cuc_bac.glb  — Cột Cờ Quốc Gia Lũng Cú (Hà Giang)
  2. public/models/specials/cuc_nam.glb  — Biểu tượng Con Tàu Mũi Cà Mau & Mốc GPS 0001
  3. public/models/specials/cuc_tay.glb  — Cột Mốc Số 0 Ngã Ba Biên Giới A Pa Chải (Điện Biên)
  4. public/models/specials/cuc_dong.glb — Điểm Cực Đông Mũi Đôi · Hòn Đầu (Khánh Hòa)

Tất cả tuân thủ:
  - Phân tách 2 nhóm bắt buộc: `CORE_MAIN` (lõi sa bàn) & `ENV_SURROUND` (cảnh quan lồng kính).
  - Ngưỡng `specials/`: <= 12.000 tris, <= 450 KB, đáy y0 = 0, mọi vật liệu tiền tố `MAT_*`.
  - Chạy trực tiếp Blender 5.1.2:
      & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" --python-exit-code 1 -b -P scripts/blender/build_extreme_points_hd.py
"""
from __future__ import annotations

import argparse
import math
import os
import random
import subprocess
import sys
from pathlib import Path

try:
    import bmesh
    import bpy
    from mathutils import Vector, noise
    HAS_BPY = True
except ImportError:
    bmesh = bpy = Vector = noise = None  # type: ignore
    HAS_BPY = False

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    HAS_PIL = True
except ImportError:
    Image = ImageDraw = ImageFilter = ImageFont = None  # type: ignore
    HAS_PIL = False

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parent.parent
TMP_TEX_DIR = REPO_ROOT / "art" / "tmp_tex"

if str(THIS_DIR) not in os.sys.path:
    os.sys.path.insert(0, str(THIS_DIR))

if HAS_BPY:
    from kitbash_vn_arch import (  # noqa: E402
        create_crisp_box,
        create_stepped_stairs,
        create_uv_box,
        create_uv_disc,
        create_waving_flag,
        make_textured_pbr_mat,
    )
    from kitbash_vn_highdetail import (  # noqa: E402
        OUT_SPECIALS,
        SKETCHFAB_DIR,
        apply_weighted_smooth,
        clone_prop_instance,
        create_detailed_tree,
        create_sculpted_rock_mound,
        create_sculpted_wave_sea,
        export_highdetail_glb,
        highdetail_mats,
        import_sketchfab_prop,
    )
    from lib_diorama import clear_scene, create_cylinder, create_empty, link_to_parent, make_pbr_mat  # noqa: E402
else:
    SKETCHFAB_DIR = REPO_ROOT / "art" / "imports" / "sketchfab"
    OUT_SPECIALS = REPO_ROOT / "public" / "models" / "specials"

SF_BOAT = SKETCHFAB_DIR / "prop_vn_boat" / "869731ecd5204425bb138ec2e7012e86.glb"
SF_ROCKS_PACK = SKETCHFAB_DIR / "prop_rocks_pack" / "3c14c9eb84a94cd1a353849607ea2550.glb"
SF_GRANITE_SCAN = SKETCHFAB_DIR / "prop_granite_scan" / "bca05a88c6d243bfab9494468045156b.glb"
SF_MANGROVE = SKETCHFAB_DIR / "prop_mangrove_tree" / "5d4542431caa46f0b6f1feb089fc19dd.glb"
SF_TROPICAL = SKETCHFAB_DIR / "prop_tropical_plants" / "2f093afb792742438f0f7ba7eaab90f0.glb"


# ---------------------------------------------------------------------------
# 1. Bộ sinh Texture thật 512/384px lượng tử hóa gọn KB
# ---------------------------------------------------------------------------

def _font(size: int, bold: bool = True, cjk: bool = False):
    if cjk:
        cands = [
            Path(r"C:\Windows\Fonts\msyhbd.ttc"),
            Path(r"C:\Windows\Fonts\msyh.ttc"),
            Path(r"C:\Windows\Fonts\simsun.ttc"),
        ]
    else:
        cands = [
            REPO_ROOT / "art" / "fonts" / ("BeVietnamPro-Bold.ttf" if bold else "BeVietnamPro-SemiBold.ttf"),
            Path(r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"),
            Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"),
        ]
    for fp in cands:
        if fp.exists():
            try:
                return ImageFont.truetype(str(fp), size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def _fill_speckled(img, base_rgb, deltas, count=2600, seed=1):
    draw = ImageDraw.Draw(img)
    w, h = img.size
    rng = random.Random(seed)
    for _ in range(count):
        x = rng.randint(0, w - 3)
        y = rng.randint(0, h - 3)
        sz = rng.randint(1, 3)
        d = rng.choice(deltas)
        col = tuple(max(12, min(248, c + d)) for c in base_rgb)
        draw.rectangle((x, y, x + sz, y + sz), fill=col)
    return draw


def _draw_vn_emblem(draw, cx: int, cy: int, rad: int):
    # Vòng ngoài bông lúa vàng
    draw.ellipse((cx - rad - 3, cy - rad - 3, cx + rad + 3, cy + rad + 3), fill=(214, 170, 42))
    draw.ellipse((cx - int(rad * 0.80), cy - int(rad * 0.80), cx + int(rad * 0.80), cy + int(rad * 0.80)), fill=(198, 28, 24))
    # Bông lúa hai bên
    for side in (-1, 1):
        for k in range(7):
            t = -0.35 + k * 0.22
            gx = cx + side * math.cos(t) * (rad * 0.90)
            gy = cy - math.sin(t) * (rad * 0.90)
            draw.ellipse((gx - 5, gy - 5, gx + 5, gy + 5), fill=(246, 208, 60))
    # Bánh xe & dải lụa đỏ dưới chân
    draw.rectangle((cx - int(rad * 0.48), cy + int(rad * 0.56), cx + int(rad * 0.48), cy + int(rad * 0.88)), fill=(214, 170, 42))
    draw.rectangle((cx - int(rad * 0.65), cy + int(rad * 0.68), cx + int(rad * 0.65), cy + int(rad * 0.92)), fill=(196, 30, 26))
    # Sao vàng 5 cánh
    pts = []
    r_out = rad * 0.50
    r_in = r_out * 0.382
    for i in range(10):
        a = -math.pi * 0.5 + i * math.pi / 5.0
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy - rad * 0.06 + math.sin(a) * r))
    draw.polygon(pts, fill=(250, 218, 56))


def _draw_la_emblem(draw, cx: int, cy: int, rad: int):
    draw.ellipse((cx - rad - 3, cy - rad - 3, cx + rad + 3, cy + rad + 3), fill=(212, 168, 44))
    draw.ellipse((cx - int(rad * 0.80), cy - int(rad * 0.80), cx + int(rad * 0.80), cy + int(rad * 0.80)), fill=(48, 92, 138))
    draw.ellipse((cx - int(rad * 0.46), cy - int(rad * 0.46), cx + int(rad * 0.46), cy + int(rad * 0.46)), fill=(238, 206, 84))
    # Tháp That Luang vàng cách điệu ở tâm
    draw.polygon([(cx, cy - int(rad * 0.52)), (cx - int(rad * 0.24), cy + int(rad * 0.32)), (cx + int(rad * 0.24), cy + int(rad * 0.32))], fill=(182, 46, 34))
    draw.rectangle((cx - int(rad * 0.56), cy + int(rad * 0.48), cx + int(rad * 0.56), cy + int(rad * 0.86)), fill=(192, 34, 28))


def _draw_cn_emblem(draw, cx: int, cy: int, rad: int):
    draw.ellipse((cx - rad - 3, cy - rad - 3, cx + rad + 3, cy + rad + 3), fill=(218, 174, 46))
    draw.ellipse((cx - int(rad * 0.80), cy - int(rad * 0.80), cx + int(rad * 0.80), cy + int(rad * 0.80)), fill=(196, 26, 24))
    # 5 ngôi sao vàng trên vòm & hình cổng Thiên An Môn vàng
    for sx, sy, sr in [(0, -0.44, 0.22), (-0.28, -0.20, 0.11), (-0.18, -0.32, 0.11), (0.28, -0.20, 0.11), (0.18, -0.32, 0.11)]:
        px, py, pr = cx + sx * rad, cy + sy * rad, sr * rad
        pts = [(px + math.cos(-math.pi * 0.5 + i * math.pi / 5) * (pr if i % 2 == 0 else pr * 0.39),
                py + math.sin(-math.pi * 0.5 + i * math.pi / 5) * (pr if i % 2 == 0 else pr * 0.39)) for i in range(10)]
        draw.polygon(pts, fill=(248, 214, 52))
    draw.rectangle((cx - int(rad * 0.46), cy + int(rad * 0.10), cx + int(rad * 0.46), cy + int(rad * 0.52)), fill=(238, 194, 56))
    draw.rectangle((cx - int(rad * 0.62), cy + int(rad * 0.54), cx + int(rad * 0.62), cy + int(rad * 0.88)), fill=(216, 172, 46))


def _ensure_dong_son_drum_tex(out_path: Path):
    if out_path.exists():
        return
    w = h = 256
    img = Image.new("RGB", (w, h), (104, 72, 32))
    d = ImageDraw.Draw(img)
    cx = cy = 128
    for r, col in [(122, (132, 92, 42)), (108, (88, 60, 26)), (92, (148, 108, 52)), (68, (108, 76, 34)), (48, (158, 118, 58))]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=4)
    pts = []
    for i in range(24):
        a = i * math.pi / 12.0
        r = 40 if i % 2 == 0 else 16
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d.polygon(pts, fill=(198, 152, 72))
    img.quantize(colors=24).save(out_path, format="PNG", optimize=True)


def generate_extreme_textures(force: bool = False) -> dict[str, Path]:
    TMP_TEX_DIR.mkdir(parents=True, exist_ok=True)
    specs = {
        "sail_starboard": TMP_TEX_DIR / "extreme_sail_starboard.png",
        "sail_port": TMP_TEX_DIR / "extreme_sail_port.png",
        "gps_body": TMP_TEX_DIR / "extreme_gps_body.png",
        "gps_cap": TMP_TEX_DIR / "extreme_gps_cap.png",
        "apa_chai_plaza": TMP_TEX_DIR / "extreme_apa_chai_plaza.png",
        "apc_vn": TMP_TEX_DIR / "extreme_apc_vn.png",
        "apc_la": TMP_TEX_DIR / "extreme_apc_la.png",
        "apc_cn": TMP_TEX_DIR / "extreme_apc_cn.png",
        "mui_doi_face": TMP_TEX_DIR / "extreme_mui_doi_face.png",
        "dong_son_drum": TMP_TEX_DIR / "dong_son_drum.png",
    }
    if not force and all(fp.exists() for fp in specs.values()):
        return specs
    if not HAS_PIL:
        cmd = (
            f"import sys; sys.path.insert(0, r'{THIS_DIR}'); "
            "import build_extreme_points_hd as b; b.generate_extreme_textures(force=True)"
        )
        subprocess.run(["python", "-c", cmd], check=True)
        return specs

    _ensure_dong_son_drum_tex(specs["dong_son_drum"])

    # 1. Cánh buồm Mũi Cà Mau (chữ đỏ rõ nét đặt ở vùng thân rộng thoáng, không bị 4 gân sườn che mất chữ C)
    for is_starboard, fp in [(True, specs["sail_starboard"]), (False, specs["sail_port"])]:
        w, h = 384, 512
        img = Image.new("RGB", (w, h), (242, 244, 248))
        draw = _fill_speckled(img, (240, 242, 246), [-8, -4, 4, 7], count=1200, seed=101 if is_starboard else 102)
        for yy in range(0, h, 64):
            draw.line((0, yy, w, yy), fill=(228, 231, 236), width=2)
        # Starboard: sống trước bên trái (u=0..0.35), đặt chữ ở tâm mảng trắng thoáng u=0.58; Port: đối xứng u=0.42
        tx = int(w * (0.58 if is_starboard else 0.42))
        f_title = _font(30, bold=True)
        f_coord = _font(14, bold=True)
        draw.text((tx, 272), "MŨI", fill=(182, 26, 28), font=f_title, anchor="mm")
        draw.text((tx, 310), "CÀ MAU", fill=(182, 26, 28), font=f_title, anchor="mm")
        draw.text((tx, 344), "8°37'30\" VĨ ĐỘ BẮC", fill=(158, 24, 26), font=f_coord, anchor="mm")
        draw.text((tx, 366), "104°43' KINH ĐỘ ĐÔNG", fill=(158, 24, 26), font=f_coord, anchor="mm")
        img.quantize(colors=28).save(fp, format="PNG", optimize=True)

    # 2. Mốc GPS 0001 (Đá hoa cương đỏ burgundy + chữ vàng sáng chuẩn ảnh gps_1..3.jpg)
    img_gb = Image.new("RGB", (256, 256), (118, 32, 26))
    dgb = _fill_speckled(img_gb, (118, 32, 26), [-30, -18, 12, 24], count=2400, seed=201)
    f_gps1 = _font(26, bold=True)
    f_gps2 = _font(30, bold=True)
    for txt, yy, ft in [("GPS 0001", 40, f_gps1), ("MỐC", 96, f_gps2), ("TỌA ĐỘ", 152, f_gps2), ("QUỐC GIA", 210, f_gps2)]:
        dgb.text((128, yy), txt, fill=(246, 206, 52), font=ft, anchor="mm")
    img_gb.quantize(colors=32).save(specs["gps_body"], format="PNG", optimize=True)

    img_gc = Image.new("RGB", (256, 80), (118, 32, 26))
    dgc = _fill_speckled(img_gc, (118, 32, 26), [-28, -16, 12, 22], count=900, seed=202)
    dgc.text((128, 40), "ĐẤT MŨI CÀ MAU", fill=(246, 206, 52), font=_font(24, bold=True), anchor="mm")
    img_gc.quantize(colors=24).save(specs["gps_cap"], format="PNG", optimize=True)

    # 3. Sân đá đỉnh A Pa Chải (bát giác đen đá mài giữa nền gạch granite hồng phấn)
    w = h = 512
    img_ap = Image.new("RGB", (w, h), (190, 162, 144))
    dap = _fill_speckled(img_ap, (190, 162, 144), [-18, -10, 10, 18], count=2600, seed=301)
    for k in range(0, w, 64):
        dap.line((k, 0, k, h), fill=(138, 114, 100), width=2)
        dap.line((0, k, w, k), fill=(138, 114, 100), width=2)
    dap.rectangle((4, 4, w - 5, h - 5), outline=(132, 108, 94), width=8)
    # Bát giác đen trung tâm (cạnh thẳng nằm ngang như ảnh cuc_tay_1.jpg)
    oct_pts = []
    r_oct = 186
    for i in range(8):
        a = math.radians(22.5 + i * 45.0)
        oct_pts.append((256 + math.cos(a) * r_oct, 256 + math.sin(a) * r_oct))
    dap.polygon(oct_pts, fill=(48, 52, 56), outline=(156, 134, 120))
    # Đường ron đá bên trong bát giác đen
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(oct_pts, fill=255)
    dark_grid = Image.new("RGB", (w, h), (48, 52, 56))
    ddg = _fill_speckled(dark_grid, (50, 54, 58), [-10, -5, 6, 10], count=2000, seed=302)
    for k in range(64, w, 48):
        ddg.line((k, 64, k, h - 64), fill=(30, 33, 36), width=2)
        ddg.line((64, k, w - 64, k), fill=(30, 33, 36), width=2)
    img_ap.paste(dark_grid, (0, 0), mask)
    dap2 = ImageDraw.Draw(img_ap)
    dap2.line(oct_pts + [oct_pts[0]], fill=(166, 144, 128), width=4)
    img_ap.quantize(colors=32).save(specs["apa_chai_plaza"], format="PNG", optimize=True)

    # 4. Ba mặt cột mốc A Pa Chải (240x600 khớp tỷ lệ h:w ~ 2.5 -> Quốc huy tròn hoàn hảo)
    face_specs = [
        ("apc_vn", "VIỆT NAM", "2005", _draw_vn_emblem, False, 311),
        ("apc_la", "LAO PDR", "2005", _draw_la_emblem, False, 312),
        ("apc_cn", "中国", "2005", _draw_cn_emblem, True, 313),
    ]
    for key, title, year, emb_fn, is_cjk, sd in face_specs:
        fw, fh = 240, 600
        imf = Image.new("RGB", (fw, fh), (144, 148, 136))
        df = _fill_speckled(imf, (144, 148, 136), [-26, -14, 10, 22], count=2400, seed=sd)
        emb_fn(df, fw // 2, 138, 44)
        df.text((fw // 2, 272), title, fill=(170, 26, 22), font=_font(38 if is_cjk else 29, bold=True, cjk=is_cjk), anchor="mm")
        df.text((fw // 2, 470), year, fill=(170, 26, 22), font=_font(26, bold=True), anchor="mm")
        imf.quantize(colors=32).save(specs[key], format="PNG", optimize=True)

    # 5. Mặt trước chóp tam giác đá hoa cương Mũi Đôi (theo ảnh cuc_dong_2.jpg)
    mw, mh = 512, 384
    im_md = Image.new("RGB", (mw, mh), (76, 82, 74))
    dmd = _fill_speckled(im_md, (76, 82, 74), [-24, -14, 10, 20, 30], count=3200, seed=401)
    # Căn chữ gọn trong nửa giữa mặt tam giác UV, tránh hẳn gờ vữa chân chóp
    dmd.text((256, 188), "MŨI ĐÔI - HÒN ĐÔI (HÒN ĐẦU)", fill=(242, 204, 62), font=_font(17, bold=True), anchor="mm")
    dmd.text((256, 224), "ĐIỂM CỰC ĐÔNG TRÊN ĐẤT LIỀN", fill=(242, 204, 62), font=_font(20, bold=True), anchor="mm")
    dmd.text((256, 260), "12°39'0\" N · 109°28'0\" E", fill=(242, 204, 62), font=_font(19, bold=True), anchor="mm")
    im_md.quantize(colors=32).save(specs["mui_doi_face"], format="PNG", optimize=True)

    return specs


# ---------------------------------------------------------------------------
# 2. Tiện ích dựng hình bmesh chính xác góc nhìn & vật liệu
# ---------------------------------------------------------------------------

def _map_quad_uv_outside(face, uv_layer, p_origin, dir_u, len_u, dir_v, len_v):
    """Chiếu UV phẳng nhìn từ ngoài vào để chữ KHÔNG BAO GIỜ bị lật gương hay lộn ngược."""
    for lp in face.loops:
        d = lp.vert.co - p_origin
        u = d.dot(dir_u) / max(1e-4, len_u)
        v = d.dot(dir_v) / max(1e-4, len_v)
        lp[uv_layer].uv = (u, v)


def _create_lifted_sail_mesh(name: str, mats: dict, location=(0, 0, 0), parent=None):
    """
    Dựng cánh buồm Mũi Cà Mau trung thực tuyệt đối theo cuc_nam_ship_1.jpg & cuc_nam_ship_3.jpg:
    - Sống trước hướng về mũi tàu (-Y) vút lên thành đỉnh trụ hẹp cắm Quốc kỳ.
    - 4 khối gân ngang nhô ra dọc sống trước.
    - Bờ sau lượn lõm vòm mềm đặc trưng phía đuôi tàu (+Y).
    - Hai mặt bên phải (+X) và trái (-X) tách material UV riêng để chữ 'MŨI CÀ MAU' đọc thuận từ MỌI phía!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    nz = 22
    half_t = 0.022
    # Sườn cong bờ trước y_lead(t) & bờ sau y_trail(t) trong local space (cùng y=-0.16..+0.26, z=0..0.64)
    y_rows_front = []
    y_rows_back = []
    z_max = 0.64
    for iz in range(nz + 1):
        t = iz / nz
        z = t * z_max
        # Bờ trước vươn gần thẳng rồi thon nhẹ lên cột trụ đỉnh
        y_lead = -0.17 + 0.145 * (t ** 1.15)
        if t <= 0.16:
            # Chân buồm thắt cổ chai lượn vòm trên boong (+0.07 -> +0.23)
            u_arc = t / 0.16
            y_trail = 0.08 + 0.16 * (u_arc ** 0.75)
        elif t <= 0.86:
            # Thân buồm thon dốc lên ngọn nhọn (t=0.86)
            u_body = (t - 0.16) / 0.70
            y_trail = 0.24 - 0.215 * (u_body ** 0.90)
        else:
            # Chóp cột thẳng đứng mảnh trên đỉnh cánh buồm
            u_tip = (t - 0.86) / 0.14
            y_trail = 0.025 - 0.018 * u_tip
        y_rows_front.append((y_lead, z))
        y_rows_back.append((y_trail, z))

    # Đỉnh mặt trái (-X) và mặt phải (+X)
    left_lead, left_trail = [], []
    right_lead, right_trail = [], []
    for y_l, z in y_rows_front:
        left_lead.append(bm.verts.new((-half_t, y_l, z)))
        right_lead.append(bm.verts.new((half_t, y_l, z)))
    for y_t, z in y_rows_back:
        left_trail.append(bm.verts.new((-half_t, y_t, z)))
        right_trail.append(bm.verts.new((half_t, y_t, z)))

    y_min_sail, y_max_sail = -0.17, 0.24
    y_span = y_max_sail - y_min_sail

    for iz in range(nz):
        # Mặt phải (+X, slot 0: Starboard — đọc từ trái=mũi(-Y) sang phải=lái(+Y))
        f_r = bm.faces.new((right_lead[iz], right_trail[iz], right_trail[iz + 1], right_lead[iz + 1]))
        f_r.material_index = 0
        for lp in f_r.loops:
            u = (lp.vert.co.y - y_min_sail) / y_span
            v = lp.vert.co.z / z_max
            lp[uv_layer].uv = (u, v)

        # Mặt trái (-X, slot 1: Port — nhìn từ bên trái thì lái(+Y) bên trái u=0, mũi(-Y) bên phải u=1!)
        f_l = bm.faces.new((left_trail[iz], left_lead[iz], left_lead[iz + 1], left_trail[iz + 1]))
        f_l.material_index = 1
        for lp in f_l.loops:
            u = 1.0 - (lp.vert.co.y - y_min_sail) / y_span
            v = lp.vert.co.z / z_max
            lp[uv_layer].uv = (u, v)

        # Viền mép trước & viền mép sau (slot 2: trắng bê tông trơn)
        fe_l = bm.faces.new((left_lead[iz], right_lead[iz], right_lead[iz + 1], left_lead[iz + 1]))
        fe_t = bm.faces.new((right_trail[iz], left_trail[iz], left_trail[iz + 1], right_trail[iz + 1]))
        fe_l.material_index = 2
        fe_t.material_index = 2
        for fe in (fe_l, fe_t):
            for lp in fe.loops:
                lp[uv_layer].uv = (0.05, 0.05)

    # Nắp đáy & chóp đỉnh
    f_bot = bm.faces.new((left_trail[0], right_trail[0], right_lead[0], left_lead[0]))
    f_top = bm.faces.new((left_lead[nz], right_lead[nz], right_trail[nz], left_trail[nz]))
    for fc in (f_bot, f_top):
        fc.material_index = 2
        for lp in fc.loops:
            lp[uv_layer].uv = (0.05, 0.05)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.data.materials.append(mats["sail_starboard"])
    obj.data.materials.append(mats["sail_port"])
    obj.data.materials.append(mats["concrete_white"])
    link_to_parent(obj, parent)
    for p in obj.data.polygons:
        p.use_smooth = False

    # 4 khối gân ngang gọn dọc sống trước buồm (không che chữ 'MŨI CÀ MAU' trên thân buồm)
    for ib, (bz, blen) in enumerate([(0.12, 0.068), (0.24, 0.056), (0.36, 0.046), (0.48, 0.036)]):
        tz = bz / z_max
        y_l = -0.17 + 0.145 * (tz ** 1.15)
        create_crisp_box(f"{name}_Batten_{ib}", (0.054, blen, 0.025), (0.0, y_l + blen * 0.40, bz), mat=mats["concrete_white"], parent=obj)
    return obj


def _create_ca_mau_hull(name: str, mats: dict, location=(0, 0, 0), parent=None):
    """Dựng thân tàu Mũi Cà Mau sơn đỏ viền xanh dương + bậc giật đuôi tàu + ngọn sóng xanh trước mũi."""
    grp = create_empty(name, location=location, parent=parent)
    bm = bmesh.new()
    n_len = 16
    n_prof = 9
    rings = []
    for il in range(n_len + 1):
        t = il / n_len  # 0 tại lái (+0.34) -> 1 tại mũi (-0.42)
        y = 0.34 - t * 0.76
        sheer = 0.11 + 0.145 * (t ** 2.3)
        if t < 0.11:
            sheer -= 0.042 * (1.0 - t / 0.11)  # Bậc hạ đặc trưng ở đuôi lái
        half_w = 0.165 * math.sin((1.0 - t) * (math.pi * 0.5)) ** 0.76
        keel_z = 0.004 + 0.048 * (t ** 3.2)
        row = []
        for ip in range(n_prof):
            s = -1.0 + 2.0 * ip / (n_prof - 1)
            u = abs(s)
            px = s * half_w * (0.20 + 0.80 * math.sin(u * math.pi * 0.5))
            pz = keel_z + (sheer - keel_z) * (u ** 1.35)
            row.append(bm.verts.new((px, y, pz)))
        rings.append(row)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    # Slot 0: Thân đỏ; Slot 1: Viền mạn xanh dương (dải trên cùng của mạn tàu)
    for il in range(n_len):
        for ip in range(n_prof - 1):
            f = bm.faces.new((rings[il][ip], rings[il + 1][ip], rings[il + 1][ip + 1], rings[il][ip + 1]))
            is_trim = (ip == 0 or ip == n_prof - 2)
            f.material_index = 1 if is_trim else 0
            for lp in f.loops:
                lp[uv_layer].uv = (0.5, 0.5)
        f_deck = bm.faces.new((rings[il][0], rings[il][-1], rings[il + 1][-1], rings[il + 1][0]))
        f_deck.material_index = 1
        for lp in f_deck.loops:
            lp[uv_layer].uv = (0.5, 0.5)
    for ip in range(n_prof - 2):
        f_stern = bm.faces.new((rings[0][0], rings[0][ip + 1], rings[0][ip + 2]))
        f_stern.material_index = 0
        for lp in f_stern.loops:
            lp[uv_layer].uv = (0.5, 0.5)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_HullMesh")
    bm.to_mesh(mesh)
    bm.free()
    hull = bpy.data.objects.new(f"{name}_Hull", mesh)
    hull.data.materials.append(mats["wood_red"])
    hull.data.materials.append(mats["hull_blue"])
    link_to_parent(hull, grp)
    apply_weighted_smooth(hull)

    # Sóng biển xanh dương dày khối 3D áp sát trực tiếp hai bên mũi tàu (khớp ảnh cuc_nam_ship_1.jpg, không hở rời)
    for side in (-1, 1):
        bm_w = bmesh.new()
        seg_w = 10
        thick_w = 0.018
        w_in_b, w_out_b, w_in_t, w_out_t = [], [], [], []
        for iw in range(seg_w + 1):
            tw = iw / seg_w
            wy = -0.35 + tw * 0.27
            hull_t = (0.34 - wy) / 0.76
            hw = 0.165 * math.sin((1.0 - max(0.0, min(1.0, hull_t))) * (math.pi * 0.5)) ** 0.76
            # Bám sát vào thân tàu (sâu vào bên trong keel để không bao giờ hở khe trắng)
            wx_base = side * max(0.012, hw * 0.68)
            h_crest = 0.014 + 0.088 * math.sin(tw * math.pi * 0.88)
            w_in_b.append(bm_w.verts.new((wx_base * 0.35, wy, 0.0)))
            w_out_b.append(bm_w.verts.new((wx_base + side * 0.008, wy, 0.0)))
            w_in_t.append(bm_w.verts.new((wx_base * 0.58, wy, h_crest)))
            w_out_t.append(bm_w.verts.new((wx_base + side * thick_w, wy, h_crest)))
        for iw in range(seg_w):
            bm_w.faces.new((w_out_b[iw], w_out_b[iw + 1], w_out_t[iw + 1], w_out_t[iw]))
            bm_w.faces.new((w_in_b[iw + 1], w_in_b[iw], w_in_t[iw], w_in_t[iw + 1]))
            bm_w.faces.new((w_out_t[iw], w_out_t[iw + 1], w_in_t[iw + 1], w_in_t[iw]))
            bm_w.faces.new((w_in_b[iw], w_in_b[iw + 1], w_out_b[iw + 1], w_out_b[iw]))
        bm_w.faces.new((w_in_b[0], w_out_b[0], w_out_t[0], w_in_t[0]))
        bm_w.faces.new((w_out_b[-1], w_in_b[-1], w_in_t[-1], w_out_t[-1]))
        bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
        wm = bpy.data.meshes.new(f"{name}_BowWave_{side}_Mesh")
        bm_w.to_mesh(wm)
        bm_w.free()
        wo = bpy.data.objects.new(f"{name}_BowWave_{side}", wm)
        wo.data.materials.append(mats["hull_blue"])
        link_to_parent(wo, grp)
        apply_weighted_smooth(wo)
        for ir in range(2):
            create_crisp_box(f"{name}_WaveStripe_{side}_{ir}", (0.009, 0.15, 0.008), (side * 0.080, -0.21, 0.052 + ir * 0.019), rotation=(0.08, 0, side * -0.28), mat=mats["foam"], parent=grp)
    return grp


# ---------------------------------------------------------------------------
# 3. Bộ 4 Công Trình Điểm Cực Tổ Quốc High-Detail (Chính xác từng góc ảnh thật)
# ---------------------------------------------------------------------------

def _extreme_mats(mats: dict) -> dict:
    tx = generate_extreme_textures()
    em = dict(mats)
    em.update({
        "hull_blue": make_pbr_mat("MAT_EX_HULL_BLUE", (0.10, 0.34, 0.78, 1.0), roughness=0.42),
        "burgundy_granite": make_pbr_mat("MAT_EX_BURGUNDY", (0.48, 0.12, 0.10, 1.0), roughness=0.38),
        "pink_granite": make_pbr_mat("MAT_EX_PINK_GRANITE", (0.76, 0.65, 0.58, 1.0), roughness=0.62),
        "slate_dark": make_pbr_mat("MAT_EX_SLATE_DARK", (0.20, 0.22, 0.24, 1.0), roughness=0.58),
        "green_granite": make_pbr_mat("MAT_EX_GREEN_GRANITE", (0.56, 0.58, 0.53, 1.0), roughness=0.66),
        "bougainvillea": make_pbr_mat("MAT_EX_FLOWER_PINK", (0.86, 0.16, 0.44, 1.0), roughness=0.62),
        "sail_starboard": make_textured_pbr_mat("MAT_EX_SAIL_STB", tx["sail_starboard"], roughness=0.68),
        "sail_port": make_textured_pbr_mat("MAT_EX_SAIL_PRT", tx["sail_port"], roughness=0.68),
        "gps_body": make_textured_pbr_mat("MAT_EX_GPS_BODY", tx["gps_body"], roughness=0.36),
        "gps_cap": make_textured_pbr_mat("MAT_EX_GPS_CAP", tx["gps_cap"], roughness=0.36),
        "apa_chai_plaza": make_textured_pbr_mat("MAT_EX_APC_PLAZA", tx["apa_chai_plaza"], roughness=0.64),
        "apc_vn": make_textured_pbr_mat("MAT_EX_APC_VN", tx["apc_vn"], roughness=0.64),
        "apc_la": make_textured_pbr_mat("MAT_EX_APC_LA", tx["apc_la"], roughness=0.64),
        "apc_cn": make_textured_pbr_mat("MAT_EX_APC_CN", tx["apc_cn"], roughness=0.64),
        "mui_doi_face": make_textured_pbr_mat("MAT_EX_MD_FACE", tx["mui_doi_face"], roughness=0.72),
        "drum_panel": make_textured_pbr_mat("MAT_EX_DRUM_PANEL", tx["dong_son_drum"], roughness=0.34, metallic=0.78),
    })
    return em


def build_cuc_bac():
    """Điểm Cực Bắc: Cột Cờ Quốc Gia Lũng Cú trên Đỉnh Núi Rồng (khớp ảnh cuc_bac_1..5.jpg)."""
    clear_scene()
    m = _extreme_mats(highdetail_mats())
    root = create_empty("ROOT_CUC_BAC", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    # 1. Núi Rồng đá vôi tai mèo phân tầng + sườn cỏ xanh + mỏm đá Sketchfab CC BY -> ENV_SURROUND
    create_sculpted_rock_mound("LungCuPeakMain", 0.78, 0.64, 0.27, subdivisions=28, noise_scale=2.5, noise_amp=0.16, seed=101, location=(0, 0.02, 0.0), mat=m["leaf_moss"], parent=env, flat_top_ratio=0.42)
    create_sculpted_rock_mound("DragonRidgeKarstL", 0.36, 0.28, 0.22, subdivisions=20, noise_scale=3.2, noise_amp=0.22, seed=102, location=(-0.44, 0.14, 0.0), mat=m["karst"], parent=env)
    create_sculpted_rock_mound("DragonRidgeKarstR", 0.36, 0.28, 0.22, subdivisions=20, noise_scale=3.2, noise_amp=0.22, seed=103, location=(0.44, 0.16, 0.0), mat=m["karst"], parent=env)

    if SF_ROCKS_PACK.exists():
        rk = import_sketchfab_prop(
            SF_ROCKS_PACK, target_max_dim=0.34, target_tris=420,
            include_prefixes=("Rock01",), location=(-0.54, -0.14, 0.03),
            rotation=(0, 0, 0.6), name_prefix="LungCuOutcropA", tex_max_dim=160, parent=env,
        )
        clone_prop_instance(rk, "LungCuOutcropB", location=(0.54, -0.16, 0.02), rotation=(0, 0, -1.3), scale=0.92, parent=env)

    # Bậc thang đá trắng leo sườn núi phía trước-trái (có dầm bê tông đặc bên dưới để không bị hở khe bậc) & Sân đài ngắm cảnh
    create_stepped_stairs("LungCuAccessStairs", 0.22, 0.38, 0.28, steps=10, location=(-0.10, -0.44, 0.04), mat_step=m["concrete_white"], mat_wall=m["stone"], mat_finial=m["gold"], parent=env, with_walls=True)
    create_crisp_box("LungCuStairCoreRamp", (0.185, 0.40, 0.14), (-0.10, -0.44, 0.115), rotation=(math.radians(33), 0, 0), mat=m["stone_dark"], parent=env)
    create_crisp_box("ViewingCantileverDeck", (0.28, 0.24, 0.036), (0.36, -0.26, 0.31), rotation=(0, 0, math.radians(-22)), mat=m["concrete_white"], parent=env)
    create_crisp_box("ViewingDeckRailF", (0.28, 0.016, 0.055), (0.39, -0.36, 0.35), rotation=(0, 0, math.radians(-22)), mat=m["stone"], parent=env)
    create_crisp_box("ViewingDeckRailR", (0.016, 0.24, 0.055), (0.48, -0.22, 0.35), rotation=(0, 0, math.radians(-22)), mat=m["stone"], parent=env)

    for tx, ty, tz, sd in [(-0.56, 0.34, 0.06, 11), (0.58, 0.34, 0.06, 12), (-0.54, -0.32, 0.03, 13), (0.54, -0.36, 0.03, 14)]:
        create_detailed_tree(f"LungCuMountainTree_{sd}", 0.19, 0.085, (tx, ty, tz), m["wood_dark"], m["leaf"], parent=env, seed=sd)

    # 2. Tường thành Bát Giác + 8 Phù điêu đá xanh + 8 trụ lan can sân đỉnh -> CORE_MAIN
    create_cylinder("OctFortressWall", 0.43, 0.415, 0.15, 8, (0, 0.04, 0.265), rotation=(0, 0, math.pi / 8.0), mat=m["ashlar"], parent=core, bevel=0.005)
    for i in range(8):
        ang = math.radians(i * 45.0)
        # 8 tấm phù điêu đá xanh chìm trên thành tường bát giác
        px = math.sin(ang) * 0.388
        py = 0.04 - math.cos(ang) * 0.388
        create_crisp_box(f"StoneReliefFrame_{i}", (0.19, 0.022, 0.095), (px, py, 0.27), rotation=(0, 0, ang), mat=m["stone_dark"], parent=core)
        create_crisp_box(f"StoneReliefPanel_{i}", (0.16, 0.026, 0.072), (px, py, 0.27), rotation=(0, 0, ang), mat=m["stone"], parent=core)

    # Lan can đá bát giác bao sân đỉnh (hở nhịp hướng -Y để nối lối lên cầu thang)
    create_cylinder("SummitCourtyardSlab", 0.425, 0.425, 0.026, 8, (0, 0.04, 0.345), rotation=(0, 0, math.pi / 8.0), mat=m["concrete_white"], parent=core, bevel=0.003)
    for i in range(8):
        ang = math.radians(i * 45.0 + 22.5)
        px = math.cos(ang) * 0.395
        py = 0.04 + math.sin(ang) * 0.395
        create_crisp_box(f"CourtPost_{i}", (0.032, 0.032, 0.068), (px, py, 0.388), mat=m["concrete_white"], parent=core)
        if i % 2 == 0:
            create_cylinder(f"CourtLamp_{i}", 0.016, 0.016, 0.024, 8, (px, py, 0.432), mat=m["led_warm"], parent=core, bevel=0.0)
        ang_next = math.radians((i + 1) * 45.0 + 22.5)
        mid_ang = (ang + ang_next) * 0.5
        # Chừa đoạn phía -Y (-90 deg) mở xuống cầu thang
        deg_m = (math.degrees(mid_ang)) % 360.0
        if not (250.0 < deg_m < 290.0):
            nx = math.cos(ang_next) * 0.395
            ny = 0.04 + math.sin(ang_next) * 0.395
            create_crisp_box(f"CourtRail_{i}", (0.28, 0.018, 0.042), ((px + nx) * 0.5, (py + ny) * 0.5, 0.378), rotation=(0, 0, math.atan2(ny - py, nx - px)), mat=m["stone"], parent=core)

    # 3 bậc cấp bát giác đồng tâm dẫn vào bệ tháp
    for is_idx, (rr, hh, zz) in enumerate([(0.335, 0.026, 0.365), (0.295, 0.026, 0.391), (0.255, 0.026, 0.417)]):
        create_cylinder(f"OctStep_{is_idx}", rr, rr, hh, 8, (0, 0.04, zz), rotation=(0, 0, math.pi / 8.0), mat=m["stone_dark"] if is_idx % 2 == 0 else m["stone"], parent=core, bevel=0.002)

    # Bệ tháp vát bát giác + 2 viền chỉ đỏ son đặc trưng (đúng ảnh cuc_bac_4.jpg!) + cửa vòm vào tháp
    create_cylinder("PedestalRedBaseTrim", 0.232, 0.228, 0.016, 8, (0, 0.04, 0.436), rotation=(0, 0, math.pi / 8.0), mat=m["wood_red"], parent=core, bevel=0.0)
    create_cylinder("TowerSlopedFrustum", 0.224, 0.122, 0.145, 8, (0, 0.04, 0.515), rotation=(0, 0, math.pi / 8.0), mat=m["ashlar"], parent=core, bevel=0.004)
    create_cylinder("PedestalRedTopTrim", 0.128, 0.124, 0.015, 8, (0, 0.04, 0.592), rotation=(0, 0, math.pi / 8.0), mat=m["wood_red"], parent=core, bevel=0.0)
    create_crisp_box("TowerEntranceVoid", (0.046, 0.036, 0.088), (0, -0.145, 0.482), rotation=(math.radians(24), 0, 0), mat=m["dark_void"], parent=core)

    # Tầng Trống Đồng Đỏ + 8 Mặt Trống Đồng Đông Sơn
    create_cylinder("DrumRingBand", 0.118, 0.114, 0.095, 8, (0, 0.04, 0.646), rotation=(0, 0, math.pi / 8.0), mat=m["wood_red"], parent=core, bevel=0.003)
    for i in range(8):
        ang = math.radians(i * 45.0)
        rx = math.sin(ang) * 0.112
        ry = 0.04 - math.cos(ang) * 0.112
        create_uv_disc(f"DrumMedallion_{i}", 0.036, 0.014, 16, (rx, ry, 0.646), rotation=(math.pi * 0.5, 0, ang), mat=m["drum_panel"], parent=core)

    # Thân tháp bát giác thanh thoát + 4 rãnh cửa sổ đứng 4 tầng
    create_cylinder("TowerShaft", 0.092, 0.078, 0.52, 8, (0, 0.04, 0.95), rotation=(0, 0, math.pi / 8.0), mat=m["concrete_white"], parent=core, bevel=0.004)
    for ang_deg in (0, 90, 180, 270):
        ang = math.radians(ang_deg)
        sx = math.sin(ang) * 0.079
        sy = 0.04 - math.cos(ang) * 0.079
        # Khe rãnh cửa sổ thẳng đứng dài & 4 ô cửa sổ tối bên trong
        create_crisp_box(f"ShaftChannel_{ang_deg}", (0.030, 0.014, 0.41), (sx, sy, 0.95), rotation=(0, 0, ang), mat=m["stone"], parent=core)
        for z_slit in (0.78, 0.89, 1.00, 1.11):
            create_crisp_box(f"WinSlit_{ang_deg}_{z_slit:.2f}", (0.020, 0.018, 0.068), (sx, sy, z_slit), rotation=(0, 0, ang), mat=m["dark_void"], parent=core)

    # Đài vọng cảnh đỉnh tháp & Cán cờ inox mảnh + Quốc kỳ 54m2
    create_cylinder("TopDeckSlab", 0.132, 0.125, 0.026, 16, (0, 0.04, 1.222), mat=m["concrete_white"], parent=core, bevel=0.003)
    create_cylinder("TopRailRing", 0.126, 0.126, 0.009, 18, (0, 0.04, 1.285), mat=m["steel"], parent=core, bevel=0.0)
    for ip in range(12):
        pa = ip * 2.0 * math.pi / 12.0
        create_cylinder(f"TopRailPost_{ip}", 0.004, 0.004, 0.052, 6, (math.cos(pa) * 0.123, 0.04 + math.sin(pa) * 0.123, 1.26), mat=m["steel"], parent=core, bevel=0.0)

    create_cylinder("FlagMastPlinth", 0.032, 0.026, 0.045, 8, (0, 0.04, 1.255), mat=m["wood_red"], parent=core, bevel=0.002)
    create_cylinder("FlagPole", 0.009, 0.006, 0.34, 8, (0, 0.04, 1.44), mat=m["steel"], parent=core, bevel=0.0)
    create_cylinder("PoleFinial", 0.013, 0.004, 0.022, 8, (0, 0.04, 1.615), mat=m["gold"], parent=core, bevel=0.0)
    create_waving_flag("VietnamFlag", 0.34, 0.226, location=(0.008, 0.04, 1.48), mat=m["flag_vn"], parent=core)

    export_highdetail_glb(OUT_SPECIALS / "cuc_bac.glb")


def build_cuc_nam():
    """Điểm Cực Nam: Biểu tượng Con Tàu Mũi Cà Mau + Mốc GPS 0001 + Rừng Đước (cuc_nam_ship_1/3 & gps_1)."""
    clear_scene()
    m = _extreme_mats(highdetail_mats())
    root = create_empty("ROOT_CUC_NAM", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    # 1. Biển Tây gợn sóng, kè chắn sóng & Rừng Đước ngập mặn Sketchfab CC BY ở bờ sau -> ENV_SURROUND
    create_sculpted_wave_sea("WestSeaWaves", 1.60, 1.32, thickness=0.026, seg_x=28, seg_y=22, amp=0.007, mat=m["water_sea"], parent=env)
    create_sculpted_rock_mound("AlluvialShore", 0.72, 0.38, 0.065, subdivisions=22, noise_scale=2.2, noise_amp=0.14, seed=11, location=(0.0, 0.36, 0.010), mat=m["granite_warm"], parent=env, flat_top_ratio=0.55)
    create_crisp_box("PromenadeSeawall", (1.46, 0.036, 0.055), (0, 0.14, 0.048), mat=m["stone_dark"], parent=env)

    # Cây Đước thật rễ chống Sketchfab CC BY dọc bãi bồi sau + 4 Đèn quảng trường cổ điển
    if SF_MANGROVE.exists():
        mg = import_sketchfab_prop(
            SF_MANGROVE, target_max_dim=0.38, target_tris=1050,
            drop_prefixes=("Object_8",),
            location=(-0.54, 0.44, 0.032), rotation=(0, 0, 0.4),
            name_prefix="MangroveA", tex_max_dim=160, parent=env,
        )
        clone_prop_instance(mg, "MangroveB", location=(-0.22, 0.48, 0.036), rotation=(0, 0, 1.9), scale=1.08, parent=env)
        clone_prop_instance(mg, "MangroveC", location=(0.18, 0.48, 0.036), rotation=(0, 0, -1.2), scale=1.02, parent=env)
        clone_prop_instance(mg, "MangroveD", location=(0.54, 0.44, 0.032), rotation=(0, 0, 2.5), scale=0.95, parent=env)
    else:
        for tx, ty, sd in [(-0.52, 0.44, 11), (0.52, 0.44, 12)]:
            create_detailed_tree(f"MangroveFallback_{sd}", 0.24, 0.11, (tx, ty, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=sd)

    for idx, (lx, ly) in enumerate([(-0.54, -0.24), (-0.42, 0.16), (0.44, 0.18), (0.55, -0.10)]):
        create_cylinder(f"LampPostPole_{idx}", 0.008, 0.006, 0.22, 8, (lx, ly, 0.14), mat=m["stone_dark"], parent=env, bevel=0.0)
        create_cylinder(f"LampPostGlobe_{idx}", 0.016, 0.016, 0.022, 8, (lx, ly, 0.258), mat=m["led_warm"], parent=env, bevel=0.0)

    # 2. Sân tròn giật cấp đá đen/xám + Bồn hoa tường đá + Con Tàu Mũi Cà Mau + Mốc GPS 0001 -> CORE_MAIN
    # Tầng quảng trường ngoài + 3 bậc đá đen mặt trước (match ảnh cuc_nam_ship_1.jpg)
    create_cylinder("OuterPlazaDisc", 0.57, 0.57, 0.036, 32, (0, -0.02, 0.034), mat=m["concrete_white"], parent=core, bevel=0.003)
    for ib, (rr, zz) in enumerate([(0.62, 0.020), (0.60, 0.028), (0.58, 0.036)]):
        create_cylinder(f"OuterBlackStep_{ib}", rr, rr, 0.016, 32, (0, -0.02, zz), mat=m["slate_dark"], parent=core, bevel=0.0)

    # Bệ tròn Con Tàu bên trái-giữa + Bậc đá đen trái + Bồn hoa đá xanh phải + bụi hoa giấy đỏ hồng
    ship_cx, ship_cy = -0.10, 0.04
    create_cylinder("InnerShipBase", 0.36, 0.36, 0.072, 28, (ship_cx, ship_cy, 0.082), mat=m["concrete_white"], parent=core, bevel=0.004)
    for ib, (rr, zz) in enumerate([(0.44, 0.056), (0.41, 0.070), (0.385, 0.084)]):
        create_cylinder(f"InnerBlackStep_{ib}", rr, rr, 0.018, 28, (ship_cx, ship_cy, zz), mat=m["slate_dark"], parent=core, bevel=0.0)
    # Bồn hoa viền đá xám xanh nửa vòng tròn phía trước-phải bệ tàu
    for ip in range(9):
        ang = math.radians(-115 + ip * 22)
        px = ship_cx + math.cos(ang) * 0.365
        py = ship_cy + math.sin(ang) * 0.365
        create_crisp_box(f"PlanterCurb_{ip}", (0.145, 0.048, 0.078), (px, py, 0.088), rotation=(0, 0, ang + math.pi * 0.5), mat=m["stone_dark"], parent=core)
        create_cylinder(f"PlanterHedge_{ip}", 0.038, 0.032, 0.046, 8, (px, py, 0.138), mat=m["leaf"], parent=core, bevel=0.0)
        if ip % 2 == 0:
            create_cylinder(f"PlanterFlower_{ip}", 0.018, 0.015, 0.022, 6, (px, py, 0.162), mat=m["bougainvillea"], parent=core, bevel=0.0)

    # Biểu tượng Con Tàu Mũi Cà Mau xoay góc -58° (mũi vươn sang trái-trước, cánh buồm đọc trọn 'MŨI CÀ MAU' từ cả front & iso34!)
    ship_grp = create_empty("ConTauMuiCaMau", location=(ship_cx, ship_cy, 0.116), parent=core)
    ship_grp.rotation_euler = (0, 0, math.radians(-58))
    _create_ca_mau_hull("MuiCaMauHull", m, location=(0, 0, 0), parent=ship_grp)
    _create_lifted_sail_mesh("MuiCaMauSail", m, location=(0, 0.04, 0.08), parent=ship_grp)
    # Cột cờ vươn THẲNG từ đỉnh chóp buồm + Lá cờ đỏ sao vàng bay về phía đuôi tàu!
    create_cylinder("SailSpireFlagpole", 0.008, 0.005, 0.24, 8, (0.0, 0.035, 0.83), mat=m["steel"], parent=ship_grp, bevel=0.0)
    create_waving_flag("VietnamFlag", 0.26, 0.173, location=(0.005, 0.035, 0.86), mat=m["flag_vn"], parent=ship_grp)

    # Mốc Tọa Độ Quốc Gia GPS 0001 đá granite đỏ burgundy (góc trước-phải quảng trường, khớp ảnh cuc_nam_gps_1..3.jpg)
    gx, gy = 0.39, -0.25
    create_crisp_box("GpsStep0", (0.24, 0.24, 0.024), (gx, gy, 0.064), mat=m["stone"], parent=core)
    create_crisp_box("GpsStep1", (0.19, 0.19, 0.024), (gx, gy, 0.088), mat=m["concrete_white"], parent=core)
    # Khối đá đỏ vuông + chữ vàng 4 mặt
    create_uv_box("GpsRedBody", (0.135, 0.135, 0.130), (gx, gy, 0.165), mat=m["gps_body"], parent=core)
    # Cổ đá xám thắt eo
    create_crisp_box("GpsGreyNeck", (0.105, 0.105, 0.032), (gx, gy, 0.245), mat=m["stone"], parent=core)
    # Mũ loe hình thang ngược "ĐẤT MŨI CÀ MAU"
    bm_cap = bmesh.new()
    bw, tw, bh = 0.060, 0.082, 0.048
    vb = [bm_cap.verts.new((-bw, -bw, 0)), bm_cap.verts.new((bw, -bw, 0)), bm_cap.verts.new((bw, bw, 0)), bm_cap.verts.new((-bw, bw, 0))]
    vt = [bm_cap.verts.new((-tw, -tw, bh)), bm_cap.verts.new((tw, -tw, bh)), bm_cap.verts.new((tw, tw, bh)), bm_cap.verts.new((-tw, tw, bh))]
    uv_c = bm_cap.loops.layers.uv.new("UVMap")
    for idx in range(4):
        n_idx = (idx + 1) % 4
        ff = bm_cap.faces.new((vb[idx], vb[n_idx], vt[n_idx], vt[idx]))
        ff.material_index = 0 if idx == 0 else 1
        ff.normal_update()
        dir_r = Vector((0, 0, 1)).cross(ff.normal).normalized()
        dir_u = ff.normal.cross(dir_r).normalized()
        # Tính gốc bottom-left
        c_mid = (vb[idx].co + vb[n_idx].co) * 0.5
        orig = c_mid - dir_r * tw
        _map_quad_uv_outside(ff, uv_c, orig, dir_r, tw * 2.0, dir_u, bh)
    bm_cap.faces.new(vt).material_index = 2
    bm_cap.faces.new(list(reversed(vb))).material_index = 2
    bmesh.ops.recalc_face_normals(bm_cap, faces=bm_cap.faces)
    cm = bpy.data.meshes.new("GpsRedCap_Mesh")
    bm_cap.to_mesh(cm)
    bm_cap.free()
    co = bpy.data.objects.new("GpsRedCap", cm)
    co.location = (gx, gy, 0.261)
    co.data.materials.append(m["gps_cap"])
    co.data.materials.append(m["burgundy_granite"])
    co.data.materials.append(m["concrete_white"])
    link_to_parent(co, core)

    export_highdetail_glb(OUT_SPECIALS / "cuc_nam.glb")


def build_cuc_tay():
    """Điểm Cực Tây: Cột Mốc Số 0 A Pa Chải trên Đỉnh Khoan La San (khớp ảnh cuc_tay_1.jpg, 2.png, 5.jpg)."""
    clear_scene()
    m = _extreme_mats(highdetail_mats())
    root = create_empty("ROOT_CUC_TAY", (0, 0, 0))
    core = create_empty("CORE_MAIN", (0, 0, 0), parent=root)
    env = create_empty("ENV_SURROUND", (0, 0, 0), parent=root)

    # 1. Đỉnh núi Khoan La San dốc hiểm trở + bậc thang leo đỉnh phía trái-trước + mỏm đá Sketchfab -> ENV_SURROUND
    create_sculpted_rock_mound("KhoanLaSanSlope", 0.78, 0.64, 0.26, subdivisions=28, noise_scale=2.6, noise_amp=0.16, seed=201, location=(-0.02, 0.04, 0.0), mat=m["leaf_moss"], parent=env, flat_top_ratio=0.42)
    create_sculpted_rock_mound("KhoanLaSanCliffL", 0.36, 0.30, 0.22, subdivisions=20, noise_scale=3.0, noise_amp=0.22, seed=202, location=(-0.48, -0.02, 0.0), mat=m["karst"], parent=env)
    create_sculpted_rock_mound("KhoanLaSanCliffR", 0.36, 0.30, 0.24, subdivisions=20, noise_scale=3.0, noise_amp=0.22, seed=203, location=(0.48, 0.14, 0.0), mat=m["karst"], parent=env)

    if SF_ROCKS_PACK.exists():
        rk = import_sketchfab_prop(
            SF_ROCKS_PACK, target_max_dim=0.34, target_tris=420,
            include_prefixes=("Rock01",), location=(-0.54, 0.26, 0.04),
            rotation=(0.1, 0, 0.4), name_prefix="KhoanLaSanRockA", tex_max_dim=160, parent=env,
        )
        clone_prop_instance(rk, "KhoanLaSanRockB", location=(0.54, -0.18, 0.02), rotation=(0, -0.1, -1.6), scale=0.90, parent=env)
        clone_prop_instance(rk, "KhoanLaSanRockC", location=(0.48, 0.38, 0.04), rotation=(0, 0.1, 2.2), scale=0.85, parent=env)

    # Cầu thang bê tông dốc bên trái-trước dẫn lên sân vuông (match cuc_tay_1.jpg góc dưới trái!)
    create_stepped_stairs("TrekkerMountainStairs", 0.20, 0.32, 0.22, steps=8, location=(-0.22, -0.49, 0.04), mat_step=m["stone"], mat_wall=m["stone_dark"], parent=env, with_walls=True)

    # Bụi cỏ núi cao & cây thông thưa dọc sườn (tuyệt đối không chặn tầm nhìn mây núi quanh sân!)
    for tx, ty, tz, sd in [(-0.56, -0.24, 0.02, 21), (-0.54, 0.38, 0.06, 22), (0.56, 0.36, 0.06, 23), (0.56, -0.28, 0.02, 24)]:
        create_detailed_tree(f"ApachaiShrub_{sd}", 0.14, 0.075, (tx, ty, tz), m["wood_dark"], m["leaf_moss"], parent=env, seed=sd)

    # 2. Nền đá & Sân Vuông Mở HOÀN TOÀN KHÔNG LAN CAN (bát giác đen nằm gọn trên gạch granite hồng) -> CORE_MAIN
    create_crisp_box("SummitRetainingBase", (0.94, 0.90, 0.16), (0, 0.04, 0.175), mat=m["ashlar"], parent=core)
    create_uv_box("ApachaiTerraceTop", (0.96, 0.92, 0.036), (0, 0.04, 0.268), mat=m["apa_chai_plaza"], parent=core)

    # Đế tam giác vát góc 6 cạnh + vai vát 45° bằng đá granite hồng ấm (match cuc_tay_1.jpg & 5.jpg!)
    ped_cx, ped_cy, ped_z0 = 0.0, 0.04, 0.286
    bm_p = bmesh.new()
    # Đế 6 cạnh (3 cạnh chính quay ra -Y, +120°, +240° và 3 cạnh vát ngắn ở 3 đỉnh)
    outer_r = 0.215
    shoulder_r = 0.180
    chamfer = math.radians(13.0)
    angles = []
    for k in range(3):
        vert_ang = math.radians(90.0 + k * 120.0)  # Đỉnh tam giác tại +Y, -150°, -30° -> 3 mặt tại -Y, +150°, +30°!
        angles.append(vert_ang - chamfer)
        angles.append(vert_ang + chamfer)
    v_bot = [bm_p.verts.new((ped_cx + math.cos(a) * outer_r, ped_cy + math.sin(a) * outer_r, ped_z0)) for a in angles]
    v_mid = [bm_p.verts.new((ped_cx + math.cos(a) * outer_r, ped_cy + math.sin(a) * outer_r, ped_z0 + 0.068)) for a in angles]
    v_top = [bm_p.verts.new((ped_cx + math.cos(a) * shoulder_r, ped_cy + math.sin(a) * shoulder_r, ped_z0 + 0.105)) for a in angles]
    for i in range(6):
        ni = (i + 1) % 6
        bm_p.faces.new((v_bot[i], v_bot[ni], v_mid[ni], v_mid[i]))
        bm_p.faces.new((v_mid[i], v_mid[ni], v_top[ni], v_top[i]))
    bm_p.faces.new(v_top)
    bm_p.faces.new(list(reversed(v_bot)))
    bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
    pm = bpy.data.meshes.new("TriChamferPedestal_Mesh")
    bm_p.to_mesh(pm)
    bm_p.free()
    po = bpy.data.objects.new("TriChamferPedestal", pm)
    po.data.materials.append(m["pink_granite"])
    link_to_parent(po, core)

    # Cột Mốc Số 0 Lăng Trụ Tam Giác Đều Đá Granite Xám-Xanh (3 mặt gắn UV Quốc huy + chữ Việt / Lào / Trung Quốc 2005!)
    col_z0 = ped_z0 + 0.105
    col_h = 0.61
    cap_h = 0.048
    r_col_bot = 0.132
    r_col_top = 0.118
    bm_ob = bmesh.new()
    uv_ob = bm_ob.loops.layers.uv.new("UVMap")
    tri_angs = [math.radians(-150.0), math.radians(-30.0), math.radians(90.0)]  # Mặt 0 (-Y: đáy [0..1]), Mặt 1 (30°: [1..2]), Mặt 2 (150°: [2..0])
    vb = [bm_ob.verts.new((ped_cx + math.cos(a) * r_col_bot, ped_cy + math.sin(a) * r_col_bot, col_z0)) for a in tri_angs]
    vt = [bm_ob.verts.new((ped_cx + math.cos(a) * r_col_top, ped_cy + math.sin(a) * r_col_top, col_z0 + col_h)) for a in tri_angs]
    apex = bm_ob.verts.new((ped_cx, ped_cy, col_z0 + col_h + cap_h))

    face_pairs = [
        (0, 1, 0),  # Mặt 0 (quay thẳng -Y): Việt Nam
        (1, 2, 2),  # Mặt 2 (quay +X/+Y): Trung Quốc
        (2, 0, 1),  # Mặt 1 (quay -X/+Y): Lào
    ]
    for i0, i1, mat_slot in face_pairs:
        ff = bm_ob.faces.new((vb[i0], vb[i1], vt[i1], vt[i0]))
        ff.material_index = mat_slot
        ff.normal_update()
        # Chiếu UV chuẩn ngoài nhìn vào (mép i0 là bên trái -> i1 là bên phải)
        for lp in ff.loops:
            if lp.vert in (vb[i0], vt[i0]):
                u = 0.0
            else:
                u = 1.0
            v = 0.0 if lp.vert in (vb[i0], vb[i1]) else 1.0
            lp[uv_ob].uv = (u, v)
        fc = bm_ob.faces.new((vt[i0], vt[i1], apex))
        fc.material_index = 3
        for lp in fc.loops:
            lp[uv_ob].uv = (0.5, 0.5)

    bm_ob.faces.new(list(reversed(vb))).material_index = 3
    bmesh.ops.recalc_face_normals(bm_ob, faces=bm_ob.faces)
    om = bpy.data.meshes.new("ApaChaiObelisk_Mesh")
    bm_ob.to_mesh(om)
    bm_ob.free()
    oo = bpy.data.objects.new("ApaChaiObelisk", om)
    oo.data.materials.append(m["apc_vn"])
    oo.data.materials.append(m["apc_la"])
    oo.data.materials.append(m["apc_cn"])
    oo.data.materials.append(m["green_granite"])
    link_to_parent(oo, core)

    # Cán cờ inox mảnh đứng góc sau-phải sân gạch, hoàn toàn không che 3 mặt cột mốc
    create_cylinder("FlagPole", 0.009, 0.006, 0.52, 8, (0.31, 0.32, 0.54), mat=m["steel"], parent=core, bevel=0.0)
    create_waving_flag("VietnamFlag", 0.28, 0.186, location=(0.318, 0.32, 0.70), mat=m["flag_vn"], parent=core)

    export_highdetail_glb(OUT_SPECIALS / "cuc_tay.glb")


def build_cuc_dong():
    """Cảnh dựng lại theo ảnh thật (22/12/2026) nằm ở build_statue_scenes.py; bản cũ lưu ở archive/2026-12-22-9-khoi-nui-da-cu/."""
    import build_statue_scenes
    return build_statue_scenes.build_cuc_dong()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Build 4 High-Detail Extreme Points matched to real photos")
    parser.add_argument("--only", default="", help="Comma-separated IDs (cuc_bac,cuc_nam,cuc_tay,cuc_dong)")
    args = parser.parse_args(argv)
    only = {s.strip() for s in args.only.split(",") if s.strip()}

    generate_extreme_textures(force=True)
    builders = [
        ("cuc_bac", build_cuc_bac),
        ("cuc_nam", build_cuc_nam),
        ("cuc_tay", build_cuc_tay),
        ("cuc_dong", build_cuc_dong),
    ]
    built = []
    for bid, fn in builders:
        if only and bid not in only:
            continue
        fn()
        built.append(bid)
    print(f"[build_extreme_points_hd] Hoàn tất xuất {len(built)} Điểm Cực: {', '.join(built)}")


if __name__ == "__main__":
    main()
