"""
Thư viện High-Detail dùng chung (tiêu chuẩn >= Đợt 1 Chùa Cầu / Chợ Bến Thành / Sketchfab CC BY)
cho nâng cấp các đợt mô hình kiến trúc thật Việt Nam Du Ký AR:

- import_sketchfab_prop(): Import mô hình Sketchfab CC BY sạch transform (tháo wrapper Sketchfab_model
  về +Z trước khi đo/decimate), loại bỏ backdrop studio nếu có, hàn đỉnh/giảm lưới COLLAPSE chuẩn xác,
  đổi ảnh 8-bit 1-kênh -> RGBA, ép tên vật liệu sang tiền tố `MAT_SF_*` và căn đáy Z = 0.
- create_sculpted_rock_mound(), create_sculpted_wave_sea(), create_karst_cavern_shell(),
  create_stalagmite_cluster(): Lưới điêu khắc hữu cơ (bmesh + mathutils.noise + WeightedNormal).
- create_ribbed_vn_roof(), create_turned_balustrade(), create_detailed_tree(),
  create_curved_airport_terminal(): Kiến trúc mái ngói âm dương 3D nổi rãnh, con tiện đá tiện tròn,
  nhà ga 4 kiến trúc thật (Nội Bài · Đà Nẵng · Cam Ranh Tổ Yến · Tân Sơn Nhất dàn cột Y).
- generate_highdetail_textures() & highdetail_mats(): Texture PBR 512x512 sắc nét.
"""
from __future__ import annotations

import math
import os
import random
import re
import subprocess
from pathlib import Path

try:
    import bmesh
    import bpy
    from mathutils import Euler, Matrix, Vector, noise
    HAS_BPY = True
except ImportError:
    bmesh = bpy = Euler = Matrix = Vector = noise = None  # type: ignore
    HAS_BPY = False

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    Image = ImageDraw = ImageFont = None  # type: ignore
    HAS_PIL = False

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parent.parent
TMP_TEX_DIR = REPO_ROOT / "art" / "tmp_tex"
SKETCHFAB_DIR = REPO_ROOT / "art" / "imports" / "sketchfab"
OUT_LANDMARKS = REPO_ROOT / "public" / "models" / "landmarks"
OUT_SPECIALS = REPO_ROOT / "public" / "models" / "specials"

if str(THIS_DIR) not in os.sys.path:
    os.sys.path.insert(0, str(THIS_DIR))

if HAS_BPY:
    from kitbash_vn_arch import (  # noqa: E402
        create_crisp_arched_wall,
        create_crisp_box,
        create_curved_lotus_petal,
        create_stepped_stairs,
        create_straight_hip_roof,
        create_uv_box,
        create_vn_curved_roof,
        create_waving_flag,
        make_textured_pbr_mat,
    )
    from kitbash_vn_regions import export_clean_glb, snap_scene_above_ground  # noqa: E402
    from lib_diorama import (  # noqa: E402
        clear_scene,
        create_box,
        create_cylinder,
        create_empty,
        create_torus_ring,
        link_to_parent,
        make_pbr_mat,
    )


def _pick_font(size: int, bold: bool = True):
    candidates = [
        REPO_ROOT / "art" / "fonts" / ("BeVietnamPro-Bold.ttf" if bold else "BeVietnamPro-SemiBold.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"),
    ]
    for fp in candidates:
        if fp.exists():
            try:
                return ImageFont.truetype(str(fp), size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def apply_weighted_smooth(obj):
    if not obj or obj.type != "MESH" or not obj.data:
        return
    for p in obj.data.polygons:
        p.use_smooth = True
    try:
        mod = obj.modifiers.new("HD_WeightedNormal", type="WEIGHTED_NORMAL")
        mod.keep_sharp = True
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    except Exception:
        pass


def _count_tris(obj) -> int:
    return sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)


# ---------------------------------------------------------------------------
# 1. Texture PBR độ phân giải cao (512x512 & Biển hiệu 512x160)
# ---------------------------------------------------------------------------

def _make_brick_or_stone_tex(out_path: Path, base_rgb, mortar_rgb, rows=12, cols=8, moss=False, seed=1):
    w = h = 512
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), mortar_rgb)
    draw = ImageDraw.Draw(img)
    rh = h // rows
    cw = w // cols
    for r in range(rows):
        offset = (cw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols + 1):
            x0 = c * cw + offset + 3
            y0 = r * rh + 3
            x1 = x0 + cw - 6
            y1 = y0 + rh - 6
            dr = rng.randint(-18, 16)
            col = tuple(max(10, min(245, ch + dr)) for ch in base_rgb)
            if moss and rng.random() < 0.24:
                col = (int(col[0] * 0.65 + 32), int(col[1] * 0.72 + 44), int(col[2] * 0.58 + 20))
            draw.rectangle((x0, y0, x1, y1), fill=col)
            draw.line((x0, y0, x1, y0), fill=tuple(min(255, v + 14) for v in col), width=2)
    img.save(out_path, format="PNG")


def _make_granite_tex(out_path: Path, base_rgb=(156, 146, 132), seed=9):
    w = h = 512
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), base_rgb)
    draw = ImageDraw.Draw(img)
    for _ in range(3800):
        x = rng.randint(0, w - 3)
        y = rng.randint(0, h - 3)
        sz = rng.randint(1, 3)
        delta = rng.choice([-32, -20, -10, 14, 24])
        col = tuple(max(15, min(245, c + delta)) for c in base_rgb)
        draw.rectangle((x, y, x + sz, y + sz), fill=col)
    img.save(out_path, format="PNG")


def _make_karst_limestone_tex(out_path: Path, seed=53):
    """Vân đá vôi karst phân tầng tự nhiên 256px mịn (không lộ ô vuông pixel)."""
    from PIL import ImageFilter
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (96, 98, 96))
    draw = ImageDraw.Draw(img)
    for y in range(0, h, 6):
        tone = rng.randint(-12, 12)
        col = (max(48, 94 + tone), max(50, 96 + tone), max(48, 94 + tone))
        draw.rectangle((0, y, w, y + 6), fill=col)
    for _ in range(60):
        y0 = rng.randint(0, h - 1)
        x0 = rng.randint(0, w - 50)
        x1 = min(w - 1, x0 + rng.randint(25, 95))
        d = rng.choice([-24, -16, 12, 18])
        draw.line((x0, y0, x1, y0 + rng.randint(-2, 2)), fill=(96 + d, 98 + d, 95 + d), width=2)
    for _ in range(900):
        x = rng.randint(0, w - 3)
        y = rng.randint(0, h - 3)
        sz = rng.randint(2, 4)
        d = rng.choice([-18, -10, 10, 16])
        if rng.random() < 0.08:
            c = (max(35, 58 + d), max(52, 82 + d), max(35, 50 + d))
        else:
            c = (max(35, 96 + d), max(35, 98 + d), max(35, 94 + d))
        draw.rectangle((x, y, x + sz, y + sz), fill=c)
    img = img.filter(ImageFilter.GaussianBlur(radius=1.0))
    img.quantize(colors=20).save(out_path, format="PNG", optimize=True)


def _make_mossy_jungle_tex(out_path: Path, seed=67):
    """Tán rừng nhiệt đới & rêu núi đá vôi 256px mịn tự nhiên."""
    from PIL import ImageFilter
    w = h = 256
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (46, 88, 36))
    draw = ImageDraw.Draw(img)
    for _ in range(1100):
        x = rng.randint(0, w - 7)
        y = rng.randint(0, h - 7)
        sz = rng.randint(4, 8)
        palette = rng.choice([
            (32, 68, 24),
            (44, 86, 34),
            (58, 106, 42),
            (72, 120, 48),
            (38, 72, 30),
        ])
        draw.ellipse((x, y, x + sz, y + sz), fill=palette)
    img = img.filter(ImageFilter.GaussianBlur(radius=0.9))
    img.quantize(colors=20).save(out_path, format="PNG", optimize=True)


def _make_runway_hd_tex(out_path: Path):
    w = h = 512
    img = Image.new("RGB", (w, h), (58, 63, 70))
    draw = ImageDraw.Draw(img)
    rng = random.Random(77)
    for _ in range(1800):
        px = rng.randint(0, w - 2)
        py = rng.randint(0, h - 2)
        v = rng.randint(-8, 8)
        draw.point((px, py), fill=(58 + v, 63 + v, 70 + v))
    # Đường băng ngang gần mép -Y (y=360..480) + vạch ngựa vằn & centerline
    draw.rectangle((0, 354, 512, 496), fill=(44, 48, 55))
    draw.rectangle((0, 354, 512, 360), fill=(235, 238, 242))
    draw.rectangle((0, 490, 512, 496), fill=(235, 238, 242))
    for rx in range(18, 500, 56):
        draw.rectangle((rx, 421, rx + 32, 429), fill=(242, 244, 248))
    # Vạch dẫn taxiway vàng vào 3 vị trí đỗ trước nhà ga
    draw.rectangle((20, 326, 492, 333), fill=(242, 196, 38))
    for bx in (128, 256, 384):
        draw.line((bx, 330, bx, 175), fill=(242, 196, 38), width=5)
        draw.rectangle((bx - 22, 185, bx + 22, 191), fill=(235, 76, 58))
        draw.rectangle((bx - 22, 235, bx + 22, 240), fill=(242, 196, 38))
    img.save(out_path, format="PNG")


