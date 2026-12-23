"""Một cửa chạy bộ tạc tượng bằng blender.exe (hướng dẫn đầy đủ: docs/09-huong-dan-tac-tuong-3d-chi-tiet.md).

  $env:STATUE_WORK = "D:\\Dev_Cache\\viet-nam-du-ky-ar\\statue_work"      # ngoài OneDrive
  $B = "D:\\Blender Foundation\\Blender 5.1\\blender.exe"
  & $B --python-exit-code 1 -b -P scripts/blender/statue_sculpt/run.py -- <bước> [tham số]

Các bước:
  setup                          cài scipy + Pillow vào STATUE_WORK/pydeps (không đụng bản cài Blender)
  check                          báo đủ thư viện, dữ liệu, ảnh mẫu hay chưa
  textures                       sinh lại các ảnh vân tex_*.png trong art/statues
  figure  <nhân vật> …           tạc từng nhân vật, ảnh xem nhanh f_<nhân vật>.jpg
  statue  <id> …                 tạc cả khối: tự chạy các nhân vật còn thiếu, ghép cụm, giảm lưới, nướng, ảnh g_<id>.jpg
  pack    <id> … [q=66]          (bỏ q= thì dùng mức riêng trong TUNE) nén ảnh WebP và chép vào art/statues/<id>.glb
  scene   <id> …                 dựng bệ + cảnh, xuất public/models/landmarks/<id>.glb
  all     <id> … [q=66]          statue + pack + scene
  grid    <ảnh thật> [bước]      kẻ lưới toạ độ điểm ảnh lên ảnh thật để đo đường viền
  view    <tệp.glb> [yaw,pitch,x,y,z,cỡ …] [photo=ảnh thật]   chụp mô hình ở các góc, đặt cạnh ảnh thật
"""
import os
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from paths import HI, OUT, REPO, WORK  # noqa: E402

DEPS = WORK / "pydeps"
if DEPS.exists():
    sys.path.insert(0, str(DEPS))
# nhân vật cần cho từng khối; khối đá (lang_son_l2) không cần nhân vật
FIGURES = {
    "nghe_an_l2": ["nghe_an"], "phu_tho_l2": ["hoa_binh"], "gia_lai_l2": ["gl_qt"], "tay_ninh_l3": ["tn_ba"], "da_nang_l2": ["dn_ba"], "lang_son_l2": [],
    "lai_chau_l3": ["lc_officer", "lc_woman", "lc_mong", "lc_girl", "lc_uncle", "lc_man"], "hai_phong_l3": ["bd_le", "bd_ngo", "bd_tran"],
    "quang_ngai_l3": ["hs_left", "hs_mid", "hs_right"], "dien_bien_l3": ["db_a", "db_b", "db_c", "db_child"], "dong_nai_l2": ["dx_mid", "dx_left", "dx_right"],
    "ha_tinh_l3": ["dl_front", "dl_left", "dl_top"],   # quang_ninh_l3, cao_bang_l2, dong_thap_l1, ha_tinh_l3_doi: không cần nhân vật
}
EXTRA = {"ha_tinh_l3": ["ha_tinh_l3_doi"], "lao_cai_l3": ["lao_cai_l3_phat"]}   # khối tạc phụ đi kèm (đồi thông sau sa bàn, tượng Phật Fansipan)
# khối địa hình (núi, rừng, hang, ghềnh) tạc bằng terrains.py, không cần nhân vật
TERRAINS = ("ninh_binh_l3", "thai_nguyen_l3", "cao_bang_l3", "lai_chau_l2", "quang_ninh_l2", "thanh_hoa_l1", "quang_tri_l3", "lao_cai_l3", "lao_cai_l3_phat", "cuc_dong")
# cỡ ảnh nướng (SZ) và mức nén riêng của từng khối: Q màu, QN normal, CPX/NPX cỡ ảnh tối đa
TUNE = {
    "quang_ninh_l3": dict(Q=39), "cao_bang_l2": dict(Q=48, QN=38, CPX=768, NPX=768),
    "ha_tinh_l3": dict(SZ=512, Q=52, QN=46), "ha_tinh_l3_doi": dict(SZ=512, Q=52, QN=45), "dong_thap_l1": dict(SZ=512, Q=72, QN=62),
    # địa hình (terrains.py)
    "ninh_binh_l3": dict(SZ=1024, Q=45, QN=39, CPX=768, NPX=640),
    "thai_nguyen_l3": dict(SZ=1024, Q=66, QN=60, CPX=768, NPX=640),
    "cao_bang_l3": dict(SZ=1024, Q=72, QN=66, CPX=768, NPX=640),
    "lai_chau_l2": dict(SZ=1024, Q=69, QN=63, CPX=768, NPX=640),
    "quang_ninh_l2": dict(SZ=1024, Q=75, QN=69, CPX=768, NPX=640),
    "thanh_hoa_l1": dict(SZ=1024, Q=75, QN=69, CPX=768, NPX=640),
    "quang_tri_l3": dict(SZ=1024, Q=69, QN=63, CPX=768, NPX=640),
    "lao_cai_l3": dict(SZ=1024, Q=45, QN=39, CPX=768, NPX=640),
    "cuc_dong": dict(SZ=1024, Q=75, QN=69, CPX=768, NPX=640),
    "lao_cai_l3_phat": dict(SZ=512, Q=45, QN=42, CPX=256, NPX=384),
}


