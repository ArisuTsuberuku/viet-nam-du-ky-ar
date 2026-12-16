"""
Script chạy Headless trên Blender 5.1.2 để sinh 7 mô hình mẫu chuẩn GĐ-3:
  1. public/models/cuc_bac.glb         (Điểm Cực Bắc - Cột Cờ Lũng Cú)
  2. public/models/ha_noi.glb          (Thủ đô - Tháp Rùa, Cầu Thê Húc & Khuê Văn Các)
  3. public/models/da_nang.glb         (Miền Trung - Phố cổ Hội An & Cầu Rồng)
  4. public/models/can_tho.glb         (Miền Tây - Bến Ninh Kiều, Thuyền Chợ Nổi & Sen pha lê)
  5. public/models/tp_hcm.glb          (Miền Nam - Chợ Bến Thành & Landmark 81)
  6. public/models/board_terrain_s.glb (Sa bàn Địa hình Chữ S từ tọa độ data/board_graph.json)
  7. public/models/tokens.glb          (4 Quân cờ Việt Nam bo mượt)

Chạy bằng lệnh (HOANGLINH-PC):
  & "D:\\Blender\\blender.exe" -b -P scripts/blender/build_sample_landmarks.py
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
GRAPH_JSON = os.path.join(REPO_ROOT, "data", "board_graph.json")

if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from lib_diorama import (
    apply_smooth_diorama,
    build_tile_chassis,
    clear_scene,
    create_box,
    create_cylinder,
    create_empty,
    export_glb,
    link_to_parent,
    make_pbr_mat,
)


def build_cuc_bac():
    clear_scene()
    root, s1, s2, s3 = build_tile_chassis("ROOT_CUC_BAC", (0.24, 0.45, 0.25, 1.0))

    mat_stone = make_pbr_mat("MAT_STONE", (0.58, 0.59, 0.61, 1.0), roughness=0.7)
    mat_red = make_pbr_mat("MAT_FLAG_RED", (0.82, 0.11, 0.14, 1.0), roughness=0.45)
    mat_gold = make_pbr_mat("MAT_GOLD", (0.95, 0.78, 0.18, 1.0), roughness=0.25, metallic=0.8, emission=(0.95, 0.75, 0.15, 1.0), emission_strength=0.4)

    # STAGE 1: Đài bát giác & Cột cờ Lũng Cú
    create_cylinder("S1_Pedestal", 0.45, 0.36, 0.22, 8, (0, 0, 0.27), mat=mat_stone, parent=s1, bevel=0.015)
    create_cylinder("S1_Tower", 0.16, 0.12, 0.85, 8, (0, 0, 0.78), mat=mat_stone, parent=s1, bevel=0.012)
    create_cylinder("S1_Pole", 0.025, 0.018, 0.45, 8, (0, 0, 1.38), mat=mat_gold, parent=s1, bevel=0.0)
    create_box("S1_Flag", (0.38, 0.03, 0.24), (0.19, 0, 1.48), mat=mat_red, parent=s1, bevel=0.008)

    # STAGE 2: Tường rào đá tai mèo & 2 chòi ngắm cảnh
    for sx in (-0.42, 0.42):
        create_box(f"S2_Wall_{sx}", (0.14, 0.52, 0.14), (sx, 0, 0.24), mat=mat_stone, parent=s2, bevel=0.012)
    create_cylinder("S2_DrumDecor", 0.22, 0.22, 0.08, 12, (0, 0, 0.42), mat=mat_gold, parent=s2, bevel=0.01)

    # STAGE 3: Đèn chiếu đài vọng cảnh & Sao vàng đỉnh cột
    create_cylinder("S3_HaloBase", 0.56, 0.56, 0.04, 12, (0, 0, 0.19), mat=mat_gold, parent=s3, bevel=0.008)
    create_cylinder("S3_CrownLight", 0.21, 0.24, 0.08, 8, (0, 0, 1.18), mat=mat_gold, parent=s3, bevel=0.01)

    export_glb(os.path.join(OUT_DIR, "cuc_bac.glb"))


def build_ha_noi():
    clear_scene()
    root, s1, s2, s3 = build_tile_chassis("ROOT_HA_NOI", (0.15, 0.44, 0.46, 1.0))

    mat_cream = make_pbr_mat("MAT_ANCIENT_WALL", (0.85, 0.78, 0.62, 1.0), roughness=0.65)
    mat_tile = make_pbr_mat("MAT_ROOF_BROWN", (0.48, 0.19, 0.13, 1.0), roughness=0.55)
    mat_red = make_pbr_mat("MAT_BRIDGE_RED", (0.78, 0.14, 0.12, 1.0), roughness=0.45)
    mat_gold = make_pbr_mat("MAT_LED_WARM", (0.98, 0.78, 0.22, 1.0), roughness=0.3, emission=(0.98, 0.76, 0.2, 1.0), emission_strength=1.2)

    # STAGE 1: Tháp Rùa giữa hồ
    create_cylinder("S1_Island", 0.36, 0.32, 0.10, 12, (0, 0.05, 0.21), mat=mat_cream, parent=s1, bevel=0.01)
    create_box("S1_TurtleFloor1", (0.34, 0.26, 0.22), (0, 0.05, 0.36), mat=mat_cream, parent=s1, bevel=0.01)
    create_box("S1_TurtleRoof1", (0.42, 0.32, 0.06), (0, 0.05, 0.49), mat=mat_tile, parent=s1, bevel=0.01)
    create_box("S1_TurtleFloor2", (0.24, 0.18, 0.16), (0, 0.05, 0.59), mat=mat_cream, parent=s1, bevel=0.01)
    create_box("S1_TurtleRoof2", (0.30, 0.22, 0.06), (0, 0.05, 0.69), mat=mat_tile, parent=s1, bevel=0.01)

    # STAGE 2: Cầu Thê Húc đỏ uốn cong & cây xanh
    for idx, x in enumerate((-0.44, -0.28, -0.12)):
        z = 0.24 + (0.06 if idx == 1 else 0.02)
        create_box(f"S2_Bridge_{idx}", (0.18, 0.12, 0.05), (x, -0.35, z), mat=mat_red, parent=s2, bevel=0.008)
    create_box("S2_ArchGate", (0.22, 0.12, 0.26), (-0.52, -0.35, 0.30), mat=mat_cream, parent=s2, bevel=0.01)

    # STAGE 3: Khuê Văn Các phát sáng vàng lễ hội bên cạnh
    create_box("S3_KhueBase", (0.32, 0.32, 0.30), (0.38, 0.26, 0.32), mat=mat_cream, parent=s3, bevel=0.01)
    create_box("S3_KhuePavilion", (0.28, 0.28, 0.26), (0.38, 0.26, 0.58), mat=mat_red, parent=s3, bevel=0.01)
    create_cylinder("S3_SunWindow", 0.09, 0.09, 0.06, 12, (0.38, 0.26, 0.58), (math.radians(90), 0, 0), mat=mat_gold, parent=s3, bevel=0.0)
    create_box("S3_KhueRoof", (0.38, 0.38, 0.09), (0.38, 0.26, 0.74), mat=mat_tile, parent=s3, bevel=0.012)

    export_glb(os.path.join(OUT_DIR, "ha_noi.glb"))


def build_da_nang():
    clear_scene()
    root, s1, s2, s3 = build_tile_chassis("ROOT_DA_NANG", (0.16, 0.45, 0.62, 1.0))

    mat_yellow = make_pbr_mat("MAT_HOIAN_YELLOW", (0.92, 0.74, 0.24, 1.0), roughness=0.55)
    mat_roof = make_pbr_mat("MAT_TILE_DARK", (0.42, 0.18, 0.12, 1.0), roughness=0.6)
    mat_dragon = make_pbr_mat("MAT_DRAGON_GOLD", (0.96, 0.72, 0.14, 1.0), roughness=0.25, metallic=0.85)
    mat_fire = make_pbr_mat("MAT_DRAGON_FIRE", (0.98, 0.35, 0.10, 1.0), roughness=0.2, emission=(0.98, 0.38, 0.08, 1.0), emission_strength=2.0)

    # STAGE 1: Nhà cổ Hội An & Cầu Nhật Bản
    create_box("S1_House1", (0.36, 0.26, 0.24), (-0.28, -0.20, 0.29), mat=mat_yellow, parent=s1, bevel=0.01)
    create_box("S1_Roof1", (0.42, 0.32, 0.08), (-0.28, -0.20, 0.44), mat=mat_roof, parent=s1, bevel=0.01)
    create_box("S1_House2", (0.30, 0.24, 0.20), (0.28, -0.24, 0.27), mat=mat_yellow, parent=s1, bevel=0.01)
    create_box("S1_Roof2", (0.35, 0.28, 0.07), (0.28, -0.24, 0.40), mat=mat_roof, parent=s1, bevel=0.01)

    # STAGE 2: Mặt cầu & 3 nhịp vòm Cầu Rồng vàng
    create_box("S2_BridgeDeck", (1.30, 0.20, 0.06), (0, 0.18, 0.25), mat=mat_yellow, parent=s2, bevel=0.01)
    for i, x in enumerate((-0.34, 0.0, 0.34)):
        h = 0.22 if i == 1 else 0.16
        create_cylinder(f"S2_Arch_{i}", 0.15, 0.13, h, 10, (x, 0.18, 0.36 + h * 0.2), (0, math.radians(90), 0), mat=mat_dragon, parent=s2, bevel=0.008)

    # STAGE 3: Đầu Rồng vươn cao & Ngọn lửa lễ hội
    create_box("S3_DragonNeck", (0.14, 0.14, 0.34), (0.52, 0.18, 0.45), (0, -0.35, 0), mat=mat_dragon, parent=s3, bevel=0.012)
    create_box("S3_DragonHead", (0.20, 0.16, 0.14), (0.60, 0.18, 0.62), mat=mat_dragon, parent=s3, bevel=0.012)
    create_cylinder("S3_Flame", 0.04, 0.11, 0.24, 8, (0.76, 0.18, 0.66), (0, math.radians(75), 0), mat=mat_fire, parent=s3, bevel=0.0)

    export_glb(os.path.join(OUT_DIR, "da_nang.glb"))


def build_can_tho():
    clear_scene()
    root, s1, s2, s3 = build_tile_chassis("ROOT_CAN_THO", (0.14, 0.48, 0.42, 1.0))

    mat_wood = make_pbr_mat("MAT_BOAT_WOOD", (0.56, 0.34, 0.18, 1.0), roughness=0.55)
    mat_steel = make_pbr_mat("MAT_BRIDGE_WHITE", (0.90, 0.92, 0.95, 1.0), roughness=0.35, metallic=0.3)
    mat_lotus = make_pbr_mat("MAT_LOTUS_PINK", (0.95, 0.38, 0.64, 1.0), roughness=0.25, emission=(0.95, 0.35, 0.60, 1.0), emission_strength=1.4)
    mat_fruit = make_pbr_mat("MAT_FRUIT_GREEN", (0.28, 0.72, 0.25, 1.0), roughness=0.6)

    # STAGE 1: Cầu đi bộ Bến Ninh Kiều uốn nhẹ
    create_box("S1_BridgeMid", (0.95, 0.22, 0.06), (0, -0.22, 0.24), mat=mat_steel, parent=s1, bevel=0.01)
    create_cylinder("S1_Pylon1", 0.05, 0.04, 0.42, 8, (-0.28, -0.22, 0.42), mat=mat_steel, parent=s1, bevel=0.008)
    create_cylinder("S1_Pylon2", 0.05, 0.04, 0.42, 8, (0.28, -0.22, 0.42), mat=mat_steel, parent=s1, bevel=0.008)

    # STAGE 2: Hai chiếc thuyền Chợ Nổi Cái Răng chở đầy nông sản
    for idx, (bx, by) in enumerate(((-0.28, 0.26), (0.30, 0.22))):
        create_box(f"S2_Boat_{idx}", (0.44, 0.16, 0.09), (bx, by, 0.22), (0, 0, 0.25 * (1 if idx == 0 else -1)), mat=mat_wood, parent=s2, bevel=0.015)
        create_cylinder(f"S2_Canopy_{idx}", 0.09, 0.06, 0.18, 8, (bx, by, 0.30), (0, math.radians(90), 0), mat=mat_fruit, parent=s2, bevel=0.008)

    # STAGE 3: Đài Hoa Sen Pha Lê phát sáng rực rỡ giữa cầu
    create_cylinder("S3_LotusBase", 0.18, 0.14, 0.10, 8, (0, -0.22, 0.32), mat=mat_steel, parent=s3, bevel=0.01)
    create_cylinder("S3_LotusPetal", 0.10, 0.22, 0.22, 8, (0, -0.22, 0.46), mat=mat_lotus, parent=s3, bevel=0.01)
    create_cylinder("S3_LotusCore", 0.08, 0.02, 0.16, 8, (0, -0.22, 0.62), mat=mat_lotus, parent=s3, bevel=0.008)

    export_glb(os.path.join(OUT_DIR, "can_tho.glb"))


def build_tp_hcm():
    clear_scene()
    root, s1, s2, s3 = build_tile_chassis("ROOT_TP_HCM", (0.24, 0.27, 0.33, 1.0))

    mat_ben_thanh = make_pbr_mat("MAT_BT_CREAM", (0.90, 0.80, 0.56, 1.0), roughness=0.55)
    mat_roof = make_pbr_mat("MAT_BT_ROOF", (0.68, 0.22, 0.16, 1.0), roughness=0.5)
    mat_glass = make_pbr_mat("MAT_SKY_GLASS", (0.22, 0.62, 0.88, 1.0), roughness=0.15, metallic=0.6)
    mat_led = make_pbr_mat("MAT_SKY_LED", (0.35, 0.88, 1.0, 1.0), roughness=0.2, emission=(0.35, 0.88, 1.0, 1.0), emission_strength=1.8)

    # STAGE 1: Chợ Bến Thành & Tháp đồng hồ
    create_box("S1_MarketHall", (0.66, 0.42, 0.22), (-0.22, -0.22, 0.28), mat=mat_ben_thanh, parent=s1, bevel=0.01)
    create_box("S1_MarketRoof", (0.72, 0.48, 0.08), (-0.22, -0.22, 0.42), mat=mat_roof, parent=s1, bevel=0.01)
    create_box("S1_ClockTower", (0.16, 0.16, 0.28), (-0.22, -0.40, 0.46), mat=mat_ben_thanh, parent=s1, bevel=0.01)

    # STAGE 2: Khối tháp đô thị hiện đại ven sông Sài Gòn
    create_box("S2_TowerA", (0.26, 0.26, 0.68), (0.34, 0.24, 0.51), mat=mat_glass, parent=s2, bevel=0.012)
    create_box("S2_TowerB", (0.20, 0.20, 0.52), (0.12, 0.32, 0.43), mat=mat_glass, parent=s2, bevel=0.012)

    # STAGE 3: Tòa Landmark 81 vút cao & Đỉnh phát sáng
    create_box("S3_LandmarkCore", (0.22, 0.22, 1.15), (0.34, 0.24, 0.74), mat=mat_glass, parent=s3, bevel=0.01)
    create_cylinder("S3_Spire", 0.03, 0.01, 0.36, 8, (0.34, 0.24, 1.48), mat=mat_led, parent=s3, bevel=0.0)
    create_cylinder("S3_CrownHalo", 0.16, 0.16, 0.04, 12, (0.34, 0.24, 1.32), mat=mat_led, parent=s3, bevel=0.0)

    export_glb(os.path.join(OUT_DIR, "tp_hcm.glb"))


def build_board_terrain_s():
    """
    Dựng Sa bàn Địa hình Chữ S từ tọa độ thực tế trong data/board_graph.json:
    Khớp 100% tọa độ (x, y, z) với Three.js khi export_yup=True.
    """
    clear_scene()
    with open(GRAPH_JSON, "r", encoding="utf-8") as f:
        graph = json.load(f)
    nodes = graph["nodes"]

    mat_wood_frame = make_pbr_mat("MAT_TABLE_WOOD", (0.20, 0.12, 0.07, 1.0), roughness=0.52, metallic=0.08)
    mat_brass_trim = make_pbr_mat("MAT_TABLE_BRASS", (0.82, 0.63, 0.22, 1.0), roughness=0.3, metallic=0.88)
    mat_sea = make_pbr_mat("MAT_SEA_WATER", (0.05, 0.22, 0.36, 1.0), roughness=0.18, metallic=0.15)
    mat_land = make_pbr_mat("MAT_VIETNAM_LAND", (0.16, 0.38, 0.24, 1.0), roughness=0.78, metallic=0.02)

    root = create_empty("ROOT_BOARD_TERRAIN_S", (0, 0, 0))

    # 1. Khung bàn gỗ ROKR & Viền đồng thau
    create_box("TABLE_BASE", (58.0, 34.0, 1.2), (0.0, 1.5, -0.75), mat=mat_wood_frame, parent=root, bevel=0.18, segments=1)
    create_box("TABLE_BRASS_RIM", (56.2, 32.2, 0.35), (0.0, 1.5, -0.22), mat=mat_brass_trim, parent=root, bevel=0.06, segments=1)
    create_box("SEA_SURFACE", (55.4, 31.4, 0.14), (0.0, 1.5, -0.10), mat=mat_sea, parent=root, bevel=0.02, segments=1)

    # 2. Lưới địa hình chữ S nội suy độ cao từ 54 Node (44 x 28 = 1.232 quads ~ 2.464 tris)
    nx, ny = 46, 28
    x_min, x_max = -27.0, 26.5
    z_min, z_max = -15.5, 13.5  # trong JSON là trục Z

    bm = bmesh.new()
    grid_verts = []
    for ix in range(nx):
        row = []
        tx = ix / (nx - 1)
        x = x_min + tx * (x_max - x_min)
        for iz in range(ny):
            tz = iz / (ny - 1)
            z_json = z_min + tz * (z_max - z_min)
            # Trong Blender: Y_bl = -z_json để khi export_yup=True thành +z_json
            y_bl = -z_json

            # Tính khoảng cách gần nhất tới các node đất liền để tạo đường bờ biển chữ S tự nhiên
            min_d2 = 9999.0
            weighted_h = 0.0
            weight_sum = 0.0
            for n in nodes:
                cx = n["coords"]["x"]
                cz = n["coords"]["z"]
                cy = n["coords"]["y"]
                d2 = (x - cx) ** 2 + (z_json - cz) ** 2
                if d2 < min_d2:
                    min_d2 = d2
                w = math.exp(-d2 / 9.5)
                weighted_h += w * cy
                weight_sum += w

            # Đường bao đất liền cách tâm node <= ~3.6m, chìm dần xuống mặt biển
            dist = math.sqrt(min_d2)
            land_mask = max(0.0, min(1.0, (4.0 - dist) / 2.2))
            avg_elev = (weighted_h / weight_sum) if weight_sum > 1e-6 else 0.0
            z_bl = -0.12 + land_mask * (0.14 + avg_elev * 0.82)
            row.append(bm.verts.new((x, y_bl, z_bl)))
        grid_verts.append(row)

    for ix in range(nx - 1):
        for iz in range(ny - 1):
            v1 = grid_verts[ix][iz]
            v2 = grid_verts[ix + 1][iz]
            v3 = grid_verts[ix + 1][iz + 1]
            v4 = grid_verts[ix][iz + 1]
            bm.faces.new((v1, v2, v3, v4))

    mesh = bpy.data.meshes.new("LAND_RELIEF_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    land_obj = bpy.data.objects.new("LAND_RELIEF", mesh)
    land_obj.data.materials.append(mat_land)
    link_to_parent(land_obj, root)
    apply_smooth_diorama(land_obj, bevel_width=0.0, segments=0)

    export_glb(os.path.join(OUT_DIR, "board_terrain_s.glb"))


def build_tokens():
    """Tạo 4 quân cờ 3D Việt Nam mượt mà: Nón Lá, Thuyền Buồm, Trống Đồng, Đèn Lồng."""
    clear_scene()
    root = create_empty("ROOT_TOKENS", (0, 0, 0))

    colors = [
        (0.96, 0.62, 0.04, 1.0),  # Amber
        (0.02, 0.71, 0.83, 1.0),  # Cyan
        (0.06, 0.73, 0.51, 1.0),  # Emerald
        (0.96, 0.25, 0.37, 1.0),  # Rose
    ]
    mats = [make_pbr_mat(f"MAT_TOKEN_{i}", c, roughness=0.25, metallic=0.35) for i, c in enumerate(colors)]

    # TOKEN_0: Nón Lá
    t0 = create_empty("TOKEN_0", (0, 0, 0), parent=root)
    create_cylinder("T0_Base", 0.24, 0.20, 0.14, 16, (0, 0, 0.07), mat=mats[0], parent=t0, bevel=0.01)
    create_cylinder("T0_Stem", 0.09, 0.09, 0.24, 12, (0, 0, 0.26), mat=mats[0], parent=t0, bevel=0.008)
    create_cylinder("T0_ConeHat", 0.34, 0.02, 0.24, 18, (0, 0, 0.46), mat=mats[0], parent=t0, bevel=0.008)

    # TOKEN_1: Thuyền Buồm
    t1 = create_empty("TOKEN_1", (0, 0, 0), parent=root)
    create_cylinder("T1_Base", 0.24, 0.20, 0.12, 16, (0, 0, 0.06), mat=mats[1], parent=t1, bevel=0.01)
    create_box("T1_Hull", (0.42, 0.18, 0.12), (0, 0, 0.18), mat=mats[1], parent=t1, bevel=0.015)
    create_box("T1_Sail", (0.04, 0.28, 0.40), (0, 0, 0.42), (0, 0.2, 0), mat=mats[1], parent=t1, bevel=0.008)

    # TOKEN_2: Trống Đồng
    t2 = create_empty("TOKEN_2", (0, 0, 0), parent=root)
    create_cylinder("T2_Foot", 0.24, 0.18, 0.16, 16, (0, 0, 0.08), mat=mats[2], parent=t2, bevel=0.01)
    create_cylinder("T2_Waist", 0.16, 0.24, 0.18, 16, (0, 0, 0.25), mat=mats[2], parent=t2, bevel=0.01)
    create_cylinder("T2_Top", 0.26, 0.26, 0.08, 16, (0, 0, 0.38), mat=mats[2], parent=t2, bevel=0.012)

    # TOKEN_3: Đèn Lồng Hội An
    t3 = create_empty("TOKEN_3", (0, 0, 0), parent=root)
    create_cylinder("T3_Stand", 0.24, 0.18, 0.12, 16, (0, 0, 0.06), mat=mats[3], parent=t3, bevel=0.01)
    create_cylinder("T3_Body", 0.22, 0.22, 0.32, 14, (0, 0, 0.32), mat=mats[3], parent=t3, bevel=0.02, segments=2)
    create_cylinder("T3_Cap", 0.14, 0.08, 0.08, 12, (0, 0, 0.52), mat=mats[3], parent=t3, bevel=0.008)

    export_glb(os.path.join(OUT_DIR, "tokens.glb"))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    build_cuc_bac()
    build_ha_noi()
    build_da_nang()
    build_can_tho()
    build_tp_hcm()
    build_board_terrain_s()
    build_tokens()
    print("[Blender Build] Đã xuất 7 file .glb vào:", OUT_DIR)


if __name__ == "__main__":
    main()
