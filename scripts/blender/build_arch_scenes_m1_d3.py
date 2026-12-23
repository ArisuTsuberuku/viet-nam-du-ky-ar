"""
Mức 1 · Đợt 3 (RV-045): 9 công trình kiến trúc đã có ảnh tham chiếu thật chuẩn:
  13. an_giang_l1   — Cổng Tam quan Rạch Giá
  14. hung_yen_l1   — Văn miếu Xích Đằng
  15. hai_phong_l2  — Đền Kiếp Bạc
  16. dong_thap_l2  — Nhà cổ Huỳnh Thủy Lê
  17. dong_nai_l1   — Văn miếu Trấn Biên
  18. can_tho_l1    — Nhà cổ Bình Thủy
  19. can_tho_l3    — Chợ nổi Cái Răng
  20. son_la_l2     — Nhà tù Sơn La & cây đào Tô Hiệu
  21. cao_bang_l1   — Chùa Trúc Lâm Bản Giốc
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import bpy
import bmesh
from mathutils import Vector

from kitbash_vn_arch import create_crisp_box, create_stepped_stairs, create_waving_flag
from kitbash_vn_hd_extra import create_b2_tree
from kitbash_vn_highdetail import create_sculpted_rock_mound
from lib_diorama import create_cylinder, link_to_parent, make_pbr_mat

import build_statue_scenes as S
from build_arch_scenes_m1 import _wall_with_arch_hole


def _pavilion_tier_roof(name, cx, cy, z_base, w, d, h1, h2, mat_tile, mat_trim, mat_wall, parent):
    """Lầu mái truyền thống 2 tầng tách rời nhỏ gọn (dùng cho Tam quan Rạch Giá / Xích Đằng / Trấn Biên)."""
    create_crisp_box(f"{name}_Wall1", (w * 0.84, d * 0.82, h1 * 0.72), (cx, cy, z_base + h1 * 0.36), mat=mat_wall, parent=parent)
    S.temple_roof(
        f"{name}_Roof1", w, d, z_base + h1 * 0.68, z_base + h1 * 1.15, w * 0.32,
        (mat_tile, mat_trim, mat_wall), parent, loc=(cx, cy), nu=6, nv=3, sag=0.45, upturn=0.025, horn=0.022, thick=0.006,
    )
    if h2 > 0.01:
        z2 = z_base + h1 * 1.05
        create_crisp_box(f"{name}_Wall2", (w * 0.60, d * 0.58, h2 * 0.62), (cx, cy, z2 + h2 * 0.31), mat=mat_wall, parent=parent)
        S.temple_roof(
            f"{name}_Roof2", w * 0.78, d * 0.76, z2 + h2 * 0.58, z2 + h2 * 1.25, w * 0.24,
            (mat_tile, mat_trim, mat_wall), parent, loc=(cx, cy), nu=6, nv=3, sag=0.45, upturn=0.025, horn=0.024, thick=0.006,
        )


def _arch_surround(name, cx, cy, z0, hole_w, hole_h, thk, mat_trim, parent, yaw=0.0, arch_segs=8):
    """Đắp gờ nổi hình vòm bán nguyệt quanh lỗ cửa (chạy theo chu vi lỗ vòm, không bít cửa)."""
    hr = hole_w / 2.0
    spring = max(0.01, hole_h - hr)
    pts = [Vector((cx - hr, cy, z0)), Vector((cx - hr, cy, z0 + spring))]
    for i in range(1, arch_segs):
        a = math.pi * (1.0 - i / arch_segs)
        pts.append(Vector((cx + hr * math.cos(a), cy, z0 + spring + hr * math.sin(a))))
    pts += [Vector((cx + hr, cy, z0 + spring)), Vector((cx + hr, cy, z0))]
    if abs(yaw) > 1e-4:
        cyaw, syaw = math.cos(yaw), math.sin(yaw)
        pts = [Vector((cx + cyaw * (p.x - cx), cy + syaw * (p.x - cx), p.z)) for p in pts]
    S.bars(name, list(zip(pts, pts[1:])), thk, mat_trim, parent, h=thk * 1.1)


# ===========================================================================
# 13. AN GIANG L1 — Cổng Tam quan Rạch Giá
# ===========================================================================
def build_an_giang_l1():
    m, core, env = S.begin("an_giang_l1")
    pink_wall = S.mat9("rg_pink", (0.76, 0.56, 0.53), 0.84)
    deep_red = S.mat9("rg_red", (0.58, 0.17, 0.14), 0.72)
    tile_rose = S.mat9("rg_tile", (0.70, 0.25, 0.22), 0.76)
    cream = S.mat9("rg_cream", (0.86, 0.81, 0.72), 0.82)
    road_grey = S.mat9("rg_road", (0.20, 0.22, 0.25), 0.90)
    stripe_yel = S.mat9("rg_stripe", (0.84, 0.66, 0.22), 0.82)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=road_grey, parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"Sidewalk_{sx}", (0.30, 1.20, 0.020), (sx * 0.63, 0, 0.050), mat=m["stone"], parent=env)
        create_crisp_box(f"Lane_{sx}", (0.040, 1.08, 0.004), (sx * 0.08, 0, 0.042), mat=stripe_yel, parent=env)
        S.bushy_tree(f"RG_Tree_{sx}", 0.24, 0.105, (sx * 0.66, 0.28, 0.060), m, env, seed=710 + sx)
        S.lamp(f"RG_Lamp_{sx}", (sx * 0.52, -0.34, 0.060), 0.26, m, env)

    z0 = 0.040
    # Tường vòm 3 cổng rỗng xuyên suốt — VÒM GIỮA CAO VƯỢT, 2 VÒM BÊN THẤP HƠN
    _wall_with_arch_hole("MainArch", w=0.58, d=0.14, h=0.45, hole_w=0.38, hole_h=0.36, loc=(0, 0, z0), mat_wall=pink_wall, mat_trim=deep_red, parent=core, arch_segs=12)
    _arch_surround("MainRim", 0, -0.072, z0, 0.38, 0.36, 0.015, deep_red, core, arch_segs=12)
    _arch_surround("MainRimB", 0, 0.072, z0, 0.38, 0.36, 0.015, deep_red, core, arch_segs=12)

    for sx in (-1, 1):
        xc = sx * 0.435
        _wall_with_arch_hole(f"SideArch_{sx}", w=0.29, d=0.13, h=0.31, hole_w=0.16, hole_h=0.24, loc=(xc, 0, z0), mat_wall=pink_wall, mat_trim=deep_red, parent=core, arch_segs=8)
        _arch_surround(f"SideRim_{sx}", xc, -0.067, z0, 0.16, 0.24, 0.012, deep_red, core, arch_segs=8)
        _arch_surround(f"SideRimB_{sx}", xc, 0.067, z0, 0.16, 0.24, 0.012, deep_red, core, arch_segs=8)
        # Cặp câu đối đỏ 2 bên trụ vòm chính
        create_crisp_box(f"Banner_{sx}", (0.042, 0.014, 0.21), (sx * 0.245, -0.075, z0 + 0.145), mat=deep_red, parent=core)
        # 2 lầu mái bên TÁCH RỜI trên vòm phụ
        _pavilion_tier_roof(f"SidePav_{sx}", xc, 0.0, z0 + 0.31, 0.26, 0.18, 0.075, 0.055, tile_rose, cream, pink_wall, core)

    # Lầu mái trung tâm 2 tầng TÁCH RỜI đặt trên vòm chính + Cờ Tổ quốc trên nóc
    _pavilion_tier_roof("CenterPav", 0.0, 0.0, z0 + 0.45, 0.38, 0.22, 0.095, 0.075, tile_rose, cream, pink_wall, core)
    S.flag_pole("RG_Flag", (0, 0, z0 + 0.45 + 0.165), 0.14, m, core, w=0.09)
    return S.finish("an_giang_l1")


# ===========================================================================
# 14. HƯNG YÊN L1 — Văn miếu Xích Đằng
# ===========================================================================
def build_hung_yen_l1():
    m, core, env = S.begin("hung_yen_l1")
    grey_stucco = S.mat9("xd_grey", (0.55, 0.56, 0.54), 0.88)
    cream_trim = S.mat9("xd_trim", (0.76, 0.74, 0.69), 0.82)
    red_door = S.mat9("xd_red", (0.52, 0.14, 0.11), 0.76)
    yard_tile = S.mat9("xd_yard", (0.62, 0.42, 0.34), 0.86)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("Yard", (1.22, 0.96, 0.026), (0, 0, 0.053), mat=yard_tile, parent=env)
    create_stepped_stairs("FrontSteps", 0.52, 0.10, 0.028, steps=2, location=(0, -0.51, 0.040), mat_step=m["stone"], with_walls=False, with_posts=False, parent=env)

    for k, (tx, ty) in enumerate(((-0.56, -0.34), (0.56, -0.34), (-0.54, 0.38), (0.54, 0.38))):
        S.bushy_tree(f"XD_Tree_{k}", 0.25, 0.11, (tx, ty, 0.066), m, env, seed=720 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])

    z0 = 0.066
    # Nghi môn vữa xám 2 tầng: tầng dưới 3 cửa vòm xám
    _wall_with_arch_hole("XD_LowC", 0.32, 0.14, 0.25, 0.18, 0.20, (0, -0.06, z0), grey_stucco, cream_trim, core, arch_segs=8)
    _arch_surround("XD_LowCRim", 0, -0.132, z0, 0.18, 0.20, 0.011, cream_trim, core, arch_segs=8)
    for sx in (-1, 1):
        xc = sx * 0.275
        _wall_with_arch_hole(f"XD_LowS_{sx}", 0.23, 0.13, 0.23, 0.12, 0.16, (xc, -0.06, z0), grey_stucco, cream_trim, core, arch_segs=8)
        _arch_surround(f"XD_LowSRim_{sx}", xc, -0.127, z0, 0.12, 0.16, 0.010, cream_trim, core, arch_segs=8)
        # Cánh tường & trụ biểu nối 2 bên
        create_crisp_box(f"SideWall_{sx}", (0.14, 0.05, 0.17), (sx * 0.45, -0.06, z0 + 0.085), mat=grey_stucco, parent=core)
        create_crisp_box(f"NghiTru_{sx}", (0.055, 0.055, 0.34), (sx * 0.53, -0.06, z0 + 0.17), mat=grey_stucco, parent=core)
        create_crisp_box(f"NghiTruCap_{sx}", (0.042, 0.042, 0.042), (sx * 0.53, -0.06, z0 + 0.355), mat=cream_trim, parent=core)

    # Sàn ban công tầng 2 + lan can con tiện trước
    zb = z0 + 0.25
    create_crisp_box("BalconySlab", (0.82, 0.22, 0.022), (0, -0.06, zb), mat=cream_trim, parent=core)
    S.railing("BalconyRail", [(-0.39, -0.165, zb + 0.011), (0.39, -0.165, zb + 0.011)], 0.052, cream_trim, core, step=0.055, w=0.006, mids=1)

    # 3 lầu mái nhỏ tầng trên (giữa lớn hơn + 2 tầng mái; 2 bên nhỏ hơn)
    _pavilion_tier_roof("XD_PavC", 0.0, -0.04, zb + 0.011, 0.28, 0.18, 0.11, 0.065, m["roof_aged"], cream_trim, grey_stucco, core)
    for sx in (-1, 1):
        _pavilion_tier_roof(f"XD_PavS_{sx}", sx * 0.275, -0.04, zb + 0.011, 0.20, 0.15, 0.085, 0.0, m["roof_aged"], cream_trim, grey_stucco, core)
        create_crisp_box(f"XD_Door_{sx}", (0.065, 0.014, 0.11), (sx * 0.275, -0.04, zb + 0.066), mat=red_door, parent=core)
    create_crisp_box("XD_DoorC", (0.085, 0.014, 0.12), (0, -0.04, zb + 0.072), mat=red_door, parent=core)

    # Điện Đại Thành mái lợp thấp phía sau để tạo chiều sâu quần thể
    create_crisp_box("BackHallBody", (0.84, 0.26, 0.14), (0, 0.30, z0 + 0.070), mat=grey_stucco, parent=core)
    create_crisp_box("BackHallDoor", (0.38, 0.018, 0.11), (0, 0.168, z0 + 0.060), mat=red_door, parent=core)
    S.temple_roof("BackHallRoof", 0.94, 0.34, z0 + 0.14, z0 + 0.28, 0.32, (m["roof_aged"], cream_trim, m["wood_dark"]), core, loc=(0, 0.30), nu=6, nv=3, sag=0.45, upturn=0.028, horn=0.025)
    return S.finish("hung_yen_l1")


# ===========================================================================
# 15. HẢI PHÒNG L2 — Đền Kiếp Bạc (Chí Linh, Hải Dương)
# ===========================================================================
def build_hai_phong_l2():
    m, core, env = S.begin("hai_phong_l2")
    lime_wall = S.mat9("kb_wall", (0.76, 0.75, 0.70), 0.88)
    moss_trim = S.mat9("kb_trim", (0.48, 0.48, 0.43), 0.90)
    dark_red = S.mat9("kb_red", (0.50, 0.13, 0.10), 0.78)
    stone_pave = S.mat9("kb_pave", (0.56, 0.54, 0.48), 0.90)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("Court", (1.28, 0.98, 0.024), (0, 0, 0.052), mat=stone_pave, parent=env)
    for k, (tx, ty) in enumerate(((-0.56, -0.34), (0.56, -0.34), (-0.58, 0.34), (0.58, 0.34))):
        S.bushy_tree(f"KB_Tree_{k}", 0.28, 0.12, (tx, ty, 0.064), m, env, seed=730 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])

    z0 = 0.064
    # Nghi môn Kiếp Bạc: TƯỜNG XÂY BA CỬA VÒM, KHÔNG CÓ MÁI NGÓI, ĐỈNH BẬC THANG & BỨC HOÀNH
    _wall_with_arch_hole("KB_MidGate", 0.34, 0.11, 0.34, 0.19, 0.22, (0, -0.14, z0), lime_wall, moss_trim, core, arch_segs=8)
    _arch_surround("KB_MidRim", 0, -0.197, z0, 0.19, 0.22, 0.011, moss_trim, core, arch_segs=8)
    # Trán tường phẳng giật cấp phía trên (KHÔNG MÁI NGÓI)
    create_crisp_box("KB_Crest1", (0.36, 0.13, 0.024), (0, -0.14, z0 + 0.352), mat=moss_trim, parent=core)
    create_crisp_box("KB_Crest2", (0.24, 0.11, 0.044), (0, -0.14, z0 + 0.386), mat=lime_wall, parent=core)
    create_crisp_box("KB_CrestTablet", (0.15, 0.018, 0.046), (0, -0.198, z0 + 0.295), mat=dark_red, parent=core)

    for sx in (-1, 1):
        xc = sx * 0.275
        _wall_with_arch_hole(f"KB_SideGate_{sx}", 0.21, 0.095, 0.26, 0.11, 0.17, (xc, -0.14, z0), lime_wall, moss_trim, core, arch_segs=8)
        _arch_surround(f"KB_SideRim_{sx}", xc, -0.190, z0, 0.11, 0.17, 0.009, moss_trim, core, arch_segs=8)
        create_crisp_box(f"KB_SideCap_{sx}", (0.23, 0.11, 0.020), (xc, -0.14, z0 + 0.27), mat=moss_trim, parent=core)
        # Tường bình phong + TRỤ BIỂU CAO HAI BÊN (búp sen / nghê chầu)
        create_crisp_box(f"KB_WingWall_{sx}", (0.14, 0.06, 0.19), (sx * 0.44, -0.14, z0 + 0.095), mat=lime_wall, parent=core)
        px = sx * 0.525
        create_crisp_box(f"KB_PillarBase_{sx}", (0.095, 0.095, 0.06), (px, -0.14, z0 + 0.03), mat=moss_trim, parent=core)
        create_crisp_box(f"KB_Pillar_{sx}", (0.072, 0.072, 0.40), (px, -0.14, z0 + 0.26), mat=lime_wall, parent=core)
        create_crisp_box(f"KB_PillarBand_{sx}", (0.086, 0.086, 0.022), (px, -0.14, z0 + 0.44), mat=moss_trim, parent=core)
        S.loft(f"KB_Lotus_{sx}", [
            (0.0, S.ngon(6, 0.028, 0, 0)), (0.035, S.ngon(6, 0.042, 0, 0)), (0.078, S.ngon(6, 0.014, 0, 0)), (0.095, S.ngon(6, 0.003, 0, 0)),
        ], moss_trim, core, location=(px, -0.14, z0 + 0.45))

    # Tòa tiền tế mái ngói truyền thống nằm lùi sâu bên trong sân
    create_crisp_box("KB_MainBody", (0.76, 0.28, 0.14), (0, 0.26, z0 + 0.070), mat=lime_wall, parent=core)
    create_crisp_box("KB_MainDoors", (0.44, 0.016, 0.105), (0, 0.118, z0 + 0.055), mat=dark_red, parent=core)
    S.temple_roof("KB_MainRoof", 0.86, 0.36, z0 + 0.14, z0 + 0.28, 0.28, (m["roof_aged"], moss_trim, m["wood_dark"]), core, loc=(0, 0.26), nu=6, nv=3, sag=0.45, upturn=0.028, horn=0.024)
    return S.finish("hai_phong_l2")


# ===========================================================================
# 16. ĐỒNG THÁP L2 — Nhà cổ Huỳnh Thủy Lê (Sa Đéc)
# ===========================================================================
def build_dong_thap_l2():
    m, core, env = S.begin("dong_thap_l2")
    ivory = S.mat9("htl_ivory", (0.85, 0.83, 0.77), 0.82)
    cream_mould = S.mat9("htl_mould", (0.91, 0.89, 0.84), 0.76)
    wood_dark = S.mat9("htl_wood", (0.20, 0.12, 0.075), 0.76)
    green_shutter = S.mat9("htl_shut", (0.14, 0.34, 0.20), 0.78)
    yard_tile = S.mat9("htl_yard", (0.58, 0.34, 0.26), 0.86)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("PorchBase", (1.06, 0.84, 0.052), (0, 0, 0.066), mat=yard_tile, parent=core)
    create_stepped_stairs("PorchSteps", 0.44, 0.12, 0.054, steps=3, location=(0, -0.46, 0.040), mat_step=m["stone"], with_walls=True, parent=core)
    for sx in (-1, 1):
        S.create_palm(f"HTL_Palm_{sx}", 0.24, (sx * 0.60, -0.32, 0.040), m["wood_dark"], m["leaf"], env, seed=740 + sx, fronds=7)
        create_cylinder(f"Pot_{sx}", 0.032, 0.022, 0.036, 8, (sx * 0.34, -0.42, 0.110), mat=m["brick"], parent=env)
        S.bushy_tree(f"PotPlant_{sx}", 0.095, 0.042, (sx * 0.34, -0.42, 0.128), m, env, seed=742 + sx)

    z0 = 0.092
    # Khối nhà gỗ thụt vào phía sau hàng hiên vòm
    create_crisp_box("InnerHall", (0.78, 0.42, 0.27), (0, 0.10, z0 + 0.135), mat=ivory, parent=core)
    create_crisp_box("TimberScreen", (0.72, 0.026, 0.22), (0, -0.112, z0 + 0.11), mat=wood_dark, parent=core)
    for bx in (-0.22, 0.0, 0.22):
        create_crisp_box(f"Shutter_{bx:.2f}", (0.11, 0.016, 0.16), (bx, -0.126, z0 + 0.09), mat=green_shutter, parent=core)

    # Mặt tiền hàng hiên BA VÒM CÓ PHÀO ĐẮP & TƯỜNG CHẮN MÁI kiêu Pháp
    for i, bx in enumerate((-0.26, 0.0, 0.26)):
        _wall_with_arch_hole(f"FacadeBay_{i}", 0.26, 0.042, 0.29, 0.18, 0.23, (bx, -0.26, z0), ivory, cream_mould, core, arch_segs=10)
        _arch_surround(f"ArchMould_{i}", bx, -0.283, z0, 0.18, 0.23, 0.012, cream_mould, core, arch_segs=10)
    for px in (-0.38, -0.13, 0.13, 0.38):
        create_crisp_box(f"Pilaster_{px:.2f}", (0.040, 0.056, 0.30), (px, -0.265, z0 + 0.15), mat=cream_mould, parent=core)
        create_crisp_box(f"Cap_{px:.2f}", (0.056, 0.068, 0.022), (px, -0.265, z0 + 0.30), mat=cream_mould, parent=core)

    # Tường chắn mái mặt tiền uốn vòm cao giữa + 2 chóp cầu
    zp = z0 + 0.29
    create_crisp_box("Cornice", (0.84, 0.08, 0.026), (0, -0.26, zp + 0.013), mat=cream_mould, parent=core)
    create_crisp_box("Parapet", (0.82, 0.042, 0.072), (0, -0.26, zp + 0.062), mat=ivory, parent=core)
    create_crisp_box("CenterPediment", (0.28, 0.048, 0.095), (0, -0.26, zp + 0.095), mat=cream_mould, parent=core)

    # MÁI NÓC THUYỀN CONG kiểu Việt-Hoa phía sau tường chắn mái
    S.temple_roof(
        "HTL_BoatRoof", 0.90, 0.56, z0 + 0.28, z0 + 0.48, 0.30,
        (m["roof_aged"], cream_mould, wood_dark), core, loc=(0, 0.04),
        v_gable=0.45, upturn=0.055, nu=8, nv=4, sag=0.58, horn=0.042, finial=0.0,
    )
    return S.finish("dong_thap_l2")


# ===========================================================================
# 17. ĐỒNG NAI L1 — Văn miếu Trấn Biên (Toàn bộ ngói xanh lục + Hồ nước)
# ===========================================================================
def build_dong_nai_l1():
    m, core, env = S.begin("dong_nai_l1")
    green_tile = S.tex9("tb_green_tile", "tex_green_tile", 0.52)
    gold_trim = S.mat9("tb_gold", (0.76, 0.60, 0.24), 0.55, metal=0.20)
    cream_wall = S.mat9("tb_wall", (0.84, 0.78, 0.64), 0.84)
    terracotta_yard = S.mat9("tb_yard", (0.64, 0.38, 0.28), 0.86)
    pond_water = S.mat9("tb_pond", (0.14, 0.38, 0.34), 0.14, metal=0.08)

    create_crisp_box("Ground", (1.60, 1.34, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    # Sân gạch phía sau + HỒ NƯỚC PHÍA TRƯỚC (-Y)
    create_crisp_box("UpperPlaza", (1.36, 0.84, 0.036), (0, 0.18, 0.058), mat=terracotta_yard, parent=core)
    create_crisp_box("PondBasin", (1.28, 0.36, 0.018), (0, -0.44, 0.049), mat=m["stone"], parent=core)
    create_crisp_box("PondWater", (1.20, 0.30, 0.008), (0, -0.44, 0.056), mat=pond_water, parent=core)
    S.railing("PondRail", [(-0.62, -0.25, 0.076), (0.62, -0.25, 0.076)], 0.040, m["stone"], core, step=0.08, w=0.006, mids=1)

    for k, (tx, ty) in enumerate(((-0.66, 0.48), (0.66, 0.48), (-0.64, 0.02), (0.64, 0.02))):
        S.bushy_tree(f"TB_Tree_{k}", 0.22, 0.10, (tx, ty, 0.040), m, env, seed=750 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])

    z0 = 0.076
    # Nhà thờ chính (Khuê Văn / Bái Đường) NHIỀU LỚP MÁI NGÓI XANH LỤC
    create_crisp_box("MainPlinth", (0.78, 0.38, 0.042), (0, 0.26, z0 + 0.021), mat=m["stone"], parent=core)
    zm = z0 + 0.042
    create_crisp_box("MainCore", (0.66, 0.26, 0.16), (0, 0.26, zm + 0.08), mat=cream_wall, parent=core)
    for px in (-0.31, -0.18, -0.06, 0.06, 0.18, 0.31):
        create_cylinder(f"Col_{px:.2f}", 0.014, 0.016, 0.16, 8, (px, 0.10, zm + 0.08), mat=m["wood_dark"], parent=core)
    # 2 tầng mái xanh lục xếp chồng (trùng diêm)
    S.temple_roof("MainRoof1", 0.78, 0.38, zm + 0.15, zm + 0.26, 0.32, (green_tile, gold_trim, m["wood_dark"]), core, loc=(0, 0.26), nu=8, nv=4, sag=0.48, upturn=0.036, horn=0.028)
    create_crisp_box("UpperClerestory", (0.56, 0.20, 0.065), (0, 0.26, zm + 0.24), mat=cream_wall, parent=core)
    S.temple_roof("MainRoof2", 0.66, 0.28, zm + 0.27, zm + 0.40, 0.27, (green_tile, gold_trim, m["wood_dark"]), core, loc=(0, 0.26), nu=8, nv=4, sag=0.52, upturn=0.040, horn=0.032)

    # Cổng Khuê Văn Các Trấn Biên phía trước sân (-0.12) + 2 nhà bia tả hữu — NGÓI XANH LỤC ĐỒNG BỘ
    _pavilion_tier_roof("TB_Gate", 0.0, -0.12, z0, 0.26, 0.16, 0.12, 0.08, green_tile, gold_trim, cream_wall, core)
    for sx in (-1, 1):
        create_crisp_box(f"SideWing_{sx}", (0.20, 0.22, 0.11), (sx * 0.48, 0.24, z0 + 0.055), mat=cream_wall, parent=core)
        S.temple_roof(f"SideWingRoof_{sx}", 0.25, 0.26, z0 + 0.11, z0 + 0.21, 0.09, (green_tile, gold_trim, m["wood_dark"]), core, loc=(sx * 0.48, 0.24), nu=6, nv=3, sag=0.45, upturn=0.025, horn=0.022)
    return S.finish("dong_nai_l1", keep={"tex_green_tile": 256})


# ===========================================================================
# 18. CẦN THƠ L1 — Nhà cổ Bình Thủy (Tường vàng, cửa chớp xanh, cầu thang đôi uốn cong)
# ===========================================================================
def build_can_tho_l1():
    m, core, env = S.begin("can_tho_l1")
    gold_wall = S.mat9("bt_yellow", (0.86, 0.72, 0.34), 0.80)
    cream_mould = S.mat9("bt_cream", (0.93, 0.90, 0.80), 0.76)
    green_louver = S.mat9("bt_green", (0.12, 0.40, 0.22), 0.74)
    tile_brick = S.mat9("bt_tile", (0.58, 0.24, 0.18), 0.78)
    yard_pave = S.mat9("bt_yard", (0.62, 0.56, 0.46), 0.88)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("FrontYard", (1.28, 0.98, 0.022), (0, 0, 0.051), mat=yard_pave, parent=env)
    for sx in (-1, 1):
        S.create_palm(f"BT_Palm_{sx}", 0.26, (sx * 0.62, 0.36, 0.040), m["wood_dark"], m["leaf"], env, seed=760 + sx, fronds=7)
        S.bushy_tree(f"BT_Bush_{sx}", 0.14, 0.065, (sx * 0.52, -0.34, 0.062), m, env, seed=765 + sx, leaf=m["leaf_moss"])

    z0 = 0.062
    # Bệ nền cao nhà cổ Bình Thủy (với các ô thoáng dưới sàn)
    hp = 0.088
    create_crisp_box("HousePlinth", (0.88, 0.56, hp), (0, 0.14, z0 + hp / 2), mat=cream_mould, parent=core)
    zf = z0 + hp
    create_crisp_box("Veranda", (0.90, 0.16, 0.022), (0, -0.17, zf - 0.011), mat=yard_pave, parent=core)
    create_crisp_box("InnerWall", (0.76, 0.42, 0.27), (0, 0.16, zf + 0.135), mat=gold_wall, parent=core)

    # CỬA CHỚP XANH LỤC phía trong hàng hiên vòm
    for dx in (-0.28, -0.14, 0.0, 0.14, 0.28):
        create_crisp_box(f"GreenShutter_{dx:.2f}", (0.082, 0.016, 0.18), (dx, -0.052, zf + 0.10), mat=green_louver, parent=core)
        create_crisp_box(f"DoorFrame_{dx:.2f}", (0.092, 0.012, 0.19), (dx, -0.048, zf + 0.10), mat=cream_mould, parent=core)

    # Hàng hiên 5 vòm tường vàng + phào đắp kem nổi rõ
    for i, bx in enumerate((-0.34, -0.17, 0.0, 0.17, 0.34)):
        _wall_with_arch_hole(f"BT_Arch_{i}", 0.17, 0.038, 0.26, 0.115, 0.20, (bx, -0.22, zf), gold_wall, cream_mould, core, arch_segs=8)
        _arch_surround(f"BT_ArchTrim_{i}", bx, -0.240, zf, 0.115, 0.20, 0.010, cream_mould, core, arch_segs=8)
    for px in (-0.425, -0.255, -0.085, 0.085, 0.255, 0.425):
        create_crisp_box(f"BT_Col_{px:.2f}", (0.030, 0.048, 0.27), (px, -0.222, zf + 0.135), mat=cream_mould, parent=core)

    # Tường chắn mái có lan can hoa & trán vòm trung tâm + Mái ngói phía sau
    zp = zf + 0.26
    create_crisp_box("BT_Cornice", (0.90, 0.07, 0.022), (0, -0.22, zp + 0.011), mat=cream_mould, parent=core)
    create_crisp_box("BT_Parapet", (0.86, 0.034, 0.055), (0, -0.22, zp + 0.048), mat=gold_wall, parent=core)
    create_crisp_box("BT_Pediment", (0.24, 0.042, 0.082), (0, -0.22, zp + 0.082), mat=cream_mould, parent=core)
    S.temple_roof("BT_MainRoof", 0.92, 0.56, zf + 0.26, zf + 0.44, 0.30, (tile_brick, cream_mould, m["wood_dark"]), core, loc=(0, 0.10), nu=6, nv=3, sag=0.40, upturn=0.015, horn=0.0)

    # Cầu thang đôi: chiếu nghỉ ở giữa hiên, hai cánh liền khối uốn cong 90 độ xoè ra hai bên rồi đổ xuống sân
    yf, n, r0, r1 = -0.245, 8, 0.075, 0.190
    create_crisp_box("StairLanding", (0.24, 0.13, hp), (0, yf - 0.060, z0 + hp / 2), mat=cream_mould, parent=core)
    for sx in (-1, 1):
        P = lambda r, a: (sx * (0.115 + r * math.sin(a)), yf - 0.198 + r * math.cos(a))
        for k in range(n):
            a0, a1, h = k * math.pi / 2 / n, (k + 1) * math.pi / 2 / n, hp * (n - k) / (n + 1)
            ring = [P(r0, a0), P(r0, a1), P(r1, a1), P(r1, a0)]
            S.loft(f"Bac_{sx}_{k}", [(z0, ring), (z0 + h, ring)], cream_mould, core)
        for tag, r in (("Trong", r0), ("Ngoai", r1)):
            S.railing(f"TayVin_{tag}_{sx}", [(*P(r, k * math.pi / 2 / n), z0 + hp * (n - k + 0.6) / (n + 1)) for k in range(n + 1)], 0.052, gold_wall, core, step=0.05, w=0.010, mids=0)
        bx, by = P(r1, math.pi / 2)
        create_crisp_box(f"TruDauThang_{sx}", (0.026, 0.026, 0.075), (bx, by, z0 + 0.037), mat=gold_wall, parent=core)
    S.railing("LanCanChieuNghi", [(-0.115, yf - 0.123, zf), (0.115, yf - 0.123, zf)], 0.052, gold_wall, core, step=0.03, w=0.010, mids=0)
    return S.finish("can_tho_l1")


# ===========================================================================
# 19. CẦN THƠ L3 — Chợ nổi Cái Răng (Ghe bầu, ghe tam bản, cây bẹo tre treo trái cây)
# ===========================================================================
def _build_curved_boat(name, cx, cy, z_water, length, beam, hull_h, yaw, mat_hull, mat_trim, mat_cabin, parent, has_cabin=True):
    """Dựng thân ghe bầu / ghe tam bản cong mũi nhọn 2 đầu bằng bmesh (không dùng hộp vuông)."""
    bm = bmesh.new()
    segs = 7
    rings = []
    for i in range(segs + 1):
        u = (i / segs) * 2.0 - 1.0  # -1..1
        # Hình dáng ghe miền Tây: giữa phình to, mũi lái vót cong & nhổng lên ở 2 đầu
        w_f = max(0.10, math.cos(u * math.pi * 0.48) ** 0.72)
        sheer = hull_h * (0.36 * (u * u))
        keel_z = -hull_h * 0.25 + hull_h * 0.40 * (abs(u) ** 2.6)
        hw = beam * 0.5 * w_f
        bw = hw * 0.58
        x_pos = u * (length * 0.5)
        pts = [
            Vector((x_pos, -hw, hull_h * 0.55 + sheer)),
            Vector((x_pos, -bw, keel_z)),
            Vector((x_pos, bw, keel_z)),
            Vector((x_pos, hw, hull_h * 0.55 + sheer)),
        ]
        rings.append([bm.verts.new(p) for p in pts])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(3):
            bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
        # Sàn boong chìm nhẹ
        bm.faces.new((r0[0], r0[3], r1[3], r1[0]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = (cx, cy, z_water)
    obj.rotation_euler = (0, 0, yaw)
    obj.data.materials.append(mat_hull)
    link_to_parent(obj, parent)

    # Mui khoang ghe vòm cong (trên ghe bầu lớn)
    if has_cabin:
        cyaw, syaw = math.cos(yaw), math.sin(yaw)
        cab_cx = cx - cyaw * (length * 0.14)
        cab_cy = cy - syaw * (length * 0.14)
        create_crisp_box(f"{name}_Cabin", (length * 0.34, beam * 0.72, hull_h * 0.85), (cab_cx, cab_cy, z_water + hull_h * 0.90), rotation=(0, 0, yaw), mat=mat_cabin, parent=parent)
        create_crisp_box(f"{name}_CabinRoof", (length * 0.38, beam * 0.78, 0.014), (cab_cx, cab_cy, z_water + hull_h * 1.35), rotation=(0, 0, yaw), mat=mat_trim, parent=parent)


def _cay_beo_pole(name, bx, by, bz, h, fruit_mats, parent, mat_bamboo):
    """Dựng cây bẹo sào tre nghiêng nhẹ ở mũi ghe treo lủng lẳng trái cây."""
    top = (bx + 0.028, by - 0.015, bz + h)
    S.bars(f"{name}_Pole", [((bx, by, bz), top)], 0.005, mat_bamboo, parent)
    # Thanh ngang nhỏ trên ngọn & các trái cây treo
    S.bars(f"{name}_Cross", [((top[0] - 0.024, top[1], top[2] - 0.030), (top[0] + 0.024, top[1], top[2] - 0.030))], 0.004, mat_bamboo, parent)
    for k, fm in enumerate(fruit_mats[:3]):
        fx = top[0] + (k - 1) * 0.018
        fz = top[2] - 0.048 - (k % 2) * 0.014
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, radius=0.015, location=(fx, top[1], fz))
        fr = bpy.context.active_object
        fr.name = f"{name}_Fruit_{k}"
        fr.data.materials.append(fm)
        link_to_parent(fr, parent)


def build_can_tho_l3():
    m, core, env = S.begin("can_tho_l3")
    mekong_mud = S.mat9("cr_river", (0.34, 0.24, 0.15), 0.18, metal=0.05)
    hull_wood = S.mat9("cr_hull", (0.24, 0.14, 0.075), 0.78)
    hull_teal = S.mat9("cr_teal", (0.14, 0.34, 0.36), 0.72)
    hull_blue = S.mat9("cr_blue", (0.16, 0.28, 0.48), 0.72)
    cabin_tin = S.mat9("cr_tin", (0.58, 0.62, 0.66), 0.56, metal=0.25)
    bamboo = S.mat9("cr_bamboo", (0.58, 0.50, 0.26), 0.80)
    watermelon = S.mat9("cr_melon", (0.12, 0.44, 0.16), 0.52)
    pineapple = S.mat9("cr_pine", (0.86, 0.62, 0.14), 0.62)
    tomato_red = S.mat9("cr_red", (0.80, 0.18, 0.14), 0.54)
    dock_wood = S.mat9("cr_dock", (0.30, 0.20, 0.12), 0.86)
    bridge_deck = S.mat9("nk_deck", (0.86, 0.85, 0.82), 0.68)
    bridge_gold = S.mat9("nk_gold", (0.94, 0.74, 0.16), 0.28, metal=0.58)
    lotus_glow = make_pbr_mat("MAT_NK_GLOW", (1.0, 0.84, 0.38, 1.0), roughness=0.3, emission=(1.0, 0.78, 0.24, 1.0), emission_strength=1.4)

    create_crisp_box("RiverBase", (1.60, 1.28, 0.046), (0, 0, 0.023), mat=mekong_mud, parent=env)
    # Hai bờ Bến Ninh Kiều (sau-trái) & Cồn Ấu (phải-trước) đón hai đầu Cầu đi bộ Ninh Kiều
    create_crisp_box("NinhKieuBank", (0.48, 0.30, 0.044), (-0.48, 0.48, 0.060), mat=m["grass"], parent=env)
    create_crisp_box("NinhKieuEmbank", (0.48, 0.04, 0.056), (-0.48, 0.34, 0.060), mat=m["stone"], parent=env)
    create_crisp_box("ConAuBank", (0.36, 0.42, 0.044), (0.60, -0.34, 0.060), mat=m["grass"], parent=env)
    create_crisp_box("WoodenPier", (0.14, 0.20, 0.016), (-0.54, 0.24, 0.056), mat=dock_wood, parent=env)
    S.create_palm("CR_Palm1", 0.26, (-0.64, 0.50, 0.082), m["wood_dark"], m["leaf"], env, seed=771, fronds=7)
    S.create_palm("CR_Palm2", 0.24, (0.66, -0.46, 0.082), m["wood_dark"], m["leaf"], env, seed=772, fronds=7)
    S.bushy_tree("NK_ParkTree", 0.22, 0.10, (0.66, -0.22, 0.082), m, env, seed=773)

    # 1) CẦU ĐI BỘ NINH KIỀU uốn chữ S thanh thoát qua góc sau-phải + 2 đài hoa sen vàng rực rỡ
    n_seg = 16
    hw_b = 0.048
    pts_c, left_rail, right_rail = [], [], []
    for i in range(n_seg + 1):
        t = i / n_seg
        # Đường cong chữ S từ Bến Ninh Kiều (-0.28, 0.48) qua giữa vịnh tới Cồn Ấu (0.58, -0.18)
        bx = -0.30 + 0.88 * t + 0.095 * math.sin(t * math.tau)
        by = 0.48 - 0.68 * t + 0.135 * math.sin(t * math.pi * 1.15)
        bz = 0.082 + 0.072 * math.sin(t * math.pi)
        pts_c.append(Vector((bx, by, bz)))

    # Tính vector pháp tuyến ngang hai bên mép cầu để tạo sàn cầu S-curve & lan can liền mạch
    deck_rings = []
    bm = bmesh.new()
    for i, p in enumerate(pts_c):
        d = (pts_c[min(n_seg, i + 1)] - pts_c[max(0, i - 1)]).normalized()
        side = Vector((-d.y, d.x, 0.0)).normalized()
        v_tl = bm.verts.new(p - side * hw_b)
        v_tr = bm.verts.new(p + side * hw_b)
        v_bl = bm.verts.new(p - side * hw_b - Vector((0, 0, 0.018)))
        v_br = bm.verts.new(p + side * hw_b - Vector((0, 0, 0.018)))
        deck_rings.append((v_tl, v_tr, v_bl, v_br))
        left_rail.append(p - side * (hw_b - 0.004))
        right_rail.append(p + side * (hw_b - 0.004))
    for r0, r1 in zip(deck_rings, deck_rings[1:]):
        bm.faces.new((r0[0], r0[1], r1[1], r1[0]))
        bm.faces.new((r0[3], r0[2], r1[2], r1[3]))
        bm.faces.new((r0[2], r0[0], r1[0], r1[2]))
        bm.faces.new((r0[1], r0[3], r1[3], r1[1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_br = bpy.data.meshes.new("NinhKieuBridge_Mesh")
    bm.to_mesh(me_br); bm.free()
    obj_br = bpy.data.objects.new("NinhKieuBridge", me_br)
    obj_br.data.materials.append(bridge_deck)
    link_to_parent(obj_br, core)
    S.railing("NK_RailL", left_rail, 0.028, bridge_deck, core, step=0.055, w=0.004, mids=1)
    S.railing("NK_RailR", right_rail, 0.028, bridge_deck, core, step=0.055, w=0.004, mids=1)

    for idx_p, ti in enumerate((3, 6, 8, 10, 13)):
        pc = pts_c[ti]
        create_cylinder(f"NK_Pier_{idx_p}", 0.016, 0.018, pc.z - 0.02, 8, (pc.x, pc.y, (pc.z + 0.02) * 0.5), mat=bridge_deck, parent=core, bevel=0.0)
        if ti in (6, 10):
            # Hai đài hoa sen vàng biểu tượng của Cầu đi bộ Ninh Kiều!
            create_cylinder(f"NK_LotusPad_{idx_p}", 0.088, 0.072, 0.016, 12, (pc.x, pc.y, pc.z - 0.004), mat=bridge_deck, parent=core, bevel=0.0)
            for pi in range(8):
                ang = pi * math.tau / 8.0
                create_crisp_box(f"NK_LotusPetal_{idx_p}_{pi}", (0.032, 0.010, 0.074), (pc.x + math.cos(ang) * 0.048, pc.y + math.sin(ang) * 0.048, pc.z + 0.050), rotation=(0.45, 0, ang + math.pi * 0.5), mat=bridge_gold, parent=core)
            create_cylinder(f"NK_LotusCore_{idx_p}", 0.016, 0.008, 0.095, 8, (pc.x, pc.y, pc.z + 0.048), mat=lotus_glow, parent=core, bevel=0.0)

    # 2) CHỢ NỔI CÁI RĂNG: cụm ghe bầu & tam bản dồn về giữa-trái & phía trước mặt sông
    zw = 0.048
    boats = [
        ("GheBau_1", -0.36, -0.14, 0.52, 0.15, 0.068, 0.24, hull_wood, hull_teal, True, [watermelon, tomato_red, pineapple]),
        ("GheBau_2", -0.02, -0.04, 0.48, 0.14, 0.064, -0.32, hull_wood, hull_blue, True, [pineapple, watermelon, tomato_red]),
        ("GheBau_3", -0.34, 0.10, 0.40, 0.125, 0.058, 0.10, hull_teal, hull_wood, True, [tomato_red, pineapple, watermelon]),
        ("TamBan_1", -0.30, -0.36, 0.32, 0.088, 0.044, 0.48, hull_wood, cabin_tin, False, [pineapple, watermelon]),
        ("TamBan_2", 0.10, -0.32, 0.30, 0.084, 0.042, -0.58, hull_blue, cabin_tin, False, [tomato_red, pineapple]),
    ]
    for bname, bx, by, blen, bbeam, bh, byaw, mh, mt, has_cab, fms in boats:
        _build_curved_boat(bname, bx, by, zw, blen, bbeam, bh, byaw, mh, mt, cabin_tin, core, has_cabin=has_cab)
        cyaw, syaw = math.cos(byaw), math.sin(byaw)
        for j in range(4):
            u = 0.06 + j * 0.042
            fx = bx + cyaw * u + (j % 2 - 0.5) * 0.030
            fy = by + syaw * u + (j % 2 - 0.5) * 0.024
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, radius=0.017, location=(fx, fy, zw + bh * 0.65))
            fr = bpy.context.active_object
            fr.name = f"{bname}_Cargo_{j}"
            fr.data.materials.append(fms[j % len(fms)])
            link_to_parent(fr, core)
        px = bx + cyaw * (blen * 0.34)
        py = by + syaw * (blen * 0.34)
        _cay_beo_pole(f"{bname}_Beo", px, py, zw + bh * 0.55, 0.23 if has_cab else 0.17, fms, core, bamboo)
    return S.finish("can_tho_l3")


# ===========================================================================
# 20. SƠN LA L2 — Nhà tù Sơn La & Cây đào Tô Hiệu
# ===========================================================================
def build_son_la_l2():
    m, core, env = S.begin("son_la_l2")
    ruin_brick = S.tex9("sl_ruin", "tex_brick_ruin", 0.90)
    dark_stone = S.mat9("sl_stone", (0.34, 0.32, 0.29), 0.92)
    colonial_wall = S.mat9("sl_col_wall", (0.80, 0.77, 0.68), 0.86)
    peach_blossom = S.mat9("sl_peach", (0.94, 0.56, 0.66), 0.82)
    peach_deep = S.mat9("sl_peach2", (0.88, 0.38, 0.52), 0.84)
    dirt_yard = S.mat9("sl_yard", (0.48, 0.44, 0.38), 0.92)

    create_crisp_box("HillGround", (1.58, 1.26, 0.046), (0, 0, 0.023), mat=m["grass"], parent=env)
    create_crisp_box("PrisonCourtyard", (1.16, 0.92, 0.024), (0, 0, 0.058), mat=dirt_yard, parent=env)

    z0 = 0.070
    # Nhà 2 tầng kiến trúc Pháp nguyên vẹn phía sau (+Y)
    create_crisp_box("MainPrisonBldg", (0.76, 0.24, 0.27), (0, 0.28, z0 + 0.135), mat=colonial_wall, parent=core)
    create_crisp_box("BldgRoof", (0.82, 0.30, 0.018), (0, 0.28, z0 + 0.278), mat=m["roof_aged"], parent=core)
    # Mái dốc 2 bên hiên nhà 2 tầng
    S.temple_roof("MainBldgRoof", 0.82, 0.30, z0 + 0.27, z0 + 0.36, 0.32, (m["roof_aged"], m["stone"], m["wood_dark"]), core, loc=(0, 0.28), nu=6, nv=3, sag=0.10, upturn=0.0, horn=0.0)
    for fz in (z0 + 0.075, z0 + 0.195):
        for wx in (-0.26, -0.09, 0.09, 0.26):
            create_crisp_box(f"Win_{fz:.2f}_{wx:.2f}", (0.055, 0.016, 0.072), (wx, 0.156, fz), mat=m["wood_dark"], parent=core)

    # TƯỜNG GẠCH ĐỔ NÁT phía trước & hai bên sân (vỡ khuyết răng cưa lộ kết cấu gạch trần)
    _wall_with_arch_hole("FrontGateRuin", 0.38, 0.068, 0.21, 0.14, 0.15, (0, -0.32, z0), ruin_brick, dark_stone, core, arch_segs=8)
    ruin_segments = [
        ("RuinFL1", -0.36, -0.30, 0.28, 0.062, 0.155, 0.0),
        ("RuinFL2", -0.49, -0.20, 0.062, 0.24, 0.185, 0.0),
        ("RuinML", -0.32, -0.04, 0.062, 0.38, 0.125, 0.0),
        ("RuinFR1", 0.36, -0.30, 0.28, 0.062, 0.135, 0.0),
        ("RuinFR2", 0.49, -0.18, 0.062, 0.28, 0.175, 0.0),
        ("RuinMR", 0.34, 0.02, 0.062, 0.26, 0.155, 0.0),
        ("CellWallBack", -0.22, 0.08, 0.16, 0.055, 0.11, 0.0),
    ]
    for rname, rx, ry, rw, rd, rh, ryaw in ruin_segments:
        create_crisp_box(rname, (rw, rd, rh), (rx, ry, z0 + rh / 2), rotation=(0, 0, ryaw), mat=ruin_brick, parent=core)
        # Gạch vỡ lồi lõm trên đỉnh tường đổ
        create_crisp_box(f"{rname}_Jagged", (rw * 0.48, rd * 0.92, rh * 0.28), (rx - rw * 0.18, ry, z0 + rh + rh * 0.12), mat=ruin_brick, parent=core)

    # CÂY ĐÀO TÔ HIỆU NỞ HOA HỒNG GIỮA SÂN (-0.02, -0.04)
    S.bushy_tree("CayDaoToHieu_Main", 0.24, 0.115, (0.02, -0.05, z0), m, core, seed=781, leaf=peach_blossom)
    S.bushy_tree("CayDaoToHieu_Accent", 0.18, 0.072, (0.08, -0.03, z0 + 0.04), m, core, seed=782, leaf=peach_deep)
    create_crisp_box("StonePlaque", (0.065, 0.024, 0.068), (-0.12, -0.08, z0 + 0.034), mat=dark_stone, parent=core)
    return S.finish("son_la_l2", keep={"tex_brick_ruin": 256})


# ===========================================================================
# 21. CAO BẰNG L1 — Chùa Phật tích Trúc Lâm Bản Giốc
# ===========================================================================
def build_cao_bang_l1():
    m, core, env = S.begin("cao_bang_l1")
    sandstone = S.mat9("cb_plaza", (0.76, 0.67, 0.50), 0.86)
    white_stone = S.mat9("cb_rail", (0.84, 0.84, 0.82), 0.80)
    quan_am_white = S.mat9("cb_qa", (0.94, 0.94, 0.92), 0.45)
    karst_green = S.mat9("cb_karst", (0.20, 0.34, 0.18), 0.92)
    terracotta_tile = S.mat9("cb_tile", (0.68, 0.26, 0.14), 0.72)

    create_crisp_box("ValleyFloor", (1.62, 1.32, 0.036), (0, 0, 0.018), mat=m["grass"], parent=env)
    # Dãy núi đá vôi Trùng Khánh nhấp nhô phía sau (+Y) nhìn từ sân chùa
    for k, (kx, ky, kr, kh) in enumerate(((-0.48, 0.36, 0.28, 0.42), (-0.14, 0.40, 0.32, 0.52), (0.22, 0.38, 0.28, 0.46), (0.50, 0.34, 0.24, 0.36))):
        create_sculpted_rock_mound(f"Karst_{k}", kr * 1.05, kr * 0.72, kh, subdivisions=14, noise_amp=0.14, seed=790 + k, location=(kx, ky, 0.032), mat=karst_green, parent=env, flat_top_ratio=0.18)

    # Sân đá cao (gò đá rộng phẳng có lan can đá trắng vây quanh + bậc thang trước)
    hz = 0.14
    create_crisp_box("StoneHill", (1.10, 0.82, hz), (0, -0.06, 0.036 + hz / 2), mat=m["stone"], parent=core)
    zp = 0.036 + hz
    create_crisp_box("PlazaTile", (1.02, 0.74, 0.016), (0, -0.06, zp + 0.008), mat=sandstone, parent=core)
    zp += 0.016
    create_stepped_stairs("PlazaSteps", 0.34, 0.22, hz + 0.016, steps=6, location=(0, -0.58, 0.036), mat_step=white_stone, with_walls=True, parent=core)

    # Lan can đá trắng 3 mặt quanh sân cao
    S.railing("PlazaRail_L", [(-0.49, -0.41, zp), (-0.49, 0.29, zp), (0.49, 0.29, zp), (0.49, -0.41, zp)], 0.044, white_stone, core, step=0.075, w=0.006, mids=1)
    S.railing("PlazaRail_FL", [(-0.49, -0.41, zp), (-0.18, -0.41, zp)], 0.044, white_stone, core, step=0.075, w=0.006, mids=1)
    S.railing("PlazaRail_FR", [(0.18, -0.41, zp), (0.49, -0.41, zp)], 0.044, white_stone, core, step=0.075, w=0.006, mids=1)

    # Lầu Hai Lớp Mái giữa sân cao (Tam quan / Phật tích Lầu)
    create_crisp_box("HallBase", (0.46, 0.36, 0.028), (-0.06, 0.04, zp + 0.014), mat=white_stone, parent=core)
    zh = zp + 0.028
    for px in (-0.22, -0.06, 0.10):
        for py in (-0.09, 0.17):
            create_cylinder(f"HallCol_{px:.2f}_{py:.2f}", 0.014, 0.015, 0.135, 8, (px, py, zh + 0.068), mat=m["wood_dark"], parent=core)
    create_crisp_box("HallCore", (0.30, 0.22, 0.12), (-0.06, 0.04, zh + 0.060), mat=m["gold"], parent=core)
    S.temple_roof("HallRoof1", 0.50, 0.40, zh + 0.13, zh + 0.22, 0.18, (terracotta_tile, white_stone, m["wood_dark"]), core, loc=(-0.06, 0.04), nu=8, nv=3, sag=0.52, upturn=0.036, horn=0.028)
    create_crisp_box("HallTier2", (0.28, 0.20, 0.082), (-0.06, 0.04, zh + 0.24), mat=m["wood_dark"], parent=core)
    S.temple_roof("HallRoof2", 0.40, 0.30, zh + 0.27, zh + 0.37, 0.14, (terracotta_tile, white_stone, m["wood_dark"]), core, loc=(-0.06, 0.04), nu=8, nv=3, sag=0.52, upturn=0.038, horn=0.030)

    # Tượng Quan Âm trắng đứng trên đài sen bên sân phải nhìn ra thung lũng
    qx, qy = 0.34, -0.10
    create_crisp_box("QA_Base", (0.11, 0.11, 0.046), (qx, qy, zp + 0.023), mat=white_stone, parent=core)
    S.loft("QA_Lotus", [(0.0, S.ngon(10, 0.038, 0, 0)), (0.022, S.ngon(10, 0.046, 0, 0)), (0.036, S.ngon(10, 0.028, 0, 0))], quan_am_white, core, location=(qx, qy, zp + 0.046))
    S.loft("QA_Body", [
        (0.0, S.ngon(10, 0.028, 0, 0)), (0.06, S.ngon(10, 0.024, 0, 0)), (0.12, S.ngon(10, 0.020, 0, 0)), (0.145, S.ngon(10, 0.010, 0, 0)),
    ], quan_am_white, core, location=(qx, qy, zp + 0.082), smooth=True)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.016, location=(qx, qy, zp + 0.242))
    qh = bpy.context.active_object
    qh.name = "QA_Head"
    qh.data.materials.append(quan_am_white)
    link_to_parent(qh, core)
    return S.finish("cao_bang_l1")


ARCH_M1_D3_SCENES = {
    "an_giang_l1": build_an_giang_l1,
    "hung_yen_l1": build_hung_yen_l1,
    "hai_phong_l2": build_hai_phong_l2,
    "dong_thap_l2": build_dong_thap_l2,
    "dong_nai_l1": build_dong_nai_l1,
    "can_tho_l1": build_can_tho_l1,
    "can_tho_l3": build_can_tho_l3,
    "son_la_l2": build_son_la_l2,
    "cao_bang_l1": build_cao_bang_l1,
}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for lid in (args or ARCH_M1_D3_SCENES):
        ARCH_M1_D3_SCENES[lid]()
