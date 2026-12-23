"""Bước 5 (chạy một lần): dời khối quần đảo Hoàng Sa trong board_tabletop_56.glb sang khoảng biển trống
giữa đảo Hải Nam và bờ biển miền Trung, trải lại UV theo ảnh sa bàn mới. Chạy lại nhiều lần vẫn đúng."""
import json
import os
import struct

import numpy as np

import geo

P = os.path.join(geo.REPO, "public", "models", "board_tabletop_56.glb")


def main():
    b = bytearray(open(P, "rb").read())
    n = struct.unpack("<I", b[12:16])[0]
    J = json.loads(b[20:20 + n])
    o = 28 + n
    for name, key in (("HOANG_SA_ISLANDS", "hoangSaRaw"), ("TRUONG_SA_ISLANDS", "truongSaRaw")):
        nd = next(x for x in J["nodes"] if x["name"] == name)
        t = np.array(nd.get("translation", [0, 0, 0]), float)
        assert not nd.get("rotation") and not nd.get("scale"), nd
        (cx, cz), bw, bd = geo.INSET[key]
        for pr in J["meshes"][nd["mesh"]]["primitives"]:
            def arr(k):
                a = J["accessors"][pr["attributes"][k]]
                v = J["bufferViews"][a["bufferView"]]
                assert a["componentType"] == 5126, a
                c = {"VEC3": 3, "VEC2": 2}[a["type"]]
                st = v.get("byteStride", c * 4) // 4
                f = np.frombuffer(b, np.float32, count=a["count"] * st - (st - c), offset=o + v.get("byteOffset", 0) + a.get("byteOffset", 0))
                return a, np.lib.stride_tricks.as_strided(f, (a["count"], c), (st * 4, 4))
            a, p = arr("POSITION")
            w = p[:, [0, 2]] + t[[0, 2]]
            mn, mx = w.min(0), w.max(0)
            # khối đảo nằm trong hộp bw×bd xoay -40 độ: giữ tỉ lệ, chỉ dời tâm và thu theo hộp mới
            raw = [np.array(r, float) for r in geo.MAP["islands"][key] if len(r) >= 3]
            allp = np.concatenate(raw)
            c0 = (allp.min(0) + allp.max(0)) / 2
            sc = min(bw / np.ptp(allp[:, 0]), bd / np.ptp(allp[:, 1]))
            q = (allp - c0) * sc
            ref = np.stack([cx + q[:, 0] * geo.CA - q[:, 1] * geo.SA, cz + q[:, 0] * geo.SA + q[:, 1] * geo.CA], 1)
            # so tâm hộp bao thế giới của dữ liệu gốc và của lưới để suy ra phép dời
            k = np.ptp(ref, 0).max() / (mx - mn).max()
            new = (w - (mn + mx) / 2) * min(1, k * 1.02) + (ref.min(0) + ref.max(0)) / 2
            print(name, "tỉ lệ", round(min(1, k * 1.02), 3), "tâm", (mn + mx) / 2, "->", new.min(0), new.max(0))
            p.setflags(write=True) if not p.flags.writeable else None
            p[:, 0], p[:, 2] = new[:, 0] - t[0], new[:, 1] - t[2]
            a["min"], a["max"] = [float(v) for v in p.min(0)], [float(v) for v in p.max(0)]
            _, uv = arr("TEXCOORD_0")
            uv[:, 0], uv[:, 1] = (new[:, 0] + geo.SEA_HALF) / geo.SPAN, (new[:, 1] + geo.SEA_HALF) / geo.SPAN
    js = json.dumps(J, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    body = b[o - 8:]
    open(P, "wb").write(struct.pack("<III", 0x46546C67, 2, 20 + len(js) + len(body)) + struct.pack("<II", len(js), 0x4E4F534A) + js + body)


if __name__ == "__main__":
    main()
