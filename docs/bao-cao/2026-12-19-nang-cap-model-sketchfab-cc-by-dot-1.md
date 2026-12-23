# Báo Cáo 19/12/2026 (Lần 2) — Nâng Cấp 5 Công Trình Kiến Trúc Chuẩn Thật Qua Sketchfab API (`CC BY 4.0`) & Pipeline Blender 5.1

> **Ngày cập nhật:** 19/12/2026 · **Máy thực thi:** `MSI` · **Thư mục chính thức:** `D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR`
> **Kiểm duyệt cuối:** Thầy Vũ Hoàng Linh

---

## 1. Bối Cảnh & Tối Ưu Pipeline Sketchfab → WebGL

Sau nhận xét của Thầy về bộ 8 mô hình tự dựng bước đầu còn hơi thô và danh sách tham khảo kiến trúc Hà Nội, nhóm đã tích hợp **Sketchfab API v3 (`tools/fetch_sketchfab_landmark.py`)** qua token cục bộ lưu riêng trong `.env` (nằm trong `.gitignore`, không đồng bộ sang git hay Obsidian).

### 1.1. Nguyên tắc kiểm duyệt nguồn & xử lý kỹ thuật trong Blender 5.1.2
- **Cổng pháp lý `CC BY / CC BY-SA / CC0` (`commercialOk: true`):** Chỉ tải các mô hình miễn phí (`price = null`) có giấy phép `CC BY`, `CC BY-SA` hoặc `CC0`; từ chối `by-nc`, `Free Standard`, `Editorial`, đồng thời lọc tự động tài khoản rác SEO tiếng Việt và kiểm duyệt ảnh thumbnail + render 4 góc trước khi thay thế.
- **Nâng cấp `scripts/blender/normalize_landmark.py`:**
  1. Dọn camera/đèn thừa, tách `make_single_user` + `parent_clear`, lọc lưới nền/skybox thừa (`--drop-names`, `--max-footprint`).
  2. Chuyển ảnh 8-bit 1-kênh sang 32-bit RGBA để xuất `WebP` không lỗi OpenImageIO.
  3. Xóa các kênh UV thừa (`TEXCOORD_1..6`), bỏ `color_attributes` không dùng, hàn đỉnh trùng (`remove_doubles`) và giữ nguyên normal gốc (`--auto-smooth-deg 0`), cắt gần nửa dung lượng buffer hình học và triệt tiêu lỗi gai mái ngói khi decimate.
  4. Tự động ghép 5 kiểu đế cảnh quan Việt Nam (`stone`, `plaza`, `plaza_compact`, `pond`, `hoan_kiem`) khớp Lồng Kính (`<= 12.000 tris`, `<= 450 KB`).

### 1.2. Các ứng viên đã loại bỏ sau kiểm tra trực quan
- **Hà Nội:** Loại mẫu Minecraft voxel (`8475a13c`, `bd978368`) và ảnh 360 cầu (`b569fede`).
- **TP.HCM L1 (`Chợ Bến Thành`):** Mẫu Sketchfab `1bd22845` là khuôn cắt kim loại không texture → giữ nguyên bản Blender chi tiết hiện tại.
- **Đà Nẵng L2 (`Phật Bà Sơn Trà`):** Hai mẫu Sketchfab `ea26840f` và `260973f7` là tượng Quan Âm ngồi Trung Hoa → giữ nguyên tượng đứng Chùa Linh Ứng dựng bằng Blender.

---

## 2. Bảng Đối Chiếu Trước / Sau Nâng Cấp (9 Công Trình Đợt 1 — `pilot_done: 9`)

