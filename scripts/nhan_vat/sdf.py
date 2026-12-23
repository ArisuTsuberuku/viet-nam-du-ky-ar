"""Bộ dựng khối bằng hàm khoảng cách (SDF): ghép mềm các khối tròn, lấy lưới, giảm tam giác, nướng bóng.

Dùng chung cho nhân vật (nhan_vat.py) và xe cộ (xe_co.py). Trục: x phải, y lên, z ra trước. Đơn vị: 1 = 1% chiều cao nhân vật.
Mỗi Piece = một khối đặc một vật liệu; màu từng đỉnh có thể tô bằng hàm. Mỗi Part = một nút có khớp trong .glb.
"""
import json
import struct

import numpy as np
from skimage import measure

A = np.asarray


def hx(s):
    """'#rrggbb' (sRGB) -> tuyến tính, đúng quy ước COLOR_0 của glTF."""
    c = A([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


# ---------- khối cơ bản: nhận P (N,3), trả khoảng cách ----------
def _v(p):
    return A(p, float)


def ell(c, r):
    c, r = _v(c), _v(r) * np.ones(3)

    def f(P):
        q = P - c
        k0 = np.linalg.norm(q / r, axis=1)
        k1 = np.linalg.norm(q / (r * r), axis=1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
    f.box = (c - r, c + r)
    return f


def cone(a, b, ra, rb):
    """Ống tròn thuôn hai đầu tròn."""
    a, b = _v(a), _v(b)
    ba = b - a
    L2 = ba @ ba

    def f(P):
        t = np.clip((P - a) @ ba / L2, 0, 1)
        return np.linalg.norm(P - a - t[:, None] * ba, axis=1) - (ra + (rb - ra) * t)
    m = max(ra, rb)
    f.box = (np.minimum(a, b) - m, np.maximum(a, b) + m)
    return f


def box(c, h, r=0., rot=None):
    c, h = _v(c), _v(h)
    R = np.eye(3) if rot is None else rot

    def f(P):
        q = np.abs((P - c) @ R) - h + r
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    e = np.abs(R) @ h
    f.box = (c - e, c + e)
    return f


def revolve(pts, c=(0, 0, 0), sx=1., sz=1., r=0.):
    """Khối tròn xoay quanh trục y từ đường viền kín [(bán kính, cao)...]; sx, sz bóp dẹt."""
    pts, c = A(pts, float), _v(c)

    def f(P):
        q = P - c
        x = np.stack([np.hypot(q[:, 0] / sx, q[:, 2] / sz), q[:, 1]], 1)
        d = np.full(len(x), 1e9)
        s = np.ones(len(x))
        n = len(pts)
        for i in range(n):
            j = i - 1
            e = pts[j] - pts[i]
            w = x - pts[i]
            b = w - e * np.clip((w @ e) / (e @ e), 0, 1)[:, None]
            d = np.minimum(d, (b * b).sum(1))
            c1, c2, c3 = x[:, 1] >= pts[i][1], x[:, 1] < pts[j][1], e[0] * w[:, 1] > e[1] * w[:, 0]
            s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        return s * np.sqrt(d) * min(sx, sz, 1) - r
    m = pts[:, 0].max() + r
    f.box = (c + [-m * sx, pts[:, 1].min() - r, -m * sz], c + [m * sx, pts[:, 1].max() + r, m * sz])
    return f


def torus(c, R, r, axis=1, sy=1.):
    c = _v(c)
    o = [i for i in range(3) if i != axis]

    def f(P):
        q = P - c
        return np.hypot(np.hypot(q[:, o[0]], q[:, o[1]]) - R, q[:, axis] / sy) * min(1, sy) - r
    e = np.full(3, R + r)
    e[axis] = r * sy
    f.box = (c - e, c + e)
    return f


def tube(pts, rad):
    pts = A(pts, float)
    rad = np.broadcast_to(rad, len(pts)).astype(float)
    fs = [cone(pts[i], pts[i + 1], rad[i], rad[i + 1]) for i in range(len(pts) - 1)]
    return union(*fs)


def slab(poly, z0, z1, r=.0, axis=2):
    """Đùn đa giác (toạ độ 2 trục còn lại theo thứ tự x,y / z,y) từ z0 tới z1."""
    base = revolve  # noqa: F841  (cùng công thức dấu bên dưới)
    pts = A(poly, float)
    o = {2: (0, 1), 0: (2, 1), 1: (0, 2)}[axis]

    def f(P):
        x = P[:, o]
        d = np.full(len(x), 1e9)
        s = np.ones(len(x))
        for i in range(len(pts)):
            j = i - 1
            e = pts[j] - pts[i]
            w = x - pts[i]
            b = w - e * np.clip((w @ e) / (e @ e), 0, 1)[:, None]
            d = np.minimum(d, (b * b).sum(1))
            c1, c2, c3 = x[:, 1] >= pts[i][1], x[:, 1] < pts[j][1], e[0] * w[:, 1] > e[1] * w[:, 0]
            s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        d = s * np.sqrt(d) + r
        z = np.abs(P[:, axis] - (z0 + z1) / 2) - abs(z1 - z0) / 2 + r
        return np.minimum(np.maximum(d, z), 0) + np.hypot(np.maximum(d, 0), np.maximum(z, 0)) - r
    lo, hi = np.zeros(3), np.zeros(3)
    lo[list(o)], hi[list(o)] = pts.min(0), pts.max(0)
    lo[axis], hi[axis] = min(z0, z1), max(z0, z1)
    f.box = (lo, hi)
    return f


# ---------- phép ghép ----------
def _bb(fs):
    return np.min([f.box[0] for f in fs], 0), np.max([f.box[1] for f in fs], 0)


def union(*fs, k=0.):
    def g(P):
        d = fs[0](P)
        for f in fs[1:]:
            e = f(P)
            if k:
                h = np.maximum(k - np.abs(d - e), 0) / k
                d = np.minimum(d, e) - h * h * h * k / 6
            else:
                d = np.minimum(d, e)
        return d
    lo, hi = _bb(fs)
    g.box = (lo - k / 4, hi + k / 4)
    return g


def cut(f, *gs, k=0.):
    def h(P):
        d = f(P)
        for g in gs:
            e = -g(P)
            if k:
                q = np.maximum(k - np.abs(d - e), 0) / k
                d = np.maximum(d, e) + q * q * q * k / 6
            else:
                d = np.maximum(d, e)
        return d
    h.box = f.box
    return h


def inter(f, g):
    def h(P):
        return np.maximum(f(P), g(P))
    h.box = (np.maximum(f.box[0], g.box[0]), np.minimum(f.box[1], g.box[1]))
    return h


def shell(f, t):
    def h(P):
        return np.abs(f(P)) - t
    h.box = (f.box[0] - t, f.box[1] + t)
    return h


def warp(f, fn, box_):
    """fn: P -> P đã nắn ngược về không gian của f."""
    def h(P):
        return f(fn(P))
    h.box = (A(box_[0], float), A(box_[1], float))
    return h


def moved(f, t=(0, 0, 0), R=None):
    t = _v(t)
    R = np.eye(3) if R is None else R

    def h(P):
        return f((P - t) @ R)
    lo, hi = f.box
    cs = A([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) @ R.T + t
    h.box = (cs.min(0), cs.max(0))
    return h


def half(axis, sign, at):
    """Nửa không gian: giữ phần sign*(p[axis]-at) < 0."""
    def h(P):
        return sign * (P[:, axis] - at)
    h.box = (np.full(3, -1e3), np.full(3, 1e3))
    return h


def rot(axis, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return {'x': A([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': A([[c, 0, s], [0, 1, 0], [-s, 0, c]]), 'z': A([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


# ---------- lưới ----------
def mesh(f, tris, res=90, lap=0):
    lo, hi = f.box
    lo, hi = lo - .6, hi + .6
    h = (hi - lo).max() / res
    n = np.ceil((hi - lo) / h).astype(int) + 1
    ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    D = np.concatenate([f(G[i:i + 400000]) for i in range(0, len(G), 400000)]).reshape(n)
    V, T, _, _ = measure.marching_cubes(D, 0, spacing=(h,) * 3)
    V = V + lo
    T = T[:, ::-1]
    import pyfqmr
    if len(T) > tris:
        s = pyfqmr.Simplify()
        s.setMesh(V, T)
        s.simplify_mesh(target_count=tris, aggressiveness=5, preserve_border=True, verbose=False)
        V, T, _ = s.getMesh()
        V, T = A(V, float), A(T, int)
    # kéo đỉnh về đúng mặt rồi lấy pháp tuyến từ gradient
    for _ in range(3):
        N = grad(f, V)
        V = V - N * np.clip(f(V), -h, h)[:, None]
    N = grad(f, V, .12)
    c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    area = np.linalg.norm(c, axis=1)
    T = T[area > 1e-7]
    c = c[area > 1e-7]
    if (c * N[T].mean(1)).sum() < 0:
        T = T[:, ::-1]
    return V, N, T


def grad(f, V, e=.05):
    g = np.stack([f(V + d) - f(V - d) for d in np.eye(3) * e], 1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


class Part:
    """Một nút có khớp: pivot là tâm xoay (toạ độ nhân vật)."""

    def __init__(self, name, pivot=(0, 0, 0)):
        self.name, self.pivot, self.pieces, self.kids = name, A(pivot, float), [], []

    GIAM = 1.   # hệ số chung để thêm bớt tam giác

    def add(self, mat, f, col, tris=600, res=90, ao=1., uv=None):
        """uv: hàm (V, N) -> (n, 2); trục u quấn vòng quanh (đường nối được tách đỉnh tự động)."""
        V, N, T = mesh(f, int(tris * self.GIAM) if tris > 200 else tris, res)
        UV = None
        if uv is not None:
            UV = A(uv(V, N), float)
            per = UV[T, 0]
            lap = getattr(uv, 'lap', 1)     # số lần ảnh lặp quanh thân: qua đường nối thì cộng đúng lap vòng
            hi = per.max(1) - per.min(1) > .5 * lap
            m = np.zeros(per.shape, bool)
            m[hi] = per[hi] < (np.floor(per[hi].min(1, keepdims=True)) + .5 if lap == 1 else .5 * lap)
            if m.any():
                old = T[m]
                T = T.copy()
                T[m] = len(V) + np.arange(len(old))
                V, N = np.concatenate([V, V[old]]), np.concatenate([N, N[old]])
                UV = np.concatenate([UV, UV[old] + [lap, 0]])
        self.pieces.append([mat, V, N, T, col, f, ao, UV])
        return self

    def raw(self, mat, V, N, T, col, ao=0., uv=None):
        self.pieces.append([mat, A(V, float), A(N, float), A(T, int), col, None, ao, uv])
        return self

    def vai(self, mat, fn, nu, nv, col, day=.32, ao=.6, uv=None):
        """Tấm vải theo tham số: fn(u, v) -> (x, y, z), u ngang -1..1, v dọc 0..1; có hai mặt và mép."""
        U, W = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing='ij')
        P = fn(U.ravel(), W.ravel())
        e = 1e-3
        du, dv = fn(U.ravel() + e, W.ravel()) - P, fn(U.ravel(), W.ravel() + e) - P
        N = np.cross(du, dv)
        lech = np.linalg.norm(N, axis=1) < 1e-12
        if lech.any():      # đỉnh suy biến (mép chụm một điểm): lùi vào trong một chút
            u2, v2 = U.ravel() * .97, np.clip(W.ravel(), .03, .97)
            N[lech] = np.cross(fn(u2 + e, v2) - fn(u2, v2), fn(u2, v2 + e) - fn(u2, v2))[lech]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        i = (np.arange(nu - 1)[:, None] * nv + np.arange(nv - 1)[None]).ravel()
        T = np.concatenate([np.stack([i, i + nv, i + nv + 1], 1), np.stack([i, i + nv + 1, i + 1], 1)])
        uvs = np.stack([(U.ravel() + 1) / 2, W.ravel()], 1) if uv else None
        vien = [np.arange(nu) * nv, (nu - 1) * nv + np.arange(nv), np.arange(nu)[::-1] * nv + nv - 1, np.arange(nv)[::-1]]
        self.raw(mat, P + N * day, N, T, col, ao, uvs)
        self.raw(mat, P - N * day, -N, T[:, ::-1], col, ao, uvs)
        for r in vien:
            a, b = r[:-1], r[1:]
            Q = np.concatenate([P[r] + N[r] * day, P[r] - N[r] * day])
            t = np.cross(P[r[-1]] - P[r[0]], N[r].mean(0))
            t = t / (np.linalg.norm(t) + 1e-9)
            if t @ (P[r].mean(0) - P.mean(0)) < 0:
                t = -t
            k, n = np.arange(len(a)), len(r)
            F = np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k, k + n + 1, k + n], 1)])
            c = np.cross(Q[F[0, 1]] - Q[F[0, 0]], Q[F[0, 2]] - Q[F[0, 0]])
            self.raw(mat, Q, np.tile(t, (2 * n, 1)), F if c @ t > 0 else F[:, ::-1], col, 0, np.tile(uvs[r], (2, 1)) if uv else None)
        return self


def bake(parts, scale, ground=0.):
    """Tính bóng tiếp xúc từ hợp mọi khối, trả danh sách nút sẵn sàng ghi."""
    fs = [p[5] for q in parts for p in q.pieces if p[5] is not None]

    def scene(P):
        d = P[:, 1] - ground if ground is not None else np.full(len(P), 1e9)
        for f in fs:
            lo, hi = f.box
            m = ((P > lo - 14) & (P < hi + 14)).all(1)
            if m.any():
                e = np.full(len(P), 1e9)
                e[m] = f(P[m])
                d = np.minimum(d, e)
        return d
    out = []
    for q in parts:
        g = {}
        for mat, V, N, T, col, f, ao, uv in q.pieces:
            C = hx(col) * np.ones((len(V), 3)) if isinstance(col, str) else A(col(V, N), float)
            if ao:
                o = np.zeros(len(V))
                w = 0
                for i, s in enumerate((1.2, 2.6, 5., 9.)):
                    k = .62 ** i
                    o += k * np.clip((s - scene(V + N * s)) / s, 0, 1)
                    w += k
                C = C * (1 - .62 * ao * (o / w))[:, None] ** 1.25
            g.setdefault(mat, []).append((V, N, T, C, uv))
        out.append((q, g))
    return out


def write_glb(path, groups, mats, scale=.01, images=None, extras=None):
    """groups: [(tên nhóm, [Part...])]; mats: {tên: dict glTF}. Lượng tử hoá để tệp nhỏ."""
    J = {"asset": {"version": "2.0", "generator": "viet-nam-du-ky nhan_vat"}, "extensionsUsed": ["KHR_mesh_quantization"], "extensionsRequired": ["KHR_mesh_quantization"],
         "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": []}
    B = bytearray()
    names = list(mats)
    J["materials"] = [{"name": n, **m} for n, m in mats.items()]
    if images:      # ảnh webp nhúng, đánh số đúng thứ tự images
        J["extensionsUsed"].append("EXT_texture_webp")
        J["extensionsRequired"].append("EXT_texture_webp")
        J["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
        J["images"], J["textures"] = [], []
        for i, (n, b) in enumerate(images.items()):
            while len(B) % 4:
                B.append(0)
            J["bufferViews"].append({"buffer": 0, "byteOffset": len(B), "byteLength": len(b)})
            B.extend(b)
            J["images"].append({"name": n, "mimeType": "image/webp", "bufferView": len(J["bufferViews"]) - 1})
            J["textures"].append({"sampler": 0, "extensions": {"EXT_texture_webp": {"source": i}}})

    def acc(a, ct, ty, target, norm=False, mm=False, stride=None):
        while len(B) % 4:
            B.append(0)
        v = {"buffer": 0, "byteOffset": len(B), "byteLength": a.nbytes, "target": target}
        if stride:
            v["byteStride"] = stride
        J["bufferViews"].append(v)
        B.extend(a.tobytes())
        d = {"bufferView": len(J["bufferViews"]) - 1, "componentType": ct, "count": len(a) if a.ndim > 1 else a.size, "type": ty}
        if norm:
            d["normalized"] = True
        if mm:
            d["min"], d["max"] = a[:, :3].min(0).tolist(), a[:, :3].max(0).tolist()
        J["accessors"].append(d)
        return len(J["accessors"]) - 1

    tot = {}
    for gname, parts, ground in groups:
        kids = []
        nt = 0
        for q, g in bake(parts, scale, ground):
            Vall = np.concatenate([p[0] for L in g.values() for p in L]) - q.pivot
            half_ = np.abs(Vall).max() * scale * 1.0001
            prims = []
            for mat, L in g.items():
                V = np.concatenate([p[0] for p in L]) - q.pivot
                N = np.concatenate([p[1] for p in L])
                C = np.concatenate([p[3] for p in L])
                off = np.cumsum([0] + [len(p[0]) for p in L[:-1]])
                T = np.concatenate([p[2] + o for p, o in zip(L, off)])
                P = np.zeros((len(V), 4), np.int16)
                P[:, :3] = np.round(V * scale / half_ * 32767)
                Nq = np.zeros((len(V), 4), np.int8)
                Nq[:, :3] = np.round(np.clip(N, -1, 1) * 127)
                Cq = np.full((len(V), 4), 255, np.uint8)
                Cq[:, :3] = np.round(np.clip(C, 0, 1) * 255)
                UVq = np.concatenate([p[4] for p in L]).astype(np.float32) if L[0][4] is not None else None
                khoa = np.concatenate([P[:, :3], Nq[:, :3], Cq[:, :3]] + ([np.round(UVq * 4096)] if UVq is not None else []), 1).astype(np.int64)
                _, i0, inv = np.unique(khoa, axis=0, return_index=True, return_inverse=True)     # gộp đỉnh trùng hệt nhau
                P, Nq, Cq, T, UVq = P[i0], Nq[i0], Cq[i0], inv.ravel()[T], UVq[i0] if UVq is not None else None
                T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
                nt += len(T)
                idx = T.astype(np.uint16 if len(P) < 65535 else np.uint32).ravel()
                prims.append({"attributes": {"POSITION": acc(P, 5122, "VEC3", 34962, True, True, 8), "NORMAL": acc(Nq, 5120, "VEC3", 34962, True, stride=4), "COLOR_0": acc(Cq, 5121, "VEC4", 34962, True, stride=4),                               **({"TEXCOORD_0": acc(UVq, 5126, "VEC2", 34962)} if UVq is not None else {})},
                              "indices": acc(idx, 5123 if idx.dtype == np.uint16 else 5125, "SCALAR", 34963), "material": names.index(mat)})
            J["meshes"].append({"name": f"{gname}_{q.name}", "primitives": prims})
            J["nodes"].append({"name": f"{gname}_{q.name}_M", "mesh": len(J["meshes"]) - 1, "scale": [half_] * 3})
            J["nodes"].append({"name": f"{gname}_{q.name}", "children": [len(J["nodes"]) - 1], "translation": (q.pivot * scale).tolist()})
            q.node = len(J["nodes"]) - 1
        for q in parts:
            if q.kids:
                n = J["nodes"][q.node]
                for k in q.kids:
                    n["children"].append(k.node)
                    J["nodes"][k.node]["translation"] = ((k.pivot - q.pivot) * scale).tolist()
        sub = {id(k) for q in parts for k in q.kids}
        kids = [q.node for q in parts if id(q) not in sub]
        J["nodes"].append({"name": gname, "children": kids, **({"extras": extras} if extras else {})})
        J["scenes"][0]["nodes"].append(len(J["nodes"]) - 1)
        tot[gname] = nt
    while len(B) % 4:
        B.append(0)
    J["buffers"] = [{"byteLength": len(B)}]
    js = json.dumps(J, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as fo:
        fo.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(B)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(B), 0x004E4942) + bytes(B))
    print(path, tot, sum(tot.values()), "tam giác", round((28 + len(js) + len(B)) / 1024), "KB")
