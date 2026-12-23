# Báo Cáo Tiến Độ Nâng Cấp High-Detail — Đợt 2 → Đợt 6 (21/12/2026)

> **Tình trạng hiện tại:** ✅ **HOÀN TẤT 100% Đợt 2 → Đợt 6 (`110 / 110` High-Detail · `122 / 122 GLB PASS`)**!
> **Máy thực thi:** `MSI` (Blender 5.1.2 · `D:\Blender Foundation\Blender 5.1\blender.exe`)
> **Bảng đối chiếu trực quan:** [`batch2_contact_sheet.png`](../../art/previews/landmarks/batch2_contact_sheet.png) · [`batch3a_contact_sheet.png`](../../art/previews/landmarks/batch3a_contact_sheet.png) · [`batch3b_contact_sheet.png`](../../art/previews/landmarks/batch3b_contact_sheet.png) · [`batch4_contact_sheet.png`](../../art/previews/landmarks/batch4_contact_sheet.png) · [`batch5_contact_sheet.png`](../../art/previews/landmarks/batch5_contact_sheet.png) · [`batch6_contact_sheet.png`](../../art/previews/landmarks/batch6_contact_sheet.png)

---

## 1. Bảng Theo Dõi Lộ Trình Nâng Cấp High-Detail (Đợt 2 → Đợt 6)

| Đợt | Khu vực | Số mô hình | Trạng thái | Ghi chú & Kiểm định |
|---|---|---:|---|---|
| **Đợt 2** | Đồng Bằng Sông Hồng & Trung Du (`phu_tho`, `bac_ninh`, `hung_yen`, `hai_phong`, `quang_ninh`, `ninh_binh`) | `18` | ✅ **Hoàn tất** | `4.592–11.006 tris` · `156,4–447,7 KB` · `18/18` đã soi 4 góc & `batch2_contact_sheet.png` |
| **Đợt 3a** | Tây Bắc (`son_la`, `dien_bien`, `lai_chau`, `lao_cai`) | `12` | ✅ **Hoàn tất** | `3.848–10.064 tris` · `140,4–368,4 KB` · `12/12` đã soi 4 góc & `batch3a_contact_sheet.png` |
| **Đợt 3b** | Đông Bắc (`tuyen_quang`, `cao_bang`, `thai_nguyen`, `lang_son`) | `12` | ✅ **Hoàn tất** | `3.152–9.558 tris` · `150,0–362,0 KB` · `12/12` đã soi 4 góc & `batch3b_contact_sheet.png` |
| **Đợt 4** | Miền Trung (`thanh_hoa`, `nghe_an`, `ha_tinh`, `hue`, `quang_ngai`, `khanh_hoa`) | `18` | ✅ **Hoàn tất** | `1.712–8.350 tris` · `106,6–343,0 KB` · `18/18` đã soi 4 góc & `batch4_contact_sheet.png` |
| **Đợt 5** | Đông Nam Bộ & Tây Nguyên (`tay_ninh`, `dong_nai`, `lam_dong`, `dak_lak`, `gia_lai`) | `15` | ✅ **Hoàn tất** | `1.317–6.444 tris` · `84,5–267,2 KB` · `15/15` đã soi 4 góc & `batch5_contact_sheet.png` |
| **Đợt 6** | Đồng Bằng Sông Cửu Long (`ca_mau`, `an_giang`, `can_tho`, `vinh_long`, `dong_thap`) | `15` | ✅ **Hoàn tất** | `1.474–7.940 tris` · `85,2–299,1 KB` · `15/15` đã soi 4 góc & `batch6_contact_sheet.png` |

---

## 2. Hạ Tầng & Tài Nguyên Dùng Chung Mới Ở Đợt 2

- **Thư viện mở rộng [`scripts/blender/kitbash_vn_hd_extra.py`](../../scripts/blender/kitbash_vn_hd_extra.py)** (giữ nguyên `kitbash_vn_highdetail.py` để bảo toàn Đợt 1B & 4 Điểm Cực):
  - **15 texture PBR lượng tử hóa `256px` / biển hiệu sắc nét** (`0,4–11,6 KB/ảnh`): gạch đất nung Lý–Trần, vôi xám cổ, tường vàng kem Pháp, ngói đá phiến Mansard, kính đen curtain-wall, ngói mũi hài cổ, bọt nước xả tràn và 8 biển hiệu (`BẢO TÀNG QUẢNG NINH`, `ĐỀN HÙNG`, `ĐỀN ĐÔ · LÝ BÁT ĐẾ`, `VĂN MIẾU XÍCH ĐẰNG`, `ĐỀN KIẾP BẠC`, `BẠCH ĐẰNG GIANG`, `HÒA PHONG THÁP`, `CHỦ TỊCH HỒ CHÍ MINH`).
  - **Các hàm dựng hình điêu khắc `bmesh` kín đáy:** `create_sculpted_hillside`, `create_sculpted_karst_islet`, `create_vn_stupa_tier_roof` (4 cạnh / 6 cạnh cong vểnh), `create_sculpted_hero_statue`, `create_bronze_incense_burner`, `create_pine_tree_hd`, `create_curved_embankment_dam`, `create_halong_junk_ship` (2 cánh buồm cánh dơi nan tre có độ dày thật), `create_two_sided_vn_gate_hd`, `create_stone_sheep_statue`.
- **Prop Sketchfab `CC BY 4.0` bổ sung mới:** `prop_rowboat` — *"Rowboat"* by `librarian312` (`a336c8f713204c6581c2c0b624644b08`, `2.651 faces`, không có backdrop, bỏ `Oarlock` giữ sạch thân thuyền & mái chèo). Tái sử dụng `prop_rocks_pack` (*Rocks* by Studio Lab) và `prop_tropical_plants` (*Tropical Plants Pack M02P* by MozzarellaARC).
- **Ảnh thật tham chiếu Wikimedia Commons:** Đã chép `17` ảnh sạch vào `art/references/landmarks/<id>/ref_01..02.jpg`.

---

## 3. Chi Tiết `18 / 18` Công Trình Đợt 2 (Trước → Sau Nâng Cấp High-Detail)

