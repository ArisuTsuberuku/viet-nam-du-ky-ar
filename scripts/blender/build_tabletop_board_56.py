"""
Dựng hoàn chỉnh bàn cờ vuông Việt Nam Du Ký AR 56 ô chuẩn Tabletop (Chặng M2 — Blender 5.1.2 Headless):
  Xuất ra: public/models/board_tabletop_56.glb
  Gồm đầy đủ cấu trúc tham chiếu từ Ubisoft Monopoly 2024 + ROKR Fortune Quest (EGM01):
    - TABLETOP_SURFACE    : Mặt bàn gỗ sồi ấm rộng (128x128) với UV phẳng
    - PLAYMATS_4_SIDES    : 4 tấm Playmat đặt 4 phía cho tiền & thẻ sở hữu
    - BOARD_CABINET_56    : Thân tủ bàn vuông 52.8x52.8 + hành lang vòm cột ROKR 4 mặt + dải LED
    - INNER_COURTYARD_RIM : Thành lòng biển 38x38 + 4 cầu cổng chỉ 4 Điểm Cực giữa cạnh
    - TILE_FRAMES_56      : 56 khay ô (4 góc vuông 6.4x6.4 + 52 ô cạnh 2.923x6.4 phân tách 3 dải)
    - TILE_SOCKETS_FLOOR  : 52 hốc Dải Trong (28% sát sa bàn)
    - TILE_SOCKETS_BRASS  : Viền đồng Lồng Kính ROKR & gờ 4 ô góc
    - JAIL_CON_DAO_CELL   : Khu giam ô song sắt 3D góc trong của Nhà Tù Côn Đảo (tách hẳn làn Thăm Di Tích)
    - CENTER_SEA_WELL, INDOCHINA_LAND, CARD_CHANCE, CARD_CHEST, HOANG_SA, TRUONG_SA

Chạy bằng lệnh (HOANGLINH-PC):
  & "D:\\Blender\\blender.exe" -b -P scripts/blender/build_tabletop_board_56.py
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
MAP_JSON = os.path.join(REPO_ROOT, "data", "vn_provinces_34_simplified.json")
PRESET_JSON = os.path.join(REPO_ROOT, "art", "preset.json")

if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from lib_diorama import (
    clear_scene,
    create_empty,
    export_glb,
    make_pbr_mat,
)
from build_rokr_board_48 import (
    VN_DIAG_ANGLE_RAD,
    add_arch_bay_to_bm,
    add_local_box,
    assign_sea_planar_uv,
    build_mesh_obj,
    chamfered_rect_pts,
    curve_2d_extrude,
    dedup_and_smooth_chaikin,
    extrude_polygon_prism,
    extrude_ring_prism,
    load_materials,
    to_blender_xy,
)


def build_tabletop_board_56(graph_data, map_data, preset):
    clear_scene()
    mats = load_materials(preset)

    # Thêm vật liệu cho mặt bàn gỗ sáng, nỉ playmat và khu giam Côn Đảo
    mats["table_oak"] = make_pbr_mat("MAT_WOOD_LIGHT", (0.64, 0.44, 0.25, 1.0), 0.56, 0.03)
    mats["playmat_felt"] = make_pbr_mat("MAT_PLAYMAT_FELT", (0.14, 0.20, 0.25, 1.0), 0.78, 0.02)
    mats["jail_floor"] = make_pbr_mat("MAT_JAIL_FLOOR", (0.86, 0.42, 0.14, 1.0), 0.65, 0.05)
    mats["jail_iron"] = make_pbr_mat("MAT_JAIL_IRON", (0.20, 0.23, 0.28, 1.0), 0.34, 0.88)

    spec = graph_data["meta"]["layoutSpec"]
    courtyard_half = spec["courtyardSize"] * 0.5       # 19.0
    cabinet_half = spec["outerCabinetSize"] * 0.5      # 26.4
    table_top_z = spec.get("tabletopTopY", 0.0)        # 0.00
    sea_z = spec.get("seaWellY", 0.55)                 # 0.55
    raise_z = spec["ringRaise"]                        # 1.95
    tile_top_z = spec["tileTopY"]                      # 2.45

    root = create_empty("ROOT_BOARD_TABLETOP_56", (0.0, 0.0, 0.0))

    # =========================================================================
    # 1. TABLETOP_SURFACE — MẶT BÀN GỖ SỒI LÀM MỐC ĐẤT Y = 0.00 (180x180)
    # =========================================================================
    table_parent = create_empty("TABLETOP_SURFACE", (0.0, 0.0, 0.0), parent=root)
    bm_tbl = bmesh.new()
    ht = 90.0  # 180 x 180 mặt bàn rộng để cam thấp không lộ vách đứng
    z_bot, z_top = table_top_z - 1.60, table_top_z
    nx, ny = 6, 6
    grid = []
    for ix in range(nx + 1):
        row = []
        tx = ix / nx
        for iy in range(ny + 1):
            ty = iy / ny
            row.append((
                bm_tbl.verts.new((-ht + tx * (2 * ht), -ht + ty * (2 * ht), z_bot)),
                bm_tbl.verts.new((-ht + tx * (2 * ht), -ht + ty * (2 * ht), z_top)),
            ))
        grid.append(row)
    uv_tbl = bm_tbl.loops.layers.uv.new("UVMap")
    for ix in range(nx):
        for iy in range(ny):
            f_top = bm_tbl.faces.new((
                grid[ix][iy][1],
                grid[ix + 1][iy][1],
                grid[ix + 1][iy + 1][1],
                grid[ix][iy + 1][1],
            ))
            for loop in f_top.loops:
                vx, vy, _ = loop.vert.co
                loop[uv_tbl].uv = ((vx + ht) / (2 * ht), (vy + ht) / (2 * ht))
            f_bot = bm_tbl.faces.new((
                grid[ix][iy + 1][0],
                grid[ix + 1][iy + 1][0],
                grid[ix + 1][iy][0],
                grid[ix][iy][0],
            ))
    # 4 thành bàn
    extrude_ring_prism(
        bm_tbl,
        [(-ht - 1.2, -ht - 1.2), (ht + 1.2, -ht - 1.2), (ht + 1.2, ht + 1.2), (-ht - 1.2, ht + 1.2)],
        [(-ht, -ht), (ht, -ht), (ht, ht), (-ht, ht)],
        z_bot - 0.3,
        z_top + 0.08,
    )
    build_mesh_obj("TABLETOP_SLAB", bm_tbl, mats["table_oak"], parent=table_parent, smooth=False, bevel_w=0.0)

    # Đường viền trang trí khảm đồng quanh mặt bàn chơi
    bm_tbl_trim = bmesh.new()
    extrude_ring_prism(
        bm_tbl_trim,
        [(-45.5, -45.5), (45.5, -45.5), (45.5, 45.5), (-45.5, 45.5)],
        [(-44.9, -44.9), (44.9, -44.9), (44.9, 44.9), (-44.9, 44.9)],
        z_top - 0.02,
        z_top + 0.04,
    )
    build_mesh_obj("TABLETOP_BRASS_INLAY", bm_tbl_trim, mats["brass"], parent=table_parent, smooth=False, bevel_w=0.0)

    # =========================================================================
    # 2. PLAYMATS_4_SIDES — 4 TẤM PLAYMAT NGOÀI 4 CẠNH CHO TIỀN & THẺ SỞ HỮU (CÓ UV)
    # =========================================================================
    pm_parent = create_empty("PLAYMATS_4_SIDES", (0.0, 0.0, 0.0), parent=root)
    bm_pm_wood = bmesh.new()
    bm_pm_felt = bmesh.new()
    uv_pm_felt = bm_pm_felt.loops.layers.uv.new("UVMap")
    bm_pm_brass = bmesh.new()

    playmat_specs = [
        ("SOUTH", 0.0, 34.4, 34.0, 11.0, 0.0),
        ("NORTH", 0.0, -34.4, 34.0, 11.0, math.pi),
        ("EAST", 34.4, 0.0, 11.0, 34.0, math.pi / 2),
        ("WEST", -34.4, 0.0, 11.0, 34.0, -math.pi / 2),
    ]
    for _, wx, wz, sx, sz, rot_y in playmat_specs:
        bx, by = to_blender_xy(wx, wz)
        # Tách tầng Z rõ ràng: [0.05..0.17] gỗ nằm hở trên mặt bàn & brass inlay (+0.04)
        add_local_box(bm_pm_wood, bx, by, z_top + 0.11, sx, sz, 0.12)

        # Mặt nỉ trên cùng có UV hướng đúng về phía người chơi ngồi tại cạnh đó [0.18..0.235]
        long_span = max(sx, sz) - 0.8
        short_span = min(sx, sz) - 0.8
        r_bl = (math.cos(rot_y), math.sin(rot_y))
        d_bl = (math.sin(rot_y), -math.cos(rot_y))
        z_bot_f = z_top + 0.18
        z_top_f = z_top + 0.235

        def pm_pt(u01, d01):
            lu = (u01 - 0.5) * long_span
            ld = (d01 - 0.5) * short_span
            return (bx + lu * r_bl[0] + ld * d_bl[0], by + lu * r_bl[1] + ld * d_bl[1])

        b_verts = [
            bm_pm_felt.verts.new((*pm_pt(0.0, 0.0), z_bot_f)),
            bm_pm_felt.verts.new((*pm_pt(1.0, 0.0), z_bot_f)),
            bm_pm_felt.verts.new((*pm_pt(1.0, 1.0), z_bot_f)),
            bm_pm_felt.verts.new((*pm_pt(0.0, 1.0), z_bot_f)),
        ]
        t_verts = [
            bm_pm_felt.verts.new((*pm_pt(0.0, 0.0), z_top_f)),
            bm_pm_felt.verts.new((*pm_pt(1.0, 0.0), z_top_f)),
            bm_pm_felt.verts.new((*pm_pt(1.0, 1.0), z_top_f)),
            bm_pm_felt.verts.new((*pm_pt(0.0, 1.0), z_top_f)),
        ]
        for k in range(4):
            nk = (k + 1) % 4
            sf = bm_pm_felt.faces.new((b_verts[nk], b_verts[k], t_verts[k], t_verts[nk]))
            for lp in sf.loops:
                lp[uv_pm_felt].uv = (0.02, 0.02)
        f_top_pm = bm_pm_felt.faces.new((t_verts[3], t_verts[2], t_verts[1], t_verts[0]))
        uv_corners = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for lp, uv in zip(f_top_pm.loops, uv_corners):
            lp[uv_pm_felt].uv = uv

        # 4 cạnh nẹp đồng nằm gọn mép ngoài [0.19..0.28] & 2 vách đồng chia 3 khay nằm hẳn trên mặt nỉ [0.24..0.31]
        add_local_box(bm_pm_brass, bx, by + sz * 0.5 - 0.12, z_top + 0.235, sx, 0.18, 0.09)
        add_local_box(bm_pm_brass, bx, by - sz * 0.5 + 0.12, z_top + 0.235, sx, 0.18, 0.09)
        add_local_box(bm_pm_brass, bx - sx * 0.5 + 0.12, by, z_top + 0.235, 0.18, sz, 0.09)
        add_local_box(bm_pm_brass, bx + sx * 0.5 - 0.12, by, z_top + 0.235, 0.18, sz, 0.09)
        for div_u in (-4.4, 7.2):
            cx_d = bx + div_u * r_bl[0]
            cy_d = by + div_u * r_bl[1]
            div_sx = abs(0.16 * r_bl[0]) + abs((short_span - 0.3) * d_bl[0])
            div_sy = abs(0.16 * r_bl[1]) + abs((short_span - 0.3) * d_bl[1])
            add_local_box(bm_pm_brass, cx_d, cy_d, z_top + 0.275, div_sx, div_sy, 0.07)

    build_mesh_obj("PLAYMATS_WOOD_FRAME", bm_pm_wood, mats["wood_mid"], parent=pm_parent, smooth=False, bevel_w=0.0)
    build_mesh_obj("PLAYMATS_FELT_PAD", bm_pm_felt, mats["playmat_felt"], parent=pm_parent, smooth=False, bevel_w=0.0)
    build_mesh_obj("PLAYMATS_BRASS_TRIM", bm_pm_brass, mats["brass"], parent=pm_parent, smooth=False, bevel_w=0.0)

    # =========================================================================
    # 3. BOARD_CABINET_56 — TỦ BÀN ĐẶT SÁT MẶT BÀN Y=0.00 -> TỔNG CAO 2.45
    # =========================================================================
    cab_parent = create_empty("BOARD_CABINET_56", (0.0, 0.0, 0.0), parent=root)
    c_soft = 0.65  # Bo vát góc nhẹ giữ nguyên 4 góc vuông Monopoly chuẩn

    bm_brass = bmesh.new()
    extrude_polygon_prism(bm_brass, chamfered_rect_pts(cabinet_half + 0.25, cabinet_half + 0.25, c_soft + 0.15), z_top, z_top + 0.16)
    extrude_ring_prism(
        bm_brass,
        chamfered_rect_pts(cabinet_half - 0.28, cabinet_half - 0.28, c_soft),
        chamfered_rect_pts(cabinet_half - 0.72, cabinet_half - 0.72, c_soft * 0.8),
        z_top + 0.42, z_top + 0.54,
    )
    extrude_ring_prism(
        bm_brass,
        chamfered_rect_pts(cabinet_half - 0.20, cabinet_half - 0.20, c_soft),
        chamfered_rect_pts(cabinet_half - 0.72, cabinet_half - 0.72, c_soft * 0.8),
        z_top + 1.54, z_top + 1.67,
    )
    extrude_ring_prism(
        bm_brass,
        chamfered_rect_pts(cabinet_half - 0.58, cabinet_half - 0.58, c_soft * 0.9),
        chamfered_rect_pts(cabinet_half - 0.96, cabinet_half - 0.96, c_soft * 0.7),
        raise_z + 0.01, raise_z + 0.29,
    )
    build_mesh_obj("CABINET_BRASS_TRIMS", bm_brass, mats["brass"], parent=cab_parent, smooth=False, bevel_w=0.0)

    bm_dark = bmesh.new()
    extrude_polygon_prism(bm_dark, chamfered_rect_pts(cabinet_half - 0.05, cabinet_half - 0.05, c_soft + 0.05), z_top + 0.16, z_top + 0.42)
    extrude_polygon_prism(bm_dark, chamfered_rect_pts(cabinet_half - 0.84, cabinet_half - 0.84, c_soft * 0.7), z_top + 0.42, z_top + 0.48)
    extrude_ring_prism(
        bm_dark,
        chamfered_rect_pts(cabinet_half - 0.84, cabinet_half - 0.84, c_soft * 0.7),
        chamfered_rect_pts(courtyard_half + 0.02, courtyard_half + 0.02, 0.08),
        z_top + 0.485, z_top + 1.675,
    )
    extrude_ring_prism(
        bm_dark,
        chamfered_rect_pts(cabinet_half, cabinet_half, c_soft),
        chamfered_rect_pts(cabinet_half - 0.58, cabinet_half - 0.58, c_soft * 0.9),
        raise_z + 0.005, raise_z + 0.27,
    )
    build_mesh_obj("CABINET_WOOD_DARK", bm_dark, mats["wood_dark"], parent=cab_parent, smooth=False, bevel_w=0.0)

    bm_mid = bmesh.new()
    extrude_ring_prism(
        bm_mid,
        chamfered_rect_pts(cabinet_half + 0.05, cabinet_half + 0.05, c_soft),
        chamfered_rect_pts(courtyard_half, courtyard_half, 0.08),
        z_top + 1.68, raise_z,
    )
    build_mesh_obj("CABINET_DECK_RING", bm_mid, mats["wood_mid"], parent=cab_parent, smooth=False, bevel_w=0.0)

    bm_led = bmesh.new()
    extrude_ring_prism(
        bm_led,
        chamfered_rect_pts(cabinet_half - 0.76, cabinet_half - 0.76, c_soft * 0.7),
        chamfered_rect_pts(cabinet_half - 0.84, cabinet_half - 0.84, c_soft * 0.7),
        z_top + 1.00, z_top + 1.32,
    )
    build_mesh_obj("CABINET_LED_BACKLIGHT", bm_led, mats["led_warm"], parent=cab_parent, smooth=False, bevel_w=0.0)

    # Dãy vòm cột ROKR chạy đủ 4 mặt vuông sát mặt bàn (h = 1.24 gọn chắc)
    bm_arch = bmesh.new()
    pts_core = chamfered_rect_pts(cabinet_half - 0.74, cabinet_half - 0.74, c_soft * 0.75)
    for i in range(8):
        p0 = pts_core[i]
        p1 = pts_core[(i + 1) % 8]
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        edge_len = math.hypot(dx, dy)
        rot_out = math.atan2(dy, dx) + math.pi
        num_bays = 15 if edge_len > 20.0 else 1
        bay_span = edge_len / num_bays
        for k in range(num_bays):
            t = (k + 0.5) / num_bays
            add_arch_bay_to_bm(
                bm_arch,
                span=bay_span * 0.985,
                bay_h=1.24,
                depth=0.34,
                z0=z_top + 0.44,
                arch_r_ratio=0.40,
                segs=5,
                rot_z=rot_out,
                center_xy=(p0[0] + dx * t, p0[1] + dy * t),
            )
    for (vx, vy) in pts_core:
        add_local_box(bm_arch, vx, vy, z_top + 1.06, 0.54, 0.54, 1.28, rot_z=math.pi / 4)
    build_mesh_obj("COLONNADE_ARCHES", bm_arch, mats["wood_mid"], parent=cab_parent, smooth=True, bevel_w=0.0)

    # =========================================================================
    # 4. INNER_COURTYARD_RIM — THÀNH LÒNG BIỂN 38x38 TỪ Y = 0.55 LÊN Y = 1.95
    # =========================================================================
    rim_parent = create_empty("INNER_COURTYARD_RIM", (0.0, 0.0, 0.0), parent=root)
    bm_inner_wood = bmesh.new()
    bm_inner_brass = bmesh.new()
    iw_out = courtyard_half + 0.08
    iw_in = courtyard_half - 0.25
    extrude_ring_prism(
        bm_inner_wood,
        [(-iw_out, -iw_out), (iw_out, -iw_out), (iw_out, iw_out), (-iw_out, iw_out)],
        [(-iw_in, -iw_in), (iw_in, -iw_in), (iw_in, iw_in), (-iw_in, iw_in)],
        sea_z + 0.01, raise_z - 0.01,
    )
    gate_d = courtyard_half - 0.55
    for (cx, cy, sx, sy) in [
        (0.0, gate_d, 3.4, 0.88),
        (0.0, -gate_d, 3.4, 0.88),
        (gate_d, 0.0, 0.88, 3.4),
        (-gate_d, 0.0, 0.88, 3.4),
    ]:
        add_local_box(bm_inner_wood, cx, cy, (sea_z + raise_z - 0.06) * 0.5, sx, sy, raise_z - sea_z - 0.08)
        add_local_box(bm_inner_brass, cx, cy, raise_z - 0.02, sx * 0.9, sy * 0.9, 0.14)
    extrude_ring_prism(
        bm_inner_brass,
        [(-iw_out - 0.06, -iw_out - 0.06), (iw_out + 0.06, -iw_out - 0.06), (iw_out + 0.06, iw_out + 0.06), (-iw_out - 0.06, iw_out + 0.06)],
        [(-iw_in + 0.05, -iw_in + 0.05), (iw_in - 0.05, -iw_in + 0.05), (iw_in - 0.05, iw_in - 0.05), (-iw_in + 0.05, iw_in - 0.05)],
        raise_z + 0.005, raise_z + 0.11,
    )
    build_mesh_obj("INNER_WALL_WOOD", bm_inner_wood, mats["wood_dark"], parent=rim_parent, smooth=False, bevel_w=0.0)
    build_mesh_obj("INNER_WALL_BRASS", bm_inner_brass, mats["brass"], parent=rim_parent, smooth=False, bevel_w=0.0)

    # =========================================================================
    # 5. TILE_FRAMES_56, HỐC DẢI TRONG (28%) & GÓC VUÔNG MONOPOLY CHUẨN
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
            w_c = lay["width"] - 0.16   # 6.24
            d_c = lay["depth"] - 0.16
            add_local_box(bm_trays_dark, bx, by, raise_z + 0.16, w_c, d_c, 0.32)
            # Nẹp đồng vuông bo khung góc chuẩn Monopoly
            rim_h = 0.08
            rim_z = raise_z + 0.36
            half_c = w_c * 0.48
            add_local_box(bm_sockets_brass, bx, by + half_c, rim_z, w_c * 0.96, 0.12, rim_h)
            add_local_box(bm_sockets_brass, bx, by - half_c, rim_z, w_c * 0.96, 0.12, rim_h)
            add_local_box(bm_sockets_brass, bx - half_c, by, rim_z, 0.12, d_c * 0.96, rim_h)
            add_local_box(bm_sockets_brass, bx + half_c, by, rim_z, 0.12, d_c * 0.96, rim_h)
        else:
            w = lay["width"] - 0.10
            d = lay["depth"] - 0.10
            add_local_box(bm_trays_dark, bx, by, raise_z + 0.14, w, d, 0.28)

            # Dải Trong (28% sát sa bàn): socketPos chứa hốc Lồng kính / công trình 3D
            sbx, sby = to_blender_xy(node["socketPos"]["x"], node["socketPos"]["z"])
            side = lay["side"]
            vert = (side % 2 == 0)
            sw = (w - 0.34) if vert else 1.72
            sd = 1.72 if vert else (d - 0.34)

            add_local_box(bm_sockets_floor, sbx, sby, raise_z + 0.34, sw, sd, 0.08)
            rail_h = 0.12
            rail_z = raise_z + 0.41
            add_local_box(bm_sockets_brass, sbx, sby + sd * 0.5 + 0.03, rail_z, sw + 0.12, 0.07, rail_h)
            add_local_box(bm_sockets_brass, sbx, sby - sd * 0.5 - 0.03, rail_z, sw + 0.12, 0.07, rail_h)
            add_local_box(bm_sockets_brass, sbx - sw * 0.5 - 0.03, sby, rail_z, 0.07, sd, rail_h)
            add_local_box(bm_sockets_brass, sbx + sw * 0.5 + 0.03, sby, rail_z, 0.07, sd, rail_h)

    build_mesh_obj("TILE_FRAMES_56", bm_trays_dark, mats["wood_dark"], parent=root, smooth=False, bevel_w=0.0)
    build_mesh_obj("TILE_SOCKETS_FLOOR", bm_sockets_floor, mats["socket_floor"], parent=root, smooth=False, bevel_w=0.0)
    build_mesh_obj("TILE_SOCKETS_BRASS", bm_sockets_brass, mats["brass"], parent=root, smooth=False, bevel_w=0.0)

    # =========================================================================
    # 6. JAIL_CON_DAO_CELL — Ô SONG SẮT 3D GÓC TRONG TÁCH HẲN LÀN THĂM DI TÍCH
    # =========================================================================
    jail_node = next((n for n in graph_data["nodes"] if n["id"] in ("ben_pha_cho_gio", "nha_tu_con_dao") or n.get("type") == "jail"), None)
    if jail_node and "jailCellPos" in jail_node:
        jcx, jcy = to_blender_xy(jail_node["jailCellPos"]["x"], jail_node["jailCellPos"]["z"])
        jail_parent = create_empty("JAIL_CON_DAO_CELL", (0.0, 0.0, 0.0), parent=root)

        bm_jfloor = bmesh.new()
        add_local_box(bm_jfloor, jcx, jcy, tile_top_z - 0.09, 3.05, 3.05, 0.08)
        build_mesh_obj("JAIL_CELL_PAD", bm_jfloor, mats["jail_floor"], parent=jail_parent, smooth=False, bevel_w=0.0)

        bm_jiron = bmesh.new()
        half_j = 1.52
        # Thanh ngang dưới & trên 2 cạnh hướng ra dải chữ L Thăm Tù (Nam -Y và Tây -X trong Blender)
        add_local_box(bm_jiron, jcx, jcy - half_j, tile_top_z + 0.02, 3.08, 0.14, 0.14)
        add_local_box(bm_jiron, jcx - half_j, jcy, tile_top_z + 0.02, 0.14, 3.08, 0.14)
        add_local_box(bm_jiron, jcx, jcy - half_j, tile_top_z + 0.98, 3.12, 0.11, 0.11)
        add_local_box(bm_jiron, jcx - half_j, jcy, tile_top_z + 0.98, 0.11, 3.12, 0.11)
        # 5 thanh dọc song sắt mỗi mặt giáp làn Thăm Di Tích
        for k in range(5):
            off = -1.2 + k * 0.60
            add_local_box(bm_jiron, jcx + off, jcy - half_j, tile_top_z + 0.50, 0.08, 0.08, 0.94)
            add_local_box(bm_jiron, jcx - half_j, jcy + off, tile_top_z + 0.50, 0.08, 0.08, 0.94)
        # 3 trụ góc dày hơn
        for (px, py) in [(jcx - half_j, jcy - half_j), (jcx + half_j, jcy - half_j), (jcx - half_j, jcy + half_j)]:
            add_local_box(bm_jiron, px, py, tile_top_z + 0.54, 0.16, 0.16, 1.06)
        build_mesh_obj("JAIL_BARS_MESH", bm_jiron, mats["jail_iron"], parent=jail_parent, smooth=False, bevel_w=0.0)

    # =========================================================================
    # 7. CENTER_SEA_WELL (38x38), INDOCHINA_LAND, THẺ CƠ HỘI/KHÍ VẬN & QUẦN ĐẢO
    # =========================================================================
    bm_sea = bmesh.new()
    nx_s, ny_s = 8, 8
    sea_half = courtyard_half - 0.05  # 18.95
    verts_grid = []
    for ix in range(nx_s + 1):
        row = []
        tx = ix / nx_s
        for iy in range(ny_s + 1):
            ty = iy / ny_s
            row.append(bm_sea.verts.new((-sea_half + tx * (2 * sea_half), -sea_half + ty * (2 * sea_half), sea_z)))
        verts_grid.append(row)
    uv_sea = bm_sea.loops.layers.uv.new("UVMap")
    for ix in range(nx_s):
        for iy in range(ny_s):
            f = bm_sea.faces.new((
                verts_grid[ix][iy],
                verts_grid[ix + 1][iy],
                verts_grid[ix + 1][iy + 1],
                verts_grid[ix][iy + 1],
            ))
            for loop in f.loops:
                vx, vy, _ = loop.vert.co
                loop[uv_sea].uv = ((vx + sea_half) / (2 * sea_half), (vy + sea_half) / (2 * sea_half))
    build_mesh_obj("CENTER_SEA_WELL", bm_sea, mats["sea"], parent=root, smooth=False, bevel_w=0.0)

    def remap_old_world(wx, wz):
        ratio = 0.54 / 0.45
        nx = sea_half if wx >= 18.8 else (-sea_half if wx <= -18.8 else -0.6 + (wx + 1.2) * ratio)
        nz = sea_half if wz >= 18.8 else (-sea_half if wz <= -18.8 else 0.5 + (wz - 0.8) * ratio)
        return (max(-sea_half, min(sea_half, nx)), max(-sea_half, min(sea_half, nz)))

    indo_world_old = [
        (-sea_half, -sea_half), (1.3, -sea_half), (0.2, -18.1), (-1.2, -17.4),
        (-0.8, -16.8), (-1.6, -16.5), (-2.0, -15.6), (-3.2, -14.1),
        (-4.55, -12.6), (-7.67, -11.13), (-8.77, -12.30), (-10.65, -10.28),
        (-10.58, -8.51), (-13.43, -7.61), (-12.58, -6.38), (-10.99, -6.47),
        (-9.40, -6.70), (-7.90, -6.45), (-6.20, -5.80), (-5.60, -4.40),
        (-3.52, -3.90), (-1.10, -3.35), (0.40, -2.97), (2.09, -2.95),
        (4.09, -2.49), (5.34, -0.67), (7.54, -0.74), (8.92, 2.14),
        (7.95, 5.63), (7.60, 7.20), (8.25, 8.85), (8.05, 9.55),
        (7.25, 10.15), (6.40, 10.90), (5.72, 11.45), (4.4, 10.4),
        (2.8, 9.9), (1.6, 8.9), (-0.2, 8.2), (-0.6, 9.2),
        (-1.8, 10.8), (-4.2, 13.0), (-7.4, 14.5), (-11.8, 13.6),
        (-15.8, 11.8), (-sea_half, 12.1),
    ]
    indo_world = [remap_old_world(wx, wz) for wx, wz in indo_world_old]
    indo_smooth_bl = [to_blender_xy(wx, wz) for (wx, wz) in dedup_and_smooth_chaikin(indo_world, iterations=1)]
    obj_indo = curve_2d_extrude("INDOCHINA_LAND", [indo_smooth_bl], z0=sea_z + 0.015, depth=0.03, bevel_depth=0.008, mat=mats["indochina"], parent=root, bevel_res=1)
    assign_sea_planar_uv(obj_indo)

    plateau_world = [
        remap_old_world(wx, wz) for wx, wz in [
            (-sea_half, -sea_half), (-5.5, -sea_half), (-5.5, -14.0), (-11.0, -8.0),
            (-10.0, -3.5), (-14.5, -1.0), (-sea_half, -2.5),
        ]
    ]
    obj_plateau = curve_2d_extrude("INDOCHINA_PLATEAU", [[to_blender_xy(wx, wz) for (wx, wz) in plateau_world]], z0=sea_z + 0.045, depth=0.025, bevel_depth=0.006, mat=mats["indochina"], parent=root, bevel_res=1)
    assign_sea_planar_uv(obj_plateau)

    def add_card_deck_tray(name_prefix, wx, wz, card_mat, rot_z_bl=math.pi / 4.0):
        bx, by = to_blender_xy(wx, wz)
        ca, sa = math.cos(rot_z_bl), math.sin(rot_z_bl)

        def rot_pt(lx, ly):
            return (bx + lx * ca - ly * sa, by + lx * sa + ly * ca)

        bm_t = bmesh.new()
        add_local_box(bm_t, bx, by, sea_z + 0.09, 3.7, 4.9, 0.14, rot_z=rot_z_bl)
        for (ox, oy) in [(0, 2.38), (0, -2.38)]:
            px, py = rot_pt(ox, oy)
            add_local_box(bm_t, px, py, sea_z + 0.24, 3.7, 0.18, 0.34, rot_z=rot_z_bl)
        for (ox, oy) in [(-1.78, 0), (1.78, 0)]:
            px, py = rot_pt(ox, oy)
            add_local_box(bm_t, px, py, sea_z + 0.24, 0.18, 4.9, 0.34, rot_z=rot_z_bl)
        build_mesh_obj(f"{name_prefix}_TRAY", bm_t, mats["wood_mid"], parent=root, smooth=False, bevel_w=0.0)

        bm_p = bmesh.new()
        for sx in (-1.78, 1.78):
            for sy in (-2.38, 2.38):
                px, py = rot_pt(sx, sy)
                add_local_box(bm_p, px, py, sea_z + 0.28, 0.26, 0.26, 0.48, rot_z=rot_z_bl)
        build_mesh_obj(f"{name_prefix}_POSTS", bm_p, mats["brass"], parent=root, smooth=False, bevel_w=0.0)

        bm_stack = bmesh.new()
        for k in range(5):
            px, py = rot_pt((k % 2 - 0.5) * 0.04, (k % 3 - 1) * 0.03)
            add_local_box(bm_stack, px, py, sea_z + 0.18 + k * 0.06, 2.85, 3.95, 0.055, rot_z=rot_z_bl + (k - 2) * 0.015)
        build_mesh_obj(f"{name_prefix}_STACK", bm_stack, mats["card_paper"], parent=root, smooth=False, bevel_w=0.0)

        bm_top = bmesh.new()
        hw, hd = 1.44, 1.98
        z_t = sea_z + 0.50
        v = [
            bm_top.verts.new((*rot_pt(-hw, -hd), z_t)),
            bm_top.verts.new((*rot_pt(hw, -hd), z_t)),
            bm_top.verts.new((*rot_pt(hw, hd), z_t)),
            bm_top.verts.new((*rot_pt(-hw, hd), z_t)),
        ]
        f = bm_top.faces.new(v)
        uv_l = bm_top.loops.layers.uv.new("UVMap")
        for loop, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            loop[uv_l].uv = uv
        build_mesh_obj(f"{name_prefix}_TOP", bm_top, card_mat, parent=root, smooth=False, bevel_w=0.0)

    add_card_deck_tray("CARD_CHANCE", -14.2, 8.2, mats["card_chance"])
    add_card_deck_tray("CARD_CHEST", -8.2, 14.2, mats["card_chest"])

    def clean_island_rings(rings):
        cleaned = []
        for r in rings:
            if not r or len(r) < 3:
                continue
            xs = [p[0] for p in r]
            ys = [p[1] for p in r]
            bw_r = max(xs) - min(xs)
            bh_r = max(ys) - min(ys)
            bbox_area = bw_r * bh_r
            if bbox_area <= 0.0:
                continue
            area2 = 0.0
            n_r = len(r)
            for i in range(n_r):
                x1, y1 = r[i]
                x2, y2 = r[(i + 1) % n_r]
                area2 += x1 * y2 - x2 * y1
            area = abs(area2) * 0.5
            fill = area / bbox_area
            aspect = max(bw_r, bh_r) / max(1e-6, min(bw_r, bh_r))
            if area < 0.008 or fill < 0.22 or aspect > 4.5:
                continue
            cleaned.append(r)
        return cleaned

    def add_archipelago_islets(name_prefix, island_key, target_wx, target_wz, box_w, box_d):
        rings = clean_island_rings(map_data["islands"][island_key])
        if not rings:
            return
        all_pts = [pt for r in rings for pt in r]
        min_x = min(p[0] for p in all_pts)
        max_x = max(p[0] for p in all_pts)
        min_y = min(p[1] for p in all_pts)
        max_y = max(p[1] for p in all_pts)
        bw = max(0.05, max_x - min_x)
        bh = max(0.05, max_y - min_y)
        sc = min(box_w / bw, box_d / bh)
        ca, sa = math.cos(VN_DIAG_ANGLE_RAD), math.sin(VN_DIAG_ANGLE_RAD)
        cx_src = (min_x + max_x) * 0.5
        cy_src = (min_y + max_y) * 0.5

        rings_bl = []
        for r in rings:
            wpts = []
            for (px, py) in r:
                lx = (px - cx_src) * sc
                lz = (py - cy_src) * sc
                wx = target_wx + lx * ca - lz * sa
                wz = target_wz + lx * sa + lz * ca
                wpts.append(to_blender_xy(wx, wz))
            if len(wpts) >= 3:
                rings_bl.append(wpts)
        if rings_bl:
            obj_is = curve_2d_extrude(
                f"{name_prefix}_ISLANDS",
                rings_bl,
                z0=sea_z + 0.015,
                depth=0.09,
                bevel_depth=0.008,
                mat=mats["prov_unowned"],
                parent=root,
                bevel_res=0,
            )
            assign_sea_planar_uv(obj_is)

    add_archipelago_islets("HOANG_SA", "hoangSaRaw", 4.2, -12.2, 4.2, 3.2)
    add_archipelago_islets("TRUONG_SA", "truongSaRaw", 15.6, -4.8, 4.4, 3.6)

    out_path = os.path.join(OUT_DIR, "board_tabletop_56.glb")
    export_glb(out_path)
    print(f"[build_tabletop_board_56] Xuất thành công: {out_path}")


if __name__ == "__main__":
    with open(GRAPH_JSON, "r", encoding="utf-8") as f:
        graph_data = json.load(f)
    with open(MAP_JSON, "r", encoding="utf-8") as f:
        map_data = json.load(f)
    with open(PRESET_JSON, "r", encoding="utf-8") as f:
        preset = json.load(f)

    build_tabletop_board_56(graph_data, map_data, preset)