def _make_hd_plaque(out_path: Path, title: str, subtitle: str, bg=(124, 24, 20), border=(228, 182, 62), text_col=(255, 236, 152)):
    w, h = 512, 160
    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)
    draw.rectangle((6, 6, w - 7, h - 7), outline=border, width=6)
    draw.rectangle((14, 14, w - 15, h - 15), outline=border, width=2)
    f_big = _pick_font(38, bold=True)
    f_sub = _pick_font(24, bold=False)
    tb1 = draw.textbbox((0, 0), title, font=f_big)
    tb2 = draw.textbbox((0, 0), subtitle, font=f_sub)
    draw.text(((w - (tb1[2] - tb1[0])) * 0.5, 28), title, fill=text_col, font=f_big)
    draw.text(((w - (tb2[2] - tb2[0])) * 0.5, 88), subtitle, fill=(245, 245, 245), font=f_sub)
    img.save(out_path, format="PNG")


def generate_highdetail_textures(force: bool = False) -> dict[str, Path]:
    TMP_TEX_DIR.mkdir(parents=True, exist_ok=True)
    specs = {
        "mossy_brick": TMP_TEX_DIR / "mossy_brick_512.png",
        "ashlar_stone": TMP_TEX_DIR / "ashlar_stone_512.png",
        "hoian_roof": TMP_TEX_DIR / "hoian_roof_512.png",
        "granite_speckle": TMP_TEX_DIR / "granite_speckle_512.png",
        "karst_rock": TMP_TEX_DIR / "karst_rock_512.png",
        "mossy_jungle": TMP_TEX_DIR / "mossy_jungle_512.png",
        "runway_hd": TMP_TEX_DIR / "runway_hd.png",
        "plaque_cuc_nam_hd": TMP_TEX_DIR / "plaque_cuc_nam_hd.png",
        "plaque_cuc_tay_hd": TMP_TEX_DIR / "plaque_cuc_tay_hd.png",
        "plaque_cuc_dong_hd": TMP_TEX_DIR / "plaque_cuc_dong_hd.png",
        "sign_sb_noi_bai_hd": TMP_TEX_DIR / "sign_sb_noi_bai_hd.png",
        "sign_sb_da_nang_hd": TMP_TEX_DIR / "sign_sb_da_nang_hd.png",
        "sign_sb_cam_ranh_hd": TMP_TEX_DIR / "sign_sb_cam_ranh_hd.png",
        "sign_sb_tan_son_nhat_hd": TMP_TEX_DIR / "sign_sb_tan_son_nhat_hd.png",
    }
    if not force and all(fp.exists() for fp in specs.values()):
        return specs
    if not HAS_PIL:
        # Gọi Python hệ thống tạo texture bằng PIL nếu chạy trong môi trường Blender
        cmd_py = (
            f"import sys; sys.path.insert(0, r'{THIS_DIR}'); "
            "import kitbash_vn_highdetail as k; k.generate_highdetail_textures(force=True)"
        )
        subprocess.run(["python", "-c", cmd_py], check=True)
        return specs
    _make_brick_or_stone_tex(specs["mossy_brick"], (126, 118, 110), (76, 74, 70), rows=12, cols=8, moss=True, seed=11)
    _make_brick_or_stone_tex(specs["ashlar_stone"], (152, 146, 136), (92, 88, 82), rows=10, cols=6, moss=True, seed=23)
    _make_brick_or_stone_tex(specs["hoian_roof"], (158, 56, 38), (208, 198, 184), rows=16, cols=18, moss=False, seed=31)
    _make_granite_tex(specs["granite_speckle"], (158, 142, 124), seed=41)
    _make_karst_limestone_tex(specs["karst_rock"], seed=53)
    _make_mossy_jungle_tex(specs["mossy_jungle"], seed=67)
    _make_runway_hd_tex(specs["runway_hd"])

    _make_hd_plaque(specs["plaque_cuc_nam_hd"], "MŨI CÀ MAU · GPS 0001", "CỰC NAM TỔ QUỐC · 8°37'N", bg=(118, 22, 18))
    _make_hd_plaque(specs["plaque_cuc_tay_hd"], "VIỆT NAM · A PA CHẢI", "CỰC TÂY · KHOAN LA SAN 2005", bg=(90, 92, 96), border=(208, 168, 54), text_col=(255, 228, 118))
    _make_hd_plaque(specs["plaque_cuc_dong_hd"], "MŨI ĐÔI · HÒN ĐẦU", "CỰC ĐÔNG · 12°38'N 109°28'E", bg=(24, 62, 102), border=(226, 196, 86))
    _make_hd_plaque(specs["sign_sb_noi_bai_hd"], "NỘI BÀI INT'L (HAN)", "NHÀ GA T2 · THỦ ĐÔ HÀ NỘI", bg=(18, 58, 104), border=(234, 184, 54))
    _make_hd_plaque(specs["sign_sb_da_nang_hd"], "ĐÀ NẴNG INT'L (DAD)", "CẢNG HÀNG KHÔNG MIỀN TRUNG", bg=(16, 84, 112), border=(236, 196, 72))
    _make_hd_plaque(specs["sign_sb_cam_ranh_hd"], "CAM RANH INT'L (CXR)", "MÁI TỔ YẾN · KHÁNH HÒA", bg=(14, 92, 106), border=(236, 196, 72))
    _make_hd_plaque(specs["sign_sb_tan_son_nhat_hd"], "TÂN SƠN NHẤT (SGN)", "TP. HỒ CHÍ MINH · VIỆT NAM", bg=(22, 52, 98), border=(236, 188, 56))
    return specs