| # | Mã ID | Công trình | Tris cũ → mới | KB cũ → mới | Kích thước (`y0=0`) | Nguồn bổ sung (`CC BY 4.0`) & Điểm nhấn |
|---:|---|---|---:|---:|---|---|
| 1 | `phu_tho_l1` | Tháp Bình Sơn | `1.072 → 5.480` | `77,0 → 335,3` | `1.48×1.24×1.374` | 11 tầng gạch Lý–Trần, mái hiên cong vểnh 4 góc, sân gạch, tường bao, đỉnh đồng |
| 2 | `phu_tho_l2` | Đập Thủy Điện Hòa Bình & Tượng Đài Bác Hồ | `1.138 → 7.098` | `73,4 → 287,8` | `1.56×1.265×1.292` | `prop_rocks_pack`; đập cong 7 cửa xả tràn trắng xóa, đồi điêu khắc, đôi trụ biểu, tượng Bác Hồ đồng ấm |
| 3 | `phu_tho_l3` | Đền Hùng (Cổng Đền & Đền Thượng) | `5.520 → 10.414` | `220,3 → 408,0` | `1.56×1.24×1.004` | Núi Nghĩa Lĩnh điêu khắc + 8 cây thông, bậc đá con tiện, biển `ĐỀN HÙNG`, mái rãnh 3D |
| 4 | `bac_ninh_l1` | Chùa Vĩnh Nghiêm | `5.560 → 8.344` | `206,1 → 393,8` | `1.52×1.24×0.749` | Tam Quan 2 tầng 8 mái, hồ sen hồng, 2 tháp tổ đá, tòa Tam Bảo 7 gian |
| 5 | `bac_ninh_l2` | Tháp Hòa Phong (Chùa Dâu) | `1.104 → 7.272` | `62,0 → 331,8` | `1.493×1.24×1.295` | 4 vòm cuốn sâu lộ chuông đồng, biển `HÒA PHONG THÁP`, cặp cừu đá, 2 dãy hành lang chùa cổ |
| 6 | `bac_ninh_l3` | Đền Đô & Thủy Đình Quan Họ | `5.112 → 9.498` | `191,3 → 384,1` | `1.574×1.24×0.784` | Hồ Bán Nguyệt gợn sóng, Thủy Đình 12 cột son 8 mái, cầu đá, 3 đỉnh đồng, biển `ĐỀN ĐÔ · LÝ BÁT ĐẾ` |
| 7 | `hung_yen_l1` | Văn Miếu Xích Đằng | `3.944 → 11.006` | `163,7 → 447,7` | `1.509×1.24×0.774` | Tam Quan vôi xám cổ 3 vòm, biển `VĂN MIẾU XÍCH ĐẰNG`, 2 nhà bia tiến sĩ đội rùa đá, Đại Bái |
| 8 | `hung_yen_l2` | Đền Đa Hòa (Chử Đồng Tử) | `3.732 → 8.366` | `162,8 → 318,6` | `1.56×1.24×0.639` | Tứ trụ biểu viền xanh lam + nhà cổng phụ, chính điện & tả hữu vu, sông Hồng |
| 9 | `hung_yen_l3` | Gác Chuông Chùa Keo | `4.836 → 9.956` | `193,8 → 432,2` | `1.48×1.24×1.234` | 3 tầng gỗ lim, hệ đấu củng, khánh đá, đại hồng chung đồng, 12 mái ngói cổ sẫm |
| 10 | `hai_phong_l1` | Nhà Hát Lớn Hải Phòng | `1.692 → 8.484` | `102,2 → 284,4` | `1.56×1.24×0.815` | 5 vòm tầng trệt, 6 cột Corinth trắng, ban công, pediment, 3 cờ đỏ, mái Mansard đá phiến, 4 cây phượng đỏ |
| 11 | `hai_phong_l2` | Đền Kiếp Bạc | `3.532 → 7.798` | `147,8 → 317,2` | `1.56×1.24×0.654` | Núi Trán Rồng điêu khắc, sông Lục Đầu, biển `ĐỀN KIẾP BẠC`, Giếng Ngọc bát giác |
| 12 | `hai_phong_l3` | Bãi Cọc & Tượng Đài Bạch Đằng Giang | `1.004 → 5.934` | `80,9 → 222,5` | `1.67×1.24×0.971` | `prop_rocks_pack`; 3 tượng đồng điêu khắc 3 tư thế, biển `BẠCH ĐẰNG GIANG`, 16 cọc lim bịt sắt |
| 13 | `quang_ninh_l1` | Bảo Tàng Quảng Ninh (Khối Than Đá) | `808 → 4.952` | `73,2 → 227,9` | `1.56×1.24×0.618` | `prop_rocks_pack` (than đá anthracite) + `prop_tropical_plants` (cọ biển); đố nhôm 3D 4 mặt, cầu kính, chữ nổi `BẢO TÀNG QUẢNG NINH` |
| 14 | `quang_ninh_l2` | Chùa Đồng Yên Tử | `2.190 → 7.836` | `92,5 → 293,6` | `1.658×1.24×1.195` | `prop_rocks_pack`; đỉnh đá 1.068m, mây trắng, cọc thép dây xích bậc thang, chùa đồng 2 tầng sáng đèn |
| 15 | `quang_ninh_l3` | Hòn Trống Mái & Du Thuyền Hạ Long | `466 → 4.918` | `60,3 → 156,4` | `1.584×1.24×0.925` | Đôi đảo karst eo sóng xói chụm mỏ + 2 du thuyền buồm cánh dơi nâu đỏ có nan tre |
| 16 | `ninh_binh_l1` | Tháp Phổ Minh | `908 → 4.592` | `73,5 → 323,8` | `1.48×1.24×1.326` | `prop_tropical_plants`; bệ đá sen, tầng 1 đá xám, 13 tầng gạch mái cong, hàng cau/cọ dọc lối gạch |
| 17 | `ninh_binh_l2` | Bảo Tháp 13 Tầng Chùa Bái Đính | `1.748 → 6.370` | `79,1 → 404,2` | `1.5×1.24×1.372` | Nền đá trắng 2 tầng lan can con tiện 4 mặt, tháp lục giác 13 tầng gạch đỏ mái đồng viền vàng |
| 18 | `ninh_binh_l3` | Hành Cung Vũ Lâm & Núi Đá Tràng An | `1.946 → 9.996` | `126,5 → 379,0` | `1.614×1.24×0.959` | `prop_rowboat` (2 thuyền nan gỗ) + `prop_tropical_plants` (dương xỉ); hang luồn karst có nhũ đá + Thủy đình |

---

