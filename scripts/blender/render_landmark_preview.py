"""
Render ảnh xem trước 4 góc (Chính diện · Nghiêng 3/4 · Bên phải · Sau 3/4) cho file .glb
bằng Blender 5.1.2 (BLENDER_EEVEE) và ghép thành lưới 960x960; đồng thời hỗ trợ tạo
Contact Sheet đối chiếu ảnh thật Wikimedia vs Render 3D khi chạy bằng system Python + PIL.

Cách chạy trên Blender (MSI):
  & "D:\\Blender Foundation\\Blender 5.1\\blender.exe" -b -P scripts/blender/render_landmark_preview.py -- --glb public/models/landmarks/ha_noi_l1.glb --out art/previews/landmarks/ha_noi_l1.png

Cách ghép Contact Sheet đối chiếu ảnh thật (system Python):
  python scripts/blender/render_landmark_preview.py --contact-sheet
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--glb", help="Đường dẫn tới 1 file .glb cần render 4 góc")
    p.add_argument("--out", help="Đường dẫn ảnh PNG đầu ra")
    p.add_argument("--title", default="", help="Tiêu đề hiển thị")
    p.add_argument("--version", default="v2.0 (2026-12-22)", help="Phiên bản đóng dấu")
    p.add_argument("--all-pilot", action="store_true", help="Render đủ 8 model chạy thử Đợt 1")
    p.add_argument("--contact-sheet", action="store_true", help="Ghép bảng đối chiếu ảnh thật vs 3D (chạy bằng system Python)")
    p.add_argument("--stamp-ids", help="Đóng dấu tên địa danh & phiên bản lên PNG 4 góc (system Python)")
    p.add_argument("--batch-ids", help="Render 4 góc hàng loạt nhiều id trong 1 lần chạy Blender")
    p.add_argument("--compare-ids", help="Danh sách id (cách nhau dấu phẩy) để ghép bảng đối chiếu Ảnh thật vs 3D")
    p.add_argument("--compare-out", help="Đường dẫn PNG đầu ra cho --compare-ids")
    p.add_argument("--compare-title", default="ĐỐI CHIẾU ẢNH THẬT CẠNH ẢNH KHỐI 3D", help="Tiêu đề bảng đối chiếu")
    return p.parse_args(argv)


def _load_lore_names(repo_root: Path) -> dict[str, str]:
    lore_path = repo_root / "data" / "landmarks_lore.json"
    names: dict[str, str] = {}
    if not lore_path.exists():
        return names
    lore = json.loads(lore_path.read_text(encoding="utf-8"))
    for arr in (lore.get("provinces") or {}).values():
        for item in arr:
            if item.get("id"):
                names[item["id"]] = item.get("name", item["id"])
    specials = lore.get("specials") or {}
    if isinstance(specials, dict):
        for k, v in specials.items():
            if isinstance(v, dict):
                names[v.get("id", k)] = v.get("name", k)
    return names


def stamp_preview_headers(ids: list[str], version: str = "v2.0 (2026-12-22)"):
    from PIL import Image, ImageDraw, ImageFont

    repo_root = Path(__file__).resolve().parent.parent.parent
    previews_dir = repo_root / "art" / "previews" / "landmarks"
    lore_names = _load_lore_names(repo_root)
    font_path = repo_root / "art" / "fonts" / "BeVietnamPro-Bold.ttf"
    font = ImageFont.truetype(str(font_path), 19) if font_path.exists() else ImageFont.load_default()
    banner_h = 44

    for lid in ids:
        png_p = previews_dir / f"{lid}.png"
        if not png_p.exists():
            continue
        img = Image.open(png_p).convert("RGBA")
        # Nếu ảnh đã đóng dấu trước đó (chiều cao 1004) thì thay thế phần thanh tiêu đề phía trên
        if img.height == 960 + banner_h:
            body = img.crop((0, banner_h, img.width, img.height))
        else:
            body = img.resize((960, 960), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (960, 960 + banner_h), (24, 34, 48, 255))
        canvas.paste(body, (0, banner_h))
        draw = ImageDraw.Draw(canvas)
        title = lore_names.get(lid, lid)
        txt = f"{lid} · {title} · {version}"
        draw.text((16, 11), txt, fill=(250, 212, 72, 255), font=font)
        canvas.save(png_p, format="PNG")
    print(f"[stamp_headers] OK -> {len(ids)} ảnh")


def render_4views_in_blender(glb_path: Path, out_png: Path):
    import bpy
    import numpy as np
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 24
    scene.render.resolution_x = 480
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    scene.view_settings.exposure = -0.12

    # Nền studio sáng ấm giúp nhìn rõ cả khối tối, tượng đá và mái ngói đỏ
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.80, 0.84, 0.89, 1.0)
        bg.inputs["Strength"].default_value = 0.56

    bpy.ops.import_scene.gltf(filepath=str(glb_path))

    # Tính bounding box toàn bộ mesh
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError(f"Không có mesh trong {glb_path}")

    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    for obj in meshes:
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, wc.x)
            min_v.y = min(min_v.y, wc.y)
            min_v.z = min(min_v.z, wc.z)
            max_v.x = max(max_v.x, wc.x)
            max_v.y = max(max_v.y, wc.y)
            max_v.z = max(max_v.z, wc.z)

    center = (min_v + max_v) * 0.5
    size = max_v - min_v
    radius = max(size.length * 0.5, 0.45)

    # Bàn đá studio sáng ấm dưới đáy
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=max(1.2, max(size.x, size.y) * 1.15), depth=0.06, location=(center.x, center.y, min_v.z - 0.032))
    floor = bpy.context.active_object
    floor_mat = bpy.data.materials.new("PreviewFloor")
    floor_mat.use_nodes = True
    bsdf = floor_mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.72, 0.70, 0.66, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    floor.data.materials.append(floor_mat)

    # Ánh sáng 3 điểm lệch 45° tạo chiều sâu điêu khắc rõ nét (không phẳng/bạc màu)
    def add_sun(name, energy, rot_deg, color=(1.0, 0.98, 0.95)):
        ld = bpy.data.lights.new(name, type="SUN")
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lo)
        return lo

    add_sun("KeySun", 2.45, (46, 0, -45), (1.0, 0.96, 0.89))
    add_sun("FillSun", 0.45, (58, -10, 125), (0.76, 0.86, 1.0))
    add_sun("RimSun", 0.65, (38, 0, -155), (1.0, 0.95, 0.88))

    # Camera nhắm vào center (~80% khung hình)
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 46
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    target = bpy.data.objects.new("CamTarget", None)
    target.location = (center.x, center.y, center.z + size.z * 0.03)
    scene.collection.objects.link(target)
    cns = cam_obj.constraints.new(type="TRACK_TO")
    cns.target = target
    cns.track_axis = "TRACK_NEGATIVE_Z"
    cns.up_axis = "UP_Y"

    dist = radius * 2.04
    # Trong Blender: -Y là mặt trước, +X bên phải, +Z lên trên
    view_angles = [
        ("front", 0, 18),         # 1. Chính diện (-Y nhìn vào)
        ("iso34", -38, 28),       # 2. Nghiêng 3/4 trên cao
        ("side", -88, 20),        # 3. Cạnh bên phải
        ("back34", -142, 30),     # 4. Góc sau 3/4
    ]

    out_png.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = out_png.parent / "_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    tile_arrays = []

    for idx, (tag, az_deg, el_deg) in enumerate(view_angles):
        az = math.radians(az_deg)
        el = math.radians(el_deg)
        cam_x = center.x + dist * math.cos(el) * math.sin(-az)
        cam_y = center.y - dist * math.cos(el) * math.cos(az)
        cam_z = center.z + dist * math.sin(el)
        cam_obj.location = (cam_x, cam_y, cam_z)
        tmp_file = tmp_dir / f"{out_png.stem}_{idx}_{tag}.png"
        scene.render.filepath = str(tmp_file)
        bpy.ops.render.render(write_still=True)

        img = bpy.data.images.load(str(tmp_file), check_existing=False)
        arr = np.array(img.pixels[:], dtype=np.float32).reshape((480, 480, 4))
        tile_arrays.append(arr)
        bpy.data.images.remove(img)
        try:
            tmp_file.unlink()
        except OSError:
            pass

    # Ghép lưới 2x2 (960x960) — lưu ý OpenGL origin ở bottom-left trong bpy.data.images
    canvas = np.zeros((960, 960, 4), dtype=np.float32)
    # Hàng trên (y=480..960): front (trái), iso34 (phải)
    canvas[480:960, 0:480] = tile_arrays[0]
    canvas[480:960, 480:960] = tile_arrays[1]
    # Hàng dưới (y=0..480): side (trái), back34 (phải)
    canvas[0:480, 0:480] = tile_arrays[2]
    canvas[0:480, 480:960] = tile_arrays[3]

    out_img = bpy.data.images.new("GridOut", width=960, height=960, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = str(out_png)
    out_img.file_format = "PNG"
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[render_preview] OK -> {out_png}")


def build_contact_sheet_with_pil():
    from PIL import Image, ImageDraw, ImageFont

    repo_root = Path(__file__).resolve().parent.parent.parent
    previews_dir = repo_root / "art" / "previews" / "landmarks"
    refs_dir = repo_root / "art" / "references" / "landmarks"
    font_path = repo_root / "art" / "fonts" / "BeVietnamPro-Bold.ttf"
    font_reg_path = repo_root / "art" / "fonts" / "BeVietnamPro-Regular.ttf"
    font_title = ImageFont.truetype(str(font_path), 24) if font_path.exists() else ImageFont.load_default()
    font_sub = ImageFont.truetype(str(font_reg_path), 17) if font_reg_path.exists() else ImageFont.load_default()

    pilot_items = [
        ("cuc_bac", "Cực Bắc · Cột Cờ Lũng Cú", "specials/cuc_bac.glb"),
        ("ha_noi_l1", "Hà Nội L1 · Chùa Một Cột", "landmarks/ha_noi_l1.glb"),
        ("ha_noi_l2", "Hà Nội L2 · Khuê Văn Các", "landmarks/ha_noi_l2.glb"),
        ("ha_noi_l3", "Hà Nội L3 · Tháp Rùa & Cầu Thê Húc", "landmarks/ha_noi_l3.glb"),
        ("da_nang_l2", "Đà Nẵng L2 · Chùa Linh Ứng & Phật Bà Sơn Trà", "landmarks/da_nang_l2.glb"),
        ("da_nang_l3", "Đà Nẵng L3 · Chùa Cầu Hội An", "landmarks/da_nang_l3.glb"),
        ("tp_hcm_l1", "TP.HCM L1 · Chợ Bến Thành", "landmarks/tp_hcm_l1.glb"),
        ("tp_hcm_l2", "TP.HCM L2 · Dinh Độc Lập", "landmarks/tp_hcm_l2.glb"),
        ("tp_hcm_l3", "TP.HCM L3 · Tòa Tháp Landmark 81", "landmarks/tp_hcm_l3.glb"),
    ]

    row_h = 340
    col_w = 1380
    sheet = Image.new("RGB", (col_w, row_h * len(pilot_items) + 64), (245, 240, 232))
    draw = ImageDraw.Draw(sheet)
    draw.rectangle([0, 0, col_w, 60], fill=(30, 41, 59))
    draw.text((24, 16), "ĐỐI CHIẾU 9 MÔ HÌNH 3D ĐỢT 1 (TRÁI: ẢNH THẬT WIKIMEDIA · PHẢI: RENDER 4 GÓC BLENDER)", fill=(250, 204, 21), font=font_title)

    for idx, (lid, label, rel_glb) in enumerate(pilot_items):
        y0 = 64 + idx * row_h
        draw.rectangle([12, y0 + 6, col_w - 12, y0 + row_h - 6], fill=(255, 255, 255), outline=(203, 213, 225), width=2)
        draw.text((28, y0 + 16), f"{idx + 1}. {label}", fill=(15, 23, 42), font=font_title)

        glb_file = repo_root / "public" / "models" / rel_glb
        info_txt = f"File: {rel_glb} ({glb_file.stat().st_size / 1024:.1f} KB)" if glb_file.exists() else "Chưa có GLB"
        draw.text((28, y0 + 48), info_txt, fill=(71, 85, 105), font=font_sub)

        ref_file = refs_dir / lid / "ref_01.jpg"
        if ref_file.exists():
            ref_img = Image.open(ref_file).convert("RGB")
            ref_img.thumbnail((390, 245), Image.Resampling.LANCZOS)
            sheet.paste(ref_img, (28, y0 + 78))

        prev_file = previews_dir / f"{lid}.png"
        if prev_file.exists():
            p_img = Image.open(prev_file).convert("RGB")
            # Cắt 2 góc trên (Chính diện + 3/4) và 1 góc dưới (Bên) để phóng to rõ
            front = p_img.crop((0, 0, 480, 480)).resize((250, 250), Image.Resampling.LANCZOS)
            iso = p_img.crop((480, 0, 960, 480)).resize((250, 250), Image.Resampling.LANCZOS)
            side = p_img.crop((0, 480, 480, 960)).resize((250, 250), Image.Resampling.LANCZOS)
            sheet.paste(front, (460, y0 + 74))
            sheet.paste(iso, (728, y0 + 74))
            sheet.paste(side, (996, y0 + 74))

    out_sheet = previews_dir / "batch1_pilot_contact_sheet.png"
    out_sheet.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_sheet, format="PNG")
    print(f"[contact_sheet] OK -> {out_sheet}")


def build_compare_sheet_with_pil(ids: list[str], out_sheet: Path, title_txt: str):
    from PIL import Image, ImageDraw, ImageFont

    repo_root = Path(__file__).resolve().parent.parent.parent
    previews_dir = repo_root / "art" / "previews" / "landmarks"
    refs_dir = repo_root / "art" / "references" / "landmarks"
    lore_names = _load_lore_names(repo_root)
    font_path = repo_root / "art" / "fonts" / "BeVietnamPro-Bold.ttf"
    font_reg_path = repo_root / "art" / "fonts" / "BeVietnamPro-Regular.ttf"
    font_title = ImageFont.truetype(str(font_path), 22) if font_path.exists() else ImageFont.load_default()
    font_sub = ImageFont.truetype(str(font_reg_path), 16) if font_reg_path.exists() else ImageFont.load_default()

    row_h = 340
    col_w = 1480
    sheet = Image.new("RGB", (col_w, row_h * len(ids) + 64), (244, 241, 235))
    draw = ImageDraw.Draw(sheet)
    draw.rectangle([0, 0, col_w, 60], fill=(24, 34, 48))
    draw.text((22, 16), title_txt, fill=(250, 204, 21), font=font_title)

    for idx, lid in enumerate(ids):
        y0 = 64 + idx * row_h
        draw.rectangle([10, y0 + 6, col_w - 10, y0 + row_h - 6], fill=(255, 255, 255), outline=(203, 213, 225), width=2)
        name = lore_names.get(lid, lid)
        glb_file = repo_root / "public" / "models" / ("specials" if (lid.startswith("cuc_") or lid.startswith("sb_")) else "landmarks") / f"{lid}.glb"
        kb_txt = f"{glb_file.stat().st_size / 1024:.1f} KB" if glb_file.exists() else "thiếu GLB"
        draw.text((24, y0 + 14), f"{idx + 1}. {lid} · {name} ({kb_txt})", fill=(15, 23, 42), font=font_title)

        # Cột 1 & 2: Ảnh thật Wikimedia / Báo chí
        ref1 = refs_dir / lid / "ref_01.jpg"
        ref2 = refs_dir / lid / "ref_02.jpg"
        for ci, (rp, x_pos, lbl) in enumerate([(ref1, 24, "Ảnh thật 1"), (ref2, 384, "Ảnh thật 2")]):
            draw.text((x_pos, y0 + 46), lbl, fill=(71, 85, 105), font=font_sub)
            if rp.exists():
                rim = Image.open(rp).convert("RGB")
                rim.thumbnail((340, 250), Image.Resampling.LANCZOS)
                sheet.paste(rim, (x_pos, y0 + 70))
            else:
                draw.rectangle([x_pos, y0 + 70, x_pos + 330, y0 + 310], outline=(220, 38, 38), width=2)
                draw.text((x_pos + 24, y0 + 180), f"Chưa có {rp.name}", fill=(185, 28, 28), font=font_sub)

        # Cột 3 & 4: Render 3D Chính diện & Chéo 3/4
        prev_file = previews_dir / f"{lid}.png"
        draw.text((760, y0 + 46), "3D Chính diện (-Y)", fill=(15, 118, 110), font=font_sub)
        draw.text((1115, y0 + 46), "3D Nghiêng 3/4", fill=(15, 118, 110), font=font_sub)
        if prev_file.exists():
            p_img = Image.open(prev_file).convert("RGB")
            y_off = 44 if p_img.height >= 1000 else 0
            front = p_img.crop((0, y_off, 480, y_off + 480)).resize((330, 260), Image.Resampling.LANCZOS)
            iso = p_img.crop((480, y_off, 960, y_off + 480)).resize((330, 260), Image.Resampling.LANCZOS)
            sheet.paste(front, (760, y0 + 68))
            sheet.paste(iso, (1115, y0 + 68))

    out_sheet.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_sheet, format="PNG")
    print(f"[compare_sheet] OK -> {out_sheet}")


def main():
    args = parse_args()
    if args.stamp_ids:
        want = [s.strip() for s in args.stamp_ids.split(",") if s.strip()]
        stamp_preview_headers(want, version=args.version)
        return
    if args.compare_ids:
        want = [s.strip() for s in args.compare_ids.split(",") if s.strip()]
        out_p = Path(args.compare_out).resolve() if args.compare_out else (Path(__file__).resolve().parent.parent.parent / "art" / "previews" / "landmarks" / "compare_sheet.png")
        build_compare_sheet_with_pil(want, out_p, args.compare_title)
        return
    if args.contact_sheet:
        build_contact_sheet_with_pil()
        return

    repo_root = Path(__file__).resolve().parent.parent.parent
    if args.batch_ids:
        for lid in [s.strip() for s in args.batch_ids.split(",") if s.strip()]:
            sub = "specials" if lid.startswith(("cuc_", "sb_")) else "landmarks"
            glb_p = repo_root / "public" / "models" / sub / f"{lid}.glb"
            png_p = repo_root / "art" / "previews" / "landmarks" / f"{lid}.png"
            if glb_p.exists():
                render_4views_in_blender(glb_p.resolve(), png_p.resolve())
        return
    if args.all_pilot:
        targets = [
            (repo_root / "public/models/specials/cuc_bac.glb", repo_root / "art/previews/landmarks/cuc_bac.png"),
            (repo_root / "public/models/landmarks/ha_noi_l1.glb", repo_root / "art/previews/landmarks/ha_noi_l1.png"),
            (repo_root / "public/models/landmarks/ha_noi_l2.glb", repo_root / "art/previews/landmarks/ha_noi_l2.png"),
            (repo_root / "public/models/landmarks/ha_noi_l3.glb", repo_root / "art/previews/landmarks/ha_noi_l3.png"),
            (repo_root / "public/models/landmarks/da_nang_l2.glb", repo_root / "art/previews/landmarks/da_nang_l2.png"),
            (repo_root / "public/models/landmarks/da_nang_l3.glb", repo_root / "art/previews/landmarks/da_nang_l3.png"),
            (repo_root / "public/models/landmarks/tp_hcm_l1.glb", repo_root / "art/previews/landmarks/tp_hcm_l1.png"),
            (repo_root / "public/models/landmarks/tp_hcm_l2.glb", repo_root / "art/previews/landmarks/tp_hcm_l2.png"),
            (repo_root / "public/models/landmarks/tp_hcm_l3.glb", repo_root / "art/previews/landmarks/tp_hcm_l3.png"),
        ]
        for glb_p, png_p in targets:
            if glb_p.exists():
                render_4views_in_blender(glb_p.resolve(), png_p.resolve())
        return

    if not args.glb or not args.out:
        raise SystemExit("Cần truyền --glb và --out (hoặc --all-pilot / --contact-sheet / --compare-ids / --stamp-ids).")
    render_4views_in_blender(Path(args.glb).resolve(), Path(args.out).resolve())


if __name__ == "__main__":
    main()
