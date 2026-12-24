"""Vẽ icon của trang web từ ranh giới 34 tỉnh thật trong data/, xuất vào public/icons/.

Hình: bản đồ Việt Nam vàng đồng trên nền sơn mài đỏ, luôn có Hoàng Sa và Trường Sa.
Chạy lại: pip install shapely cairosvg pillow && python tools/build_site_icon.py
"""
import io
import json
import math
from pathlib import Path

import cairosvg
from PIL import Image
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'public' / 'icons'
GOLD, RED, DARK = '#F2C14E', '#A81C1C', '#6E0F12'


def load_shapes():
    data = json.loads((ROOT / 'data/vn_provinces_34_simplified.json').read_text(encoding='utf-8'))
    polys = [Polygon(poly[0]).buffer(0) for p in data['provinces'] for poly in p['rawPolys']]
    # Nở ra rồi co lại để lấp khe giữa các tỉnh
    land = unary_union([p.buffer(0.25) for p in polys]).buffer(-0.25)
    isl = data['islands']
    return land, isl['hoangSaRaw'], isl['truongSaRaw']


def island_points(rings):
    return [Polygon(r).centroid.coords[0] for r in rings]


def pick_spread(pts, count):
    """Chọn vài đảo cách xa nhau nhất để ở cỡ nhỏ vẫn thấy là quần đảo."""
    cx = sum(p[0] for p in pts) / len(pts)
    chosen = [min(pts, key=lambda p: abs(p[0] - cx))]
    while len(chosen) < count:
        chosen.append(max(pts, key=lambda p: min(math.dist(p, c) for c in chosen)))
    return chosen


def build_svg(size_map, stroke, dot, dots, drum, rounded):
    """size_map: chiều cao bản đồ trên khung 512; drum: có vòng trống đồng mờ phía sau."""
    land, hs, ts = load_shapes()
    hs, ts = (pick_spread(island_points(g), dots) for g in (hs, ts))
    geoms = [g for g in getattr(land, 'geoms', [land]) if g.area > 0.35]
    x0 = min(g.bounds[0] for g in geoms)
    y0 = min(g.bounds[1] for g in geoms)
    x1 = max([g.bounds[2] for g in geoms] + [p[0] for p in hs + ts])
    y1 = max([g.bounds[3] for g in geoms] + [p[1] for p in hs + ts])
    k = size_map / (y1 - y0)
    ox, oy = 256 - k * (x0 + x1) / 2, 256 - k * (y0 + y1) / 2
    pt = lambda p: (ox + k * p[0], oy + k * p[1])
    path = ''
    for g in geoms:
        ring = g.simplify(1.6 / k).exterior.coords[:-1]
        path += 'M' + 'L'.join('%.0f %.0f' % pt(p) for p in ring) + 'Z'
    islands = ''.join('<circle cx="%.0f" cy="%.0f" r="%g"/>' % (*pt(p), dot) for p in hs + ts)
    rings = ''
    if drum:
        star = ' '.join('%.1f,%.1f' % (256 + r * math.sin(a), 256 - r * math.cos(a))
                        for i in range(28) for r, a in [((92 if i % 2 == 0 else 40), i * math.pi / 14)])
        rings = (f'<g fill="none" stroke="{GOLD}" stroke-opacity=".28" stroke-width="5">'
                 '<circle cx="256" cy="256" r="112"/><circle cx="256" cy="256" r="164" stroke-width="16" stroke-dasharray="5 12.2"/>'
                 f'<circle cx="256" cy="256" r="216"/></g><polygon points="{star}" fill="{GOLD}" fill-opacity=".2"/>')
    rx = 104 if rounded else 0
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
            f'<defs><radialGradient id="g" cy=".4" r=".75"><stop stop-color="{RED}"/><stop offset="1" stop-color="{DARK}"/></radialGradient></defs>'
            f'<rect width="512" height="512" rx="{rx}" fill="url(#g)"/>{rings}'
            f'<g fill="{GOLD}"><path d="{path}" stroke="{GOLD}" stroke-width="{stroke}" stroke-linejoin="round"/>{islands}</g></svg>\n')


def png(svg, size):
    big = Image.open(io.BytesIO(cairosvg.svg2png(svg.encode(), output_width=size * 4, output_height=size * 4)))
    return big.resize((size, size), Image.LANCZOS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # Tab trình duyệt: nét đậm, bỏ hoạ tiết để 16 px vẫn đọc được
    small = build_svg(400, 26, 19, 2, drum=False, rounded=True)
    # Màn hình điện thoại: có vòng trống đồng; bản đồ nằm trong vùng an toàn khi máy cắt tròn
    large = build_svg(356, 7, 7, 6, drum=True, rounded=False)
    (OUT / 'icon.svg').write_text(small, encoding='utf-8')
    png(small, 48).save(ROOT / 'public/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
    for name, size in (('apple-touch-icon', 180), ('icon-192', 192), ('icon-512', 512)):
        png(large, size).convert('RGB').save(OUT / f'{name}.png', optimize=True)


if __name__ == '__main__':
    main()