## 4. Các Lỗi Kỹ Thuật & Trực Quan Đã Phát Hiện & Sửa Triệt Để

1. **Lỗi `bpy.ops.object.join()` / `transform_apply()` dồn tọa độ về `z=0`:** Khi gộp mesh phẳng trong lần xuất đầu, `phu_tho_l1`, `bac_ninh_l2`, `hai_phong_l1`, `ninh_binh_l1`, `ninh_binh_l2` bị dồn thân tháp/tường/mái về gốc. Đã thay `_compact_flat_meshes_in_group()` bằng bộ gộp **pure `bmesh` theo `grp_inv @ o.matrix_world`**, giữ nguyên 100% vị trí, UV, material và không đụng tới mesh `WeightedNormal` hay mesh nhân bản (`users > 1`).
2. **Tối ưu dung lượng & tam giác:** Giảm `tile_ribs_3d=10`, thêm `_create_b2_tree()` (`~360 tris/cây` thay vì `~1.200 tris/cây`) giúp toàn bộ 18 file nằm gọn trong `4.592–11.006 tris` và `156,4–447,7 KB` (trung bình **`326,8 KB`**).
3. **Tinh chỉnh thẩm mỹ sau soi 18 ảnh 4 góc:** Nối liền khớp vai–khuỷu tay `create_sculpted_hero_statue`, đổi `UncleHoStatue` sang đồng trầm & thu gọn `UpstreamReservoir` (`phu_tho_l2`), bổ sung 2 dãy hành lang chùa cổ (`bac_ninh_l2`), hạ biển `VĂN MIẾU XÍCH ĐẰNG` dưới diềm mái (`hung_yen_l1`), gọn bệ đá & bọt biển `quang_ninh_l3`, đẩy gọn nhũ đá `ninh_binh_l3` vào vòm hang.

---

## 5. Kết Quả 5 Cổng Kiểm Định Sau Đợt 2

| Cổng kiểm định | Kết quả thực tế |
|---|---|
| `node tools/build_landmark_manifest.mjs` | **`102 landmarks + 8 specials`** (PASS) |
| `node scripts/audit_glb.mjs` | **`PASS=122 FAIL=0`** (18/18 Đợt 2 đạt `y0=0`, `w/d/h <= 1.67`, `<= 12.000 tris`, `<= 450 KB`) |
| `node scripts/audit_licenses.mjs --allow-pending` | **`232 / 232`** hồ sơ (`139 commercialOk=true`, `0` 3D/GIS pending, `93` thẻ/ảnh chờ) |
| `npm test` | **`102 / 102 PASS`** (`937,07 ms`) |
| `node tools/build_gh_pages.mjs` | **`259 files | 28.90 MB`** (tăng chỉ `+3,67 MB` so với `25,23 MB`; dư rộng dưới ngưỡng `55 MB` và dưới mốc `38 MB` của kế hoạch) |
| Quét xung đột OneDrive (`*-MSI.*`, `*-HoangLinh-PC.*`) | **`0` file xung đột** |

**Bước kế tiếp:** Mở **Đợt 3b (`12` mô hình Đông Bắc: `tuyen_quang`, `cao_bang`, `thai_nguyen`, `lang_son`)**.

---

## 6. Đợt 3a — `12 / 12` Công Trình Tây Bắc (`son_la`, `dien_bien`, `lai_chau`, `lao_cai`)

### Hạ tầng bổ sung & ảnh tham chiếu
- Mở rộng [`scripts/blender/kitbash_vn_hd_extra.py`](../../scripts/blender/kitbash_vn_hd_extra.py) với **5 texture/biển hiệu lượng tử hóa `256px`** (`hd_sapa_stone_256.png`, `hd_sandbag_256.png`, `hd_plaque_dbp.png`, `hd_plaque_fansipan.png`, `hd_plaque_le_loi.png` — nâng tổng số texture dùng chung lên `20` ảnh `0,4–11,6 KB`) và **4 hàm dùng chung** (`compact_flat_meshes_in_group`, `create_b2_tree`, `export_hd_batch_glb`, `create_bailey_truss_bridge`).
- Tải prop Sketchfab `CC BY 4.0` mới: `prop_buddha_seated` — *"3D model of a seated Buddha statue"* by `FrandProductions` (`a98a99cf814842acbaa3c2497581ecb5`, hàn liền 3 chunk glTF 16-bit bằng `bmesh.ops.remove_doubles(dist=0.004)` trước khi decimate về `3.200 tris`), tái sử dụng `prop_rocks_pack` (*Rocks* by Studio Lab, `CC BY 4.0`). Chép `10` ảnh Wikimedia sạch vào `art/references/landmarks/`.

### Bảng chi tiết `12 / 12` công trình Đợt 3a (`build_batch3a_northwest.py`)