def tuned(lid, q=None):
    for k in ("SZ", "Q", "QN", "CPX", "NPX"):
        os.environ.pop(k, None)
    os.environ.update({k: str(v) for k, v in TUNE.get(lid, {}).items()})
    if q or "Q" not in os.environ:
        os.environ["Q"] = str(q or 66)

PROPS = ("gl_qt", "tn_ba", "dn_ba")


def call(script, *args):
    """chạy một tệp như chương trình chính với đúng tham số"""
    old = sys.argv
    sys.argv = [str(script), *map(str, args)]
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        sys.argv = old


def need(path, what):
    if not Path(path).exists():
        raise SystemExit(f"[run] LỖI: không tạo được {what}: {path}")


def setup():
    py = next((p for p in (Path(sys.prefix) / "bin" / "python.exe", Path(sys.prefix) / "python.exe", Path(sys.executable)) if p.exists() and p.stem.startswith("python")), None)
    if py is None:
        raise SystemExit("[run] LỖI: không thấy Python đi kèm Blender")
    subprocess.run([str(py), "-m", "pip", "install", "--upgrade", "--no-deps", "--target", str(DEPS), "scipy", "pillow"], check=True)
    print("[run] đã cài vào", DEPS)


def check():
    import importlib
    ok = True
    for name in ("bpy", "numpy", "scipy", "PIL"):
        try:
            print("[run]", name, getattr(importlib.import_module(name), "__version__", "có"))
        except ImportError as e:
            ok = False
            print("[run] THIẾU", name, e)
    for p in (HERE / "mh_cc0.npz", REPO / "art" / "imports" / "sketchfab", REPO / "art" / "statues"):
        ok &= p.exists()
        print("[run]", "có " if p.exists() else "THIẾU", p)
    print("[run] STATUE_WORK =", WORK)
    if "OneDrive" in str(WORK):
        ok = False
        print("[run] LỖI: STATUE_WORK đang nằm trong OneDrive, hãy đổi chỗ khác")
    if not ok:
        raise SystemExit("[run] chưa đủ điều kiện")
    print("[run] ĐỦ ĐIỀU KIỆN")


def figure(names):
    if names and not all((WORK / f"prop{i}.npz").exists() for i in range(3)):
        call(HERE / "extract_props.py")
    for n in names:
        call(HERE / ("props.py" if n in PROPS else "runfig.py"), n)
        need(HI / f"{n}.npz", f"nhân vật {n}")


def statue(ids):
    for lid in ids:
        figure([n for n in FIGURES.get(lid, []) if not (HI / f"{n}.npz").exists()])
        if FIGURES.get(lid) and not (HI / "heads.json").exists():
            call(HERE / "heads.py")
        for part in [lid, *EXTRA.get(lid, [])]:
            tuned(part)
            call(HERE / ("terrains.py" if part in TERRAINS else "groups.py"), part)
            need(OUT / f"{part}.glb", f"tượng {part}")


