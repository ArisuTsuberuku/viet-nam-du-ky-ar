"""
Thư viện Kiến trúc & Địa danh Vùng Miền Việt Nam (Blender 5.1.2 + PIL PBR Textures)
Phục vụ sản xuất đồng bộ 110 mô hình Địa danh Tỉnh, 4 Điểm Cực và 4 Sân Bay Quốc Tế.

Nguyên tắc chuẩn:
  - Mỗi GLB tách sạch 2 nhóm node Empty: CORE_MAIN (kiến trúc lõi cho Sa bàn) & ENV_SURROUND (cảnh quan phụ cho Lồng kính).
  - Cạnh kiến trúc dùng create_crisp_box / create_crisp_arched_wall / create_straight_hip_roof / EDGE_SPLIT (không bo nhũn cạnh vuông).
  - Đáy Z = 0.0 tuyệt đối, mặt chính diện quay -Y (glTF +Z), kích thước lọt Lồng Kính, <= 12.000 tris & <= 420 KB.
"""
from __future__ import annotations

import math
import os
import random
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parent.parent
OUT_LANDMARKS = REPO_ROOT / "public" / "models" / "landmarks"
OUT_SPECIALS = REPO_ROOT / "public" / "models" / "specials"
TMP_TEX_DIR = REPO_ROOT / "art" / "tmp_tex"

try:
    import bpy
    import bmesh
    from mathutils import Vector

    if str(THIS_DIR) not in os.sys.path:
        os.sys.path.insert(0, str(THIS_DIR))
    from lib_diorama import (
        clear_scene,
        create_box,
        create_cylinder,
        create_empty,
        link_to_parent,
        make_pbr_mat,
    )
    from kitbash_vn_arch import (
        apply_crisp_arch,
        create_arched_wall_panel,
        create_crisp_arched_wall,
        create_crisp_box,
        create_curved_lotus_petal,
        create_foliage_tree,
        create_lotus_pond,
        create_stepped_stairs,
        create_straight_hip_roof,
        create_uv_box,
        create_uv_disc,
        create_vn_curved_roof,
        create_waving_flag,
        make_group,
        make_textured_pbr_mat,
    )

    HAS_BPY = True
except ImportError:
    bpy = None
    bmesh = None
    Vector = None
    HAS_BPY = False