| # | Mã ID | Công trình | Tris | KB | Kích thước (`y0=0`) | Điểm nhấn & Nguồn (`CC BY 4.0`) |
|---:|---|---|---:|---:|---|---|
| 1 | `son_la_l1` | Cầu Pá Uôn | `5.178` | `219,4` | `1.56×1.24×0.88` | `prop_rocks_pack`; cầu trụ bê tông cao nhất VN bắc qua hẻm sông Đà |
| 2 | `son_la_l2` | Di Tích Sơn La & Cây Đào Tô Hiệu | `4.324` | `204,8` | `1.54×1.24×0.699` | Tường đá rêu phong, phòng giam mái ngói & cây đào hồng Tô Hiệu |
| 3 | `son_la_l3` | Nhà Máy Thủy Điện Sơn La | `5.474` | `227,5` | `1.56×1.26×0.742` | `prop_rocks_pack`; đập trọng lực 8 cửa xả, 2 cẩu chân dê cam, 6 ống áp lực |
| 4 | `dien_bien_l1` | Cầu Mường Thanh | `4.110` | `198,9` | `1.56×1.24×0.479` | Giàn thép Bailey 9 khoang bắc qua sông Nậm Rốm gợn sóng |
| 5 | `dien_bien_l2` | Hầm Chỉ Huy Đờ Cát | `3.928` | `170,3` | `1.56×1.24×1.002` | Vòm thép Quonset 18 sườn, bao cát xếp lớp, cọc gỗ chữ X + dây kẽm gai, cờ VN |
| 6 | `dien_bien_l3` | Tượng Đài Chiến Thắng Điện Biên Phủ (Đồi D1) | `4.332` | `140,4` | `1.56×1.268×1.17` | 8 bậc đá sạch trên Đồi D1, bệ đá xanh lục, biển đồng & 3 tượng chiến sĩ đồng + cờ |
| 7 | `lai_chau_l1` | Đền Vua Lê Thái Tổ (Nậm Nhùn) | `10.064` | `368,4` | `1.56×1.24×0.669` | Tam Quan 3 vòm, Nhà Bia Bảo Vật Quốc Gia Lê Lợi, chính điện bên sông Đà |
| 8 | `lai_chau_l2` | Cầu Kính Rồng Mây (Đèo Ô Quy Hồ) | `4.432` | `203,7` | `1.629×1.34×1.303` | `prop_rocks_pack`; tháp thang kính, cầu kính vươn khỏi vách đá, biển mây & chòi đỉnh |
| 9 | `lai_chau_l3` | Tượng Đài Bác Hồ Với Đồng Bào Lai Châu | `5.224` | `168,5` | `1.56×1.24×0.927` | Phù điêu cánh cung 5 mảng đá granite + tượng Bác Hồ & 6 đồng bào dân tộc |
| 10 | `lao_cai_l1` | Nhà Thờ Đá Sa Pa | `3.848` | `182,7` | `1.54×1.24×1.27` | Đá chẻ xám, cửa sổ hoa hồng 6 nan, cửa lancet Gothic, mái đá phiến & thánh giá vàng |
| 11 | `lao_cai_l2` | Ga Cáp Treo Fansipan | `4.178` | `200,1` | `1.56×1.24×1.001` | Ga Hoàng Liên 2 cấp mái đá phiến, 3 cửa sổ mái, tháp thép giằng chữ X & 2 cabin |
| 12 | `lao_cai_l3` | Chóp Đỉnh Fansipan 3.143m & Đại Tượng Phật | `7.196` | `307,0` | `1.686×1.24×1.035` | `prop_rocks_pack` + `prop_buddha_seated` (hàn liền 3 chunk glTF, đồng bóng) + chóp Inox 3.143m & cờ tách riêng |

### Sửa lỗi kỹ thuật & trực quan Đợt 3a
1. **Hàn liền 3 chunk glTF 16-bit của `prop_buddha_seated` (`lao_cai_l3`):** Bản gốc tách 3 mesh (`Object_4/5/6`, `65.532` đỉnh/chunk), decimate rời làm rách mặt. Đã áp dụng `o.data.transform(o.matrix_world)` → gộp chung `bmesh` → `remove_doubles(dist=0.004)` → decimate về `3.200 tris` + `Bronze` ấm (`415,4 → 307,0 KB`), tạo khối tượng Phật đồng nguyên khối sắc nét hướng `-Y`.
2. **Sửa cờ cắt chóp Inox (`lao_cai_l3`):** Dời cột cờ sang `x=-0.43` và xoay `rotation_euler=(0, 0, math.pi)` cho lá cờ tung bay ra ngoài `-X`.
3. **Sửa bậc đá bị sườn đồi lẹm (`dien_bien_l3`):** Thu `HillD1Mound` `ry: 0.56 → 0.50` tại `y=0.12`, đặt `D1Steps` tại `z=0.050` lộ sạch trọn 8 bậc đá trắng.
4. **Nâng chi tiết đạt chuẩn `>= 3.500 tris`:** Thêm cọc dây kẽm gai/18 sườn thép (`dien_bien_l2`), hoa hồng đá Gothic & lan can (`lao_cai_l1`), giằng X tháp thép/3 cửa sổ mái/2 cây đào & thông (`lao_cai_l2`).

### Kết quả 5 cổng kiểm định sau Đợt 3a
| Cổng kiểm định | Kết quả thực tế |
|---|---|
| `node tools/build_landmark_manifest.mjs` | **`102 landmarks + 8 specials`** (PASS) |
| `node scripts/audit_glb.mjs` | **`PASS=122 FAIL=0`** (12/12 Đợt 3a: **`3.848–10.064 tris`**, **`140,4–368,4 KB`**, `y0=0`, `w/d/h <= 1.686`) |
| `node scripts/audit_licenses.mjs --allow-pending` | **`232 / 232`** (`139 commercialOk=true`, `0` 3D/GIS pending, `93` thẻ/ảnh chờ) |
| `npm test` | **`102 / 102 PASS`** (`957,20 ms`) |
| `node tools/build_gh_pages.mjs` | **`259 files | 30.36 MB`** (chỉ `+1,46 MB` so với Đợt 2; dư rộng dưới ngưỡng `55 MB`) |
| Quét xung đột OneDrive | **`0` file xung đột** |

---

## 7. Đợt 3b — `12 / 12` Công Trình Đông Bắc (`tuyen_quang`, `cao_bang`, `thai_nguyen`, `lang_son`)

### Hạ tầng bổ sung & ảnh tham chiếu
- Mở rộng [`scripts/blender/kitbash_vn_hd_extra.py`](../../scripts/blender/kitbash_vn_hd_extra.py) lên **`27` texture lượng tử hóa `256px` / biển hiệu**: bổ sung `hd_thatch_roof_256.png` (mái tranh), `hd_museum_mural_256.png` (phù điêu trống đồng), cùng `5` biển hiệu (`DINH THỰ HỌ VƯƠNG`, `TRÚC LÂM BẢN GIỐC`, `PÁC BÓ · SUỐI LÊ-NIN`, `CỬA KHẨU HỮU NGHỊ`, `ĐỀN KỲ CÙNG`).
- Tái sử dụng 3 prop Sketchfab `CC BY 4.0`: `prop_rocks_pack` (*Rocks* by Studio Lab), `prop_rowboat` (*Rowboat* by librarian312), `prop_tropical_plants` (*Tropical Plants Pack M02P* by MozzarellaARC). Chép `10 / 12` ảnh Wikimedia sạch vào `art/references/landmarks/`.

### Bảng chi tiết `12 / 12` công trình Đợt 3b (`build_batch3b_northeast.py`)