| Mã model | Địa danh | Nguồn bản mới & Tác giả | Trước (Blender thô) | Sau (`audit_glb.mjs`) | Kích thước thực `W×D×H` | Ghi chú xử lý |
|---|---|---|---|---|---|---|
| `ha_noi_l1` | **Chùa Một Cột** | Sketchfab **`CC BY 4.0`** — *pmquang87* | `6.112 tris · 194,1 KB` | **`5.592 tris · 375,4 KB`** | `1.28×1.28×0.597` | Cắt sân gạch thừa `Object_48` (`27×27m`) |
| `ha_noi_l2` | **Khuê Văn Các** | Sketchfab **`CC BY 4.0`** — *Jinxzz0192* | `8.776 tris · 265,6 KB` | **`6.861 tris · 424,0 KB`** | `1.28×1.08×1.099` | Hàn đỉnh bỏ gai mái, gắn đế đá (`stone`) |
| `ha_noi_l3` | **Tháp Rùa & Cầu Thê Húc** | Sketchfab **`CC BY 4.0`** — *minhduc26119931* + Cầu Blender | `6.232 tris · 232,5 KB` | **`7.988 tris · 389,3 KB`** | `1.56×1.22×0.738` | Gắn Hồ Gươm, Gò Rùa `r=0.45` & Cầu Thê Húc đỏ |
| `tp_hcm_l2` | **Dinh Độc Lập** *(Mới)* | Sketchfab **`CC BY 4.0`** — *Hoàng Huy* | *(Chưa có — Mới)* | **`5.636 tris · 441,7 KB`** | `1.56×1.24×0.457` | Gỡ tường trời `Object_33` & vòng nhựa `Object_9/10/11/14/30/32`, gắn `plaza` |
| `tp_hcm_l3` | **Tòa Tháp Landmark 81** | Sketchfab **`CC BY 4.0`** — *Dave Love SketchFab* | `1.500 tris · 114,8 KB` | **`7.891 tris · 423,8 KB`** | `0.76×0.66×1.48` | Gắn bục công viên gọn `plaza_compact` |
| `cuc_bac`, `da_nang_l2..l3`, `tp_hcm_l1` | 4 công trình giữ nguyên Blender | Tự dựng Blender 5.1.2 (`Internal-Project`) | — | `3.720–8.976 tris` · `144,6–274,7 KB` | Lọt hốc Lồng Kính | Kiểm định cùng bảng đối chiếu 9 mẫu |

---

## 3. Cập Nhật Sổ Sách, Giấy Phép & Kết Quả Kiểm Chứng

1. **Bản quyền & Tracker:**
   - Cập nhật `data/asset_licenses.json` (`38` mục `commercialOk: true` / `131` hồ sơ, gồm trọn `5` mục `CC BY 4.0` mới với attribution đầy đủ) và `THIRD_PARTY_LICENSES.md`.
   - Cập nhật `data/landmark_models_manifest.json` (`8` landmarks + `1` specials) và `data/model_production_tracker.json` (`pilot_done: 9`, `planned: 113`, `0` chuỗi cấm).
   - Mở rộng `render_landmark_preview.py` & `fetch_landmark_refs.py` thêm `tp_hcm_l2` (`3` ảnh Wikimedia), xuất bảng đối chiếu mới [`art/previews/landmarks/batch1_pilot_contact_sheet.png`](../../art/previews/landmarks/batch1_pilot_contact_sheet.png) và hỗ trợ `?qa=pilot1&s=2` hiển thị `tp_hcm_l2.glb` trong `public/app/main.js`.
2. **Đính chính nhãn báo cáo trước & Cập nhật Kế hoạch:**
   - Đã sửa lại 4 nhãn tên bị gõ nhầm trong `docs/bao-cao/2026-12-19-duyet-ke-hoach-3d-va-chay-thu-dot-1.md` khớp `data/landmarks_lore.json`.
   - Đã bổ sung **Luồng ưu tiên 0 (Sketchfab `CC BY` / 3D Warehouse)** vào `docs/08-ke-hoach-san-xuat-model-3d.md`.
3. **Số liệu kiểm chứng sau khi sửa xong:**
   - `node scripts/audit_glb.mjs`: **`21 / 21 GLB PASS`** (`12` lõi + `1` specials + `8` landmarks).
   - `node scripts/audit_licenses.mjs --allow-pending`: **`131 / 131` có hồ sơ** (`38` thương mại, `93` pending `card/photo` cũ).
   - `npm test`: **`101 / 101 PASS`** (`5` suites, `816,06 ms`, `0` fail/skip).
   - `node tools/build_gh_pages.mjs`: **`158` tệp / `11.67 MB`** tại `dist-pages`.
   - **Browser QA (`http://localhost:3001` qua `?mode=local&qa=pilot1&s=1`, `&s=2`, default):** Lobby tự ẩn không cần bấm, **`0` console errors**, **`0` lỗi HTTP `>= 400`** (`50/50` request HTTP `200`; HUD ghi nhận thoáng qua `net::ERR_ABORTED` khi chuyển URL nhanh nhưng toàn bộ đều hoàn tất HTTP `200` và hiển thị sạch), **`9/9` `.glb`** (`cuc_bac`, `ha_noi_l1..l3`, `da_nang_l2..l3`, `tp_hcm_l1..l3`) + `landmark_models_manifest.json` tải về **HTTP `200`**.
   - **Đồng bộ Obsidian Vault & kiểm định cuối:** Xác nhận `sync_vault.py --check` trả về `0`, `0` rò rỉ token ngoài `.env`.
