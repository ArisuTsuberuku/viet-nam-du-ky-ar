"""
Dựng Bộ Nhà & Kỳ Quan 3 Cấp + Biểu Tượng Ô Chức Năng bằng Blender 5.1.2 (Headless bpy)
xuất ra public/models/houses_kit.glb (đạt Bevel + Weighted Normals & chuẩn MAT_* trong art/preset.json):
  - HOUSE_STAGE_1 : Nhà phố di sản 1 tầng (bậc đá, hiên cột, cửa vòm đèn ấm, mái ngói 2 dốc)
  - HOUSE_STAGE_2 : Biệt thự di sản 2 tầng (hành lang, ban công đồng, mái chồng diêm, cây xanh)
  - HOUSE_STAGE_3 : Kỳ quan Lầu Vàng 3 tầng bát giác (bệ 2 bậc, lầu bát giác, chóp vàng phát sáng)
  - FUNC_AIRPORT  : Mô hình Máy bay đồng trên đài hàng không
  - FUNC_EXTREME  : Đài Cột mốc Điểm Cực + Cờ đỏ sao vàng
  - FUNC_CHANCE   : Huy hiệu Cơ Hội trên bệ đồng
  - FUNC_CHEST    : Rương Khí Vận gỗ bọc đai đồng

Chạy bằng lệnh (HOANGLINH-PC):
  & "D:\\Blender\\blender.exe" -b -P scripts/blender/build_houses_kit.py
"""
import json
import math
import os
import sys
import bpy
import bmesh

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(THIS_DIR, "..", ".."))
OUT_DIR = os.path.join(REPO_ROOT, "public", "models")
PRESET_JSON = os.path.join(REPO_ROOT, "art", "preset.json")

if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from lib_diorama import (
    clear_scene,
    create_box,
    create_cylinder,
    create_empty,
    export_glb,
    link_to_parent,
    make_pbr_mat,
)


def make_house_materials(preset):
    m = preset.get("materials", {})
    def r(name, d): return m.get(name, {}).get("roughness", d)
    def mt(name, d): return m.get(name, {}).get("metallic", d)

    return {
        "wall": make_pbr_mat("MAT_HOUSE_WALL", (0.95, 0.90, 0.80, 1.0), r("MAT_HOUSE_WALL", 0.60), mt("MAT_HOUSE_WALL", 0.0)),
        "roof": make_pbr_mat("MAT_HOUSE_ROOF", (0.74, 0.22, 0.14, 1.0), r("MAT_HOUSE_ROOF", 0.50), mt("MAT_HOUSE_ROOF", 0.02)),
        "wood": make_pbr_mat("MAT_HOUSE_WOOD", (0.42, 0.24, 0.11, 1.0), r("MAT_HOUSE_WOOD", 0.55), mt("MAT_HOUSE_WOOD", 0.04)),
        "glass": make_pbr_mat("MAT_HOUSE_GLASS", (0.35, 0.72, 0.90, 1.0), r("MAT_HOUSE_GLASS", 0.16), mt("MAT_HOUSE_GLASS", 0.25)),
        "tree": make_pbr_mat("MAT_TREE_FOLIAGE", (0.20, 0.58, 0.26, 1.0), r("MAT_TREE_FOLIAGE", 0.72), mt("MAT_TREE_FOLIAGE", 0.0)),
        "stone": make_pbr_mat("MAT_STONE", (0.62, 0.63, 0.64, 1.0), r("MAT_STONE", 0.70), mt("MAT_STONE", 0.0)),
        "brass": make_pbr_mat("MAT_BRASS_TRIM", (0.85, 0.66, 0.22, 1.0), r("MAT_BRASS_TRIM", 0.26), mt("MAT_BRASS_TRIM", 0.90)),
        "gold": make_pbr_mat("MAT_GOLD", (0.96, 0.78, 0.20, 1.0), r("MAT_GOLD", 0.25), mt("MAT_GOLD", 0.85), emission=(0.96, 0.78, 0.20, 1.0), emission_strength=0.45),
        "led": make_pbr_mat("MAT_LED_WARM", (1.0, 0.80, 0.36, 1.0), r("MAT_LED_WARM", 0.30), 0.0, emission=(1.0, 0.78, 0.32, 1.0), emission_strength=1.35),
        "flag_red": make_pbr_mat("MAT_FLAG_RED", (0.82, 0.11, 0.14, 1.0), r("MAT_FLAG_RED", 0.45), 0.0),
        "chance": make_pbr_mat("MAT_CARD_CHANCE", (0.80, 0.10, 0.20, 1.0), r("MAT_CARD_CHANCE", 0.45), mt("MAT_CARD_CHANCE", 0.04)),
        "chest": make_pbr_mat("MAT_CARD_CHEST", (0.18, 0.44, 0.60, 1.0), r("MAT_CARD_CHEST", 0.45), mt("MAT_CARD_CHEST", 0.04)),
        "wood_dark": make_pbr_mat("MAT_WOOD_DARK", (0.22, 0.13, 0.06, 1.0), r("MAT_WOOD_DARK", 0.52), mt("MAT_WOOD_DARK", 0.06)),
    }