| # | Mã ID | Công trình | Tris | KB | Kích thước (`y0=0`) | Điểm nhấn & Nguồn (`CC BY 4.0`) |
|---:|---|---|---:|---:|---|---|
| 1 | `tuyen_quang_l1` | Thành Nhà Mạc Tuyên Quang | `3.152` | `167,2` | `1.56×1.24×0.598` | `prop_rocks_pack`; cổng gạch cổ rêu phong, lỗ châu mai, trụ góc, đèn lồng |
| 2 | `tuyen_quang_l2` | Dinh Thự Vua Mèo (Họ Vương) | `7.364` | `305,7` | `1.807×1.258×0.644` | *Tứ Hợp Viện* mở sân đá trong, cổng vòm đá, mái âm dương, 4 cây Sa Mộc & 2 lô cốt |
| 3 | `tuyen_quang_l3` | Đình Tân Trào & Lán Nà Nưa | `4.400` | `203,7` | `1.731×1.259×0.633` | Nhà sàn mái tranh rộng, lán nứa trên gò đồi, lũy tre xanh & cờ VN |
| 4 | `cao_bang_l1` | Chùa Phật Tích Trúc Lâm Bản Giốc | `9.558` | `362,0` | `1.56×1.24×0.734` | Sườn núi Phia Nhằm, Tam Quan, lầu chuông, chính điện mái đao & đỉnh đồng |
| 5 | `cao_bang_l2` | Thác Bản Giốc 3 Tầng | `4.781` | `218,1` | `1.708×1.284×0.977` | `prop_rocks_pack` + `prop_rowboat`; 3 bậc đá vôi, 8 màn bọt nước trắng xóa, thuyền nan sông Quây Sơn |
| 6 | `cao_bang_l3` | Khu Di Tích Pác Bó (Hang Cốc Bó) | `3.490` | `183,2` | `1.56×1.30×1.08` | `prop_rocks_pack` + `prop_tropical_plants`; núi Các Mác, bàn đá Bác Hồ trên bờ khô & cầu tre Suối Lê-nin |
| 7 | `thai_nguyen_l1` | Bảo Tàng Văn Hóa Các Dân Tộc VN | `3.936` | `190,3` | `1.56×1.24×0.673` | Phù điêu Trống Đồng mặt tiền, 2 cánh triển lãm mái ngói cổ, bậc thang rộng |
| 8 | `thai_nguyen_l2` | Khu Di Tích ATK Định Hóa | `6.718` | `284,0` | `1.56×1.24×0.804` | Nhà Tưởng Niệm Bác Hồ 2 tầng mái đao trên Đèo De, Lán Tỉn Keo mái tranh |
| 9 | `thai_nguyen_l3` | Đảo Bà Góa & Hồ Ba Bể | `4.582` | `203,8` | `1.807×1.273×1.019` | `prop_rocks_pack` + `prop_rowboat`; hồ xanh ngọc, đảo rừng giữa hồ, 2 vách đá phủ cây & 2 thuyền nan |
| 10 | `lang_son_l1` | Đền & Cầu Kỳ Cùng | `7.222` | `315,9` | `1.58×1.24×0.74` | Bám sát ảnh thật: 2 tháp cửa tròn oculus, 3 vòm vàng kem, cầu Kỳ Cùng đỏ-trắng bắc nối 2 bờ |
| 11 | `lang_son_l2` | Thành Nhà Mạc & Nàng Tô Thị | `3.164` | `151,4` | `1.56×1.24×1.013` | `prop_rocks_pack`; bậc thang đá dốc lên cổng thành, đỉnh đá Nàng Tô Thị bồng con |
| 12 | `lang_son_l3` | Cửa Khẩu Quốc Tế Hữu Nghị | `3.204` | `150,0` | `1.587×1.262×0.81` | Mái cánh đỏ nhọn chóp giữa kính đen, Quốc huy vàng, hành lang cột trắng & núi đá vôi biên giới |

### Sửa lỗi kỹ thuật & trực quan Đợt 3b
1. **`tuyen_quang_l2`:** Bỏ nhà giữa để giữ sân trong mở đúng kiến trúc *Tứ Hợp Viện*, thêm cổng vòm đá, mái hiên trong & hàng cây Sa Mộc cao.
2. **`cao_bang_l2` & `cao_bang_l3`:** Dời màn nước thác ra trước mặt đá + tách thuyền nan khỏi vùng bọt (`y=-0.49`); thêm bờ rêu khô đặt bàn đá Bác Hồ cạnh Suối Lê-nin và đỉnh phụ + tán cây xanh trên núi.
3. **`lang_son_l1` & `lang_son_l3`:** Xoay sông Kỳ Cùng dọc trục Y để cầu nối liền 2 bờ và dựng đúng cặp tháp cửa tròn của Đền Kỳ Cùng; hạ `QM_GableGlass` vào trong chóp mái đỏ (`lang_son_l3`) hết lẹm mặt kính & phủ cây xanh trên núi đá biên giới.

### Kết quả 5 cổng kiểm định sau Đợt 3b
| Cổng kiểm định | Kết quả thực tế |
|---|---|
| `node tools/build_landmark_manifest.mjs` | **`102 landmarks + 8 specials`** (PASS) |
| `node scripts/audit_glb.mjs` | **`PASS=122 FAIL=0`** (12/12 Đợt 3b: **`3.152–9.558 tris`**, **`150,0–362,0 KB`**, `y0=0`, `w/d/h <= 1.807`) |
| `node scripts/audit_licenses.mjs --allow-pending` | **`232 / 232`** (`139 commercialOk=true`, `0` 3D/GIS pending, `93` thẻ/ảnh chờ) |
| `npm test` | **`102 / 102 PASS`** (`1.002,50 ms`) |
| `node tools/build_gh_pages.mjs` | **`259 files | 31.80 MB`** (chỉ `+1,44 MB` so với Đợt 3a; dư rộng dưới ngưỡng `55 MB`) |
| Quét xung đột OneDrive | **`0` file xung đột** |

---

## 8. Đợt 4 — `18 / 18` Công Trình Miền Trung (`thanh_hoa`, `nghe_an`, `ha_tinh`, `hue`, `quang_ngai`, `khanh_hoa`)

### Hạ tầng bổ sung & ảnh tham chiếu
- Mở rộng [`scripts/blender/kitbash_vn_hd_extra.py`](../../scripts/blender/kitbash_vn_hd_extra.py) lên **`37` texture PBR `256px` / biển hiệu**: bổ sung `ngói hoàng lưu ly` (`imperial_yellow_tile`), `gạch Chăm cam đất` (`cham_brick`), `đá bazan đen` (`basalt_stone`), `đá xanh khối lớn Thành Nhà Hồ` (`ho_granite`) và `6` biển hiệu Miền Trung.
- Tái sử dụng 3 prop Sketchfab `CC BY 4.0`: `prop_rocks_pack`, `prop_rowboat`, `prop_tropical_plants`. Chép `11 / 18` ảnh Wikimedia sạch vào `art/references/landmarks/`.

