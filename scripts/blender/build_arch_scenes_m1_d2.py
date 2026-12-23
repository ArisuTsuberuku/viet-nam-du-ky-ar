"""
Mức 1 · Đợt 2 (RV-045): Bộ Chùa Khmer & Tháp Chăm + 5 công trình:
  1. vinh_long_l2  — Chùa Âng (Trà Vinh)
  2. can_tho_l2    — Chùa Dơi / Chùa Mã Tộc (Sóc Trăng / Cần Thơ)
  3. ca_mau_l3     — Chùa Xiêm Cán (Bạc Liêu / Cà Mau)
  4. dak_lak_l1    — Tháp Nhạn (Tuy Hòa)
  5. gia_lai_l1    — Tháp Đôi Quy Nhơn (Bình Định / Gia Lai)

Cung cấp luôn kit `build_khmer_sanctuary` & `build_cham_kalan` để Mức 2 tái sử dụng
nhất quán vân gạch Chăm cho 4 tháp Chăm (`khanh_hoa_l3`, `khanh_hoa_l1`, `lam_dong_l1`, `tay_ninh_l1`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from mathutils import Vector

from kitbash_vn_arch import create_crisp_box, create_stepped_stairs, create_uv_box, create_waving_flag
from kitbash_vn_hd_extra import create_b2_tree
from kitbash_vn_highdetail import create_sculpted_rock_mound, create_sculpted_wave_sea
from lib_diorama import create_cylinder

import build_statue_scenes as S
from build_arch_scenes_m1 import _wall_with_arch_hole


# ---------------------------------------------------------------------------
# KIT 1: CHÙA KHMER ĐA TẦNG MÁI (dùng riêng cấu hình khác nhau cho 3 chùa)
# ---------------------------------------------------------------------------
def _khmer_gable_roof(name, cx, cy, w, d, z_eave, z_ridge, mat_tile, mat_gold, mat_gable, parent, over_y=0.024):
    """Tạo 1 tầng mái Khmer 2 dốc cao nhọn đặc trưng + đầu hồi tam giác phù điêu vàng + sừng chofa."""
    hw, hd = w / 2.0, d / 2.0 + over_y
    zm = z_eave + (z_ridge - z_eave) * 0.42
    xw_m = hw * 0.56
    # Dốc cong 2 cấp (mái trên dốc đứng, mái dưới hơi xòe) -> đúng silhouette chùa Khmer
    rf = [
        ([(cx - hw, cy - hd, z_eave), (cx - xw_m, cy - hd, zm), (cx - xw_m, cy + hd, zm), (cx - hw, cy + hd, z_eave)], [(0, 0), (1, 0), (1, 2.5), (0, 2.5)]),
        ([(cx - xw_m, cy - hd, zm), (cx, cy - hd, z_ridge), (cx, cy + hd, z_ridge), (cx - xw_m, cy + hd, zm)], [(0, 0), (1, 0), (1, 2.5), (0, 2.5)]),
        ([(cx + xw_m, cy + hd, zm), (cx + hw, cy + hd, z_eave), (cx + hw, cy - hd, z_eave), (cx + xw_m, cy - hd, zm)], [(0, 0), (1, 0), (1, 2.5), (0, 2.5)]),
        ([(cx, cy + hd, z_ridge), (cx + xw_m, cy + hd, zm), (cx + xw_m, cy - hd, zm), (cx, cy - hd, z_ridge)], [(0, 0), (1, 0), (1, 2.5), (0, 2.5)]),
    ]
    S.quads(f"{name}_Slope", rf, mat_tile, parent)
    # Đầu hồi tam giác nhọn trước (-Y) & sau (+Y) nhô sát mặt ngoài để mảng chạm nổi hiển thị rõ cả 4 góc!
    gf = [
        ([(cx - hw * 0.94, cy - hd - 0.002, z_eave), (cx + hw * 0.94, cy - hd - 0.002, z_eave), (cx, cy - hd - 0.002, z_ridge)], [(0.05, 0.04), (0.95, 0.04), (0.50, 0.96)]),
        ([(cx + hw * 0.94, cy + hd + 0.002, z_eave), (cx - hw * 0.94, cy + hd + 0.002, z_eave), (cx, cy + hd + 0.002, z_ridge)], [(0.05, 0.04), (0.95, 0.04), (0.50, 0.96)]),
    ]
    S.quads(f"{name}_Gable", gf, mat_gable, parent)
    # Thanh xà đáy đầu hồi mạ vàng tách biệt mảng chạm nổi khỏi phần hiên
    S.bars(f"{name}_GableSill", [
        ((cx - hw * 0.96, cy - hd - 0.003, z_eave), (cx + hw * 0.96, cy - hd - 0.003, z_eave)),
        ((cx - hw * 0.96, cy + hd + 0.003, z_eave), (cx + hw * 0.96, cy + hd + 0.003, z_eave)),
    ], 0.008, mat_gold, parent)
    # Viền bờ nóc vàng + rìa diềm mái vàng + sừng chofa cong vút ở đỉnh trước/sau & 4 góc
    bars_list = [
        ((cx, cy - hd, z_ridge + 0.004), (cx, cy + hd, z_ridge + 0.004)),
        ((cx - hw, cy - hd, z_eave), (cx, cy - hd, z_ridge + 0.004)),
        ((cx + hw, cy - hd, z_eave), (cx, cy - hd, z_ridge + 0.004)),
        ((cx - hw, cy + hd, z_eave), (cx, cy + hd, z_ridge + 0.004)),
        ((cx + hw, cy + hd, z_eave), (cx, cy + hd, z_ridge + 0.004)),
    ]
    for sy_t in (cy - hd, cy + hd):
        # chofa cong nhọn ở đỉnh đầu hồi
        bars_list.append(((cx, sy_t, z_ridge + 0.004), (cx, sy_t + (-0.020 if sy_t < cy else 0.020), z_ridge + 0.056)))
        # đuôi rồng cong 2 góc mái
        for sx in (-1, 1):
            bars_list.append(((cx + sx * hw, sy_t, z_eave), (cx + sx * (hw + 0.018), sy_t + (-0.010 if sy_t < cy else 0.010), z_eave + 0.028)))
    S.bars(f"{name}_GoldTrim", bars_list, 0.0065, mat_gold, parent)


def build_khmer_sanctuary(
    name: str,
    loc,
    w: float,
    d: float,
    h_wall: float,
    mat_wall,
    mat_tile,
    mat_gold,
    mat_gable,
    mat_base,
    parent,
    colonnade: bool = False,
    center_spire: bool = False,
    spire_h: float = 0.24,
    tier_count: int = 3,
):
    """Dựng chính điện chùa Khmer chuẩn tỷ lệ: bệ tam cấp, hàng cột hiên, 3 tầng mái chóp nhọn & đầu hồi vàng."""
    cx, cy, z0 = loc
    # Bệ sen đá / tam cấp 2 tầng
    h_b1, h_b2 = 0.036, 0.044
    create_crisp_box(f"{name}_Plinth1", (w + 0.16, d + 0.18, h_b1), (cx, cy, z0 + h_b1 / 2), mat=mat_base, parent=parent)
    create_crisp_box(f"{name}_Plinth2", (w + 0.09, d + 0.10, h_b2), (cx, cy, z0 + h_b1 + h_b2 / 2), mat=mat_wall, parent=parent)
    zf = z0 + h_b1 + h_b2
    create_stepped_stairs(f"{name}_Stairs", w * 0.44, 0.11, h_b1 + h_b2, steps=4, location=(cx, cy - d / 2 - 0.11, z0), mat_step=mat_base, with_walls=True, with_posts=False, parent=parent)
    # 2 đầu rắn Naga vàng ở chân cầu thang
    for sx in (-1, 1):
        nx = cx + sx * (w * 0.24)
        ny = cy - d / 2 - 0.165
        create_cylinder(f"{name}_NagaBody_{sx}", 0.012, 0.010, 0.045, 6, (nx, ny, z0 + 0.024), mat=mat_gold, parent=parent, bevel=0.0)
        create_cylinder(f"{name}_NagaHood_{sx}", 0.022, 0.014, 0.032, 7, (nx, ny - 0.004, z0 + 0.056), rotation=(0.25, 0, 0), mat=mat_gold, parent=parent, bevel=0.0)

    # Thân chính điện + hàng cột hiên quanh ngoài nếu colonnade=True (Chùa Dơi!) hoặc cột hiên trước
    if colonnade:
        core_w, core_d = w * 0.74, d * 0.76
        create_crisp_box(f"{name}_Body", (core_w, core_d, h_wall), (cx, cy, zf + h_wall / 2), mat=mat_wall, parent=parent)
        # Hàng cột vàng-trắng bao quanh cả 4 mặt chính điện
        px, py = w * 0.46, d * 0.46
        n_side = 5
        for k in range(n_side):
            yy = cy - py + k * (2 * py / (n_side - 1))
            for sx in (-1, 1):
                create_cylinder(f"{name}_ColS_{sx}_{k}", 0.012, 0.010, h_wall, 8, (cx + sx * px, yy, zf + h_wall / 2), mat=mat_gold, parent=parent, bevel=0.0)
                create_crisp_box(f"{name}_CapS_{sx}_{k}", (0.028, 0.028, 0.016), (cx + sx * px, yy, zf + h_wall - 0.008), mat=mat_gold, parent=parent)
        for k in range(1, 3):
            xx = cx - px + k * (2 * px / 3.0)
            for sy in (-1, 1):
                create_cylinder(f"{name}_ColE_{sy}_{k}", 0.012, 0.010, h_wall, 8, (xx, cy + sy * py, zf + h_wall / 2), mat=mat_gold, parent=parent, bevel=0.0)
        door_y = cy - core_d / 2 - 0.006
    else:
        create_crisp_box(f"{name}_Body", (w * 0.90, d * 0.88, h_wall), (cx, cy, zf + h_wall / 2), mat=mat_wall, parent=parent)
        # 4 cột mặt tiền + viền cột giả dọc hông
        for k, colx in enumerate((-w * 0.36, -w * 0.16, w * 0.16, w * 0.36)):
            create_cylinder(f"{name}_FrontCol_{k}", 0.013, 0.010, h_wall, 8, (cx + colx, cy - d * 0.47, zf + h_wall / 2), mat=mat_gold, parent=parent, bevel=0.0)
        for k in range(4):
            yy = cy - d * 0.32 + k * (d * 0.21)
            for sx in (-1, 1):
                create_crisp_box(f"{name}_Pil_{sx}_{k}", (0.014, 0.018, h_wall * 0.94), (cx + sx * w * 0.452, yy, zf + h_wall / 2), mat=mat_gold, parent=parent)
        door_y = cy - d * 0.44 - 0.006

    # Cửa chính & cửa sổ khung chóp vàng Khmer
    create_crisp_box(f"{name}_MainDoorFr", (w * 0.24, 0.012, h_wall * 0.72), (cx, door_y, zf + h_wall * 0.36), mat=mat_gold, parent=parent)
    create_crisp_box(f"{name}_MainDoor", (w * 0.17, 0.015, h_wall * 0.64), (cx, door_y - 0.002, zf + h_wall * 0.32), mat=S.mat9(f"{name}_reddoor", (0.36, 0.05, 0.04), 0.55), parent=parent)
    for k in range(3):
        wy_ = cy - d * 0.24 + k * (d * 0.24)
        for sx in (-1, 1):
            wx_ = cx + sx * (w * 0.372 if colonnade else w * 0.454)
            create_crisp_box(f"{name}_WinFr_{sx}_{k}", (0.010, 0.040, h_wall * 0.48), (wx_, wy_, zf + h_wall * 0.52), mat=mat_gold, parent=parent)
            create_crisp_box(f"{name}_WinIn_{sx}_{k}", (0.013, 0.026, h_wall * 0.36), (wx_, wy_, zf + h_wall * 0.52), mat=S.mat9(f"{name}_wdark", (0.14, 0.06, 0.04), 0.7), parent=parent)

    # Mái đa tầng xếp lớp chồng diêm đặc trưng kiến trúc Khmer (mái ngoài rộng, mái trong nhô cao)
    zt = zf + h_wall
    roof_h_step = 0.088
    top_z = zt
    for t in range(tier_count):
        sc_w = 1.0 - t * 0.22
        sc_d = 1.0 - t * 0.14
        z_ev = zt + t * 0.042
        z_rg = z_ev + roof_h_step * (1.0 - t * 0.10) + 0.036
        _khmer_gable_roof(
            f"{name}_RoofT{t}",
            cx,
            cy,
            (w + 0.10) * sc_w,
            (d + 0.06) * sc_d,
            z_ev,
            z_rg,
            mat_tile,
            mat_gold,
            mat_gable,
            parent,
        )
        top_z = z_rg

    # Nếu có tháp nhọn giữa nóc (Chùa Xiêm Cán: "tháp nhọn giữa nóc"!)
    if center_spire:
        S.loft(
            f"{name}_CenterSpire",
            [
                (top_z - 0.012, S.rect(0.088, 0.088, cx, cy)),
                (top_z + spire_h * 0.22, S.rect(0.066, 0.066, cx, cy)),
                (top_z + spire_h * 0.52, S.rect(0.042, 0.042, cx, cy)),
                (top_z + spire_h * 0.78, S.rect(0.022, 0.022, cx, cy)),
                (top_z + spire_h, S.rect(0.005, 0.005, cx, cy)),
            ],
            mat_gold,
            parent,
        )


def _khmer_stupa(name: str, loc, scale: float, mat_body, mat_gold, parent):
    """Bảo tháp Khmer nhỏ (Chedei) hình chuông giật cấp nhọn thanh thoát."""
    cx, cy, z0 = loc
    s = scale
    secs = [
        (z0, S.rect(0.11 * s, 0.11 * s, cx, cy)),
        (z0 + 0.04 * s, S.rect(0.092 * s, 0.092 * s, cx, cy)),
        (z0 + 0.09 * s, S.rect(0.072 * s, 0.072 * s, cx, cy)),
        (z0 + 0.14 * s, S.rect(0.048 * s, 0.048 * s, cx, cy)),
        (z0 + 0.22 * s, S.rect(0.020 * s, 0.020 * s, cx, cy)),
        (z0 + 0.30 * s, S.rect(0.005 * s, 0.005 * s, cx, cy)),
    ]
    S.loft(f"{name}_Body", secs[:3], mat_body, parent)
    S.loft(f"{name}_Spire", secs[2:], mat_gold, parent)


# ---------------------------------------------------------------------------
# KIT 2: BỘ THÁP CHĂM DÙNG CHUNG (cho cả M1 Đợt 2 & 4 tháp M2)
# Dùng `tex_cham_gach.png`, trụ đứng đắp nổi, sảnh nhô cửa vòm hướng Đông,
# 3 cửa giả, và 2 kiểu chóp đỉnh: `stepped_lotus` (chuẩn) / `curved_binh_dinh` (Tháp Đôi).
# ---------------------------------------------------------------------------
def build_cham_kalan(
    name: str,
    loc,
    base_w: float,
    body_h: float,
    mat_brick,
    mat_dark,
    mat_stone,
    parent,
    porch_dir: str = "-y",
    roof_style: str = "stepped_lotus",
    tiers: int = 3,
):
    """Dựng một ngọn tháp Chăm cổ bằng gạch nung thật với sảnh nhô, trụ gờ dọc, 3 cửa giả & mái tầng."""
    cx, cy, z0 = loc
    # Bệ đá-gạch giật cấp chân tháp
    hb = max(0.028, base_w * 0.12)
    create_crisp_box(f"{name}_Plinth", (base_w + 0.055, base_w + 0.055, hb), (cx, cy, z0 + hb / 2), mat=mat_stone, parent=parent)
    zb = z0 + hb

    # Thân Kalan vuông có các dải trụ gạch dọc (pilasters) 4 mặt tạo rãnh bóng đổ thật
    create_uv_box(f"{name}_Body", (base_w, base_w, body_h), (cx, cy, zb + body_h / 2), mat=mat_brick, parent=parent, uv_scale=(2.0, 2.2))
    # Hệ cột áp tường 4 mặt & gờ giật giữa thân
    pil_w = base_w * 0.11
    for side in range(4):
        yaw = side * math.pi / 2.0
        for off in (-base_w * 0.37, -base_w * 0.16, base_w * 0.16, base_w * 0.37):
            px = cx + math.cos(yaw) * off + math.sin(yaw) * (base_w * 0.505)
            py = cy + math.sin(yaw) * off - math.cos(yaw) * (base_w * 0.505)
            create_uv_box(f"{name}_Pil_{side}_{off:.2f}", (pil_w, 0.014, body_h * 0.96), (px, py, zb + body_h * 0.48), rotation=(0, 0, yaw), mat=mat_brick, parent=parent, uv_scale=(0.5, 2.0))

    # Gờ cổ mái diềm giật cấp trên đỉnh thân chính
    zc = zb + body_h
    create_uv_box(f"{name}_Neck1", (base_w + 0.026, base_w + 0.026, 0.018), (cx, cy, zc + 0.009), mat=mat_brick, parent=parent, uv_scale=(2.2, 0.4))
    create_uv_box(f"{name}_Neck2", (base_w + 0.042, base_w + 0.042, 0.018), (cx, cy, zc + 0.026), mat=mat_brick, parent=parent, uv_scale=(2.2, 0.4))

    # Tiền sảnh nhô cửa vòm rỗng mặt trước (-Y mặc định) + 3 cửa giả mặt còn lại
    pw, ph = base_w * 0.58, body_h * 0.72
    pd = base_w * 0.24
    porch_yaw = 0.0 if porch_dir == "-y" else (math.pi / 2 if porch_dir == "+x" else 0.0)
    dx_p = math.sin(porch_yaw) * (base_w / 2.0 + pd / 2.0)
    dy_p = -math.cos(porch_yaw) * (base_w / 2.0 + pd / 2.0)
    _wall_with_arch_hole(f"{name}_Porch", pw, pd, ph, pw * 0.42, ph * 0.62, (cx + dx_p, cy + dy_p, zb), mat_brick, None, parent, yaw=porch_yaw, arch_segs=6, arch_shape="pointed")
    # Ruột cửa tối + tam giác vòm nhọn trên sảnh nhô
    create_crisp_box(f"{name}_PorchVoid", (pw * 0.40, pd * 0.55, ph * 0.58), (cx + dx_p * 0.85, cy + dy_p * 0.85, zb + ph * 0.29), rotation=(0, 0, porch_yaw), mat=mat_dark, parent=parent)
    S.loft(f"{name}_PorchGable", [(zb + ph, S.rect(pw * 0.96, pd * 0.94, cx + dx_p, cy + dy_p)), (zb + ph + 0.068, S.rect(pw * 0.14, pd * 0.45, cx + dx_p, cy + dy_p))], mat_brick, parent)

    for fd_yaw in (porch_yaw + math.pi / 2, porch_yaw + math.pi, porch_yaw - math.pi / 2):
        fx = cx + math.sin(fd_yaw) * (base_w * 0.505)
        fy = cy - math.cos(fd_yaw) * (base_w * 0.505)
        create_uv_box(f"{name}_FalseDoor_{fd_yaw:.2f}", (base_w * 0.28, 0.024, body_h * 0.58), (fx, fy, zb + body_h * 0.29), rotation=(0, 0, fd_yaw), mat=mat_brick, parent=parent)
        S.loft(f"{name}_FDGable_{fd_yaw:.2f}", [(zb + body_h * 0.58, S.rect(base_w * 0.28, 0.028, fx, fy)), (zb + body_h * 0.72, S.rect(base_w * 0.05, 0.016, fx, fy))], mat_brick, parent)

    # Mái tầng tháp Chăm
    zt = zc + 0.035
    if roof_style == "curved_binh_dinh":
        # Tháp Đôi Quy Nhơn: khối mái cong vồng đặc kiểu Chăm - Bình Định (KHÔNG dùng vòng tròn xếp chồng!)
        h_crown = base_w * 0.92
        secs = [
            (zt, S.rect(base_w * 0.94, base_w * 0.94, cx, cy)),
            (zt + h_crown * 0.28, S.rect(base_w * 0.86, base_w * 0.86, cx, cy)),
            (zt + h_crown * 0.56, S.rect(base_w * 0.68, base_w * 0.68, cx, cy)),
            (zt + h_crown * 0.82, S.rect(base_w * 0.42, base_w * 0.42, cx, cy)),
            (zt + h_crown * 0.96, S.rect(base_w * 0.16, base_w * 0.16, cx, cy)),
            (zt + h_crown, S.rect(base_w * 0.06, base_w * 0.06, cx, cy)),
        ]
        S.loft(f"{name}_BinhDinhRoof", secs, mat_brick, parent, smooth=True)
        # 4 tháp góc cong nhẹ ở rìa cổ mái + chóp hoa đá nhỏ
        for sx in (-1, 1):
            for sy in (-1, 1):
                tx_c, ty_c = cx + sx * base_w * 0.42, cy + sy * base_w * 0.42
                S.loft(f"{name}_Ear_{sx}_{sy}", [(zt - 0.01, S.rect(base_w * 0.16, base_w * 0.16, tx_c, ty_c)), (zt + 0.065, S.rect(base_w * 0.04, base_w * 0.04, tx_c, ty_c))], mat_brick, parent)
        create_cylinder(f"{name}_StoneCap", base_w * 0.08, base_w * 0.02, 0.042, 8, (cx, cy, zt + h_crown + 0.02), mat=mat_stone, parent=parent, bevel=0.0)
        return zt + h_crown + 0.04
    else:
        # Kiểu Chăm cổ truyền thu nhỏ giật tầng vuông + 4 tháp góc mỗi tầng + chóp đá nhọn nhỏ
        cur_w = base_w * 0.78
        cur_z = zt
        for t in range(tiers):
            th = max(0.055, cur_w * 0.36)
            create_uv_box(f"{name}_Tier{t}", (cur_w, cur_w, th), (cx, cy, cur_z + th / 2), mat=mat_brick, parent=parent, uv_scale=(1.4, 0.8))
            create_uv_box(f"{name}_TierCap{t}", (cur_w + 0.022, cur_w + 0.022, 0.014), (cx, cy, cur_z + th + 0.007), mat=mat_brick, parent=parent)
            # 4 tháp góc nhỏ (corner turrets) quanh tầng
            tw = cur_w * 0.18
            for sx in (-1, 1):
                for sy in (-1, 1):
                    tx_c, ty_c = cx + sx * (cur_w * 0.56), cy + sy * (cur_w * 0.56)
                    S.loft(f"{name}_Tur_{t}_{sx}_{sy}", [(cur_z, S.rect(tw, tw, tx_c, ty_c)), (cur_z + th * 0.92, S.rect(tw * 0.25, tw * 0.25, tx_c, ty_c))], mat_brick, parent)
            cur_z += th + 0.014
            cur_w *= 0.72
        # Chóp thu nhỏ đỉnh tháp (chóp nhỏ, thanh lịch theo ảnh thật)
        S.loft(f"{name}_Crown", [(cur_z, S.rect(cur_w * 0.82, cur_w * 0.82, cx, cy)), (cur_z + 0.055, S.rect(cur_w * 0.26, cur_w * 0.26, cx, cy)), (cur_z + 0.085, S.rect(0.016, 0.016, cx, cy))], mat_brick, parent)
        create_cylinder(f"{name}_LotusTop", 0.018, 0.005, 0.030, 8, (cx, cy, cur_z + 0.095), mat=mat_stone, parent=parent, bevel=0.0)
        return cur_z + 0.11


# ===========================================================================
# 1. VĨNH LONG L2 — Chùa Âng (Trà Vinh)
# ===========================================================================
def build_vinh_long_l2():
    m, core, env = S.begin("vinh_long_l2")
    tile_red = S.tex9("ang_tile_r", "tex_khmer_ngoi_cam", 0.55)
    tile_gold = S.tex9("ang_tile_g", "tex_khmer_tile_gold", 0.42, 0.12)
    gable_mat = S.tex9("ang_gable", "tex_khmer_gable_ang", 0.34, 0.32)
    wall_ochre = S.mat9("ang_wall", (0.88, 0.60, 0.13), 0.70)
    gold_trim = S.mat9("ang_gold", (0.82, 0.62, 0.16), 0.32, 0.55)
    water_jade = S.mat9("ang_water", (0.06, 0.20, 0.18), 0.12)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("TempleYard", (1.18, 0.86, 0.012), (0, 0.14, 0.046), mat=m["ashlar"], parent=env)
    create_sculpted_wave_sea("LotusMoat", 1.54, 0.24, thickness=0.038, seg_x=18, seg_y=6, amp=0.004, location=(0, -0.49, 0.008), mat=water_jade, parent=env)
    for lx in (-0.52, -0.32, 0.32, 0.52):
        create_cylinder(f"Pad_{lx:.2f}", 0.028, 0.028, 0.006, 7, (lx, -0.49, 0.047), mat=m["leaf_moss"], parent=env, bevel=0.0)
    # Cây cổ thụ vườn chùa Âng (S.bushy_tree không dùng props ngoài)
    for k, (tx, ty) in enumerate(((-0.62, 0.40), (0.62, 0.40), (-0.64, -0.14), (0.64, -0.14))):
        S.bushy_tree(f"SaoTree_{k}", 0.28, 0.125, (tx, ty, 0.04), m, env, seed=601 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])

    create_crisp_box("Bridge", (0.24, 0.26, 0.026), (0, -0.48, 0.052), mat=m["stone"], parent=core)
    S.railing("BrRailL", [(-0.11, -0.60, 0.065), (-0.11, -0.35, 0.065)], 0.036, gold_trim, core, step=0.05, w=0.007, mids=1)
    S.railing("BrRailR", [(0.11, -0.60, 0.065), (0.11, -0.35, 0.065)], 0.036, gold_trim, core, step=0.05, w=0.007, mids=1)

    build_khmer_sanctuary(
        "ChuaAngWat",
        (0, 0.14, 0.052),
        w=0.46,
        d=0.62,
        h_wall=0.19,
        mat_wall=wall_ochre,
        mat_tile=tile_red,
        mat_gold=gold_trim,
        mat_gable=gable_mat,
        mat_base=m["stone"],
        parent=core,
        colonnade=False,
        center_spire=False,
        tier_count=3,
    )
    # Điểm nhấn chùa Âng: các bảo tháp nhỏ màu vàng (chedei vàng) chầu hai bên sân
    for sx in (-1, 1):
        _khmer_stupa(f"GoldStupaFront_{sx}", (sx * 0.42, -0.22, 0.052), 1.05, wall_ochre, tile_gold, core)
        _khmer_stupa(f"GoldStupaMid_{sx}", (sx * 0.46, 0.16, 0.052), 0.78, wall_ochre, gold_trim, core)
    return S.finish("vinh_long_l2", keep={"tex_khmer_tile_red": 256, "tex_khmer_tile_gold": 256, "tex_khmer_gable_ang": 256})


# ===========================================================================
# 2. CẦN THƠ L2 — Chùa Dơi (Chùa Mã Tộc, Sóc Trăng / Cần Thơ)
# ===========================================================================
def build_can_tho_l2():
    m, core, env = S.begin("can_tho_l2")
    tile_green = S.tex9("doi_tile_g", "tex_khmer_tile_gold", 0.46)
    gable_mat = S.tex9("doi_gable", "tex_khmer_gable", 0.36, 0.35)
    wall_cream = S.mat9("doi_wall", (0.82, 0.74, 0.42), 0.70)
    gold_trim = S.mat9("doi_gold", (0.86, 0.66, 0.14), 0.30, 0.58)
    yard_stone = S.mat9("doi_yard", (0.62, 0.60, 0.55), 0.86)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("Court", (1.16, 1.04, 0.014), (0, 0.02, 0.047), mat=yard_stone, parent=env)
    # Rừng cây cao xum xuê đặc trưng nơi hàng nghìn con dơi đậu quanh chùa
    for k, (tx, ty, ht) in enumerate(((-0.62, 0.44, 0.34), (0.62, 0.44, 0.34), (-0.64, 0.06, 0.30), (0.64, 0.06, 0.30), (-0.60, -0.34, 0.25), (0.60, -0.34, 0.25), (-0.36, 0.49, 0.31), (0.36, 0.49, 0.31))):
        S.bushy_tree(f"BatTree_{k}", ht, 0.125, (tx, ty, 0.040), m, env, seed=621 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])

    # Chính điện Chùa Dơi: có HÀNG CỘT BAO QUANH 4 MẶT & MÁI VIỀN XANH VÀNG
    build_khmer_sanctuary(
        "ChuaDoiWat",
        (0, 0.06, 0.054),
        w=0.52,
        d=0.66,
        h_wall=0.20,
        mat_wall=wall_cream,
        mat_tile=tile_green,
        mat_gold=gold_trim,
        mat_gable=gable_mat,
        mat_base=yard_stone,
        parent=core,
        colonnade=True,
        center_spire=False,
        tier_count=3,
    )
    for sx in (-1, 1):
        _khmer_stupa(f"DoiChedei_{sx}", (sx * 0.42, -0.36, 0.054), 0.92, wall_cream, gold_trim, core)
    return S.finish("can_tho_l2", keep={"tex_khmer_tile_gold": 256, "tex_khmer_gable": 192})


# ===========================================================================
# 3. CÀ MAU L3 — Chùa Xiêm Cán (Bạc Liêu / Cà Mau)
# ===========================================================================
def build_ca_mau_l3():
    m, core, env = S.begin("ca_mau_l3")
    tile_pink = S.tex9("xc_tile_r", "tex_khmer_ngoi_cam", 0.55)
    gable_mat = S.tex9("xc_gable", "tex_khmer_gable_xc", 0.34, 0.25)
    wall_ochre = S.mat9("xc_wall", (0.80, 0.56, 0.30), 0.68)
    gold_trim = S.mat9("xc_gold", (0.88, 0.66, 0.14), 0.28, 0.62)
    maroon = S.mat9("xc_maroon", (0.48, 0.12, 0.10), 0.60)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("Plaza", (1.22, 1.06, 0.014), (0, 0.04, 0.047), mat=m["ashlar"], parent=env)
    for sx in (-1, 1):
        S.create_palm(f"XC_Palm_{sx}", 0.28, (sx * 0.62, -0.26, 0.040), m["wood_dark"], m["leaf"], env, seed=641 + sx, fronds=8)
        S.bushy_tree(f"XC_Tree_{sx}", 0.25, 0.115, (sx * 0.62, 0.38, 0.040), m, env, seed=651 + sx, leaf=m["leaf_moss"])

    # Chính điện Xiêm Cán: mái đỏ hồng rực rỡ, đầu hồi chạm 5 tượng Phật vàng nổi bật, THÁP NHỌN CAO Ở GIỮA NÓC!
    build_khmer_sanctuary(
        "XiemCanWat",
        (0, 0.10, 0.054),
        w=0.46,
        d=0.60,
        h_wall=0.20,
        mat_wall=wall_ochre,
        mat_tile=tile_pink,
        mat_gold=gold_trim,
        mat_gable=gable_mat,
        mat_base=m["stone"],
        parent=core,
        colonnade=False,
        center_spire=True,
        spire_h=0.25,
        tier_count=3,
    )
    # Sảnh đầu hồi tiền đường nhô ra phía trước (-Y) khoe mảng chạm 5 tượng Phật vàng rực rỡ (đúng ca_mau_l3/ref_01.jpg!)
    _khmer_gable_roof("XiemCanPorchRoof", 0.0, -0.21, 0.32, 0.18, 0.295, 0.445, tile_pink, gold_trim, gable_mat, core, over_y=0.018)
    # Cổng Tam Quan Xiêm Cán 3 tháp nhọn mặt trước sân
    for sx in (-0.20, 0.0, 0.20):
        h_c = 0.21 if abs(sx) < 0.01 else 0.16
        if abs(sx) > 0.01:
            create_crisp_box(f"GatePillar_{sx:.2f}", (0.046, 0.046, h_c), (sx, -0.46, 0.054 + h_c / 2), mat=wall_ochre, parent=core)
        _khmer_stupa(f"GateSpire_{sx:.2f}", (sx, -0.46, 0.054 + (0.21 if abs(sx) < 0.01 else h_c)), 0.52 if abs(sx) < 0.01 else 0.38, maroon, gold_trim, core)
    create_crisp_box("GateBeam", (0.48, 0.048, 0.044), (0, -0.46, 0.054 + 0.185), mat=maroon, parent=core)
    create_crisp_box("GateArchTrim", (0.44, 0.054, 0.018), (0, -0.46, 0.054 + 0.212), mat=gold_trim, parent=core)
    return S.finish("ca_mau_l3", keep={"tex_khmer_tile_red": 256, "tex_khmer_gable_xc": 256})


# ===========================================================================
# 4. ĐẮK LẮK L1 — Tháp Nhạn (Tuy Hòa)
# ===========================================================================
def build_dak_lak_l1():
    m, core, env = S.begin("dak_lak_l1")
    cham_mat = S.tex9("nhan_cham", "tex_cham_cam", 0.88)
    dark_void = S.mat9("nhan_dark", (0.06, 0.05, 0.04), 0.92)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_sculpted_rock_mound("NhanHill", 0.92, 0.78, 0.22, subdivisions=18, noise_amp=0.07, seed=671, location=(0, 0.08, 0.030), mat=m["leaf_moss"], parent=env, flat_top_ratio=0.58)
    create_crisp_box("TopTerrace", (0.64, 0.60, 0.032), (0, 0.08, 0.236), mat=m["stone"], parent=core)
    for k, (tx, ty) in enumerate(((-0.62, 0.42), (0.62, 0.42), (-0.60, -0.34), (0.60, -0.34))):
        S.bushy_tree(f"NhanTree_{k}", 0.24, 0.11, (tx, ty, 0.040), m, env, seed=671 + k, leaf=m["leaf_moss"] if k % 2 else m["leaf"])

    create_stepped_stairs("NhanSteps", 0.24, 0.26, 0.21, steps=6, location=(0, -0.38, 0.040), mat_step=m["stone"], with_walls=True, parent=core)
    # Tháp Nhạn: thân vuông to, đồ sộ, gạch Chăm cổ, các tầng thu dần & chóp nhỏ
    build_cham_kalan("ThapNhan", (0, 0.08, 0.252), base_w=0.40, body_h=0.38, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="stepped_lotus", tiers=3)
    S.world_uv(cham_mat, k=3.6)
    S.world_uv(m["leaf_moss"], k=2.4)
    return S.finish("dak_lak_l1", keep={"tex_cham_gach": 384})


# ===========================================================================
# 5. GIA LAI L1 — Tháp Đôi Quy Nhơn (Bình Định)
# ===========================================================================
def build_gia_lai_l1():
    m, core, env = S.begin("gia_lai_l1")
    cham_mat = S.tex9("doiq_cham", "tex_cham_do", 0.88)
    dark_void = S.mat9("doiq_dark", (0.06, 0.05, 0.04), 0.92)
    yard_brick = S.mat9("doiq_yard", (0.58, 0.54, 0.48), 0.88)

    create_crisp_box("Ground", (1.56, 1.24, 0.040), (0, 0, 0.020), mat=m["grass"], parent=env)
    create_crisp_box("BrickYard", (1.16, 0.82, 0.022), (0, 0.04, 0.051), mat=yard_brick, parent=env)
    create_stepped_stairs("YardSteps", 0.42, 0.08, 0.024, steps=2, location=(0, -0.41, 0.040), mat_step=m["stone"], with_walls=False, with_posts=False, parent=env)
    for sx in (-1, 1):
        S.create_palm(f"TD_Palm_{sx}", 0.27, (sx * 0.62, -0.26, 0.040), m["wood_dark"], m["leaf"], env, seed=691 + sx, fronds=8)
        S.bushy_tree(f"TD_Tree_{sx}", 0.25, 0.115, (sx * 0.62, 0.38, 0.040), m, env, seed=695 + sx, leaf=m["leaf_moss"])

    # Cặp Tháp Đôi: thân vuông cao + mái vồng đặc Bình Định (BẮC cao hơn, NAM thấp hơn chút)
    build_cham_kalan("ThapDoi_Bac", (-0.23, 0.05, 0.062), base_w=0.33, body_h=0.44, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="curved_binh_dinh")
    build_cham_kalan("ThapDoi_Nam", (0.23, 0.05, 0.062), base_w=0.29, body_h=0.37, mat_brick=cham_mat, mat_dark=dark_void, mat_stone=m["stone"], parent=core, roof_style="curved_binh_dinh")
    S.world_uv(cham_mat, k=3.6)
    return S.finish("gia_lai_l1", keep={"tex_cham_gach": 384})


ARCH_M1_D2_SCENES = {
    "vinh_long_l2": build_vinh_long_l2,
    "can_tho_l2": build_can_tho_l2,
    "ca_mau_l3": build_ca_mau_l3,
    "dak_lak_l1": build_dak_lak_l1,
    "gia_lai_l1": build_gia_lai_l1,
}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for lid in (args or ARCH_M1_D2_SCENES):
        ARCH_M1_D2_SCENES[lid]()