def create_gable_roof(name, width, depth, height, location, mat, parent=None):
    """Dựng mái ngói 2 dốc kiểu Á Đông (prism tam giác) có bề dày thực."""
    bm = bmesh.new()
    hw = width * 0.5
    hd = depth * 0.5
    thick = 0.06
    v = [
        bm.verts.new((-hw, -hd, 0.0)),
        bm.verts.new((hw, -hd, 0.0)),
        bm.verts.new((0.0, -hd, height)),
        bm.verts.new((-hw, hd, 0.0)),
        bm.verts.new((hw, hd, 0.0)),
        bm.verts.new((0.0, hd, height)),
        bm.verts.new((-hw, -hd, thick)),
        bm.verts.new((hw, -hd, thick)),
        bm.verts.new((0.0, -hd, height + thick)),
        bm.verts.new((-hw, hd, thick)),
        bm.verts.new((hw, hd, thick)),
        bm.verts.new((0.0, hd, height + thick)),
    ]
    # Đỉnh và đáy
    bm.faces.new((v[0], v[2], v[5], v[3]))
    bm.faces.new((v[2], v[1], v[4], v[5]))
    bm.faces.new((v[6], v[9], v[11], v[8]))
    bm.faces.new((v[8], v[11], v[10], v[7]))
    # Đóng 2 đầu hồi và 2 diềm mái
    bm.faces.new((v[0], v[6], v[8], v[2]))
    bm.faces.new((v[2], v[8], v[7], v[1]))
    bm.faces.new((v[3], v[5], v[11], v[9]))
    bm.faces.new((v[5], v[4], v[10], v[11]))
    bm.faces.new((v[0], v[3], v[9], v[6]))
    bm.faces.new((v[1], v[7], v[10], v[4]))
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


def build_stage_1(root, mats):
    """HOUSE_STAGE_1: Nhà phố di sản 1 tầng tinh xảo (~240 tris)."""
    g = create_empty("HOUSE_STAGE_1", (0.0, 0.0, 0.0), parent=root)

    # Bậc tam cấp đá & sân thềm
    create_box("H1_Plinth", (1.42, 1.18, 0.10), (0.0, 0.0, 0.05), mat=mats["stone"], parent=g, bevel=0.012)
    create_box("H1_Step", (0.64, 0.22, 0.06), (0.0, -0.58, 0.03), mat=mats["stone"], parent=g, bevel=0.008)

    # Thân tường kem + 4 cột hiên gỗ
    create_box("H1_Body", (1.18, 0.88, 0.56), (0.0, 0.06, 0.38), mat=mats["wall"], parent=g, bevel=0.015)
    for sx in (-0.54, 0.54):
        create_cylinder(f"H1_Pillar_{sx}", 0.045, 0.04, 0.54, 8, (sx, -0.44, 0.37), mat=mats["wood"], parent=g, bevel=0.0)

    # Cửa chính & 2 ô cửa sổ hắt đèn ấm
    create_box("H1_DoorFrame", (0.34, 0.08, 0.38), (0.0, -0.37, 0.29), mat=mats["wood"], parent=g, bevel=0.008)
    create_box("H1_DoorGlow", (0.24, 0.06, 0.30), (0.0, -0.39, 0.27), mat=mats["led"], parent=g, bevel=0.0)
    for wx in (-0.36, 0.36):
        create_box(f"H1_Win_{wx}", (0.18, 0.06, 0.20), (wx, -0.38, 0.36), mat=mats["led"], parent=g, bevel=0.0)

    # Mái ngói dốc + bờ nóc vàng nhẹ
    create_gable_roof("H1_Roof", 1.46, 1.18, 0.42, (0.0, 0.02, 0.65), mat=mats["roof"], parent=g)
    create_box("H1_Ridge", (0.08, 1.22, 0.08), (0.0, 0.02, 1.11), mat=mats["brass"], parent=g, bevel=0.01)