### Bảng chi tiết `18 / 18` công trình Đợt 4 (`build_batch4_central.py`)

| # | Mã ID | Công trình | Tris | KB | Kích thước (`y0=0`) | Điểm nhấn & Nguồn (`CC BY 4.0`) |
|---:|---|---|---:|---:|---|---|
| 1 | `thanh_hoa_l1` | Cầu Hàm Rồng | `3.030` | `157,9` | `1.75×1.24×0.752` | `prop_rocks_pack`; giàn thép 8 khoang cắm gọn vào 2 mố đá hẻm sông Mã |
| 2 | `thanh_hoa_l2` | Chính Điện Cố Đô Lam Kinh | `6.984` | `278,6` | `1.56×1.24×0.774` | 2 tầng mái đao cong, cột son, bậc rồng đá & đỉnh đồng |
| 3 | `thanh_hoa_l3` | Cổng Nam Thành Nhà Hồ | `1.712` | `106,6` | `1.56×1.24×0.533` | `prop_rocks_pack`; 3 vòm đá xanh khối lớn, tường đất cỏ xanh |
| 4 | `nghe_an_l1` | Cổng Tiền Môn Thành Cổ Vinh | `4.878` | `220,1` | `1.56×1.24×0.844` | Cổng gạch Vauban, lầu canh vàng kem & cầu đá qua hào nước |
| 5 | `nghe_an_l2` | Tượng Đài Bác Hồ (Quảng Trường Vinh) | `2.132` | `106,7` | `1.56×1.24×0.97` | Phù điêu núi Chung có mũ đá, tượng Bác Hồ đồng sáng & cờ VN |
| 6 | `nghe_an_l3` | Nhà Tranh Làng Sen (Kim Liên) | `4.138` | `226,5` | `1.56×1.24×0.503` | `prop_tropical_plants`; nhà gỗ 5 gian mái rơm, hàng rào tre & ao sen hồng |
| 7 | `ha_tinh_l1` | Khu Lưu Niệm Đại Thi Hào Nguyễn Du | `6.540` | `266,3` | `1.56×1.24×0.564` | Tam Quan 3 vòm, đỉnh đồng & chính điện mái đao |
| 8 | `ha_tinh_l2` | Cổng Vòm Chùa Hương Tích | `6.894` | `265,9` | `1.56×1.24×0.734` | Sườn núi Hồng Lĩnh, bậc đá leo cao & Tam Quan trên đỉnh |
| 9 | `ha_tinh_l3` | Tháp Chuông & Đài Ngã Ba Đồng Lộc | `2.352` | `123,4` | `1.56×1.24×1.00` | Đại Hồng Chung treo chắc xà gỗ & đài tưởng niệm vát nhọn vàng |
| 10 | `hue_l1` | Cầu Trường Tiền | `5.001` | `261,5` | `1.563×1.24×0.34` | `prop_rowboat`; 6 nhịp vòm thép parabol bạc soi bóng sông Hương & phượng đỏ |
| 11 | `hue_l2` | Tháp Phước Duyên (Chùa Thiên Mụ) | `5.692` | `334,1` | `1.48×1.24×1.216` | Bám sát ảnh thật: 7 tầng bát giác gạch đỏ, mái hoàng lưu ly & lan can đá |
| 12 | `hue_l3` | Ngọ Môn & Lầu Ngũ Phụng | `8.350` | `343,0` | `1.56×1.24×0.874` | Nền đá xanh chữ U, 5 cửa, mái hoàng lưu ly vàng óng & 2 cánh ngói ngọc |
| 13 | `quang_ngai_l1` | Nhà Thờ Gỗ Kon Tum | `2.036` | `114,5` | `1.54×1.24×1.28` | Gỗ cà-chít đen Gothic, 4 mái nhọn hành lang, hoa hồng & thánh giá vàng |
| 14 | `quang_ngai_l2` | Cổng Tò Vò & Hải Đăng Đảo Lý Sơn | `4.386` | `179,5` | `1.56×1.24×0.97` | `prop_rocks_pack` + `prop_tropical_plants`; vòm đá bazan đen rỗng xuyên biển & hải đăng đỏ-trắng |
| 15 | `quang_ngai_l3` | Tượng Đài Hải Đội Hoàng Sa | `3.446` | `131,7` | `1.56×1.24×0.888` | `prop_rocks_pack`; 3 tượng đồng hướng Biển Đông, biển xanh-vàng & cờ VN |
| 16 | `khanh_hoa_l1` | Tháp Chăm Po Klong Garai | `3.268` | `178,3` | `1.56×1.24×1.119` | `prop_rocks_pack`; 3 tháp gạch Chăm cam đất rực rỡ trên đồi đá khô |
| 17 | `khanh_hoa_l2` | Tháp Trầm Hương (Nha Trang) | `2.662` | `120,1` | `1.56×1.24×1.06` | `prop_tropical_plants`; 3 tầng cánh sen hồng tỏa quanh tháp đèn bên bờ biển |
| 18 | `khanh_hoa_l3` | Quần Thể Tháp Bà Ponagar | `2.955` | `195,3` | `1.56×1.24×1.162` | `prop_tropical_plants`; 10 cột bát giác Mandapa & 3 tháp gạch Chăm cổ |

### Sửa lỗi kỹ thuật & trực quan Đợt 4
1. **`quang_ngai_l2` (Cổng Tò Vò):** Đổi từ tường vòm lấp nền xanh sang **vòm đá bazan núi lửa điêu khắc 9 khối rỗng thông suốt**, nhìn xuyên qua vòm thấy biển ngọc bích.
2. **`ha_tinh_l3` (Ngã Ba Đồng Lộc):** Bổ sung xà gỗ + ty móc đồng treo chuông hết lơ lửng; vát nhọn tháp Đài Tưởng Niệm kiểu obelisk thay cho khối hộp.
3. **`thanh_hoa_l1` & `nghe_an_l2`:** Thu nhịp cầu Hàm Rồng gọn vào mố đá (`span_w=1.10`) và đưa đèn lên mặt cầu; lùi tường núi Chung + thêm mũ đá tách tay tượng Bác Hồ.

