"""Bản đồ giữa bàn cho bản in (RV-026): nền địa hình 300 dpi + đường nét vector, cùng phép chiếu với bàn 3D.

  python tools/print/build_print_map.py --cache <thư mục tải tạm> [--px 4937]

Ra: art/print/ban_do_nen.jpg (nền) và art/print/ban_do_net.json (đường nét, toạ độ theo đơn vị bàn 3D).
Nguồn: độ cao Terrain Tiles trên AWS (SRTM, GMTED2010, ETOPO1), bờ biển – sông – hồ Natural Earth 1:10m,
ranh giới 34 tỉnh OpenStreetMap (data/vn_provinces_34_simplified.json). Cần numpy, scipy, Pillow, shapely.
"""
import argparse, io, json, math, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
import warnings
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from shapely.geometry import shape, Polygon, LineString, box
from shapely.ops import unary_union, linemerge, transform

warnings.filterwarnings('ignore', category=DeprecationWarning)
polys_of = lambda g: [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon']
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'art', 'print')
NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
DEM = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'
HALF = 19.0            # nửa cạnh lòng bàn (layoutSpec.courtyardSize / 2)
SCALE = 0.54           # đơn vị bàn 3D trên một đơn vị bản đồ thô, trùng generate_vietnam_relief_map.py
CX, CZ = -0.6, 0.5
ANG = math.radians(-40.0)
C, S = math.cos(ANG), math.sin(ANG)
K = 5.0                # đơn vị thô trên một độ vĩ
COS16 = math.cos(math.radians(16))


def load_projection():
    data = json.load(open(os.path.join(ROOT, 'data', 'vn_provinces_34_simplified.json'), encoding='utf-8'))
    pts = [(x * C - y * S, x * S + y * C) for p in data['provinces'] for poly in p['rawPolys'] for ring in poly for x, y in ring]
    mx = (min(a for a, _ in pts) + max(a for a, _ in pts)) / 2
    my = (min(b for _, b in pts) + max(b for _, b in pts)) / 2

    def raw_to_board(x, y):
        return CX + (x * C - y * S - mx) * SCALE, CZ + (x * S + y * C - my) * SCALE

    def ll_to_board(lon, lat, z=None):
        lon, lat = np.asarray(lon, float), np.asarray(lat, float)
        return raw_to_board((lon - 105.6) * COS16 * K, (16.0 - lat) * K)

    def board_to_ll(wx, wz):
        a, b = (wx - CX) / SCALE + mx, (wz - CZ) / SCALE + my
        x, y = a * C + b * S, -a * S + b * C
        return x / K / COS16 + 105.6, 16.0 - y / K

    return data, raw_to_board, ll_to_board, board_to_ll


def fetch(url, path):
    if not os.path.exists(path):
        with urllib.request.urlopen(url, timeout=60) as r:
            blob = r.read()
        with open(path, 'wb') as f:
            f.write(blob)
    return path


