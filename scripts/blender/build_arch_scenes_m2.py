"""
Mức 2 (RV-045): 19 công trình chỉnh sửa phần lớn theo ảnh thật (#30-#48):
  30. lao_cai_l1    — Nhà thờ đá Sa Pa (đỉnh tháp mái hồi thấp, đá vàng nhạt)
  31. tay_ninh_l2   — Tòa thánh Tây Ninh (thân nhà dài nhiều lớp mái, tháp thanh hơn)
  32. da_nang_l2    — Tượng Phật Bà Sơn Trà (tay phải bắt ấn, tay trái cầm bình)
  33. hue_l2        — Tháp Phước Duyên (mái mỏng sẫm, gạch hồng xám)
  34. tp_hcm_l3     — Landmark 81 (thân dưới to hơn, khối thương mại liền)
  35. khanh_hoa_l3  — Tháp Bà Ponagar (bộ tháp Chăm gạch thật, tháp chính cao mái bậc)
  36. khanh_hoa_l1  — Tháp Po Klong Garai (gạch Chăm thật, tháp Lửa mái yên ngựa)
  37. lam_dong_l1   — Tháp Pô Sah Inư (gạch Chăm thật, thân thấp to)
  38. tay_ninh_l1   — Tháp cổ Bình Thạnh (gạch Chăm thật, thân vuông 1 tầng cửa đá)
  39. tuyen_quang_l1— Thành nhà Mạc Tuyên Quang (gạch đá nâu xám, rêu, không mảnh rời)
  40. quang_tri_l1  — Thành cổ Quảng Trị (lầu cổng khối xám nhỏ, bỏ mái ngói cong)
  41. nghe_an_l1    — Cổng thành cổ Vinh (thu nhỏ lầu, ngói đen, tường đá ong nâu)
  42. gia_lai_l3    — Nhà rông Tây Nguyên (mái cong phồng phủ xuống gần sàn)
  43. phu_tho_l1    — Tháp Bình Sơn (gờ mái thẳng, gạch vàng cam, bỏ chóp nhọn, bệ nhiều bậc)
  44. quang_ngai_l2 — Cổng Tò Vò & hải đăng Lý Sơn (hải đăng sơn trắng, cao hơn, bỏ sọc đỏ)
  45. ninh_binh_l2  — Tháp chùa Bái Đính (thân gạch nâu đỏ, mái sẫm, bỏ vàng kim loại)
  46. dak_lak_l2    — Tháp Nghinh Phong (hai cụm trụ cùng màu đá, khe hở có phù điêu)
  47. phu_tho_l3    — Đền Hùng (tách Cổng Đền & Đền Thượng/Lăng Vua Hùng rõ khối)
  48. hue_l1        — Cầu Trường Tiền (hạ vòm còn 1/2, sơn bạc sáng)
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

from kitbash_vn_arch import create_crisp_box, create_stepped_stairs, create_uv_box
from kitbash_vn_hd_extra import create_pine_tree_hd, create_vn_stupa_tier_roof, create_bronze_incense_burner
from kitbash_vn_highdetail import create_sculpted_rock_mound, create_sculpted_wave_sea, create_turned_balustrade
from lib_diorama import create_cylinder, link_to_parent

import build_statue_scenes as S
from build_arch_scenes_m1 import _wall_with_arch_hole
from build_arch_scenes_m1_d2 import build_cham_kalan
from build_arch_scenes_m1_d3 import _build_curved_boat, _arch_surround


# ===========================================================================
# 30. LÀO CAI L1 — Nhà thờ đá Sa Pa (Mái hồi thấp, đá vàng nhạt)
# ===========================================================================
def build_lao_cai_l1():
    m, core, env = S.begin("lao_cai_l1")
    sapa_yellow = S.tex9("sp_yellow", "tex_sp_da", 0.86)
    sapa_quoin = S.mat9("sp_quoin", (0.68, 0.63, 0.52), 0.88)
    sapa_tile = S.mat9("sp_tile", (0.58, 0.28, 0.20), 0.78)
    dark_void = S.mat9("sp_dark", (0.08, 0.08, 0.10), 0.90)

    create_crisp_box("Square", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["stone"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"SideLawn_{sx}", (0.34, 0.88, 0.024), (sx * 0.55, 0.04, 0.052), mat=m["grass"], parent=env)
        S.lamp(f"SP_Lamp_{sx}", (sx * 0.30, -0.46, 0.040), 0.16, m, env)
    for idx, (tx, ty) in enumerate(((-0.58, 0.38), (0.58, 0.38), (-0.58, -0.02), (0.58, -0.02))):
        create_pine_tree_hd(f"SP_Pine_{idx}", height=0.25, crown_r=0.09, location=(tx, ty, 0.064), mat_trunk=m["wood_dark"], mat_leaf=m["leaf"], parent=env, seed=901 + idx)

    create_crisp_box("Plinth", (0.68, 0.96, 0.056), (0, 0.05, 0.068), mat=sapa_quoin, parent=core)
    create_stepped_stairs("Steps", 0.28, 0.14, 0.056, steps=4, location=(0, -0.48, 0.040), mat_step=m["stone"], with_walls=True, parent=core)
    z0 = 0.096

    # Gian chính & cánh thánh giá đá màu vàng nhạt + mái ngói hồi thấp
    create_crisp_box("NaveBody", (0.46, 0.62, 0.28), (0, 0.15, z0 + 0.14), mat=sapa_yellow, parent=core)
    S.gable_roof("NaveRoof", 0.46, 0.62, z0 + 0.28, z0 + 0.44, sapa_tile, sapa_yellow, core, loc=(0, 0.15))
    create_crisp_box("Transept", (0.64, 0.22, 0.25), (0, 0.22, z0 + 0.125), mat=sapa_yellow, parent=core)
    S.gable_roof("TranseptRoof", 0.22, 0.64, z0 + 0.25, z0 + 0.37, sapa_tile, sapa_yellow, core, loc=(0, 0.22), axis="x")
    for sx in (-1, 1):
        for wy in (0.02, 0.18, 0.36):
            create_crisp_box(f"SideWin_{sx}_{wy:.2f}", (0.02, 0.055, 0.11), (sx * 0.232, wy, z0 + 0.14), mat=dark_void, parent=core)

    # Tháp chuông đá vàng nhạt phía trước (mặt tam giác nhọn + sảnh vòm đón + MÁI HỒI THẤP thay chóp nhọn!)
    tx, ty = 0.0, -0.24
    # tháp cao gấp đôi thân nhà, mặt trước là một tấm đá nhọn đầu có khe dọc hẹp dài
    tw, td, zt = 0.20, 0.19, z0 + 0.74
    create_crisp_box("TowerLower", (tw, td, 0.74), (tx, ty, z0 + 0.37), mat=sapa_yellow, parent=core)
    S.gable_roof("TowerRoof", tw, td, zt, zt + 0.150, sapa_tile, sapa_yellow, core, loc=(tx, ty), over=0.010, thick=0.010)
    yf = ty - td / 2
    for sx in (-1, 1):                        # hai trụ đỡ dọc hai mép mặt tháp
        create_crisp_box(f"TowerButtress_{sx}", (0.030, 0.026, 0.60), (tx + sx * 0.095, yf - 0.006, z0 + 0.30), mat=sapa_quoin, parent=core)
    create_crisp_box("PorchBody", (0.26, 0.11, 0.17), (tx, yf - 0.035, z0 + 0.085), mat=sapa_yellow, parent=core)
    S.gable_roof("PorchRoof", 0.26, 0.11, z0 + 0.17, z0 + 0.27, sapa_tile, sapa_yellow, core, loc=(tx, yf - 0.035), over=0.012, thick=0.010)
    S.quads("PorchDoor", [([(tx - 0.045, yf - 0.092, z0), (tx + 0.045, yf - 0.092, z0), (tx + 0.045, yf - 0.092, z0 + 0.115), (tx, yf - 0.092, z0 + 0.170), (tx - 0.045, yf - 0.092, z0 + 0.115)], None)], dark_void, core)
    S.quads("SlitArch", [([(tx - 0.026, yf - 0.003, z0 + 0.36), (tx + 0.026, yf - 0.003, z0 + 0.36), (tx + 0.026, yf - 0.003, z0 + 0.70), (tx, yf - 0.003, z0 + 0.75), (tx - 0.026, yf - 0.003, z0 + 0.70)], None)], dark_void, core)
    for k in range(6):
        create_crisp_box(f"SlitLouver_{k}", (0.054, 0.010, 0.010), (tx, yf - 0.005, z0 + 0.40 + k * 0.055), mat=sapa_quoin, parent=core)
    create_crisp_box("TopCrossV", (0.012, 0.012, 0.078), (tx, ty - 0.07, zt + 0.195), mat=sapa_quoin, parent=core)
    create_crisp_box("TopCrossH", (0.044, 0.012, 0.012), (tx, ty - 0.07, zt + 0.205), mat=sapa_quoin, parent=core)
    S.world_uv(sapa_yellow, k=2.6)
    return S.finish("lao_cai_l1")


# ===========================================================================
# 31. TÂY NINH L2 — Tòa thánh Tây Ninh (Thân nhà dài nhiều lớp mái, tháp thanh hơn)
# ===========================================================================
def build_tay_ninh_l2():
    m, core, env = S.begin("tay_ninh_l2")
    yellow_wall = S.mat9("tn_yellow", (0.90, 0.72, 0.34), 0.78)
    cream = S.mat9("tn_cream", (0.92, 0.90, 0.84), 0.76)
    red_roof = S.mat9("tn_red", (0.68, 0.20, 0.14), 0.74)
    teal = S.mat9("tn_teal", (0.14, 0.56, 0.54), 0.62)
    gold = S.mat9("tn_gold", (0.86, 0.68, 0.20), 0.45, metal=0.35)

    create_crisp_box("Plaza", (1.60, 1.32, 0.040), (0, 0, 0.020), mat=m["stone"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"Lawn_{sx}", (0.24, 1.00, 0.020), (sx * 0.66, 0.04, 0.050), mat=m["grass"], parent=env)
        S.bushy_tree(f"TN_Tree_{sx}", 0.20, 0.09, (sx * 0.66, 0.34, 0.060), m, env, seed=911 + sx)
        S.lamp(f"TN_Lamp_{sx}", (sx * 0.34, -0.52, 0.040), 0.15, m, env)

    create_crisp_box("Plinth", (0.88, 1.04, 0.054), (0, 0.04, 0.067), mat=m["stone"], parent=core)
    create_stepped_stairs("Steps", 0.34, 0.14, 0.054, steps=4, location=(0, -0.54, 0.040), mat_step=m["stone"], with_walls=True, parent=core)
    z0 = 0.094

    # THÂN NHÀ DÀI NHIỀU LỚP MÁI (Cửu Trùng Đài + Hiệp Thiên Đài + Bát Quái Đài kéo dài 0.88m)
    create_crisp_box("NaveLower", (0.48, 0.84, 0.19), (0, 0.06, z0 + 0.095), mat=yellow_wall, parent=core)
    create_crisp_box("NaveSideL", (0.11, 0.80, 0.13), (-0.28, 0.06, z0 + 0.065), mat=cream, parent=core)
    create_crisp_box("NaveSideR", (0.11, 0.80, 0.13), (0.28, 0.06, z0 + 0.065), mat=cream, parent=core)
    # Lớp mái dưới (dọc 2 bên hiên)
    for sx in (-1, 1):
        create_crisp_box(f"RoofTier1_{sx}", (0.15, 0.84, 0.026), (sx * 0.29, 0.06, z0 + 0.142), rotation=(0, sx * -0.25, 0), mat=red_roof, parent=core)
    # Tầng giữa thân nhà dài + lớp mái thứ 2 + tầng trên + lớp mái thứ 3 (nhiều lớp mái!)
    create_crisp_box("NaveMid", (0.42, 0.78, 0.11), (0, 0.08, z0 + 0.245), mat=cream, parent=core)
    S.gable_roof("RoofTier2", 0.48, 0.80, z0 + 0.255, z0 + 0.335, red_roof, yellow_wall, core, loc=(0, 0.08), over=0.03)
    create_crisp_box("NaveUpper", (0.30, 0.68, 0.09), (0, 0.10, z0 + 0.345), mat=yellow_wall, parent=core)
    S.gable_roof("RoofTier3", 0.32, 0.70, z0 + 0.375, z0 + 0.470, red_roof, yellow_wall, core, loc=(0, 0.10), over=0.03)

    # Đài Bát Quái vòm xanh ngọc phía cuối sau (+0.38) + Nghinh Phong đài
    create_cylinder("BatQuaiBase", 0.125, 0.115, 0.13, 8, (0, 0.38, z0 + 0.46), mat=cream, parent=core)
    S.loft("BatQuaiDome", [(0.0, S.ngon(12, 0.13)), (0.06, S.ngon(12, 0.105)), (0.115, S.ngon(12, 0.045)), (0.13, S.ngon(12, 0.006))], teal, core, location=(0, 0.38, z0 + 0.52), smooth=True)
    create_cylinder("BatQuaiFinial", 0.015, 0.004, 0.09, 8, (0, 0.38, z0 + 0.69), mat=gold, parent=core)

    # Mặt tiền Hiệp Thiên Đài: hiên cột vòm, ban công bán nguyệt & ô Thiên Nhãn
    create_crisp_box("FrontPortico", (0.34, 0.08, 0.18), (0, -0.36, z0 + 0.09), mat=yellow_wall, parent=core)
    for px in (-0.13, -0.045, 0.045, 0.13):
        create_cylinder(f"DragonCol_{px:.3f}", 0.012, 0.011, 0.19, 8, (px, -0.405, z0 + 0.095), mat=cream, parent=core)
    create_cylinder("BalconySlab", 0.15, 0.15, 0.020, 14, (0, -0.36, z0 + 0.20), mat=cream, parent=core)
    create_cylinder("BalconyRail", 0.152, 0.152, 0.032, 14, (0, -0.36, z0 + 0.226), mat=teal, parent=core)
    create_crisp_box("CenterAttic", (0.28, 0.055, 0.16), (0, -0.35, z0 + 0.31), mat=yellow_wall, parent=core)
    create_crisp_box("DivineEyeBox", (0.12, 0.016, 0.12), (0, -0.38, z0 + 0.32), mat=m["divine_eye"], parent=core)

    # HAI THÁP VUÔNG LẦU CHUÔNG - LẦU TRỐNG THANH HƠN (bề ngang hẹp, vươn cao thanh thoát!)
    for sx in (-1, 1):
        tx, ty = sx * 0.255, -0.30
        cur = z0
        for ti, (tw, th, w_teal) in enumerate(((0.156, 0.30, False), (0.140, 0.26, True), (0.122, 0.20, True), (0.100, 0.13, False))):
            create_crisp_box(f"TT_T{ti}_{sx}", (tw, tw, th), (tx, ty, cur + th * 0.5), mat=yellow_wall, parent=core)
            if w_teal:
                create_crisp_box(f"TT_Win_{sx}", (tw * 0.45, tw + 0.010, th * 0.65), (tx, ty, cur + th * 0.5), mat=teal, parent=core)
            cur += th
            create_vn_stupa_tier_roof(f"TT_E{ti}_{sx}", inner_r=tw * 0.50, outer_r=tw * 0.88, height=0.036, sides=4, upturn=0.018, location=(tx, ty, cur), rot_z=math.pi * 0.25, mat_roof=red_roof, mat_ridge=gold, parent=core)
        create_cylinder(f"TT_Spire_{sx}", 0.011, 0.003, 0.10, 8, (tx, ty, cur + 0.075), mat=gold, parent=core)
    return S.finish("tay_ninh_l2", keep={"divine_eye": 192})


# ===========================================================================
# 32. ĐÀ NẴNG L2 — Tượng Phật Bà Sơn Trà (Tay phải bắt ấn, tay trái cầm bình)
# ===========================================================================
def build_da_nang_l2():
    m, core, env = S.begin("da_nang_l2")
    jade_white = S.mat9("qa_white", (0.93, 0.94, 0.95), 0.40)
    jade_petal = S.mat9("qa_petal", (0.86, 0.88, 0.91), 0.48)
    slate_blue = S.mat9("qa_slate", (0.20, 0.28, 0.36), 0.68)
    dark_void = S.mat9("qa_dark", (0.06, 0.07, 0.09), 0.90)
    cloud_tex = S.mat9("qa_cloud", (0.42, 0.60, 0.76), 0.60)
    sea_blue = S.mat9("qa_sea", (0.08, 0.34, 0.48), 0.16, metal=0.08)

    create_crisp_box("SeaBase", (1.56, 1.24, 0.032), (0, 0, 0.016), mat=sea_blue, parent=env)
    create_cylinder("SonTraHill", 0.68, 0.56, 0.12, 16, (0, 0.04, 0.076), mat=m["grass"], parent=env)
    create_crisp_box("Courtyard", (0.98, 0.72, 0.038), (0, 0.0, 0.132), mat=m["brick"], parent=env)
    for k, (tx, ty) in enumerate(((-0.56, 0.34), (0.56, 0.34), (-0.54, -0.32), (0.54, -0.32))):
        S.bushy_tree(f"ST_Tree_{k}", 0.19, 0.09, (tx, ty, 0.135), m, env, seed=921 + k)

    bx, by = 0.0, 0.04
    create_stepped_stairs("OctStairs", 0.22, 0.16, 0.07, steps=4, location=(bx, by - 0.30, 0.135), mat_step=m["stone"], with_walls=False, parent=core)
    # Đài bát giác bên dưới
    create_cylinder("OctHall", 0.26, 0.26, 0.17, 8, (bx, by, 0.235), rotation=(0, 0, math.radians(22.5)), mat=slate_blue, parent=core)
    create_cylinder("OctCapBot", 0.275, 0.275, 0.020, 8, (bx, by, 0.155), rotation=(0, 0, math.radians(22.5)), mat=jade_white, parent=core)
    create_cylinder("OctCapTop", 0.28, 0.28, 0.020, 8, (bx, by, 0.325), rotation=(0, 0, math.radians(22.5)), mat=jade_white, parent=core)
    for i in range(8):
        ang = math.radians(i * 45)
        fx, fy = bx + math.sin(ang) * 0.242, by - math.cos(ang) * 0.242
        create_crisp_box(f"OctFrame_{i}", (0.098, 0.020, 0.115), (fx, fy, 0.235), rotation=(0, 0, ang), mat=jade_white, parent=core)
        create_crisp_box(f"OctDoor_{i}", (0.068, 0.025, 0.090), (fx, fy, 0.225), rotation=(0, 0, ang), mat=dark_void, parent=core)

    # Trống mây: nền xanh nhạt, ba hàng bông mây trắng chạm nổi như ảnh thật
    create_cylinder("CloudDrum", 0.250, 0.235, 0.100, 28, (bx, by, 0.385), mat=cloud_tex, parent=core)
    for r in range(3):
        for k in range(18):
            a = (k + 0.5 * (r % 2)) * math.tau / 18
            o = S.blob(f"May_{r}_{k}", 0.034, (bx + math.cos(a) * 0.243, by + math.sin(a) * 0.243, 0.352 + r * 0.033), jade_petal if (k + r) % 2 else jade_white, core, seg=7, rings=4, squash=0.62)
            o.rotation_euler = (0, 0, a)

    # Đài sen: hàng dưới rủ ra, hàng trên cánh to đứng khum
    def petal(name, a, r0, z, w, h, lean, curl, mat):
        P = []
        for v in range(5):
            t = v / 4
            half = w * math.sin(math.pi * (0.20 + 0.80 * t)) ** 0.75 if t < 1 else 0.0
            for u in (-1.0, -0.5, 0.0, 0.5, 1.0):
                rr = r0 + lean * math.sin(t * math.pi * 0.5) - curl * t * t - 0.10 * w * u * u * 2.2
                x, y = rr, u * half
                P.append((bx + x * math.cos(a) - y * math.sin(a), by + x * math.sin(a) + y * math.cos(a), z + h * t))
        fs = []
        for v in range(4):
            for u in range(4):
                q = [P[v * 5 + u], P[v * 5 + u + 1], P[v * 5 + u + 6], P[v * 5 + u + 5]]
                fs += [(q, None), (q[::-1], None)]
        S.quads(name, fs, mat, core, smooth=False)
    create_cylinder("LotusCore", 0.150, 0.185, 0.080, 24, (bx, by, 0.470), mat=jade_petal, parent=core)
    for k in range(14):
        petal(f"CanhDuoi_{k}", (k + 0.5) * math.tau / 14, 0.150, 0.482, 0.054, -0.046, 0.115, 0.0, jade_petal)
        petal(f"CanhTren_{k}", k * math.tau / 14, 0.148, 0.468, 0.064, 0.128, 0.118, 0.014, jade_white)
    create_cylinder("GuongSen", 0.142, 0.150, 0.030, 24, (bx, by, 0.520), mat=jade_white, parent=core)

    # Tượng Phật Bà tạc sẵn (art/statues/da_nang_l2.glb): tay phải bắt ấn, tay trái nâng tịnh bình
    st = S.place_sculpted_statue("da_nang_l2", 1.0, (bx, by, 0.533), 0, core)
    zs = [v.co.z for v in st.data.vertices]
    k = 0.86 / (max(zs) - min(zs))
    from mathutils import Matrix
    st.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -min(zs))))
    return S.finish("da_nang_l2")


# ===========================================================================
# 33. HUẾ L2 — Tháp Phước Duyên (Mái mỏng sẫm, tường gạch hồng xám)
# ===========================================================================
def build_hue_l2():
    m, core, env = S.begin("hue_l2")
    pink_grey_brick = S.mat9("pd_wall", (0.58, 0.42, 0.41), 0.86)
    dark_thin_roof = S.mat9("pd_roof", (0.24, 0.22, 0.20), 0.78)
    ridge_stone = S.mat9("pd_ridge", (0.52, 0.50, 0.47), 0.82)
    dark_void = S.mat9("pd_dark", (0.06, 0.06, 0.07), 0.90)

    create_crisp_box("Lawn", (1.48, 1.24, 0.044), (0, 0, 0.022), mat=m["grass"], parent=env)
    create_crisp_box("Yard", (0.86, 0.84, 0.028), (0, 0.02, 0.054), mat=m["stone"], parent=env)
    for k, (tx, ty) in enumerate(((-0.56, 0.38), (0.56, 0.38), (-0.54, -0.26), (0.54, -0.26))):
        S.bushy_tree(f"TM_Tree_{k}", 0.26, 0.12, (tx, ty, 0.044), m, env, seed=931 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])

    create_cylinder("TM_Base", 0.27, 0.25, 0.072, 8, (0, 0.02, 0.104), mat=m["stone"], parent=core)
    cur_z = 0.140
    for ti in range(7):
        r = 0.205 * (1.0 - ti * 0.095)
        th = 0.142 - ti * 0.008
        create_cylinder(f"TM_Body_{ti}", r, r * 0.96, th, 8, (0, 0.02, cur_z + th * 0.5), mat=pink_grey_brick, parent=core)
        create_crisp_box(f"TM_DoorF_{ti}", (r * 0.48, 0.020, th * 0.62), (0, 0.02 - r * 0.93, cur_z + th * 0.36), mat=dark_void, parent=core)
        create_crisp_box(f"TM_DoorB_{ti}", (r * 0.48, 0.020, th * 0.62), (0, 0.02 + r * 0.93, cur_z + th * 0.36), mat=dark_void, parent=core)
        # Mái mỏng (0.018) & màu sẫm (không vàng chói!)
        create_vn_stupa_tier_roof(f"TM_Eave_{ti}", inner_r=r * 0.90, outer_r=r * 1.18, height=0.018, sides=8, upturn=0.008, thickness=0.004, location=(0, 0.02, cur_z + th), mat_roof=dark_thin_roof, mat_ridge=ridge_stone, parent=core)
        cur_z += th + 0.010
    create_cylinder("TM_Spire", 0.036, 0.007, 0.12, 8, (0, 0.02, cur_z + 0.06), mat=ridge_stone, parent=core)
    return S.finish("hue_l2")


# ===========================================================================
# 34. TP.HCM L3 — Landmark 81 (Thân dưới to hơn, khối thương mại liền chân tháp)
# ===========================================================================
def build_tp_hcm_l3():
    m, core, env = S.begin("tp_hcm_l3")
    glass_wall = m.get("glass_wall") or S.mat9("l81_glass", (0.28, 0.44, 0.58), 0.16, metal=0.55)
    podium_stone = S.mat9("l81_pod", (0.78, 0.78, 0.80), 0.45, metal=0.18)
    led_fin = S.mat9("l81_led", (0.70, 0.88, 1.0), 0.3, glow=0.8)
    steel_spire = S.mat9("l81_steel", (0.76, 0.78, 0.82), 0.25, metal=0.82)
    sea_river = S.mat9("l81_river", (0.10, 0.34, 0.42), 0.14, metal=0.08)

    create_crisp_box("ParkGround", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("SaigonRiver", (1.50, 0.24, 0.036), (0, 0.49, 0.024), mat=sea_river, parent=env)
    create_crisp_box("PlazaDeck", (1.06, 0.84, 0.038), (0, -0.06, 0.059), mat=m["stone"], parent=core)
    for idx, (px, py) in enumerate(((-0.62, -0.34), (-0.60, 0.14), (0.62, -0.32), (0.60, 0.16))):
        S.bushy_tree(f"ParkTree_{idx}", 0.16, 0.075, (px, py, 0.040), m, env, seed=941 + idx)

    # Khối đế thương mại thấp, gọn quanh chân tháp
    kinh = S.tex9("l81_kinh", "tex_l81_kinh", 0.22, 0.45)
    for k, (w, d, z, h) in enumerate(((0.78, 0.60, 0.078, 0.060), (0.62, 0.50, 0.138, 0.050))):
        create_crisp_box(f"De_{k}", (w, d, h), (0, -0.06, z + h / 2), mat=kinh, parent=core)
        create_crisp_box(f"De_Mai_{k}", (w + 0.02, d + 0.02, 0.012), (0, -0.06, z + h + 0.004), mat=podium_stone, parent=core)
    create_crisp_box("MainCanopy", (0.26, 0.08, 0.014), (0, -0.39, 0.125), mat=m["gold"], parent=core)
    # Thân tháp: bó 25 ống vuông mảnh, càng ra ngoài càng dừng sớm (dáng bó tre), tỉ lệ cao : rộng khoảng 4,5 : 1
    tops = ((0.56, 0.78, 0.92, 0.74, 0.50), (0.82, 1.12, 1.25, 1.06, 0.78), (0.96, 1.30, 1.42, 1.34, 1.00), (0.76, 1.04, 1.20, 1.16, 0.86), (0.52, 0.72, 0.88, 0.82, 0.60))
    tw, step = 0.058, 0.061
    for r, row in enumerate(tops):
        for c, h in enumerate(row):
            x, y = (c - 2) * step, -0.06 + (r - 2) * step
            create_crisp_box(f"Ong_{r}_{c}", (tw, tw, h - 0.19), (x, y, (0.19 + h) / 2), mat=kinh, parent=core)
            create_crisp_box(f"Ong_Mai_{r}_{c}", (tw * 1.03, tw * 1.03, 0.008), (x, y, h + 0.004), mat=podium_stone, parent=core)
    for a in (-1.5, -0.5, 0.5, 1.5):          # khe sáng dọc giữa các ống, mặt trước và mặt sau
        for sy in (-1, 1):
            create_crisp_box(f"KheSang_{a}_{sy}", (0.005, 0.006, 0.34 if abs(a) > 1 else 0.52), (a * step, -0.06 + sy * (2 * step + tw / 2), 0.19 + (0.17 if abs(a) > 1 else 0.26)), mat=led_fin, parent=core)
    create_cylinder("CrownSpire", 0.011, 0.003, 0.20, 8, (0, -0.06, 1.52), mat=steel_spire, parent=core)
    S.world_uv(kinh, k=5.0)
    return S.finish("tp_hcm_l3")


# ===========================================================================
# 35. KHÁNH HÒA L3 — Tháp Bà Ponagar (Bộ gạch Chăm thật, tháp chính cao mái bậc)
# ===========================================================================
def build_khanh_hoa_l3():
    m, core, env = S.begin("khanh_hoa_l3")
    cham_mat = S.tex9("pn_cham", "tex_cham_xam", 0.90)
    dark_void = S.mat9("pn_dark", (0.06, 0.05, 0.04), 0.92)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("UpperDeck", (1.08, 0.62, 0.16), (0, 0.22, 0.12), mat=m["stone"], parent=core)
    for sx in (-1, 1):
        S.create_palm(f"PN_Palm_{sx}", 0.26, (sx * 0.60, -0.34, 0.040), m["wood_dark"], m["leaf"], env, seed=951 + sx, fronds=7)
        S.bushy_tree(f"PN_Tree_{sx}", 0.22, 0.10, (sx * 0.62, 0.34, 0.040), m, env, seed=955 + sx, leaf=m["leaf_moss"])

    # Khu Mandapa 10 cột gạch Chăm bát giác phía trước & bậc đá lên tầng tháp
    create_crisp_box("MandapaPad", (0.74, 0.30, 0.036), (0, -0.30, 0.058), mat=m["stone"], parent=core)
    for row_y in (-0.38, -0.22):
        for ci in range(5):
            create_cylinder(f"PN_Col_{row_y:.2f}_{ci}", 0.024, 0.020, 0.19, 8, (-0.26 + ci * 0.13, row_y, 0.171), mat=cham_mat, parent=core)
    create_stepped_stairs("PN_Stairs", 0.24, 0.18, 0.16, steps=5, location=(0, -0.10, 0.040), mat_step=m["stone"], with_walls=True, parent=core)

    # Tháp Chính Tháp Bà cao vượt (mái bậc Chăm chuẩn gạch thật) + 2 tháp phụ 2 bên
    build_cham_kalan("PN_MainTower", (0.0, 0.24, 0.200), base_w=0.33, body_h=0.40, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="stepped_lotus", tiers=4)
    build_cham_kalan("PN_SideL", (-0.36, 0.26, 0.200), base_w=0.21, body_h=0.24, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="stepped_lotus", tiers=3)
    build_cham_kalan("PN_SideR", (0.36, 0.26, 0.200), base_w=0.20, body_h=0.22, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="stepped_lotus", tiers=3)
    S.world_uv(cham_mat, k=3.6)
    return S.finish("khanh_hoa_l3", keep={"tex_cham_gach": 384})


# ===========================================================================
# 36. KHÁNH HÒA L1 — Tháp Po Klong Garai (Gạch Chăm thật, Tháp Lửa mái yên ngựa)
# ===========================================================================
def build_khanh_hoa_l1():
    m, core, env = S.begin("khanh_hoa_l1")
    cham_mat = S.tex9("pkg_cham", "tex_cham_cam", 0.88)
    dark_void = S.mat9("pkg_dark", (0.06, 0.05, 0.04), 0.92)

    create_crisp_box("HillFloor", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["sand_wall"], parent=env)
    create_sculpted_rock_mound("TrauHill", 0.68, 0.48, 0.20, subdivisions=18, noise_amp=0.08, seed=961, location=(0, 0.06, 0.032), mat=m["sandbag_earth"], parent=env, flat_top_ratio=0.62)
    create_crisp_box("HillTopPad", (0.86, 0.68, 0.024), (0, 0.06, 0.220), mat=m["stone"], parent=core)
    create_stepped_stairs("PKG_Steps", 0.24, 0.24, 0.18, steps=6, location=(0, -0.38, 0.040), mat_step=m["stone"], with_walls=True, parent=core)
    for k, (tx, ty) in enumerate(((-0.62, 0.36), (0.62, 0.36), (-0.58, -0.22), (0.58, -0.22))):
        S.bushy_tree(f"PKG_Tree_{k}", 0.18, 0.085, (tx, ty, 0.040), m, env, seed=963 + k, leaf=m["leaf_moss"])

    z0 = 0.232
    build_cham_kalan("PKG_Kalan", (0.14, 0.12, z0), base_w=0.33, body_h=0.38, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="stepped_lotus", tiers=4)
    build_cham_kalan("PKG_Gopura", (-0.25, -0.10, z0), base_w=0.22, body_h=0.22, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="stepped_lotus", tiers=2)
    # THÁP LỬA (Kosagrha) mái cong hình YÊN NGỰA đặc trưng Po Klong Garai!
    fx, fy = -0.22, 0.22
    create_crisp_box("FireBase", (0.20, 0.28, 0.15), (fx, fy, z0 + 0.075), mat=cham_mat, parent=core)
    create_crisp_box("FireDoor", (0.016, 0.09, 0.10), (fx + 0.102, fy, z0 + 0.055), mat=dark_void, parent=core)
    S.gable_roof("FireSaddleRoof", 0.20, 0.28, z0 + 0.150, z0 + 0.275, cham_mat, cham_mat, core, loc=(fx, fy), over=0.018)   # mái yên ngựa kín, nóc chạy dọc
    S.world_uv(cham_mat, k=3.6)
    return S.finish("khanh_hoa_l1", keep={"tex_cham_gach": 384})


# ===========================================================================
# 37. LÂM ĐỒNG L1 — Tháp Pô Sah Inư (Thân thấp to, vân gạch Chăm thật)
# ===========================================================================
def build_lam_dong_l1():
    m, core, env = S.begin("lam_dong_l1")
    cham_mat = S.tex9("psi_cham", "tex_cham_cam", 0.88)
    dark_void = S.mat9("psi_dark", (0.06, 0.05, 0.04), 0.92)

    create_crisp_box("HillFloor", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["sandbag_earth"], parent=env)
    create_sculpted_rock_mound("BaNaiHill", 0.66, 0.46, 0.18, subdivisions=18, noise_amp=0.08, seed=971, location=(0, 0.06, 0.032), mat=m["leaf_moss"], parent=env, flat_top_ratio=0.62)
    create_crisp_box("PSI_TopPad", (0.82, 0.64, 0.024), (0, 0.06, 0.200), mat=m["stone"], parent=core)
    create_stepped_stairs("PSI_Steps", 0.24, 0.22, 0.16, steps=5, location=(0, -0.36, 0.040), mat_step=m["stone"], with_walls=True, parent=core)
    for k, (tx, ty) in enumerate(((-0.62, 0.36), (0.62, 0.36), (-0.56, -0.30), (0.56, -0.30))):
        S.bushy_tree(f"PSI_Tree_{k}", 0.21, 0.10, (tx, ty, 0.040), m, env, seed=973 + k, leaf=m["leaf_moss"])

    z0 = 0.212
    # Tháp Pô Sah Inư cổ Hòa Lai: THÂN THẤP TO vững chãi + gạch Chăm thật
    build_cham_kalan("PSI_Main", (-0.16, 0.08, z0), base_w=0.38, body_h=0.28, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="stepped_lotus", tiers=3)
    build_cham_kalan("PSI_Mid", (0.24, -0.04, z0), base_w=0.26, body_h=0.20, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="stepped_lotus", tiers=2)
    build_cham_kalan("PSI_Small", (0.24, 0.26, z0), base_w=0.20, body_h=0.16, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="stepped_lotus", tiers=2)
    S.world_uv(cham_mat, k=3.6)
    S.world_uv(m["leaf_moss"], k=2.4)
    return S.finish("lam_dong_l1", keep={"tex_cham_gach": 384})


# ===========================================================================
# 38. TÂY NINH L1 — Tháp cổ Bình Thạnh (Vân gạch thật, thân vuông lùn cửa đá theo ref_01)
# ===========================================================================
def build_tay_ninh_l1():
    m, core, env = S.begin("tay_ninh_l1")
    cham_mat = S.tex9("bth_cham", "tex_cham_cam", 0.88)
    dark_void = S.mat9("bth_dark", (0.06, 0.05, 0.04), 0.92)
    sandstone = S.mat9("bth_stone", (0.64, 0.60, 0.52), 0.84)

    create_crisp_box("Lawn", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("BrickYard", (0.96, 0.84, 0.024), (0, 0.02, 0.052), mat=m["sandbag_earth"], parent=core)
    create_stepped_stairs("BT_Steps", 0.26, 0.14, 0.054, steps=3, location=(0, -0.44, 0.040), mat_step=sandstone, with_walls=True, parent=core)
    for sx in (-1, 1):
        S.create_palm(f"BT_Palm_{sx}", 0.26, (sx * 0.56, -0.34, 0.040), m["wood_dark"], m["leaf"], env, seed=981 + sx, fronds=7)
        S.bushy_tree(f"BT_Tree_{sx}", 0.24, 0.105, (sx * 0.58, 0.36, 0.040), m, env, seed=985 + sx)

    # Tháp Bình Thạnh: tỉ lệ thân vuông chắc (base 0.42, cao vừa 0.30 + mái bậc thấp theo ref_01!) + khung cửa đá xanh xám
    build_cham_kalan("BinhThanhTower", (0, 0.04, 0.064), base_w=0.42, body_h=0.30, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=sandstone, parent=core, roof_style="stepped_lotus", tiers=3)
    # Khung cửa đá chạm nổi nhô ở mặt tiền (-Y) giống ảnh ref_01
    create_crisp_box("StoneDoorFrameL", (0.032, 0.048, 0.17), (-0.088, -0.22, 0.15), mat=sandstone, parent=core)
    create_crisp_box("StoneDoorFrameR", (0.032, 0.048, 0.17), (0.088, -0.22, 0.15), mat=sandstone, parent=core)
    create_crisp_box("StoneLintel", (0.21, 0.056, 0.038), (0, -0.22, 0.250), mat=sandstone, parent=core)
    # Nền móng gạch hai tháp sập bên cạnh trong khuôn viên
    create_crisp_box("RuinPad", (0.22, 0.22, 0.028), (-0.36, 0.20, 0.078), mat=cham_mat, parent=core)
    S.world_uv(cham_mat, k=3.6)
    return S.finish("tay_ninh_l1", keep={"tex_cham_gach": 384})


# ===========================================================================
# 39. TUYÊN QUANG L1 — Thành nhà Mạc Tuyên Quang (Gạch đá nâu xám, rêu, bậc đá cũ)
# ===========================================================================
def build_tuyen_quang_l1():
    m, core, env = S.begin("tuyen_quang_l1")
    old_brick = m["da_hoc"]
    aged_stone = S.mat9("nm_stone", (0.34, 0.33, 0.30), 0.92)
    moss = S.mat9("nm_moss", (0.24, 0.35, 0.18), 0.92)
    old_step = S.mat9("nm_step", (0.38, 0.35, 0.31), 0.94)

    create_crisp_box("Lawn", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("Path", (0.40, 1.18, 0.018), (0, 0, 0.049), mat=aged_stone, parent=env)
    for k, (tx, ty) in enumerate(((-0.60, 0.28), (0.60, 0.28), (-0.56, -0.14), (0.56, -0.14))):
        S.bushy_tree(f"TQ1_Tree_{k}", 0.28, 0.12, (tx, ty, 0.040), m, env, seed=991 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])

    z0 = 0.040
    create_crisp_box("GatePlinth", (1.06, 0.48, 0.048), (0, 0.06, z0 + 0.024), mat=aged_stone, parent=core)
    create_stepped_stairs("GateSteps", 0.30, 0.16, 0.048, steps=3, location=(0, -0.26, z0), mat_step=old_step, with_walls=True, parent=core)
    z1 = z0 + 0.048
    _wall_with_arch_hole("MacMainGate", 0.52, 0.28, 0.36, 0.22, 0.25, (0, 0.06, z1), old_brick, aged_stone, core, arch_segs=10)
    _arch_surround("MacArchTrim", 0, 0.06 - 0.142, z1, 0.22, 0.25, 0.014, aged_stone, core, arch_segs=10)
    create_crisp_box("GateTopFlush", (0.54, 0.30, 0.024), (0, 0.06, z1 + 0.372), mat=aged_stone, parent=core)
    create_crisp_box("GateTopMoss", (0.46, 0.22, 0.016), (0, 0.06, z1 + 0.390), mat=moss, parent=core)
    create_crisp_box("GateTablet", (0.14, 0.020, 0.062), (0, 0.06 - 0.145, z1 + 0.305), mat=aged_stone, parent=core)
    for sx in (-1, 1):
        create_crisp_box(f"WingWall_{sx}", (0.32, 0.18, 0.25), (sx * 0.41, 0.06, z1 + 0.125), mat=old_brick, parent=core)
        create_crisp_box(f"WingCap_{sx}", (0.34, 0.20, 0.022), (sx * 0.41, 0.06, z1 + 0.258), mat=aged_stone, parent=core)
        create_crisp_box(f"WingMoss_{sx}", (0.28, 0.15, 0.014), (sx * 0.41, 0.06, z1 + 0.274), mat=moss, parent=core)
    for k, (x, z) in enumerate(((-0.46, 0.300), (-0.34, 0.300), (-0.15, 0.420), (0.02, 0.425), (0.17, 0.420), (0.36, 0.300), (0.48, 0.300))):   # cây dại trùm nóc cổng như ảnh thật
        S.bush(f"NocCay_{k}", 0.075 + 0.012 * (k % 3), (x, 0.06, z0 + z + 0.05), m["leaf_moss"] if k % 2 else m["leaf"], core, seed=300 + k)
    S.world_uv(old_brick, k=2.4)
    return S.finish("tuyen_quang_l1")


# ===========================================================================
# 40. QUẢNG TRỊ L1 — Thành cổ Quảng Trị (Lầu cổng khối xám nhỏ, KHÔNG mái ngói cong)
# ===========================================================================
def build_quang_tri_l1():
    m, core, env = S.begin("quang_tri_l1")
    mossy_brick = S.tex9("qt_brick", "tex_nm_da_xam", 0.90)
    grey_block = S.mat9("qt_grey", (0.56, 0.56, 0.54), 0.86)
    moat_water = S.mat9("qt_moat", (0.14, 0.38, 0.34), 0.14, metal=0.06)

    create_crisp_box("Lawn", (1.56, 1.24, 0.038), (0, 0, 0.019), mat=m["grass"], parent=env)
    create_crisp_box("MoatWater", (1.48, 0.20, 0.024), (0, -0.50, 0.032), mat=moat_water, parent=env)
    create_crisp_box("BridgeDeck", (0.28, 0.26, 0.038), (0, -0.50, 0.045), mat=grey_block, parent=core)
    S.railing("BridgeRailL", [(-0.125, -0.62, 0.064), (-0.125, -0.38, 0.064)], 0.052, grey_block, core, step=0.06, w=0.006, mids=1)
    S.railing("BridgeRailR", [(0.125, -0.62, 0.064), (0.125, -0.38, 0.064)], 0.052, grey_block, core, step=0.06, w=0.006, mids=1)
    for idx, (tx, ty) in enumerate(((-0.56, 0.42), (0.56, 0.42), (-0.56, -0.14), (0.56, -0.14))):
        S.bushy_tree(f"QT_Tree_{idx}", 0.21, 0.095, (tx, ty, 0.038), m, env, seed=1001 + idx)

    create_crisp_box("InnerPlaza", (0.98, 0.78, 0.038), (0, 0.08, 0.055), mat=m["stone"], parent=core)
    z0 = 0.074
    _wall_with_arch_hole("MainGate", 0.50, 0.14, 0.26, 0.20, 0.18, (0, -0.28, z0), mossy_brick, grey_block, core, arch_segs=8)
    for sx in (-1, 1):
        create_crisp_box(f"BastionWing_{sx}", (0.28, 0.12, 0.22), (sx * 0.36, -0.28, z0 + 0.11), mat=mossy_brick, parent=core)
        create_crisp_box(f"WingCoping_{sx}", (0.29, 0.135, 0.020), (sx * 0.36, -0.28, z0 + 0.23), mat=grey_block, parent=core)
        # Cặp thần công
        create_cylinder(f"Cannon_{sx}", 0.015, 0.011, 0.080, 8, (sx * 0.28, -0.40, z0 + 0.025), rotation=(math.radians(78), 0, 0), mat=m["bronze"], parent=core)

    # LẦU CỔNG THẬT CHỈ LÀ KHỐI XÁM NHỎ PHẲNG ĐỈNH (KHÔNG CÓ MÁI NGÓI CONG!)
    _wall_with_arch_hole("SmallGreyBlock", 0.16, 0.10, 0.095, 0.068, 0.068, (0, -0.28, z0 + 0.26), grey_block, m["stone"], core, arch_segs=6)
    create_crisp_box("SmallGreyCap", (0.18, 0.115, 0.016), (0, -0.28, z0 + 0.362), mat=m["stone"], parent=core)

    # Đài tưởng niệm tách biệt phía sau sân (+0.34)
    my = 0.35
    create_cylinder("MemStep0", 0.25, 0.23, 0.040, 8, (0, my, z0 + 0.02), mat=grey_block, parent=core)
    create_cylinder("MemDrum", 0.145, 0.125, 0.09, 8, (0, my, z0 + 0.16), mat=grey_block, parent=core)
    S.loft("MemFlame", [(0.0, S.ngon(8, 0.11)), (0.08, S.ngon(8, 0.078)), (0.16, S.ngon(8, 0.042)), (0.20, S.ngon(8, 0.020))], grey_block, core, location=(0, my, z0 + 0.205))
    S.world_uv(mossy_brick, k=3.2)
    return S.finish("quang_tri_l1")


# ===========================================================================
# 41. NGHỆ AN L1 — Cổng thành cổ Vinh (Thu nhỏ lầu, ngói đen, tường đá ong nâu)
# ===========================================================================
def build_nghe_an_l1():
    m, core, env = S.begin("nghe_an_l1")
    laterite_brown = S.tex9("na_lat", "tex_da_ong", 0.92)
    black_tile = S.mat9("na_black", (0.16, 0.16, 0.18), 0.80)
    old_plaster = S.mat9("na_plaster", (0.64, 0.59, 0.50), 0.86)
    moat_water = S.mat9("na_moat", (0.14, 0.36, 0.34), 0.14, metal=0.06)

    create_crisp_box("Lawn", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("VinhMoat", (1.52, 0.34, 0.030), (0, -0.34, 0.034), mat=moat_water, parent=env)
    create_crisp_box("BridgeDeck", (0.32, 0.42, 0.034), (0, -0.34, 0.056), mat=m["stone"], parent=core)
    S.railing("BridgeRailL", [(-0.15, -0.54, 0.073), (-0.15, -0.14, 0.073)], 0.048, m["stone"], core, step=0.07, w=0.006, mids=1)
    S.railing("BridgeRailR", [(0.15, -0.54, 0.073), (0.15, -0.14, 0.073)], 0.048, m["stone"], core, step=0.07, w=0.006, mids=1)
    for idx, (tx, ty) in enumerate(((-0.62, 0.40), (0.62, 0.40), (-0.64, 0.06), (0.64, 0.06))):
        S.bushy_tree(f"NA_Tree_{idx}", 0.22, 0.095, (tx, ty, 0.040), m, env, seed=1011 + idx)

    z0 = 0.040
    # Tường đá ong nâu xù xì (không đỏ tươi!)
    _wall_with_arch_hole("VinhGate", 0.62, 0.28, 0.34, 0.22, 0.24, (0, 0.08, z0), laterite_brown, old_plaster, core, arch_segs=10)
    _arch_surround("VinhArchTrim", 0, 0.08 - 0.142, z0, 0.22, 0.24, 0.014, old_plaster, core, arch_segs=10)
    for sx in (-1, 1):
        create_crisp_box(f"VinhWing_{sx}", (0.32, 0.20, 0.25), (sx * 0.46, 0.08, z0 + 0.125), mat=laterite_brown, parent=core)
        create_crisp_box(f"VinhWingCap_{sx}", (0.34, 0.22, 0.022), (sx * 0.46, 0.08, z0 + 0.260), mat=m["stone"], parent=core)

    # THU NHỎ LẦU CANH + NGÓI ĐEN đúng ảnh thành cổ Vinh (ref_01)
    zw = z0 + 0.34
    create_crisp_box("VinhSmallPav", (0.28, 0.18, 0.12), (0, 0.08, zw + 0.060), mat=old_plaster, parent=core)
    S.temple_roof("VinhSmallRoof", 0.36, 0.24, zw + 0.115, zw + 0.195, 0.11, (black_tile, m["stone"], m["wood_dark"]), core, loc=(0, 0.08), nu=6, nv=3, sag=0.40, upturn=0.026, horn=0.020)
    S.world_uv(laterite_brown, k=3.0)
    return S.finish("nghe_an_l1")


# ===========================================================================
# 42. GIA LAI L3 — Nhà rông Tây Nguyên (Mái cong phồng phủ xuống gần sàn)
# ===========================================================================
def build_gia_lai_l3():
    m, core, env = S.begin("gia_lai_l3")
    thatch = m.get("thatch_roof") or S.mat9("nr_thatch", (0.64, 0.56, 0.36), 0.92)
    bamboo = S.mat9("nr_bamboo", (0.60, 0.52, 0.34), 0.88)

    create_crisp_box("Earth", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["sandbag_earth"], parent=env)
    create_cylinder("GongPlaza", 0.32, 0.34, 0.024, 14, (0, -0.30, 0.052), mat=m["stone"], parent=env)
    for k, (tx, ty) in enumerate(((-0.62, 0.34), (0.62, 0.34), (-0.60, -0.30), (0.60, -0.30))):
        S.bushy_tree(f"NR_Tree_{k}", 0.24, 0.11, (tx, ty, 0.040), m, env, seed=1021 + k, leaf=m["leaf_moss"])

    z0 = 0.040
    # Sàn cọc gỗ thấp + vách nứa thấp (để mái trùm xuống gần sàn đúng gia_lai_l3/ref_01.jpg)
    for sx in (-0.26, -0.09, 0.09, 0.26):
        for sy in (-0.12, 0.04, 0.20):
            create_cylinder(f"NR_Stilt_{sx:.2f}_{sy:.2f}", 0.015, 0.014, 0.11, 7, (sx, sy + 0.08, z0 + 0.055), mat=m["wood_dark"], parent=core)
    zf = z0 + 0.11
    create_crisp_box("NR_Floor", (0.68, 0.42, 0.022), (0, 0.08, zf + 0.011), mat=m["wood_dark"], parent=core)
    create_crisp_box("NR_Wall", (0.58, 0.32, 0.095), (0, 0.08, zf + 0.070), mat=bamboo, parent=core)
    create_stepped_stairs("NR_Ladder", 0.12, 0.16, 0.13, steps=5, location=(0, -0.18, z0), mat_step=m["wood_dark"], with_walls=False, parent=core)

    # MÁI CONG PHỒNG PHỦ XUỐNG GẦN SÀN bằng lưới S.loft mịn (giọt gianh tụ xuống zf + 0.07!)
    ze = zf + 0.065
    sections = []
    specs_h = [
        (0.0, 0.80, 0.56),
        (0.14, 0.68, 0.42),   # hơi phồng cong mềm (độ dốc cong lõm ngoài, phình bụng nhẹ ở thân dưới)
        (0.32, 0.54, 0.28),
        (0.54, 0.44, 0.16),
        (0.76, 0.42, 0.06),
        (0.86, 0.44, 0.012),  # đỉnh lưỡi rìu vươn dài nhẹ ra 2 đầu hồi!
    ]
    for dz, ww, dd in specs_h:
        sections.append((ze + dz, S.rect(ww, dd, 0, 0.08)))
    S.loft("NhaRongBulgingRoof", sections, thatch, core, smooth=True)
    # Thanh đòn nóc & sừng trang trí đầu mái
    S.bars("NR_Ridge", [((-0.22, 0.08, ze + 0.865), (0.22, 0.08, ze + 0.865))], 0.012, m["wood_dark"], core)

    # Cây nêu nhỏ trước sân cồng chiêng
    create_cylinder("CayNeu", 0.010, 0.005, 0.56, 7, (-0.36, -0.28, z0 + 0.28), mat=bamboo, parent=core)
    create_cylinder("CayNeuTop", 0.046, 0.014, 0.04, 8, (-0.36, -0.28, z0 + 0.52), mat=m["gold"], parent=core)
    return S.finish("gia_lai_l3")


# ===========================================================================
# 43. PHÚ THỌ L1 — Tháp Bình Sơn (Gờ mái thẳng, gạch vàng cam, bỏ chóp nhọn, bệ nhiều bậc)
# ===========================================================================
def build_phu_tho_l1():
    m, core, env = S.begin("phu_tho_l1")
    gold_orange_brick = S.tex9("bs_brick", "tex_bs_gach", 0.86)
    warm_trim = S.mat9("bs_trim", (0.62, 0.34, 0.17), 0.86)
    dark_void = S.mat9("bs_dark", (0.08, 0.06, 0.05), 0.90)

    create_crisp_box("Garden", (1.48, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("EarthCourt", (1.06, 0.94, 0.024), (0, 0.04, 0.052), mat=m["sandbag_earth"], parent=env)
    for k, (tx, ty) in enumerate(((-0.58, 0.40), (0.58, 0.40), (-0.56, -0.32), (0.56, -0.32))):
        S.bushy_tree(f"BS_Tree_{k}", 0.26, 0.125, (tx, ty, 0.040), m, env, seed=1031 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])

    # BỆ NHIỀU BẬC giật cấp rõ nét như ảnh thật (5 bậc gạch vàng cam + đá!)
    cur_z = 0.064
    for bi, (bw, bh) in enumerate(((0.58, 0.024), (0.52, 0.024), (0.46, 0.024), (0.40, 0.026))):
        create_crisp_box(f"BS_StepPlinth_{bi}", (bw, bw, bh), (0, 0.04, cur_z + bh * 0.5), mat=gold_orange_brick if bi % 2 else warm_trim, parent=core)
        cur_z += bh

    # 11 tầng gạch vàng cam GỜ MÁI THẲNG NGANG (upturn=0.0!) & KHÔNG CHÓP NHỌN Ở ĐỈNH!
    stories = 11
    sh = 0.086
    for st in range(stories):
        t = st / stories
        w = 0.34 * (1.0 - 0.54 * t)
        cur_sh = sh * (1.06 - 0.22 * t)
        body_h = cur_sh * 0.72
        create_crisp_box(f"BS_Body_{st}", (w, w, body_h), (0, 0.04, cur_z + body_h * 0.5), mat=gold_orange_brick, parent=core)
        if st == 0:
            create_crisp_box("BS_Door", (w * 0.34, 0.018, body_h * 0.72), (0, 0.04 - w * 0.502, cur_z + body_h * 0.36), mat=dark_void, parent=core)
        elif st % 2 == 1:
            for sy in (-1, 1):
                create_crisp_box(f"BS_Niche_{st}_{sy}", (w * 0.28, 0.010, body_h * 0.45), (0, 0.04 + sy * (w * 0.502), cur_z + body_h * 0.5), mat=dark_void, parent=core)
        # GỜ MÁI THẲNG BẰNG (tấm vuông vươn thẳng 0.03m thay vì vểnh góc!)
        for gi, gw in enumerate((1.07, 1.15, 1.23, 1.10)):   # gờ mái xây giật cấp: 3 hàng gạch đua ra rồi thu vào
            create_crisp_box(f"BS_Cornice_{st}_{gi}", (w * gw, w * gw, cur_sh * 0.07), (0, 0.04, cur_z + body_h + cur_sh * 0.07 * (gi + 0.5)), mat=warm_trim if gi == 2 else gold_orange_brick, parent=core)
        cur_z += cur_sh

    # Đỉnh bằng cổ (BỎ CHÓP NHỌN — chỉ có bệ vuông giật cấp nhỏ đúng thực tế ảnh phu_tho_l1/ref_01!)
    create_crisp_box("BS_FlatCrown", (0.14, 0.14, 0.022), (0, 0.04, cur_z + 0.011), mat=warm_trim, parent=core)
    S.world_uv(gold_orange_brick, k=3.4)
    return S.finish("phu_tho_l1")


# ===========================================================================
# 44. QUẢNG NGÃI L2 — Cổng Tò Vò & Hải đăng Lý Sơn (Hải đăng trắng tinh, cao hơn, bỏ sọc đỏ)
# ===========================================================================
def build_quang_ngai_l2():
    m, core, env = S.begin("quang_ngai_l2")
    basalt = S.mat9("lsn_basalt", (0.16, 0.15, 0.15), 0.90)
    sea_jade = S.mat9("lsn_sea", (0.10, 0.38, 0.44), 0.14, metal=0.06)
    lh_white = S.mat9("lsn_white", (0.94, 0.94, 0.92), 0.62)
    lantern_black = S.mat9("lsn_black", (0.14, 0.16, 0.18), 0.55)
    beacon_glow = S.mat9("lsn_glow", (1.0, 0.85, 0.45), 0.3, glow=0.85)

    create_crisp_box("SeaFloor", (1.56, 1.24, 0.042), (0, 0, 0.021), mat=sea_jade, parent=env)
    for sx in (-1, 1):
        S.create_palm(f"LSN_Palm_{sx}", 0.22, (sx * 0.56, 0.38, 0.042), m["wood_dark"], m["leaf"], env, seed=1041 + sx, fronds=7)

    # CỔNG TÒ VÒ đá bazan đen vươn cầu tự nhiên trên mặt biển (bên trái)
    create_sculpted_rock_mound("ToVoL", 0.22, 0.22, 0.28, subdivisions=12, noise_amp=0.18, seed=171, location=(-0.46, -0.10, 0.036), mat=basalt, parent=core)
    create_sculpted_rock_mound("ToVoR", 0.22, 0.22, 0.28, subdivisions=12, noise_amp=0.18, seed=172, location=(0.04, -0.10, 0.036), mat=basalt, parent=core)
    for k in range(7):
        ang = math.pi * (0.08 + 0.84 * k / 6.0)
        ax, az = -0.21 + math.cos(ang) * 0.235, 0.24 + math.sin(ang) * 0.155
        create_sculpted_rock_mound(f"ToVoArch_{k}", 0.11, 0.12, 0.08, subdivisions=10, noise_amp=0.16, seed=173 + k, location=(ax, -0.10, az), mat=basalt, parent=core)

    # Đảo xanh Lý Sơn & HẢI ĐĂNG SƠN TRẮNG CAO HƠN (bên phải, BỎ SỌC ĐỎ!)
    create_sculpted_rock_mound("LySonMound", 0.62, 0.56, 0.26, subdivisions=16, noise_amp=0.10, seed=178, location=(0.38, 0.22, 0.036), mat=m["leaf_moss"], parent=core, flat_top_ratio=0.55)
    lx, ly, zb = 0.38, 0.22, 0.28
    create_crisp_box("LH_House", (0.20, 0.18, 0.10), (lx, ly, zb + 0.05), mat=lh_white, parent=core)
    # Thân hải đăng trắng tinh thuôn cao 0.64m (cao hơn hẳn bản cũ!)
    create_cylinder("LH_ShaftWhite", 0.072, 0.052, 0.64, 12, (lx, ly, zb + 0.42), mat=lh_white, parent=core)
    create_cylinder("LH_Gallery", 0.082, 0.074, 0.022, 12, (lx, ly, zb + 0.75), mat=lh_white, parent=core)
    create_cylinder("LH_Glass", 0.048, 0.048, 0.072, 12, (lx, ly, zb + 0.80), mat=beacon_glow, parent=core)
    create_cylinder("LH_DomeBlack", 0.054, 0.008, 0.052, 12, (lx, ly, zb + 0.86), mat=lantern_black, parent=core)
    return S.finish("quang_ngai_l2")


# ===========================================================================
# 45. NINH BÌNH L2 — Tháp chùa Bái Đính (Gạch nâu đỏ, mái sẫm, bỏ vàng kim loại)
# ===========================================================================
def build_ninh_binh_l2():
    m, core, env = S.begin("ninh_binh_l2")
    brick_brown_red = S.mat9("bd_brick", (0.54, 0.26, 0.19), 0.86)
    dark_bronze_roof = S.mat9("bd_roof", (0.22, 0.20, 0.18), 0.72)
    dark_stone = S.mat9("bd_stone", (0.58, 0.57, 0.54), 0.84)

    create_crisp_box("Park", (1.50, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("Plaza", (1.14, 0.94, 0.026), (0, 0.02, 0.053), mat=dark_stone, parent=env)
    for k, (tx, ty) in enumerate(((-0.58, 0.42), (0.58, 0.42), (-0.56, -0.36), (0.56, -0.36))):
        S.bushy_tree(f"BD_Tree_{k}", 0.24, 0.115, (tx, ty, 0.040), m, env, seed=1051 + k, leaf=m["leaf_moss"])

    create_crisp_box("BD_Terrace0", (0.86, 0.80, 0.064), (0, 0.04, 0.082), mat=dark_stone, parent=core)
    create_crisp_box("BD_Terrace1", (0.70, 0.66, 0.054), (0, 0.04, 0.141), mat=m["stone"], parent=core)
    create_stepped_stairs("BD_Steps", 0.26, 0.18, 0.10, steps=4, location=(0, -0.40, 0.046), mat_step=m["stone"], with_walls=True, parent=core)
    for sx in (-1, 1):
        S.railing(f"BD_RailF_{sx}", [(sx * 0.14, -0.35, 0.114), (sx * 0.42, -0.35, 0.114), (sx * 0.42, 0.43, 0.114)], 0.056, m["stone"], core, step=0.06, w=0.006, mids=1)

    create_cylinder("BD_HexPlinth", 0.32, 0.29, 0.056, 6, (0, 0.04, 0.196), mat=dark_stone, parent=core)
    cur_z = 0.224
    stories = 13
    sh = 0.94 / stories
    for st in range(stories):
        t = st / stories
        r = 0.255 * (1.0 - 0.56 * t)
        bh = sh * 0.72
        # THÂN GẠCH NÂU ĐỎ & MÁI SẪM (BỎ VÀNG KIM LOẠI CHÓI!)
        create_cylinder(f"BD_S{st}", r, r * 0.94, bh, 6, (0, 0.04, cur_z + bh * 0.5), mat=brick_brown_red, parent=core)
        create_vn_stupa_tier_roof(
            f"BD_R{st}", r * 0.88, r * 1.22, sh * 0.30, sides=6,
            upturn=0.012 * (1.0 - 0.35 * t), thickness=0.007,
            location=(0, 0.04, cur_z + bh - 0.002), rot_z=0.0,
            mat_roof=dark_bronze_roof, mat_ridge=dark_stone, parent=core,
        )
        cur_z += sh
    create_cylinder("BD_Spire", 0.045, 0.005, 0.16, 8, (0, 0.04, cur_z + 0.075), mat=dark_bronze_roof, parent=core)
    return S.finish("ninh_binh_l2")


# ===========================================================================
# 46. ĐẮK LẮK L2 — Tháp Nghinh Phong (Hai cụm trụ cùng màu đá, khe hở có phù điêu)
# ===========================================================================
def build_dak_lak_l2():
    m, core, env = S.begin("dak_lak_l2")
    granite_uniform = S.mat9("np_stone", (0.56, 0.55, 0.52), 0.76)
    relief_gold = S.mat9("np_relief", (0.76, 0.66, 0.44), 0.64)
    sea_jade = S.mat9("np_sea", (0.10, 0.38, 0.44), 0.14, metal=0.06)

    create_crisp_box("BeachSand", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["sandbag_earth"], parent=env)
    create_crisp_box("TuyHoaSea", (1.52, 0.34, 0.036), (0, -0.45, 0.024), mat=sea_jade, parent=env)
    create_crisp_box("Plaza", (1.16, 0.72, 0.028), (0, 0.14, 0.054), mat=m["stone"], parent=env)
    for sx in (-1, 1):
        S.create_palm(f"NP_Palm_{sx}", 0.24, (sx * 0.54, 0.28, 0.068), m["wood_dark"], m["leaf"], env, seed=1061 + sx, fronds=7)

    create_cylinder("NP_Base", 0.42, 0.38, 0.056, 14, (0, 0.10, 0.094), mat=granite_uniform, parent=core)
    zb = 0.122
    # HAI CỤM CỘT ĐÁ BAZAN CÙNG MÀU ĐÁ GRANIT XÁM
    for i, h in enumerate((0.76, 0.64, 0.52, 0.40, 0.28)):
        create_cylinder(f"NP_ColL_{i}", 0.052, 0.046, h, 6, (-0.11 - i * 0.068, 0.10 + (i % 2) * 0.045, zb + h * 0.5), mat=granite_uniform, parent=core)
    for i, h in enumerate((0.66, 0.54, 0.44, 0.32, 0.22)):
        create_cylinder(f"NP_ColR_{i}", 0.052, 0.046, h, 6, (0.11 + i * 0.068, 0.10 - (i % 2) * 0.045, zb + h * 0.5), mat=granite_uniform, parent=core)

    # KHE HỞ NGHINH PHONG CÓ TẤM PHÙ ĐIÊU ĐẮP NỔI TRONG LÒNG KHE GIÓ (không chỉ box đèn trơn!)
    for sx in (-0.054, 0.054):
        create_crisp_box(f"GapWall_{sx:.3f}", (0.014, 0.12, 0.60), (sx, 0.10, zb + 0.31), mat=granite_uniform, parent=core)
        for ri in range(5):
            create_crisp_box(f"ReliefBand_{sx:.3f}_{ri}", (0.018, 0.088, 0.058), (sx * 0.88, 0.10, zb + 0.10 + ri * 0.11), mat=relief_gold, parent=core)
    return S.finish("dak_lak_l2")


# ===========================================================================
# 47. PHÚ THỌ L3 — Đền Hùng (Tách riêng Cổng Đền và Đền Thượng/Lăng Vua Hùng rõ khối)
# ===========================================================================
def build_phu_tho_l3():
    m, core, env = S.begin("phu_tho_l3")
    cream_plaster = S.mat9("dh_wall", (0.86, 0.83, 0.74), 0.82)
    carved_stone = S.tex9("dh_stone", "tex_vt_san", 0.82)
    dark_roof = S.tex9("dh_lang_roof", "tex_mai_ngoi_sam", 0.82)
    orn_relief = S.tex9("dh_relief", "tex_vt_trang_tri", 0.72)
    couplet_black = S.tex9("dh_bia", "tex_bia_khac", 0.84)
    plaque_dark = S.mat9("dh_black", (0.12, 0.13, 0.14), 0.80)

    create_crisp_box("HillFloor", (1.60, 1.30, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_sculpted_rock_mound("NghiaLinhSlope", 0.70, 0.40, 0.24, subdivisions=16, noise_amp=0.06, seed=1071, location=(0.06, 0.24, 0.036), mat=m["leaf_moss"], parent=env, flat_top_ratio=0.58)
    for k, (tx, ty) in enumerate(((-0.62, 0.36), (0.62, 0.36), (-0.62, -0.10), (0.62, -0.22))):
        create_pine_tree_hd(f"DH_Pine_{k}", height=0.26, crown_r=0.095, location=(tx, ty, 0.040), mat_trunk=m["wood_dark"], mat_leaf=m["leaf"], parent=env, seed=1073 + k)

    # TÁCH RÕ HAI CỤM LỆCH TRỤC ĐỂ KHÔNG CHỒNG LẤP:
    # 1) Cổng Đền Hùng phía TRƯỚC TRÁI (-0.32, -0.34)
    gx, gy, zg = -0.32, -0.34, 0.040
    create_crisp_box("GatePad", (0.56, 0.30, 0.044), (gx, gy, zg + 0.022), mat=m["stone"], parent=core)
    _wall_with_arch_hole("DenHungGate", 0.48, 0.12, 0.22, 0.18, 0.16, (gx, gy, zg + 0.044), cream_plaster, carved_stone, core, arch_segs=8)
    S.temple_roof("GateRoof1", 0.56, 0.22, zg + 0.255, zg + 0.345, 0.18, (m["roof_aged"], carved_stone, m["wood_dark"]), core, loc=(gx, gy), nu=6, nv=3, sag=0.45, upturn=0.032, horn=0.024)
    create_crisp_box("GateUpper", (0.28, 0.11, 0.095), (gx, gy, zg + 0.365), mat=cream_plaster, parent=core)
    S.temple_roof("GateRoof2", 0.38, 0.20, zg + 0.405, zg + 0.485, 0.12, (m["roof_aged"], carved_stone, m["wood_dark"]), core, loc=(gx, gy), nu=6, nv=3, sag=0.45, upturn=0.030, horn=0.024)

    # 2) Lối bậc thang dẫn xéo lên ĐỀN THƯỢNG & LĂNG VUA HÙNG phía SAU PHẢI (0.16, 0.26)
    create_stepped_stairs("PilgrimStairs", 0.24, 0.38, 0.18, steps=8, location=(-0.05, -0.02, 0.064), mat_step=carved_stone, with_walls=True, parent=core)
    dx, dy, zd = 0.16, 0.26, 0.248
    create_crisp_box("DenThuongPlaza", (0.76, 0.52, 0.040), (dx, dy, zd + 0.020), mat=carved_stone, parent=core)
    zp = zd + 0.040
    S.railing("LangRailF", [(dx - 0.35, dy - 0.23, zp), (dx + 0.35, dy - 0.23, zp)], 0.046, carved_stone, core, step=0.065, w=0.007, mids=1)

    # LĂNG VUA HÙNG chạm khắc hoa văn đá, câu đối đen, hoành phi 4 mặt & mái ngói đá xám sẫm nổi bật (bám ref_01)
    lx, ly = dx - 0.14, dy + 0.02
    create_crisp_box("LangPlinth", (0.33, 0.33, 0.024), (lx, ly, zp + 0.012), mat=m["stone_dark"], parent=core)
    zl = zp + 0.024
    # Thân Lăng rỗng 4 cửa vòm + trụ góc đá nổi & câu đối nền đen 2 bên cửa
    for sx in (-1, 1):
        for sy in (-1, 1):
            create_crisp_box(f"LangCornerPil_{sx}_{sy}", (0.058, 0.058, 0.22), (lx + sx * 0.115, ly + sy * 0.115, zl + 0.11), mat=carved_stone, parent=core)
            create_crisp_box(f"LangCouplet_{sx}_{sy}", (0.022, 0.064, 0.165), (lx + sx * 0.115, ly + sy * 0.115, zl + 0.11), mat=plaque_dark, parent=core)
    for side in range(4):
        yaw = side * math.pi * 0.5
        rx_s = math.sin(yaw) * 0.125
        ry_s = -math.cos(yaw) * 0.125
        _wall_with_arch_hole(f"LangArchWall_{side}", 0.22, 0.040, 0.22, 0.105, 0.145, (lx + rx_s, ly + ry_s, zl), carved_stone, m["stone_dark"], core, yaw=yaw, arch_segs=8)
        # Mảng phù điêu chạm rồng/hoa văn phía trên mỗi cửa vòm (bám ref_01!)
        create_crisp_box(f"LangArchRelief_{side}", (0.14, 0.012, 0.046), (lx + math.sin(yaw) * 0.147, ly - math.cos(yaw) * 0.147, zl + 0.185), rotation=(0, 0, yaw), mat=orn_relief, parent=core)
        # Bảng câu đối mặt ngoài trụ bên phải & trái
        for off in (-0.095, 0.095):
            cx_d = lx + math.cos(yaw) * off + math.sin(yaw) * 0.147
            cy_d = ly + math.sin(yaw) * off - math.cos(yaw) * 0.147
            create_uv_box(f"LangSidePoem_{side}_{off:.2f}", (0.022, 0.008, 0.155), (cx_d, cy_d, zl + 0.10), rotation=(0, 0, yaw), mat=couplet_black, parent=core)
    create_crisp_box("LangInnerShadow", (0.16, 0.16, 0.12), (lx, ly, zl + 0.06), mat=m["dark_void"], parent=core)
    create_crisp_box("LangTombCenter", (0.09, 0.09, 0.075), (lx, ly, zl + 0.042), mat=m["bronze"], parent=core)

    S.temple_roof("LangRoof1", 0.36, 0.36, zl + 0.215, zl + 0.295, 0.08, (dark_roof, carved_stone, m["stone"]), core, loc=(lx, ly), v_gable=0.68, nu=6, nv=3, sag=0.45, upturn=0.036, horn=0.028)
    create_crisp_box("LangUpper", (0.18, 0.18, 0.085), (lx, ly, zl + 0.312), mat=carved_stone, parent=core)
    # 4 tấm hoành phi "Hùng Vương Lăng" trên 4 mặt cổ lầu tầng 2
    for side in range(4):
        yaw = side * math.pi * 0.5
        create_uv_box(f"LangTopPlaque_{side}", (0.12, 0.010, 0.048), (lx + math.sin(yaw) * 0.094, ly - math.cos(yaw) * 0.094, zl + 0.320), rotation=(0, 0, yaw), mat=couplet_black, parent=core)
    S.temple_roof("LangRoof2", 0.26, 0.26, zl + 0.352, zl + 0.440, 0.04, (dark_roof, carved_stone, m["stone"]), core, loc=(lx, ly), v_gable=0.75, nu=5, nv=2, sag=0.48, upturn=0.036, horn=0.028)

    # Đền Thượng kề bên phải sân (+0.20)
    create_crisp_box("DenThuongHall", (0.34, 0.24, 0.16), (dx + 0.20, dy + 0.06, zp + 0.08), mat=cream_plaster, parent=core)
    S.temple_roof("DenThuongRoof", 0.42, 0.30, zp + 0.155, zp + 0.255, 0.14, (m["roof_aged"], carved_stone, m["wood_dark"]), core, loc=(dx + 0.20, dy + 0.06), nu=6, nv=3, sag=0.45, upturn=0.032, horn=0.024)
    S.world_uv(carved_stone, dark_roof, k=4.0)
    return S.finish("phu_tho_l3", keep={"tex_bia_khac": 192, "tex_vt_trang_tri": 256, "tex_vt_san": 192, "tex_mai_ngoi_sam": 192})


# ===========================================================================
# 48. HUẾ L1 — Cầu Trường Tiền (Hạ vòm còn 1/2, sơn bạc sáng)
# ===========================================================================
def build_hue_l1():
    m, core, env = S.begin("hue_l1")
    silver_paint = S.mat9("tt_silver", (0.84, 0.87, 0.91), 0.26, metal=0.68)
    huong_water = S.mat9("tt_water", (0.12, 0.40, 0.42), 0.14, metal=0.06)

    create_crisp_box("HuongRiver", (1.56, 1.24, 0.044), (0, 0, 0.022), mat=huong_water, parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"Bank_{sx}", (0.20, 1.24, 0.092), (sx * 0.68, 0, 0.046), mat=m["grass"], parent=env)
        S.bushy_tree(f"HR_Tree_{sx}", 0.20, 0.095, (sx * 0.68, 0.36, 0.092), m, env, seed=1081 + sx, leaf=m.get("poinciana_red") or m["leaf"])
    _build_curved_boat("HuongSampan", -0.18, -0.36, 0.046, 0.34, 0.088, 0.042, math.radians(18), m["wood_dark"], m["gold"], silver_paint, env, has_cabin=True)

    # 6 nhịp vòm thép SƠN BẠC SÁNG & HẠ VÒM CÒN MỘT NỬA (arch_h = 0.082 thay vì 0.155!)
    span_total = 1.28
    spans = 6
    sw = span_total / spans
    create_crisp_box("Deck", (1.36, 0.24, 0.026), (0, 0, 0.148), mat=m["stone"], parent=core)
    for si in range(spans + 1):
        px = -span_total * 0.5 + si * sw
        create_crisp_box(f"Pier_{si}", (0.040, 0.26, 0.125), (px, 0, 0.072), mat=silver_paint, parent=core)
    arch_segs_list = []
    for si in range(spans):
        cx = -span_total * 0.5 + (si + 0.5) * sw
        for sy in (-0.105, 0.105):
            segs = 6
            pts = [(cx + (-1 + 2 * k / segs) * sw * 0.46, sy, 0.160 + 0.082 * (1.0 - (-1 + 2 * k / segs) ** 2)) for k in range(segs + 1)]
            arch_segs_list.extend(list(zip(pts, pts[1:])))
            for pk in pts[1:-1]:
                arch_segs_list.append(((pk[0], sy, 0.160), pk))
    S.bars("TT_SilverTrusses", arch_segs_list, 0.010, silver_paint, core)
    return S.finish("hue_l1")


ARCH_M2_SCENES = {
    "lao_cai_l1": build_lao_cai_l1,
    "tay_ninh_l2": build_tay_ninh_l2,
    "da_nang_l2": build_da_nang_l2,
    "hue_l2": build_hue_l2,
    "tp_hcm_l3": build_tp_hcm_l3,
    "khanh_hoa_l3": build_khanh_hoa_l3,
    "khanh_hoa_l1": build_khanh_hoa_l1,
    "lam_dong_l1": build_lam_dong_l1,
    "tay_ninh_l1": build_tay_ninh_l1,
    "tuyen_quang_l1": build_tuyen_quang_l1,
    "quang_tri_l1": build_quang_tri_l1,
    "nghe_an_l1": build_nghe_an_l1,
    "gia_lai_l3": build_gia_lai_l3,
    "phu_tho_l1": build_phu_tho_l1,
    "quang_ngai_l2": build_quang_ngai_l2,
    "ninh_binh_l2": build_ninh_binh_l2,
    "dak_lak_l2": build_dak_lak_l2,
    "phu_tho_l3": build_phu_tho_l3,
    "hue_l1": build_hue_l1,
}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for lid in (args or ARCH_M2_SCENES):
        ARCH_M2_SCENES[lid]()
