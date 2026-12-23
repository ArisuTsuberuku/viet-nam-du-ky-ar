"""Bước 1: tải số liệu mở rồi nắn về lưới lòng bàn.

Nguồn (khai trong data/asset_licenses.json, mã `sa-ban-dia-hinh`):
  - Độ cao và độ sâu biển: Terrain Tiles trên AWS Open Data (SRTM, GMTED2010, ETOPO1...).
  - Lớp phủ mặt đất 2021: ESA WorldCover 10 m v200, CC BY 4.0.
  - Sông, hồ, bờ biển nước ngoài: Natural Earth 1:10m, phạm vi công cộng.

Chạy:  python scripts/sa_ban/lay_du_lieu.py
Kết quả ở $SA_BAN_WORK: dem.npy, phu.npy (11 lớp, 0..255).
"""
import concurrent.futures as cf
import io
import math
import os
import urllib.request

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

import geo

SIZE = 4096
Z = 9
DEM_URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
WC_URL = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{t}_Map.tif"
CLASSES = [10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100]


def merc(lon, lat, z):
    n = 2 ** z * 256
    s = np.sin(np.radians(lat))
    return (lon + 180) / 360 * n, (0.5 - np.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


def get(url, path):
    if not os.path.exists(path):
        for k in range(4):
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    data = r.read()
                with open(path, "wb") as f:
                    f.write(data)
                break
            except Exception:
                if k == 3:
                    raise
    return path


def dem():
    lon, lat = geo.grid_lonlat(SIZE)
    px, py = merc(lon, lat, Z)
    x0, x1 = int(px.min() // 256), int(px.max() // 256)
    y0, y1 = int(py.min() // 256), int(py.max() // 256)
    os.makedirs(os.path.join(geo.WORK, "dem"), exist_ok=True)
    big = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
    # bỏ ô không chạm lòng bàn
    need = set(zip((px[::16, ::16] // 256).astype(int).ravel(), (py[::16, ::16] // 256).astype(int).ravel()))
    need |= {(a + i, b + j) for a, b in list(need) for i in (-1, 0, 1) for j in (-1, 0, 1)}
    need = [(x, y) for x, y in need if x0 <= x <= x1 and y0 <= y <= y1]

    def one(t):
        x, y = t
        p = get(DEM_URL.format(z=Z, x=x, y=y), os.path.join(geo.WORK, "dem", f"{Z}_{x}_{y}.png"))
        a = np.asarray(Image.open(p).convert("RGB"), np.float32)
        big[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768

    with cf.ThreadPoolExecutor(16) as ex:
        list(ex.map(one, need))
    out = map_coordinates(big, [py - y0 * 256 - 0.5, px - x0 * 256 - 0.5], order=1, mode="nearest")
    np.save(os.path.join(geo.WORK, "dem.npy"), out.astype(np.float32))
    print("dem", len(need), "ô", out.min(), out.max(), flush=True)


def phu():
    import rasterio
    lon, lat = geo.grid_lonlat(SIZE)
    os.environ["GDAL_DISABLE_READDIR_ON_OPEN"] = "EMPTY_DIR"
    os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "4")
    cells = sorted(set(zip((np.floor(lat[::8, ::8] / 3) * 3).astype(int).ravel(), (np.floor(lon[::8, ::8] / 3) * 3).astype(int).ravel())))
    n = 2250
    os.makedirs(os.path.join(geo.WORK, "wc"), exist_ok=True)

    def load(c):
        la, lo = c
        p = os.path.join(geo.WORK, "wc", f"N{la:02d}E{lo:03d}.npy")
        if os.path.exists(p):
            return p
        try:
            with rasterio.open("/vsicurl/" + WC_URL.format(t=f"N{la:02d}E{lo:03d}")) as ds:
                a = ds.read(1, out_shape=(n, n))
        except rasterio.errors.RasterioIOError as e:
            print("không có", c, str(e)[:80], flush=True)
            a = np.zeros((n, n), np.uint8)
        np.save(p, a)
        return p

    with cf.ThreadPoolExecutor(8) as ex:
        paths = dict(zip(cells, ex.map(load, cells)))
    la0, lo0 = min(c[0] for c in cells), min(c[1] for c in cells)
    la1, lo1 = max(c[0] for c in cells) + 3, max(c[1] for c in cells) + 3
    big = np.zeros(((la1 - la0) // 3 * n, (lo1 - lo0) // 3 * n), np.uint8)
    for (la, lo), p in paths.items():
        r, k = (la1 - la) // 3 - 1, (lo - lo0) // 3
        big[r * n:(r + 1) * n, k * n:(k + 1) * n] = np.load(p)
    # lấy mẫu 3×3 trong mỗi điểm ảnh rồi tính tỉ lệ từng lớp
    c = (np.arange(SIZE * 3) + 0.5) / (SIZE * 3) * geo.SPAN - geo.SEA_HALF
    res = np.zeros((len(CLASSES), SIZE, SIZE), np.uint8)
    for r0 in range(0, SIZE, 512):
        wx, wz = np.meshgrid(c, c[r0 * 3:(r0 + 512) * 3])
        lo, la = geo.world_to_lonlat(wx, wz)
        v = big[np.clip(((la1 - la) / 3 * n).astype(int), 0, big.shape[0] - 1), np.clip(((lo - lo0) / 3 * n).astype(int), 0, big.shape[1] - 1)]
        for i, cl in enumerate(CLASSES):
            m = (v == cl).reshape(512, 3, SIZE, 3).mean((1, 3))
            res[i, r0:r0 + 512] = (m * 255).astype(np.uint8)
    np.save(os.path.join(geo.WORK, "phu.npy"), res)
    print("phu", len(cells), "ô", [round(float(x.mean()) / 255, 3) for x in res], flush=True)


if __name__ == "__main__":
    dem()
    phu()
