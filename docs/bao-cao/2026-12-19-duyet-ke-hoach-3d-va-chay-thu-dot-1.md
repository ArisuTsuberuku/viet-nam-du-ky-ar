# Báo Cáo 19/12/2026 — Lưu Duyệt Kế Hoạch 122 Model 3D, Hạ Tầng Đợt 0 & Chạy Thử Đợt 1 (8 Công Trình Giống Thật)

> **Ngày cập nhật:** 19/12/2026 · **Máy thực thi:** `MSI` · **Thư mục chính thức:** `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR`
> **Kiểm duyệt cuối:** Thầy Vũ Hoàng Linh

---

## 1. Tóm Tắt Quyết Định & Sản Phẩm Hoàn Thành

### 1.1. Lưu duyệt Kế hoạch Tổng thể 122 Mô Hình 3D (Đợt 0 → Đợt 7)
- **Tài liệu chính thức:** [`docs/08-ke-hoach-san-xuat-model-3d.md`](../08-ke-hoach-san-xuat-model-3d.md) (đã ánh xạ vào Obsidian Vault qua `tools/vault_map.json`).
- **Bộ theo dõi tiến độ (`data/model_production_tracker.json`, khởi tạo bằng `tools/init_model_tracker.mjs`):**
  - Tổng kiểm kê **`122` mô hình** chia **7 đợt sản xuất** (`batch_1: 32`, `batch_2: 18`, `batch_3a: 12`, `batch_3b: 12`, `batch_4: 18`, `batch_5: 15`, `batch_6: 15`).
  - Trạng thái hiện tại: **`pilot_done: 8`** · **`planned: 114`** (`0` chuỗi cấm).
- **Quy chuẩn 2 tầng LOD & hệ tọa độ:** Đáy mô hình tại `Z = 0.0`, trục chính diện Blender `-Y` (xuất `Y-up` thành `+Z`), lọt khít hốc Lồng Kính (`<= 12.000 tris`, `<= 450 KB`, texture `.glb` gắn `WebP <= 512×512` không phụ thuộc `MeshoptDecoder`/`DRACOLoader` bổ sung).

### 1.2. Hạ tầng Sản Xuất & Tích Hợp Đợt 0
| Thành phần | Chức năng chính | Tệp triển khai |
|---|---|---|
| **Thu thập ảnh thật Wikimedia** | Tải 2–3 ảnh màu mở bản quyền (`CC0`/`PD`/`CC BY`/`CC BY-SA`) theo danh thắng + sinh `source.json` trong `art/references/landmarks/<id>/` (`23` ảnh cho 8 công trình mẫu) | `tools/fetch_landmark_refs.py` |
| **Thử nghiệm AI Image-to-3D** | `rembg` (`bria-rmbg-2.0`) tách nền sạch `da_nang_l2/input_clean.png` `(499×768)`; HF Space `tencent/Hunyuan3D-2` & `2.1` nhận `POST /upload 200` nhưng trả `Lỗi từ Space: null` ở `/call/shape_generation` ẩn danh → chuyển `da_nang_l2` sang điêu khắc trọn vẹn bằng Blender (`tu-ve`), ghi rõ trong `docs/khoi-nghiep/khai-bao-ai.md` | `tools/test_hf_hunyuan3d.py`, `docs/khoi-nghiep/khai-bao-ai.md` |
| **Bộ Kitbash Kiến Trúc Việt Nam** | Mái đao cong nhiều lớp + đầu rồng, vòm nhọn/tròn khoét rỗng thực, bậc thang, lan can, hồ sen, cây xanh hữu cơ, lá cờ 2:3 gợn sóng, UV box/disc + `10` texture `512×512` tại `art/tmp_tex/` | `scripts/blender/kitbash_vn_arch.py` |
| **Dựng & chuẩn hóa Blender 5.1.2** | Dựng 8 công trình Đợt 1 (`build_batch1_pilot.py`) và chuẩn hóa đáy `Z = 0.0`, vật liệu `MAT_*`, nén texture WebP (`normalize_landmark.py`) | `scripts/blender/build_batch1_pilot.py`, `scripts/blender/normalize_landmark.py` |
| **Render kiểm duyệt 4 góc** | Render EEVEE 4 góc nhìn `960×960` từng công trình + ghép bảng đối chiếu `art/previews/landmarks/batch1_pilot_contact_sheet.png` | `scripts/blender/render_landmark_preview.py` |
| **Manifest, Kiểm toán GLB & Bản quyền** | Sinh `data/landmark_models_manifest.json` (`7` landmarks + `1` specials); mở rộng `audit_glb.mjs` kiểm tra world-bounds thật theo glTF node hierarchy; đăng ký `8` mục `commercialOk: true` | `tools/build_landmark_manifest.mjs`, `scripts/audit_glb.mjs`, `data/asset_licenses.json` |
| **Tải lười (Lazy-Load) Web & Build** | `scene3d.js` tải động `.glb` từ manifest, đồng bộ cả hốc ô bàn cờ và `d.miniHouse` trên 34 tỉnh nổi, giữ fallback an toàn; bổ sung whitelist server + copy `models/landmarks` & `models/specials` vào `dist-pages`; hỗ trợ `?qa=pilot1` (`&s=1|2`) | `public/app/scene3d.js`, `public/app/main.js`, `src/server/index.mjs`, `tools/build_gh_pages.mjs` |

---

## 2. Kết Quả 8 Công Trình Mẫu Chạy Thử Đợt 1 (`pilot_done: 8`)

Tất cả 8 `.glb` đã qua 3 vòng render-đối-chiếu ảnh Wikimedia và đạt chuẩn `audit_glb.mjs` (`<= 12.000 tris`, `<= 450 KB`):

