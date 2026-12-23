"""Hệ toạ độ dùng chung cho sa bàn: kinh vĩ độ <-> toạ độ bàn cờ <-> điểm ảnh.

Phép chiếu giữ nguyên như dữ liệu 34 tỉnh (tools/proto/build_s_map_svg.mjs, hàm projectRaw):
    x = (kinh độ - 105,6) · cos 16° · 5 ;  y = (16 - vĩ độ) · 5
rồi xoay -40° và thu 0,54 lần để dải chữ S nằm theo đường chéo bàn.
"""
import json
import math
import os

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
WORK = os.environ.get("SA_BAN_WORK", os.path.join(REPO, "..", "T"))
MAP_JSON = os.path.join(REPO, "data", "vn_provinces_34_simplified.json")

SEA_HALF = 18.95
SPAN = SEA_HALF * 2
ANG = math.radians(-40.0)
CA, SA = math.cos(ANG), math.sin(ANG)
SCALE = 0.54
CENTER = (-0.6, 0.5)
COS16 = math.cos(math.radians(16))

with open(MAP_JSON, encoding="utf-8") as f:
    MAP = json.load(f)
PROVINCES = MAP["provinces"]

_r = np.array([p for pr in PROVINCES for poly in pr["rawPolys"] for ring in poly for p in ring], float)
_rx, _rz = _r[:, 0] * CA - _r[:, 1] * SA, _r[:, 0] * SA + _r[:, 1] * CA
MID = ((_rx.min() + _rx.max()) / 2, (_rz.min() + _rz.max()) / 2)


def raw_to_world(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return (CENTER[0] + (x * CA - y * SA - MID[0]) * SCALE,
            CENTER[1] + (x * SA + y * CA - MID[1]) * SCALE)


def lonlat_to_world(lon, lat):
    return raw_to_world((np.asarray(lon, float) - 105.6) * COS16 * 5, (16.0 - np.asarray(lat, float)) * 5)


def world_to_lonlat(wx, wz):
    a = (np.asarray(wx, float) - CENTER[0]) / SCALE + MID[0]
    b = (np.asarray(wz, float) - CENTER[1]) / SCALE + MID[1]
    x, y = a * CA + b * SA, -a * SA + b * CA
    return x / 5 / COS16 + 105.6, 16 - y / 5


def world_to_px(wx, wz, size):
    return (np.asarray(wx) + SEA_HALF) / SPAN * size, (np.asarray(wz) + SEA_HALF) / SPAN * size


def grid_lonlat(size):
    """Kinh vĩ độ tại tâm từng điểm ảnh của lưới size×size phủ lòng bàn."""
    c = (np.arange(size) + 0.5) / size * SPAN - SEA_HALF
    wx, wz = np.meshgrid(c, c)
    return world_to_lonlat(wx, wz)


# Hai cụm đảo vẽ phóng to ở chỗ trống trên Biển Đông (vị trí thật nằm dưới bàn quay và ngoài mép bàn).
# Khớp với HOANG_SA_ISLANDS, TRUONG_SA_ISLANDS trong board_tabletop_56.glb sau khi dời (xem scene3d.js).
INSET = {"hoangSaRaw": ((7.3, -7.7), 3.5, 2.7), "truongSaRaw": ((15.6, -4.8), 4.4, 3.6)}
