"""Bước 4: dựng khối 34 mảnh tỉnh nổi theo độ cao thật và đất láng giềng.

Xuất:
  public/models/vietnam_provinces_34.glb   34 nút PROV_<id>, tâm và tên giữ nguyên như bản cũ
  public/models/sa_ban_nen.glb             DAT_LANG_GIENG, DAO_NHO (nổi nhẹ trên mặt biển)

Mặt trên dùng pháp tuyến thẳng đứng, chi tiết núi non nằm ở bản đồ pháp tuyến; vách bên có pháp
tuyến riêng và lấy vân đất đá ở dải cuối ảnh màu (v > 1).
"""
import json
import math
import os
import struct

import numpy as np
import shapely
import triangle
from rasterio import features
from affine import Affine
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

import geo

S = 4096
W = geo.WORK
HALF = 0.19                    # nửa bề dày mảnh ở chỗ thấp nhất (giữ như bản cũ)
BAND0, BAND1 = 1.0 + 0.0035, 32 / 31 - 0.0035
MODELS = os.path.join(geo.REPO, "public", "models")


def sampler(a):
    def f(x, z):
        px, py = geo.world_to_px(x, z, S)
        return ndi.map_coordinates(a, [py - 0.5, px - 0.5], order=1, mode="nearest")
    return f


def scatter(poly, hfun, cur, rmin, rmax, rng):
    """Rải điểm bên trong: chỗ gồ ghề dày, chỗ phẳng thưa; ưu tiên đỉnh và khe."""
    x0, z0, x1, z1 = poly.bounds
    st = rmin * 0.45
    gx, gz = np.meshgrid(np.arange(x0, x1, st), np.arange(z0, z1, st))
    p = np.stack([gx.ravel(), gz.ravel()], 1) + rng.uniform(-.2, .2, (gx.size, 2)) * st
    inner = poly.buffer(-rmin * 0.45)
    if inner.is_empty:
        return np.zeros((0, 2))
    p = p[shapely.contains_xy(inner, p[:, 0], p[:, 1])]
    if not len(p):
        return p
    c = cur(p[:, 0], p[:, 1])
    r = np.clip(rmax - (rmax - rmin) * np.clip(c, 0, 1), rmin, rmax)
    order = np.argsort(-c + rng.uniform(0, .05, len(p)))
    p, r = p[order], r[order]
    t = cKDTree(p)
    alive = np.ones(len(p), bool)
    keep = []
    for i in range(len(p)):
        if not alive[i]:
            continue
        keep.append(i)
        for j in t.query_ball_point(p[i], r[i]):
            if j > i:
                alive[j] = False
    return p[keep]


def densify(ring, step):
    out = []
    n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        k = max(1, int(math.ceil(np.hypot(*(b - a)) / step)))
        for j in range(k):
            out.append(a + (b - a) * j / k)
    return np.array(out)