def load_dem(cache, lon, lat, z=9):
    """Đọc độ cao (m) tại từng điểm, nội suy song tuyến trên lưới Web Mercator."""
    n = 2 ** z
    fx = (lon + 180) / 360 * n * 256 - .5
    r = np.radians(lat)
    fy = (1 - np.log(np.tan(r) + 1 / np.cos(r)) / math.pi) / 2 * n * 256 - .5
    x0, x1, y0, y1 = int(fx.min() // 256), int(fx.max() // 256) + 1, int(fy.min() // 256), int(fy.max() // 256) + 1
    os.makedirs(cache + '/dem', exist_ok=True)
    jobs = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    print('ô độ cao:', len(jobs), flush=True)
    big = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)

    def one(j):
        x, y = j
        p = fetch(DEM.format(z=z, x=x, y=y), f'{cache}/dem/{z}_{x}_{y}.png')
        a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
        big[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768

    with ThreadPoolExecutor(24) as ex:
        list(ex.map(one, jobs))
    return nd.map_coordinates(big, [fy - y0 * 256, fx - x0 * 256], order=1, mode='nearest')


def ramp(v, stops):
    xs = [s[0] for s in stops]
    cs = [[int(s[1][i:i + 2], 16) for i in (1, 3, 5)] for s in stops]
    return np.stack([np.interp(v, xs, [c[k] for c in cs]) for k in range(3)], -1).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', required=True)
    ap.add_argument('--px', type=int, default=4937)   # 418 mm ở 300 dpi
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    data, raw2b, ll2b, b2ll = load_projection()
    N = a.px
    feat = lambda name: json.load(open(fetch(NE + name + '.geojson', f'{a.cache}/{name}.geojson'), encoding='utf-8'))['features']

    # ---- Hình học -------------------------------------------------------
    court = box(-HALF, -HALF, HALF, HALF)
    ax = np.array([-HALF, HALF, HALF, -HALF]); az = np.array([-HALF, -HALF, HALF, HALF])
    lo, la = b2ll(ax, az)
    llbox = box(lo.min() - .5, la.min() - .5, lo.max() + .5, la.max() + .5)

    def to_board(g):
        g = g.intersection(llbox)
        return transform(ll2b, g).intersection(court) if not g.is_empty else g

    land = unary_union([to_board(shape(f['geometry']).buffer(0)) for n in ('ne_10m_land', 'ne_10m_minor_islands') for f in feat(n) if shape(f['geometry']).intersects(llbox)]).buffer(0)
    vn_ne = next(shape(f['geometry']) for f in feat('ne_10m_admin_0_countries') if f['properties'].get('ADM0_A3') == 'VNM')
    islets = {'hoang_sa': [], 'truong_sa': []}
    provs = {}; label_at = {}
    for p in data['provinces']:
        polys = []
        for poly in p['rawPolys']:
            g = Polygon(poly[0], poly[1:]).buffer(0)
            if not g.is_empty:
                polys.append(transform(lambda x, y, z=None: raw2b(np.asarray(x), np.asarray(y)), g))
        provs[p['id']] = unary_union(polys).buffer(0)
    for key, name in (('hoang_sa', 'hoangSaRaw'), ('truong_sa', 'truongSaRaw')):
        for ring in data['islands'][name]:
            q = np.array(ring[:-1], float); c = q.mean(0)
            islets[key].append([round(float(v), 4) for v in raw2b(*c)] + [round(float(np.hypot(*(q - c).T).mean()) * SCALE, 4)])
    rough = unary_union(list(provs.values()))
    vn = to_board(vn_ne.buffer(0)).union(land.intersection(rough.buffer(.02))).buffer(0)
    main_vn = max(vn.geoms, key=lambda g: g.area)
    near = [g for g in land.geoms if g.area < 1 and g.distance(main_vn) < .6 and g.distance(main_vn) < g.distance(unary_union([q for q in land.geoms if q.area > 3]).difference(main_vn.buffer(.05)))]
    vn = unary_union([g for g in vn.geoms if g.area > .0008] + [g for g in near if g.area > .0003])
    print('diện tích VN (đơn vị bàn): NE', round(vn.area, 1), 'OSM giản lược', round(rough.area, 1), flush=True)

    # Đường ranh tỉnh: tô nhãn tỉnh trên lưới, lấp khe bằng tỉnh gần nhất, làm mượt rồi dò đường chung
    M = 3800; f = M / (2 * HALF); ids = list(provs)
    lab = Image.new('I', (M, M), 0); d = ImageDraw.Draw(lab); inside = Image.new('L', (M, M), 0); di = ImageDraw.Draw(inside)
    for i, k in enumerate(ids):
        for q in polys_of(provs[k]): d.polygon([((x + HALF) * f, (y + HALF) * f) for x, y in q.exterior.coords], fill=i + 1)
    for q in polys_of(vn): di.polygon([((x + HALF) * f, (y + HALF) * f) for x, y in q.exterior.coords], fill=1)
    lab = np.asarray(lab).astype(np.int32); inside = np.asarray(inside) > 0
    near_i = nd.distance_transform_edt(lab == 0, return_distances=False, return_indices=True); lab = lab[tuple(near_i)]
    best = np.zeros((M, M), np.float32); sm = lab.copy()
    for i in range(1, len(ids) + 1):
        yy, xx = np.nonzero(lab == i); y0, y1, x0, x1 = max(0, yy.min() - 40), yy.max() + 40, max(0, xx.min() - 40), xx.max() + 40
        g = nd.gaussian_filter((lab[y0:y1, x0:x1] == i).astype(np.float32), 7); w = g > best[y0:y1, x0:x1]
        best[y0:y1, x0:x1][w] = g[w]; sm[y0:y1, x0:x1][w] = i
    seg = {}
    for dy, dx in ((0, 1), (1, 0)):
        A, B = sm[:M - dy, :M - dx], sm[dy:, dx:]; I = inside[:M - dy, :M - dx] | inside[dy:, dx:]
        for y, x in zip(*np.nonzero((A != B) & I)):
            key = tuple(sorted((int(A[y, x]), int(B[y, x])))); e = ((x + 1, y), (x + 1, y + 1)) if dx else ((x, y + 1), (x + 1, y + 1)); seg.setdefault(key, []).append(LineString(e))
    inner = []
    for key, ls in seg.items():
        m = linemerge(ls) if len(ls) > 1 else ls[0]
        for q in (m.geoms if hasattr(m, 'geoms') else [m]):
            c = np.array(q.coords, float)
            if len(c) < 16: continue
            e = c[[0, -1]].copy(); c = nd.gaussian_filter1d(c, 5, axis=0, mode='nearest'); c[0], c[-1] = e
            inner.append(LineString(c / f - HALF))
    for i, k in enumerate(ids):   # vùng nhãn dùng tìm chỗ đặt tên tỉnh
        dt = nd.distance_transform_edt((sm == i + 1) & inside); y, x = np.unravel_index(np.argmax(dt), dt.shape); label_at[k] = [round(x / f - HALF, 3), round(y / f - HALF, 3), round(float(dt[y, x]) / f, 2)]
    print('đoạn ranh tỉnh:', len(inner), 'dài', round(sum(q.length for q in inner), 1), flush=True)

    lines = lambda g: [] if g.is_empty else [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'LineString' and q.length > .15]
    rivers = [{'r': f['properties'].get('scalerank', 9), 'n': f['properties'].get('name') or '', 'g': q} for f in feat('ne_10m_rivers_lake_centerlines') if f['geometry'] and shape(f['geometry']).intersects(llbox) for q in lines(to_board(shape(f['geometry'])))]
    lakes = unary_union([to_board(shape(f['geometry']).buffer(0)) for f in feat('ne_10m_lakes') if shape(f['geometry']).intersects(llbox)])
    borders = [q for f in feat('ne_10m_admin_0_boundary_lines_land') if shape(f['geometry']).intersects(llbox) for q in lines(to_board(shape(f['geometry'])))]

    rnd = lambda pts: [[round(float(x), 3), round(float(y), 3)] for x, y in pts]
    rings = lambda g, t=.006: [rnd(r.coords) for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' for r in [q.simplify(t).exterior, *[h for h in q.simplify(t).interiors]]]
    json.dump({'meta': {'unit': 'đơn vị bàn 3D, gốc ở tâm bàn, x sang phải, z xuống dưới', 'license': 'ODbL-1.0 (ranh giới tỉnh) + Public Domain (Natural Earth)', 'attribution': '© OpenStreetMap contributors (ODbL 1.0); Natural Earth 1:10m; Terrain Tiles (SRTM, GMTED2010, ETOPO1)'},
               'coastVn': rings(vn), 'coastOther': rings(land.difference(vn.buffer(.01)), .01), 'provinceLines': [rnd(q.simplify(.004).coords) for q in inner],
               'countryLines': [rnd(q.simplify(.006).coords) for q in borders], 'rivers': [{'rank': r['r'], 'name': r['n'], 'pts': rnd(r['g'].simplify(.006).coords)} for r in rivers],
               'lakes': rings(lakes) if not lakes.is_empty else [], 'provinceLabel': label_at, 'islets': islets}, open(f'{OUT}/ban_do_net.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

    # ---- Nền ------------------------------------------------------------
    g1 = (np.arange(N) + .5) / N * 2 * HALF - HALF
    WX, WZ = np.meshgrid(g1, g1)
    lon, lat = b2ll(WX, WZ)
    h = load_dem(a.cache, lon, lat); del WX, WZ, lon, lat

    def mask(g):
        im = Image.new('L', (N * 2, N * 2), 0); d = ImageDraw.Draw(im); f = 2 * N / (2 * HALF)
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            if q.geom_type != 'Polygon': continue
            d.polygon([((x + HALF) * f, (y + HALF) * f) for x, y in q.exterior.coords], fill=255)
            for r in q.interiors: d.polygon([((x + HALF) * f, (y + HALF) * f) for x, y in r.coords], fill=0)
        return np.asarray(im.resize((N, N), Image.BOX)).astype(np.float32) / 255

    mv, ml = mask(vn), mask(land.union(vn)); mk = mask(lakes) if not lakes.is_empty else np.zeros_like(mv)
    k = N / 4937
    hl = np.where(ml > .5, np.maximum(h, 0), 0)
    # bóng địa hình nhiều hướng, làm mượt nhẹ để in không bị sạn
    def shade(z, sig, ex):
        z = nd.gaussian_filter(z, sig * k); gy, gx = np.gradient(z); gx *= ex * k; gy *= ex * k
        n = 1 / np.sqrt(gx * gx + gy * gy + 1); out = 0
        for az_, w in ((-45, .6), (0, .22), (-90, .18)):
            t = math.radians(az_); lx, ly, lz = math.sin(t) * .72, -math.cos(t) * .72, .69
            out = out + w * np.clip((-gx * lx - gy * ly + lz) * n, 0, 1)
        return out / .69
    sh = .55 * shade(hl, 1.6, .030) + .45 * shade(hl, 7, .045)
    v = np.clip(hl, 0, 3000)
    cv = ramp(v, [(0, '#bfd98f'), (40, '#a9cf7c'), (150, '#93bf6b'), (400, '#a8bd69'), (800, '#c9b76b'), (1300, '#cf9f5c'), (1900, '#bd8250'), (2600, '#a96f4c'), (3000, '#f2e8dc')])
    co = ramp(v, [(0, '#efe6cf'), (300, '#e7dabb'), (1000, '#dccba6'), (2000, '#cdb78f'), (3000, '#e9dfcd')])
    sv = np.clip(1 + (sh - 1) * 1.15, .42, 1.32)[..., None]; so = np.clip(1 + (sh - 1) * .62, .62, 1.16)[..., None]
    cv = np.clip(cv * sv, 0, 255); co = np.clip(co * so, 0, 255)
    # biển: độ sâu + thềm sáng sát bờ
    dep = nd.gaussian_filter(np.clip(-h, 0, 5000), 10 * k)
    near = nd.gaussian_filter(ml, 34 * k)
    sea = ramp(np.sqrt(dep), [(0, '#a9dbdc'), (6, '#8fcdd3'), (11, '#6db7c6'), (20, '#4c9db6'), (45, '#2f7fa0'), (62, '#236a8c'), (71, '#1f5f80')])
    sea = np.clip(sea * np.clip(1 + (nd.gaussian_filter(shade(-dep, 5, .012), 3 * k) - 1) * .5, .8, 1.15)[..., None] + (near * 46)[..., None], 0, 255)
    img = sea * (1 - ml[..., None]) + co * ml[..., None]
    img = img * (1 - mk[..., None]) + np.array([143, 205, 211], np.float32) * mk[..., None]
    halo = np.clip(nd.gaussian_filter(mv, 13 * k) * 1.5, 0, 1) * (1 - mv)
    img = img * (1 - .30 * halo[..., None]) + np.array([70, 46, 26], np.float32) * (.30 * halo[..., None])
    img = img * (1 - mv[..., None]) + cv * mv[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{OUT}/ban_do_nen.jpg', quality=86, subsampling=0, dpi=(300, 300))
    print('xong', os.path.getsize(f'{OUT}/ban_do_nen.jpg') // 1024, 'KB nền;', os.path.getsize(f'{OUT}/ban_do_net.json') // 1024, 'KB nét')


main()