def build_stage_2(root, mats):
    """HOUSE_STAGE_2: Biệt thự di sản 2 tầng + ban công đồng + 2 cây xanh (~480 tris)."""
    g = create_empty("HOUSE_STAGE_2", (0.0, 0.0, 0.0), parent=root)

    # Sân nền & bậc thềm
    create_box("H2_Base", (1.76, 1.42, 0.12), (0.0, 0.0, 0.06), mat=mats["stone"], parent=g, bevel=0.015)

    # Tầng 1: khối hành lang rộng + cột hiên gỗ + cửa phát sáng
    create_box("H2_Floor1", (1.38, 1.02, 0.52), (0.0, 0.08, 0.38), mat=mats["wall"], parent=g, bevel=0.015)
    for sx in (-0.64, -0.22, 0.22, 0.64):
        create_cylinder(f"H2_Col1_{sx}", 0.042, 0.038, 0.50, 8, (sx, -0.48, 0.37), mat=mats["wood"], parent=g, bevel=0.0)
    create_box("H2_Door1", (0.36, 0.06, 0.36), (0.0, -0.42, 0.30), mat=mats["led"], parent=g, bevel=0.0)
    for wx in (-0.44, 0.44):
        create_box(f"H2_Win1_{wx}", (0.20, 0.06, 0.22), (wx, -0.42, 0.36), mat=mats["led"], parent=g, bevel=0.0)

    # Mái diềm tầng 1 & lan can ban công đồng tầng 2
    create_box("H2_Eave1", (1.58, 1.24, 0.08), (0.0, 0.0, 0.67), mat=mats["roof"], parent=g, bevel=0.012)
    create_box("H2_BalconyRail", (1.16, 0.05, 0.14), (0.0, -0.54, 0.78), mat=mats["brass"], parent=g, bevel=0.008)

    # Tầng 2 thu gọn hơn + cửa sổ kính đèn ấm
    create_box("H2_Floor2", (1.06, 0.82, 0.44), (0.0, 0.08, 0.92), mat=mats["wall"], parent=g, bevel=0.014)
    for wx in (-0.28, 0.0, 0.28):
        create_box(f"H2_Win2_{wx}", (0.16, 0.06, 0.22), (wx, -0.34, 0.92), mat=mats["led"], parent=g, bevel=0.0)

    # Mái chồng diêm 4 dốc tầng 2 + chóp đỉnh đồng
    create_gable_roof("H2_Roof2", 1.32, 1.04, 0.44, (0.0, 0.06, 1.13), mat=mats["roof"], parent=g)
    create_box("H2_Ridge2", (0.10, 1.08, 0.09), (0.0, 0.06, 1.60), mat=mats["brass"], parent=g, bevel=0.01)

    # 2 cây xanh tròn hai bên góc sân trước
    for tx in (-0.72, 0.72):
        create_cylinder(f"H2_Trunk_{tx}", 0.04, 0.03, 0.22, 6, (tx, -0.46, 0.22), mat=mats["wood"], parent=g, bevel=0.0)
        bm_leaf = bmesh.new()
        bmesh.ops.create_icosphere(bm_leaf, subdivisions=1, radius=0.17)
        mesh = bpy.data.meshes.new(f"H2_Leaf_{tx}_Mesh")
        bm_leaf.to_mesh(mesh)
        bm_leaf.free()
        leaf = bpy.data.objects.new(f"H2_Leaf_{tx}", mesh)
        leaf.location = (tx, -0.46, 0.42)
        leaf.data.materials.append(mats["tree"])
        link_to_parent(leaf, g)
        for p in leaf.data.polygons:
            p.use_smooth = True


