"""Làm gọn .glb không giảm số tam giác: bỏ UV của vật liệu không có ảnh, gộp đỉnh trùng, nén pháp tuyến/UV theo KHR_mesh_quantization.

Vị trí đỉnh giữ nguyên float32 nên hộp bao trong audit_glb.mjs không đổi. three.js GLTFLoader đọc trực tiếp, không cần bộ giải mã.
Dùng: python scripts/blender/glb_slim.py vao.glb [ra.glb]
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

import numpy as np

DT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_images(src: Path | str) -> dict[str, bytes]:
    """Lấy nguyên byte ảnh trong .glb theo tên."""
    raw = Path(src).read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    g, binc = json.loads(raw[20:20 + n]), raw[20 + n + 8:]
    vs = [(im["name"], g["bufferViews"][im["bufferView"]]) for im in g.get("images", [])]
    return {k: binc[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for k, v in vs}


def slim_glb(src: Path | str, dst: Path | str | None = None, images: dict[str, bytes] | None = None) -> float:
    """images: ảnh WebP gốc (theo tên) thay cho bản đã bị trình xuất nén lại lần hai."""
    raw = Path(src).read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    g = json.loads(raw[20:20 + n])
    binc = raw[20 + n + 8:]

    def read(i):
        a = g["accessors"][i]
        bv = g["bufferViews"][a["bufferView"]]
        dt, nc = np.dtype(DT[a["componentType"]]), NC[a["type"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride", dt.itemsize * nc)
        rows = np.frombuffer(binc, np.uint8, count=stride * (a["count"] - 1) + dt.itemsize * nc, offset=off)
        ix = np.arange(a["count"])[:, None] * stride + np.arange(dt.itemsize * nc)[None]
        return rows[ix].copy().view(dt).reshape(a["count"], nc)

    out, views, accs = bytearray(), [], []

    def view(data: bytes, **kw):
        while len(out) % 4:
            out.append(0)
        views.append({"buffer": 0, "byteOffset": len(out), "byteLength": len(data), **kw})
        out.extend(data)
        return len(views) - 1

    def textured(mat):
        s = json.dumps(g["materials"][mat]) if mat is not None else ""
        return "Texture" in s

    quant = False
    for mesh in g.get("meshes", []):
        for p in mesh["primitives"]:
            at, mat = p["attributes"], p.get("material")
            pos = read(at["POSITION"]).astype(np.float32)
            nrm = read(at["NORMAL"]).astype(np.float64)
            nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
            nq = np.round(nrm * 127).astype(np.int8)
            uv = read(at["TEXCOORD_0"]).astype(np.float32) if "TEXCOORD_0" in at and textured(mat) else None
            uvq = uv
            if uv is not None and uv.min() >= 0 and uv.max() <= 1:
                uvq = np.round(uv * 65535).astype(np.uint16)
            idx = read(p["indices"]).ravel().astype(np.int64) if "indices" in p else np.arange(len(pos))
            key = np.ascontiguousarray(np.concatenate([a.view(np.uint8).reshape(len(pos), -1) for a in map(np.ascontiguousarray, (pos, nq, *(() if uvq is None else (uvq,))))], 1))
            _, first, inv = np.unique(key.view([("", key.dtype, key.shape[1])]).ravel(), return_index=True, return_inverse=True)
            order = np.argsort(first)
            rank = np.empty_like(order)
            rank[order] = np.arange(len(order))
            keep, idx = first[order], rank[inv.ravel()][idx]
            pos, nq = pos[keep], nq[keep]
            new = {}

            def put(arr, typ, comp, norm=False, stride=None, **kw):
                if stride:
                    pad = np.zeros((len(arr), stride), np.uint8)
                    b = np.ascontiguousarray(arr).view(np.uint8).reshape(len(arr), -1)
                    pad[:, : b.shape[1]] = b
                    data, v = pad.tobytes(), {"byteStride": stride, "target": 34962}
                else:
                    data, v = arr.tobytes(), {"target": kw.pop("target", 34962)}
                accs.append({"bufferView": view(data, **v), "componentType": comp, "count": len(arr), "type": typ, **({"normalized": True} if norm else {}), **kw})
                return len(accs) - 1

            new["POSITION"] = put(pos, "VEC3", 5126, min=pos.min(0).tolist(), max=pos.max(0).tolist())
            new["NORMAL"] = put(nq, "VEC3", 5120, True, 4)
            quant = True
            if uvq is not None:
                q = uvq[keep]
                new["TEXCOORD_0"] = put(q, "VEC2", 5123, True) if q.dtype == np.uint16 else put(q, "VEC2", 5126)
            p["attributes"] = new
            p["indices"] = put(idx.astype(np.uint16 if len(pos) < 65535 else np.uint32), "SCALAR", 5123 if len(pos) < 65535 else 5125, target=34963)
    for im in g.get("images", []):
        bv = g["bufferViews"][im["bufferView"]]
        o = bv.get("byteOffset", 0)
        im["bufferView"] = view((images or {}).get(im.get("name"), binc[o:o + bv["byteLength"]]))
    while len(out) % 4:
        out.append(0)
    g["bufferViews"], g["accessors"], g["buffers"] = views, accs, [{"byteLength": len(out)}]
    if quant:
        for k in ("extensionsUsed", "extensionsRequired"):
            g[k] = sorted(set(g.get(k, [])) | {"KHR_mesh_quantization"})
    js = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    blob = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(out)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out)
    dst = Path(dst or src)
    dst.write_bytes(blob)
    return len(blob) / 1024.0


if __name__ == "__main__":
    a = Path(sys.argv[1])
    b = Path(sys.argv[2]) if len(sys.argv) > 2 else a
    k0 = a.stat().st_size / 1024
    print(f"{a.name}: {k0:.1f} KB -> {slim_glb(a, b):.1f} KB")
