"""
Sinh texture bản đồ địa hình nổi (Shaded Relief + Bathymetry) 2048x2048 và bản đồ độ cao
1024x1024 cho Sa bàn Monopoly Việt 3D theo góc xoay chéo -40° khớp 100% với UV Blender.

Xuất ra:
  - public/assets/vietnam_relief_2048.webp
  - public/assets/vietnam_relief_bump_1024.webp
"""
import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(THIS_DIR, ".."))
MAP_JSON = os.path.join(REPO_ROOT, "data", "vn_provinces_34_simplified.json")
OUT_COLOR = os.path.join(REPO_ROOT, "public", "assets", "vietnam_relief_2048.webp")
OUT_BUMP = os.path.join(REPO_ROOT, "public", "assets", "vietnam_relief_bump_1024.webp")

SIZE = 2048
BUMP_SIZE = 1024
SEED = 20261217

# Hằng số hình học đồng bộ tuyệt đối với build_rokr_board_48.py & scene3d.js
SEA_HALF = 18.95
SEA_SPAN = SEA_HALF * 2.0  # 37.90
VN_ANGLE_DEG = -40.0
VN_ANGLE_RAD = math.radians(VN_ANGLE_DEG)
VN_COS = math.cos(VN_ANGLE_RAD)
VN_SIN = math.sin(VN_ANGLE_RAD)
VN_SCALE_BASE = 0.54
C_BASE = (-0.6, 0.5)
OLD_VN_SCALE = 0.45
OLD_C_BASE = (-1.2, 0.8)


def remap_old_world(wx, wz, edge_clamp=19.5):
    """Quy đổi tọa độ cũ (scale 0.45) sang sa bàn mới (scale 0.54), giữ sát mép ngoài khi >= 18.8."""
    ratio = VN_SCALE_BASE / OLD_VN_SCALE
    nx = edge_clamp if wx >= 18.8 else (-edge_clamp if wx <= -18.8 else C_BASE[0] + (wx - OLD_C_BASE[0]) * ratio)
    nz = edge_clamp if wz >= 18.8 else (-edge_clamp if wz <= -18.8 else C_BASE[1] + (wz - OLD_C_BASE[1]) * ratio)
    return (max(-edge_clamp, min(edge_clamp, nx)), max(-edge_clamp, min(edge_clamp, nz)))


def compute_vn_mid(provinces):
    rxs, rzs = [], []
    for p in provinces:
        for poly in p.get("rawPolys", []):
            for ring in poly:
                for x, y in ring:
                    rxs.append(x * VN_COS - y * VN_SIN)
                    rzs.append(x * VN_SIN + y * VN_COS)
    return ((min(rxs) + max(rxs)) * 0.5, (min(rzs) + max(rzs)) * 0.5)


def world_to_px(wx, wz, size=SIZE):
    return ((wx + SEA_HALF) / SEA_SPAN * size, (wz + SEA_HALF) / SEA_SPAN * size)


def chaikin_smooth(pts, iterations=3, closed=False):
    res = list(pts)
    if len(res) < 3:
        return res
    for _ in range(iterations):
        nxt = []
        if closed:
            n = len(res)
            for i in range(n):
                p0, p1 = res[i], res[(i + 1) % n]
                nxt.append((0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]))
                nxt.append((0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1]))
        else:
            nxt.append(res[0])
            for i in range(len(res) - 1):
                p0, p1 = res[i], res[i + 1]
                if i > 0:
                    nxt.append((0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]))
                if i < len(res) - 2:
                    nxt.append((0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1]))
            nxt.append(res[-1])
        res = nxt
    return res


def clean_island_rings(rings):
    cleaned = []
    for r in rings or []:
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