def highdetail_mats() -> dict:
    tex = generate_highdetail_textures()
    m = {
        "stone": make_pbr_mat("MAT_HD_STONE_GRANITE", (0.62, 0.61, 0.59, 1.0), roughness=0.72),
        "stone_dark": make_pbr_mat("MAT_HD_STONE_DARK", (0.28, 0.30, 0.33, 1.0), roughness=0.80),
        "granite_warm": make_textured_pbr_mat("MAT_HD_GRANITE_SPECKLE", tex["granite_speckle"], roughness=0.74),
        "ashlar": make_textured_pbr_mat("MAT_HD_ASHLAR", tex["ashlar_stone"], roughness=0.80),
        "mossy_brick": make_textured_pbr_mat("MAT_HD_MOSSY_BRICK", tex["mossy_brick"], roughness=0.84),
        "concrete_white": make_pbr_mat("MAT_HD_CONCRETE_WHITE", (0.91, 0.92, 0.93, 1.0), roughness=0.52),
        "lime_white": make_pbr_mat("MAT_HD_LIME_WHITE", (0.86, 0.85, 0.81, 1.0), roughness=0.74),
        "cream": make_pbr_mat("MAT_HD_CREAM_WALL", (0.86, 0.77, 0.58, 1.0), roughness=0.68),
        "hoian_pink": make_pbr_mat("MAT_HD_HOIAN_PINK", (0.72, 0.44, 0.40, 1.0), roughness=0.76),
        "hoian_roof": make_textured_pbr_mat("MAT_HD_HOIAN_ROOF", tex["hoian_roof"], roughness=0.62),
        "brick": make_pbr_mat("MAT_HD_TERRACOTTA", (0.62, 0.22, 0.14, 1.0), roughness=0.62),
        "wood_dark": make_pbr_mat("MAT_HD_WOOD_IRON", (0.23, 0.13, 0.08, 1.0), roughness=0.52),
        "wood_red": make_pbr_mat("MAT_HD_WOOD_LACQUER", (0.66, 0.12, 0.10, 1.0), roughness=0.40),
        "steel": make_pbr_mat("MAT_HD_STEEL_BRUSHED", (0.80, 0.84, 0.89, 1.0), roughness=0.22, metallic=0.90),
        "bronze": make_pbr_mat("MAT_HD_BRONZE_DARK", (0.38, 0.25, 0.12, 1.0), roughness=0.38, metallic=0.80),
        "gold": make_pbr_mat("MAT_HD_GOLD", (0.94, 0.74, 0.18, 1.0), roughness=0.26, metallic=0.88),
        "roof_copper": make_pbr_mat("MAT_HD_ROOF_COPPER", (0.66, 0.31, 0.22, 1.0), roughness=0.34, metallic=0.42),
        "roof_teal": make_pbr_mat("MAT_HD_ROOF_TEAL", (0.22, 0.56, 0.62, 1.0), roughness=0.28, metallic=0.35),
        "terminal_glass": make_pbr_mat("MAT_HD_GLASS_CURTAIN", (0.14, 0.42, 0.56, 1.0), roughness=0.14, metallic=0.42),
        "mullion_alu": make_pbr_mat("MAT_HD_MULLION_ALU", (0.68, 0.72, 0.77, 1.0), roughness=0.28, metallic=0.78),
        "water_sea": make_pbr_mat("MAT_HD_WATER_SEA", (0.08, 0.48, 0.64, 1.0), roughness=0.12, metallic=0.12),
        "water_jade": make_pbr_mat("MAT_HD_WATER_JADE", (0.11, 0.44, 0.42, 1.0), roughness=0.12, metallic=0.10),
        "foam": make_pbr_mat("MAT_HD_FOAM_SURF", (0.92, 0.96, 0.99, 1.0), roughness=0.45),
        "grass": make_pbr_mat("MAT_HD_GRASS", (0.22, 0.49, 0.19, 1.0), roughness=0.84),
        "leaf": make_pbr_mat("MAT_HD_LEAF", (0.14, 0.42, 0.16, 1.0), roughness=0.76),
        "leaf_moss": make_textured_pbr_mat("MAT_HD_MOSS_JUNGLE", tex["mossy_jungle"], roughness=0.88),
        "karst": make_textured_pbr_mat("MAT_HD_KARST", tex["karst_rock"], roughness=0.86),
        "sand": make_pbr_mat("MAT_HD_SAND", (0.86, 0.79, 0.62, 1.0), roughness=0.86),
        "dark_void": make_pbr_mat("MAT_HD_DARK_VOID", (0.05, 0.05, 0.06, 1.0), roughness=0.92),
        "runway_hd": make_textured_pbr_mat("MAT_HD_RUNWAY", tex["runway_hd"], roughness=0.86),
        "led_warm": make_pbr_mat("MAT_HD_LED_WARM", (1.0, 0.84, 0.42, 1.0), roughness=0.22, emission=(1.0, 0.80, 0.34, 1.0), emission_strength=1.4),
        "sunbeam": make_pbr_mat("MAT_HD_SUNBEAM", (1.0, 0.94, 0.76, 1.0), roughness=0.30, emission=(1.0, 0.92, 0.68, 1.0), emission_strength=1.8),
        "beacon_cyan": make_pbr_mat("MAT_HD_BEACON_CYAN", (0.20, 0.86, 1.0, 1.0), roughness=0.20, emission=(0.20, 0.86, 1.0, 1.0), emission_strength=1.6),
        "beacon_red": make_pbr_mat("MAT_HD_BEACON_RED", (0.96, 0.16, 0.16, 1.0), roughness=0.22, emission=(0.96, 0.16, 0.16, 1.0), emission_strength=1.6),
        "flag_vn": make_textured_pbr_mat("MAT_HD_FLAG_VN", TMP_TEX_DIR / "vn_flag_2x3.png", roughness=0.52),
        "plaque_cuc_nam": make_textured_pbr_mat("MAT_HD_PLAQUE_CN", tex["plaque_cuc_nam_hd"], roughness=0.36),
        "plaque_cuc_tay": make_textured_pbr_mat("MAT_HD_PLAQUE_CT", tex["plaque_cuc_tay_hd"], roughness=0.38),
        "plaque_cuc_dong": make_textured_pbr_mat("MAT_HD_PLAQUE_CD", tex["plaque_cuc_dong_hd"], roughness=0.36),
        "sign_noi_bai": make_textured_pbr_mat("MAT_HD_SIGN_HAN", tex["sign_sb_noi_bai_hd"], roughness=0.32),
        "sign_da_nang": make_textured_pbr_mat("MAT_HD_SIGN_DAD", tex["sign_sb_da_nang_hd"], roughness=0.32),
        "sign_cam_ranh": make_textured_pbr_mat("MAT_HD_SIGN_CXR", tex["sign_sb_cam_ranh_hd"], roughness=0.32),
        "sign_tan_son_nhat": make_textured_pbr_mat("MAT_HD_SIGN_SGN", tex["sign_sb_tan_son_nhat_hd"], roughness=0.32),
        "lotus_pink": make_pbr_mat("MAT_HD_LOTUS_PINK", (0.92, 0.48, 0.62, 1.0), roughness=0.45),
    }
    return m


# ---------------------------------------------------------------------------
# 2. Import Sub-Asset Sketchfab CC BY an toàn + Giảm lưới + Ép MAT_SF_*
# ---------------------------------------------------------------------------

def _world_bounds_objs(objs) -> tuple[Vector, Vector]:
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    any_v = False
    for o in objs:
        if o.type != "MESH" or not o.data or len(o.data.vertices) == 0:
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, w.x), min(mn.y, w.y), min(mn.z, w.z)
            mx.x, mx.y, mx.z = max(mx.x, w.x), max(mx.y, w.y), max(mx.z, w.z)
            any_v = True
    return (mn, mx) if any_v else (Vector((0, 0, 0)), Vector((0, 0, 0)))


def _cleanup_uvs_and_weld(meshes, weld_dist=0.0):
    for m in meshes:
        if len(m.data.uv_layers) > 1:
            keep = m.data.uv_layers.active or m.data.uv_layers[0]
            keep.active = True
            keep.active_render = True
            for uv in list(m.data.uv_layers):
                if uv != keep:
                    m.data.uv_layers.remove(uv)
        if hasattr(m.data, "color_attributes"):
            used_vcol = any(
                s.material and s.material.use_nodes and s.material.node_tree and
                any(n.type in {"VERTEX_COLOR", "ATTRIBUTE"} for n in s.material.node_tree.nodes)
                for s in m.material_slots
            )
            if not used_vcol:
                while len(m.data.color_attributes) > 0:
                    m.data.color_attributes.remove(m.data.color_attributes[-1])
        if weld_dist > 0 and len(m.data.vertices) > 0:
            bm = bmesh.new()
            bm.from_mesh(m.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld_dist)
            bm.to_mesh(m.data)
            bm.free()
            m.data.update()