### Kết quả 5 cổng kiểm định sau Đợt 4
| Cổng kiểm định | Kết quả thực tế |
|---|---|
| `node tools/build_landmark_manifest.mjs` | **`102 landmarks + 8 specials`** (PASS) |
| `node scripts/audit_glb.mjs` | **`PASS=122 FAIL=0`** (18/18 Đợt 4: **`1.712–8.350 tris`**, **`106,6–343,0 KB`**, `y0=0`, `w/d/h <= 1.75`) |
| `node scripts/audit_licenses.mjs --allow-pending` | **`232 / 232`** (`139 commercialOk=true`, `0` 3D/GIS pending, `93` thẻ/ảnh chờ) |
| `npm test` | **`102 / 102 PASS`** (`1.081,01 ms`) |
| `node tools/build_gh_pages.mjs` | **`259 files | 33.22 MB`** (chỉ `+1,42 MB` so với Đợt 3b; dư `~21,8 MB` dưới ngưỡng `55 MB`) |
| Quét xung đột OneDrive | **`0` file xung đột** |

---

## 9. Đợt 5 — `15 / 15` Công Trình Đông Nam Bộ & Tây Nguyên (`80 → 95 / 110`)

- Mở rộng [`kitbash_vn_hd_extra.py`](../../scripts/blender/kitbash_vn_hd_extra.py) lên **`48` texture lượng tử hóa `256px` / biển hiệu** (bổ sung Thiên Nhãn Cao Đài, đồng hồ Ga Đà Lạt, ngói Khmer vàng cam, kính Atisô/Dã Quỳ & 6 biển hiệu Đợt 5–6).
- Dựng trọn `15 / 15` công trình trong [`build_batch5_southeast_highlands.py`](../../scripts/blender/build_batch5_southeast_highlands.py) (**`1.317–6.444 tris` · `84,5–267,2 KB` · `y0=0`**): *Tháp cổ Bình Thạnh*, *Tòa Thánh Tây Ninh (Thiên Nhãn xanh)*, *Phật Bà Núi Bà Đen*, *Văn Miếu Trấn Biên*, *Đồng Xoài (vòm bê tông liền)*, *Thủy Điện Trị An*, *Pô Sah Inư*, *Ga Đà Lạt (3 đỉnh Langbiang + đầu máy hơi nước)*, *Quảng Trường Lâm Viên (Dã Quỳ & Atisô)*, *Tháp Nhạn*, *Tháp Nghinh Phong*, *Bảo Tàng Thế Giới Cà Phê*, *Tháp Đôi Quy Nhơn*, *Quang Trung*, *Nhà Rông Tây Nguyên*.
- **Cổng kiểm định:** `build_landmark_manifest.mjs` (**`102 landmarks + 8 specials`**) · `audit_glb.mjs` (**`PASS=122 FAIL=0`**) · `scripts/audit_licenses.mjs --allow-pending` (**`232/232`**, `139 commercialOk=true`) · `npm test` (**`102/102 PASS`**, `992,45 ms`) · `build_gh_pages.mjs` (**`259 files / 33,67 MB`**) · `0` xung đột OneDrive.

---

## 10. Đợt 6 — `15 / 15` Công Trình Đồng Bằng Sông Cửu Long (`95 → 110 / 110` · HOÀN TẤT 100%)

### Bảng chi tiết `15 / 15` công trình Đợt 6 ([`build_batch6_mekong_delta.py`](../../scripts/blender/build_batch6_mekong_delta.py))

| # | Mã ID | Công trình | Tris | KB | Kích thước (`y0=0`) | Điểm nhấn & Nguồn (`CC BY 4.0`) |
|---:|---|---|---:|---:|---|---|
| 1 | `ca_mau_l1` | Nhà Công tử Bạc Liêu | `2.671` | `172,0` | `1.56×1.24×0.739` | `prop_tropical_plants`; biệt thự Pháp 2 tầng loggia khoét sâu, cửa chớp xanh 360°, cột góc & lan can con tiện |
| 2 | `ca_mau_l2` | Cánh đồng Điện gió Bạc Liêu | `2.326` | `92,2` | `1.56×1.24×0.953` | 4 tua-bin cách đều `0.39`, cánh thuôn nhọn `0.172` không giao nhau, mũi bầu & cầu dẫn có gờ an toàn |
| 3 | `ca_mau_l3` | Chùa Xiêm Cán | `2.283` | `170,2` | `1.56×1.24×0.899` | `prop_tropical_plants`; chính điện Khmer mái vàng cam–đỏ, cổng chào Naga trước sân, cửa gỗ sơn son & cửa sổ viền vàng |
| 4 | `an_giang_l1` | Cổng Tam Quan Rạch Giá | `7.716` | `295,4` | `1.56×1.24×0.684` | 3 vòm vàng kem bắc qua đại lộ, mái ngói hoàng lưu ly cong rãnh 3D & biển `RẠCH GIÁ - KIÊN GIANG` |
| 5 | `an_giang_l2` | Miếu Bà Chúa Xứ Núi Sam | `7.940` | `299,1` | `1.56×1.298×0.753` | 3 tầng mái ngói xanh ngọc viền vàng, cột son, đỉnh đồng & vách Núi Sam đá vôi phía sau |
| 6 | `an_giang_l3` | Cầu Hôn & Tháp Đồng Hồ Phú Quốc | `2.865` | `192,8` | `1.56×1.24×1.089` | `prop_tropical_plants`; 2 nhánh cầu cong liền mạch 16 nhịp chừa khe lãng mạn + lan can vàng & tháp đồng hồ Venetian |
| 7 | `can_tho_l1` | Nhà cổ Bình Thủy | `1.884` | `107,3` | `1.56×1.24×0.639` | Biệt thự Pháp–Việt 5 vòm khoét sâu lộ nền xanh ngọc, cầu thang đôi đối xứng & cửa chớp 360° |
| 8 | `can_tho_l2` | Chùa Dơi (Chùa Mã Tộc) | `2.968` | `152,2` | `1.56×1.24×0.88` | Chính điện Khmer mái vàng ấm, 2 bảo tháp Chedei trắng–vàng phía trước & tán rừng cổ thụ bao quanh dày |
| 9 | `can_tho_l3` | Chợ Nổi Cái Răng & Cầu Đi Bộ Ninh Kiều | `3.933` | `176,4` | `1.56×1.24×0.413` | `prop_rowboat`; 3 ghe treo cây bẹo trái cây + cầu chữ S liền mạch 20 nhịp gối khít 2 mố bờ & 2 đài sen vàng |
| 10 | `vinh_long_l1` | Lò Gạch Cổ Mang Thít | `3.404` | `190,4` | `1.56×1.24×0.718` | `prop_rowboat` + `prop_tropical_plants`; 4 lò gạch nón cụt có 3 đai sắt gia cố, lán phơi gạch mái nghiêng & chồng gạch |
| 11 | `vinh_long_l2` | Chùa Âng (Trà Vinh) | `2.970` | `152,1` | `1.56×1.24×0.836` | Chính điện Khmer mái cổ sẫm, hào sen hồng, cầu đá Naga qua hào & 2 bảo tháp đá Angkor |
| 12 | `vinh_long_l3` | Cầu Mỹ Thuận | `1.942` | `90,2` | `1.576×1.24×0.81` | 2 trụ tháp chữ H bê tông trắng có mũ trụ + hệ dây cáp quạt nối khít 100% từ đỉnh tháp xuống lan can dầm cầu |
| 13 | `dong_thap_l1` | Chùa Vĩnh Tràng | `2.900` | `107,5` | `1.56×1.24×0.695` | Mặt tiền Á–Âu 3 vòm khoét sâu, 5 mái vòm củ hành/hoa sen lathe mượt mà (vàng/xanh ngọc) & cửa sổ 360° |
| 14 | `dong_thap_l2` | Nhà cổ Huỳnh Thủy Lê | `1.474` | `88,3` | `1.56×1.24×0.559` | Nhà phố Hoa–Pháp 3 vòm gỗ khoét sâu ven kênh Sa Đéc, chậu hoa kiểng & cửa chớp 360° |
| 15 | `dong_thap_l3` | Lăng Cụ Phó bảng Nguyễn Sinh Sắc | `2.098` | `85,2` | `1.56×1.24×0.623` | 9 cánh sen trắng uốn khum vào trong (`+0.48 rad`) che mộ granite xanh, sao vàng gắn khít bia & ao sen hồng |