def build_stage_3(root, mats):
    """HOUSE_STAGE_3: Kỳ Quan Lầu Vàng Bát Giác 3 tầng mái đao + Chóp vàng (~720 tris)."""
    g = create_empty("HOUSE_STAGE_3", (0.0, 0.0, 0.0), parent=root)

    # Bệ đá bát giác 2 tầng bọc vành đồng
    create_cylinder("H3_Plinth1", 0.94, 0.90, 0.14, 8, (0.0, 0.0, 0.07), mat=mats["stone"], parent=g, bevel=0.014)
    create_cylinder("H3_Plinth2", 0.76, 0.72, 0.12, 8, (0.0, 0.0, 0.20), mat=mats["brass"], parent=g, bevel=0.012)

    # Tầng 1: Lầu bát giác rộng 4 cửa vòm sáng vàng ấm
    create_cylinder("H3_Tier1Body", 0.62, 0.60, 0.56, 8, (0.0, 0.0, 0.54), mat=mats["wall"], parent=g, bevel=0.012)
    create_box("H3_GateGlow_X", (1.28, 0.22, 0.34), (0.0, 0.0, 0.45), mat=mats["led"], parent=g, bevel=0.0)
    create_box("H3_GateGlow_Y", (0.22, 1.28, 0.34), (0.0, 0.0, 0.45), mat=mats["led"], parent=g, bevel=0.0)
    create_cylinder("H3_Roof1", 0.86, 0.58, 0.24, 8, (0.0, 0.0, 0.92), mat=mats["roof"], parent=g, bevel=0.014)

    # Tầng 2: Lầu đồng & ngói đao thu gọn
    create_cylinder("H3_Tier2Body", 0.46, 0.44, 0.44, 8, (0.0, 0.0, 1.22), mat=mats["wood"], parent=g, bevel=0.01)
    create_cylinder("H3_Tier2Glow", 0.48, 0.48, 0.22, 8, (0.0, 0.0, 1.22), mat=mats["led"], parent=g, bevel=0.0)
    create_cylinder("H3_Roof2", 0.68, 0.42, 0.22, 8, (0.0, 0.0, 1.52), mat=mats["roof"], parent=g, bevel=0.012)

    # Tầng 3: Đình vàng + chóp tháp phát sáng cao vút
    create_cylinder("H3_Tier3Body", 0.30, 0.28, 0.34, 8, (0.0, 0.0, 1.76), mat=mats["gold"], parent=g, bevel=0.01)
    create_cylinder("H3_Roof3", 0.48, 0.14, 0.26, 8, (0.0, 0.0, 2.02), mat=mats["roof"], parent=g, bevel=0.01)
    create_cylinder("H3_Spire", 0.09, 0.015, 0.38, 8, (0.0, 0.0, 2.30), mat=mats["gold"], parent=g, bevel=0.0)