def import_sketchfab_prop(
    glb_path: Path | str,
    target_max_dim: float,
    target_tris: int,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    parent=None,
    name_prefix: str = "Prop",
    keep_materials: bool = True,
    override_mat=None,
    pick_largest_only: bool = False,
    include_prefixes=None,
    drop_prefixes=("Circle_BG", "BG_", "Backdrop", "Floor_BG", "Plane_BG"),
    strip_noncolor: bool = True,
    tex_max_dim: int = 256,
    center_xy: bool = True,
    ground_z: bool = True,
):
    """
    Import tài nguyên Sketchfab CC BY về chuẩn thế giới +Z (loại bỏ wrapper Sketchfab_model trước khi đo),
    lọc theo include_prefixes/drop_prefixes, giảm lưới tỷ lệ đều về ~target_tris, đổi tên material thành MAT_SF_*,
    dọn ảnh 1-kênh và scale chính xác theo target_max_dim.
    """
    fp = Path(glb_path)
    if not fp.exists():
        raise FileNotFoundError(f"Thieu GLB Sketchfab: {fp}")

    before_objs = set(bpy.data.objects)
    before_mats = set(bpy.data.materials)
    before_imgs = set(bpy.data.images)

    bpy.ops.import_scene.gltf(filepath=str(fp.resolve()))

    new_objs = [o for o in bpy.data.objects if o not in before_objs]
    new_meshes = [o for o in new_objs if o.type == "MESH"]

    # Tháo toàn bộ parent (Sketchfab_model thường xoay 90° X) giữ nguyên world transform
    for o in new_meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_parent_inverse.identity()
        o.matrix_world = mw

    # Xoá Empty/Camera/Light sinh kèm khi import
    for o in list(new_objs):
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)

    # Lọc mesh theo include / drop / rỗng
    inc_tuple = tuple(include_prefixes) if include_prefixes else None
    drop_tuple = tuple(drop_prefixes) if drop_prefixes else ()
    kept_meshes = []
    for m in new_meshes:
        if len(m.data.vertices) == 0 or len(m.data.polygons) == 0:
            bpy.data.objects.remove(m, do_unlink=True)
            continue
        if drop_tuple and any(m.name.startswith(tok) or tok in m.name for tok in drop_tuple):
            bpy.data.objects.remove(m, do_unlink=True)
            continue
        if inc_tuple and not any(m.name.startswith(tok) or tok in m.name for tok in inc_tuple):
            bpy.data.objects.remove(m, do_unlink=True)
            continue
        kept_meshes.append(m)

    if pick_largest_only and len(kept_meshes) > 1:
        kept_meshes.sort(key=_count_tris, reverse=True)
        for m in kept_meshes[1:]:
            bpy.data.objects.remove(m, do_unlink=True)
        kept_meshes = kept_meshes[:1]

    if not kept_meshes:
        raise RuntimeError(f"Khong con mesh hop le khi import {fp.name} (prefix={include_prefixes})")

    # Làm single-user và apply world transform trước khi decimate / scale
    bpy.ops.object.select_all(action="DESELECT")
    for m in kept_meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = kept_meshes[0]
    try:
        bpy.ops.object.make_single_user(object=True, obdata=True, material=False, animation=False)
    except Exception:
        for m in kept_meshes:
            if m.data.users > 1:
                m.data = m.data.copy()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    _cleanup_uvs_and_weld(kept_meshes, weld_dist=0.0)

    # Giảm lưới thông minh (water-filling): giữ nguyên vỏ/kiến trúc nhỏ, chỉ nén các chi tiết quá dày
    cur_tris = sum(_count_tris(m) for m in kept_meshes)
    if target_tris > 0 and cur_tris > target_tris:
        counts = sorted(_count_tris(m) for m in kept_meshes)
        remaining = target_tris
        cap = float(counts[-1])
        for idx, c in enumerate(counts):
            left = len(counts) - idx
            if c * left <= remaining:
                remaining -= c
            else:
                cap = max(24.0, remaining / max(1, left))
                break
        for m in kept_meshes:
            mc = _count_tris(m)
            if mc <= max(36, int(cap)):
                continue
            bpy.context.view_layer.objects.active = m
            dec = m.modifiers.new("SF_Dec", type="DECIMATE")
            dec.decimate_type = "COLLAPSE"
            dec.use_collapse_triangulate = True
            dec.ratio = max(0.012, min(0.98, cap / max(1, mc)))
            bpy.ops.object.modifier_apply(modifier=dec.name)

    # Đổi tên vật liệu mới sang MAT_SF_<name_prefix>_* hoặc ghi đè bằng override_mat
    new_mats = [mt for mt in bpy.data.materials if mt not in before_mats]
    if override_mat is not None or not keep_materials:
        mat_to_use = override_mat or make_pbr_mat(f"MAT_SF_{name_prefix}", (0.75, 0.75, 0.75, 1.0))
        for m in kept_meshes:
            m.data.materials.clear()
            m.data.materials.append(mat_to_use)
    else:
        for idx, mt in enumerate(new_mats):
            clean = re.sub(r"[^A-Za-z0-9_]", "_", mt.name)[:24]
            mt.name = f"MAT_SF_{name_prefix}_{idx}_{clean}"
            if strip_noncolor and mt.use_nodes and mt.node_tree:
                for node in list(mt.node_tree.nodes):
                    if node.type == "TEX_IMAGE" and node.image is not None:
                        if node.image.colorspace_settings.name == "Non-Color":
                            mt.node_tree.nodes.remove(node)

    # Chỉ xóa vật liệu & ảnh vừa import không còn dùng (không động tới highdetail_mats chưa kịp gán!)
    for mt in list(new_mats):
        if mt and mt.users == 0:
            try:
                bpy.data.materials.remove(mt)
            except Exception:
                pass
    for im in list(bpy.data.images):
        if im not in before_imgs and im.users == 0:
            try:
                bpy.data.images.remove(im)
            except Exception:
                pass

    # Chuẩn hóa kích thước ảnh mới nhập (1-channel -> RGBA & scale xuống <= tex_max_dim)
    for img in list(bpy.data.images):
        if img in before_imgs or img.type in {"RENDER_RESULT", "COMPOSITING"}:
            continue
        w, h = int(img.size[0]), int(img.size[1])
        if w <= 0 or h <= 0:
            continue
        if int(img.depth) == 8 or int(img.channels) < 3:
            px = list(img.pixels)
            new_img = bpy.data.images.new(f"{img.name}_RGBA", width=w, height=h, alpha=True)
            new_img.colorspace_settings.name = img.colorspace_settings.name
            new_img.pixels = px
            for mt in new_mats:
                if mt.use_nodes and mt.node_tree:
                    for n in mt.node_tree.nodes:
                        if n.type == "TEX_IMAGE" and n.image == img:
                            n.image = new_img
            bpy.data.images.remove(img)
            img = new_img
        if max(img.size[0], img.size[1]) > tex_max_dim:
            sc = tex_max_dim / max(img.size[0], img.size[1])
            try:
                img.scale(max(64, int(round(img.size[0] * sc))), max(64, int(round(img.size[1] * sc))))
            except Exception:
                pass
        try:
            img.pack()
        except Exception:
            pass

    # Căn tâm XY = 0, đáy Z = 0, scale về target_max_dim và (nếu nhiều mảnh rời) gộp thành 1 mesh gọn JSON
    mn, mx = _world_bounds_objs(kept_meshes)
    sz = mx - mn
    max_axis = max(1e-4, sz.x, sz.y, sz.z)
    scale = target_max_dim / max_axis
    cx = (mn.x + mx.x) * 0.5 if center_xy else 0.0
    cy = (mn.y + mx.y) * 0.5 if center_xy else 0.0
    cz = mn.z if ground_z else 0.0

    grp = create_empty(f"{name_prefix}_Root", location=location, parent=parent)
    grp.rotation_euler = rotation
    for idx, m in enumerate(kept_meshes):
        for v in m.data.vertices:
            v.co.x = (v.co.x - cx) * scale
            v.co.y = (v.co.y - cy) * scale
            v.co.z = (v.co.z - cz) * scale
        m.data.update()
        if len(m.data.uv_layers) > 0:
            m.data.uv_layers[0].name = "UVMap"
        if len(m.data.materials) == 0:
            m.data.materials.append(make_pbr_mat(f"MAT_SF_{name_prefix}_Fallback", (0.7, 0.7, 0.7, 1.0)))

    if len(kept_meshes) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for m in kept_meshes:
            m.select_set(True)
        bpy.context.view_layer.objects.active = kept_meshes[0]
        bpy.ops.object.join()
        merged = bpy.context.view_layer.objects.active
        merged.name = f"{name_prefix}_Mesh"
        merged.data.name = f"{name_prefix}_Data"
        link_to_parent(merged, grp)
    else:
        kept_meshes[0].name = f"{name_prefix}_0"
        link_to_parent(kept_meshes[0], grp)

    return grp


def clone_prop_instance(src_grp, new_name: str, location=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0), scale: float = 1.0, parent=None):
    """Nhân bản một nhóm sub-asset đã import (dùng chung Mesh/Texture để không tăng dung lượng KB trong GLB)."""
    grp = create_empty(new_name, location=location, parent=parent)
    grp.rotation_euler = rotation
    grp.scale = (scale, scale, scale)
    for idx, child in enumerate(src_grp.children):
        if child.type != "MESH":
            continue
        dup = bpy.data.objects.new(f"{new_name}_{idx}", child.data)
        link_to_parent(dup, grp)
    return grp


def _merge_group_static_meshes(group_name: str, joined_name: str):
    """Gộp các mesh tĩnh không nhân bản (users == 1) trong cùng CORE_MAIN / ENV_SURROUND để giảm mạnh JSON & buffer KB."""
    grp = bpy.data.objects.get(group_name)
    if not grp:
        return
    # Thu thập toàn bộ hậu duệ MESH bên dưới group_name
    desc = []
    stack = list(grp.children)
    while stack:
        cur = stack.pop(0)
        if cur.type == "MESH" and cur.data and len(cur.data.vertices) > 0:
            desc.append(cur)
        stack.extend(list(cur.children))

    # Giữ nguyên các mesh đang share data (users > 1) để bảo toàn glTF instancing; chỉ gộp mesh riêng lẻ
    singles = [o for o in desc if o.data.users == 1]
    if len(singles) <= 1:
        return

    for o in singles:
        # Tháo ra trực tiếp dưới group giữ world transform & chuẩn hóa tên UVMap trước join
        mw = o.matrix_world.copy()
        o.parent = grp
        o.matrix_parent_inverse.identity()
        o.matrix_world = mw
        if len(o.data.uv_layers) == 0:
            o.data.uv_layers.new(name="UVMap")
        else:
            keep = o.data.uv_layers.active or o.data.uv_layers[0]
            keep.active = True
            keep.active_render = True
            for uv in list(o.data.uv_layers):
                if uv != keep:
                    o.data.uv_layers.remove(uv)
            keep.name = "UVMap"
        if hasattr(o.data, "color_attributes"):
            while len(o.data.color_attributes) > 0:
                o.data.color_attributes.remove(o.data.color_attributes[-1])
        # Gán vật liệu mặc định nếu chưa có để join không lệch material slot
        if len(o.data.materials) == 0:
            dmat = bpy.data.materials.get("MAT_HD_STONE_GRANITE") or make_pbr_mat("MAT_HD_FALLBACK", (0.7, 0.7, 0.7, 1.0))
            o.data.materials.append(dmat)

    bpy.ops.object.select_all(action="DESELECT")
    for o in singles:
        o.select_set(True)
    bpy.context.view_layer.objects.active = singles[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = joined_name
    joined.data.name = f"{joined_name}_Mesh"


def export_highdetail_glb(out_path: Path, max_kb: float = 435.0, min_tris_warn: int = 3500):
    """Chuẩn hóa mặt đáy Z=0, đóng gói ảnh <= 512px WebP nhiều nấc & bỏ buffer dư (tangents/vcol/attributes)."""
    snap_scene_above_ground()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ladder = [(512, 82), (384, 74), (256, 66), (256, 54), (192, 46)]

    size_kb = 9999.0
    for max_dim, qual in ladder:
        for img in bpy.data.images:
            w, h = int(img.size[0]), int(img.size[1])
            if w <= 0 or h <= 0:
                continue
            if max(w, h) > max_dim:
                sc = float(max_dim) / max(w, h)
                try:
                    img.scale(max(64, int(round(w * sc))), max(64, int(round(h * sc))))
                except Exception:
                    pass
            try:
                img.pack()
            except Exception:
                pass
        bpy.ops.export_scene.gltf(
            filepath=str(out_path.resolve()),
            export_format="GLB",
            export_yup=True,
            export_apply=True,
            export_tangents=False,
            export_attributes=False,
            export_vertex_color="NONE",
            export_unused_images=False,
            export_unused_textures=False,
            export_image_format="WEBP",
            export_image_quality=qual,
        )
        size_kb = out_path.stat().st_size / 1024.0
        if size_kb <= max_kb:
            break

    # Fallback khẩn cấp nếu quá max_kb: nén ảnh 128px + decimate nhẹ các mesh > 800 tris (không chia sẻ data) rồi xuất lại
    if size_kb > max_kb:
        for img in bpy.data.images:
            w, h = int(img.size[0]), int(img.size[1])
            if max(w, h) > 128:
                sc = 128.0 / max(w, h)
                try:
                    img.scale(max(64, int(round(w * sc))), max(64, int(round(h * sc))))
                    img.pack()
                except Exception:
                    pass
        meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and _count_tris(o) > 800 and o.data.users == 1]
        for o in meshes:
            bpy.context.view_layer.objects.active = o
            dec = o.modifiers.new("HD_Trim", type="DECIMATE")
            dec.decimate_type = "COLLAPSE"
            dec.use_collapse_triangulate = True
            dec.ratio = 0.65
            bpy.ops.object.modifier_apply(modifier=dec.name)
        bpy.ops.export_scene.gltf(
            filepath=str(out_path.resolve()),
            export_format="GLB",
            export_yup=True,
            export_apply=True,
            export_tangents=False,
            export_attributes=False,
            export_vertex_color="NONE",
            export_unused_images=False,
            export_unused_textures=False,
            export_image_format="WEBP",
            export_image_quality=42,
        )
        size_kb = out_path.stat().st_size / 1024.0

    total_tris = sum(_count_tris(o) for o in bpy.context.scene.objects if o.type == "MESH")
    tag = "OK" if (size_kb <= 448.0 and min_tris_warn <= total_tris <= 11900) else "CHECK"
    print(f"[kit_hd] {tag} -> {out_path.name}: {total_tris} tris | {size_kb:.1f} KB")
    return total_tris, size_kb