def export_clean_glb(out_path: Path, max_kb: float = 420.0):
    """Đóng gói ảnh WebP gọn dung lượng và xuất .glb chuẩn glTF 2.0 (Y-up)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    for max_dim, qual in [(512, 82), (384, 72), (256, 64)]:
        for img in bpy.data.images:
            w, h = img.size[0], img.size[1]
            if w > max_dim or h > max_dim:
                sc = float(max_dim) / max(w, h)
                img.scale(max(64, int(w * sc)), max(64, int(h * sc)))
            try:
                img.pack()
            except Exception:
                pass

        bpy.ops.export_scene.gltf(
            filepath=str(out_path.resolve()),
            export_format="GLB",
            export_yup=True,
            export_apply=True,
            export_image_format="WEBP",
            export_image_quality=qual,
        )
        if out_path.stat().st_size / 1024.0 <= max_kb:
            break
    print(f"[kit_regions] OK -> {out_path.name} ({out_path.stat().st_size / 1024.0:.1f} KB)")


def generate_regional_textures():
    """Sinh bộ texture PBR vùng miền & bảng hiệu sắc nét bằng system Python + PIL vào art/tmp_tex/."""
    from PIL import Image, ImageDraw, ImageFont

    TMP_TEX_DIR.mkdir(parents=True, exist_ok=True)
    # Tái sinh luôn bộ texture Đợt 1 nếu thiếu
    try:
        from kitbash_vn_arch import generate_pilot_textures_with_system_pil
        if not (TMP_TEX_DIR / "vn_flag_2x3.png").exists():
            generate_pilot_textures_with_system_pil()
    except Exception:
        pass

    # 1. Gạch nung Chăm Pa chạm khắc (cham_brick.png)
    im = Image.new("RGB", (512, 512), (166, 76, 44))
    d = ImageDraw.Draw(im)
    rng = random.Random(101)
    for ry in range(0, 512, 16):
        off = 22 if (ry // 16) % 2 else 0
        for bx in range(-off, 512, 44):
            dc = rng.randint(-14, 14)
            col = (max(80, 174 + dc), max(40, 82 + dc // 2), max(25, 48 + dc // 2))
            d.rectangle([bx + 1, ry + 1, bx + 42, ry + 14], fill=col, outline=(126, 52, 30), width=1)
    for py in range(0, 512, 128):
        d.rectangle([0, py, 511, py + 8], fill=(122, 50, 28))
    im.save(TMP_TEX_DIR / "cham_brick.png")

    # 2. Mái vảy rồng chùa Khmer dát vàng cam (khmer_gold_roof.png)
    im = Image.new("RGB", (512, 512), (182, 92, 22))
    d = ImageDraw.Draw(im)
    rng = random.Random(202)
    for ry in range(0, 512, 20):
        off = 14 if (ry // 20) % 2 else 0
        for bx in range(-off, 512, 28):
            col = (224, 162, 38) if ((ry // 20) % 4 == 0) else (196 + rng.randint(-12, 12), 78 + rng.randint(-10, 10), 24)
            d.pieslice([bx, ry, bx + 28, ry + 28], start=0, end=180, fill=col, outline=(128, 46, 16), width=2)
    im.save(TMP_TEX_DIR / "khmer_gold_roof.png")

    # 3. Đá ong / đá thành cổ rêu phong (stone_citadel.png)
    im = Image.new("RGB", (512, 512), (118, 114, 102))
    d = ImageDraw.Draw(im)
    rng = random.Random(303)
    for ry in range(0, 512, 28):
        off = 28 if (ry // 28) % 2 else 0
        for bx in range(-off, 512, 56):
            s = rng.randint(96, 146)
            col = (s, s - rng.randint(0, 8), s - rng.randint(8, 16))
            d.rectangle([bx + 2, ry + 2, bx + 53, ry + 25], fill=col, outline=(66, 68, 56), width=2)
    for _ in range(180):
        mx, my, mr = rng.randint(0, 511), rng.randint(0, 511), rng.randint(6, 22)
        d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(82, 106, 64))
    im.save(TMP_TEX_DIR / "stone_citadel.png")

    # 4. Kính nhà ga sân bay hiện đại (terminal_glass.png)
    im = Image.new("RGB", (512, 512), (38, 104, 148))
    d = ImageDraw.Draw(im)
    for y in range(512):
        t = y / 511.0
        d.line([(0, y), (511, y)], fill=(int(34 + 54 * (1 - t)), int(102 + 78 * (1 - t)), int(152 + 68 * (1 - t))))
    for y in range(0, 512, 32):
        d.line([(0, y), (511, y)], fill=(214, 228, 240), width=4)
    for x in range(0, 512, 32):
        d.line([(x, 0), (x, 511)], fill=(224, 236, 244), width=3)
    im.save(TMP_TEX_DIR / "terminal_glass.png")

    # 5. Đường băng & sân đỗ sân bay (runway_asphalt.png)
    im = Image.new("RGB", (512, 512), (56, 60, 66))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 380, 511, 511], fill=(44, 48, 54))
    d.line([(0, 380), (511, 380)], fill=(238, 186, 42), width=6)
    for x in range(24, 496, 56):
        d.rectangle([x, 426, x + 28, 468], fill=(238, 240, 242))
    d.line([(256, 120), (256, 376)], fill=(238, 186, 42), width=6)
    d.line([(128, 160), (128, 376)], fill=(220, 224, 230), width=4)
    d.line([(384, 160), (384, 376)], fill=(220, 224, 230), width=4)
    im.save(TMP_TEX_DIR / "runway_asphalt.png")

    # 6. Đá vôi Karst Sơn Đoòng / Hạ Long / Tràng An (karst_limestone.png)
    im = Image.new("RGB", (512, 512), (98, 96, 92))
    d = ImageDraw.Draw(im)
    rng = random.Random(606)
    for _ in range(950):
        px, py = rng.randint(0, 511), rng.randint(0, 511)
        rx, ry = rng.randint(8, 38), rng.randint(4, 16)
        s = rng.randint(70, 134)
        col = (s + 4, s, s - 6) if rng.random() > 0.2 else (68, 92, 58)
        d.ellipse([px - rx, py - ry, px + rx, py + ry], fill=col)
    im.save(TMP_TEX_DIR / "karst_limestone.png")

    # 7. Thác nước trắng xóa ngọc bích (waterfall_foam.png)
    im = Image.new("RGB", (512, 512), (72, 164, 178))
    d = ImageDraw.Draw(im)
    rng = random.Random(707)
    for x in range(0, 512, 8):
        col = (212, 240, 246) if rng.random() > 0.35 else (112, 198, 212)
        d.rectangle([x, 0, x + rng.randint(4, 7), 511], fill=col)
    for y in range(420, 512, 10):
        ex = rng.randint(-40, 420)
        d.ellipse([ex, y, ex + rng.randint(50, 140), y + 42], fill=(242, 250, 255))
    im.save(TMP_TEX_DIR / "waterfall_foam.png")

    # 8. Mái tranh / nhà rông Tây Nguyên (bamboo_thatch.png)
    im = Image.new("RGB", (512, 512), (146, 104, 52))
    d = ImageDraw.Draw(im)
    rng = random.Random(808)
    for x in range(0, 512, 6):
        c = rng.randint(120, 172)
        d.line([(x, 0), (x + rng.randint(-4, 4), 511)], fill=(c, int(c * 0.72), int(c * 0.38)), width=3)
    for y in range(0, 512, 48):
        d.line([(0, y), (511, y)], fill=(92, 62, 28), width=3)
    im.save(TMP_TEX_DIR / "bamboo_thatch.png")

    # 9. Vôi vàng Đông Dương (colonial_yellow.png)
    im = Image.new("RGB", (512, 512), (226, 196, 122))
    d = ImageDraw.Draw(im)
    rng = random.Random(909)
    for _ in range(450):
        px, py, r = rng.randint(0, 511), rng.randint(0, 511), rng.randint(8, 26)
        c = rng.randint(208, 236)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(c, int(c * 0.87), int(c * 0.54)))
    im.save(TMP_TEX_DIR / "colonial_yellow.png")

    # 10. Bảng hiệu Sân bay & Bia Điểm Cực / Fansipan (512x128)
    font_path = REPO_ROOT / "art" / "fonts" / "BeVietnamPro-Bold.ttf"
    f_lg = ImageFont.truetype(str(font_path), 40) if font_path.exists() else ImageFont.load_default()
    plaques = [
        ("sign_noi_bai.png", "NỘI BÀI · HAN", (16, 62, 114), (242, 248, 255), (56, 189, 248)),
        ("sign_da_nang.png", "ĐÀ NẴNG · DAD", (14, 96, 118), (245, 250, 255), (250, 204, 21)),
        ("sign_cam_ranh.png", "CAM RANH · CXR", (15, 86, 132), (245, 250, 255), (94, 234, 212)),
        ("sign_tan_son_nhat.png", "TÂN SƠN NHẤT · SGN", (18, 66, 122), (245, 250, 255), (251, 191, 36)),
        ("plaque_gps_0001.png", "GPS 0001 · MŨI CÀ MAU", (148, 26, 26), (252, 214, 72), (245, 188, 60)),
        ("plaque_apachai.png", "A PA CHẢI · CỰC TÂY", (118, 24, 24), (248, 210, 74), (232, 180, 56)),
        ("plaque_muidoi.png", "MŨI ĐÔI · CỰC ĐÔNG", (16, 78, 108), (248, 224, 108), (242, 192, 68)),
        ("plaque_fansipan.png", "FANSIPAN · 3.143M", (134, 24, 24), (250, 214, 74), (238, 184, 58)),
    ]
    for fn, txt, bg, fg, border in plaques:
        pimg = Image.new("RGB", (512, 128), bg)
        pd = ImageDraw.Draw(pimg)
        pd.rectangle([6, 6, 505, 121], outline=border, width=6)
        pd.text((256, 64), txt, fill=fg, font=f_lg, anchor="mm")
        pimg.save(TMP_TEX_DIR / fn)

    # 11. Batch 2 textures: sign_bao_tang_qn.png (512x256), plaque_den_hung.png & plaque_bach_dang.png (384x112)
    f_qn = ImageFont.truetype(str(font_path), 36) if font_path.exists() else ImageFont.load_default()
    f_sub = ImageFont.truetype(str(font_path), 20) if font_path.exists() else ImageFont.load_default()
    qn_img = Image.new("RGB", (512, 256), (16, 20, 26))
    qd = ImageDraw.Draw(qn_img)
    for mx in range(0, 512, 42):
        qd.line([(mx, 0), (mx, 255)], fill=(38, 46, 58), width=2)
    for my in range(0, 256, 64):
        qd.line([(0, my), (511, my)], fill=(34, 42, 52), width=2)
    qd.rectangle([8, 8, 503, 247], outline=(110, 124, 142), width=4)
    qd.text((256, 112), "BẢO TÀNG", fill=(246, 250, 255), font=f_qn, anchor="mm")
    qd.text((256, 160), "QUẢNG NINH", fill=(246, 250, 255), font=f_qn, anchor="mm")
    qn_img.save(TMP_TEX_DIR / "sign_bao_tang_qn.png")

    f_plq = ImageFont.truetype(str(font_path), 30) if font_path.exists() else ImageFont.load_default()
    for fn, txt, bg, fg, border in [
        ("plaque_den_hung.png", "ĐỀN HÙNG", (132, 22, 22), (252, 214, 72), (242, 188, 58)),
        ("plaque_bach_dang.png", "BẠCH ĐẰNG GIANG", (42, 34, 24), (252, 214, 72), (226, 178, 56)),
        ("plaque_dbp.png", "ĐIỆN BIÊN PHỦ · 1954", (46, 34, 22), (252, 214, 72), (228, 180, 56)),
        ("plaque_ngo_mon.png", "NGỌ MÔN · HUẾ", (132, 22, 22), (252, 214, 72), (242, 188, 58)),
        ("plaque_hoang_sa.png", "HOÀNG SA · TRƯỜNG SA", (14, 54, 96), (252, 214, 72), (242, 188, 58)),
    ]:
        pimg = Image.new("RGB", (384, 112), bg)
        pd = ImageDraw.Draw(pimg)
        pd.rectangle([5, 5, 378, 106], outline=border, width=5)
        f_this = ImageFont.truetype(str(font_path), 24) if (font_path.exists() and len(txt) > 16) else f_plq
        pd.text((192, 56), txt, fill=fg, font=f_this, anchor="mm")
        pimg.save(TMP_TEX_DIR / fn)

    hn_img = Image.new("RGB", (512, 128), (142, 22, 22))
    hd = ImageDraw.Draw(hn_img)
    hd.rectangle([6, 6, 505, 121], outline=(242, 188, 58), width=6)
    hd.text((256, 64), "CỬA KHẨU HỮU NGHỊ", fill=(252, 214, 72), font=f_qn, anchor="mm")
    hn_img.save(TMP_TEX_DIR / "sign_huu_nghi.png")

    return True


def regional_mats():
    """Tạo bộ Material PBR chuẩn dùng chung cho mọi đợt sản xuất."""
    m = {
        "stone": make_pbr_mat("MAT_STONE_GRANITE", (0.60, 0.60, 0.59, 1.0), roughness=0.72),
        "stone_dark": make_pbr_mat("MAT_STONE_DARK", (0.30, 0.32, 0.35, 1.0), roughness=0.80),
        "concrete_white": make_pbr_mat("MAT_CONCRETE_WHITE", (0.90, 0.91, 0.93, 1.0), roughness=0.58),
        "plaster_white": make_pbr_mat("MAT_PLASTER_WHITE", (0.88, 0.87, 0.84, 1.0), roughness=0.68),
        "cream": make_pbr_mat("MAT_CREAM_WALL", (0.88, 0.78, 0.56, 1.0), roughness=0.64),
        "ochre": make_textured_pbr_mat("MAT_COLONIAL_YELLOW", TMP_TEX_DIR / "colonial_yellow.png", roughness=0.68),
        "wood_dark": make_pbr_mat("MAT_WOOD_IRON", (0.24, 0.14, 0.08, 1.0), roughness=0.54),
        "wood_red": make_pbr_mat("MAT_WOOD_LACQUER", (0.68, 0.11, 0.10, 1.0), roughness=0.38),
        "brick": make_pbr_mat("MAT_TERRACOTTA", (0.62, 0.22, 0.14, 1.0), roughness=0.64),
        "cham_brick": make_textured_pbr_mat("MAT_CHAM_BRICK", TMP_TEX_DIR / "cham_brick.png", roughness=0.70),
        "khmer_roof": make_textured_pbr_mat("MAT_KHMER_GOLD_ROOF", TMP_TEX_DIR / "khmer_gold_roof.png", roughness=0.40, metallic=0.20),
        "citadel_stone": make_textured_pbr_mat("MAT_STONE_CITADEL", TMP_TEX_DIR / "stone_citadel.png", roughness=0.82),
        "roof_tiles": make_textured_pbr_mat("MAT_VN_ROOF_TILES", TMP_TEX_DIR / "vn_roof_tiles.png", roughness=0.60),
        "roof_green": make_pbr_mat("MAT_ROOF_GLAZED_GREEN", (0.14, 0.44, 0.30, 1.0), roughness=0.36),
        "ridge_white": make_pbr_mat("MAT_RIDGE_STUCCO", (0.86, 0.85, 0.82, 1.0), roughness=0.68),
        "bronze": make_pbr_mat("MAT_BRONZE_DARK", (0.40, 0.26, 0.12, 1.0), roughness=0.40, metallic=0.78),
        "gold": make_pbr_mat("MAT_GOLD", (0.94, 0.74, 0.18, 1.0), roughness=0.26, metallic=0.86),
        "steel": make_pbr_mat("MAT_STEEL_POLE", (0.76, 0.81, 0.86, 1.0), roughness=0.22, metallic=0.88),
        "dark_void": make_pbr_mat("MAT_INTERIOR_DARK", (0.06, 0.06, 0.07, 1.0), roughness=0.92),
        "grass": make_pbr_mat("MAT_GRASS_HILL", (0.24, 0.52, 0.20, 1.0), roughness=0.84),
        "leaf": make_pbr_mat("MAT_TREE_FOLIAGE", (0.16, 0.44, 0.18, 1.0), roughness=0.78),
        "water_sea": make_pbr_mat("MAT_WATER_SEA", (0.09, 0.52, 0.66, 1.0), roughness=0.14, metallic=0.10),
        "water_jade": make_pbr_mat("MAT_WATER_JADE", (0.12, 0.46, 0.44, 1.0), roughness=0.12, metallic=0.10),
        "waterfall": make_textured_pbr_mat("MAT_WATERFALL_FOAM", TMP_TEX_DIR / "waterfall_foam.png", roughness=0.22),
        "karst": make_textured_pbr_mat("MAT_KARST_LIMESTONE", TMP_TEX_DIR / "karst_limestone.png", roughness=0.84),
        "thatch": make_textured_pbr_mat("MAT_BAMBOO_THATCH", TMP_TEX_DIR / "bamboo_thatch.png", roughness=0.86),
        "terminal_glass": make_textured_pbr_mat("MAT_TERMINAL_GLASS", TMP_TEX_DIR / "terminal_glass.png", roughness=0.18, metallic=0.45),
        "runway": make_textured_pbr_mat("MAT_RUNWAY_ASPHALT", TMP_TEX_DIR / "runway_asphalt.png", roughness=0.88),
        "flag_vn": make_textured_pbr_mat("MAT_FLAG_VN", TMP_TEX_DIR / "vn_flag_2x3.png", roughness=0.55),
        "led_warm": make_pbr_mat("MAT_LED_WARM", (1.0, 0.84, 0.40, 1.0), roughness=0.25, emission=(1.0, 0.78, 0.32, 1.0), emission_strength=1.4),
        "beacon_cyan": make_pbr_mat("MAT_BEACON_CYAN", (0.28, 0.84, 0.98, 1.0), roughness=0.22, emission=(0.24, 0.78, 0.98, 1.0), emission_strength=1.5),
        "beacon_red": make_pbr_mat("MAT_BEACON_RED", (0.96, 0.16, 0.16, 1.0), roughness=0.22, emission=(0.96, 0.16, 0.16, 1.0), emission_strength=1.6),
        "black_glass": make_pbr_mat("MAT_BLACK_COAL_GLASS", (0.04, 0.045, 0.055, 1.0), roughness=0.14, metallic=0.35),
        "blossom_pink": make_pbr_mat("MAT_BLOSSOM_PINK", (0.94, 0.48, 0.62, 1.0), roughness=0.74),
        "roof_yellow": make_pbr_mat("MAT_ROOF_IMPERIAL_GOLD", (0.86, 0.64, 0.14, 1.0), roughness=0.34, metallic=0.25),
        "coral_pink": make_pbr_mat("MAT_CORAL_PINK", (0.90, 0.42, 0.34, 1.0), roughness=0.48),
    }
    return m


# ---------------------------------------------------------------------------
# Các module kiến trúc vùng miền dùng chung
# ---------------------------------------------------------------------------

def create_airliner(name: str, location=(0, 0, 0), rotation=(0, 0, 0), mat_body=None, mat_tail=None, mat_glass=None, mat_dark=None, parent=None):
    """Tạo máy bay thương mại thân hẹp cân đối đỗ sân đỗ hoặc cất cánh."""
    grp = make_group(name, location=location, rotation=rotation, parent=parent)
    # Thân máy bay nằm dọc trục Y (+Y mũi -> -Y đuôi hoặc ngược lại)
    create_cylinder(f"{name}_Fuselage", 0.042, 0.042, 0.42, 12, (0, 0, 0.068), rotation=(math.radians(90), 0, 0), mat=mat_body, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_Nose", 0.042, 0.008, 0.085, 12, (0, -0.25, 0.064), rotation=(math.radians(90), 0, 0), mat=mat_body, parent=grp, bevel=0.0)
    create_crisp_box(f"{name}_Cockpit", (0.044, 0.028, 0.018), (0, -0.235, 0.082), mat=mat_glass or mat_dark, parent=grp)
    # Đôi cánh chính xuôi nhẹ
    for sx in (-1, 1):
        create_crisp_box(f"{name}_Wing_{sx}", (0.24, 0.082, 0.010), (sx * 0.145, 0.015, 0.058), rotation=(0, 0, sx * -0.26), mat=mat_body, parent=grp)
        create_cylinder(f"{name}_Eng_{sx}", 0.016, 0.016, 0.062, 8, (sx * 0.105, -0.025, 0.042), rotation=(math.radians(90), 0, 0), mat=mat_dark, parent=grp, bevel=0.0)
        create_crisp_box(f"{name}_HStab_{sx}", (0.075, 0.036, 0.007), (sx * 0.048, 0.185, 0.076), rotation=(0, 0, sx * -0.28), mat=mat_tail or mat_body, parent=grp)
    # Cánh đuôi đứng (livery nổi bật)
    create_crisp_box(f"{name}_VTail", (0.009, 0.075, 0.095), (0, 0.180, 0.125), rotation=(0.24, 0, 0), mat=mat_tail or mat_body, parent=grp)
    return grp


def create_atc_tower(name: str, height: float, location=(0, 0, 0), mat_concrete=None, mat_glass=None, mat_accent=None, parent=None):
    """Tạo đài kiểm soát không lưu đặc trưng sân bay quốc tế."""
    grp = create_empty(name, location=location, parent=parent)
    shaft_h = max(0.32, height * 0.72)
    create_cylinder(f"{name}_Base", 0.098, 0.076, 0.10, 8, (0, 0, 0.05), mat=mat_concrete, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_Shaft", 0.066, 0.056, shaft_h, 8, (0, 0, 0.08 + shaft_h * 0.5), mat=mat_concrete, parent=grp, bevel=0.0)
    neck_z = 0.08 + shaft_h
    create_cylinder(f"{name}_CabDeck", 0.062, 0.115, 0.065, 10, (0, 0, neck_z + 0.032), mat=mat_accent or mat_concrete, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_CabGlass", 0.112, 0.128, 0.082, 10, (0, 0, neck_z + 0.105), mat=mat_glass, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_CabRoof", 0.136, 0.045, 0.042, 10, (0, 0, neck_z + 0.165), mat=mat_concrete, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_Radar", 0.008, 0.004, 0.095, 6, (0, 0, neck_z + 0.228), mat=mat_accent or mat_concrete, parent=grp, bevel=0.0)
    return grp


def create_cham_tower(name: str, width: float, height: float, tiers: int = 3, location=(0, 0, 0), mat_brick=None, mat_stone=None, mat_dark=None, parent=None):
    """Tạo tháp Chăm Pa giật cấp nhọn có tai góc chạm trổ & vòm cửa giả đặc trưng."""
    grp = create_empty(name, location=location, parent=parent)
    create_crisp_box(f"{name}_Plinth", (width * 1.14, width * 1.14, 0.09), (0, 0, 0.045), mat=mat_stone or mat_brick, parent=grp)
    body_h = height * 0.44
    create_crisp_box(f"{name}_Body", (width, width, body_h), (0, 0, 0.09 + body_h * 0.5), mat=mat_brick, parent=grp)
    # 4 cửa/cửa giả nhô nhẹ + vòm nhọn Chăm
    for i in range(4):
        a = math.radians(i * 90)
        dist = width * 0.51
        px, py = math.sin(a) * dist, -math.cos(a) * dist
        door_mat = mat_dark if i == 0 else mat_brick
        create_crisp_box(f"{name}_Portal_{i}", (width * 0.42, 0.06, body_h * 0.72), (px, py, 0.09 + body_h * 0.36), rotation=(0, 0, a), mat=mat_brick, parent=grp)
        create_crisp_box(f"{name}_Door_{i}", (width * 0.22, 0.03, body_h * 0.48), (px * 1.05, py * 1.05, 0.09 + body_h * 0.24), rotation=(0, 0, a), mat=door_mat, parent=grp)

    cur_z = 0.09 + body_h
    tier_h = (height * 0.44) / max(1, tiers)
    for t in range(tiers):
        sc = 0.84 * (0.76 ** t)
        tw = width * sc
        create_crisp_box(f"{name}_Cornice_{t}", (tw * 1.08, tw * 1.08, 0.028), (0, 0, cur_z + 0.014), mat=mat_brick, parent=grp)
        create_crisp_box(f"{name}_Tier_{t}", (tw, tw, tier_h), (0, 0, cur_z + tier_h * 0.5), mat=mat_brick, parent=grp)
        # 4 tai đá tháp góc
        for cx in (-1, 1):
            for cy in (-1, 1):
                create_crisp_box(f"{name}_Horns_{t}_{cx}_{cy}", (tw * 0.18, tw * 0.18, tier_h * 0.55), (cx * tw * 0.46, cy * tw * 0.46, cur_z + tier_h * 0.70), mat=mat_brick, parent=grp)
        cur_z += tier_h

    create_cylinder(f"{name}_Finial", width * 0.14, 0.008, height * 0.11, 4, (0, 0, cur_z + height * 0.05), rotation=(0, 0, math.pi / 4), mat=mat_stone or mat_brick, parent=grp, bevel=0.0)
    return grp


def create_khmer_temple(name: str, width: float, depth: float, height: float, location=(0, 0, 0), mat_wall=None, mat_gold=None, mat_roof=None, mat_dark=None, parent=None):
    """Tạo chính điện chùa Khmer 3 tầng mái giật cấp vút nhọn chóp vàng."""
    grp = create_empty(name, location=location, parent=parent)
    plinth_h = 0.10
    create_crisp_box(f"{name}_Plinth", (width * 1.14, depth * 1.14, plinth_h), (0, 0, plinth_h * 0.5), mat=mat_wall, parent=grp)
    wall_h = height * 0.36
    create_crisp_box(f"{name}_Body", (width * 0.86, depth * 0.88, wall_h), (0, 0, plinth_h + wall_h * 0.5), mat=mat_wall, parent=grp)
    for sx in (-1, 1):
        for ky in (-0.32, 0.0, 0.32):
            create_cylinder(f"{name}_Col_{sx}_{ky:.1f}", 0.018, 0.018, wall_h + 0.02, 8, (sx * width * 0.47, ky * depth, plinth_h + wall_h * 0.5), mat=mat_gold, parent=grp, bevel=0.0)
    create_crisp_box(f"{name}_Door", (width * 0.22, 0.04, wall_h * 0.72), (0, -depth * 0.45, plinth_h + wall_h * 0.36), mat=mat_dark, parent=grp)
    cur_z = plinth_h + wall_h
    for t_idx, (sw, sd, th) in enumerate([(1.06, 1.04, height * 0.20), (0.80, 0.86, height * 0.17), (0.52, 0.62, height * 0.14)]):
        create_straight_hip_roof(f"{name}_Roof_{t_idx}", width * sw, depth * sd, th, location=(0, 0, cur_z), ridge_ratio=0.72, mat_roof=mat_roof, mat_trim=mat_gold, parent=grp)
        cur_z += th * 0.72
    create_cylinder(f"{name}_Spire", 0.026, 0.004, height * 0.20, 8, (0, 0, cur_z + height * 0.12), mat=mat_gold, parent=grp, bevel=0.0)
    return grp


def create_vn_stupa(name: str, base_w: float, stories: int, total_h: float, sides: int = 8, location=(0, 0, 0), mat_body=None, mat_roof=None, mat_trim=None, mat_dark=None, parent=None):
    """Tạo Bảo Tháp Phật giáo nhiều tầng (Chùa Bái Đính, Phước Duyên Thiên Mụ, Phổ Minh...)."""
    grp = create_empty(name, location=location, parent=parent)
    create_cylinder(f"{name}_Base", base_w * 0.62, base_w * 0.56, 0.09, sides, (0, 0, 0.045), mat=mat_trim or mat_body, parent=grp, bevel=0.0)
    cur_z = 0.09
    avail_h = total_h - 0.18
    sh = avail_h / max(1, stories)
    for st in range(stories):
        t = st / max(1, stories)
        r = base_w * 0.45 * (1.0 - 0.56 * t)
        create_cylinder(f"{name}_S{st}", r, r * 0.94, sh * 0.74, sides, (0, 0, cur_z + sh * 0.37), mat=mat_body, parent=grp, bevel=0.0)
        create_cylinder(f"{name}_R{st}", r * 1.24, r * 0.88, sh * 0.28, sides, (0, 0, cur_z + sh * 0.84), mat=mat_roof or mat_trim, parent=grp, bevel=0.0)
        if st == 0 and mat_dark:
            create_crisp_box(f"{name}_Door", (r * 0.52, 0.04, sh * 0.56), (0, -r * 0.95, cur_z + sh * 0.28), mat=mat_dark, parent=grp)
        cur_z += sh
    create_cylinder(f"{name}_Spire", base_w * 0.08, 0.005, 0.13, 8, (0, 0, cur_z + 0.065), mat=mat_trim or mat_roof, parent=grp, bevel=0.0)
    return grp


def create_steel_arch_bridge(name: str, span_w: float, arches: int, width: float, height: float, location=(0, 0, 0), mat_steel=None, mat_deck=None, mat_pier=None, parent=None):
    """Tạo cầu thép nhiều nhịp vòm kiểu Pháp (Cầu Trường Tiền, Cầu Hàm Rồng, Cầu Mường Thanh)."""
    grp = create_empty(name, location=location, parent=parent)
    deck_z = height * 0.34
    create_crisp_box(f"{name}_Deck", (span_w, width, 0.04), (0, 0, deck_z), mat=mat_deck, parent=grp)
    # Trụ cầu dưới mặt sàn
    for i in range(arches + 1):
        px = -span_w * 0.5 + (i / arches) * span_w
        create_crisp_box(f"{name}_Pier_{i}", (0.062, width * 1.04, deck_z), (px, 0, deck_z * 0.5), mat=mat_pier, parent=grp)
    # Các nhịp vòm thép parabol bên trên mặt cầu
    arch_len = span_w / arches
    arch_h = height * 0.54
    segs = 6
    for i in range(arches):
        x0 = -span_w * 0.5 + i * arch_len
        for sy in (-width * 0.44, width * 0.44):
            for k in range(segs):
                t0, t1 = k / segs, (k + 1) / segs
                tm = (t0 + t1) * 0.5
                p0_z = arch_h * math.sin(t0 * math.pi)
                p1_z = arch_h * math.sin(t1 * math.pi)
                dz = p1_z - p0_z
                dx = arch_len / segs
                ln = math.hypot(dx, dz)
                ang = math.atan2(dz, dx)
                create_crisp_box(f"{name}_Arch_{i}_{sy:.2f}_{k}", (ln * 1.06, 0.018, 0.022), (x0 + tm * arch_len, sy, deck_z + 0.02 + (p0_z + p1_z) * 0.5), rotation=(0, -ang, 0), mat=mat_steel, parent=grp)
                if k > 0 and k < segs:
                    vh = arch_h * math.sin(t0 * math.pi)
                    create_crisp_box(f"{name}_Vert_{i}_{sy:.2f}_{k}", (0.012, 0.012, vh), (x0 + t0 * arch_len, sy, deck_z + 0.02 + vh * 0.5), mat=mat_steel, parent=grp)
    return grp


def create_cable_stayed_bridge(name: str, span_w: float, pylon_h: float, width: float, location=(0, 0, 0), mat_concrete=None, mat_cable=None, mat_deck=None, parent=None):
    """Tạo cầu dây văng 2 tháp (Cầu Mỹ Thuận, Cầu Pá Uôn, cầu vượt lớn)."""
    grp = create_empty(name, location=location, parent=parent)
    deck_z = pylon_h * 0.28
    create_crisp_box(f"{name}_Deck", (span_w, width, 0.036), (0, 0, deck_z), mat=mat_deck, parent=grp)
    for sx in (-1, 1):
        px = sx * span_w * 0.24
        for sy in (-width * 0.44, width * 0.44):
            create_crisp_box(f"{name}_PylonLeg_{sx}_{sy:.2f}", (0.048, 0.042, pylon_h), (px, sy, pylon_h * 0.5), mat=mat_concrete, parent=grp)
            for ci in range(4):
                reach = (0.08 + ci * 0.065) * span_w * 0.5
                for side_x in (-1, 1):
                    tx = px + side_x * reach
                    if abs(tx) > span_w * 0.48:
                        continue
                    top_z = pylon_h * (0.94 - ci * 0.08)
                    dz = top_z - deck_z
                    dx = tx - px
                    ln = math.hypot(dx, dz)
                    ang = math.atan2(dz, dx)
                    create_crisp_box(f"{name}_Cable_{sx}_{sy:.2f}_{side_x}_{ci}", (ln, 0.006, 0.006), ((px + tx) * 0.5, sy, (deck_z + top_z) * 0.5), rotation=(0, -ang, 0), mat=mat_cable or mat_concrete, parent=grp)
        create_crisp_box(f"{name}_CrossBeam_{sx}", (0.042, width * 0.96, 0.032), (px, 0, pylon_h * 0.86), mat=mat_concrete, parent=grp)
    return grp


def create_hydro_dam(name: str, width: float, depth: float, height: float, spillways: int = 4, location=(0, 0, 0), mat_concrete=None, mat_water=None, mat_foam=None, parent=None):
    """Tạo đập thủy điện bậc thang có cửa xả tràn & hồ chứa (Hòa Bình, Sơn La, Trị An)."""
    grp = create_empty(name, location=location, parent=parent)
    create_crisp_box(f"{name}_Wall", (width, depth * 0.42, height), (0, 0.04, height * 0.5), rotation=(0.14, 0, 0), mat=mat_concrete, parent=grp)
    create_crisp_box(f"{name}_Road", (width * 1.04, depth * 0.24, 0.04), (0, 0.02, height), mat=mat_concrete, parent=grp)
    for sx in range(spillways):
        cx = -width * 0.34 + (sx / max(1, spillways - 1)) * width * 0.68
        create_crisp_box(f"{name}_Gate_{sx}", (width * 0.11, 0.04, height * 0.72), (cx, -depth * 0.16, height * 0.38), rotation=(0.24, 0, 0), mat=mat_foam or mat_water, parent=grp)
    if mat_water:
        create_crisp_box(f"{name}_Reservoir", (width * 0.96, depth * 0.36, height * 0.76), (0, depth * 0.26, height * 0.38), mat=mat_water, parent=grp)
    return grp


def create_karst_peak(name: str, rx: float, ry: float, height: float, seed: int = 1, location=(0, 0, 0), mat_rock=None, mat_foliage=None, parent=None):
    """Tạo khối núi đá vôi Karst đa mặt sắc nét + chỏm rừng xanh (Hạ Long, Tràng An, Pác Bó)."""
    rng = random.Random(seed)
    segs = 7
    rings = 4
    bm = bmesh.new()
    grid = []
    for ir in range(rings + 1):
        t = ir / rings
        r_sc = 1.0 - 0.62 * (t ** 1.35)
        z = t * height
        row = []
        for iseg in range(segs):
            a = 2.0 * math.pi * iseg / segs + (0.2 if ir % 2 else 0.0)
            jit = rng.uniform(0.82, 1.18) if ir < rings else rng.uniform(0.55, 0.85)
            row.append(bm.verts.new((rx * r_sc * jit * math.cos(a), ry * r_sc * jit * math.sin(a), z)))
        grid.append(row)
    for ir in range(rings):
        for iseg in range(segs):
            nseg = (iseg + 1) % segs
            bm.faces.new((grid[ir][iseg], grid[ir][nseg], grid[ir + 1][nseg], grid[ir + 1][iseg]))
    bm.faces.new(list(reversed(grid[0])))
    bm.faces.new(grid[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            lp[uv_layer].uv = (lp.vert.co.x * 1.4 + 0.5, lp.vert.co.z / max(0.1, height))
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    if mat_rock:
        obj.data.materials.append(mat_rock)
    link_to_parent(obj, parent)
    for p in obj.data.polygons:
        p.use_smooth = False
    if mat_foliage:
        create_cylinder(f"{name}_Cap", rx * 0.42, rx * 0.22, height * 0.14, 7, (location[0], location[1], location[2] + height * 0.94), mat=mat_foliage, parent=parent, bevel=0.0)
    return obj


def create_nha_rong(name: str, width: float, depth: float, height: float, location=(0, 0, 0), mat_wood=None, mat_thatch=None, parent=None):
    """Tạo Nhà Rông Tây Nguyên mái rìu cao vút dựng trên sàn cột gỗ."""
    grp = create_empty(name, location=location, parent=parent)
    stilt_h = height * 0.20
    floor_z = stilt_h + 0.02
    for sx in (-0.42, 0.0, 0.42):
        for sy in (-0.36, 0.36):
            create_cylinder(f"{name}_Stilt_{sx:.1f}_{sy:.1f}", 0.016, 0.016, stilt_h, 6, (sx * width, sy * depth, stilt_h * 0.5), mat=mat_wood, parent=grp, bevel=0.0)
    create_crisp_box(f"{name}_Floor", (width, depth, 0.03), (0, 0, stilt_h), mat=mat_wood, parent=grp)
    wall_h = height * 0.16
    create_crisp_box(f"{name}_Room", (width * 0.86, depth * 0.80, wall_h), (0, 0, floor_z + wall_h * 0.5), mat=mat_wood, parent=grp)
    # Mái lưỡi rìu cao chót vót (từ z = floor_z + wall_h lên height)
    roof_z0 = floor_z + wall_h
    roof_h = height - roof_z0
    create_straight_hip_roof(f"{name}_AxRoof", width * 1.12, depth * 1.08, roof_h, location=(0, 0, roof_z0), ridge_ratio=0.72, mat_roof=mat_thatch, mat_trim=mat_wood, parent=grp)
    return grp


def create_colonial_hall(name: str, width: float, depth: float, height: float, cols: int = 4, location=(0, 0, 0), mat_wall=None, mat_roof=None, mat_trim=None, mat_dark=None, parent=None):
    """Tạo công trình Đông Dương / Pháp thuộc mặt tiền cột hàng hiên (Nhà hát lớn, Ga Đà Lạt, Nhà Công tử Bạc Liêu...)."""
    grp = create_empty(name, location=location, parent=parent)
    plinth_h = 0.06
    create_crisp_box(f"{name}_Plinth", (width * 1.06, depth * 1.08, plinth_h), (0, 0, plinth_h * 0.5), mat=mat_trim or mat_wall, parent=grp)
    body_h = height * 0.56
    create_crisp_arched_wall(f"{name}_Facade", width, depth * 0.18, body_h, arch_count=max(1, cols), arch_height_ratio=0.68, arch_width_ratio=0.56, arch_shape="round", location=(0, -depth * 0.40, plinth_h), mat_wall=mat_wall, mat_recess=mat_dark, parent=grp)
    create_crisp_box(f"{name}_MainHall", (width * 0.96, depth * 0.78, body_h), (0, depth * 0.06, plinth_h + body_h * 0.5), mat=mat_wall, parent=grp)
    for i in range(cols + 1):
        cx = -width * 0.46 + (i / max(1, cols)) * width * 0.92
        create_crisp_box(f"{name}_Pil_{i}", (0.028, 0.032, body_h), (cx, -depth * 0.48, plinth_h + body_h * 0.5), mat=mat_trim or mat_wall, parent=grp)
    roof_h = height * 0.34
    create_straight_hip_roof(f"{name}_Roof", width * 1.06, depth * 1.04, roof_h, location=(0, 0, plinth_h + body_h), ridge_ratio=0.68, mat_roof=mat_roof, mat_trim=mat_trim or mat_wall, parent=grp)
    return grp


def snap_scene_above_ground():
    """Đảm bảo mọi đỉnh mesh trong scene có min Z >= 0.0 (tránh y0 < 0 khi xoay đá/thuyền/cọc)."""
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        return
    min_z = min((o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box)
    if min_z < -1e-4:
        shift = -min_z
        for o in bpy.context.scene.objects:
            if o.parent and o.parent.name in ("CORE_MAIN", "ENV_SURROUND"):
                o.location.z += shift


def add_two_sided_arched_gate(name: str, width: float, thickness: float, height: float, arch_count: int = 3, arch_height_ratio: float = 0.70, arch_width_ratio: float = 0.56, location=(0, 0, 0), rotation=(0, 0, 0), mat_wall=None, mat_recess=None, parent=None):
    """Dựng cổng vòm cuốn 2 mặt (trước + sau) không lộ mảng đen mặt sau."""
    grp = make_group(name, location=location, rotation=rotation, parent=parent)
    half_t = thickness * 0.5
    create_crisp_arched_wall(f"{name}_F", width=width, thickness=half_t, height=height, arch_count=arch_count, arch_height_ratio=arch_height_ratio, arch_width_ratio=arch_width_ratio, arch_shape="round", location=(0, -half_t * 0.5, 0), mat_wall=mat_wall, mat_recess=mat_recess, parent=grp)
    create_crisp_arched_wall(f"{name}_B", width=width, thickness=half_t, height=height, arch_count=arch_count, arch_height_ratio=arch_height_ratio, arch_width_ratio=arch_width_ratio, arch_shape="round", location=(0, half_t * 0.5, 0), rotation=(0, 0, math.pi), mat_wall=mat_wall, mat_recess=mat_recess, parent=grp)
    return grp


def add_traditional_boat(name: str, length: float = 0.34, width: float = 0.085, location=(0, 0, 0.03), rotation=(0, 0, 0), mat_hull=None, mat_sail=None, with_sail: bool = False, parent=None):
    """Dựng thuyền nan / thuyền mộc / du thuyền đáy phẳng luôn cao >= location[2]."""
    grp = make_group(name, location=location, rotation=rotation, parent=parent)
    bm = bmesh.new()
    hl, hw, hh = length * 0.5, width * 0.5, 0.034
    bot = [
        bm.verts.new((-hw * 0.55, -hl * 0.72, 0.0)),
        bm.verts.new((hw * 0.55, -hl * 0.72, 0.0)),
        bm.verts.new((hw * 0.62, hl * 0.65, 0.0)),
        bm.verts.new((-hw * 0.62, hl * 0.65, 0.0)),
    ]
    top = [
        bm.verts.new((-hw * 0.95, -hl * 0.92, hh * 1.15)),
        bm.verts.new((hw * 0.95, -hl * 0.92, hh * 1.15)),
        bm.verts.new((hw * 0.88, hl * 0.88, hh)),
        bm.verts.new((-hw * 0.88, hl * 0.88, hh)),
    ]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((bot[i], bot[ni], top[ni], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_HullMesh")
    bm.to_mesh(mesh)
    bm.free()
    hull = bpy.data.objects.new(name + "_Hull", mesh)
    if mat_hull:
        hull.data.materials.append(mat_hull)
    link_to_parent(hull, grp)
    for p in hull.data.polygons:
        p.use_smooth = False

    if with_sail:
        create_crisp_box(f"{name}_Cabin", (width * 0.62, length * 0.34, 0.045), (0, 0.02, hh + 0.02), mat=mat_hull, parent=grp)
        create_cylinder(f"{name}_Mast", 0.006, 0.005, 0.24, 6, (0, -0.02, hh + 0.12), mat=mat_hull, parent=grp, bevel=0.0)
        create_crisp_box(f"{name}_SailMain", (0.010, length * 0.44, 0.18), (0.01, -0.01, hh + 0.14), rotation=(0, 0.08, 0), mat=mat_sail, parent=grp)
    return grp


def add_bronze_statue_figure(name: str, scale: float = 1.0, location=(0, 0, 0), rotation=(0, 0, 0), mat=None, parent=None):
    """Dựng khối tượng đài anh hùng / Bác Hồ cách điệu sắc nét đứng trên bệ."""
    grp = make_group(name, location=location, rotation=rotation, parent=parent)
    s = scale
    create_cylinder(f"{name}_Robe", 0.068 * s, 0.048 * s, 0.22 * s, 8, (0, 0, 0.11 * s), mat=mat, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_Torso", 0.052 * s, 0.062 * s, 0.14 * s, 8, (0, 0, 0.28 * s), mat=mat, parent=grp, bevel=0.0)
    create_cylinder(f"{name}_Head", 0.036 * s, 0.028 * s, 0.075 * s, 8, (0, 0, 0.395 * s), mat=mat, parent=grp, bevel=0.0)
    create_crisp_box(f"{name}_Arm", (0.022 * s, 0.10 * s, 0.022 * s), (0.045 * s, -0.05 * s, 0.32 * s), rotation=(0.35, 0, -0.15), mat=mat, parent=grp)
    return grp