*(Trung bình Đợt 6: **`151,4 KB/mẫu`**, toàn bộ `y0=0`, giữ nguyên `an_giang_l1` và `an_giang_l2` đã đạt thẩm mỹ ngay từ lượt đầu).*

### Tổng hợp vòng tinh chỉnh trực quan 13 / 15 model Đợt 6
1. **Cánh tua-bin gió (`ca_mau_l2`):** Dãn khoảng cách từ `0.32` lên `0.39` và rút gọn cánh thuôn nhọn `0.172` (đường kính `0.344 < 0.39`, xóa hoàn toàn va chạm cánh) kèm mũi bầu và gờ an toàn.
2. **4 mặt tiền Pháp–Hoa (`ca_mau_l1`, `can_tho_l1`, `dong_thap_l1`, `dong_thap_l2`):** Lùi tường thân ra sau `*_Facade`/`*_Loggia` để hốc vòm khoét sâu thật, bổ sung cửa chớp mặt sau/hông & trụ góc; thay 5 nón cụt của `dong_thap_l1` bằng vòm củ hành `bmesh` lathe mượt.
3. **Phân biệt 3 chùa Khmer (`ca_mau_l3`, `can_tho_l2`, `vinh_long_l2`):** Bổ sung cửa gỗ sơn son, cửa sổ viền vàng, hiên trước giật cấp; riêng Xiêm Cán có cổng chào Naga, Chùa Dơi có 2 bảo tháp trắng–vàng + rừng cây dày, Chùa Âng có hào sen + cầu đá Naga + 2 bảo tháp đá Angkor.
4. **Lò gạch Mang Thít (`vinh_long_l1`):** Thêm 3 đai thép, khung cửa vòm gạch nổi, lán phơi mái nghiêng và chồng gạch nung đỏ.
5. **Cầu cong & dây văng (`an_giang_l3`, `can_tho_l3`, `vinh_long_l3`):** Dùng `Vector.to_track_quat('X','Z')` nối khít 16 nhịp Cầu Hôn, 20 nhịp chữ S Cầu Ninh Kiều gối mố bờ và hệ dây cáp quạt Cầu Mỹ Thuận (sửa triệt để lỗi hướng góc `atan2` làm cáp vểnh lên trời).
6. **Lăng Cụ Nguyễn Sinh Sắc (`dong_thap_l3`):** Đổi góc nghiêng 9 cánh sen sang `+0.48 rad` để khum vào trong che mộ granite, bỏ đế tròn tràn mép và gắn khít phù điêu sao vàng lên mặt trước bia đá.

*(Ghi chú môi trường: phát hiện lần render đầu gọi đường dẫn tương đối làm Blender xuất tạm vào `C:\art\previews\landmarks\`; đã render lại toàn bộ 13 ảnh 4 góc bằng đường dẫn tuyệt đối vào repo và dọn sạch `C:\art`).*

### Kết quả 5 cổng kiểm định cuối cùng (`110 / 110` High-Detail — 100%)
| Cổng kiểm định | Kết quả thực tế |
|---|---|
| `node tools/build_landmark_manifest.mjs` | **`102 landmarks + 8 specials`** (PASS, `MANIFEST_RC=0`) |
| `node scripts/audit_glb.mjs` | **`PASS=122 FAIL=0`** (15/15 Đợt 6: **`1.474–7.940 tris`**, **`85,2–299,1 KB`**, `y0=0`, `GLB_RC=0`) |
| `node scripts/audit_licenses.mjs --allow-pending` | **`232 / 232`** (`139 commercialOk=true`, `0` 3D/GIS pending, `93` thẻ/ảnh chờ, `LIC_RC=0`) |
| `npm test` | **`102 / 102 PASS`** (`866,07 ms`, `TEST_RC=0`) |
| `node tools/build_gh_pages.mjs` | **`259 files | 34.53 MB`** (dư **`20,47 MB`** dưới ngưỡng `55 MB`, còn thấp hơn mốc `38 MB` ban đầu, `PAGES_RC=0`) |
| Quét xung đột OneDrive (`*-MSI.*`, `*-HoangLinh-PC.*`) | **`0` file xung đột** (`CONFLICT_COUNT=0`) |