| Mã model | Địa danh / Công trình | Tệp `.glb` | Tam giác (`tris`) | Dung lượng (`KB`) | Kích thước thực `W×D×H (y0)` | Vật liệu | Ảnh ref | Preview 4 góc |
|---|---|---|---:|---:|---|---:|---:|---|
| `cuc_bac` | Cột cờ Lũng Cú (Điểm Cực Bắc) | `public/models/specials/cuc_bac.glb` | `3.720` | `144,6` | `1.462×1.462×1.52 (y0=0)` | `12` | `3` | `art/previews/landmarks/cuc_bac.png` |
| `ha_noi_l1` | Chùa Một Cột (Liên Hoa Đài) | `public/models/landmarks/ha_noi_l1.glb` | `6.112` | `194,1` | `1.446×1.28×1.324 (y0=0)` | `14` | `2` | `art/previews/landmarks/ha_noi_l1.png` |
| `ha_noi_l2` | Khuê Văn Các (Văn Miếu – Quốc Tử Giám) | `public/models/landmarks/ha_noi_l2.glb` | `8.776` | `265,6` | `1.495×1.286×1.544 (y0=0)` | `12` | `3` | `art/previews/landmarks/ha_noi_l2.png` |
| `ha_noi_l3` | Tháp Rùa & Cầu Thê Húc (Hồ Hoàn Kiếm) | `public/models/landmarks/ha_noi_l3.glb` | `6.232` | `232,5` | `1.589×1.24×1.204 (y0=0)` | `14` | `3` | `art/previews/landmarks/ha_noi_l3.png` |
| `da_nang_l2` | Chùa Linh Ứng & Phật Bà Sơn Trà | `public/models/landmarks/da_nang_l2.glb` | `6.448` | `171,9` | `1.56×1.351×1.438 (y0=0)` | `15` | `3` | `art/previews/landmarks/da_nang_l2.png` |
| `da_nang_l3` | Phố cổ Hội An (Chùa Cầu) | `public/models/landmarks/da_nang_l3.glb` | `8.976` | `274,7` | `1.58×1.24×0.894 (y0=0)` | `12` | `3` | `art/previews/landmarks/da_nang_l3.png` |
| `tp_hcm_l1` | Chợ Bến Thành | `public/models/landmarks/tp_hcm_l1.glb` | `5.796` | `213,5` | `1.612×1.24×1.06 (y0=0)` | `10` | `3` | `art/previews/landmarks/tp_hcm_l1.png` |
| `tp_hcm_l3` | Tòa Tháp Landmark 81 | `public/models/landmarks/tp_hcm_l3.glb` | `1.500` | `114,8` | `1.5×1.24×1.48 (y0=-0.001)` | `10` | `3` | `art/previews/landmarks/tp_hcm_l3.png` |

---

## 3. Kiểm Chứng Trình Duyệt & Các Cổng Tự Động

1. **Kiểm thử trình duyệt thực tế (`http://localhost:3001` với `?mode=local&qa=pilot1`, `&s=1`, `&s=2`):**
   - Lobby tự ẩn (`0` thao tác bấm), hiển thị đầy đủ các tỉnh nâng + hốc lồng kính kèm `cuc_bac.glb`.
   - **`0` console errors**, **`0` lỗi HTTP `>= 400`** (`50/50` request HTTP `200`).
   - Toàn bộ **`8/8` `.glb`** (`cuc_bac.glb`, `ha_noi_l1..l3.glb`, `da_nang_l2..l3.glb`, `tp_hcm_l1.glb`, `tp_hcm_l3.glb`) + `landmark_models_manifest.json` tải về **HTTP `200`**.
2. **Cổng kiểm toán & đóng gói định lượng:**
   - `node tools/build_landmark_manifest.mjs`: **`7` landmarks + `1` specials** → `data/landmark_models_manifest.json`.
   - `node scripts/audit_glb.mjs`: **`20 / 20 GLB PASS`** (`12` lõi + `1` `specials/cuc_bac.glb` + `7` `landmarks/*.glb`, `<= 8.976 / 12.000 tris`, `<= 274,7 / 450 KB`).
   - `node scripts/audit_licenses.mjs --allow-pending`: **`130 / 130` tài nguyên có hồ sơ** (`37` `commercialOk=true`, `93` pending cũ).
   - `npm test`: **`101 / 101 PASS`** (`5` suites, `0` fail/skip).
   - `node tools/build_gh_pages.mjs`: **`157` tệp / `10.45 MB`** đóng gói sạch tại `dist-pages`.

---

## 4. Hạng Mục Chờ Xác Nhận & Bước Tiếp Theo

- **Xác nhận nguồn ảnh/AI:** Hiện tại toàn bộ 8 model Đợt 1 đều là mô hình tự dựng chuẩn bằng Blender 5.1.2 (`tu-ve`, `commercialOk: true`). Để tăng tốc 42 model tượng đài/hang động/thuyền ghe ở các đợt tiếp theo khi HF ZeroGPU giới hạn lượt ẩn danh, Thầy có thể cung cấp `HF_TOKEN` miễn phí hoặc sử dụng thêm 8–10 lượt/tháng của Meshy Free (`CC BY 4.0`).
- **Bước tiếp theo (Hoàn tất phần còn lại của Đợt 1 — 24 model):** Hoàn thiện `da_nang_l1`, `tp_hcm_l2`, 3 cấp `quang_tri` (`l1..l3`), 3 Điểm Cực còn lại (`cuc_nam`, `cuc_tay`, `cuc_dong`), 4 Ô Góc, 4 Sân Bay, 4 Quân cờ & 4 Phương tiện để chốt mốc **`32 / 122`**.