def mesh_poly(poly, h, cur, rmin, rmax, y0, rng, step=0.16, skirt=True, ybot=-HALF):
    """Trả về (vị trí, pháp tuyến, uv, chỉ số) trong toạ độ bàn."""
    rings = [densify(np.array(r.coords[:-1]), step) for r in [poly.exterior, *poly.interiors]]
    V, seg, holes = [], [], []
    n = 0
    for k, r in enumerate(rings):
        V.append(r)
        idx = np.arange(len(r)) + n
        seg.append(np.stack([idx, np.roll(idx, -1)], 1))
        n += len(r)
        if k:
            holes.append(list(shapely.Polygon(r).representative_point().coords[0]))
    nb = n
    q = scatter(poly, h, cur, rmin, rmax, rng)
    if len(q):
        V.append(q)
    V = np.concatenate(V)
    d = {"vertices": V, "segments": np.concatenate(seg)}
    if holes:
        d["holes"] = holes
    t = triangle.triangulate(d, "p")
    P2, T = t["vertices"], t["triangles"]
    y = y0 + h(P2[:, 0], P2[:, 1])
    pos = [np.stack([P2[:, 0], y, P2[:, 1]], 1)]
    nor = [np.tile([0, 1, 0], (len(P2), 1)).astype(float)]
    uv = [np.stack([(P2[:, 0] + geo.SEA_HALF) / geo.SPAN, (P2[:, 1] + geo.SEA_HALF) / geo.SPAN], 1)]
    # triangle trả tam giác ngược chiều kim đồng hồ trong mặt (x, z); nhìn từ trên (+y) phải đảo
    idx = [T[:, [0, 2, 1]]]
    base = len(P2)
    if skirt:
        o = 0
        for k, r in enumerate(rings):
            m = len(r)
            rr = P2[o:o + m]
            yy = y[o:o + m]
            o += m
            nx = np.roll(rr, -1, 0) - rr
            L = np.hypot(nx[:, 0], nx[:, 1])
            area = 0.5 * np.sum(rr[:, 0] * np.roll(rr[:, 1], -1) - np.roll(rr[:, 0], -1) * rr[:, 1])
            sgn = 1 if (area > 0) == (k == 0) else -1
            fn = np.stack([nx[:, 1], -nx[:, 0]], 1) / L[:, None] * sgn
            vn = fn + np.roll(fn, 1, 0)
            cosang = np.sum(fn * np.roll(fn, 1, 0), 1)
            vn = vn / np.maximum(np.hypot(vn[:, 0], vn[:, 1]), 1e-6)[:, None]
            per = np.concatenate([[0], np.cumsum(L)])
            rep = max(1, round(per[-1] / 6.0))
            u = per / per[-1] * rep
            i = np.arange(m)
            j = (i + 1) % m
            # mỗi cạnh một cặp đỉnh riêng để góc gãy sắc, dùng pháp tuyến mượt khi góc thoải
            na = np.where((cosang > 0.6)[:, None], vn, fn)
            nbn = np.where((cosang[j] > 0.6)[:, None], vn[j], fn)
            yt = np.concatenate([yy, yy[j]])
            ph = np.concatenate([rr, rr[j]])
            nh = np.concatenate([na, nbn])
            uu = np.concatenate([u[:-1], u[1:]])
            top = np.stack([ph[:, 0], yt, ph[:, 1]], 1)
            bot = np.stack([ph[:, 0], np.full(2 * m, ybot), ph[:, 1]], 1)
            nn = np.stack([nh[:, 0], np.zeros(2 * m), nh[:, 1]], 1)
            hh = np.clip((yt - ybot) / 0.85, 0.30, 1)
            pos += [top, bot]
            nor += [nn, nn]
            uv += [np.stack([uu, np.full(2 * m, BAND0)], 1), np.stack([uu, BAND0 + (BAND1 - BAND0) * hh], 1)]
            a, b, c, dd = i, i + m, i + 2 * m, i + 3 * m
            f = np.concatenate([np.stack([a, b, c], 1), np.stack([b, dd, c], 1)])
            if sgn < 0:
                f = f[:, [0, 2, 1]]
            idx.append(f + base)
            base += 4 * m
    return np.concatenate(pos), np.concatenate(nor), np.concatenate(uv), np.concatenate(idx)


def fix_winding(p, n, t):
    fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    bad = np.sum(fn * n[t[:, 0]], 1) < 0
    t = t.copy()
    t[bad] = t[bad][:, [0, 2, 1]]
    return t


