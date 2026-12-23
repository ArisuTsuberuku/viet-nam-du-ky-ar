"""
Dựng mới 7 công trình biểu tượng Nhóm 1 (Mức 1, RV-045) bám sát ảnh thật đã kiểm chứng:
  1. ha_noi_l2      — Khuê Văn Các & Giếng Thiên Quang
  2. hue_l3         — Ngọ Môn & Lầu Ngũ Phụng (Đại Nội Huế)
  3. khanh_hoa_l2   — Tháp Trầm Hương (Nha Trang)
  4. lam_dong_l3    — Quảng trường Lâm Viên (Hoa Dã Quỳ & Nụ Atisô, Đà Lạt)
  5. hai_phong_l1   — Nhà hát lớn Hải Phòng
  6. quang_ngai_l1  — Nhà thờ gỗ Kon Tum
  7. bac_ninh_l2    — Tháp Hòa Phong & Tiền Đường Chùa Dâu (Bắc Ninh)

Tái sử dụng trọn bộ tiện ích từ build_statue_scenes.py:
begin / finish / loft / rect / ngon / quads / curved_roof / temple_roof / arcade /
sweep / ring_wall / bars / railing / blob / topiary / lamp / flag_pole / bush / bushy_tree / create_palm.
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
import bmesh  # noqa: E402
from mathutils import Matrix, Vector

from kitbash_vn_arch import create_crisp_box, create_stepped_stairs, create_uv_box, create_waving_flag
from kitbash_vn_hd_extra import create_b2_tree, create_pine_tree_hd
from kitbash_vn_highdetail import create_sculpted_wave_sea
from lib_diorama import create_cylinder, create_empty, link_to_parent

import build_statue_scenes as S


def _wall_with_arch_hole(name, w, d, h, hole_w, hole_h, loc, mat_wall, mat_trim, parent, yaw=0.0, arch_segs=8, arch_shape="round"):
    """Tạo tường có ô vòm rỗng xuyên suốt (không bị che phẳng)."""
    hw = w / 2.0
    hr = hole_w / 2.0
    spring = max(0.01, hole_h - (hr * 1.15 if arch_shape == "pointed" else hr))
    pts = []
    if arch_shape == "rect":
        pts = [(-hr, 0.0), (-hr, hole_h), (hr, hole_h), (hr, 0.0)]
    elif arch_shape == "pointed":
        for i in range(arch_segs + 1):
            t = i / arch_segs
            if t <= 0.5:
                u = t * 2.0
                x = -hr * (1.0 - u)
                z = spring + (hole_h - spring) * math.sin(u * math.pi * 0.5)
            else:
                u = (t - 0.5) * 2.0
                x = hr * u
                z = spring + (hole_h - spring) * math.cos(u * math.pi * 0.5)
            pts.append((x, z))
    else:
        for i in range(arch_segs + 1):
            a = math.pi * (1.0 - i / arch_segs)
            pts.append((hr * math.cos(a), spring + hr * math.sin(a)))

    # dùng các dải quad sạch để tránh lỗi EAR_CLIP khi đáy tiếp xúc
    hd = d / 2.0
    # 2 trụ bên
    for sx, x0, x1 in ((-1, -hw, -hr), (1, hr, hw)):
        S.create_crisp_box(f"{name}_Pillar_{sx}", (x1 - x0, d, h), (loc[0] + math.cos(yaw) * (x0 + x1) / 2, loc[1] + math.sin(yaw) * (x0 + x1) / 2, loc[2] + h / 2), rotation=(0, 0, yaw), mat=mat_wall, parent=parent)
    # phần trên cửa
    faces = []
    c, s_ = math.cos(yaw), math.sin(yaw)
    Q = lambda x, y, z: (loc[0] + c * x - s_ * y, loc[1] + s_ * x + c * y, loc[2] + z)
    for k in range(len(pts) - 1):
        p0, p1 = pts[k], pts[k + 1]
        # mặt trước, mặt sau, mặt gầm vòm
        faces.append(([Q(p0[0], -hd, p0[1]), Q(p1[0], -hd, p1[1]), Q(p1[0], -hd, h), Q(p0[0], -hd, h)], [(0, 0), (1, 0), (1, 1), (0, 1)]))
        faces.append(([Q(p1[0], hd, p1[1]), Q(p0[0], hd, p0[1]), Q(p0[0], hd, h), Q(p1[0], hd, h)], [(0, 0), (1, 0), (1, 1), (0, 1)]))
        faces.append(([Q(p0[0], hd, p0[1]), Q(p1[0], hd, p1[1]), Q(p1[0], -hd, p1[1]), Q(p0[0], -hd, p0[1])], None))
    # nắp đỉnh đoạn giữa
    faces.append(([Q(-hr, -hd, h), Q(hr, -hd, h), Q(hr, hd, h), Q(-hr, hd, h)], None))
    S.quads(f"{name}_Top", faces, mat_wall, parent)
    if mat_trim is not None:
        # gờ viền mặt trước quanh vòm
        tr = []
        t_out = 0.008
        for k in range(len(pts) - 1):
            p0, p1 = pts[k], pts[k + 1]
            d0 = Vector((p0[0], p0[1] - spring * 0.5)).normalized() * t_out
            d1 = Vector((p1[0], p1[1] - spring * 0.5)).normalized() * t_out
            tr.append(([Q(p0[0], -hd - 0.002, p0[1]), Q(p1[0], -hd - 0.002, p1[1]), Q(p1[0] + d1.x, -hd - 0.002, p1[1] + d1.y), Q(p0[0] + d0.x, -hd - 0.002, p0[1] + d0.y)], None))
        S.quads(f"{name}_Trim", tr, mat_trim, parent)


# ===========================================================================
# 1. HÀ NỘI L2 — Khuê Văn Các & Giếng Thiên Quang
# Số đo grid (927x1280): H/W ≈ 1.45 | 4 trụ trắng đứng thẳng, 2 tầng gác gỗ son,
# 4 cửa sổ tròn 8 nan rỗng xuyên thấu, 2 tầng 8 mái ngói nâu xám cổ, phía sau là Giếng Thiên Quang.
# ===========================================================================
def build_ha_noi_l2():
    m, core, env = S.begin("ha_noi_l2")
    tru_mat = S.tex9("kvc_tru", "tex_kvc_tru", 0.78)
    bien_mat = S.tex9("kvc_bien", "tex_kvc_bien", 0.42)
    caudoi_mat = S.tex9("kvc_caudoi", "tex_kvc_caudoi", 0.45)
    ngoi_mat = S.tex9("kvc_ngoi", "tex_kvc_ngoi", 0.82)
    brick_old = S.mat9("kvc_brick_wall", (0.34, 0.22, 0.16), 0.90)
    red_lac = S.mat9("kvc_red", (0.42, 0.045, 0.032), 0.46)
    gold_lac = S.mat9("kvc_gold", (0.76, 0.56, 0.16), 0.36, 0.30)
    white_lime = S.mat9("kvc_white", (0.78, 0.76, 0.70), 0.82)
    ridge_gray = S.mat9("kvc_ridge", (0.48, 0.47, 0.44), 0.78)
    under_wood = S.mat9("kvc_under", (0.14, 0.04, 0.028), 0.82)
    jade_water = S.mat9("kvc_water", (0.045, 0.175, 0.135), 0.12)
    kvc_grass = S.mat9("kvc_grass", (0.14, 0.34, 0.11), 0.92)
    kvc_leaf = S.mat9("kvc_leaf", (0.09, 0.28, 0.08), 0.85)

    # --- Nền sân gạch cổ + thảm cỏ + Giếng Thiên Quang phía sau (y = +0.16..+0.56) ---
    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=kvc_grass, parent=env)
    create_crisp_box("FrontWalk", (0.32, 0.60, 0.008), (0, -0.32, 0.044), mat=m["lat_da"], parent=env, uv_scale=(1.2, 2.2))
    create_crisp_box("RearPlaza", (1.44, 0.62, 0.008), (0, 0.26, 0.044), mat=m["lat_da"], parent=env, uv_scale=(3.2, 1.6))
    for s in (-1, 1):
        create_crisp_box(f"Hedge_{s}", (0.075, 0.40, 0.045), (s * 0.20, -0.40, 0.062), mat=m["hedge"], parent=env)
        # Đèn đá cổ dọc lối đi (ảnh ref_01)
        create_cylinder(f"Lantern_{s}_P", 0.018, 0.013, 0.075, 6, (s * 0.27, -0.46, 0.078), mat=m["stone"], parent=env, bevel=0.0)
        create_cylinder(f"Lantern_{s}_C", 0.032, 0.004, 0.026, 4, (s * 0.27, -0.46, 0.128), rotation=(0, 0, math.pi / 4), mat=m["stone_dark"], parent=env, bevel=0.0)
        # Tường gạch cổ nối ngang 2 bên Khuê Văn Các (ảnh ref_04)
        create_crisp_box(f"BrickWall_{s}", (0.48, 0.042, 0.155), (s * 0.52, -0.06, 0.118), mat=brick_old, parent=env)
        create_crisp_box(f"BrickWallCap_{s}", (0.49, 0.052, 0.014), (s * 0.52, -0.06, 0.200), mat=ridge_gray, parent=env)
        create_b2_tree(f"Tree_{s}", 0.30, 0.145, (s * 0.60, -0.34, 0.04), m["wood_dark"], kvc_leaf, parent=env, seed=19 + s)
        create_b2_tree(f"TreeB_{s}", 0.23, 0.105, (s * 0.64, -0.17, 0.04), m["wood_dark"], kvc_leaf, parent=env, seed=37 + s)
    # Cổng vòm nhỏ trên tường gạch bên phải (ảnh ref_04)
    _wall_with_arch_hole("SideArchGate", 0.13, 0.052, 0.17, 0.068, 0.115, (0.48, -0.06, 0.04), white_lime, ridge_gray, env, arch_segs=6)

    # Giếng Thiên Quang (ao vuông nước xanh ngọc + lan can gạch hoa trắng bao 4 cạnh)
    wy, wx_h, wy_h = 0.34, 0.36, 0.20
    create_crisp_box("WellRim", (wx_h * 2 + 0.05, wy_h * 2 + 0.05, 0.018), (0, wy, 0.053), mat=m["stone"], parent=env)
    create_crisp_box("WellWater", (wx_h * 2, wy_h * 2, 0.012), (0, wy, 0.059), mat=jade_water, parent=env)
    well_pts = [(-wx_h, wy - wy_h), (wx_h, wy - wy_h), (wx_h, wy + wy_h), (-wx_h, wy + wy_h)]
    S.railing("WellRail", [(x, y, 0.062) for x, y in well_pts], 0.048, white_lime, env, step=0.14, w=0.009, mids=1, closed=True)
    for k, (px, py) in enumerate(well_pts + [(0, wy - wy_h), (0, wy + wy_h), (-wx_h, wy), (wx_h, wy)]):
        create_crisp_box(f"WellPost_{k}", (0.024, 0.024, 0.064), (px, py, 0.094), mat=white_lime, parent=env)
        S.urn(f"WellCap_{k}", px, py, 0.126, 0.018, white_lime, env)

    # --- Khuê Văn Các (CORE_MAIN) đặt tại (0, -0.18) ---
    kx, ky = 0.0, -0.18
    # Bệ đá 2 cấp + tam cấp trước/sau
    create_crisp_box("Plinth1", (0.56, 0.56, 0.028), (kx, ky, 0.054), mat=m["stone"], parent=core)
    create_crisp_box("Plinth2", (0.49, 0.49, 0.026), (kx, ky, 0.081), mat=m["stone"], parent=core)
    create_stepped_stairs("StairsFront", 0.22, 0.065, 0.054, steps=3, location=(kx, ky - 0.30, 0.040), mat_step=m["stone"], with_walls=True, with_posts=False, parent=core)
    create_stepped_stairs("StairsRear", 0.22, 0.065, 0.054, steps=3, location=(kx, ky + 0.30, 0.040), rotation=(0, 0, math.pi), mat_step=m["stone"], with_walls=True, with_posts=False, parent=core)

    # 4 trụ gạch vôi trắng đứng thẳng (tex_kvc_tru.png)
    pz0, ph = 0.094, 0.305
    po = 0.165
    for i, sx in enumerate((-po, po)):
        for j, sy in enumerate((-po, po)):
            create_crisp_box(f"PillarBase_{i}_{j}", (0.102, 0.102, 0.022), (kx + sx, ky + sy, pz0 + 0.011), mat=m["stone"], parent=core)
            create_uv_box(f"Pillar_{i}_{j}", (0.084, 0.084, ph), (kx + sx, ky + sy, pz0 + 0.020 + ph / 2), mat=tru_mat, parent=core, uv_scale=(1.0, 1.0))

    # Hệ xà ngang, diềm chạm đỏ và sàn gác tầng 2
    z_beam = pz0 + ph + 0.020
    for s in (-1, 1):
        create_crisp_box(f"BeamX_{s}", (0.40, 0.032, 0.028), (kx, ky + s * po, z_beam - 0.008), mat=red_lac, parent=core)
        create_crisp_box(f"BeamY_{s}", (0.032, 0.40, 0.028), (kx + s * po, ky, z_beam - 0.008), mat=red_lac, parent=core)
    z_deck = z_beam + 0.018
    create_crisp_box("UpperApron", (0.47, 0.47, 0.028), (kx, ky, z_deck - 0.008), mat=red_lac, parent=core)
    create_crisp_box("UpperDeck", (0.50, 0.50, 0.016), (kx, ky, z_deck + 0.012), mat=red_lac, parent=core)
    # Lan can con tiện sơn son chạy 4 mặt tầng 2
    z_rail = z_deck + 0.020
    rl = 0.232
    S.railing("PavRail", [(kx - rl, ky - rl, z_rail), (kx + rl, ky - rl, z_rail), (kx + rl, ky + rl, z_rail), (kx - rl, ky + rl, z_rail)], 0.056, red_lac, core, step=0.028, w=0.0055, mids=1, closed=True)

    # Tầng 2: Gác gỗ + 4 cửa sổ tròn thủng xuyên thấu có 8 nan tỏa sao Khuê + hoành phi + câu đối
    z_pav = z_rail
    hpav = 0.205
    pw = 0.165
    for i, sx in enumerate((-pw, pw)):
        for j, sy in enumerate((-pw, pw)):
            create_cylinder(f"UpperCol_{i}_{j}", 0.015, 0.013, hpav, 8, (kx + sx, ky + sy, z_pav + hpav / 2), mat=red_lac, parent=core, bevel=0.0)

    # Tạo 4 bức tường gác có lỗ tròn xuyên thấu thật (không bị đặc!)
    rad = 0.072
    yc_w = z_pav + 0.098
    for side_idx, (wx, wy_, yaw) in enumerate(((kx, ky - pw, 0.0), (kx, ky + pw, math.pi), (kx - pw, ky, math.pi / 2), (kx + pw, ky, -math.pi / 2))):
        c, s_ = math.cos(yaw), math.sin(yaw)
        Q = lambda u, v, z: (wx + c * u - s_ * v, wy_ + s_ * u + c * v, z)
        # 4 mảnh tường ghép quanh hình tròn rỗng
        n_seg = 12
        th = 0.012
        ring_f = []
        hw_w = pw
        for k in range(n_seg):
            a0, a1 = 2 * math.pi * k / n_seg, 2 * math.pi * (k + 1) / n_seg
            x0, z0 = rad * math.cos(a0), yc_w + rad * math.sin(a0)
            x1, z1 = rad * math.cos(a1), yc_w + rad * math.sin(a1)
            # chiếu ra viền khung chữ nhật (-hw_w..hw_w, z_pav..z_pav+hpav)
            ox0 = max(-hw_w, min(hw_w, hw_w * math.cos(a0) * 1.5))
            oz0 = max(z_pav, min(z_pav + hpav, yc_w + (hpav / 2) * math.sin(a0) * 1.5))
            ox1 = max(-hw_w, min(hw_w, hw_w * math.cos(a1) * 1.5))
            oz1 = max(z_pav, min(z_pav + hpav, yc_w + (hpav / 2) * math.sin(a1) * 1.5))
            ring_f.append(([Q(x0, -th, z0), Q(x1, -th, z1), Q(ox1, -th, oz1), Q(ox0, -th, oz0)], None))
            ring_f.append(([Q(x1, th, z1), Q(x0, th, z0), Q(ox0, th, oz0), Q(ox1, th, oz1)], None))
            ring_f.append(([Q(x0, th, z0), Q(x1, th, z1), Q(x1, -th, z1), Q(x0, -th, z0)], None))
        S.quads(f"WinWall_{side_idx}", ring_f, red_lac, core)
        # Vành tròn & 8 nan tỏa sao Khuê
        for k in range(8):
            a = k * math.pi / 4.0
            p_in = Q(rad * 0.42 * math.cos(a), 0.0, yc_w + rad * 0.42 * math.sin(a))
            p_out = Q(rad * 0.98 * math.cos(a), 0.0, yc_w + rad * 0.98 * math.sin(a))
            S.bars(f"Spoke_{side_idx}_{k}", [(p_in, p_out)], 0.0085, gold_lac if k % 2 == 0 else red_lac, core)
        # Vòng tròn trong nhỏ & ngoài
        ring_segs = [(Q(rad * 0.42 * math.cos(2 * math.pi * q / 12), 0.0, yc_w + rad * 0.42 * math.sin(2 * math.pi * q / 12)), Q(rad * 0.42 * math.cos(2 * math.pi * (q + 1) / 12), 0.0, yc_w + rad * 0.42 * math.sin(2 * math.pi * (q + 1) / 12))) for q in range(12)]
        S.bars(f"InnerSun_{side_idx}", ring_segs, 0.008, gold_lac, core)
        # Câu đối hai bên cửa tròn mặt trước/sau
        if side_idx in (0, 1):
            for sx in (-0.118, 0.118):
                create_uv_box(f"CauDoi_{side_idx}_{sx:.2f}", (0.028, 0.006, 0.125), Q(sx, -0.016, yc_w), rotation=(0, 0, yaw), mat=caudoi_mat, parent=core)
    # Bức hoành phi "KHUÊ VĂN CÁC" dưới mái tầng dưới mặt trước & sau
    create_uv_box("HoanhPhi_F", (0.195, 0.010, 0.048), (kx, ky - pw - 0.024, z_pav + hpav - 0.026), mat=bien_mat, parent=core)
    create_uv_box("HoanhPhi_B", (0.195, 0.010, 0.048), (kx, ky + pw + 0.024, z_pav + hpav - 0.026), rotation=(0, 0, math.pi), mat=bien_mat, parent=core)

    # 2 tầng 8 mái ngói nâu xám cổ (curved_roof + temple_roof)
    z_e1 = z_pav + hpav - 0.006
    S.curved_roof("Mai1", S.rect(0.62, 0.62, kx, ky), S.rect(0.32, 0.32, kx, ky), z_e1, z_e1 + 0.088, 0.032, (ngoi_mat, ridge_gray, under_wood), core, nu=4, nv=2, soffit=0.007, hip=0.008, horn=0.024, tile=14.0)
    create_crisp_box("CoDiem", (0.31, 0.31, 0.048), (kx, ky, z_e1 + 0.095), mat=red_lac, parent=core)
    z_e2 = z_e1 + 0.112
    S.temple_roof("Mai2", 0.48, 0.48, z_e2, z_e2 + 0.132, 0.128, (ngoi_mat, ridge_gray, under_wood), core, (kx, ky), v_gable=0.50, upturn=0.036, nu=6, nv=3, sag=0.50, hip=0.009, horn=0.030, tile=14.0, finial=0.032)
    # Vòng mặt trời rỗng trên đỉnh bờ nóc
    sun_pts = [(kx + 0.024 * math.cos(2 * math.pi * k / 10), ky, z_e2 + 0.156 + 0.024 * math.sin(2 * math.pi * k / 10)) for k in range(10)]
    S.bars("SunCrest", [(sun_pts[k], sun_pts[(k + 1) % 10]) for k in range(10)], 0.0065, ridge_gray, core)
    return S.finish("ha_noi_l2", keep={"tex_kvc_bien": 256, "tex_kvc_tru": 384, "tex_kvc_ngoi": 256})


# ===========================================================================
# 2. HUẾ L3 — Ngọ Môn & Lầu Ngũ Phụng (Đại Nội Huế)
# Số đo grid (1280x720): Đài chữ U rộng 1.36m, cao 0.175m (2 cánh nhô 30% mỗi bên),
# 3 cửa chữ nhật tường đá xám giữa + 2 cửa vòm 2 cánh trong + Lầu Ngũ Phụng 2 tầng
# hàng cột son mở, mái giữa Hoàng Lưu Ly vàng ấm, 2 bên & 2 cánh Thanh Lưu Ly xanh lục.
# ===========================================================================
def build_hue_l3():
    m, core, env = S.begin("hue_l3")
    da_vo = S.tex9("nm_da", "tex_nm_da", 0.88)
    da_xam = S.tex9("nm_da_xam", "tex_nm_da_xam", 0.86)
    ngoi_vang = S.tex9("nm_ngoi_vang", "tex_nm_ngoi_vang", 0.36, 0.08)
    ngoi_xanh = S.tex9("nm_ngoi_xanh", "tex_nm_ngoi_xanh", 0.36, 0.08)
    bien_mat = m["plq_ngo_mon"]
    red_lac = S.mat9("nm_red", (0.44, 0.055, 0.040), 0.55)
    dark_wood = S.mat9("nm_dark_wood", (0.12, 0.045, 0.032), 0.80)
    stone_trim = S.mat9("nm_trim", (0.62, 0.60, 0.55), 0.78)
    gold_door = S.mat9("nm_gold_door", (0.64, 0.44, 0.12), 0.45, 0.35)
    ridge_w = S.mat9("nm_ridge", (0.72, 0.70, 0.66), 0.72)
    moat_water = S.mat9("nm_moat", (0.045, 0.165, 0.145), 0.12)

    # --- Sân, Hồ Kim Thủy phía trước, Cầu Trung Đạo ---
    create_crisp_box("Courtyard", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["ashlar"], parent=env)
    create_sculpted_wave_sea("KimThuyMoat", 1.54, 0.25, thickness=0.036, seg_x=20, seg_y=6, amp=0.003, location=(0, -0.47, 0.010), mat=moat_water, parent=env)
    for lx in (-0.54, -0.34, 0.34, 0.54):
        create_cylinder(f"LotusPad_{lx:.2f}", 0.028, 0.028, 0.006, 7, (lx, -0.47, 0.046), mat=m["leaf_moss"], parent=env, bevel=0.0)
    for sx in (-1, 1):
        create_b2_tree(f"Tree_{sx}", 0.21, 0.095, (sx * 0.65, 0.48, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=41 + sx)
        create_b2_tree(f"TreeF_{sx}", 0.16, 0.075, (sx * 0.67, -0.36, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=53 + sx)

    # Cầu Trung Đạo đá bắc qua hồ (lan can con tiện thoáng)
    create_crisp_box("Bridge", (0.24, 0.30, 0.024), (0, -0.46, 0.048), mat=stone_trim, parent=core)
    for sx in (-1, 1):
        S.railing(f"BridgeRail_{sx}", [(sx * 0.112, -0.59, 0.060), (sx * 0.112, -0.32, 0.060)], 0.036, stone_trim, core, step=0.045, w=0.008, mids=1)
        for py_b in (-0.59, -0.32):
            create_crisp_box(f"BridgePost_{sx}_{py_b:.2f}", (0.022, 0.022, 0.044), (sx * 0.112, py_b, 0.082), mat=stone_trim, parent=core)

    # --- Đài Ngọ Môn hình chữ U (z = 0.040..0.220) ---
    z0, zh = 0.040, 0.180
    zt = z0 + zh
    # Thân giữa có 3 cửa chữ nhật xuyên vào sâu (tường đá xám thanh) + 3 cổng mặt sau
    create_crisp_box("CenterBacking", (0.64, 0.18, zh), (0, 0.23, z0 + zh / 2), mat=da_xam, parent=core, uv_scale=(2.4, 1.0))
    # 3 cửa thật ở mặt tiền giữa (y = 0.06..0.14): cửa giữa rộng cao hơn
    for idx, (cx, cw, ch) in enumerate(((-0.155, 0.074, 0.112), (0.0, 0.098, 0.132), (0.155, 0.074, 0.112))):
        _wall_with_arch_hole(f"CenterGate_{idx}", 0.20, 0.09, zh, cw, ch, (cx, 0.095, z0), da_xam, stone_trim, core, arch_shape="rect")
        # cánh cửa gỗ vàng/đỏ thụt sâu
        create_crisp_box(f"Door_{idx}", (cw * 0.92, 0.012, ch * 0.95), (cx, 0.135, z0 + ch * 0.48), mat=gold_door if idx == 1 else red_lac, parent=core)
        # cổng thông ra mặt sau (khu Đại Nội)
        create_crisp_box(f"RearFrame_{idx}", (cw + 0.026, 0.016, ch + 0.016), (cx, 0.322, z0 + (ch + 0.016) * 0.5), mat=stone_trim, parent=core)
        create_crisp_box(f"RearDoor_{idx}", (cw * 0.90, 0.018, ch * 0.94), (cx, 0.324, z0 + ch * 0.48), mat=gold_door if idx == 1 else red_lac, parent=core)
    # 2 trụ đá che khoảng trống giữa các ô 0.20
    for sx in (-0.30, 0.30):
        create_crisp_box(f"CenterEdge_{sx:.2f}", (0.08, 0.09, zh), (sx, 0.095, z0 + zh / 2), mat=da_xam, parent=core)
    create_crisp_box("CenterDeck", (0.68, 0.28, 0.014), (0, 0.19, zt - 0.005), mat=stone_trim, parent=core)

    # 2 cánh chữ U nhô về phía trước (tường gạch vồ nâu xám dốc nhẹ + cửa vòm Tả/Hữu Dịch Môn + oculus tròn mặt trước)
    for sx in (-1, 1):
        wx, wy0, wy1 = sx * 0.50, -0.28, 0.33
        S.loft(f"WingBase_{sx}", [(z0, [(wx - 0.175, wy0), (wx + 0.175, wy0), (wx + 0.175, wy1), (wx - 0.175, wy1)]), (zt, [(wx - 0.155, wy0 + 0.020), (wx + 0.155, wy0 + 0.020), (wx + 0.155, wy1 - 0.015), (wx - 0.155, wy1 - 0.015)])], da_vo, core)
        create_crisp_box(f"WingDeck_{sx}", (0.31, 0.57, 0.014), (wx, (wy0 + wy1) / 2, zt - 0.005), mat=stone_trim, parent=core)
        # Cửa vòm Tả/Hữu Dịch Môn ở mặt trong của 2 cánh
        _wall_with_arch_hole(f"SideWingPortal_{sx}", 0.18, 0.036, zh * 0.92, 0.078, 0.115, (sx * 0.335, -0.14, z0), da_vo, stone_trim, core, yaw=math.pi / 2, arch_segs=8, arch_shape="round")
        create_crisp_box(f"SideWingDark_{sx}", (0.018, 0.080, 0.115), (sx * 0.352, -0.14, z0 + 0.058), mat=m["dark_void"], parent=core)
        # Biểu tượng tròn (oculus) trên mặt trước gạch vồ của 2 cánh chữ U
        create_cylinder(f"OculusRim_{sx}", 0.030, 0.030, 0.014, 12, (wx, wy0 + 0.010, z0 + zh * 0.50), rotation=(math.pi / 2 - 0.10, 0, 0), mat=stone_trim, parent=core, bevel=0.0)
        create_cylinder(f"OculusIn_{sx}", 0.018, 0.018, 0.016, 12, (wx, wy0 + 0.008, z0 + zh * 0.50), rotation=(math.pi / 2 - 0.10, 0, 0), mat=dark_wood, parent=core, bevel=0.0)

    # Lan can đá trắng viền đỉnh đài chữ U + biển NGỌ MÔN ở dải giữa
    u_rail = [(-0.65, -0.255, zt), (-0.35, -0.255, zt), (-0.35, 0.055, zt), (0.35, 0.055, zt), (0.35, -0.255, zt), (0.65, -0.255, zt), (0.65, 0.31, zt), (-0.65, 0.31, zt)]
    S.railing("PlinthParapet", u_rail, 0.028, stone_trim, core, step=0.08, w=0.007, mids=1, closed=True)
    create_uv_box("NgoMonPlaque", (0.20, 0.012, 0.042), (0, 0.044, zt - 0.022), mat=bien_mat, parent=core)

    # --- Lầu Ngũ Phụng 2 tầng trên đài chữ U ---
    # Tầng 1: Hàng cột son mở chạy quanh giữa + 2 cánh chữ U, vách cửa thụt sâu bên trong
    h1 = 0.092
    # Giữa (5 gian)
    for k in range(6):
        cx = -0.28 + k * 0.112
        for sy in (0.075, 0.275):
            create_cylinder(f"CCol_{k}_{sy:.2f}", 0.0075, 0.0070, h1, 6, (cx, sy, zt + h1 / 2), mat=red_lac, parent=core, bevel=0.0)
    create_crisp_box("CenterInnerWall", (0.50, 0.10, h1 * 0.94), (0, 0.185, zt + h1 / 2), mat=dark_wood, parent=core)
    # 2 cánh (mỗi cánh 4 gian cột mở)
    for sx in (-1, 1):
        wx = sx * 0.50
        for k in range(5):
            wy_ = -0.225 + k * 0.118
            for dx in (-0.11, 0.11):
                create_cylinder(f"WCol_{sx}_{k}_{dx:.2f}", 0.0075, 0.0070, h1, 6, (wx + dx, wy_, zt + h1 / 2), mat=red_lac, parent=core, bevel=0.0)
        create_crisp_box(f"WingInner_{sx}", (0.12, 0.42, h1 * 0.92), (wx, 0.01, zt + h1 / 2), mat=dark_wood, parent=core)

    # Mái tầng 1 (chính giữa Hoàng Lưu Ly vàng rộng hơn, 2 bên & 2 cánh Thanh Lưu Ly xanh lục!)
    ze1 = zt + h1 - 0.005
    S.temple_roof("MainRoof1", 0.58, 0.26, ze1, ze1 + 0.072, 0.26, (ngoi_vang, ridge_w, dark_wood), core, (0, 0.175), v_gable=0.45, upturn=0.022, nu=6, nv=2, sag=0.45, hip=0.007, horn=0.020, tile=16.0)
    for sx in (-1, 1):
        # 2 gian nối 2 bên giữa (Thanh Lưu Ly)
        S.temple_roof(f"LinkRoof_{sx}", 0.16, 0.25, ze1 - 0.004, ze1 + 0.056, 0.04, (ngoi_xanh, ridge_w, dark_wood), core, (sx * 0.37, 0.175), v_gable=0.48, upturn=0.018, nu=3, nv=2, sag=0.45, hip=0.006, horn=0.016, tile=16.0)
        # Mái tầng 1 cho cả cánh chữ U phía trước (Thanh Lưu Ly)
        S.curved_roof(f"WingRoof1_{sx}", S.rect(0.28, 0.54, sx * 0.50, 0.01), S.rect(0.18, 0.40, sx * 0.50, 0.01), ze1 - 0.004, ze1 + 0.062, 0.020, (ngoi_xanh, ridge_w, dark_wood), core, nu=4, nv=2, soffit=0.005, hip=0.006, horn=0.016, tile=15.0)

    # Tầng 2 Lầu Ngũ Phụng: Lầu chính giữa (vàng cao & rộng nhất) + 2 lầu đầu cánh trước (xanh thấp hơn) + 2 lầu góc sau (xanh)
    z2 = ze1 + 0.058
    h2 = 0.072
    # Lầu chính giữa
    create_crisp_box("CenterUpperBody", (0.44, 0.15, h2), (0, 0.175, z2 + h2 / 2), mat=red_lac, parent=core)
    S.railing("CenterUpperRail", [(x, y, z2) for x, y in S.rect(0.47, 0.175, 0, 0.175)], 0.022, red_lac, core, step=0.06, w=0.004, mids=0, closed=True)
    S.temple_roof("MainRoof2", 0.52, 0.24, z2 + h2 - 0.004, z2 + h2 + 0.080, 0.21, (ngoi_vang, ridge_w, dark_wood), core, (0, 0.175), v_gable=0.48, upturn=0.024, nu=6, nv=3, sag=0.48, hip=0.007, horn=0.022, tile=16.0, finial=0.022)
    # 2 lầu đầu cánh chữ U phía trước & 2 mái nối góc sau (xanh Thanh Lưu Ly, thấp hơn lầu giữa)
    for sx in (-1, 1):
        wx = sx * 0.50
        create_crisp_box(f"WingUpperBody_{sx}", (0.16, 0.18, h2 * 0.72), (wx, -0.14, z2 + h2 * 0.36), mat=red_lac, parent=core)
        S.railing(f"WingUpperRail_{sx}", [(x, y, z2) for x, y in S.rect(0.185, 0.205, wx, -0.14)], 0.020, red_lac, core, step=0.05, w=0.004, mids=0, closed=True)
        S.temple_roof(f"WingRoof2_{sx}", 0.22, 0.24, z2 + h2 * 0.70, z2 + h2 * 0.70 + 0.056, 0.065, (ngoi_xanh, ridge_w, dark_wood), core, (wx, -0.14), v_gable=0.50, upturn=0.020, nu=4, nv=2, sag=0.45, hip=0.006, horn=0.018, tile=16.0, finial=0.014)
        # Mái phụ nối góc sau
        create_crisp_box(f"CornerBody_{sx}", (0.15, 0.14, h2 * 0.55), (wx, 0.175, z2 + h2 * 0.275), mat=red_lac, parent=core)
        S.temple_roof(f"CornerRoof_{sx}", 0.20, 0.20, z2 + h2 * 0.53, z2 + h2 * 0.53 + 0.046, 0.055, (ngoi_xanh, ridge_w, dark_wood), core, (wx, 0.175), v_gable=0.50, upturn=0.016, nu=3, nv=2, sag=0.45, hip=0.006, horn=0.015, tile=16.0)

    return S.finish("hue_l3", keep={"tex_nm_da": 256, "tex_nm_da_xam": 256, "tex_nm_ngoi_vang": 256, "tex_nm_ngoi_xanh": 256})


# ===========================================================================
# 3. KHÁNH HÒA L2 — Tháp Trầm Hương (Nha Trang)
# Số đo grid (1280x914): H_tháp/W_cánh ≈ 1.88 | 5 cánh lớn màu cam đất khép
# xoắn quanh lõi kính tối có khe vòm nhọn; 5 cánh trong + búp trầm cam/kem;
# cụm sóng xoắn ở chân; tường chữ THÁP TRẦM HƯƠNG; KHÔNG có đèn sáng đỉnh & vảy hồng.
# ===========================================================================
def _petal_shell(name, cx, cy, z0, z1, r0, r1, a0_deg, width_deg, twist_deg, thick, mat, parent, nu=6, nv=8, lean_in=0.35):
    """Cánh tháp búp sen 3D dày, khép cong xoắn tự nhiên quanh trục."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    def pt(u, v, out_d):
        # u: -1..1 ngang cánh, v: 0..1 dọc chiều cao
        # cánh phình ở bụng rồi thuôn nhọn thành đỉnh bất đối xứng ở v=1
        w_prof = math.sin(math.pi * (0.18 + 0.82 * (1.0 - v) ** 0.85)) * (1.0 - 0.72 * (v ** 2.2))
        # độ cong xoắn ốc từ chân lên đỉnh
        ang = math.radians(a0_deg + twist_deg * v + u * width_deg * 0.5 * max(0.06, w_prof))
        # bán kính khum vào ở phần ngọn, phồng nhẹ ở bụng cánh
        r = r0 + (r1 - r0) * (v ** 1.25) + 0.024 * math.sin(math.pi * v) - lean_in * (r0 - r1) * 0.15 * (v ** 2)
        r_surf = r + out_d + 0.008 * (1.0 - u * u) * math.sin(math.pi * v)
        # đỉnh vát nhọn theo kiểu cánh Trầm Hương
        z = z0 + (z1 - z0) * (v - 0.055 * (u * u) * (1.0 - 0.4 * v))
        return Vector((cx + r_surf * math.cos(ang), cy + r_surf * math.sin(ang), max(z0, z)))

    outer = [[bm.verts.new(pt(-1 + 2 * i / nu, j / nv, thick * 0.5)) for j in range(nv + 1)] for i in range(nu + 1)]
    inner = [[bm.verts.new(pt(-1 + 2 * i / nu, j / nv, -thick * 0.5)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            f1 = bm.faces.new((outer[i][j], outer[i + 1][j], outer[i + 1][j + 1], outer[i][j + 1]))
            f2 = bm.faces.new((inner[i + 1][j], inner[i][j], inner[i][j + 1], inner[i + 1][j + 1]))
            for f in (f1, f2):
                f.smooth = True
    # khép viền 4 mép
    for j in range(nv):
        bm.faces.new((inner[0][j], outer[0][j], outer[0][j + 1], inner[0][j + 1])).smooth = True
        bm.faces.new((outer[nu][j], inner[nu][j], inner[nu][j + 1], outer[nu][j + 1])).smooth = True
    for i in range(nu):
        bm.faces.new((outer[i][0], inner[i][0], inner[i + 1][0], outer[i + 1][0]))
        bm.faces.new((inner[i][nv], outer[i][nv], outer[i + 1][nv], inner[i + 1][nv])).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        for lp in f.loops:
            c = lp.vert.co
            lp[uv].uv = ((c.x + c.y) * 2.0, c.z * 2.0)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(mat)
    link_to_parent(o, parent)
    return o


def build_khanh_hoa_l2():
    m, core, env = S.begin("khanh_hoa_l2")
    bien_mat = S.tex9("th_bien", "tex_th_bien", 0.72)
    glass_mat = S.tex9("th_glass", "tex_th_glass", 0.16, 0.25)
    terracotta = S.mat9("th_cam_dat", (0.58, 0.23, 0.115), 0.70)
    terracotta_lt = S.mat9("th_cam_nhat", (0.66, 0.34, 0.195), 0.68)
    cloud_col = S.mat9("th_cloud", (0.66, 0.44, 0.35), 0.76)
    cream_bud = S.mat9("th_bud_cream", (0.76, 0.56, 0.42), 0.65)
    sand_stone = S.mat9("th_stone", (0.55, 0.50, 0.45), 0.84)
    steel_tip = S.mat9("th_spire", (0.48, 0.48, 0.50), 0.35, 0.70)
    sea_mat = S.mat9("th_sea", (0.035, 0.26, 0.33), 0.12)

    # --- Quảng trường ven biển Nha Trang, tường chữ THÁP TRẦM HƯƠNG ---
    create_crisp_box("BeachSand", (1.56, 1.24, 0.036), (0, 0, 0.018), mat=m["sandbag_earth"], parent=env)
    create_sculpted_wave_sea("NhaTrangSea", 1.54, 0.24, thickness=0.042, seg_x=20, seg_y=6, amp=0.006, location=(0, -0.49, 0.008), mat=sea_mat, parent=env)
    create_crisp_box("Promenade", (1.46, 0.80, 0.056), (0, 0.18, 0.056), mat=m["ashlar"], parent=env)
    create_uv_box("SignWall", (0.96, 0.024, 0.072), (0.22, -0.225, 0.088), mat=bien_mat, parent=core)
    create_crisp_box("SignWallL", (0.12, 0.024, 0.072), (-0.67, -0.225, 0.088), mat=sand_stone, parent=core)
    create_stepped_stairs("FrontSteps", 0.24, 0.12, 0.068, steps=4, location=(-0.44, -0.29, 0.036), mat_step=m["stone"], with_walls=True, with_posts=False, parent=core)
    # Cây dừa ven biển & đèn công viên
    for kx, ky, kh in ((-0.62, 0.38, 0.28), (0.62, 0.38, 0.26), (-0.62, -0.10, 0.23), (0.62, -0.08, 0.24)):
        S.create_palm(f"Palm_{kx:.2f}_{ky:.2f}", kh, (kx, ky, 0.084), m["wood_dark"], m["leaf"], env, seed=int(abs(kx * 30 + ky * 10)), fronds=8)
    for sx in (-1, 1):
        S.lamp(f"Lamp_{sx}", (sx * 0.44, -0.18, 0.084), 0.18, m, env)

    # --- Tháp Trầm Hương (CORE_MAIN) ---
    tx, ty, tz = 0.0, 0.12, 0.084
    create_cylinder("PlazaDisc", 0.34, 0.32, 0.032, 20, (tx, ty, tz + 0.016), mat=sand_stone, parent=core, bevel=0.0)
    z1 = tz + 0.032
    # Cụm sóng / mây cuộn điêu khắc chân tháp (5 cụm quanh đế mềm mại theo ảnh ref_01)
    for k in range(5):
        a = math.radians(-90 + k * 72)
        cx_, cy_ = tx + 0.255 * math.cos(a), ty + 0.255 * math.sin(a)
        create_crisp_box(f"CloudBase_{k}", (0.112, 0.066, 0.078), (cx_, cy_, z1 + 0.039), rotation=(0, 0, a + math.pi / 2), mat=cloud_col, parent=core)
        for j, (dx, dz, rr, cyl_l) in enumerate(((-0.044, 0.048, 0.042, 0.068), (0.044, 0.048, 0.042, 0.068), (0.0, 0.072, 0.052, 0.080))):
            ox = cx_ + math.cos(a + math.pi / 2) * dx
            oy = cy_ + math.sin(a + math.pi / 2) * dx
            create_cylinder(f"CloudScroll_{k}_{j}", rr, rr, cyl_l, 12, (ox, oy, z1 + dz), rotation=(math.pi / 2, 0, a + math.pi / 2), mat=cloud_col, parent=core, bevel=0.0)

    # Lõi kính tối vươn cao 2 tầng (thấy rõ sàn tầng qua khe kính vòm nhọn)
    create_cylinder("GlassCoreLow", 0.170, 0.145, 0.56, 15, (tx, ty, z1 + 0.28), mat=glass_mat, parent=core, bevel=0.0)
    create_cylinder("GlassCoreHigh", 0.092, 0.076, 0.24, 15, (tx, ty, z1 + 0.68), mat=glass_mat, parent=core, bevel=0.0)

    # 5 cánh lớn màu cam đất khép rộng như búp sen, để lộ khe kính vòm nhọn vừa đủ giữa các cánh
    for k in range(5):
        a_deg = -90 + k * 72 + 12
        _petal_shell(f"OuterPetal_{k}", tx, ty, z1 + 0.01, z1 + 0.62, 0.218, 0.148, a_deg, width_deg=82.0, twist_deg=26.0, thick=0.024, mat=terracotta, parent=core, nu=6, nv=8)

    # 5 cánh nhỏ tầng trên ôm lõi búp
    for k in range(5):
        a_deg = -90 + k * 72 + 44
        _petal_shell(f"InnerPetal_{k}", tx, ty, z1 + 0.45, z1 + 0.81, 0.118, 0.088, a_deg, width_deg=68.0, twist_deg=6.0, thick=0.018, mat=terracotta_lt, parent=core, nu=4, nv=6)

    # Chóp búp trầm tròn mập ở đỉnh (xen múi cam đất, mũi kim mảnh, KHÔNG đèn phát sáng!)
    zb = z1 + 0.75
    n_bud = 10
    for k in range(n_bud):
        a0, a1 = 2 * math.pi * k / n_bud, 2 * math.pi * (k + 1) / n_bud
        f = []
        rings = [(0.0, 0.082), (0.045, 0.088), (0.095, 0.074), (0.145, 0.044), (0.195, 0.004)]
        for (h0, r0), (h1, r1) in zip(rings, rings[1:]):
            p00 = (tx + r0 * math.cos(a0), ty + r0 * math.sin(a0), zb + h0)
            p10 = (tx + r0 * math.cos(a1), ty + r0 * math.sin(a1), zb + h0)
            p11 = (tx + r1 * math.cos(a1), ty + r1 * math.sin(a1), zb + h1)
            p01 = (tx + r1 * math.cos(a0), ty + r1 * math.sin(a0), zb + h1)
            f.append(([p00, p10, p11, p01], None))
        S.quads(f"BudSlice_{k}", f, terracotta if k % 2 == 0 else terracotta_lt, core, smooth=True)
    create_cylinder("SpireTip", 0.0035, 0.001, 0.068, 6, (tx, ty, zb + 0.220), mat=steel_tip, parent=core, bevel=0.0)
    return S.finish("khanh_hoa_l2", keep={"tex_th_bien": 512, "tex_th_glass": 256})


# ===========================================================================
# 4. LÂM ĐỒNG L3 — Quảng trường Lâm Viên (Hoa Dã Quỳ & Nụ Atisô, Đà Lạt)
# Số đo grid (ref_02, ref_03, ref_05):
#   - Hoa Dã Quỳ (trái): rộng ~0.64m, cao ~0.27m (W/H≈2.3), chân kính xanh đậm,
#     vòng cánh dã quỳ vàng rực xếp lớp uốn ôm quanh nhụy kính tròn màu xanh trời lệch trên!
#   - Nụ Atisô (phải): rộng ~0.46m, cao ~0.42m, nghiêng ~12° trong hồ nước cạn tròn,
#     gồm các dải cánh kính xanh-vàng xoắn ốc bậc thang thuôn lên đỉnh nhọn lệch!
# ===========================================================================
def build_lam_dong_l3():
    m, core, env = S.begin("lam_dong_l3")
    da_quy_mat = S.tex9("lv_daquy", "tex_lv_da_quy", 0.18, 0.24)
    atiso_y = S.tex9("lv_arti_y", "tex_lv_atiso_y", 0.16, 0.24)
    atiso_g = S.tex9("lv_arti_g", "tex_lv_atiso_g", 0.16, 0.24)
    kinh_xanh = S.tex9("lv_kinhxanh", "tex_lv_kinh_xanh", 0.18, 0.24)
    sky_glass = S.mat9("lv_sky", (0.10, 0.34, 0.48), 0.12, 0.18)
    steel_dark = S.mat9("lv_steel", (0.10, 0.14, 0.14), 0.35, 0.65)
    plaza_light = S.mat9("lv_plaza", (0.64, 0.63, 0.60), 0.86)
    lake_w = S.mat9("lv_lake", (0.055, 0.185, 0.195), 0.10)

    # --- Quảng trường Lâm Viên + Hồ Xuân Hương ---
    create_crisp_box("Ground", (1.56, 1.24, 0.036), (0, 0, 0.018), mat=m["ashlar"], parent=env)
    create_sculpted_wave_sea("XuanHuong", 1.54, 0.22, thickness=0.040, seg_x=18, seg_y=6, amp=0.004, location=(0, -0.50, 0.008), mat=lake_w, parent=env)
    create_crisp_box("UpperPlaza", (1.50, 0.86, 0.040), (0, 0.14, 0.056), mat=plaza_light, parent=env)
    create_stepped_stairs("PlazaSteps", 0.62, 0.10, 0.040, steps=3, location=(0, -0.34, 0.036), mat_step=m["stone"], with_walls=False, with_posts=False, parent=env)
    # Ô cỏ trang trí trên sân quảng trường (ảnh ref_06)
    for ix in (-0.64, -0.46, 0.46, 0.64):
        for iy in (-0.18, 0.48):
            create_crisp_box(f"GridGrass_{ix:.2f}_{iy:.2f}", (0.09, 0.09, 0.006), (ix, iy, 0.078), mat=m["grass"], parent=env)
    for sx in (-1, 1):
        create_pine_tree_hd(f"Pine_{sx}", 0.25, 0.085, (sx * 0.65, 0.48, 0.076), m["wood_dark"], m["leaf"], parent=env, seed=83 + sx)
        create_b2_tree(f"Blossom_{sx}", 0.16, 0.075, (sx * 0.66, -0.14, 0.076), m["wood_dark"], m["blossom_pink"], parent=env, seed=91 + sx)

    zp = 0.076
    # --- 1. Bông Hoa Dã Quỳ (bên trái, cx = -0.26, cy = +0.08) ---
    sx, sy = -0.26, 0.08
    # Đế kính xanh đậm cắt vát theo chân hoa (ref_01, ref_04)
    secs_base = [
        (zp, [(sx + 0.325 * math.cos(a), sy + 0.280 * math.sin(a)) for a in [2 * math.pi * k / 16 for k in range(16)]]),
        (zp + 0.095, [(sx + 0.295 * math.cos(a), sy + 0.252 * math.sin(a) + 0.014) for a in [2 * math.pi * k / 16 for k in range(16)]]),
        (zp + 0.175, [(sx + 0.220 * math.cos(a), sy + 0.190 * math.sin(a) + 0.026) for a in [2 * math.pi * k / 16 for k in range(16)]]),
    ]
    S.loft("SunSkirt", secs_base, kinh_xanh, core, smooth=False)
    # 3 lá đài kính xanh nhô phía sau (nhìn thấy ở ảnh chụp từ trên xuống ref_05)
    for k, ang_d in enumerate((65, 90, 115)):
        ang = math.radians(ang_d)
        lx, ly = sx + 0.26 * math.cos(ang), sy + 0.24 * math.sin(ang)
        S.loft(f"BackLeaf_{k}", [(zp + 0.01, S.rect(0.085, 0.06, lx, ly)), (zp + 0.05, S.rect(0.045, 0.03, lx + 0.02 * math.cos(ang), ly + 0.02 * math.sin(ang)))], kinh_xanh, core)

    # 12 cánh vàng lớn xếp lớp phủ kín vòm ôm quanh nhụy kính trời lệch trên (ref_01, ref_04, ref_05)
    oc_y = sy - 0.042
    for k in range(12):
        amid = math.radians(90 - k * 30.0)
        half_arc = math.radians(19.0)
        a0, a1 = amid - half_arc, amid + half_arc
        # cánh phía trước rủ ngắn hơn để lộ chân kính xanh; cánh hai bên & sau phủ rộng xuống
        front_fac = max(0.0, -math.sin(amid))
        r_in = 0.084
        r_out = 0.330 - 0.055 * front_fac + 0.008 * (k % 2)
        z_lift = 0.008 * (k % 2)
        f_petal = []
        n_v = 5
        for iv in range(n_v):
            v0, v1 = iv / n_v, (iv + 1) / n_v
            rr0 = r_in + (r_out - r_in) * v0
            rr1 = r_in + (r_out - r_in) * v1
            zz0 = zp + 0.245 * math.sin(math.pi * (0.52 + 0.42 * v0)) + z_lift
            zz1 = zp + 0.245 * math.sin(math.pi * (0.52 + 0.42 * v1)) + z_lift
            yb0 = 0.032 * (1 - v0)
            yb1 = 0.032 * (1 - v1)
            sp0 = 0.22 + 0.78 * math.sin(math.pi * min(1.0, v0 * 0.85 + 0.14))
            sp1 = 0.22 + 0.78 * math.sin(math.pi * min(1.0, v1 * 0.85 + 0.14))
            aa0, ab0 = amid + (a0 - amid) * sp0, amid + (a1 - amid) * sp0
            aa1, ab1 = amid + (a0 - amid) * sp1, amid + (a1 - amid) * sp1
            p00 = (sx + rr0 * math.cos(aa0), oc_y + yb0 + rr0 * 0.86 * math.sin(aa0), max(zp + 0.068 + 0.048 * front_fac, zz0))
            p10 = (sx + rr0 * math.cos(ab0), oc_y + yb0 + rr0 * 0.86 * math.sin(ab0), max(zp + 0.068 + 0.048 * front_fac, zz0))
            p11 = (sx + rr1 * math.cos(ab1), oc_y + yb1 + rr1 * 0.86 * math.sin(ab1), max(zp + 0.068 + 0.048 * front_fac, zz1))
            p01 = (sx + rr1 * math.cos(aa1), oc_y + yb1 + rr1 * 0.86 * math.sin(aa1), max(zp + 0.068 + 0.048 * front_fac, zz1))
            f_petal.append(([p00, p10, p11, p01], [(0, v0 * 2), (1.5, v0 * 2), (1.5, v1 * 2), (0, v1 * 2)]))
            f_petal.append(([(x, y, z - 0.012) for x, y, z in reversed([p00, p10, p11, p01])], None))
        S.quads(f"SunPetal_{k}", f_petal, da_quy_mat, core, smooth=True)
    # Viền thép tối + nhụy giếng trời kính xanh sâu nằm ở trung tâm hơi nghiêng trước (ref_05)
    create_cylinder("SunEyeRing", 0.098, 0.098, 0.018, 16, (sx, oc_y + 0.025, zp + 0.242), rotation=(0.30, 0, 0), mat=steel_dark, parent=core, bevel=0.0)
    create_cylinder("SunEye", 0.086, 0.080, 0.022, 16, (sx, oc_y + 0.025, zp + 0.245), rotation=(0.30, 0, 0), mat=sky_glass, parent=core, bevel=0.0)

    # --- 2. Nụ Hoa Atisô (bên phải, cx = +0.36, cy = +0.06) ---
    ax, ay = 0.36, 0.06
    # Bể nước nông tròn quanh chân nụ (ref_03.jpg)
    create_cylinder("ArtiPoolRim", 0.248, 0.248, 0.022, 24, (ax, ay, zp + 0.011), mat=m["stone"], parent=core, bevel=0.0)
    create_cylinder("ArtiPoolWater", 0.232, 0.232, 0.014, 24, (ax, ay, zp + 0.016), mat=lake_w, parent=core, bevel=0.0)

    # Thân nụ giọt nước thuôn nhọn mượt mà (KHÔNG cổ chóp bị bóp), nghiêng nhẹ trái (ref_03.jpg: W/H ≈ 1.05)
    n_rings = 10
    n_seg = 16
    arti_h = 0.385
    arti_r = lambda v: max(0.008, 0.195 * (math.sin(math.pi * (0.18 + 0.80 * v)) ** 0.72) * (1.0 - 0.94 * (v ** 2.6)))
    ring_pts = []
    for j in range(n_rings + 1):
        v = j / n_rings
        r = arti_r(v)
        cx_ = ax - 0.048 * (v ** 1.15)
        cy_ = ay - 0.015 * v
        z_ = zp + 0.018 + arti_h * v
        ring_pts.append([(cx_ + r * math.cos(2 * math.pi * i / n_seg), cy_ + r * math.sin(2 * math.pi * i / n_seg), z_) for i in range(n_seg)])
    f_core = []
    for j in range(n_rings):
        for i in range(n_seg):
            ni = (i + 1) % n_seg
            f_core.append(([ring_pts[j][i], ring_pts[j][ni], ring_pts[j + 1][ni], ring_pts[j + 1][i]], [(i / n_seg * 3, j / n_rings * 2), ((i + 1) / n_seg * 3, j / n_rings * 2), ((i + 1) / n_seg * 3, (j + 1) / n_rings * 2), (i / n_seg * 3, (j + 1) / n_rings * 2)]))
    S.quads("ArtiCore", f_core, kinh_xanh, core, smooth=True)

    # 6 dải kính bản rộng xoắn ốc bậc thang phủ kín đều nhau (xen lưới vàng lục & xanh ngọc ref_03.jpg)
    for s_idx in range(6):
        f_rib = []
        base_a = s_idx * (2 * math.pi / 6.0)
        col_mat = atiso_y if s_idx % 2 == 0 else atiso_g
        for j in range(n_rings):
            v0, v1 = j / n_rings, (j + 1) / n_rings
            r0, r1 = arti_r(v0) + 0.004, arti_r(v1) + 0.004
            cx0 = ax - 0.048 * (v0 ** 1.15)
            cx1 = ax - 0.048 * (v1 ** 1.15)
            z0_ = zp + 0.018 + arti_h * v0
            z1_ = zp + 0.018 + arti_h * v1
            twist0, twist1 = base_a + v0 * math.pi * 1.15, base_a + v1 * math.pi * 1.15
            dw = (2 * math.pi / 6.0) * 1.04
            lip0, lip1 = 0.015 * (1.0 - 0.55 * v0), 0.015 * (1.0 - 0.55 * v1)
            p00 = (cx0 + (r0 + lip0) * math.cos(twist0), ay - 0.015 * v0 + (r0 + lip0) * math.sin(twist0), z0_)
            p10 = (cx0 + r0 * math.cos(twist0 + dw), ay - 0.015 * v0 + r0 * math.sin(twist0 + dw), z0_)
            p11 = (cx1 + r1 * math.cos(twist1 + dw), ay - 0.015 * v1 + r1 * math.sin(twist1 + dw), z1_)
            p01 = (cx1 + (r1 + lip1) * math.cos(twist1), ay - 0.015 * v1 + (r1 + lip1) * math.sin(twist1), z1_)
            p00_in = (cx0 + (r0 - 0.004) * math.cos(twist0), ay - 0.015 * v0 + (r0 - 0.004) * math.sin(twist0), z0_)
            p01_in = (cx1 + (r1 - 0.004) * math.cos(twist1), ay - 0.015 * v1 + (r1 - 0.004) * math.sin(twist1), z1_)
            f_rib.append(([p00, p10, p11, p01], [(0, v0 * 3), (1.2, v0 * 3), (1.2, v1 * 3), (0, v1 * 3)]))
            f_rib.append(([p00_in, p00, p01, p01_in], None))
        S.quads(f"ArtiRibbon_{s_idx}", f_rib, col_mat, core, smooth=True)
    return S.finish("lam_dong_l3", keep={"tex_lv_da_quy": 384, "tex_lv_atiso_y": 256, "tex_lv_atiso_g": 256})


# ===========================================================================
# 5. HẢI PHÒNG L1 — Nhà hát lớn Hải Phòng
# Số đo grid (1280x720 + ref_01 3/4): Mặt tiền PHẲNG tân cổ điển vàng kem,
# 4 cột trắng áp tường (KHÔNG hiên cột nhô), 3 cửa tầng 1, 3 cửa sổ có trán riêng tầng 2,
# tường chắn mái có biển NHÀ HÁT THÀNH PHỐ & hàng cờ đỏ, 2 cánh hiên sắt phẳng, KHÔNG mái đen.
# ===========================================================================
def build_hai_phong_l1():
    m, core, env = S.begin("hai_phong_l1")
    bien_mat = S.tex9("hp_bien", "tex_hp_bien", 0.50)
    ochre = S.mat9("hp_ochre", (0.78, 0.54, 0.19), 0.72)
    ochre_lt = S.mat9("hp_ochre_lt", (0.86, 0.67, 0.30), 0.68)
    cream_w = S.mat9("hp_cream", (0.90, 0.88, 0.82), 0.64)
    dark_door = S.mat9("hp_door", (0.18, 0.08, 0.05), 0.70)
    iron_awn = S.mat9("hp_iron", (0.11, 0.13, 0.15), 0.55, 0.40)
    bal_red = S.mat9("hp_bal_red", (0.42, 0.14, 0.10), 0.75)

    # --- Quảng trường đá xám rộng phía trước + cây phượng ---
    create_crisp_box("Plaza", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["stone"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"Lawn_{sx}", (0.24, 0.22, 0.024), (sx * 0.62, -0.44, 0.052), mat=m["grass"], parent=env)
        S.lamp(f"Lamp_{sx}", (sx * 0.44, -0.46, 0.040), 0.16, m, env)
        for ty in (-0.28, 0.42):
            create_b2_tree(f"Poinciana_{sx}_{ty:.2f}", 0.21, 0.095, (sx * 0.64, ty, 0.040), m["wood_dark"], m["poinciana_red"] if ty < 0 else m["leaf"], parent=env, seed=int((ty + 2) * 19 + sx))

    # --- Thềm bậc đá rộng chạy hết mặt tiền & bọc 2 cánh ---
    z0, z_p = 0.040, 0.096
    create_crisp_box("MainTerrace", (1.16, 0.68, z_p - z0), (0, 0.06, (z0 + z_p) / 2), mat=m["stone"], parent=core)
    create_stepped_stairs("FrontSteps", 0.96, 0.14, z_p - z0, steps=4, location=(0, -0.35, z0), mat_step=m["stone"], with_walls=False, with_posts=False, parent=core)

    # --- Khối trung tâm 3 gian mặt tiền phẳng + 2 vai giật nhẹ (w=0.70, d=0.58) ---
    w_main, d_main, h_main = 0.70, 0.56, 0.365
    ym = 0.10
    create_crisp_box("MainBody", (w_main, d_main, h_main), (0, ym, z_p + h_main / 2), mat=ochre, parent=core)
    yf = ym - d_main / 2  # y = -0.18 mặt tiền chính

    # Phần lõi 3 gian hơi nhô rất nhẹ (0.015m) + 4 cột trắng áp tường (engaged columns)
    create_crisp_box("CenterBayBacking", (0.48, 0.020, h_main), (0, yf - 0.006, z_p + h_main / 2), mat=ochre, parent=core)
    for k, cx in enumerate((-0.195, -0.065, 0.065, 0.195)):
        # Chân đế vuông & mũ cột trắng áp sát tường
        create_crisp_box(f"ColPed_{k}", (0.044, 0.036, 0.068), (cx, yf - 0.018, z_p + 0.034), mat=ochre_lt, parent=core)
        create_cylinder(f"ColShaft_{k}", 0.017, 0.0145, 0.255, 10, (cx, yf - 0.020, z_p + 0.068 + 0.1275), mat=cream_w, parent=core, bevel=0.0)
        create_crisp_box(f"ColCap_{k}", (0.042, 0.036, 0.024), (cx, yf - 0.018, z_p + 0.335), mat=cream_w, parent=core)

    # 3 cửa gỗ chữ nhật tầng 1 + 3 cửa sổ tầng 2 có ban công con tiện & trán cửa riêng (ref_01.jpg!)
    for idx, cx in enumerate((-0.13, 0.0, 0.13)):
        # Cửa ra vào tầng 1
        create_crisp_box(f"DoorFrame_{idx}", (0.072, 0.014, 0.135), (cx, yf - 0.012, z_p + 0.0675), mat=ochre_lt, parent=core)
        create_crisp_box(f"Door_{idx}", (0.056, 0.016, 0.122), (cx, yf - 0.014, z_p + 0.061), mat=dark_door, parent=core)
        # Cửa sổ tầng 2 + ban công + trán nhỏ trên cửa sổ
        create_crisp_box(f"Balcony_{idx}", (0.082, 0.024, 0.032), (cx, yf - 0.022, z_p + 0.195), mat=bal_red, parent=core)
        create_crisp_box(f"BalconyCap_{idx}", (0.088, 0.028, 0.008), (cx, yf - 0.022, z_p + 0.213), mat=ochre_lt, parent=core)
        create_crisp_box(f"Win_{idx}", (0.054, 0.014, 0.102), (cx, yf - 0.014, z_p + 0.268), mat=dark_door, parent=core)
        # Trán tam giác trên 2 cửa bên, trán bán nguyệt trên cửa giữa
        if idx == 1:
            ped_f = []
            r_p, z_b = 0.038, z_p + 0.322
            for q in range(8):
                a0, a1 = math.pi * q / 8.0, math.pi * (q + 1) / 8.0
                c_f, c_b = (cx, yf - 0.022, z_b), (cx, yf - 0.008, z_b)
                p0_f = (cx + r_p * math.cos(a0), yf - 0.022, z_b + r_p * math.sin(a0))
                p1_f = (cx + r_p * math.cos(a1), yf - 0.022, z_b + r_p * math.sin(a1))
                p0_b = (cx + r_p * math.cos(a0), yf - 0.008, z_b + r_p * math.sin(a0))
                p1_b = (cx + r_p * math.cos(a1), yf - 0.008, z_b + r_p * math.sin(a1))
                ped_f.append(([c_f, p0_f, p1_f], None))
                ped_f.append(([p0_f, p0_b, p1_b, p1_f], None))
            S.quads("WinPed_1", ped_f, cream_w, core)
        else:
            S.loft(f"WinPed_{idx}", [(z_p + 0.322, S.rect(0.076, 0.020, cx, yf - 0.018)), (z_p + 0.344, S.rect(0.008, 0.016, cx, yf - 0.018))], cream_w, core)

    # 2 vai hai bên mặt tiền chính + 5 gian cửa sổ & phào chỉ mặt sau (chi tiết 360°)
    yb = ym + d_main / 2
    create_crisp_box("RearBelt", (w_main + 0.018, 0.016, 0.018), (0, yb + 0.004, z_p + 0.165), mat=ochre_lt, parent=core)
    for k in range(5):
        rx = -0.22 + k * 0.11
        create_crisp_box(f"RearWinLow_{k}", (0.044, 0.012, 0.092), (rx, yb + 0.004, z_p + 0.088), mat=dark_door, parent=core)
        create_crisp_box(f"RearWinHi_{k}", (0.044, 0.012, 0.105), (rx, yb + 0.004, z_p + 0.258), mat=dark_door, parent=core)
        create_crisp_box(f"RearCap_{k}", (0.056, 0.016, 0.010), (rx, yb + 0.005, z_p + 0.316), mat=cream_w, parent=core)
        if k < 4:
            create_crisp_box(f"RearPil_{k}", (0.020, 0.014, h_main * 0.92), (rx + 0.055, yb + 0.004, z_p + h_main * 0.46), mat=ochre_lt, parent=core)
    for sx in (-1, 1):
        create_crisp_box(f"Shoulder_{sx}", (0.085, 0.016, h_main * 0.96), (sx * 0.285, yf - 0.004, z_p + h_main * 0.48), mat=ochre_lt, parent=core)
        create_crisp_box(f"ShoulderPanel_{sx}", (0.048, 0.018, 0.110), (sx * 0.285, yf - 0.006, z_p + 0.265), mat=ochre, parent=core)
        # Các ô tường phẳng trang trí dọc 2 hông khán phòng (ảnh ref_01)
        for k in range(3):
            yy = -0.02 + k * 0.165
            create_crisp_box(f"SidePil_{sx}_{k}", (0.014, 0.115, 0.22), (sx * (w_main / 2 + 0.004), yy, z_p + 0.21), mat=ochre_lt, parent=core)
            create_crisp_box(f"SideRec_{sx}_{k}", (0.018, 0.078, 0.145), (sx * (w_main / 2 + 0.006), yy, z_p + 0.20), mat=ochre, parent=core)

    # --- Phào ngang, tường chắn mái có ô lan can, biển NHÀ HÁT THÀNH PHỐ & hàng cờ đỏ ---
    zt = z_p + h_main
    create_crisp_box("Entablature", (w_main + 0.045, d_main + 0.045, 0.032), (0, ym, zt + 0.012), mat=cream_w, parent=core)
    create_crisp_box("ParapetWall", (w_main + 0.025, d_main + 0.025, 0.042), (0, ym, zt + 0.048), mat=ochre_lt, parent=core)
    # Tường đỉnh trung tâm gắn bảng NHÀ HÁT THÀNH PHỐ
    create_crisp_box("AtticBase", (0.28, 0.042, 0.056), (0, yf + 0.008, zt + 0.092), mat=ochre_lt, parent=core)
    create_uv_box("OperaSign", (0.23, 0.010, 0.042), (0, yf - 0.014, zt + 0.092), mat=bien_mat, parent=core)
    create_crisp_box("AtticCap", (0.30, 0.050, 0.012), (0, yf + 0.008, zt + 0.124), mat=cream_w, parent=core)
    # Cột cờ giữa & dãy cờ đỏ trên đỉnh mái (ref_02.jpg)
    S.flag_pole("MainFlag", (0, yf + 0.008, zt + 0.130), 0.155, m, core, w=0.076)
    for fx, fz in ((-0.28, zt + 0.068), (-0.21, zt + 0.072), (-0.15, zt + 0.072), (0.15, zt + 0.072), (0.21, zt + 0.072), (0.28, zt + 0.068)):
        create_cylinder(f"SFlagP_{fx:.2f}", 0.003, 0.002, 0.088, 5, (fx, yf + 0.008, fz + 0.044), mat=m["steel"], parent=core, bevel=0.0)
        create_waving_flag(f"SFlag_{fx:.2f}", 0.036, 0.024, location=(fx + 0.018, yf + 0.008, fz + 0.070), mat=m["poinciana_red"], parent=core)

    # Mái thấp giấu sau tường chắn mái + hộp sân khấu phía sau cùng màu vàng kem (KHÔNG mái đen!)
    create_crisp_box("FlatRoof", (w_main - 0.04, d_main - 0.04, 0.018), (0, ym, zt + 0.040), mat=ochre_lt, parent=core)
    create_crisp_box("FlyTower", (0.38, 0.18, 0.088), (0, ym + 0.16, zt + 0.082), mat=ochre, parent=core)
    create_crisp_box("FlyTowerCap", (0.41, 0.21, 0.018), (0, ym + 0.16, zt + 0.130), mat=cream_w, parent=core)

    # --- 2 cánh 1 tầng hai bên + mái hiên sắt phẳng tối màu + sân lan can con tiện ---
    for sx in (-1, 1):
        wx = sx * 0.455
        create_crisp_box(f"SideWing_{sx}", (0.21, 0.34, 0.165), (wx, 0.04, z_p + 0.0825), mat=ochre, parent=core)
        create_crisp_box(f"SideWingCornice_{sx}", (0.23, 0.36, 0.022), (wx, 0.04, z_p + 0.172), mat=cream_w, parent=core)
        create_crisp_box(f"SideWingDoor_{sx}", (0.062, 0.014, 0.118), (wx, -0.132, z_p + 0.060), mat=dark_door, parent=core)
        # Mái hiên sắt dốc nhẹ màu tối (nhận diện rất rõ trong ảnh thật!)
        create_crisp_box(f"IronAwning_{sx}", (0.225, 0.110, 0.010), (wx, -0.182, z_p + 0.138), rotation=(0.18, 0, 0), mat=iron_awn, parent=core)
        # Bệ sân hiên hai bên có lan can con tiện đỏ
        create_crisp_box(f"WingPorch_{sx}", (0.21, 0.12, 0.018), (wx, -0.19, z_p + 0.009), mat=m["stone"], parent=core)
        S.railing(f"WingRail_{sx}", [(wx - sx * 0.10, -0.13, z_p + 0.016), (wx - sx * 0.10, -0.245, z_p + 0.016), (wx + sx * 0.10, -0.245, z_p + 0.016), (wx + sx * 0.10, -0.13, z_p + 0.016)], 0.036, bal_red, core, step=0.045, w=0.005, mids=1)
        for fx in (wx - 0.06, wx, wx + 0.06):
            create_cylinder(f"WFlagP_{sx}_{fx:.2f}", 0.0025, 0.002, 0.068, 5, (fx, -0.12, z_p + 0.215), mat=m["steel"], parent=core, bevel=0.0)
            create_waving_flag(f"WFlag_{sx}_{fx:.2f}", 0.028, 0.018, location=(fx + 0.014, -0.12, z_p + 0.235), mat=m["poinciana_red"], parent=core)

    return S.finish("hai_phong_l1", keep={"tex_hp_bien": 512})


# ===========================================================================
# 6. QUẢNG NGÃI L1 — Nhà thờ gỗ Kon Tum
# Số đo grid (1280x853): Thân dài 3 tầng (gầm nhà sàn + hiên cột vòm 4 đầu hồi phụ +
# tầng lấy sáng trắng + mái ngói nâu dốc cao), tháp chuông mảnh nhiều nấc + chóp nhọn.
# ===========================================================================
def build_quang_ngai_l1():
    m, core, env = S.begin("quang_ngai_l1")
    go_mat = S.tex9("kt_go", "tex_kt_go", 0.78)
    ngoi_mat = S.tex9("kt_ngoi", "tex_kt_ngoi", 0.84)
    rose_mat = S.tex9("kt_rose", "tex_kt_rose", 0.45)
    dark_wood = S.mat9("kt_wood_dark", (0.11, 0.065, 0.042), 0.78)
    cream_wall = S.mat9("kt_cream", (0.76, 0.70, 0.56), 0.86)
    trim_gold = S.mat9("kt_gold", (0.72, 0.56, 0.22), 0.45, 0.25)
    stone_dark = S.mat9("kt_stone", (0.28, 0.27, 0.25), 0.90)

    # --- Sân & cây Tây Nguyên ---
    create_crisp_box("Plaza", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["stone"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"Lawn_{sx}", (0.26, 0.92, 0.022), (sx * 0.62, 0.04, 0.050), mat=m["grass"], parent=env)
        for ty in (-0.28, 0.14, 0.46):
            create_b2_tree(f"Tree_{sx}_{ty:.2f}", 0.23, 0.10, (sx * 0.63, ty, 0.058), m["wood_dark"], m["leaf_moss"] if ty > 0 else m["leaf"], parent=env, seed=int((ty + 3) * 17 + sx))

    # --- Nền nhà sàn + cầu thang rộng phía trước ---
    z0, zf = 0.040, 0.115
    ny = 0.08
    create_stepped_stairs("FrontSteps", 0.78, 0.15, zf - z0, steps=5, location=(0, -0.45, z0), mat_step=m["stone"], with_walls=False, with_posts=False, parent=core)
    create_crisp_box("StiltBase", (0.58, 0.82, zf - z0 - 0.014), (0, ny, (z0 + zf - 0.014) / 2), mat=stone_dark, parent=core)
    create_crisp_box("PorchDeck", (0.62, 0.86, 0.018), (0, ny, zf - 0.004), mat=dark_wood, parent=core)

    # --- Thân chính dài (w=0.35, d=0.72) + tầng clerestory tường trắng có cửa sổ kính ---
    wn, dn = 0.35, 0.72
    yc = ny + 0.04
    create_crisp_box("NaveLower", (wn, dn, 0.175), (0, yc, zf + 0.0875), mat=go_mat, parent=core, uv_scale=(2.0, 1.0))
    # Tầng lấy sáng trắng phía trên giữa 2 mái (clerestory)
    create_crisp_box("Clerestory", (wn - 0.02, dn - 0.02, 0.095), (0, yc, zf + 0.220), mat=cream_wall, parent=core)
    for k in range(8):
        wy_ = yc - 0.30 + k * 0.086
        for sx in (-1, 1):
            create_crisp_box(f"ClerRib_{sx}_{k}", (0.010, 0.012, 0.098), (sx * (wn / 2 - 0.008), wy_ - 0.042, zf + 0.220), mat=dark_wood, parent=core)
            create_crisp_box(f"ClerWin_{sx}_{k}", (0.008, 0.026, 0.052), (sx * (wn / 2 - 0.006), wy_, zf + 0.224), mat=m["dark_void"], parent=core)

    # Mái ngói chính dốc đứng cao (nghiêng mạnh ~52°)
    ze_m, zr_m = zf + 0.265, zf + 0.480
    hmw, y0_m, y1_m = wn / 2 + 0.032, yc - dn / 2 - 0.024, yc + dn / 2 + 0.024
    roof_f = [
        ([(-hmw, y0_m, ze_m), (0.0, y0_m, zr_m), (0.0, y1_m, zr_m), (-hmw, y1_m, ze_m)], [(0, 0), (0, 2.2), (4.5, 2.2), (4.5, 0)]),
        ([(hmw, y1_m, ze_m), (0.0, y1_m, zr_m), (0.0, y0_m, zr_m), (hmw, y0_m, ze_m)], [(0, 0), (0, 2.2), (4.5, 2.2), (4.5, 0)]),
        ([(-hmw, y1_m, ze_m), (hmw, y1_m, ze_m), (0.0, y1_m, zr_m)], None),
    ]
    S.quads("NaveRoof", roof_f, ngoi_mat, core)
    create_crisp_box("NaveRidge", (0.014, y1_m - y0_m + 0.01, 0.016), (0, yc, zr_m + 0.004), mat=dark_wood, parent=core)

    # --- Hiên cột vòm bao quanh 2 bên hông + 4 đầu hồi mái nhỏ mỗi bên (ref_01, ref_03) ---
    ha_w = 0.295  # nửa rộng ngoài hiên
    hx0, hx1 = yc - 0.36, yc + 0.40
    create_crisp_box("FrontPorchBacking", (0.58, 0.018, 0.165), (0, yc - dn / 2 + 0.01, zf + 0.082), mat=dark_wood, parent=core)
    # 3 vòm mở ở mặt trước + đầu hồi nhọn mặt tiền
    for idx, (cx, cw, ch) in enumerate(((-0.185, 0.082, 0.115), (0.0, 0.105, 0.145), (0.185, 0.082, 0.115))):
        _wall_with_arch_hole(f"FrontArch_{idx}", 0.185, 0.022, 0.175, cw, ch, (cx, yc - dn / 2 - 0.045, zf), go_mat, trim_gold, core, arch_segs=8, arch_shape="pointed")
    # Tường tam giác mặt tiền che hết đầu hồi thân chính + hiên
    yf_g = yc - dn / 2 - 0.045
    S.quads("FrontGable", [
        ([(-ha_w - 0.01, yf_g, zf + 0.175), (ha_w + 0.01, yf_g, zf + 0.175), (hmw - 0.01, yf_g, ze_m), (-hmw + 0.01, yf_g, ze_m)], [(0, 0), (2, 0), (1.5, 1), (0.5, 1)]),
        ([(-hmw + 0.01, yf_g, ze_m), (hmw - 0.01, yf_g, ze_m), (0.0, yf_g, zr_m)], [(0, 0), (1.6, 0), (0.8, 1.4)]),
        ([(-ha_w - 0.01, yf_g + 0.018, zf + 0.175), (-hmw + 0.01, yf_g + 0.018, ze_m), (hmw - 0.01, yf_g + 0.018, ze_m), (ha_w + 0.01, yf_g + 0.018, zf + 0.175)], None),
        ([(-hmw + 0.01, yf_g + 0.018, ze_m), (0.0, yf_g + 0.018, zr_m), (hmw - 0.01, yf_g + 0.018, ze_m)], None),
    ], go_mat, core)
    # Cửa sổ hoa hồng tròn ánh xạ UV phẳng + viền vàng + 5 vòm mù dưới hoa hồng + 2 cửa sổ hẹp
    zc_r, r_w = zf + 0.295, 0.060
    rose_f = []
    for k in range(16):
        a0, a1 = 2 * math.pi * k / 16.0, 2 * math.pi * (k + 1) / 16.0
        c_p = (0.0, yf_g - 0.010, zc_r)
        p0 = (r_w * math.cos(a0), yf_g - 0.010, zc_r + r_w * math.sin(a0))
        p1 = (r_w * math.cos(a1), yf_g - 0.010, zc_r + r_w * math.sin(a1))
        rose_f.append(([c_p, p0, p1], [(0.5, 0.5), (0.5 + 0.48 * math.cos(a0), 0.5 + 0.48 * math.sin(a0)), (0.5 + 0.48 * math.cos(a1), 0.5 + 0.48 * math.sin(a1))]))
    S.quads("RoseWindow", rose_f, rose_mat, core)
    ring_pts = [(r_w * math.cos(2 * math.pi * q / 16), yf_g - 0.011, zc_r + r_w * math.sin(2 * math.pi * q / 16)) for q in range(16)]
    S.bars("RoseRim", [(ring_pts[q], ring_pts[(q + 1) % 16]) for q in range(16)], 0.0045, trim_gold, core)
    for k in range(5):
        bx = -0.10 + k * 0.05
        create_crisp_box(f"FrontBlindArch_{k}", (0.024, 0.010, 0.042), (bx, yf_g - 0.008, zf + 0.212), mat=cream_wall, parent=core)
    for sx in (-1, 1):
        create_crisp_box(f"SideLancet_{sx}", (0.022, 0.012, 0.068), (sx * 0.102, yf_g - 0.008, zf + 0.295), mat=trim_gold, parent=core)

    # Hai hành lang cột vòm dọc hông + lan can + 4 đầu hồi mái nhỏ mỗi bên
    for sx in (-1, 1):
        px = sx * ha_w
        # Tường vòm 5 gian dọc hông & lan can con tiện
        for k in range(5):
            yy_ = hx0 + (k + 0.5) * (hx1 - hx0) / 5
            _wall_with_arch_hole(f"SideArch_{sx}_{k}", (hx1 - hx0) / 5, 0.020, 0.170, 0.108, 0.118, (px, yy_, zf), dark_wood, trim_gold, core, yaw=math.pi / 2, arch_segs=6, arch_shape="round")
            create_crisp_box(f"ColPed_{sx}_{k}", (0.026, 0.026, 0.045), (px, hx0 + k * (hx1 - hx0) / 5, zf + 0.022), mat=trim_gold, parent=core)
        S.railing(f"VerandaRail_{sx}", [(px, hx0, zf), (px, hx1, zf)], 0.046, dark_wood, core, step=0.032, w=0.0045, mids=1)
        # Mái hiên bên dốc nối vào clerestory + 4 đầu hồi tam giác nhô ra (đặc trưng nhất trong ảnh ref_01!)
        x_in, x_out = sx * (wn / 2 - 0.01), sx * (ha_w + 0.025)
        z_in, z_out = zf + 0.215, zf + 0.165
        q_aisle = ([((x_in, hx0, z_in), (x_out, hx0, z_out), (x_out, hx1, z_out), (x_in, hx1, z_in))] if sx > 0 else [((x_out, hx0, z_out), (x_in, hx0, z_in), (x_in, hx1, z_in), (x_out, hx1, z_out))])
        S.quads(f"AisleRoof_{sx}", [(pts, [(0, 0), (1, 0), (1, 4), (0, 4)]) for pts in q_aisle], ngoi_mat, core)
        for j in range(4):
            gy = hx0 + 0.12 + j * 0.165
            gw = 0.068
            gx_in = sx * (wn / 2 - 0.01)
            gx_out = sx * (ha_w + 0.020)
            ze_g, zr_g = zf + 0.168, zf + 0.252
            if sx > 0:
                gf = [
                    ([(gx_in, gy - gw, ze_g), (gx_out, gy - gw, ze_g), (gx_out, gy, zr_g), (gx_in, gy, zr_g)], [(0, 0), (1, 0), (1, 1), (0, 1)]),
                    ([(gx_out, gy + gw, ze_g), (gx_in, gy + gw, ze_g), (gx_in, gy, zr_g), (gx_out, gy, zr_g)], [(0, 0), (1, 0), (1, 1), (0, 1)]),
                    ([(gx_out, gy - gw, ze_g), (gx_out, gy + gw, ze_g), (gx_out, gy, zr_g)], None),
                ]
            else:
                gf = [
                    ([(gx_out, gy - gw, ze_g), (gx_in, gy - gw, ze_g), (gx_in, gy, zr_g), (gx_out, gy, zr_g)], [(0, 0), (1, 0), (1, 1), (0, 1)]),
                    ([(gx_in, gy + gw, ze_g), (gx_out, gy + gw, ze_g), (gx_out, gy, zr_g), (gx_in, gy, zr_g)], [(0, 0), (1, 0), (1, 1), (0, 1)]),
                    ([(gx_out, gy + gw, ze_g), (gx_out, gy - gw, ze_g), (gx_out, gy, zr_g)], None),
                ]
            S.quads(f"SideGableRoof_{sx}_{j}", gf, ngoi_mat, core)
            create_crisp_box(f"SideGableWall_{sx}_{j}", (0.010, gw * 1.65, 0.028), (sx * (ha_w + 0.002), gy, ze_g + 0.014), mat=dark_wood, parent=core)
            S.bars(f"SideGableTrim_{sx}_{j}", [((gx_out, gy - gw, ze_g), (gx_out, gy, zr_g)), ((gx_out, gy + gw, ze_g), (gx_out, gy, zr_g))], 0.0045, trim_gold, core)
            create_crisp_box(f"SideGableFin_{sx}_{j}", (0.008, 0.008, 0.022), (gx_out, gy, zr_g + 0.011), mat=trim_gold, parent=core)

    # --- Tháp chuông mảnh nhiều nấc ở chính diện + chóp nhọn cao + thánh giá ---
    ty_b = yf_g + 0.085
    z_t1 = zr_m - 0.045
    # Nấc 1
    create_crisp_box("Tower1", (0.148, 0.148, 0.125), (0, ty_b, z_t1 + 0.0625), mat=go_mat, parent=core)
    create_crisp_box("Tower1Cap", (0.168, 0.168, 0.014), (0, ty_b, z_t1 + 0.130), mat=dark_wood, parent=core)
    for k in range(2):
        create_crisp_box(f"T1LouvF_{k}", (0.036, 0.008, 0.064), (-0.030 + k * 0.060, ty_b - 0.075, z_t1 + 0.064), mat=trim_gold, parent=core)
    for ax in (-0.076, 0.076):
        for ay_ in (-0.076, 0.076):
            create_cylinder(f"T1Pin_{ax:.2f}_{ay_:.2f}", 0.008, 0.002, 0.034, 4, (ax, ty_b + ay_, z_t1 + 0.152), mat=trim_gold, parent=core, bevel=0.0)
    # Nấc 2 mảnh hơn
    z_t2 = z_t1 + 0.137
    create_crisp_box("Tower2", (0.098, 0.098, 0.105), (0, ty_b, z_t2 + 0.0525), mat=go_mat, parent=core)
    create_crisp_box("Tower2Cap", (0.114, 0.114, 0.012), (0, ty_b, z_t2 + 0.110), mat=dark_wood, parent=core)
    create_crisp_box("T2LouvF", (0.038, 0.008, 0.054), (0, ty_b - 0.050, z_t2 + 0.052), mat=trim_gold, parent=core)
    for ax in (-0.050, 0.050):
        for ay_ in (-0.050, 0.050):
            create_cylinder(f"T2Pin_{ax:.2f}_{ay_:.2f}", 0.007, 0.002, 0.030, 4, (ax, ty_b + ay_, z_t2 + 0.130), mat=trim_gold, parent=core, bevel=0.0)
    # Chóp nhọn vút cao + thánh giá
    z_sp = z_t2 + 0.116
    S.loft("TowerSpire", [(z_sp, S.rect(0.094, 0.094, 0, ty_b)), (z_sp + 0.255, S.rect(0.010, 0.010, 0, ty_b))], ngoi_mat, core)
    create_crisp_box("CrossV", (0.010, 0.010, 0.088), (0, ty_b, z_sp + 0.295), mat=dark_wood, parent=core)
    create_crisp_box("CrossH", (0.048, 0.010, 0.010), (0, ty_b, z_sp + 0.315), mat=dark_wood, parent=core)
    return S.finish("quang_ngai_l1", keep={"tex_kt_go": 256, "tex_kt_ngoi": 256, "tex_kt_rose": 192})


# ===========================================================================
# 7. BẮC NINH L2 — Tháp Hòa Phong & Tiền Đường Chùa Dâu (Bắc Ninh)
# Số đo grid (ref_01 & ref_02 960x1280): Dãy Tiền Đường 9 gian dài thấp phía trước
# có 1 lớp mái ngói đỏ nâu; phía sau là Tháp Hòa Phong gạch mộc 3 tầng vuông trơn
# với 4 trụ góc vôi trắng, gờ gạch giật cấp (KHÔNG mái xòe!), bia HÒA PHONG, chóp bầu thấp.
# ===========================================================================
def build_bac_ninh_l2():
    m, core, env = S.begin("bac_ninh_l2")
    gach_mat = S.tex9("dau_gach", "tex_dau_gach", 0.88)
    bien_mat = S.tex9("dau_bien", "tex_dau_bien", 0.68)
    ngoi_td = S.tex9("dau_ngoi", "tex_vt_ngoi", 0.84)
    brick_court = S.mat9("dau_court", (0.48, 0.23, 0.14), 0.90)
    white_pil = S.mat9("dau_white", (0.76, 0.74, 0.68), 0.80)
    dark_wood = S.mat9("dau_wood", (0.11, 0.055, 0.036), 0.82)
    ridge_gray = S.mat9("dau_ridge", (0.56, 0.54, 0.50), 0.78)
    cornice_col = S.mat9("dau_cornice", (0.28, 0.23, 0.19), 0.88)

    # --- Sân chùa Chùa Dâu: trục đá xám chính giữa, sân gạch đỏ 2 bên, cây cổ thụ rìa ---
    create_crisp_box("BrickYard", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=brick_court, parent=env)
    create_crisp_box("StoneAvenue", (0.64, 0.52, 0.008), (0, -0.36, 0.044), mat=m["stone"], parent=env)
    create_crisp_box("RearGarden", (1.52, 0.34, 0.008), (0, 0.44, 0.044), mat=m["grass"], parent=env)
    for sx in (-1, 1):
        create_crisp_box(f"SideWall_{sx}", (0.036, 1.18, 0.095), (sx * 0.755, 0.0, 0.085), mat=white_pil, parent=env)
        create_b2_tree(f"TreeF_{sx}", 0.24, 0.11, (sx * 0.64, -0.44, 0.04), m["wood_dark"], m["leaf_moss"], parent=env, seed=31 + sx)
        create_b2_tree(f"TreeB_{sx}", 0.26, 0.12, (sx * 0.62, 0.42, 0.04), m["wood_dark"], m["leaf"], parent=env, seed=47 + sx)
        create_cylinder(f"Lantern_{sx}", 0.018, 0.014, 0.075, 6, (sx * 0.35, -0.52, 0.078), mat=m["stone"], parent=env, bevel=0.0)

    # --- 1. Dãy Tiền Đường (Tiền thất) dài thấp phía trước (y = -0.21) ---
    ty = -0.21
    z0, z_td = 0.040, 0.068
    create_crisp_box("TD_Plinth", (1.28, 0.34, z_td - z0), (0, ty, (z0 + z_td) / 2), mat=m["stone"], parent=core)
    create_stepped_stairs("TD_Steps", 0.52, 0.075, z_td - z0, steps=2, location=(0, ty - 0.20, z0), mat_step=m["stone"], with_walls=False, with_posts=False, parent=core)
    # Hàng cột gỗ tròn mặt hiên + vách cửa tối phía trong
    h_td = 0.112
    for k in range(10):
        cx = -0.56 + k * 0.1244
        create_cylinder(f"TD_Col_{k}", 0.010, 0.009, h_td, 6, (cx, ty - 0.115, z_td + h_td / 2), mat=dark_wood, parent=core, bevel=0.0)
    create_crisp_box("TD_Hall", (1.16, 0.18, h_td), (0, ty + 0.025, z_td + h_td / 2), mat=dark_wood, parent=core)
    # 1 lớp mái ngói dài cổ kính + cuốn thư giữa nóc (ref_03.jpg)
    ze_td = z_td + h_td - 0.006
    S.temple_roof("TD_Roof", 1.32, 0.36, ze_td, ze_td + 0.115, 0.50, (ngoi_td, ridge_gray, dark_wood), core, (0, ty), v_gable=0.45, upturn=0.024, nu=10, nv=3, sag=0.45, hip=0.007, horn=0.018, tile=16.0)
    create_crisp_box("TD_ScrollCrest", (0.11, 0.012, 0.032), (0, ty, ze_td + 0.126), mat=ridge_gray, parent=core)

    # --- 2. Tháp Hòa Phong phía sau Tiền Đường (cx = 0, cy = +0.20) ---
    # Khối gạch mộc 3 tầng vuông vắn chắc nịch, 4 trụ góc vôi trắng, gờ gạch giật cấp, chuông đồng lộ qua 4 vòm tầng 1!
    hx, hy = 0.0, 0.20
    create_crisp_box("HP_Plinth", (0.52, 0.52, 0.052), (hx, hy, 0.066), mat=m["stone"], parent=core)
    zt1 = 0.092

    # Tầng 1 (0.43 × 0.43, cao 0.285, 4 cửa vòm rỗng nhìn xuyên vào chuông đồng bên trong)
    w1, h1 = 0.43, 0.285
    for s_idx, (px, py, yaw) in enumerate(((hx, hy - w1 / 2 + 0.026, 0.0), (hx, hy + w1 / 2 - 0.026, math.pi), (hx - w1 / 2 + 0.026, hy, math.pi / 2), (hx + w1 / 2 - 0.026, hy, -math.pi / 2))):
        _wall_with_arch_hole(f"HP_T1_{s_idx}", w1 - 0.04, 0.052, h1, 0.145, 0.205, (px, py, zt1), gach_mat, white_pil, core, yaw=yaw, arch_segs=8, arch_shape="round")
    create_crisp_box("HP_T1Floor", (0.36, 0.36, 0.010), (hx, hy, zt1 + 0.005), mat=m["stone_dark"], parent=core)
    create_crisp_box("HP_T1Ceil", (0.36, 0.36, 0.014), (hx, hy, zt1 + h1 - 0.014), mat=dark_wood, parent=core)
    # Chuông đồng cổ treo chính giữa tầng 1 nhìn xuyên qua 4 vòm (ref_01, ref_02)
    create_cylinder("HP_Bell", 0.048, 0.022, 0.085, 12, (hx, hy, zt1 + 0.125), mat=m["bronze_bright"], parent=core, bevel=0.0)
    create_cylinder("HP_BellRod", 0.006, 0.006, 0.11, 6, (hx, hy, zt1 + 0.22), mat=dark_wood, parent=core, bevel=0.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            create_crisp_box(f"HP_Pil1_{sx}_{sy}", (0.045, 0.045, h1), (hx + sx * (w1 / 2 - 0.012), hy + sy * (w1 / 2 - 0.012), zt1 + h1 / 2), mat=white_pil, parent=core)
    # Gờ gạch giật cấp giữa tầng 1 và 2
    zc1 = zt1 + h1
    create_crisp_box("HP_Cornice1a", (w1 + 0.036, w1 + 0.036, 0.022), (hx, hy, zc1 + 0.011), mat=cornice_col, parent=core)
    create_crisp_box("HP_Cornice1b", (w1 + 0.052, w1 + 0.052, 0.018), (hx, hy, zc1 + 0.030), mat=gach_mat, parent=core)

    # Tầng 2 (0.37 × 0.37, cao 0.225, 4 cửa vòm + bia HÒA PHONG phía trên cửa trước)
    zt2, w2, h2 = zc1 + 0.039, 0.37, 0.225
    for s_idx, (px, py, yaw) in enumerate(((hx, hy - w2 / 2 + 0.023, 0.0), (hx, hy + w2 / 2 - 0.023, math.pi), (hx - w2 / 2 + 0.023, hy, math.pi / 2), (hx + w2 / 2 - 0.023, hy, -math.pi / 2))):
        _wall_with_arch_hole(f"HP_T2_{s_idx}", w2 - 0.036, 0.046, h2, 0.112, 0.125, (px, py, zt2), gach_mat, white_pil, core, yaw=yaw, arch_segs=8, arch_shape="round")
    create_crisp_box("HP_T2Void", (0.24, 0.24, h2 * 0.85), (hx, hy, zt2 + h2 * 0.42), mat=m["dark_void"], parent=core)
    for sx in (-1, 1):
        for sy in (-1, 1):
            create_crisp_box(f"HP_Pil2_{sx}_{sy}", (0.040, 0.040, h2), (hx + sx * (w2 / 2 - 0.010), hy + sy * (w2 / 2 - 0.010), zt2 + h2 / 2), mat=white_pil, parent=core)
    # Bia vôi trắng HÒA PHONG THÁP phía trên cửa vòm tầng 2
    create_uv_box("HP_Plaque", (0.140, 0.010, 0.072), (hx, hy - w2 / 2 - 0.004, zt2 + h2 - 0.046), mat=bien_mat, parent=core)
    zc2 = zt2 + h2
    create_crisp_box("HP_Cornice2a", (w2 + 0.032, w2 + 0.032, 0.020), (hx, hy, zc2 + 0.010), mat=cornice_col, parent=core)
    create_crisp_box("HP_Cornice2b", (w2 + 0.046, w2 + 0.046, 0.016), (hx, hy, zc2 + 0.027), mat=gach_mat, parent=core)

    # Tầng 3 (0.315 × 0.315, cao 0.130) + 4 kìm góc vểnh + mái chóp bầu thấp bằng gạch!
    zt3, w3, h3 = zc2 + 0.035, 0.315, 0.130
    for s_idx, (px, py, yaw) in enumerate(((hx, hy - w3 / 2 + 0.020, 0.0), (hx, hy + w3 / 2 - 0.020, math.pi), (hx - w3 / 2 + 0.020, hy, math.pi / 2), (hx + w3 / 2 - 0.020, hy, -math.pi / 2))):
        _wall_with_arch_hole(f"HP_T3_{s_idx}", w3 - 0.030, 0.040, h3, 0.082, 0.078, (px, py, zt3), gach_mat, white_pil, core, yaw=yaw, arch_segs=6, arch_shape="round")
    create_crisp_box("HP_T3Void", (0.20, 0.20, h3 * 0.85), (hx, hy, zt3 + h3 * 0.42), mat=m["dark_void"], parent=core)
    for sx in (-1, 1):
        for sy in (-1, 1):
            create_crisp_box(f"HP_Pil3_{sx}_{sy}", (0.034, 0.034, h3), (hx + sx * (w3 / 2 - 0.008), hy + sy * (w3 / 2 - 0.008), zt3 + h3 / 2), mat=white_pil, parent=core)
            # 4 kìm góc đá trắng vểnh lên đặc trưng ở 4 góc mái (ref_02)
            kx_c, ky_c = hx + sx * (w3 / 2 + 0.014), hy + sy * (w3 / 2 + 0.014)
            create_cylinder(f"HP_CornerKnob_{sx}_{sy}", 0.016, 0.004, 0.048, 4, (kx_c, ky_c, zt3 + h3 + 0.020), rotation=(sy * 0.35, -sx * 0.35, math.pi / 4), mat=white_pil, parent=core, bevel=0.0)

    # Chóp bầu thấp rộng (4 mặt uốn khum kiểu vòm bầu cổ điển) + cổ chóp + nụ sen gạch
    zd = zt3 + h3
    create_crisp_box("HP_DomeRim", (w3 + 0.028, w3 + 0.028, 0.012), (hx, hy, zd + 0.006), mat=white_pil, parent=core)
    S.loft("HP_BellDome", [
        (zd + 0.012, S.rect(w3, w3, hx, hy)),
        (zd + 0.040, S.rect(w3 * 0.90, w3 * 0.90, hx, hy)),
        (zd + 0.072, S.rect(w3 * 0.72, w3 * 0.72, hx, hy)),
        (zd + 0.100, S.rect(w3 * 0.44, w3 * 0.44, hx, hy)),
        (zd + 0.115, S.rect(0.068, 0.068, hx, hy)),
    ], gach_mat, core, smooth=True)
    create_crisp_box("HP_FinialNeck", (0.068, 0.068, 0.022), (hx, hy, zd + 0.126), mat=gach_mat, parent=core)
    S.urn("HP_FinialBud", hx, hy, zd + 0.138, 0.048, gach_mat, core)
    return S.finish("bac_ninh_l2", keep={"tex_dau_gach": 384, "tex_dau_bien": 256})


ARCH_M1_SCENES = {
    "ha_noi_l2": build_ha_noi_l2,
    "hue_l3": build_hue_l3,
    "khanh_hoa_l2": build_khanh_hoa_l2,
    "lam_dong_l3": build_lam_dong_l3,
    "hai_phong_l1": build_hai_phong_l1,
    "quang_ngai_l1": build_quang_ngai_l1,
    "bac_ninh_l2": build_bac_ninh_l2,
}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for lid in (args or ARCH_M1_SCENES):
        ARCH_M1_SCENES[lid]()