# ---------------------------------------------------------------------------
# 3. Hình học điêu khắc hữu cơ (Đá granite tròn, Sóng biển, Hang động Karst)
# ---------------------------------------------------------------------------

def create_sculpted_rock_mound(
    name: str,
    rx: float,
    ry: float,
    height: float,
    subdivisions: int = 24,
    noise_scale: float = 2.4,
    noise_amp: float = 0.16,
    seed: int = 1,
    location=(0.0, 0.0, 0.0),
    mat=None,
    parent=None,
    flat_top_ratio: float = 0.0,
):
    """Tạo tảng đá / đồi granite điêu khắc mịn, biến dạng fractal hữu cơ, đáy phẳng Z=0."""
    rings = max(8, subdivisions // 2)
    segs = max(12, subdivisions)
    bm = bmesh.new()

    ring_verts = []
    for ir in range(rings + 1):
        v_t = ir / rings  # 0 tại chân, 1 tại đỉnh
        phi = v_t * (math.pi * 0.5)
        r_fac = math.cos(phi)
        z_fac = math.sin(phi)
        if flat_top_ratio > 0.0 and v_t > (1.0 - flat_top_ratio):
            z_fac = math.sin((1.0 - flat_top_ratio) * math.pi * 0.5)
        row = []
        for iseg in range(segs):
            a = 2.0 * math.pi * iseg / segs
            nx_dir = math.cos(a) * r_fac
            ny_dir = math.sin(a) * r_fac
            nz_dir = z_fac
            p_sample = Vector((nx_dir * noise_scale + seed * 13.7, ny_dir * noise_scale + seed * 5.3, nz_dir * noise_scale))
            n_val = noise.fractal(p_sample, 0.9, 2.0, 3)
            disp = 1.0 + noise_amp * n_val * (0.25 + 0.75 * math.sin(v_t * math.pi))
            x = nx_dir * rx * disp
            y = ny_dir * ry * disp
            z = max(0.0, nz_dir * height * (1.0 + 0.5 * noise_amp * n_val * v_t))
            row.append(bm.verts.new((x, y, z)))
        ring_verts.append(row)

    top_center = bm.verts.new((0.0, 0.0, height * (1.0 + 0.2 * noise_amp * (1.0 - flat_top_ratio))))
    bot_center = bm.verts.new((0.0, 0.0, 0.0))

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for ir in range(rings):
        for iseg in range(segs):
            nseg = (iseg + 1) % segs
            f = bm.faces.new((
                ring_verts[ir][iseg],
                ring_verts[ir][nseg],
                ring_verts[ir + 1][nseg],
                ring_verts[ir + 1][iseg],
            ))
            for lp in f.loops:
                lp[uv_layer].uv = (lp.vert.co.x / max(0.1, rx * 2) + 0.5, lp.vert.co.z / max(0.1, height))

    for iseg in range(segs):
        nseg = (iseg + 1) % segs
        f_top = bm.faces.new((ring_verts[rings][iseg], ring_verts[rings][nseg], top_center))
        for lp in f_top.loops:
            lp[uv_layer].uv = (lp.vert.co.x / max(0.1, rx * 2) + 0.5, lp.vert.co.y / max(0.1, ry * 2) + 0.5)
        bm.faces.new((ring_verts[0][nseg], ring_verts[0][iseg], bot_center))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    apply_weighted_smooth(obj)
    return obj


def create_sculpted_wave_sea(
    name: str,
    width: float,
    depth: float,
    thickness: float = 0.032,
    seg_x: int = 28,
    seg_y: int = 22,
    amp: float = 0.008,
    location=(0.0, 0.0, 0.0),
    mat=None,
    parent=None,
):
    """Mặt biển điêu khắc có gợn sóng mịn & vách khép kín tới đáy Z=0."""
    bm = bmesh.new()
    top_grid, bot_grid = [], []
    hw, hd = width * 0.5, depth * 0.5
    for ix in range(seg_x + 1):
        u = ix / seg_x
        x = -hw + u * width
        t_row, b_row = [], []
        for iy in range(seg_y + 1):
            v = iy / seg_y
            y = -hd + v * depth
            edge_fade = math.sin(u * math.pi) * math.sin(v * math.pi)
            wave = amp * (0.6 * math.sin(x * 16.0 + y * 9.0) + 0.4 * math.cos(y * 18.0 - x * 6.0)) * (0.2 + 0.8 * edge_fade)
            t_row.append(bm.verts.new((x, y, thickness + wave)))
            b_row.append(bm.verts.new((x, y, 0.0)))
        top_grid.append(t_row)
        bot_grid.append(b_row)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for ix in range(seg_x):
        for iy in range(seg_y):
            f = bm.faces.new((top_grid[ix][iy], top_grid[ix + 1][iy], top_grid[ix + 1][iy + 1], top_grid[ix][iy + 1]))
            for lp in f.loops:
                lp[uv_layer].uv = (lp.vert.co.x / width + 0.5, lp.vert.co.y / depth + 0.5)
    # 4 thành bên + đáy đóng kín
    for ix in range(seg_x):
        bm.faces.new((bot_grid[ix][0], bot_grid[ix + 1][0], top_grid[ix + 1][0], top_grid[ix][0]))
        bm.faces.new((top_grid[ix][seg_y], top_grid[ix + 1][seg_y], bot_grid[ix + 1][seg_y], bot_grid[ix][seg_y]))
    for iy in range(seg_y):
        bm.faces.new((top_grid[0][iy], top_grid[0][iy + 1], bot_grid[0][iy + 1], bot_grid[0][iy]))
        bm.faces.new((bot_grid[seg_x][iy], bot_grid[seg_x][iy + 1], top_grid[seg_x][iy + 1], top_grid[seg_x][iy]))
    bm.faces.new([bot_grid[0][0], bot_grid[0][seg_y], bot_grid[seg_x][seg_y], bot_grid[seg_x][0]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    for p in obj.data.polygons:
        p.use_smooth = (abs(p.normal.z) > 0.45)
    return obj


def create_karst_cavern_shell(
    name: str,
    width: float = 1.32,
    depth: float = 0.98,
    height: float = 1.02,
    doline_radius: float = 0.24,
    location=(0.0, 0.0, 0.0),
    seed: int = 17,
    mat_outer=None,
    mat_inner=None,
    parent=None,
):
    """
    Dựng khối núi đá vôi Karst Sơn Đoòng phân tầng chân thực:
    sườn dốc & lòng hang là đá vôi xám phân tầng, đỉnh và bậc thềm phủ rêu rừng nhiệt đới,
    mở mặt trước -Y để nhìn trọn cảnh quan lòng hang & hố sụt giếng trời Doline.
    """
    u_segs = 34
    v_rings = 18
    a_start = math.radians(-116)
    a_end = math.radians(116)
    rx, ry = width * 0.5, depth * 0.5
    thick = 0.11

    bm = bmesh.new()
    outer_grid, inner_grid = [], []

    for iv in range(v_rings + 1):
        t = iv / v_rings
        ang_z = t * (math.pi * 0.5)
        # Sườn núi karst loe rộng vững chãi ở chân, giật tầng tự nhiên thay vì hình trứng
        strata_step = 0.035 * math.sin(t * math.pi * 5.0)
        r_ring = max(doline_radius / max(rx, 0.1), (1.0 - 0.58 * (t ** 1.35)) + strata_step * (1.0 - t))
        z_base = math.pow(math.sin(ang_z), 0.92) * height
        o_row, i_row = [], []
        for iu in range(u_segs + 1):
            ua = iu / u_segs
            theta = a_start + ua * (a_end - a_start)
            dx_n = math.sin(theta)
            dy_n = math.cos(theta)
            xo = dx_n * rx * r_ring
            yo = dy_n * ry * r_ring
            n_val = noise.fractal(Vector((xo * 3.4 + seed, yo * 3.4, z_base * 3.0)), 0.95, 2.2, 4)
            # Đỉnh nhấp nhô tạo 2 sống núi bên hố sụt thay vì miệng phẳng
            ridge_bump = 0.11 * math.cos(theta * 2.2) * (t ** 1.8)
            disp_o = 1.0 + 0.16 * n_val
            disp_i = 1.0 + 0.18 * noise.fractal(Vector((xo * 4.6 + seed * 3, yo * 4.6, z_base * 3.8)), 0.95, 2.1, 3)
            vo = bm.verts.new((xo * disp_o, yo * disp_o, max(0.0, z_base + ridge_bump + 0.04 * n_val * t)))
            inner_sc = max(0.46, 1.0 - thick / max(0.26, rx * r_ring))
            zi = max(0.0, z_base - thick * (0.42 + 0.58 * t) + 0.04 * (disp_i - 1.0) * 4.0 * math.sin(t * math.pi))
            vi = bm.verts.new((xo * inner_sc * disp_i, yo * inner_sc * disp_i, zi))
            o_row.append(vo)
            i_row.append(vi)
        outer_grid.append(o_row)
        inner_grid.append(i_row)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for iv in range(v_rings):
        t_mid = (iv + 0.5) / v_rings
        for iu in range(u_segs):
            fo = bm.faces.new((outer_grid[iv][iu], outer_grid[iv][iu + 1], outer_grid[iv + 1][iu + 1], outer_grid[iv + 1][iu]))
            fo.normal_update()
            # Chỉ mặt thoai thoải / tầng trên phủ thảm thực vật rừng rêu (0), vách dốc đứng là đá vôi lộ thiên (1)
            is_jungle = (fo.normal.z > 0.42 and t_mid > 0.28) or t_mid > 0.78
            fo.material_index = 0 if is_jungle else 1
            for lp in fo.loops:
                co = lp.vert.co
                if is_jungle:
                    lp[uv_layer].uv = (co.x * 1.4 + 0.5, co.y * 1.4 + 0.5)
                else:
                    lp[uv_layer].uv = ((co.x + co.y) * 1.1 + 0.5, co.z * 1.35)

            fi = bm.faces.new((inner_grid[iv][iu + 1], inner_grid[iv][iu], inner_grid[iv + 1][iu], inner_grid[iv + 1][iu + 1]))
            fi.material_index = 1
            for lp in fi.loops:
                co = lp.vert.co
                lp[uv_layer].uv = ((co.x + co.y) * 1.15 + 0.5, co.z * 1.35)

    for iu in range(u_segs):
        bm.faces.new((inner_grid[0][iu], outer_grid[0][iu], outer_grid[0][iu + 1], inner_grid[0][iu + 1])).material_index = 1
        rim_f = bm.faces.new((outer_grid[v_rings][iu], outer_grid[v_rings][iu + 1], inner_grid[v_rings][iu + 1], inner_grid[v_rings][iu]))
        rim_f.material_index = 0
        for lp in rim_f.loops:
            lp[uv_layer].uv = (lp.vert.co.x * 1.6 + 0.5, lp.vert.co.y * 1.6 + 0.5)
    for iv in range(v_rings):
        f1 = bm.faces.new((outer_grid[iv][0], inner_grid[iv][0], inner_grid[iv + 1][0], outer_grid[iv + 1][0]))
        f1.material_index = 1
        f2 = bm.faces.new((inner_grid[iv][u_segs], outer_grid[iv][u_segs], outer_grid[iv + 1][u_segs], inner_grid[iv + 1][u_segs]))
        f2.material_index = 1
        for f_cut in (f1, f2):
            for lp in f_cut.loops:
                lp[uv_layer].uv = (lp.vert.co.x * 1.2 + 0.5, lp.vert.co.z * 1.35)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.data.materials.append(mat_outer or mat_inner)
    obj.data.materials.append(mat_inner or mat_outer)
    link_to_parent(obj, parent)
    apply_weighted_smooth(obj)
    return obj


def create_stalagmite_cluster(name: str, specs, location=(0, 0, 0), mat=None, parent=None, seed=5):
    """Dựng cụm măng đá / nhũ đá vôi vót nhọn tự nhiên (tỷ lệ gợn theo bán kính, không bị phình giữa)."""
    grp = create_empty(name, location=location, parent=parent)
    for idx, (sx, sy, sz, rb, rt, h) in enumerate(specs):
        bm = bmesh.new()
        rings, segs = 7, 12
        rows = []
        for ir in range(rings + 1):
            t = ir / rings
            r_base = rb * (1.0 - t) + rt * t
            r_cur = r_base * (1.0 + 0.14 * math.sin(t * math.pi * 2.5 + idx))
            z_cur = t * h
            row = []
            for iseg in range(segs):
                a = 2.0 * math.pi * iseg / segs
                n = noise.fractal(Vector((math.cos(a) * 1.5 + seed + idx, math.sin(a) * 1.5, t * 2.5)), 0.9, 2.0, 2)
                rr = max(0.0025, r_cur * (1.0 + 0.18 * n))
                row.append(bm.verts.new((sx + math.cos(a) * rr, sy + math.sin(a) * rr, sz + z_cur)))
            rows.append(row)
        top_v = bm.verts.new((sx, sy, sz + h + math.copysign(min(abs(rb), abs(rt)) * 0.9 + 0.008, h)))
        bot_v = bm.verts.new((sx, sy, sz))
        for ir in range(rings):
            for iseg in range(segs):
                nseg = (iseg + 1) % segs
                bm.faces.new((rows[ir][iseg], rows[ir][nseg], rows[ir + 1][nseg], rows[ir + 1][iseg]))
        for iseg in range(segs):
            nseg = (iseg + 1) % segs
            bm.faces.new((rows[rings][iseg], rows[rings][nseg], top_v))
            bm.faces.new((rows[0][nseg], rows[0][iseg], bot_v))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(f"{name}_{idx}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        o = bpy.data.objects.new(f"{name}_{idx}", mesh)
        if mat:
            o.data.materials.append(mat)
        link_to_parent(o, grp)
        apply_weighted_smooth(o)
    return grp


# ---------------------------------------------------------------------------
# 4. Kiến trúc Việt Nam & Sân bay High-Detail
# ---------------------------------------------------------------------------

def create_ribbed_vn_roof(
    name: str,
    width: float,
    depth: float,
    height: float,
    location=(0.0, 0.0, 0.0),
    curve_dip: float = 0.22,
    corner_upturn: float = 0.055,
    ridge_ratio: float = 0.44,
    tile_ribs_3d: int = 18,
    mat_roof=None,
    mat_ridge=None,
    mat_wood=None,
    mat_gold=None,
    add_dragons: bool = True,
    parent=None,
):
    """Mái ngói âm dương truyền thống High-Detail: khung mái cong + hàng rãnh ngói 3D nổi thật + dui mè gỗ."""
    grp = create_vn_curved_roof(
        name, width, depth, height, location=location,
        curve_dip=curve_dip, corner_upturn=corner_upturn, ridge_ratio=ridge_ratio,
        tile_ribs=max(9, tile_ribs_3d // 2),
        mat_roof=mat_roof, mat_ridge=mat_ridge, mat_gold=mat_gold,
        add_dragons=add_dragons, parent=parent,
    )
    # Bổ sung hàng sóng ngói 3D thực + dui mè gỗ dưới diềm mái trước/sau (rồi gộp gọn thành 1 mesh nhẹ JSON)
    hw, hd = width * 0.5, depth * 0.5
    rx = ridge_ratio if width >= depth else 0.0
    n_ribs = max(10, tile_ribs_3d)
    rib_objs = []
    for ir in range(n_ribs):
        u = -0.92 + 1.84 * (ir / max(1, n_ribs - 1))
        x = u * hw
        dx = max(0.0, (abs(u) - rx) / max(1e-4, 1.0 - rx))
        for sy in (-1, 1):
            p_top = Vector((x, sy * (depth * 0.06), height * ((1.0 - dx) ** (1.0 + curve_dip * 2.4))))
            p_eave = Vector((x, sy * (hd * 1.02), corner_upturn * ((abs(u)) ** 3.2) + 0.008))
            dv = p_eave - p_top
            ln = dv.length
            mid = (p_top + p_eave) * 0.5
            mid.z += 0.004
            rot = dv.to_track_quat("Z", "Y").to_euler()
            rib_objs.append(create_cylinder(f"{name}_Rib3D_{ir}_{sy}", 0.007, 0.007, ln, 5, (mid.x, mid.y, mid.z), rotation=rot, mat=mat_ridge or mat_roof, parent=grp, bevel=0.0))
            if mat_wood and ir % 2 == 0:
                rib_objs.append(create_crisp_box(f"{name}_Rafter_{ir}_{sy}", (0.010, 0.032, 0.012), (x, sy * (hd * 0.94), 0.002), mat=mat_wood, parent=grp))
    if len(rib_objs) > 1:
        for ro in rib_objs:
            if len(ro.data.uv_layers) == 0:
                ro.data.uv_layers.new(name="UVMap")
            else:
                ro.data.uv_layers[0].name = "UVMap"
        bpy.ops.object.select_all(action="DESELECT")
        for ro in rib_objs:
            ro.select_set(True)
        bpy.context.view_layer.objects.active = rib_objs[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.ops.object.join()
        j = bpy.context.view_layer.objects.active
        j.name = f"{name}_Ribs3D"
    return grp


def create_turned_balustrade(
    name: str,
    length: float,
    height: float = 0.085,
    posts: int = 8,
    location=(0.0, 0.0, 0.0),
    rotation=(0.0, 0.0, 0.0),
    mat_rail=None,
    mat_baluster=None,
    mat_lotus=None,
    parent=None,
):
    """Lan can con tiện đá/gỗ tiện nhiều đoạn + trụ đầu búp sen."""
    grp = create_empty(name, location=location, parent=parent)
    grp.rotation_euler = rotation
    create_crisp_box(f"{name}_BotPlinth", (length, 0.032, 0.018), (0, 0, 0.009), mat=mat_rail, parent=grp)
    create_crisp_box(f"{name}_TopHandrail", (length + 0.01, 0.036, 0.020), (0, 0, height - 0.010), mat=mat_rail, parent=grp)
    for i in range(posts):
        t = 0.0 if posts <= 1 else (-0.5 + i / (posts - 1))
        px = t * (length - 0.045)
        bh = height - 0.032
        z0 = 0.018
        create_cylinder(f"{name}_BalL_{i}", 0.011, 0.006, bh * 0.5, 8, (px, 0, z0 + bh * 0.25), mat=mat_baluster or mat_rail, parent=grp, bevel=0.0)
        create_cylinder(f"{name}_BalU_{i}", 0.006, 0.011, bh * 0.5, 8, (px, 0, z0 + bh * 0.75), mat=mat_baluster or mat_rail, parent=grp, bevel=0.0)
    for sx in (-1, 1):
        px = sx * (length * 0.5)
        create_crisp_box(f"{name}_CornerPost_{sx}", (0.044, 0.044, height + 0.018), (px, 0, (height + 0.018) * 0.5), mat=mat_rail, parent=grp)
        if mat_lotus:
            create_cylinder(f"{name}_LotusFin_{sx}", 0.018, 0.004, 0.028, 8, (px, 0, height + 0.032), mat=mat_lotus, parent=grp, bevel=0.0)
    return grp


def create_detailed_tree(name: str, height: float = 0.24, crown_r: float = 0.11, location=(0, 0, 0), mat_trunk=None, mat_leaf=None, parent=None, seed=7):
    """Cây tán nhiều tầng + thân nhánh phân chạc hữu cơ (thay cho cây icosphere thô)."""
    grp = create_empty(name, location=location, parent=parent)
    rng = random.Random(seed)
    trunk_h = height * 0.62
    create_cylinder(f"{name}_TrunkMain", crown_r * 0.18, crown_r * 0.09, trunk_h, 8, (0, 0, trunk_h * 0.5), mat=mat_trunk, parent=grp, bevel=0.0)
    for bi in range(3):
        ba = math.radians(bi * 120 + rng.uniform(-15, 15))
        bx = math.cos(ba) * crown_r * 0.24
        by = math.sin(ba) * crown_r * 0.24
        create_cylinder(f"{name}_Branch_{bi}", crown_r * 0.08, crown_r * 0.04, trunk_h * 0.48, 6, (bx, by, trunk_h * 0.85), rotation=(-math.sin(ba) * 0.45, math.cos(ba) * 0.45, 0), mat=mat_trunk, parent=grp, bevel=0.0)

    offsets = [(0, 0, trunk_h + crown_r * 0.52, 0.88)]
    for i in range(6):
        a = i * (2 * math.pi / 6) + rng.uniform(-0.2, 0.2)
        offsets.append((math.cos(a) * crown_r * 0.56, math.sin(a) * crown_r * 0.56, trunk_h + crown_r * rng.uniform(0.18, 0.44), rng.uniform(0.55, 0.72)))
    for i in range(4):
        a = i * (math.pi * 0.5) + 0.4
        offsets.append((math.cos(a) * crown_r * 0.34, math.sin(a) * crown_r * 0.34, trunk_h + crown_r * 0.68, 0.52))

    for idx, (ox, oy, oz, sc) in enumerate(offsets):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=crown_r * sc)
        for v in bm.verts:
            nv = noise.fractal(Vector((v.co.x * 12 + seed + idx, v.co.y * 12, v.co.z * 12)), 0.9, 2.0, 2)
            v.co.x *= 1.0 + 0.22 * nv
            v.co.y *= 1.0 + 0.22 * nv
            v.co.z *= 0.74 + 0.16 * nv
        m = bpy.data.meshes.new(f"{name}_Canopy_{idx}")
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f"{name}_Canopy_{idx}", m)
        o.location = (ox, oy, oz)
        if mat_leaf:
            o.data.materials.append(mat_leaf)
        link_to_parent(o, grp)
        apply_weighted_smooth(o)
    return grp


def _create_curved_shell_mesh(name: str, width: float, depth: float, thick: float, z_fn, seg_x=28, seg_y=12, location=(0, 0, 0), mat=None, parent=None):
    """Sinh mặt mái cong liền khối 2 chiều từ hàm chiều cao z_fn(u, v) (u, v trong [-1, 1])."""
    hw, hd = width * 0.5, depth * 0.5
    bm = bmesh.new()
    top_g, bot_g = [], []
    for ix in range(seg_x + 1):
        u = -1.0 + 2.0 * ix / seg_x
        t_row, b_row = [], []
        for iy in range(seg_y + 1):
            v = -1.0 + 2.0 * iy / seg_y
            z = z_fn(u, v)
            t_row.append(bm.verts.new((u * hw, v * hd, z)))
            b_row.append(bm.verts.new((u * hw, v * hd, z - thick)))
        top_g.append(t_row)
        bot_g.append(b_row)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for ix in range(seg_x):
        for iy in range(seg_y):
            f1 = bm.faces.new((top_g[ix][iy], top_g[ix + 1][iy], top_g[ix + 1][iy + 1], top_g[ix][iy + 1]))
            f2 = bm.faces.new((bot_g[ix][iy], bot_g[ix][iy + 1], bot_g[ix + 1][iy + 1], bot_g[ix + 1][iy]))
            for f in (f1, f2):
                for lp in f.loops:
                    lp[uv_layer].uv = (lp.vert.co.x / width + 0.5, lp.vert.co.y / depth + 0.5)
    for ix in range(seg_x):
        bm.faces.new((bot_g[ix][0], bot_g[ix + 1][0], top_g[ix + 1][0], top_g[ix][0]))
        bm.faces.new((top_g[ix][seg_y], top_g[ix + 1][seg_y], bot_g[ix + 1][seg_y], bot_g[ix][seg_y]))
    for iy in range(seg_y):
        bm.faces.new((top_g[0][iy], top_g[0][iy + 1], bot_g[0][iy + 1], bot_g[0][iy]))
        bm.faces.new((bot_g[seg_x][iy], bot_g[seg_x][iy + 1], top_g[seg_x][iy + 1], top_g[seg_x][iy]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    if mat:
        obj.data.materials.append(mat)
    link_to_parent(obj, parent)
    apply_weighted_smooth(obj)
    return obj


def _add_detailed_jetways(core, xs, y_start, z, mats):
    for jx in xs:
        create_crisp_box(f"JetwayRoot_{jx:.2f}", (0.044, 0.06, 0.052), (jx, y_start - 0.02, z), mat=mats["mullion_alu"], parent=core)
        create_crisp_box(f"JetwayTunnel_{jx:.2f}", (0.042, 0.16, 0.046), (jx, y_start - 0.12, z - 0.008), rotation=(0.06, 0, 0), mat=mats["terminal_glass"], parent=core)
        create_crisp_box(f"JetwayHood_{jx:.2f}", (0.052, 0.048, 0.052), (jx, y_start - 0.21, z - 0.015), mat=mats["stone_dark"], parent=core)
        # Chân trụ có 2 bánh xe nối xuống sân đỗ
        create_cylinder(f"JetwayLeg_{jx:.2f}", 0.008, 0.008, z - 0.04, 6, (jx, y_start - 0.18, (z + 0.02) * 0.5), mat=mats["steel"], parent=core, bevel=0.0)
        create_cylinder(f"JetwayWheel_{jx:.2f}", 0.014, 0.014, 0.024, 8, (jx, y_start - 0.18, 0.05), rotation=(0, math.pi * 0.5, 0), mat=mats["dark_void"], parent=core, bevel=0.0)


def create_curved_airport_terminal(
    variant: str,
    width: float = 1.32,
    depth: float = 0.44,
    height: float = 0.34,
    location=(0.0, 0.22, 0.04),
    mats=None,
    parent=None,
):
    """Dựng 4 mẫu nhà ga Sân bay Quốc tế chuẩn kiến trúc thật (mái cong liền mạch, đố kính, dàn cột & ống lồng)."""
    grp = create_empty(f"Terminal_{variant}", location=location, parent=parent)
    create_crisp_box("TermApronPlinth", (width * 0.96, depth + 0.08, 0.036), (0, 0, 0.018), mat=mats["stone"], parent=grp)
    body_h = height * 0.62
    create_crisp_box("TermGlassCore", (width * 0.86, depth * 0.78, body_h), (0, 0.02, 0.036 + body_h * 0.5), mat=mats["terminal_glass"], parent=grp)

    # Hệ đố nhôm dọc chia nhịp mặt kính + mái sảnh airside
    n_mullions = 13
    for im in range(n_mullions):
        mx = (-0.5 + im / (n_mullions - 1)) * (width * 0.84)
        create_crisp_box(f"MullionF_{im}", (0.010, 0.014, body_h), (mx, -depth * 0.38, 0.036 + body_h * 0.5), rotation=(-0.10, 0, 0), mat=mats["mullion_alu"], parent=grp)
        create_crisp_box(f"MullionR_{im}", (0.010, 0.014, body_h), (mx, depth * 0.40, 0.036 + body_h * 0.5), mat=mats["mullion_alu"], parent=grp)
    create_crisp_box("GlassHorizontalBelt", (width * 0.88, depth * 0.82, 0.014), (0, 0.01, 0.036 + body_h * 0.52), mat=mats["concrete_white"], parent=grp)

    if variant == "noi_bai":
        # T2 Nội Bài: Mái đồng/đất nung sải cánh 2 bên vuốt cong mạnh (theo ref_01.jpg)
        def _z_han(u, v):
            wing_lift = 0.075 * (abs(u) ** 1.65)
            slope_y = -0.028 * v
            return 0.024 + wing_lift + slope_y
        _create_curved_shell_mesh("HanSweptWingRoof", width * 1.06, depth * 1.08, 0.032, _z_han, seg_x=30, seg_y=10, location=(0, 0.0, 0.04 + body_h), mat=mats["roof_copper"], parent=grp)
        _create_curved_shell_mesh("HanFasciaTrim", width * 1.04, 0.05, 0.036, lambda u, v: 0.022 + 0.075 * (abs(u) ** 1.65), seg_x=30, seg_y=4, location=(0, -depth * 0.52, 0.04 + body_h), mat=mats["concrete_white"], parent=grp)
        for ix in range(-4, 5):
            cx = ix * (width * 0.105)
            create_crisp_box(f"HanTruss_{ix}", (0.018, 0.028, body_h + 0.05), (cx, -depth * 0.42, 0.036 + body_h * 0.52), rotation=(-0.18, 0, 0), mat=mats["concrete_white"], parent=grp)
        _add_detailed_jetways(grp, (-0.30, 0.24), -depth * 0.36, 0.13, mats)

    elif variant == "da_nang":
        # Đà Nẵng T2: Mái uốn lượn sóng nhẹ xanh ngọc lam + kèo thép chéo dưới mái (theo ref_01.jpg)
        def _z_dad(u, v):
            return 0.036 + 0.046 * math.cos(u * math.pi * 0.55) - 0.022 * v + 0.03 * (abs(u) ** 2.4)
        _create_curved_shell_mesh("DadWaveRoof", width * 1.02, depth * 1.04, 0.030, _z_dad, seg_x=28, seg_y=10, location=(0, 0.0, 0.04 + body_h), mat=mats["roof_teal"], parent=grp)
        for ix in range(-5, 6):
            cx = ix * (width * 0.088)
            create_crisp_box(f"DadStrutA_{ix}", (0.012, 0.016, 0.095), (cx, -depth * 0.40, 0.02 + body_h), rotation=(0, 0.36, 0), mat=mats["steel"], parent=grp)
            create_crisp_box(f"DadStrutB_{ix}", (0.012, 0.016, 0.095), (cx, -depth * 0.40, 0.02 + body_h), rotation=(0, -0.36, 0), mat=mats["steel"], parent=grp)
        _add_detailed_jetways(grp, (-0.28, 0.28), -depth * 0.36, 0.13, mats)

    elif variant == "cam_ranh":
        # Cam Ranh T2: Mái 2 lớp sóng Tổ Yến uốn nhịp rõ rệt + hệ cột chữ Y chống sảnh (RV-045 #76)
        def _z_cxr(u, v):
            wave = 0.044 * math.cos(u * math.pi * 2.5)
            dome = 0.024 * math.cos(v * math.pi * 0.5)
            return 0.040 + wave + dome
        _create_curved_shell_mesh("CxrSwallowNestShell", width * 1.02, depth * 1.06, 0.026, _z_cxr, seg_x=32, seg_y=10, location=(0, 0.0, 0.036 + body_h), mat=mats["concrete_white"], parent=grp)
        def _z_cxr2(u, v):
            wave = 0.036 * math.cos(u * math.pi * 2.5)
            dome = 0.018 * math.cos(v * math.pi * 0.5)
            return 0.088 + wave + dome
        _create_curved_shell_mesh("CxrSwallowNestShellUpper", width * 0.86, depth * 0.84, 0.022, _z_cxr2, seg_x=30, seg_y=8, location=(0, 0.02, 0.038 + body_h), mat=mats["steel"], parent=grp)
        for sx in (-0.38, -0.19, 0.0, 0.19, 0.38):
            create_cylinder(f"CxrYStem_{sx:.2f}", 0.014, 0.012, body_h * 0.55, 8, (sx, -depth * 0.43, 0.036 + body_h * 0.27), mat=mats["steel"], parent=grp, bevel=0.0)
            for sdir in (-1, 1):
                create_cylinder(f"CxrYArm_{sx:.2f}_{sdir}", 0.010, 0.008, body_h * 0.52, 6, (sx + sdir * 0.035, -depth * 0.43, 0.036 + body_h * 0.72), rotation=(0, sdir * -0.45, 0), mat=mats["steel"], parent=grp, bevel=0.0)
        _add_detailed_jetways(grp, (-0.24, 0.24), -depth * 0.36, 0.13, mats)

    else:
        # Tân Sơn Nhất (T3): Nhà ga 2 tầng quy mô lớn + vòm cong dài + hàng cột chữ Y dày (theo ref_01.jpg)
        def _z_sgn(u, v):
            arch_x = 0.052 * math.cos(u * math.pi * 0.48)
            arch_y = 0.026 * math.cos(v * math.pi * 0.5)
            return 0.038 + arch_x + arch_y
        _create_curved_shell_mesh("SgnGrandVault", width * 1.05, depth * 1.08, 0.032, _z_sgn, seg_x=30, seg_y=12, location=(0, 0.0, 0.04 + body_h), mat=mats["concrete_white"], parent=grp)
        for ix in range(-5, 6):
            cx = ix * (width * 0.088)
            create_cylinder(f"SgnYCol_{ix}", 0.013, 0.010, body_h * 0.52, 6, (cx, -depth * 0.44, 0.036 + body_h * 0.26), mat=mats["concrete_white"], parent=grp, bevel=0.0)
            for sdir in (-1, 1):
                create_cylinder(f"SgnYBranch_{ix}_{sdir}", 0.009, 0.008, body_h * 0.54, 6, (cx + sdir * 0.032, -depth * 0.44, 0.036 + body_h * 0.72), rotation=(0, sdir * -0.42, 0), mat=mats["concrete_white"], parent=grp, bevel=0.0)
        # Cầu vượt tiếp cận sảnh +Y
        create_crisp_box("SgnViaductDeck", (width * 0.92, 0.12, 0.024), (0, depth * 0.50, 0.13), mat=mats["stone"], parent=grp)
        _add_detailed_jetways(grp, (-0.34, 0.0, 0.34), -depth * 0.36, 0.13, mats)

    return grp


if __name__ == "__main__":
    out = generate_highdetail_textures(force=True)
    print(f"[kit_hd] Generated {len(out)} textures in {TMP_TEX_DIR}")
