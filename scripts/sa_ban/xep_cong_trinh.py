"""Tính cỡ và chỗ đứng của công trình trên 34 mảnh tỉnh, riêng cho lúc có 1, 2 và 3 công trình.

Đầu vào là tệp do do_khoi_cong_trinh.cjs đo ra. Kết quả ghi vào `landmarkLayouts` của
data/province_lifted_layout.json. Mỗi bố cục: khối nằm trọn trong mảnh, không đè nhau, đứng đúng
hoặc gần nhất với vị trí thật (data/landmark_coordinates.json), to nhất có thể nhưng không quá mức
trần theo diện tích, và ít che nhau ở góc máy mặc định. Công trình ở đảo ngoài mảnh thì đứng ở bờ
gần đảo nhất; các công trình sát nhau ngoài đời thì tách ra nhưng giữ đúng hướng so với nhau.

Chạy: python3 scripts/sa_ban/xep_cong_trinh.py <tệp đo.json>   (cần numpy, shapely)
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geo

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LAYOUT = os.path.join(REPO, "data", "province_lifted_layout.json")
EDGE = 0.045            # cách mép mảnh
GAP = 0.40              # khe hở giữa hai công trình, so với cỡ trung bình của chúng
CAP_K, CAP_EXP = 0.8, 0.35   # mức trần = K * diện tích ^ EXP: tỉnh rộng gấp 9 lần chỉ to hơn khoảng 2 lần
TALL = 1.25             # chiều cao tối đa so với mức trần
RATIOS = ((.80, .90, 1.), (.72, .85, 1.), (.62, .79, 1.))   # cỡ bậc 1, 2 so với bậc 3
VIEWS = ((np.pi / 4, np.radians(35.3), 1.), (0., .9, .6))   # góc máy mặc định (chéo góc bàn) và nhìn thẳng cạnh Nam
NEAR = 1.6              # điểm trừ khi đứng xa vị trí thật 1 đơn vị bàn (khoảng 41 km)
TURN, FLIP = .3, 1.              # điểm trừ khi hai công trình đứng sai hướng, đứng ngược phía so với nhau
STAY = .1               # điểm trừ khi công trình cũ phải dời xa lúc lên bậc
HIDE = .35              # điểm trừ khi che nhau
BIG = {1: 1.5, 2: 1.1, 3: 1.1}    # điểm cộng cho cỡ to, đổi lấy vị trí đúng
SHRINK = (1., .95, .9, .85, .8, .75, .7, .65, .6)
FLOOR = {1: (1.15,), 2: (1.1, .97), 3: (1., .97, .97)}    # thu nhỏ thì cũng không bé hơn chừng này lần cỡ cũ
TOO_FAR = 40
KM = 41.2               # số km ứng với 1 đơn vị bàn
N = 40
M = json.load(open(sys.argv[1], encoding="utf-8")) if len(sys.argv) > 1 else None
with open(os.path.join(REPO, "data", "landmark_coordinates.json"), encoding="utf-8") as f:
    COORD = json.load(f)["landmarks"]


def true_spots(pid, base):
    """Vị trí thật của 3 công trình, theo gốc toạ độ của mảnh tỉnh."""
    c = [COORD[f"{pid}_l{i}"] for i in (1, 2, 3)]
    return np.c_[geo.lonlat_to_world([q["lon"] for q in c], [q["lat"] for q in c])] - base


def outline(pid):
    p = M["prov"][pid]
    v = np.array(p["pos"]).reshape(-1, 3)
    u = np.array(p["uvy"])
    t = np.array(p["idx"]).reshape(-1, 3)
    t = t[(u[t] <= .9999).all(1)]
    tri = [Polygon(q) for q in v[t][:, :, [0, 2]]]
    g = unary_union([q.buffer(.0015) for q in tri if q.area > 1e-7])
    main = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    return Polygon(main.exterior)


def hidden(pa, pb, a, b, ha, hb):
    """Phần của khối B bị khối A đứng trước che, cộng qua các góc máy."""
    tot = 0
    for az, el, w in VIEWS:
        rx, rd = np.array([np.cos(az), -np.sin(az)]), np.array([np.sin(az), np.cos(az)])
        ax, bx, bd = a @ rx, b @ rx, b @ rd
        pax, pbx, pad, pbd = pa @ rx, pb @ rx, pa @ rd, pb @ rd
        xo = np.clip(np.minimum(pax + ax.max(), pbx + bx.max()) - np.maximum(pax + ax.min(), pbx + bx.min()), 0, None) / np.ptp(bx)
        top = -pad * np.sin(el) + ha * np.cos(el)
        lo = -(pbd + bd.max()) * np.sin(el)
        hi = -pbd * np.sin(el) + hb * np.cos(el)
        tot = tot + w * np.where(pad > pbd, xo * np.clip((top - lo) / (hi - lo), 0, 1), 0)
    return tot


class Province:
    def __init__(self, pid, base):
        self.size = ()      # cỡ ở bố cục ít công trình hơn: thêm công trình thì cái cũ không được to lên
        self.true = true_spots(pid, base)
        self.pid = pid
        self.poly = outline(pid)
        self.inner = self.poly.buffer(-EDGE)
        shapely.prepare(self.inner)
        x0, z0, x1, z1 = self.poly.bounds
        st = max(x1 - x0, z1 - z0) / N
        gx, gz = np.meshgrid(np.arange(x0, x1, st), np.arange(z0, z1, st))
        g = np.c_[gx.ravel(), gz.ravel()]
        self.g = g[shapely.contains_xy(self.inner, g)]
        self.clear = shapely.distance(shapely.points(self.g), shapely.boundary(self.poly))
        self.cap = CAP_K * self.poly.area ** CAP_EXP
        self.box = [M["box"][f"{pid}_l{i}"] for i in (1, 2, 3)]
        self.hull = [np.array(b["hull"]) for b in self.box]

    def far(self, q, i):
        """Điểm trừ theo quãng lệch, tính thêm ngoài phần không tránh được (đảo nằm ngoài mảnh)."""
        d = np.hypot(*(q - self.true[i]).T)
        d = d - max(0, shapely.distance(self.inner, shapely.points(self.true[i])))
        return NEAR * d * (.5 + d)

    def place(self, n, t, ratio, prev=()):
        """Thử xếp n công trình ở cỡ t; trả về (cỡ, vị trí, điểm) tốt nhất hoặc None nếu không đủ chỗ."""
        s = [min(t * ratio[i], self.cap * ratio[i], self.cap * TALL / self.box[i]["h"],
                 self.size[i] if i < len(self.size) else 9) for i in range(n)]
        cand, base = [], []
        for i in range(n):
            ok = np.flatnonzero(shapely.contains_properly(self.inner, shapely.polygons(self.g[:, None] + self.hull[i][None] * s[i])))
            if not len(ok):
                return None
            sc = .1 * np.minimum(self.clear[ok], .75 * s[i]) - self.far(self.g[ok], i)
            if i < len(prev):
                sc = sc - STAY * np.hypot(*(self.g[ok] - prev[i]).T)
            if n > 1 and len(ok) > 520:      # các chỗ gần vị trí thật nhất, cộng thêm vài chỗ rải đều
                o = np.argsort(-sc)
                o = np.r_[o[:320], np.random.default_rng(0).choice(o[320:], 200, False)]
                ok, sc = ok[o], sc[o]
            q = self.g[ok]
            cand.append(q)
            base.append(sc)
        if n == 1:
            return s, [cand[0][base[0].argmax()]], base[0].max()
        free, cost = {}, {}
        for i in range(n):
            for j in range(i + 1, n):
                a, b = self.hull[i] * s[i], self.hull[j] * s[j]
                pa, pb = cand[i][:, None], cand[j][None]
                nfp = shapely.convex_hull(shapely.multipoints((a[:, None] - b[None]).reshape(-1, 2))).buffer(max(.05, GAP * (s[i] + s[j]) / 2))
                d = pb - pa
                free[i, j] = ~shapely.contains_xy(nfp, d[..., 0], d[..., 1])
                ha, hb = s[i] * self.box[i]["h"], s[j] * self.box[j]["h"]
                w = self.true[j] - self.true[i]
                turn = 1 - (d @ w) / np.maximum(np.hypot(d[..., 0], d[..., 1]) * np.hypot(*w), 1e-9)
                cost[i, j] = HIDE * (hidden(pa, pb, a, b, ha, hb) + hidden(pb, pa, b, a, hb, ha)) \
                    + TURN * turn + FLIP * min(1, np.hypot(*w) * KM / 12) * np.maximum(0, turn - 1)
        if n == 2:
            sc = np.where(free[0, 1], base[0][:, None] + base[1][None] - cost[0, 1], -np.inf)
            k = np.unravel_index(sc.argmax(), sc.shape)
            return (s, [cand[0][k[0]], cand[1][k[1]]], sc[k]) if np.isfinite(sc[k]) else None
        best = (-np.inf, None)
        for a in range(len(cand[0])):
            b, c = np.flatnonzero(free[0, 1][a]), np.flatnonzero(free[0, 2][a])
            if not len(b) or not len(c):
                continue
            sc = np.where(free[1, 2][np.ix_(b, c)], base[1][b][:, None] + base[2][c][None] - cost[1, 2][np.ix_(b, c)]
                          - cost[0, 1][a][b][:, None] - cost[0, 2][a][c][None], -np.inf)
            k = np.unravel_index(sc.argmax(), sc.shape)
            if sc[k] + base[0][a] > best[0]:
                best = (sc[k] + base[0][a], [cand[0][a], cand[1][b[k[0]]], cand[2][c[k[1]]]])
        return (s, best[1], best[0]) if best[1] is not None else None

    def best(self, n, ratio, top, was, prev, slack=1.):
        """Cỡ to nhất còn đủ chỗ (không quá `top`), rồi thử thu nhỏ dần để được đứng gần vị trí thật hơn."""
        lo, hi = 0., top
        if self.place(n, top, ratio):
            lo = top
        while hi - lo > .015:
            m = (lo + hi) / 2
            if self.place(n, m, ratio):
                lo = m
            else:
                hi = m
        floor = max(min(w * f * slack, self.cap * TALL / b["h"]) / q for w, f, b, q in zip(was, FLOOR[n], self.box, ratio))
        res = [(r[2] / n + BIG[n] * k, lo * k, r) for k in SHRINK if k == 1 or lo * k >= floor
               for r in [self.place(n, lo * k, ratio, prev)] if r]
        return max(res, key=lambda q: q[0])

    def flips(self, p):
        """Số cặp công trình đứng ngược phía so với ngoài đời (chỉ tính cặp cách nhau trên 12 km)."""
        return sum((p[j] - p[i]) @ (self.true[j] - self.true[i]) < 0 for j in range(len(p)) for i in range(j)
                   if np.hypot(*(self.true[j] - self.true[i])) * KM > 12)

    def worst(self, p):
        """Quãng lệch lớn nhất (km), bỏ phần không tránh được."""
        return max(np.hypot(*(q - w)) - max(0, shapely.distance(self.inner, shapely.points(w))) for q, w in zip(p, self.true)) * KM


def job(arg):
    pid, base, old = arg
    pr = Province(pid, base)
    was = [min(o["footprint"], o["maxHeight"] / b["h"]) for o, b in zip(old, pr.box)]
    layouts, off, top, prev = {}, {}, pr.cap, ()
    for n in (1, 2, 3):
        for ratio in RATIOS if n == 3 else RATIOS[:1]:
            _, t, (s, p, _) = pr.best(n, ratio, top, was, prev)
            if n < 3 or s[2] >= was[2] * FLOOR[3][2]:
                break
        if pr.worst(p) > TOO_FAR or pr.flips(p):       # còn lệch nhiều: chịu bé hơn một chút để về gần đúng chỗ
            ok = [pr.best(n, q, top, was, prev, k) for q in RATIOS for k in ((.95, .9) if n == 1 else (.95, .9, .85))]
            alt = min(ok, key=lambda q: 60 * pr.flips(q[2][1]) + pr.worst(q[2][1]) - 40 * q[1] / t)
            if 60 * pr.flips(alt[2][1]) + pr.worst(alt[2][1]) < 60 * pr.flips(p) + pr.worst(p) - 10:
                _, t, (s, p, _) = alt
        top, prev, pr.size = t, p, s
        layouts[str(n)] = [
            {"stage": i + 1, "x": round(float(q[0]), 3), "z": round(float(q[1]), 3), "footprint": round(float(k) - .0005, 3),
             "maxHeight": round(float(k) * pr.box[i]["h"] * 1.03, 3)} for i, (k, q) in enumerate(zip(s, p))]
        off[n] = [round(float(np.hypot(*(q - w))) * KM) for q, w in zip(p, pr.true)]
        if pr.flips(p):
            print(f"  {pid} {n} công trình: còn {pr.flips(p)} cặp ngược phía")
    return pid, layouts, was, off


def main():
    with open(LAYOUT, encoding="utf-8") as f:
        data = json.load(f)
    pv = data["provinces"]
    every = {1: [], 2: [], 3: []}
    with Pool() as pool:
        for pid, lay, was, off in pool.imap(job, [(k, (pv[k]["baseX"], pv[k]["baseZ"]), pv[k]["landmarkSlots"]) for k in pv]):
            pv[pid]["landmarkLayouts"] = lay
            for n in every:
                every[n] += off[n]
            print(f"{pid:12} cũ {'/'.join(f'{x:.2f}' for x in was)}   " + "   ".join(
                f"{n}: " + "/".join(f"{o['footprint']:.2f}" for o in lay[str(n)]) + " lệch " + "/".join(map(str, off[n])) for n in every))
    for n, v in every.items():
        print(f"{n} công trình: lệch vị trí thật trung vị {np.median(v):.0f} km, lớn nhất {max(v)} km")
    with open(LAYOUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
