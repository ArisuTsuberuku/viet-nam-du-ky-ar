"""Bước 2: từ số liệu thật suy ra biển, hồ, sông và ranh 34 tỉnh có bờ biển thật.

Ranh giữa các tỉnh và biên giới đất liền giữ nguyên theo data/vn_provinces_34_simplified.json;
chỉ đường bờ biển được nắn lại theo lớp phủ mặt đất thật (vịnh, cửa sông, đảo ven bờ).

Kết quả: mat_na.npz (nhãn tỉnh, biển, nước, sông, đất nước ngoài) và tinh.json (đa giác toạ độ bàn).
"""
import json
import os

import numpy as np
import shapely
from PIL import Image, ImageDraw
from rasterio import features
from scipy import ndimage as ndi
from shapely.geometry import mapping, shape

import geo

SIZE = 4096
W = geo.WORK
ids = [p["id"] for p in geo.PROVINCES]


def draw_polys(polys, value=1, size=SIZE, dtype=np.uint8, base=None):
    im = Image.fromarray(np.zeros((size, size), np.uint8)) if base is None else base
    d = ImageDraw.Draw(im)
    for poly in polys:
        for k, ring in enumerate(poly):
            x, y = geo.world_to_px(ring[:, 0], ring[:, 1], size)
            if len(x) > 2:
                d.polygon(list(zip(x.tolist(), y.tolist())), fill=value if k == 0 else 0)
    return im


def ne(name, keep):
    with open(os.path.join(W, "ne", name + ".geojson"), encoding="utf-8") as f:
        fs = json.load(f)["features"]
    out = []
    box = shapely.box(94, 5, 118, 27)
    for ft in fs:
        if not keep(ft["properties"]):
            continue
        g = shape(ft["geometry"])
        if g.is_empty or not g.intersects(box):
            continue
        out.append((ft["properties"], shapely.make_valid(g) if g.geom_type != "LineString" and g.geom_type != "MultiLineString" else g))
    return out


def to_world_rings(g):
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon":
            continue
        rings = []
        for r in [p.exterior, *p.interiors]:
            a = np.asarray(r.coords)
            rings.append(np.stack(geo.lonlat_to_world(a[:, 0], a[:, 1]), 1))
        yield rings