def write_glb(path, nodes, mats):
    """nodes: [(tên, dịch chuyển, pos, nor, uv, idx, chỉ số vật liệu)]"""
    J = {"asset": {"version": "2.0", "generator": "scripts/sa_ban/dung_khoi.py"}, "extensionsUsed": ["KHR_mesh_quantization"], "extensionsRequired": ["KHR_mesh_quantization"],
         "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": "ROOT_" + os.path.basename(path)[:-4].upper(), "children": []}], "meshes": [], "accessors": [], "bufferViews": [],
         "materials": [{"name": m, "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 0.9}} for m in mats]}
    B = bytearray()

    def add(a, ct, ty, target, norm=False, mm=False, stride=None):
        while len(B) % 4:
            B.append(0)
        v = {"buffer": 0, "byteOffset": len(B), "byteLength": a.nbytes, "target": target}
        if stride:
            v["byteStride"] = stride
        J["bufferViews"].append(v)
        B.extend(a.tobytes())
        acc = {"bufferView": len(J["bufferViews"]) - 1, "componentType": ct, "count": len(a) if a.ndim > 1 else a.size, "type": ty}
        if norm:
            acc["normalized"] = True
        if mm:
            acc["min"], acc["max"] = a.min(0).tolist(), a.max(0).tolist()
        J["accessors"].append(acc)
        return len(J["accessors"]) - 1

    tris = 0
    for name, tr, p, n, uv, t, m in nodes:
        p = (p - np.array(tr)).astype(np.float32)
        nq = np.zeros((len(n), 4), np.int8)
        nq[:, :3] = np.round(n * 127)
        u = uv.astype(np.float32)
        t = t.astype(np.uint16 if len(p) < 65535 else np.uint32).ravel()
        prim = {"attributes": {"POSITION": add(p, 5126, "VEC3", 34962, mm=True), "NORMAL": add(nq, 5120, "VEC3", 34962, norm=True, stride=4), "TEXCOORD_0": add(u, 5126, "VEC2", 34962)},
                "indices": add(t, 5123 if t.dtype == np.uint16 else 5125, "SCALAR", 34963), "material": m}
        J["meshes"].append({"name": name, "primitives": [prim]})
        J["nodes"].append({"name": name, "mesh": len(J["meshes"]) - 1, "translation": [round(float(v), 5) for v in tr]})
        J["nodes"][0]["children"].append(len(J["nodes"]) - 1)
        tris += len(t) // 3
    while len(B) % 4:
        B.append(0)
    J["buffers"] = [{"byteLength": len(B)}]
    js = json.dumps(J, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(B)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(B), 0x004E4942) + bytes(B))
    print(os.path.basename(path), tris, "tam giác", os.path.getsize(path) // 1024, "KB")


def main():
    H = np.load(os.path.join(W, "do_cao.npy"))
    layout = json.load(open(os.path.join(geo.REPO, "data", "province_lifted_layout.json"), encoding="utf-8"))["provinces"]
    with open(os.path.join(W, "tinh.json")) as f:
        tinh = json.load(f)
    rng = np.random.default_rng(4)
    k = geo.SPAN / S
    lap = np.abs(ndi.gaussian_laplace(H, 6)) * 36
    lap = np.clip(lap / 0.030, 0, 1) ** 0.6
    cur = sampler(ndi.maximum_filter(lap, 5))
    nodes = []
    slots_y = {}
    for pr in geo.PROVINCES:
        pid = pr["id"]
        cx, cz = (float(v) for v in geo.raw_to_world(*pr["centerRaw"]))
        # sân đặt công trình: san bớt gồ ghề quanh từng vị trí
        Hp = sampler(H)
        pads = []
        for s in layout[pid]["landmarkSlots"]:
            sx, sz, r = cx + s["x"], cz + s["z"], s["footprint"] * 0.62
            a = np.random.default_rng(1).uniform(-1, 1, (400, 2)) * r + [sx, sz]
            pads.append((sx, sz, r, float(np.median(Hp(a[:, 0], a[:, 1])))))

        def h(x, z, pads=pads, Hp=Hp):
            y = Hp(x, z)
            num = y * 0.12
            den = np.full_like(y, 0.12)
            tot = np.zeros_like(y)
            for sx, sz, r, m in pads:
                d = np.hypot(x - sx, z - sz)
                t = np.clip((r * 1.35 - d) / (r * 0.6), 0, 1)
                w = t * t * (3 - 2 * t)
                num = num + w * m
                den = den + w
                tot = np.maximum(tot, w)
            return y * (1 - tot) + (num / den) * tot
        parts = []
        for poly in tinh[pid]:
            g = shapely.Polygon(poly[0], poly[1:]).buffer(-0.007, join_style="mitre")
            for q in getattr(g, "geoms", [g]):
                if q.area < 0.004:
                    continue
                parts.append(mesh_poly(q, h, cur, 0.115, 0.42, HALF, rng))
        off = 0
        P, N, U, T = [], [], [], []
        for p, n, u, t in parts:
            P.append(p); N.append(n); U.append(u); T.append(fix_winding(p, n, t) + off)
            off += len(p)
        nodes.append((f"PROV_{pid}", (cx, 0.0, cz), np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(T), 0))
    write_glb(os.path.join(MODELS, "vietnam_provinces_34.glb"), nodes, ["MAT_PROV_UNOWNED"])

    # ---- đất láng giềng và đảo nhỏ ----
    z = np.load(os.path.join(W, "mat_na.npz"))
    land = np.load(os.path.join(W, "dat.npy"))
    vn = z["label"] > 0
    other = land & ~ndi.binary_erosion(vn, iterations=3) & ~z["island"]
    # hạ thấp dưới hai khay thẻ
    Hn = H * 0.55
    c = (np.arange(S) + .5) * k - geo.SEA_HALF
    X, Z = np.meshgrid(c, c)
    for tx, tz in ((-14.2, 8.2), (-8.2, 14.2)):
        d = np.maximum(np.abs((X - tx) + (Z - tz)), np.abs((X - tx) - (Z - tz))) / math.sqrt(2)
        Hn *= np.clip((d - 2.9) / 1.2, 0.02, 1)
    edge = np.minimum.reduce([X + geo.SEA_HALF, geo.SEA_HALF - X, Z + geo.SEA_HALF, geo.SEA_HALF - Z])
    Hn *= np.clip(edge / 0.6, 0.15, 1)
    hs = sampler(Hn)
    tf = Affine(k, 0, -geo.SEA_HALF, 0, k, -geo.SEA_HALF)
    out = []
    for g, v in features.shapes(other.astype(np.uint8), mask=other, transform=tf, connectivity=4):
        g = shapely.geometry.shape(g).simplify(0.045)
        for q in getattr(g, "geoms", [g]):
            if q.geom_type != "Polygon" or q.area < 0.03:
                continue
            q = shapely.Polygon(q.exterior, [i for i in q.interiors if shapely.Polygon(i).area > 0.05]).buffer(0)
            q = shapely.set_precision(q.buffer(-0.02).buffer(0.01).simplify(0.02), 0.0005)
            for qq in getattr(q, "geoms", [q]):
                if qq.geom_type != "Polygon" or qq.area < 0.03:
                    continue
                out.append(mesh_poly(qq, hs, cur, 0.24, 1.3, 0.035, rng, step=0.9, ybot=-0.02))
    isl = []
    for g, v in features.shapes(z["island"].astype(np.uint8), mask=z["island"], transform=tf, connectivity=8):
        g = shapely.geometry.shape(g).buffer(0.012).simplify(0.012)
        if g.geom_type == "Polygon":
            isl.append(mesh_poly(shapely.Polygon(g.exterior), lambda x, z_: np.full(len(x), 0.05), cur, 0.2, 1, 0.03, rng, step=1, ybot=-0.02))
    nodes = []
    for name, ps in (("DAT_LANG_GIENG", out), ("DAO_NHO", isl)):
        off = 0
        P, N, U, T = [], [], [], []
        for p, n, u, t in ps:
            P.append(p); N.append(n); U.append(u); T.append(fix_winding(p, n, t) + off)
            off += len(p)
        nodes.append((name, (0, 0, 0), np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(T), 0))
    write_glb(os.path.join(MODELS, "sa_ban_nen.glb"), nodes, ["MAT_SA_BAN"])


if __name__ == "__main__":
    main()