def build_func_icons(root, mats):
    """Dựng 4 biểu tượng 3D cho ô Sân bay, Điểm Cực, Cơ Hội & Khí Vận (~520 tris)."""
    # 1. FUNC_AIRPORT — Máy bay đồng bay chéo trên đài
    fa = create_empty("FUNC_AIRPORT", (0.0, 0.0, 0.0), parent=root)
    create_cylinder("FA_Pedestal", 0.54, 0.46, 0.12, 16, (0.0, 0.0, 0.06), mat=mats["brass"], parent=fa, bevel=0.01)
    create_cylinder("FA_Post", 0.06, 0.05, 0.32, 8, (0.0, 0.0, 0.26), mat=mats["stone"], parent=fa, bevel=0.0)
    create_cylinder("FA_Fuselage", 0.11, 0.07, 0.92, 10, (0.0, 0.0, 0.50), (math.radians(78), 0.0, math.radians(-28)), mat=mats["brass"], parent=fa, bevel=0.008)
    create_box("FA_Wings", (1.12, 0.24, 0.05), (0.0, 0.0, 0.50), (math.radians(-12), 0.0, math.radians(-28)), mat=mats["gold"], parent=fa, bevel=0.008)
    create_box("FA_TailWing", (0.44, 0.14, 0.04), (0.18, -0.34, 0.45), (math.radians(-12), 0.0, math.radians(-28)), mat=mats["brass"], parent=fa, bevel=0.006)
    create_box("FA_TailFin", (0.04, 0.18, 0.22), (0.18, -0.34, 0.56), (0.0, 0.0, math.radians(-28)), mat=mats["flag_red"], parent=fa, bevel=0.006)

    # 2. FUNC_EXTREME — Đài cột mốc Điểm Cực & Cờ Tổ Quốc
    fe = create_empty("FUNC_EXTREME", (0.0, 0.0, 0.0), parent=root)
    create_cylinder("FE_Base1", 0.58, 0.50, 0.14, 8, (0.0, 0.0, 0.07), mat=mats["stone"], parent=fe, bevel=0.012)
    create_cylinder("FE_Column", 0.18, 0.14, 0.72, 8, (0.0, 0.0, 0.50), mat=mats["stone"], parent=fe, bevel=0.012)
    create_cylinder("FE_Band", 0.22, 0.22, 0.08, 8, (0.0, 0.0, 0.82), mat=mats["brass"], parent=fe, bevel=0.008)
    create_cylinder("FE_Pole", 0.03, 0.02, 0.52, 8, (0.0, 0.0, 1.12), mat=mats["gold"], parent=fe, bevel=0.0)
    create_box("FE_Flag", (0.48, 0.04, 0.30), (0.24, 0.0, 1.24), mat=mats["flag_red"], parent=fe, bevel=0.008)
    create_cylinder("FE_Star", 0.08, 0.08, 0.055, 5, (0.24, 0.0, 1.24), (math.radians(90), 0.0, 0.0), mat=mats["gold"], parent=fe, bevel=0.0)

    # 3. FUNC_CHANCE — Huy hiệu Cơ Hội nổi
    fc = create_empty("FUNC_CHANCE", (0.0, 0.0, 0.0), parent=root)
    create_cylinder("FC_Coin", 0.52, 0.52, 0.12, 20, (0.0, 0.0, 0.06), mat=mats["brass"], parent=fc, bevel=0.01)
    create_cylinder("FC_Disc", 0.42, 0.42, 0.06, 20, (0.0, 0.0, 0.14), mat=mats["chance"], parent=fc, bevel=0.008)
    create_box("FC_Stand", (0.44, 0.14, 0.52), (0.0, 0.0, 0.42), mat=mats["gold"], parent=fc, bevel=0.015)

    # 4. FUNC_CHEST — Rương Khí Vận bọc đồng
    fk = create_empty("FUNC_CHEST", (0.0, 0.0, 0.0), parent=root)
    create_box("FK_ChestBody", (0.78, 0.54, 0.36), (0.0, 0.0, 0.18), mat=mats["wood_dark"], parent=fk, bevel=0.012)
    create_cylinder("FK_ChestLid", 0.27, 0.27, 0.78, 12, (0.0, 0.0, 0.36), (0.0, math.radians(90), 0.0), mat=mats["chest"], parent=fk, bevel=0.01)
    for sx in (-0.26, 0.26):
        create_box(f"FK_Strap_{sx}", (0.07, 0.58, 0.44), (sx, 0.0, 0.24), mat=mats["brass"], parent=fk, bevel=0.008)
    create_box("FK_Lock", (0.14, 0.08, 0.16), (0.0, -0.28, 0.30), mat=mats["gold"], parent=fk, bevel=0.008)


def main():
    clear_scene()
    with open(PRESET_JSON, "r", encoding="utf-8") as f:
        preset = json.load(f)
    mats = make_house_materials(preset)

    root = create_empty("ROOT_HOUSES_KIT", (0.0, 0.0, 0.0))
    build_stage_1(root, mats)
    build_stage_2(root, mats)
    build_stage_3(root, mats)
    build_func_icons(root, mats)

    export_glb(os.path.join(OUT_DIR, "houses_kit.glb"))
    print("[build_houses_kit] Đã xuất public/models/houses_kit.glb thành công!")


if __name__ == "__main__":
    main()