def main():
    phu = np.load(os.path.join(W, "phu.npy"), mmap_mode="r")
    dem = np.load(os.path.join(W, "dem.npy"))
    a = np.asarray(phu)
    dry = a.sum(0, dtype=np.int32) - a[7]
    wet = dry < 127
    nodata = a.sum(0, dtype=np.int32) < 60
    # biển = phần nước rộng, nối với khơi; sông và hồ bị phép mở cắt rời
    core = ndi.binary_erosion(wet, iterations=4)
    lab, _ = ndi.label(core)
    big = np.bincount(lab.ravel())
    ocean_ids = [i for i in range(1, len(big)) if big[i] > 60000 and (nodata & (lab == i)).any()]
    sea = ndi.binary_dilation(np.isin(lab, ocean_ids), iterations=6, mask=wet)
    lake = wet & ~sea
    print("biển", sea.mean(), "nước trong đất", lake.mean(), flush=True)

    # nhãn tỉnh thô
    coarse = Image.fromarray(np.zeros((SIZE, SIZE), np.uint8))
    for i, p in enumerate(geo.PROVINCES):
        polys = []
        for poly in p["rawPolys"]:
            polys.append([np.stack(geo.raw_to_world(np.array(r)[:, 0], np.array(r)[:, 1]), 1) for r in poly])
        for poly in polys:
            draw_polys([poly[:1]], i + 1, base=coarse)
    coarse = np.asarray(coarse).copy()

    foreign = Image.fromarray(np.zeros((SIZE, SIZE), np.uint8))
    codes = {"CHN": 1, "LAO": 2, "KHM": 3, "THA": 4, "MMR": 5}
    borders = Image.fromarray(np.zeros((SIZE, SIZE), np.uint8))
    db = ImageDraw.Draw(borders)
    for prop, g in ne("ne_10m_admin_0_countries", lambda q: q.get("ADM0_A3") in codes):
        for rings in to_world_rings(g):
            draw_polys([rings[:1]], codes[prop["ADM0_A3"]], base=foreign)
            for r in rings[:1]:
                x, y = geo.world_to_px(r[:, 0], r[:, 1], SIZE)
                db.line(list(zip(x.tolist(), y.tolist())), fill=255, width=5)
    foreign = np.asarray(foreign)

    vn0 = coarse > 0
    dist, (iy, ix) = ndi.distance_transform_edt(~vn0, return_indices=True)
    dsea = ndi.distance_transform_edt(~sea)
    dfor = ndi.distance_transform_edt(foreign == 0)
    ext = ~vn0 & (dist < 16) & (foreign == 0) & ~sea & ((dsea < 60) | (dfor > 14))
    label = coarse.copy()
    label[ext] = coarse[iy, ix][ext]
    label[sea] = 0
    # bỏ mảnh vụn, giữ đảo đủ lớn
    for i in range(1, len(ids) + 1):
        m = label == i
        l, n = ndi.label(m, structure=np.ones((3, 3)))
        if n > 1:
            s = np.bincount(l.ravel())
            small = np.isin(l, [k for k in range(1, n + 1) if s[k] < 110])
            label[small] = 0
        filled = ndi.binary_fill_holes(label == i)
        label[filled & (label == 0)] = i
    vn = label > 0

    # đa giác chung cạnh -> giản lược chung cạnh
    s = geo.SPAN / SIZE
    tf = (s, 0, -geo.SEA_HALF, 0, s, -geo.SEA_HALF)
    from affine import Affine
    parts = {i: [] for i in range(1, len(ids) + 1)}
    for g, v in features.shapes(label.astype(np.uint8), mask=vn, transform=Affine(*tf), connectivity=4):
        parts[int(v)].append(shape(g))
    cov = [shapely.unary_union(parts[i]) for i in range(1, len(ids) + 1)]
    n0 = sum(shapely.get_num_coordinates(c) for c in cov)
    simp = shapely.coverage_simplify(np.array(cov, dtype=object), 0.030)
    n1 = sum(shapely.get_num_coordinates(c) for c in simp)
    print("đỉnh", n0, "->", n1, "hợp lệ", shapely.coverage_is_valid(simp), flush=True)
    out = {}
    for pid, g in zip(ids, simp):
        ps = [p for p in getattr(g, "geoms", [g]) if p.area > 0.006]
        ps.sort(key=lambda p: -p.area)
        out[pid] = [[[[round(x, 4), round(y, 4)] for x, y in r.coords[:-1]] for r in [p.exterior, *[h for h in p.interiors if shapely.Polygon(h).area > 0.004]]] for p in ps]
    with open(os.path.join(W, "tinh.json"), "w") as f:
        json.dump(out, f)

    # sông chính theo Natural Earth, nét rộng theo cấp
    riv = Image.fromarray(np.zeros((SIZE, SIZE), np.uint8))
    dr = ImageDraw.Draw(riv)
    for prop, g in ne("ne_10m_rivers_lake_centerlines", lambda q: True):
        rank = prop.get("scalerank") or 9
        w = {1: 9, 2: 8, 3: 7, 4: 6, 5: 5, 6: 4}.get(int(rank), 3)
        for l in getattr(g, "geoms", [g]):
            a = np.asarray(l.coords)
            if len(a) < 2:
                continue
            x, y = geo.world_to_px(*geo.lonlat_to_world(a[:, 0], a[:, 1]), SIZE)
            dr.line(list(zip(x.tolist(), y.tolist())), fill=255, width=w, joint="curve")
    fland = ~sea & ~vn
    # đất ngoài VN sát bờ VN (bãi, cù lao nhỏ) không thuộc nước nào -> coi là bãi cạn
    stray = fland & (foreign == 0) & (ndi.distance_transform_edt(foreign == 0) > 40)
    l, n = ndi.label(stray)
    sz = np.bincount(l.ravel())
    keep = np.isin(l, [k for k in range(1, n + 1) if sz[k] >= 14 and sz[k] < 6000]) & (ndi.distance_transform_edt(~vn) > 5)
    np.savez_compressed(os.path.join(W, "mat_na.npz"), label=label, sea=sea, lake=lake, foreign=foreign, river=np.asarray(riv), border=np.asarray(borders), stray=stray, island=keep)
    print("đảo nhỏ rời", int(keep.sum()), "px; tỉnh", {k: sum(len(r) for p in v for r in p) for k, v in out.items()}, flush=True)


if __name__ == "__main__":
    main()