def make_fbm(size, octaves_weights, rng, ridged=False):
    acc = np.zeros((size, size), dtype=np.float32)
    w_sum = 0.0
    for grid_res, weight in octaves_weights:
        noise = rng.random((grid_res, grid_res), dtype=np.float32)
        im = Image.fromarray((noise * 255.0).astype(np.uint8), mode="L")
        up = np.asarray(im.resize((size, size), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0
        if ridged:
            up = 1.0 - np.abs(up * 2.0 - 1.0)
            up = up * up
        acc += up * weight
        w_sum += weight
    return np.clip(acc / max(1e-6, w_sum), 0.0, 1.0)


def blur_mask(mask_f32, radius):
    im = Image.fromarray(np.clip(mask_f32 * 255.0, 0, 255).astype(np.uint8), mode="L")
    bl = im.filter(ImageFilter.GaussianBlur(radius=radius))
    return np.asarray(bl, dtype=np.float32) / 255.0


def lerp_lut(val, stops):
    """Ánh xạ giá trị float [0..1] sang RGB theo bảng màu liên tục."""
    val = np.clip(val, 0.0, 1.0)
    out = np.zeros(val.shape + (3,), dtype=np.float32)
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        m = (val >= t0) & (val <= t1) if i == len(stops) - 2 else (val >= t0) & (val < t1)
        alpha = np.clip((val - t0) / max(1e-6, t1 - t0), 0.0, 1.0)[..., None]
        c0_arr = np.array(c0, dtype=np.float32)
        c1_arr = np.array(c1, dtype=np.float32)
        out = np.where(m[..., None], c0_arr * (1.0 - alpha) + c1_arr * alpha, out)
    return out


def load_font(size_px, bold=True, italic=False):
    candidates = []
    if bold and italic:
        candidates = ["C:\\Windows\\Fonts\\segoeuiz.ttf", "C:\\Windows\\Fonts\\arialbi.ttf"]
    elif bold:
        candidates = ["C:\\Windows\\Fonts\\segoeuib.ttf", "C:\\Windows\\Fonts\\tahomabd.ttf", "C:\\Windows\\Fonts\\arialbd.ttf"]
    elif italic:
        candidates = ["C:\\Windows\\Fonts\\segoeuii.ttf", "C:\\Windows\\Fonts\\ariali.ttf"]
    else:
        candidates = ["C:\\Windows\\Fonts\\segoeui.ttf", "C:\\Windows\\Fonts\\tahoma.ttf", "C:\\Windows\\Fonts\\arial.ttf"]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size_px)
    return ImageFont.load_default()


def draw_rotated_label(base_rgba, world_xy, lines, font, fill_rgba, stroke_rgba, stroke_w=3, angle_deg=45.0, line_spacing=4):
    px, py = world_to_px(world_xy[0], world_xy[1], SIZE)
    tmp = Image.new("RGBA", (640, 240), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    text = "\n".join(lines) if isinstance(lines, (list, tuple)) else str(lines)
    bbox = d.multiline_textbbox((320, 120), text, font=font, anchor="mm", align="center", spacing=line_spacing, stroke_width=stroke_w)
    w = int(math.ceil(max(8, bbox[2] - bbox[0] + stroke_w * 4 + 16)))
    h = int(math.ceil(max(8, bbox[3] - bbox[1] + stroke_w * 4 + 16)))
    patch = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dp = ImageDraw.Draw(patch)
    dp.multiline_text(
        (w * 0.5, h * 0.5),
        text,
        font=font,
        fill=fill_rgba,
        stroke_fill=stroke_rgba,
        stroke_width=stroke_w,
        anchor="mm",
        align="center",
        spacing=line_spacing,
    )
    rot = patch.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    ox = int(round(px - rot.width * 0.5))
    oy = int(round(py - rot.height * 0.5))
    base_rgba.alpha_composite(rot, (ox, oy))


def main():
    with open(MAP_JSON, "r", encoding="utf-8") as f:
        map_data = json.load(f)

    rng = np.random.default_rng(SEED)
    provinces = map_data["provinces"]
    mid_rx, mid_rz = compute_vn_mid(provinces)

    def raw_to_world(x, y):
        rx = x * VN_COS - y * VN_SIN
        rz = x * VN_SIN + y * VN_COS
        return (C_BASE[0] + (rx - mid_rx) * VN_SCALE_BASE, C_BASE[1] + (rz - mid_rz) * VN_SCALE_BASE)

    def raw_to_px(x, y):
        wx, wz = raw_to_world(x, y)
        return world_to_px(wx, wz, SIZE)

    # =========================================================================
    # 1. TẠO MASK ĐẤT LIỀN VIỆT NAM, 34 TỈNH, ĐÔNG DƯƠNG, NAM TRUNG QUỐC & ĐẢO
    # =========================================================================
    vn_mask_img = Image.new("L", (SIZE, SIZE), 0)
    dv = ImageDraw.Draw(vn_mask_img)

    elev_bias_img = Image.new("L", (SIZE, SIZE), 60)
    de = ImageDraw.Draw(elev_bias_img)

    # Độ cao địa lý đặc trưng từng tỉnh (tạo rõ dãy Hoàng Liên Sơn, Trường Sơn, Tây Nguyên vs ĐB)
    prov_elev_map = {
        "lai_chau": 248, "dien_bien": 232, "lao_cai": 245, "tuyen_quang": 222,
        "son_la": 212, "cao_bang": 212, "lang_son": 170, "thai_nguyen": 148,
        "phu_tho": 135, "quang_ninh": 135, "bac_ninh": 64, "ha_noi": 38,
        "hai_phong": 28, "hung_yen": 26, "ninh_binh": 48, "thanh_hoa": 142,
        "nghe_an": 195, "ha_tinh": 178, "quang_tri": 168, "hue": 162,
        "da_nang": 178, "quang_ngai": 205, "gia_lai": 215, "dak_lak": 192,
        "lam_dong": 232, "khanh_hoa": 152, "dong_nai": 68, "tp_hcm": 32,
        "tay_ninh": 42, "dong_thap": 24, "vinh_long": 20, "can_tho": 20,
        "an_giang": 34, "ca_mau": 18,
    }

    prov_px_polys = {}
    for p in provinces:
        pid = p["id"]
        polys = []
        eb = prov_elev_map.get(pid, 100)
        for poly in p["rawPolys"]:
            outer = [raw_to_px(x, y) for x, y in poly[0]]
            if len(outer) >= 3:
                dv.polygon(outer, fill=255)
                de.polygon(outer, fill=eb)
                polys.append(outer)
            for hole in poly[1:]:
                hpts = [raw_to_px(x, y) for x, y in hole]
                if len(hpts) >= 3:
                    dv.polygon(hpts, fill=0)
        prov_px_polys[pid] = polys

    # Đảo nhỏ tự nhiên Côn Đảo & Cù Lao Chàm / Lý Sơn / Cát Bà trên biển
    small_islands_world = [
        (remap_old_world(10.6, 11.7), 0.26, 0.17, 0.35),
        (remap_old_world(10.9, 11.95), 0.13, 0.09, -0.2),
        (remap_old_world(5.35, -3.55), 0.12, 0.09, 0.4),
        (remap_old_world(6.75, -1.95), 0.12, 0.09, 0.1),
        (remap_old_world(-5.25, -9.25), 0.17, 0.11, -0.6),
    ]
    for (iwx, iwz), rx_w, rz_w, ang in small_islands_world:
        pts_i = []
        for k in range(14):
            a = 2 * math.pi * k / 14
            lx = rx_w * math.cos(a)
            ly = rz_w * math.sin(a)
            wx = iwx + lx * math.cos(ang) - ly * math.sin(ang)
            wz = iwz + lx * math.sin(ang) + ly * math.cos(ang)
            pts_i.append(world_to_px(wx, wz, SIZE))
        dv.polygon(pts_i, fill=255)
        de.polygon(pts_i, fill=120)

    # Mask Đông Dương + Nam Trung Quốc bám SÁT bên trong biên giới Tây Việt Nam (không thò ra biển Đông!)
    indo_img = Image.new("L", (SIZE, SIZE), 0)
    di = ImageDraw.Draw(indo_img)
    indo_bias_img = Image.new("L", (SIZE, SIZE), 85)
    dib = ImageDraw.Draw(indo_bias_img)

    indo_poly_world_old = [
        (-19.5, -19.5),
        (1.4, -19.5),     # Bờ biển Nam Trung Quốc (Quảng Đông/Quảng Tây)
        (0.2, -18.1),
        (-1.2, -17.4),    # Bán đảo Lôi Châu
        (-0.8, -16.8),
        (-1.6, -16.5),
        (-2.0, -15.6),    # Vịnh Khâm Châu
        (-3.2, -14.1),
        (-4.55, -12.6),   # Móng Cái (khớp Quảng Ninh)
        (-7.67, -11.13),  # Lạng Sơn (trục biên giới nằm dưới mask VN)
        (-8.77, -12.30),  # Cao Bằng
        (-10.65, -10.28), # Tuyên Quang
        (-10.58, -8.51),  # Lào Cai
        (-13.43, -7.61),  # Lai Châu
        (-12.58, -6.38),  # Điện Biên
        (-10.99, -6.47),  # Sơn La
        (-9.40, -6.70),   # Phủ qua thung lũng Hủa Phăn (Sơn La - Thanh Hóa)
        (-7.90, -6.45),
        (-6.20, -5.80),   # Thanh Hóa
        (-5.60, -4.40),   # Nghệ An
        (-3.52, -3.90),   # Hà Tĩnh
        (-1.10, -3.35),
        (0.40, -2.97),    # Quảng Trị
        (2.09, -2.95),    # Huế
        (4.09, -2.49),    # Đà Nẵng
        (5.34, -0.67),    # Quảng Ngãi
        (7.54, -0.74),    # Gia Lai
        (8.92, 2.14),     # Đắk Lắk
        (7.95, 5.63),     # Đồng Nai
        (7.60, 7.20),     # Tây Ninh
        (8.25, 8.85),     # Mỏ Vẹt (Tây Ninh - Svay Rieng)
        (8.05, 9.55),     # Đồng Tháp
        (7.25, 10.15),    # Châu Đốc - An Giang
        (6.40, 10.90),
        (5.72, 11.45),    # Hà Tiên (khớp An Giang)
        (4.4, 10.4),      # Bờ biển Campuchia (Sihanoukville)
        (2.8, 9.9),
        (1.6, 8.9),       # Koh Kong / Trat
        (-0.2, 8.2),      # Vịnh Bangkok (Thái Lan)
        (-0.6, 9.2),
        (-1.8, 10.8),     # Bờ vịnh Thái Lan (Hua Hin / Chumphon)
        (-4.2, 13.0),
        (-7.4, 14.5),     # Bán đảo Kra (gọn sát mép Tây Nam, chừa Vịnh Thái Lan thoáng)
        (-11.8, 13.6),
        (-15.8, 11.8),
        (-19.5, 12.2),
    ]
    indo_poly_world = [remap_old_world(wx, wz) for wx, wz in indo_poly_world_old]
    di.polygon([world_to_px(wx, wz, SIZE) for wx, wz in indo_poly_world], fill=255)

    # Vùng núi cao phía Bắc Lào & Vân Nam + Dãy Cardamom Campuchia
    dib.polygon([world_to_px(*remap_old_world(wx, wz), SIZE) for wx, wz in [
        (-19.5, -19.5), (-6.0, -19.5), (-5.5, -14.0), (-11.0, -8.0),
        (-10.0, -3.5), (-14.5, -1.0), (-19.5, -2.5)
    ]], fill=188)
    dib.polygon([world_to_px(*remap_old_world(wx, wz), SIZE) for wx, wz in [
        (-3.5, 1.5), (4.5, 2.5), (5.5, 8.5), (1.0, 9.0), (-3.0, 6.0)
    ]], fill=44)  # Đồng bằng Campuchia - Biển Hồ
    dib.polygon([world_to_px(*remap_old_world(wx, wz), SIZE) for wx, wz in [
        (-1.2, 6.8), (3.0, 8.4), (1.6, 9.6), (-1.4, 8.8)
    ]], fill=130)  # Dãy Cardamom

    # Đảo Hải Nam tự nhiên tách hẳn khỏi bán đảo Lôi Châu qua eo biển Quỳnh Châu (gọn trong [-18.0..-14.6])
    hainan_raw = [
        (-1.1, -16.1), (-0.4, -17.0), (0.9, -17.2), (1.6, -16.4),
        (1.5, -15.3), (0.8, -14.6), (-0.2, -14.5), (-1.0, -15.0), (-1.3, -15.6)
    ]
    hainan_smooth = chaikin_smooth(hainan_raw, iterations=3, closed=True)
    hainan_pts = [world_to_px(wx, wz, SIZE) for wx, wz in hainan_smooth]
    di.polygon(hainan_pts, fill=255)
    dib.ellipse(
        (*world_to_px(-0.6, -16.5, SIZE), *world_to_px(0.9, -15.1, SIZE)),
        fill=195,
    )

    # Hồ Biển Hồ (Tonlé Sap) tại Campuchia
    lake_img = Image.new("L", (SIZE, SIZE), 0)
    dl = ImageDraw.Draw(lake_img)
    tonle_world = chaikin_smooth([
        remap_old_world(wx, wz) for wx, wz in [
            (-1.6, 4.9), (-0.7, 4.4), (0.4, 4.9), (1.4, 5.9),
            (1.9, 6.7), (1.2, 7.1), (0.2, 6.4), (-0.9, 5.5), (-1.8, 5.2),
        ]
    ], iterations=2, closed=True)
    dl.polygon([world_to_px(wx, wz, SIZE) for wx, wz in tonle_world], fill=255)

    # Sông Mê Kông, sông Hồng & Chao Phraya mượt theo dòng uốn lượn
    river_img = Image.new("L", (SIZE, SIZE), 0)
    dr = ImageDraw.Draw(river_img)
    mekong_pts = chaikin_smooth([
        remap_old_world(wx, wz) for wx, wz in [
            (-18.8, -13.2), (-16.2, -10.8), (-14.5, -7.8), (-13.0, -4.9),
            (-12.7, -2.5), (-10.2, -0.6), (-7.0, 0.3), (-3.6, 1.5),
            (-0.8, 2.5), (1.4, 4.2), (2.9, 6.2), (4.6, 7.8), (6.5, 9.2), (8.8, 10.7),
        ]
    ], iterations=3, closed=False)
    dr.line([world_to_px(wx, wz, SIZE) for wx, wz in mekong_pts], fill=255, width=9, joint="curve")

    tonle_branch = chaikin_smooth([remap_old_world(wx, wz) for wx, wz in [(1.3, 6.6), (2.5, 7.6), (3.8, 7.0)]], iterations=2, closed=False)
    dr.line([world_to_px(wx, wz, SIZE) for wx, wz in tonle_branch], fill=245, width=6, joint="curve")

    red_river_pts = chaikin_smooth([
        remap_old_world(wx, wz) for wx, wz in [
            (-18.5, -13.2), (-15.0, -10.9), (-11.6, -9.0), (-8.8, -8.5), (-6.8, -8.7),
        ]
    ], iterations=3, closed=False)
    dr.line([world_to_px(wx, wz, SIZE) for wx, wz in red_river_pts], fill=215, width=7, joint="curve")

    menam_pts = chaikin_smooth([
        remap_old_world(wx, wz) for wx, wz in [
            (-10.2, 1.0), (-7.6, 3.2), (-4.6, 5.4), (-1.8, 7.2), (-0.4, 8.4),
        ]
    ], iterations=3, closed=False)
    dr.line([world_to_px(wx, wz, SIZE) for wx, wz in menam_pts], fill=205, width=6, joint="curve")

    # Quần đảo Hoàng Sa (4.2, -12.2) & Trường Sa (15.6, -4.8) — Quầng san hô tự nhiên KHÔNG KHUNG
    arch_land_img = Image.new("L", (SIZE, SIZE), 0)
    arch_reef_img = Image.new("L", (SIZE, SIZE), 0)
    dal = ImageDraw.Draw(arch_land_img)
    dar = ImageDraw.Draw(arch_reef_img)

    def place_archipelago(island_key, target_wx, target_wz, box_w, box_d):
        rings = clean_island_rings(map_data["islands"].get(island_key, []))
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
        ang = VN_ANGLE_RAD
        ca, sa = math.cos(ang), math.sin(ang)
        cx_src = (min_x + max_x) * 0.5
        cy_src = (min_y + max_y) * 0.5

        for r in rings:
            wpts = []
            sum_x, sum_z = 0.0, 0.0
            for px_s, py_s in r:
                lx = (px_s - cx_src) * sc
                lz = (py_s - cy_src) * sc
                wx = target_wx + lx * ca - lz * sa
                wz = target_wz + lx * sa + lz * ca
                wpts.append(world_to_px(wx, wz, SIZE))
                sum_x += wx
                sum_z += wz
            if len(wpts) >= 3:
                cx_i, cz_i = sum_x / len(wpts), sum_z / len(wpts)
                cpx, cpy = world_to_px(cx_i, cz_i, SIZE)
                rad_reef = 26 if island_key == "hoangSaRaw" else 19
                dar.ellipse((cpx - rad_reef, cpy - rad_reef, cpx + rad_reef, cpy + rad_reef), fill=235)
                exp_pts = [(cpx + (px_v - cpx) * 1.4, cpy + (py_v - cpy) * 1.4) for px_v, py_v in wpts]
                dal.polygon(exp_pts, fill=255)

    place_archipelago("hoangSaRaw", 4.2, -12.2, 4.2, 3.2)
    place_archipelago("truongSaRaw", 15.6, -4.8, 4.4, 3.6)

    vn_mask = np.asarray(vn_mask_img, dtype=np.float32) / 255.0
    indo_mask = np.asarray(indo_img, dtype=np.float32) / 255.0
    elev_bias = np.asarray(elev_bias_img.filter(ImageFilter.GaussianBlur(radius=16)), dtype=np.float32) / 255.0
    indo_bias = np.asarray(indo_bias_img.filter(ImageFilter.GaussianBlur(radius=36)), dtype=np.float32) / 255.0
    lake_mask = blur_mask(np.asarray(lake_img, dtype=np.float32) / 255.0, 2.0)
    river_mask = blur_mask(np.asarray(river_img, dtype=np.float32) / 255.0, 1.5)
    arch_land = np.asarray(arch_land_img, dtype=np.float32) / 255.0
    arch_reef_soft = blur_mask(np.asarray(arch_reef_img, dtype=np.float32) / 255.0, 20.0)
    arch_reef_core = blur_mask(np.asarray(arch_land_img, dtype=np.float32) / 255.0, 8.0)

    all_land_mask = np.maximum(vn_mask, indo_mask)

    # =========================================================================
    # 2. TỔNG HỢP ĐỊA HÌNH FBM + HILLSHADE SẮC NÉT & ĐỘ SÂU BIỂN ĐÔNG
    # =========================================================================
    fbm_macro = make_fbm(SIZE, [(8, 0.45), (16, 0.30), (32, 0.17), (64, 0.08)], rng, ridged=False)
    fbm_ridge = make_fbm(SIZE, [(20, 0.32), (42, 0.30), (84, 0.24), (168, 0.14)], rng, ridged=True)
    fbm_detail = make_fbm(SIZE, [(110, 0.45), (220, 0.35), (420, 0.20)], rng, ridged=True)
    sea_trench = make_fbm(SIZE, [(6, 0.40), (14, 0.35), (30, 0.25)], rng, ridged=True)

    # Độ sâu biển Đông: thềm lục địa sáng xanh ngọc rộng hơn & gờ đáy biển rõ rệt như ảnh mẫu 1
    shelf_near = blur_mask(all_land_mask, 24.0)
    shelf_mid = blur_mask(all_land_mask, 75.0)
    shelf_far = blur_mask(all_land_mask, 175.0)
    sea_shallow = np.clip(
        0.46 * shelf_near + 0.38 * shelf_mid + 0.30 * shelf_far
        + 0.46 * arch_reef_soft + 0.58 * arch_reef_core
        + (sea_trench - 0.5) * 0.14 + (fbm_macro - 0.5) * 0.12,
        0.0,
        1.0,
    )
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32) / SIZE
    deep_diag = np.clip((xx * 0.78 + (1.0 - yy) * 0.22) * 0.36, 0.0, 0.32)
    sea_shallow = np.clip(sea_shallow - deep_diag * (1.0 - shelf_mid * 0.85), 0.0, 1.0)

    sea_stops = [
        (0.00, (10, 44, 78)),       # Navy đại dương sâu thẳm
        (0.20, (17, 68, 106)),      # Xanh đại dương đậm
        (0.42, (28, 106, 140)),     # Xanh biển khơi
        (0.64, (49, 146, 168)),     # Thềm lục địa ngọc lam sáng
        (0.84, (86, 192, 192)),     # Nước nông ven bờ
        (1.00, (146, 232, 220)),    # Quầng san hô ngọc sáng
    ]
    sea_rgb = lerp_lut(sea_shallow, sea_stops)

    # Đổ bóng nhẹ rãnh biển + ánh mây tản mạn ngoài khơi
    cloud_noise = make_fbm(SIZE, [(10, 0.50), (24, 0.32), (56, 0.18)], rng, ridged=False)
    sea_far_mask = np.clip(1.0 - blur_mask(all_land_mask, 95.0) * 1.45, 0.0, 1.0)
    cloud_alpha = np.clip((cloud_noise - 0.66) / 0.34, 0.0, 1.0) * sea_far_mask * 0.26
    sea_rgb = sea_rgb * (1.0 - cloud_alpha[..., None]) + np.array([232, 242, 248], dtype=np.float32) * cloud_alpha[..., None]

    # Trường độ cao đất liền (Việt Nam rực rỡ nổi bật, Đông Dương hài hòa)
    vn_interior = blur_mask(vn_mask, 14.0)
    vn_height = np.clip(
        elev_bias * 0.56 + fbm_ridge * 0.36 + fbm_detail * 0.16 - (1.0 - vn_interior) * 0.14,
        0.04,
        1.0,
    )
    indo_height = np.clip(
        indo_bias * 0.52 + fbm_macro * 0.22 + fbm_ridge * 0.24 + fbm_detail * 0.10 - lake_mask * 0.22,
        0.05,
        0.95,
    )

    def compute_hillshade(h_field, strength=5.0, min_l=0.40, max_l=1.42):
        gy, gx = np.gradient(h_field)
        nx = -gx * strength
        ny = -gy * strength
        nz = np.ones_like(h_field)
        inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
        lx, ly, lz = -0.64, -0.68, 0.36
        shade = (nx * lx + ny * ly + nz * lz) * inv_len
        return np.clip(0.56 + shade * 0.84, min_l, max_l)

    vn_shade = compute_hillshade(vn_height, strength=5.6, min_l=0.38, max_l=1.46)
    indo_shade = compute_hillshade(indo_height, strength=3.4, min_l=0.52, max_l=1.28)

    # Bảng màu hypsometric tươi sáng tương phản cao giống hệt ảnh tham chiếu 1
    vn_stops = [
        (0.00, (108, 162, 72)),    # Đồng bằng xanh lá tươi sáng
        (0.22, (82, 138, 56)),     # Thung lũng xanh mướt
        (0.44, (64, 114, 46)),     # Rừng trung du đậm
        (0.62, (124, 132, 62)),    # Sườn đồi vàng-ôliu
        (0.78, (166, 134, 72)),    # Núi cao nâu vàng ấm
        (0.91, (206, 174, 110)),   # Sống núi đón nắng
        (1.00, (236, 212, 160)),   # Đỉnh núi cao
    ]
    indo_stops = [
        (0.00, (168, 176, 112)),   # Đồng bằng Campuchia / Mê Kông vàng-lục dịu
        (0.30, (142, 158, 96)),    # Bình nguyên Đông Dương
        (0.56, (94, 124, 68)),     # Đồi rừng Lào
        (0.80, (132, 118, 82)),    # Cao nguyên ấm
        (1.00, (172, 154, 114)),   # Đỉnh núi đệm
    ]

    vn_rgb = np.clip(lerp_lut(vn_height, vn_stops) * vn_shade[..., None], 0, 255)
    indo_rgb = np.clip(lerp_lut(indo_height, indo_stops) * indo_shade[..., None], 0, 255)

    # Trộn đất liền Đông Dương + Hải Nam + bóng ven biển
    indo_edge_shadow = blur_mask(indo_mask, 5.0) * (1.0 - indo_mask)
    canvas_rgb = sea_rgb * (1.0 - indo_edge_shadow[..., None] * 0.48)
    indo_blend = blur_mask(indo_mask, 0.8)
    canvas_rgb = canvas_rgb * (1.0 - indo_blend[..., None]) + indo_rgb * indo_blend[..., None]

    # Sông & Hồ Biển Hồ trên Đông Dương
    water_color = np.array([38, 114, 146], dtype=np.float32)
    water_indo = np.clip(np.maximum(lake_mask, river_mask) * indo_blend, 0.0, 1.0)
    canvas_rgb = canvas_rgb * (1.0 - water_indo[..., None] * 0.88) + water_color * (water_indo[..., None] * 0.88)

    # Đổ bóng đậm xung quanh Việt Nam để dải chữ S bật nổi mạnh
    vn_drop_shadow = blur_mask(vn_mask, 9.0) * (1.0 - vn_mask)
    canvas_rgb = canvas_rgb * (1.0 - vn_drop_shadow[..., None] * 0.65)

    # Áp đất liền Việt Nam & các đảo nhỏ
    vn_blend = np.clip(blur_mask(vn_mask, 0.6) * 1.15, 0.0, 1.0)
    canvas_rgb = canvas_rgb * (1.0 - vn_blend[..., None]) + vn_rgb * vn_blend[..., None]

    # Quần đảo Hoàng Sa & Trường Sa (cát vàng san hô - xanh rừng tự nhiên)
    arch_rgb = np.clip(
        np.array([154, 186, 94], dtype=np.float32) * 0.55
        + np.array([232, 222, 162], dtype=np.float32) * 0.45,
        0,
        255,
    )
    arch_alpha = np.clip(blur_mask(arch_land, 0.6) * 1.3, 0.0, 1.0)
    canvas_rgb = canvas_rgb * (1.0 - arch_alpha[..., None]) + arch_rgb * arch_alpha[..., None]

    # =========================================================================
    # 3. VẼ VIỀN QUỐC GIA, SÔNG CỬU LONG/HỒNG & RANH GIỚI 34 TỈNH
    # =========================================================================
    out_rgba = Image.fromarray(np.clip(canvas_rgb, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(out_rgba)

    delta_rivers = [
        chaikin_smooth([remap_old_world(wx, wz) for wx, wz in [(6.8, 9.6), (8.2, 10.3), (9.4, 11.1)]], iterations=2),
        chaikin_smooth([remap_old_world(wx, wz) for wx, wz in [(6.8, 9.6), (8.5, 9.6), (9.9, 10.1)]], iterations=2),
        chaikin_smooth([remap_old_world(wx, wz) for wx, wz in [(-8.2, -8.5), (-6.9, -8.6), (-5.5, -8.9)]], iterations=2),
    ]
    for rline in delta_rivers:
        draw.line([world_to_px(wx, wz, SIZE) for wx, wz in rline], fill=(40, 114, 146, 200), width=4, joint="curve")

    # Viền quốc gia Lào - Campuchia - Thái Lan - Trung Quốc uốn mượt
    neighbor_borders_world = [
        chaikin_smooth([remap_old_world(wx, wz) for wx, wz in [(-14.2, -7.2), (-16.2, -9.8), (-18.6, -12.4)]], iterations=2),
        chaikin_smooth([remap_old_world(wx, wz) for wx, wz in [(-10.8, -5.0), (-12.4, -2.5), (-10.6, 0.2), (-14.2, 2.8), (-18.6, 4.6)]], iterations=3),
        chaikin_smooth([remap_old_world(wx, wz) for wx, wz in [(-3.4, 1.4), (-7.0, 2.2), (-9.6, 3.6), (-6.4, 6.2), (-3.8, 9.2), (-1.6, 8.7)]], iterations=3),
        chaikin_smooth([remap_old_world(wx, wz) for wx, wz in [(-3.4, 1.4), (0.6, 1.8), (4.6, 0.8), (6.8, 2.1)]], iterations=2),
    ]
    for border in neighbor_borders_world:
        bpts = [world_to_px(wx, wz, SIZE) for wx, wz in border]
        draw.line(bpts, fill=(44, 34, 20, 145), width=5, joint="curve")
        draw.line(bpts, fill=(236, 214, 158, 215), width=2, joint="curve")

    # Viền đôi 34 tỉnh Việt Nam (nâu đậm ngoài + vàng kem sáng trong)
    for pid, polys in prov_px_polys.items():
        for ring_pts in polys:
            closed = ring_pts + [ring_pts[0]]
            draw.line(closed, fill=(52, 34, 14, 205), width=6, joint="curve")
            draw.line(closed, fill=(248, 232, 182, 240), width=2, joint="curve")

    # =========================================================================
    # 4. NHÃN BIỂN ĐÔNG / VỊNH THÁI LAN / QUẦN ĐẢO (KHÔNG VẼ TÊN TỈNH TRÁNH HỤT FONT)
    # =========================================================================
    font_sea = load_font(38, bold=True)
    font_gulf = load_font(23, bold=True, italic=True)
    font_arch = load_font(18, bold=True)

    draw_rotated_label(
        out_rgba,
        (11.6, -6.1),
        ["BIỂN ĐÔNG"],
        font_sea,
        fill_rgba=(168, 238, 250, 240),
        stroke_rgba=(10, 34, 58, 215),
        stroke_w=3,
    )
    draw_rotated_label(
        out_rgba,
        (-0.2, 15.5),
        ["Vịnh", "Thái Lan"],
        font_gulf,
        fill_rgba=(158, 228, 242, 230),
        stroke_rgba=(10, 34, 58, 205),
        stroke_w=2,
    )
    draw_rotated_label(
        out_rgba,
        (4.9, -10.3),
        ["Quần đảo Hoàng Sa", "(Việt Nam)"],
        font_arch,
        fill_rgba=(245, 248, 252, 245),
        stroke_rgba=(10, 28, 48, 225),
        stroke_w=3,
    )
    draw_rotated_label(
        out_rgba,
        (16.2, -2.7),
        ["Quần đảo Trường Sa", "(Việt Nam)"],
        font_arch,
        fill_rgba=(245, 248, 252, 245),
        stroke_rgba=(10, 28, 48, 225),
        stroke_w=3,
    )

    out_rgba.convert("RGB").save(OUT_COLOR, format="WEBP", quality=88, method=6)

    # =========================================================================
    # 5. XUẤT BẢN ĐỒ BUMP ĐỘ CAO 1024x1024 WEBP
    # =========================================================================
    bump_field = np.clip(
        sea_shallow * 0.16 * (1.0 - all_land_mask)
        + indo_height * 0.44 * indo_blend
        + vn_height * 0.94 * vn_blend
        + arch_land * 0.55,
        0.0,
        1.0,
    )
    bump_img = Image.fromarray((bump_field * 255.0).astype(np.uint8), mode="L")
    bump_img = bump_img.resize((BUMP_SIZE, BUMP_SIZE), Image.Resampling.LANCZOS)
    bump_img.save(OUT_BUMP, format="WEBP", quality=82, method=6)

    c_kb = os.path.getsize(OUT_COLOR) / 1024.0
    b_kb = os.path.getsize(OUT_BUMP) / 1024.0
    print(f"[generate_vietnam_relief_map] Đã tạo {OUT_COLOR} ({c_kb:.1f} KB) & {OUT_BUMP} ({b_kb:.1f} KB)")


if __name__ == "__main__":
    main()
