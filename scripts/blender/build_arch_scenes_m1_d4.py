"""
Mức 1 · Đợt 4 (RV-045): 8 công trình bám ảnh thật vừa khôi phục ở Phase 1:
  22. ca_mau_l1     — Nhà Công tử Bạc Liêu (mái bằng sân thượng có lan can)
  23. bac_ninh_l1   — Chùa Vĩnh Nghiêm Bắc Giang (gác chuông 2 tầng 8 mái + dãy nhà gạch trần)
  24. thanh_hoa_l2  — Chính điện Lam Kinh (gỗ nâu, hàng cột hở, 3 nếp chữ Công)
  25. ha_tinh_l1    — Khu lưu niệm Nguyễn Du (nhà thờ thấp, cây cổ thụ)
  26. ha_tinh_l2    — Chùa Hương Tích Hà Tĩnh (cổng đá trên sườn núi)
  27. lai_chau_l1   — Đền vua Lê Thái Tổ & Bia Lê Lợi (bia đá khắc thơ làm điểm chính)
  28. dak_lak_l3    — Bảo tàng Thế giới Cà phê (5 khối mái cong sáng/đá bazan, kính lớn đầu hồi)
  29. vinh_long_l1  — Lò gạch Mang Thít (lò thân bầu to xếp sát nhau bên rạch nước)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import bpy
import bmesh
from mathutils import Vector

from kitbash_vn_arch import create_crisp_box, create_stepped_stairs
from kitbash_vn_hd_extra import create_pine_tree_hd
from kitbash_vn_highdetail import create_sculpted_rock_mound
from lib_diorama import create_cylinder, link_to_parent

import build_statue_scenes as S
from build_arch_scenes_m1 import _wall_with_arch_hole


# ===========================================================================
# 22. CÀ MAU L1 — Nhà Công tử Bạc Liêu (Bỏ mái dốc, sân thượng có lan can)
# ===========================================================================
def build_ca_mau_l1():
    m, core, env = S.begin("ca_mau_l1")
    butter_cream = S.mat9("bl_cream", (0.90, 0.84, 0.56), 0.78)
    white_trim = S.mat9("bl_white", (0.93, 0.92, 0.88), 0.74)
    shutter_mint = S.mat9("bl_mint", (0.48, 0.74, 0.76), 0.70)
    dark_glass = S.mat9("bl_glass", (0.14, 0.22, 0.28), 0.18, metal=0.25)
    pavement = S.mat9("bl_road", (0.28, 0.30, 0.32), 0.90)
    ochre_gate = S.mat9("bl_gate", (0.86, 0.66, 0.38), 0.80)

    create_crisp_box("RoadGround", (1.58, 1.26, 0.040), (0, 0, 0.020), mat=pavement, parent=env)
    create_crisp_box("VillaCourt", (1.40, 0.88, 0.026), (0, 0.14, 0.053), mat=m["stone"], parent=core)
    create_stepped_stairs("SidewalkCurb", 1.38, 0.06, 0.026, steps=2, location=(0, -0.32, 0.040), mat_step=m["stone"], with_walls=False, with_posts=False, parent=env)

    # Hàng cau/cọ cảnh vỉa hè trước cổng (giống ref_01)
    for px in (-0.54, -0.28, 0.28, 0.54):
        S.create_palm(f"BL_Palm_{px:.2f}", 0.22, (px, -0.37, 0.040), m["wood_dark"], m["leaf"], env, seed=801 + int(abs(px) * 10), fronds=6)
    S.bushy_tree("BL_CornerTree", 0.28, 0.125, (0.62, 0.42, 0.040), m, env, seed=809)

    z0 = 0.066
    # Thân biệt thự 2 tầng kiến trúc Pháp đối xứng + cổng hiên nhô nhẹ giữa
    create_crisp_box("MainBlock", (0.98, 0.52, 0.36), (0, 0.14, z0 + 0.18), mat=butter_cream, parent=core)
    create_crisp_box("CenterPortico", (0.34, 0.08, 0.36), (0, -0.14, z0 + 0.18), mat=butter_cream, parent=core)
    create_crisp_box("Cornice1", (1.03, 0.56, 0.018), (0, 0.14, z0 + 0.18), mat=white_trim, parent=core)
    create_crisp_box("Cornice2", (1.04, 0.57, 0.022), (0, 0.14, z0 + 0.36), mat=white_trim, parent=core)

    # Cửa sổ chớp xanh ngọc 2 tầng & phào cột Pháp áp tường
    for wx in (-0.38, -0.23, 0.0, 0.23, 0.38):
        fy = -0.185 if abs(wx) < 0.15 else -0.125
        for fz in (z0 + 0.095, z0 + 0.275):
            create_crisp_box(f"WinFr_{wx:.2f}_{fz:.2f}", (0.090, 0.014, 0.115), (wx, fy, fz), mat=white_trim, parent=core)
            create_crisp_box(f"WinGl_{wx:.2f}_{fz:.2f}", (0.066, 0.018, 0.092), (wx, fy - 0.002, fz), mat=dark_glass, parent=core)
            for sx in (-1, 1):
                create_crisp_box(f"Shut_{sx}_{wx:.2f}_{fz:.2f}", (0.022, 0.016, 0.095), (wx + sx * 0.048, fy - 0.006, fz), mat=shutter_mint, parent=core)
    for px in (-0.48, -0.30, -0.16, 0.16, 0.30, 0.48):
        create_crisp_box(f"Pilaster_{px:.2f}", (0.028, 0.024, 0.36), (px, -0.126, z0 + 0.18), mat=white_trim, parent=core)

    # BỎ MÁI DỐC — LÀM MÁI BẰNG SÂN THƯỢNG CÓ LAN CAN CON TIỆN + TRÁN ĐỈNH GIỮA
    zr = z0 + 0.371
    create_crisp_box("FlatRoofSlab", (1.02, 0.56, 0.018), (0, 0.14, zr - 0.004), mat=m["concrete_old"], parent=core)
    S.railing("RoofRail", [
        (-0.49, -0.12, zr), (0.49, -0.12, zr), (0.49, 0.40, zr), (-0.49, 0.40, zr)
    ], 0.056, white_trim, core, step=0.048, w=0.006, mids=1, closed=True)
    create_crisp_box("RoofCenterCrest", (0.28, 0.036, 0.078), (0, -0.12, zr + 0.039), mat=butter_cream, parent=core)
    create_crisp_box("RoofCenterCap", (0.31, 0.044, 0.016), (0, -0.12, zr + 0.082), mat=white_trim, parent=core)

    # Hàng rào cổng sắt trắng & trụ cổng vàng trước sân (-0.28)
    create_crisp_box("LowFenceWall", (1.30, 0.030, 0.036), (0, -0.28, z0 + 0.018), mat=ochre_gate, parent=core)
    S.railing("IronFence", [(-0.63, -0.28, z0 + 0.036), (-0.14, -0.28, z0 + 0.036)], 0.080, white_trim, core, step=0.040, w=0.005, mids=1)
    S.railing("IronFenceR", [(0.14, -0.28, z0 + 0.036), (0.63, -0.28, z0 + 0.036)], 0.080, white_trim, core, step=0.040, w=0.005, mids=1)
    for gx in (-0.13, 0.13):
        create_crisp_box(f"GatePier_{gx:.2f}", (0.048, 0.048, 0.15), (gx, -0.28, z0 + 0.075), mat=ochre_gate, parent=core)
    S.railing("WhiteGate", [(-0.10, -0.28, z0 + 0.005), (0.10, -0.28, z0 + 0.005)], 0.115, white_trim, core, step=0.028, w=0.005, mids=2)
    return S.finish("ca_mau_l1")


# ===========================================================================
# 23. BẮC NINH L1 — Chùa Vĩnh Nghiêm Bắc Giang (Gác chuông 2 tầng 8 mái + dãy nhà gạch trần)
# ===========================================================================
def build_bac_ninh_l1():
    m, core, env = S.begin("bac_ninh_l1")
    bare_brick = S.tex9("vn_brick", "tex_brick_ruin", 0.88)
    old_tile = S.tex9("vn_tile", "tex_vt_ngoi", 0.78)
    ridge_moss = S.mat9("vn_ridge", (0.42, 0.39, 0.35), 0.86)
    courtyard_pave = S.mat9("vn_yard", (0.44, 0.42, 0.38), 0.90)
    bell_bronze = S.mat9("vn_bell", (0.56, 0.42, 0.18), 0.36, metal=0.72)

    create_crisp_box("Ground", (1.58, 1.28, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("CourtPlaza", (1.30, 1.02, 0.024), (0, 0, 0.052), mat=courtyard_pave, parent=env)
    # Hàng thông & cây cổ thụ sân chùa (giống ref_02)
    create_pine_tree_hd("VN_Pine1", height=0.36, crown_r=0.10, location=(-0.42, -0.10, 0.064), mat_trunk=m["wood_dark"], mat_leaf=m["leaf_moss"], parent=env, seed=811)
    create_pine_tree_hd("VN_Pine2", height=0.34, crown_r=0.10, location=(0.46, -0.08, 0.064), mat_trunk=m["wood_dark"], mat_leaf=m["leaf"], parent=env, seed=812)
    S.bushy_tree("VN_ShadeL", 0.28, 0.125, (-0.58, 0.34, 0.064), m, env, seed=813)
    S.bushy_tree("VN_ShadeR", 0.26, 0.115, (0.58, 0.34, 0.064), m, env, seed=814, leaf=m["leaf_moss"])

    z0 = 0.064
    # GÁC CHUÔNG HAI TẦNG TÁM MÁI nổi bật phía trước trục chính (-0.28)
    create_crisp_box("BellPlinth", (0.36, 0.36, 0.036), (0, -0.26, z0 + 0.018), mat=m["stone"], parent=core)
    zb = z0 + 0.036
    _wall_with_arch_hole("BellBaseF", 0.26, 0.26, 0.15, 0.11, 0.11, (0, -0.26, zb), bare_brick, m["stone"], core, arch_segs=8)
    # Tầng mái thứ nhất (4 mái cong -> ghép đôi mái = 8 mái trên 2 tầng)
    S.temple_roof("BellRoof1", 0.38, 0.38, zb + 0.145, zb + 0.225, 0.075, (old_tile, ridge_moss, m["wood_dark"]), core, loc=(0, -0.26), v_gable=0.65, nu=6, nv=3, sag=0.52, upturn=0.042, horn=0.032)
    # Tầng lầu chuông mở 4 cột + chuông đồng ở giữa
    z2 = zb + 0.205
    for sx in (-1, 1):
        for sy in (-1, 1):
            create_cylinder(f"BellCol_{sx}_{sy}", 0.012, 0.013, 0.13, 8, (sx * 0.09, -0.26 + sy * 0.09, z2 + 0.065), mat=m["wood_dark"], parent=core)
    S.railing("BellRail", [(-0.10, -0.36, z2 + 0.01), (0.10, -0.36, z2 + 0.01), (0.10, -0.16, z2 + 0.01), (-0.10, -0.16, z2 + 0.01)], 0.034, m["wood_dark"], core, step=0.04, w=0.005, closed=True)
    create_cylinder("BronzeBell", 0.032, 0.020, 0.065, 10, (0, -0.26, z2 + 0.070), mat=bell_bronze, parent=core)
    S.temple_roof("BellRoof2", 0.32, 0.32, z2 + 0.12, z2 + 0.23, 0.035, (old_tile, ridge_moss, m["wood_dark"]), core, loc=(0, -0.26), v_gable=0.80, nu=6, nv=3, sag=0.55, upturn=0.045, horn=0.036)

    # DÃY NHÀ GẠCH TRẦN DÀI phía sau (Tam Bảo) + hai dãy hành lang Tổ đường hai bên (dùng gable_roof kín khi D > W!)
    create_crisp_box("MainHallPlinth", (0.98, 0.36, 0.034), (0, 0.26, z0 + 0.017), mat=m["stone"], parent=core)
    zm = z0 + 0.034
    create_crisp_box("MainBrickHall", (0.90, 0.28, 0.14), (0, 0.26, zm + 0.07), mat=bare_brick, parent=core)
    for dx in (-0.30, 0.0, 0.30):
        create_crisp_box(f"HallDoor_{dx:.2f}", (0.12, 0.016, 0.105), (dx, 0.118, zm + 0.055), mat=m["wood_dark"], parent=core)
    S.temple_roof("MainHallRoof", 1.00, 0.38, zm + 0.135, zm + 0.275, 0.40, (old_tile, ridge_moss, m["wood_dark"]), core, loc=(0, 0.26), nu=8, nv=3, sag=0.45, upturn=0.035, horn=0.028)

    for sx in (-1, 1):
        create_crisp_box(f"WingBrick_{sx}", (0.16, 0.56, 0.11), (sx * 0.50, 0.06, z0 + 0.055), mat=bare_brick, parent=core)
        S.gable_roof(f"WingRoof_{sx}", 0.18, 0.58, z0 + 0.105, z0 + 0.188, old_tile, bare_brick, core, loc=(sx * 0.50, 0.06), axis="y", over=0.022)
    S.world_uv(bare_brick, old_tile, k=3.5)
    return S.finish("bac_ninh_l1", keep={"tex_brick_ruin": 256, "tex_vt_ngoi": 256})


# ===========================================================================
# 24. THANH HÓA L2 — Chính điện Lam Kinh (Gỗ nâu, hàng cột hở, nhà ba nếp chữ Công)
# ===========================================================================
def build_thanh_hoa_l2():
    m, core, env = S.begin("thanh_hoa_l2")
    lam_wood = S.tex9("lk_wood", "tex_lam_kinh_wood", 0.72)
    red_tile = S.tex9("lk_tile", "tex_vt_ngoi", 0.74)
    ridge_grey = S.mat9("lk_ridge", (0.48, 0.46, 0.42), 0.84)
    dragon_stone = S.mat9("lk_stone", (0.64, 0.62, 0.58), 0.82)

    create_crisp_box("ParkGround", (1.60, 1.32, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    # Sân Rồng bậc thềm đá cao thoáng rộng (2 cấp)
    create_crisp_box("Court1", (1.32, 0.96, 0.026), (0, 0.04, 0.053), mat=dragon_stone, parent=core)
    create_crisp_box("DragonTerrace", (1.06, 0.68, 0.042), (0, 0.14, 0.087), mat=dragon_stone, parent=core)
    create_stepped_stairs("DragonSteps", 0.36, 0.14, 0.044, steps=3, location=(0, -0.24, 0.066), mat_step=dragon_stone, with_walls=True, parent=core)

    # Cây đa / cây cổ thụ xanh lớn góc sân (giống ref_01) & Nhà bia Vĩnh Lăng nhỏ góc trái trước
    S.bushy_tree("LK_AncientTree", 0.30, 0.145, (-0.58, -0.26, 0.066), m, env, seed=821, leaf=m["leaf_moss"])
    S.bushy_tree("LK_SideTree", 0.24, 0.11, (0.60, -0.22, 0.066), m, env, seed=822)

    z0 = 0.108
    # CHÍNH ĐIỆN BA NẾP (Tiền đường - Trung đường nối dọc - Hậu cung) bằng GỖ NÂU + HÀNG CỘT HỞ
    hall_specs = [
        ("TienDuong", 0.86, 0.20, -0.02, 0.135, 0.105, 0.34),
        ("TrungDuong", 0.56, 0.18, 0.18, 0.140, 0.100, 0.20),
        ("HauCung", 0.80, 0.20, 0.37, 0.145, 0.110, 0.32),
    ]
    for hname, hw, hd, hy, hh, r_h, ridge_l in hall_specs:
        # Lõi gỗ thụt sâu bên trong để hàng cột gỗ tròn lộ ra hoàn toàn phía trước & 2 bên
        create_crisp_box(f"{hname}_Core", (hw * 0.78, hd * 0.62, hh * 0.92), (0, hy, z0 + hh * 0.46), mat=lam_wood, parent=core)
        n_cols = 6 if hw > 0.70 else 4
        for i in range(n_cols):
            cx = -hw * 0.44 + i * (hw * 0.88 / max(1, n_cols - 1))
            create_cylinder(f"{hname}_ColF_{i}", 0.014, 0.015, hh, 8, (cx, hy - hd * 0.42, z0 + hh / 2), mat=lam_wood, parent=core)
            create_cylinder(f"{hname}_ColB_{i}", 0.014, 0.015, hh, 8, (cx, hy + hd * 0.42, z0 + hh / 2), mat=lam_wood, parent=core)
        S.temple_roof(
            f"{hname}_Roof", hw + 0.08, hd + 0.07, z0 + hh - 0.01, z0 + hh + r_h, ridge_l,
            (red_tile, ridge_grey, lam_wood), core, loc=(0, hy), nu=6, nv=3, sag=0.45, upturn=0.028, horn=0.022,
        )

    # Nhà bia rùa đá nhỏ góc sân trước (-0.36, -0.34)
    bx, by = -0.34, -0.32
    create_crisp_box("SteleBase", (0.14, 0.14, 0.018), (bx, by, 0.075), mat=dragon_stone, parent=core)
    create_crisp_box("SteleSlab", (0.048, 0.018, 0.072), (bx, by, 0.118), mat=S.tex9("lk_bia", "tex_bia_khac", 0.85), parent=core)
    S.temple_roof("StelePavRoof", 0.18, 0.18, 0.155, 0.215, 0.02, (red_tile, ridge_grey, lam_wood), core, loc=(bx, by), v_gable=0.75, nu=4, nv=2, sag=0.45, upturn=0.022, horn=0.018)
    return S.finish("thanh_hoa_l2", keep={"tex_lam_kinh_wood": 256, "tex_bia_khac": 192})


# ===========================================================================
# 25. HÀ TĨNH L1 — Khu lưu niệm Nguyễn Du (Nhà thờ thấp, cây cổ thụ)
# ===========================================================================
def build_ha_tinh_l1():
    m, core, env = S.begin("ha_tinh_l1")
    lam_wood = S.tex9("nd_wood", "tex_lam_kinh_wood", 0.78)
    grey_tile = S.tex9("nd_tile", "tex_vt_ngoi", 0.84)
    lime_pillar = S.mat9("nd_lime", (0.76, 0.74, 0.69), 0.88)
    ancient_bark = S.mat9("nd_bark", (0.28, 0.22, 0.16), 0.90)

    create_crisp_box("MeadowGround", (1.58, 1.26, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("BrickPath", (0.28, 0.68, 0.012), (0, -0.24, 0.046), mat=m["lat_da"], parent=env)
    create_crisp_box("FrontCourt", (0.78, 0.44, 0.014), (0, -0.04, 0.047), mat=m["stone"], parent=core)

    z0 = 0.054
    # NHÀ THỜ CỤ NGUYỄN DU THẤP GIẢN DỊ 3 GIAN (theo đúng tranh/ảnh ref_01)
    create_crisp_box("ShrinePlinth", (0.64, 0.36, 0.026), (0, 0.16, z0 + 0.013), mat=m["stone"], parent=core)
    zs = z0 + 0.026
    create_crisp_box("ShrineWalls", (0.56, 0.24, 0.105), (0, 0.19, zs + 0.052), mat=lam_wood, parent=core)
    # 4 cột đá vuông ngoài hiên nhà thờ cụ
    for sx in (-0.27, -0.09, 0.09, 0.27):
        create_crisp_box(f"PorchPost_{sx:.2f}", (0.028, 0.028, 0.108), (sx, 0.045, zs + 0.054), mat=lime_pillar, parent=core)
    # Mái ngói âm dương nâu xám thấp dốc nhẹ không cầu kỳ
    S.temple_roof("ShrineRoof", 0.68, 0.38, zs + 0.10, zs + 0.205, 0.28, (grey_tile, lime_pillar, lam_wood), core, loc=(0, 0.16), nu=6, nv=3, sag=0.18, upturn=0.010, horn=0.008)

    # Hương án đá nhỏ giữa sân + Mộ/Bia lưu niệm nhỏ bên phải
    create_crisp_box("YardAltar", (0.09, 0.06, 0.052), (0, -0.14, z0 + 0.026), mat=lime_pillar, parent=core)
    create_crisp_box("TombMound", (0.18, 0.14, 0.042), (0.38, -0.22, z0 + 0.021), mat=m["stone"], parent=core)
    create_crisp_box("TombStele", (0.052, 0.016, 0.072), (0.38, -0.15, z0 + 0.050), mat=lime_pillar, parent=core)

    # NHIỀU CÂY CỔ THỤ LỚN TÁN RỘNG ôm trọn khu lưu niệm
    for idx, (tx, ty, th, tr) in enumerate((
        (-0.50, 0.24, 0.36, 0.17), (0.50, 0.24, 0.34, 0.16),
        (-0.52, -0.18, 0.32, 0.15), (0.54, -0.24, 0.28, 0.13),
        (-0.26, 0.44, 0.35, 0.16), (0.28, 0.42, 0.33, 0.15),
    )):
        S.bushy_tree(f"ND_CoThu_{idx}", th, tr, (tx, ty, 0.040), m, env, seed=830 + idx, leaf=m["leaf_moss"] if idx % 2 else m["leaf"])
        create_cylinder(f"ND_CoThuTrunk_{idx}", 0.022, 0.032, th * 0.42, 6, (tx, ty, 0.040 + th * 0.21), mat=ancient_bark, parent=env)
    return S.finish("ha_tinh_l1", keep={"tex_lam_kinh_wood": 192})


# ===========================================================================
# 26. HÀ TĨNH L2 — Chùa Hương Tích Hà Tĩnh (Cổng đá trên sườn núi)
# ===========================================================================
def build_ha_tinh_l2():
    m, core, env = S.begin("ha_tinh_l2")
    mountain_rock = S.mat9("ht2_rock", (0.32, 0.34, 0.28), 0.92)
    gate_stone = S.mat9("ht2_stone", (0.54, 0.52, 0.48), 0.88)
    moss_stone = S.mat9("ht2_moss", (0.40, 0.44, 0.36), 0.90)
    dark_roof = S.mat9("ht2_roof", (0.30, 0.24, 0.21), 0.84)

    create_crisp_box("BaseGround", (1.58, 1.28, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    # Sườn núi Hồng Lĩnh dốc lên phía sau (+Y)
    create_sculpted_rock_mound("HongLinhSlope", 0.76, 0.54, 0.34, subdivisions=18, noise_amp=0.10, seed=841, location=(0, 0.14, 0.032), mat=mountain_rock, parent=env, flat_top_ratio=0.58)
    create_crisp_box("MountainShelf", (0.86, 0.46, 0.030), (0, 0.28, 0.355), mat=gate_stone, parent=core)
    create_crisp_box("GateLanding", (0.64, 0.22, 0.026), (0, 0.01, 0.245), mat=gate_stone, parent=core)

    # Bậc thang đá dài leo dốc sườn núi (2 nhịp liên tiếp tới cổng đá trên sườn)
    create_stepped_stairs("LowerStairs", 0.38, 0.36, 0.21, steps=8, location=(0, -0.32, 0.040), mat_step=moss_stone, with_walls=True, parent=core)
    create_stepped_stairs("UpperStairs", 0.36, 0.22, 0.11, steps=5, location=(0, 0.08, 0.258), mat_step=moss_stone, with_walls=True, parent=core)

    # CỔNG ĐÁ TRÊN SƯỜN NÚI (Tam quan đá xám + cặp đèn đá hai bên thềm đúng ref_01)
    zg = 0.258
    _wall_with_arch_hole("StoneGateMain", 0.30, 0.10, 0.25, 0.16, 0.19, (0, -0.02, zg), gate_stone, moss_stone, core, arch_segs=8)
    create_crisp_box("StoneGateLintel", (0.34, 0.12, 0.024), (0, -0.02, zg + 0.260), mat=moss_stone, parent=core)
    create_crisp_box("StoneGateCrest", (0.20, 0.09, 0.042), (0, -0.02, zg + 0.292), mat=gate_stone, parent=core)
    for sx in (-1, 1):
        create_crisp_box(f"SideRockWall_{sx}", (0.14, 0.08, 0.16), (sx * 0.21, -0.02, zg + 0.08), mat=gate_stone, parent=core)
        # Đèn đá đứng ở hai đầu lan can bậc thang (giống đèn đá góc trái ref_01)
        lx, ly = sx * 0.23, -0.10
        create_cylinder(f"LanternShaft_{sx}", 0.016, 0.020, 0.095, 6, (lx, ly, zg + 0.048), mat=gate_stone, parent=core)
        create_crisp_box(f"LanternBox_{sx}", (0.044, 0.044, 0.042), (lx, ly, zg + 0.110), mat=moss_stone, parent=core)
        create_crisp_box(f"LanternCap_{sx}", (0.068, 0.068, 0.022), (lx, ly, zg + 0.138), mat=gate_stone, parent=core)

    # Điện chùa nhỏ trên đỉnh nền núi (+0.34)
    zh = 0.370
    create_crisp_box("UpperHall", (0.62, 0.24, 0.125), (0, 0.30, zh + 0.062), mat=gate_stone, parent=core)
    for px in (-0.24, -0.08, 0.08, 0.24):
        create_crisp_box(f"UpperCol_{px:.2f}", (0.022, 0.022, 0.12), (px, 0.175, zh + 0.060), mat=m["wood_dark"], parent=core)
    S.temple_roof("UpperHallRoof", 0.72, 0.32, zh + 0.122, zh + 0.215, 0.26, (dark_roof, moss_stone, m["wood_dark"]), core, loc=(0, 0.30), nu=6, nv=3, sag=0.25, upturn=0.016, horn=0.014)

    for k, (tx, ty, tz) in enumerate(((-0.54, -0.16, 0.12), (0.54, -0.14, 0.12), (-0.50, 0.32, 0.26), (0.50, 0.32, 0.26))):
        S.bushy_tree(f"HT2_Tree_{k}", 0.22, 0.105, (tx, ty, tz), m, env, seed=845 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])
    return S.finish("ha_tinh_l2")


# ===========================================================================
# 27. LAI CHÂU L1 — Đền vua Lê Thái Tổ & Bia Lê Lợi (Bia đá khắc thơ làm điểm chính)
# ===========================================================================
def build_lai_chau_l1():
    m, core, env = S.begin("lai_chau_l1")
    da_river = S.mat9("lc_river", (0.12, 0.38, 0.34), 0.14, metal=0.08)
    stele_granite = S.mat9("lc_stele_stone", (0.28, 0.27, 0.26), 0.68)
    gold_plaque = S.mat9("lc_gold", (0.86, 0.72, 0.26), 0.35, metal=0.60)
    temple_tile = S.mat9("lc_tile", (0.72, 0.28, 0.16), 0.72)
    terrace_stone = S.mat9("lc_terrace", (0.78, 0.76, 0.72), 0.84)

    # Sông Đà xanh ngọc phía trước + triền đồi Pú Huổi Chỏ phía sau (giống ref_01)
    create_crisp_box("DaRiverWater", (1.60, 0.44, 0.036), (0, -0.44, 0.018), mat=da_river, parent=env)
    create_crisp_box("HillFloor", (1.60, 0.92, 0.044), (0, 0.22, 0.022), mat=m["grass"], parent=env)
    create_sculpted_rock_mound("PuHuoiHill", 0.76, 0.44, 0.22, subdivisions=16, noise_amp=0.06, seed=851, location=(0, 0.20, 0.040), mat=m["leaf_moss"], parent=env, flat_top_ratio=0.58)

    # Bậc thang leo từ bờ sông lên sân bia (trước) và lên đền nhỏ (sau)
    create_stepped_stairs("RiverStairs", 0.30, 0.24, 0.17, steps=6, location=(0, -0.22, 0.036), mat_step=terrace_stone, with_walls=True, parent=core)

    # Sân trước nổi bật: BIA ĐÁ KHẮC THƠ VUA LÊ LỢI LÀM ĐIỂM CHÍNH + mái che nhỏ 4 cột đá
    z_front = 0.206
    create_crisp_box("FrontStelePlaza", (0.58, 0.42, 0.032), (0, -0.02, z_front + 0.016), mat=terrace_stone, parent=core)
    zb = z_front + 0.032
    # Bệ đá 3 cấp to vững nâng tấm Bia ma nhai khổng lồ
    create_crisp_box("BiaPlinth1", (0.28, 0.16, 0.028), (0, -0.02, zb + 0.014), mat=terrace_stone, parent=core)
    create_crisp_box("BiaPlinth2", (0.22, 0.12, 0.028), (0, -0.02, zb + 0.042), mat=stele_granite, parent=core)
    # Tấm bia đá dựng đứng mặt quay ra trước (-Y), in văn bia khắc vàng/đá rõ nét
    create_crisp_box("BiaLeLoiRock", (0.19, 0.056, 0.245), (0, -0.02, zb + 0.178), mat=stele_granite, parent=core)
    create_crisp_box("BiaPoemFace", (0.145, 0.010, 0.195), (0, -0.050, zb + 0.180), mat=S.tex9("lc_bia", "tex_bia_khac", 0.85), parent=core)
    S.letters("BiaTen", "BIA LÊ LỢI", 0.030, (0, -0.0815, zb + 0.031), gold_plaque, core, depth=0.002)
    create_crisp_box("BiaCrestCap", (0.21, 0.068, 0.024), (0, -0.02, zb + 0.308), mat=gold_plaque, parent=core)
    # Cặp cột nghi môn nhỏ & cờ Tổ quốc cạnh sân bia
    for sx in (-1, 1):
        create_crisp_box(f"StelePillar_{sx}", (0.040, 0.040, 0.24), (sx * 0.22, -0.14, zb + 0.12), mat=terrace_stone, parent=core)
    S.flag_pole("LC_Flag", (-0.25, 0.04, zb), 0.24, m, core, w=0.09)

    # ĐỀN VUA LÊ THÁI TỔ THU NHỎ lùi lên triền sau (+0.38) đúng ref_01
    zt = 0.252
    create_stepped_stairs("TempleSteps", 0.20, 0.14, 0.046, steps=3, location=(0, 0.22, zb), mat_step=terrace_stone, with_walls=False, parent=core)
    create_crisp_box("TempleBase", (0.48, 0.30, 0.024), (0, 0.38, zt + 0.012), mat=terrace_stone, parent=core)
    create_crisp_box("SmallTempleHall", (0.38, 0.20, 0.105), (0, 0.38, zt + 0.076), mat=m["sand_wall"], parent=core)
    S.temple_roof("SmallTempleRoof", 0.46, 0.26, zt + 0.126, zt + 0.205, 0.16, (temple_tile, terrace_stone, m["wood_dark"]), core, loc=(0, 0.38), nu=6, nv=3, sag=0.45, upturn=0.026, horn=0.022)

    for k, (tx, ty) in enumerate(((-0.56, 0.14), (0.56, 0.14), (-0.52, 0.44), (0.52, 0.44))):
        S.bushy_tree(f"LC_Tree_{k}", 0.20, 0.095, (tx, ty, 0.044), m, env, seed=855 + k)
    return S.finish("lai_chau_l1", keep={"tex_bia_khac": 256})


# ===========================================================================
# 28. ĐẮK LẮK L3 — Bảo tàng Thế giới Cà phê (5 mái cong lượn sóng đá bazan, đầu hồi trắng & kính)
# ===========================================================================
def _coffee_longhouse_vault(name, p_start, p_end, sway_x, base_w, apex_h, mat_roof, mat_white, mat_glass, mat_trim, parent, z_floor=0.062):
    """Dựng 1 khối nhà dài mái cong lượn sóng rõ rệt Bảo tàng Thế giới Cà phê: nóc võng giữa vút hai đầu, sườn cong lõm chạm cỏ."""
    bm = bmesh.new()
    rings = []
    n_segs = 16
    spine_pts = []
    for i in range(n_segs + 1):
        t = i / n_segs
        px = p_start[0] * (1 - t) + p_end[0] * t + sway_x * math.sin(t * math.pi * 1.35)
        py = p_start[1] * (1 - t) + p_end[1] * t
        spine_pts.append((px, py))

    for i, (px, py) in enumerate(spine_pts):
        t = i / n_segs
        if i == 0:
            dx, dy = spine_pts[1][0] - px, spine_pts[1][1] - py
        elif i == n_segs:
            dx, dy = px - spine_pts[n_segs - 1][0], py - spine_pts[n_segs - 1][1]
        else:
            dx, dy = spine_pts[i + 1][0] - spine_pts[i - 1][0], spine_pts[i + 1][1] - spine_pts[i - 1][1]
        ln = max(1e-5, math.hypot(dx, dy))
        nx, ny = -dy / ln, dx / ln
        # Đường nóc cong lượn sóng yên ngựa rõ rệt: nhổng cao ở 2 đầu hồi (1.30x) và võng xuống mềm mại ở giữa (0.68x)!
        dip = math.sin(t * math.pi) ** 1.15
        h_i = apex_h * (1.30 - 0.62 * dip + 0.08 * math.sin(t * math.pi * 2.0))
        w_i = base_w * (0.60 - 0.14 * dip)
        # Sườn mái hơi lõm nhẹ (chân xòe rộng ôm đất, đỉnh nhọn vút lên) giống dak_lak_l3/ref_01.jpg
        profile = [
            Vector((px - nx * w_i, py - ny * w_i, z_floor)),
            Vector((px - nx * (w_i * 0.56), py - ny * (w_i * 0.56), z_floor + h_i * 0.34)),
            Vector((px - nx * (w_i * 0.24), py - ny * (w_i * 0.24), z_floor + h_i * 0.70)),
            Vector((px, py, z_floor + h_i)),
            Vector((px + nx * (w_i * 0.24), py + ny * (w_i * 0.24), z_floor + h_i * 0.70)),
            Vector((px + nx * (w_i * 0.56), py + ny * (w_i * 0.56), z_floor + h_i * 0.34)),
            Vector((px + nx * w_i, py + ny * w_i, z_floor)),
        ]
        rings.append([bm.verts.new(p) for p in profile])

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for i, (r0, r1) in enumerate(zip(rings, rings[1:])):
        for j in range(6):
            f = bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
            for lp, uv_c in zip(f.loops, ((i * 0.25, j * 0.33), ((i + 1) * 0.25, j * 0.33), ((i + 1) * 0.25, (j + 1) * 0.33), (i * 0.25, (j + 1) * 0.33))):
                lp[uv_layer].uv = uv_c
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me); bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat_roof)
    link_to_parent(obj, parent)

    # Hai đầu hồi trắng tam giác cong nhẹ + kính vòm lớn ở chân + ô tròn oculus
    for idx_end, seg_i in ((0, 0), (1, n_segs)):
        px, py = spine_pts[seg_i]
        dx, dy = (spine_pts[1][0] - px, spine_pts[1][1] - py) if seg_i == 0 else (px - spine_pts[n_segs - 1][0], py - spine_pts[n_segs - 1][1])
        ln = max(1e-5, math.hypot(dx, dy))
        tx, ty = (-dx / ln, -dy / ln) if seg_i == 0 else (dx / ln, dy / ln)
        nx, ny = -dy / ln, dx / ln
        w_e = base_w * 0.59
        h_e = apex_h * 1.28
        gable_tri = [
            Vector((px - nx * w_e + tx * 0.004, py - ny * w_e + ty * 0.004, z_floor)),
            Vector((px + nx * w_e + tx * 0.004, py + ny * w_e + ty * 0.004, z_floor)),
            Vector((px + tx * 0.004, py + ty * 0.004, z_floor + h_e)),
        ]
        S.quads(f"{name}_Gable_{idx_end}", [(gable_tri if seg_i == 0 else list(reversed(gable_tri)), None)], mat_white, parent)
        gw = w_e * 0.68
        gh = h_e * 0.38
        glass_q = [
            Vector((px - nx * gw + tx * 0.010, py - ny * gw + ty * 0.010, z_floor + 0.004)),
            Vector((px + nx * gw + tx * 0.010, py + ny * gw + ty * 0.010, z_floor + 0.004)),
            Vector((px + nx * (gw * 0.42) + tx * 0.010, py + ny * (gw * 0.42) + ty * 0.010, z_floor + gh)),
            Vector((px - nx * (gw * 0.42) + tx * 0.010, py - ny * (gw * 0.42) + ty * 0.010, z_floor + gh)),
        ]
        S.quads(f"{name}_Glass_{idx_end}", [(glass_q if seg_i == 0 else list(reversed(glass_q)), None)], mat_glass, parent)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=w_e * 0.14, location=(px + tx * 0.012, py + ty * 0.012, z_floor + h_e * 0.62))
        oc = bpy.context.active_object
        oc.name = f"{name}_Oculus_{idx_end}"
        oc.data.materials.append(mat_glass)
        link_to_parent(oc, parent)
        S.bars(f"{name}_Trim_{idx_end}", [(gable_tri[0], gable_tri[2]), (gable_tri[1], gable_tri[2])], 0.009, mat_trim, parent)


def build_dak_lak_l3():
    m, core, env = S.begin("dak_lak_l3")
    basalt_roof = S.tex9("cf_roof", "tex_coffee_roof", 0.78)
    white_gable = S.mat9("cf_white", (0.94, 0.93, 0.89), 0.70)
    curtain_glass = S.mat9("cf_glass", (0.08, 0.12, 0.16), 0.12, metal=0.45)
    plaza_stone = S.mat9("cf_plaza", (0.64, 0.62, 0.58), 0.84)
    lawn_fresh = S.mat9("cf_lawn", (0.24, 0.44, 0.18), 0.88)

    create_crisp_box("GardenBase", (1.60, 1.30, 0.042), (0, 0, 0.021), mat=lawn_fresh, parent=env)
    create_crisp_box("MainPlaza", (1.36, 0.92, 0.022), (0, -0.04, 0.053), mat=plaza_stone, parent=core)
    create_crisp_box("ForecourtLawn", (0.72, 0.34, 0.008), (-0.28, -0.34, 0.064), mat=lawn_fresh, parent=env)

    # 5 khối mái dài cong lượn sóng so le chéo theo đúng ảnh flycam dak_lak_l3/ref_01.jpg
    vaults = [
        ("Vault_1", (-0.42, -0.22), (-0.47, 0.34), -0.042, 0.20, 0.24),
        ("Vault_2", (-0.20, -0.24), (-0.25, 0.36), -0.048, 0.21, 0.26),
        ("Vault_3", (0.02, -0.22), (-0.03, 0.38), -0.045, 0.22, 0.28),
        ("Vault_4", (0.24, -0.14), (0.19, 0.42), -0.042, 0.21, 0.26),
        ("Vault_5", (0.45, -0.04), (0.41, 0.44), -0.036, 0.19, 0.22),
    ]
    for vname, ps, pe, sw, vw, vh in vaults:
        _coffee_longhouse_vault(vname, ps, pe, sw, vw, vh, basalt_roof, white_gable, curtain_glass, white_gable, core, z_floor=0.064)

    for k, (ux, uy) in enumerate(((-0.18, -0.36), (-0.04, -0.36), (0.10, -0.36), (0.24, -0.34))):
        create_cylinder(f"UmbrellaPole_{k}", 0.005, 0.005, 0.065, 6, (ux, uy, 0.096), mat=m["wood_dark"], parent=env)
        S.loft(f"UmbrellaTop_{k}", [(0.0, S.ngon(6, 0.038, 0, 0)), (0.022, S.ngon(6, 0.004, 0, 0))], white_gable, env, location=(ux, uy, 0.125))
    for k, (tx, ty) in enumerate(((-0.62, -0.18), (-0.62, 0.28), (0.64, -0.12), (0.64, 0.32))):
        S.bushy_tree(f"CF_Tree_{k}", 0.20, 0.095, (tx, ty, 0.042), m, env, seed=860 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])
    S.world_uv(basalt_roof, k=4.5)
    return S.finish("dak_lak_l3", keep={"tex_coffee_roof": 256})


# ===========================================================================
# 29. VĨNH LONG L1 — Lò gạch Mang Thít (Lò thân bầu to xếp sát nhau bên rạch nước)
# ===========================================================================
def _mang_thit_kiln(name, cx, cy, z0, r_base, height, door_yaw, mat_kiln, mat_dark, parent):
    """Dựng 1 lò gạch Mang Thít thân bầu phình rồi thu nhẹ dạng tổ ong (không phải nón nhọn)."""
    # Mặt cắt bầu cong thực tế từ ảnh vinh_long_l1/ref_01.jpg
    sections = [
        (0.0, S.ngon(14, r_base)),
        (height * 0.22, S.ngon(14, r_base * 0.98)),
        (height * 0.48, S.ngon(14, r_base * 0.88)),
        (height * 0.72, S.ngon(14, r_base * 0.70)),
        (height * 0.89, S.ngon(14, r_base * 0.48)),
        (height * 0.98, S.ngon(14, r_base * 0.34)),
    ]
    S.loft(name, sections, mat_kiln, parent, location=(cx, cy, z0), smooth=True)
    # Vòng miệng lò tối trên đỉnh
    S.loft(f"{name}_Rim", [(0.0, S.ngon(14, r_base * 0.31)), (0.015, S.ngon(14, r_base * 0.30))], mat_dark, parent, location=(cx, cy, z0 + height * 0.98))
    # Cửa vòm châm lửa nhô ra ở chân lò
    dx = math.cos(door_yaw) * (r_base * 0.92)
    dy = math.sin(door_yaw) * (r_base * 0.92)
    _wall_with_arch_hole(f"{name}_Doorway", 0.085, 0.045, 0.092, 0.048, 0.068, (cx + dx, cy + dy, z0), mat_kiln, mat_kiln, parent, yaw=door_yaw + math.pi * 0.5, arch_segs=6)


def build_vinh_long_l1():
    m, core, env = S.begin("vinh_long_l1")
    kiln_brick = S.tex9("mt_kiln", "tex_kiln_brick", 0.88)
    brick_mud = S.mat9("mt_mud", (0.52, 0.34, 0.24), 0.90)
    shed_roof = S.mat9("mt_shed", (0.42, 0.28, 0.20), 0.82)
    canal_water = S.mat9("mt_canal", (0.28, 0.36, 0.32), 0.16, metal=0.06)
    soot_dark = S.mat9("mt_soot", (0.14, 0.11, 0.09), 0.94)

    create_crisp_box("DeltaFloor", (1.60, 1.30, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    # Rạch Thầy Cai chảy chéo qua mép phải trước
    create_crisp_box("CanalWater", (0.52, 1.24, 0.030), (0.48, 0, 0.034), mat=canal_water, parent=env)
    create_crisp_box("KilnYard", (0.98, 1.18, 0.028), (-0.26, 0, 0.054), mat=brick_mud, parent=core)

    z0 = 0.068
    # Dãy LÒ GẠCH THÂN BẦU TO XẾP SÁT NHAU dọc bờ rạch (7 lò xếp 2 hàng dày đặc)
    kilns = [
        ("Kiln_1", -0.36, -0.34, 0.145, 0.34, -math.pi * 0.35),
        ("Kiln_2", -0.14, -0.24, 0.150, 0.36, -math.pi * 0.15),
        ("Kiln_3", 0.06, -0.12, 0.142, 0.33, -math.pi * 0.10),
        ("Kiln_4", -0.38, -0.04, 0.148, 0.35, -math.pi * 0.40),
        ("Kiln_5", -0.16, 0.10, 0.155, 0.37, 0.0),
        ("Kiln_6", 0.05, 0.24, 0.140, 0.32, 0.10),
        ("Kiln_7", -0.34, 0.32, 0.146, 0.34, -math.pi * 0.30),
    ]
    for kname, kx, ky, kr, kh, kyaw in kilns:
        _mang_thit_kiln(kname, kx, ky, z0, kr, kh, kyaw, kiln_brick, soot_dark, core)

    # Nhà kho / lán phơi gạch mái dài nối giữa các lò ra mép rạch & ghe chở gạch nhỏ dưới sông
    create_crisp_box("BrickShed1", (0.28, 0.46, 0.085), (-0.02, -0.38, z0 + 0.042), mat=m["wood_dark"], parent=core)
    S.temple_roof("BrickShedRoof1", 0.34, 0.52, z0 + 0.084, z0 + 0.135, 0.14, (shed_roof, shed_roof, m["wood_dark"]), core, loc=(-0.02, -0.38), nu=4, nv=2, sag=0.05, upturn=0.0, horn=0.0)
    create_crisp_box("CanalBarge", (0.14, 0.38, 0.048), (0.44, -0.16, 0.062), mat=m["wood_dark"], parent=core)
    create_crisp_box("BargeBricks", (0.10, 0.22, 0.036), (0.44, -0.16, 0.095), mat=kiln_brick, parent=core)

    for k, (tx, ty) in enumerate(((-0.62, -0.40), (-0.64, 0.22), (0.64, 0.36))):
        S.create_palm(f"MT_Palm_{k}", 0.24, (tx, ty, 0.040), m["wood_dark"], m["leaf"], env, seed=871 + k, fronds=7)
    return S.finish("vinh_long_l1", keep={"tex_kiln_brick": 256})


ARCH_M1_D4_SCENES = {
    "ca_mau_l1": build_ca_mau_l1,
    "bac_ninh_l1": build_bac_ninh_l1,
    "thanh_hoa_l2": build_thanh_hoa_l2,
    "ha_tinh_l1": build_ha_tinh_l1,
    "ha_tinh_l2": build_ha_tinh_l2,
    "lai_chau_l1": build_lai_chau_l1,
    "dak_lak_l3": build_dak_lak_l3,
    "vinh_long_l1": build_vinh_long_l1,
}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for lid in (args or ARCH_M1_D4_SCENES):
        ARCH_M1_D4_SCENES[lid]()
