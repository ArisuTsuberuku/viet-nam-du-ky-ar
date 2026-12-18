#!/usr/bin/env python3
"""
Tải và chuẩn hóa ranh giới 34 tỉnh/thành phố Việt Nam sau sáp nhập 2025
từ OpenStreetMap (ODbL 1.0, relation/49915), cắt gọn theo đường bờ biển thực tế
của Natural Earth 1:10m Land & Minor Islands (Public Domain) để loại bỏ vùng
lãnh hải 12 hải lý trên biển và giữ nguyên đường nét địa lí chữ S sắc nét.

Nguồn dữ liệu:
  - Ranh giới hành chính 34 tỉnh: OpenStreetMap contributors (ODbL 1.0) — relation/49915
  - Đường bờ biển đất liền & đảo ven bờ: Natural Earth 1:10m Land & Minor Islands (Public Domain)
  - Quần đảo Hoàng Sa & Trường Sa: Tọa độ địa lí công khai tự biên tập

Lưu cache & xuất GeoJSON ngoài OneDrive:
  D:\\Dev_Cache\\viet-nam-du-ky-ar\\osm_provinces_34_raw.geojson

Cách chạy:
  python tools/fetch_osm_provinces_34.py
  python tools/fetch_osm_provinces_34.py --refresh
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import time
import urllib.parse
import urllib.request
from pathlib import Path

from shapely.geometry import MultiPolygon, Polygon, box, shape
from shapely.ops import unary_union

CACHE_DIR = Path(r"D:\Dev_Cache\viet-nam-du-ky-ar")
DEFAULT_OUT = CACHE_DIR / "osm_provinces_34_raw.geojson"
OSM_RAW_CACHE = CACHE_DIR / "osm_provinces_nominatim_cache.json"
NE_LAND_CACHE = CACHE_DIR / "ne_10m_land.geojson"
NE_ISLANDS_CACHE = CACHE_DIR / "ne_10m_minor_islands.geojson"

NE_LAND_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_land.geojson"
NE_ISLANDS_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_minor_islands.geojson"
USER_AGENT = "VietNamDuKyAR/1.0 (https://github.com/ArisuTsuberuku/viet-nam-du-ky-ar)"

# 34 relation admin_level=4 trực thuộc relation/49915 trên OpenStreetMap (ODbL 1.0)
OSM_RELATION_MAP = {
    1875748: ("an_giang", "32", "An Giang", "An Giang, Kiên Giang"),
    1902690: ("bac_ninh", "02", "Bắc Ninh", "Bắc Ninh, Bắc Giang"),
    1873490: ("ca_mau", "34", "Cà Mau", "Cà Mau, Bạc Liêu"),
    1874283: ("can_tho", "33", "TP. Cần Thơ", "Cần Thơ, Sóc Trăng, Hậu Giang"),
    1844412: ("cao_bang", "07", "Cao Bằng", "Cao Bằng"),
    1891418: ("da_nang", "21", "Đà Nẵng", "Đà Nẵng, Quảng Nam"),
    1884034: ("dak_lak", "25", "Đắk Lắk", "Đăk Lăk, Phú Yên"),
    1903340: ("dien_bien", "13", "Điện Biên", "Điện Biên"),
    1904421: ("dong_nai", "28", "Đồng Nai", "Đồng Nai, Bình Phước"),
    1875866: ("dong_thap", "31", "Đồng Tháp", "Đồng Tháp, Tiền Giang"),
    1884018: ("gia_lai", "24", "Gia Lai", "Gia Lai, Bình Định"),
    1903516: ("ha_noi", "01", "Hà Nội", "Hà Nội"),
    1898458: ("ha_tinh", "18", "Hà Tĩnh", "Hà Tĩnh"),
    1902682: ("hai_phong", "04", "Hải Phòng", "Hải Phòng, Hải Dương"),
    1891483: ("hue", "20", "Huế", "Huế"),
    1901032: ("hung_yen", "05", "Hưng Yên", "Hưng Yên, Thái Bình"),
    1887959: ("khanh_hoa", "23", "Khánh Hòa", "Khánh Hòa, Ninh Thuận"),
    1903322: ("lai_chau", "14", "Lai Châu", "Lai Châu"),
    1885367: ("lam_dong", "26", "Lâm Đồng", "Lâm Đồng, Đắk Nông, Bình Thuận"),
    5522596: ("lang_son", "11", "Lạng Sơn", "Lạng Sơn"),
    1903400: ("lao_cai", "09", "Lào Cai", "Lào Cai, Yên Bái"),
    1898509: ("nghe_an", "17", "Nghệ An", "Nghệ An"),
    1900963: ("ninh_binh", "06", "Ninh Bình", "Hà Nam, Ninh Bình, Nam Định"),
    1902930: ("phu_tho", "12", "Phú Thọ", "Phú Thọ, Vĩnh Phúc, Hoà Bình"),
    1890793: ("quang_ngai", "22", "Quảng Ngãi", "Quảng Ngãi, Kon Tum"),
    1902947: ("quang_ninh", "03", "Quảng Ninh", "Quảng Ninh"),
    1895630: ("quang_tri", "19", "Quảng Trị", "Quảng Trị, Quảng Bình"),
    1903291: ("son_la", "15", "Sơn La", "Sơn La"),
    1898961: ("tay_ninh", "27", "Tây Ninh", "Tây Ninh, Long An"),
    1902967: ("thai_nguyen", "10", "Thái Nguyên", "Thái Nguyên, Bắc Kạn"),
    1898590: ("thanh_hoa", "16", "Thanh Hóa", "Thanh Hóa"),
    1973756: ("tp_hcm", "79", "TP. Hồ Chí Minh", "TP HCM, Bình Dương, Bà Rịa - Vũng Tàu"),
    1903418: ("tuyen_quang", "08", "Tuyên Quang", "Tuyên Quang, Hà Giang"),
    1875887: ("vinh_long", "30", "Vĩnh Long", "Vĩnh Long, Trà Vinh, Bến Tre"),
}

# Cụm đảo Hoàng Sa (thuộc TP. Đà Nẵng) — kích thước thanh thoát, đúng tỷ lệ bản đồ
HOANG_SA_ISLETS = [
    (111.61, 16.53, 0.042),  # Đảo Hoàng Sa
    (112.34, 16.83, 0.044),  # Đảo Phú Lâm
    (111.71, 16.45, 0.034),  # Đảo Quang Hòa
    (111.64, 16.49, 0.030),  # Đảo Hữu Nhật
    (111.58, 16.51, 0.028),  # Đảo Duy Mộng
    (112.27, 16.95, 0.030),  # Đảo Cây
    (112.41, 16.92, 0.028),  # Đảo Bắc
    (112.73, 16.66, 0.036),  # Đảo Linh Côn
    (111.20, 15.78, 0.034),  # Đảo Tri Tôn
    (112.52, 16.46, 0.026),  # Bãi Đá Bông Bay
]

# Cụm đảo Trường Sa (thuộc tỉnh Khánh Hòa) — phân bố đều các cụm Bắc/Giữa/Nam
TRUONG_SA_ISLETS = [
    (114.33, 11.43, 0.044),  # Đảo Song Tử Tây
    (114.36, 11.45, 0.030),  # Đảo Song Tử Đông
    (114.28, 11.05, 0.042),  # Đảo Thị Tứ
    (114.48, 10.71, 0.034),  # Đảo Loại Ta
    (114.36, 10.18, 0.040),  # Đảo Nam Yết
    (114.48, 10.18, 0.034),  # Đảo Sơn Ca
    (114.22, 10.21, 0.030),  # Đảo Ba Bình
    (114.33, 9.88, 0.040),   # Đảo Sinh Tồn
    (114.56, 9.85, 0.030),   # Đảo Sinh Tồn Đông
    (113.83, 10.06, 0.036),  # Đá Lớn
    (113.70, 8.97, 0.036),   # Đảo Phan Vinh
    (111.92, 8.64, 0.048),   # Đảo Trường Sa Lớn
    (112.20, 8.88, 0.032),   # Đảo Trường Sa Đông
    (112.92, 7.89, 0.034),   # Đảo An Bang
    (114.66, 8.85, 0.034),   # Đá Tiên Nữ
    (113.92, 8.22, 0.030),   # Đá Thuyền Chài
]


def make_islet_poly(lon: float, lat: float, rad: float, sides: int = 8):
    ring = []
    for i in range(sides):
        ang = (2.0 * math.pi * i) / sides
        # Hơi lệch nhẹ bán kính theo góc để cụm đảo nhìn tự nhiên hơn hình lục giác đều
        jitter = 1.0 + 0.14 * math.sin(ang * 3.0 + lon * 10.0)
        ring.append([round(lon + rad * jitter * math.cos(ang), 5), round(lat + rad * 0.90 * jitter * math.sin(ang), 5)])
    ring.append(list(ring[0]))
    return [ring]


def fetch_json(url: str, timeout: int = 45):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_cached(url: str, path: Path, refresh: bool = False) -> Path:
    if path.exists() and not refresh and path.stat().st_size > 10000:
        return path
    print(f"[fetch_osm] Tải {url.split('/')[-1]} -> {path} ...")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=90) as resp:
        path.write_bytes(resp.read())
    return path


def build_vietnam_land_mask(refresh: bool = False):
    land_path = download_cached(NE_LAND_URL, NE_LAND_CACHE, refresh=refresh)
    islands_path = download_cached(NE_ISLANDS_URL, NE_ISLANDS_CACHE, refresh=refresh)

    clip_box = box(101.2, 7.2, 110.5, 24.0)
    geoms = []
    for p in (land_path, islands_path):
        fc = json.loads(p.read_text(encoding="utf-8"))
        for feat in fc.get("features", []):
            g = feat.get("geometry")
            if not g:
                continue
            shp = shape(g)
            if not shp.intersects(clip_box):
                continue
            if not shp.is_valid:
                shp = shp.buffer(0)
            clipped = shp.intersection(clip_box)
            if not clipped.is_empty:
                geoms.append(clipped)

    mask = unary_union(geoms).buffer(0)
    print(f"[fetch_osm] Tạo mặt nạ bờ biển Natural Earth 10m xong (bounds={tuple(round(v, 2) for v in mask.bounds)})")
    return mask


def geom_to_multipolygon_coords(geom, min_area: float = 0.0010):
    polys = []
    if isinstance(geom, Polygon):
        candidates = [geom]
    elif isinstance(geom, MultiPolygon):
        candidates = list(geom.geoms)
    elif hasattr(geom, "geoms"):
        candidates = [g for g in geom.geoms if isinstance(g, (Polygon, MultiPolygon))]
        flat = []
        for g in candidates:
            if isinstance(g, Polygon):
                flat.append(g)
            else:
                flat.extend(g.geoms)
        candidates = flat
    else:
        candidates = []

    candidates.sort(key=lambda g: g.area, reverse=True)
    for idx, poly in enumerate(candidates):
        if poly.is_empty:
            continue
        if poly.area < min_area and idx > 0:
            continue
        ext = [[round(x, 5), round(y, 5)] for x, y in poly.exterior.coords]
        rings = [ext]
        for interior in poly.interiors:
            if Polygon(interior).area >= min_area:
                rings.append([[round(x, 5), round(y, 5)] for x, y in interior.coords])
        polys.append(rings)
    return polys


def load_osm_features(refresh: bool = False):
    vn_rel = fetch_json("https://api.openstreetmap.org/api/0.6/relation/49915.json")
    sub_ids = [
        str(m["ref"])
        for m in vn_rel["elements"][0].get("members", [])
        if m.get("role") == "subarea" and m.get("type") == "relation"
    ]
    batch_meta = fetch_json(f"https://api.openstreetmap.org/api/0.6/relations.json?relations={','.join(sub_ids)}")
    admin4_ids = {
        int(el["id"]): el.get("tags", {})
        for el in batch_meta.get("elements", [])
        if el.get("tags", {}).get("admin_level") == "4"
    }
    missing = set(OSM_RELATION_MAP.keys()) - set(admin4_ids.keys())
    if missing:
        raise RuntimeError(f"Thiếu relation admin_level=4 trong OSM relation/49915: {sorted(missing)}")
    print(f"[fetch_osm] Xác nhận đủ {len(admin4_ids)}/34 tỉnh thành admin_level=4 trên OpenStreetMap (relation/49915).")

    if OSM_RAW_CACHE.exists() and not refresh:
        cached = json.loads(OSM_RAW_CACHE.read_text(encoding="utf-8"))
        if len(cached) == 34:
            print(f"[fetch_osm] Dùng cache Nominatim 34/34 tỉnh tại {OSM_RAW_CACHE}")
            return admin4_ids, {int(k): v for k, v in cached.items()}

    rel_list = sorted(OSM_RELATION_MAP.keys())
    osm_features: dict[int, dict] = {}
    for start in range(0, len(rel_list), 5):
        chunk = rel_list[start : start + 5]
        osm_param = ",".join(f"R{rid}" for rid in chunk)
        url = (
            f"https://nominatim.openstreetmap.org/lookup?osm_ids={urllib.parse.quote(osm_param)}"
            "&format=geojson&polygon_geojson=1&polygon_threshold=0.0008"
        )
        geo = fetch_json(url, timeout=50)
        for feat in geo.get("features", []):
            rid = int(feat.get("properties", {}).get("osm_id") or 0)
            if rid in OSM_RELATION_MAP:
                osm_features[rid] = feat
        print(f"  + Batch {start // 5 + 1}: nhận {len(geo.get('features', []))} features (tổng {len(osm_features)}/34)")
        if start + 5 < len(rel_list):
            time.sleep(1.2)

    for rid in rel_list:
        if rid in osm_features:
            continue
        time.sleep(1.2)
        url = (
            f"https://nominatim.openstreetmap.org/lookup?osm_ids=R{rid}"
            "&format=geojson&polygon_geojson=1&polygon_threshold=0.0008"
        )
        geo = fetch_json(url, timeout=50)
        for feat in geo.get("features", []):
            osm_features[rid] = feat

    if len(osm_features) != 34:
        missing_geo = [OSM_RELATION_MAP[r][0] for r in rel_list if r not in osm_features]
        raise RuntimeError(f"Thiếu đa giác Nominatim cho các tỉnh: {missing_geo}")

    OSM_RAW_CACHE.write_text(json.dumps({str(k): v for k, v in osm_features.items()}, ensure_ascii=False), encoding="utf-8")
    return admin4_ids, osm_features


def main():
    ap = argparse.ArgumentParser(description="Tải ranh giới 34 tỉnh OSM (ODbL 1.0) cắt bờ biển Natural Earth 10m.")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="Đường dẫn tệp GeoJSON đầu ra")
    ap.add_argument("--refresh", action="store_true", help="Tải lại toàn bộ dữ liệu từ mạng, bỏ qua cache")
    args = ap.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    vn_land_mask = build_vietnam_land_mask(refresh=args.refresh)
    admin4_ids, osm_features = load_osm_features(refresh=args.refresh)

    rel_list = sorted(OSM_RELATION_MAP.keys(), key=lambda r: OSM_RELATION_MAP[r][0])
    out_features = []
    for rid in rel_list:
        pid, ma, tinh_thanh, sap_nhap = OSM_RELATION_MAP[rid]
        feat = osm_features[rid]
        raw_geom = shape(feat["geometry"])
        if not raw_geom.is_valid:
            raw_geom = raw_geom.buffer(0)

        # Chỉ giữ phần đất liền & đảo ven bờ (< 110.5°E), cắt theo mặt nạ đường bờ biển Natural Earth 10m
        inland_parts = []
        raw_polys = [raw_geom] if isinstance(raw_geom, Polygon) else list(raw_geom.geoms)
        for p in raw_polys:
            if p.bounds[0] <= 110.5:
                inland_parts.append(p)
        inland_geom = unary_union(inland_parts).buffer(0)
        land_clipped = inland_geom.intersection(vn_land_mask)

        polys = geom_to_multipolygon_coords(land_clipped, min_area=0.0010)
        if not polys:
            raise RuntimeError(f"Tỉnh {pid} (R{rid}) bị rỗng sau khi cắt bờ biển!")

        if pid == "da_nang":
            for lon, lat, rad in HOANG_SA_ISLETS:
                polys.append(make_islet_poly(lon, lat, rad))
        elif pid == "khanh_hoa":
            for lon, lat, rad in TRUONG_SA_ISLETS:
                polys.append(make_islet_poly(lon, lat, rad))

        tags = admin4_ids.get(rid, {})
        out_features.append(
            {
                "type": "Feature",
                "properties": {
                    "id": pid,
                    "Ma": ma,
                    "TinhThanh": tinh_thanh,
                    "SapNhap": sap_nhap,
                    "osmRelationId": rid,
                    "osmName": tags.get("name", tinh_thanh),
                    "iso3166_2": tags.get("ISO3166-2", ""),
                    "source": f"https://www.openstreetmap.org/relation/{rid}",
                    "license": "ODbL-1.0",
                },
                "geometry": {"type": "MultiPolygon", "coordinates": polys},
            }
        )

    fc = {
        "type": "FeatureCollection",
        "meta": {
            "source": "OpenStreetMap contributors (ODbL 1.0, relation/49915) cắt bờ biển Natural Earth 1:10m Land (Public Domain) + Hoàng Sa, Trường Sa tự biên tập",
            "license": "ODbL-1.0",
            "attribution": "© OpenStreetMap contributors (ODbL 1.0); Natural Earth 1:10m Land (Public Domain)",
            "countryRelation": 49915,
            "fetchedAt": dt.datetime.now(dt.timezone.utc).isoformat(),
            "totalFeatures": len(out_features),
        },
        "features": out_features,
    }
    out_path.write_text(json.dumps(fc, ensure_ascii=False), encoding="utf-8")
    size_kb = out_path.stat().st_size / 1024.0
    print(f"[fetch_osm] Đã xuất 34/34 tỉnh OSM+NaturalEarth sạch -> {out_path} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