def pack(ids, q):
    for lid in [p for i in ids for p in [i, *EXTRA.get(i, [])]]:
        tuned(lid, q)
        call(HERE / "reenc.py", OUT / f"{lid}.glb", REPO / "art" / "statues" / f"{lid}.glb")
        if lid == "cao_bang_l2":                       # ảnh mặt hồ vẽ kèm lúc tạc thác
            shutil.copyfile(OUT / "tex_bg_ho.png", REPO / "art" / "statues" / "tex_bg_ho.png")


def scene(ids):
    call(HERE.parent / "build_statue_scenes.py", "--", *ids)


def grid(photo, step=50):
    from PIL import Image, ImageDraw
    im = Image.open(photo).convert("RGB")
    k = max(1, round(1600 / im.width))
    im = im.resize((im.width * k, im.height * k))
    d = ImageDraw.Draw(im)
    for a in range(0, max(im.size) // k, step):
        col = (255, 60, 60) if a % (step * 2) == 0 else (255, 210, 60)
        d.line((a * k, 0, a * k, im.height), fill=col)
        d.line((0, a * k, im.width, a * k), fill=col)
        d.text((a * k + 3, 2), str(a), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((3, a * k + 2), str(a), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    out = WORK / f"grid_{Path(photo).stem}.png"
    im.save(out)
    print("[run] số ghi trên lưới là toạ độ điểm ảnh của ảnh gốc →", out)


def view(args):
    import math
    import bpy
    from mathutils import Vector
    from PIL import Image, ImageOps
    from rview import clear
    photo = next((a[6:] for a in args if a.startswith("photo=")), None)
    glb = Path(args[0])
    shots = [tuple(map(float, a.split(","))) for a in args[1:] if not a.startswith("photo=")]
    clear()
    bpy.ops.import_scene.gltf(filepath=str(glb))
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box]
    lo, hi = Vector(map(min, zip(*pts))), Vector(map(max, zip(*pts)))
    mid, size = (lo + hi) / 2, max(hi - lo) * 1.25
    shots = shots or [(0, 12, *mid, size), (-35, 18, *mid, size), (90, 12, *mid, size), (180, 15, *mid, size)]
    sc = bpy.context.scene
    sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.view_transform = "CYCLES", 24, True, "Standard"
    sc.render.resolution_x = sc.render.resolution_y = 700
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.72, .77, .84, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 3
    ims = [ImageOps.pad(Image.open(photo).convert("RGB"), (700, 700), color=(230, 230, 230))] if photo else []
    for k, (yaw, pitch, x, y, z, s) in enumerate(shots):
        a, e = math.radians(yaw), math.radians(pitch)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = Vector((x, y, z)) + d * s * 60 / 36
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        sun.rotation_euler = (-Vector((math.sin(a - .75), -math.cos(a - .75), .95))).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(WORK / f"_view{k}.png")
        bpy.ops.render.render(write_still=True)
        ims.append(Image.open(sc.render.filepath).convert("RGB"))
    sheet = Image.new("RGB", (700 * len(ims), 700))
    for k, im in enumerate(ims):
        sheet.paste(im, (700 * k, 0))
    out = WORK / f"view_{glb.stem}.jpg"
    sheet.save(out, quality=90)
    print("[run] ảnh xem:", out)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if not argv:
        raise SystemExit(__doc__)
    step, rest = argv[0], argv[1:]
    quality = next((int(a[2:]) for a in rest if a.startswith("q=")), None)
    ids = [a for a in rest if not a.startswith("q=")]
    if step == "setup": setup()
    elif step == "check": check()
    elif step == "textures": call(HERE / "make_textures.py")
    elif step == "figure": figure(ids)
    elif step == "statue": statue(ids)
    elif step == "pack": pack(ids, quality)
    elif step == "scene": scene(ids)
    elif step == "all": statue(ids); pack(ids, quality); scene(ids)
    elif step == "grid": grid(ids[0], int(ids[1]) if len(ids) > 1 else 50)
    elif step == "view": view(rest)
    else: raise SystemExit(__doc__)
