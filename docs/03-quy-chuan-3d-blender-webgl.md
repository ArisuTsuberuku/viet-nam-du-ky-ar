# Quy Chuẩn Kỹ Thuật 3D Blender → WebGL (Smooth Diorama 60 FPS)

> **Mục tiêu thẩm mỹ & hiệu năng:** Đạt chất lượng thị giác **mịn, bo cạnh sang trọng, có chiều sâu chất liệu gỗ – đồng – đá tự nhiên** (kết hợp *ROKR Fortune Quest* và *Ubisoft Monopoly 2024*), **tuyệt đối không để lộ mặt gấp khúc low-poly thô**, đồng thời giữ vững **60 FPS trên Web, Điện thoại cảm ứng và Máy tính bảng**.

---

## 1. Đường dẫn Blender theo Máy (Bắt buộc kiểm tra `$env:COMPUTERNAME`)

| Tên máy (`$env:COMPUTERNAME`) | Đường dẫn thực thi Blender CLI | Lệnh chạy Headless mẫu |
|---|---|---|
| **`HOANGLINH-PC`** | `D:\Blender\blender.exe` | `& "D:\Blender\blender.exe" -b -P scripts/blender/build_tile.py -- --id laocai` |
| **`MSI`** | `D:\Blender Foundation\Blender 5.1\blender.exe` | `& "D:\Blender Foundation\Blender 5.1\blender.exe" -b -P scripts/blender/build_tile.py -- --id laocai` |

---

## 2. Cấu trúc Cây Node Chuẩn trong mọi file `<province_id>.glb`

Mỗi tỉnh xuất ra **1 file `.glb` duy nhất** (hệ mét `1 unit = 1m`, trục `+Y` hướng lên khi xuất glTF, tâm `(0, 0, 0)` đặt chính giữa mặt đáy bệ ô đất, kích thước chuẩn đế bệ `2.2m × 2.2m`):

```text
ROOT_<PROVINCE_ID> (Empty tại 0,0,0)
 ├── BASE_TERRAIN       # (Luôn hiện - Stage 0) Đế gỗ/đá + địa hình mini đặc trưng tỉnh
 ├── GEAR_MECHANISM     # Bánh răng đồng dưới đế (xoay quanh trục Y khi Pop-up)
 ├── LED_RING           # Vòng viền phát sáng (Material riêng để đổi màu Emissive theo chủ đất)
 ├── STAGE_1            # Danh thắng chính (ẩn ở y = -1.2m, trồi lên y = 0 khi Mua đất)
 ├── STAGE_2            # Mở rộng Khu du lịch + sub-node ANIM_* (cáp treo, thuyền, tàu...)
 ├── STAGE_3            # Chi tiết Kỳ quan Quốc gia + Đèn lễ hội phát sáng ban đêm
 ├── SHADOW_DECAL       # Mặt phẳng Baked Ambient Occlusion mềm dưới chân công trình
 ├── ANCHOR_TOKEN_0     # Empty đánh dấu chỗ đứng quân cờ 1 (không xuyên vào mô hình!)
 ├── ANCHOR_TOKEN_1     # Empty đánh dấu chỗ đứng quân cờ 2
 ├── ANCHOR_TOKEN_2     # Empty đánh dấu chỗ đứng quân cờ 3
 └── ANCHOR_TOKEN_3     # Empty đánh dấu chỗ đứng quân cờ 4
```

---

## 3. Thuật Toán "Nhìn Mịn Như High-Poly Với Ngân Sách Mid-Poly" Trong Blender (`bpy`)

Nghiêm cấm xuất các khối `Flat Shaded` lộ cạnh đa diện thô hoặc nhồi `Subdivision Surface` quá tay làm nổ số tam giác. Mọi script `bpy` bắt buộc áp dụng chuỗi 3 kỹ thuật sau:

### 3.1. Công thức `Bevel` + `Weighted Normals` (Triệt tiêu mặt gãy với ít đa giác nhất)
```python
import bpy
import math

def apply_smooth_diorama_shading(obj, bevel_width=0.015, segments=2):
    # 1. Vát mép nhẹ 2 phân đoạn để bắt sáng kim loại/gỗ/đá
    bevel = obj.modifiers.new(name="DioramaBevel", type='BEVEL')
    bevel.width = bevel_width
    bevel.segments = segments
    bevel.limit_method = 'ANGLE'
    bevel.angle_limit = math.radians(30.0)
    bevel.harden_normals = False

    # 2. Kích hoạt Smooth Shading / Auto Smooth (tương thích Blender 4.1+ & 5.x)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()
    if hasattr(obj.data, "use_auto_smooth"):
        obj.data.use_auto_smooth = True
        obj.data.auto_smooth_angle = math.radians(45.0)

    # 3. Weighted Normals: Ép pháp tuyến mặt lớn phẳng tuyệt đối, mép bo tròn mượt như 50k tris
    wn = obj.modifiers.new(name="DioramaWeightedNormal", type='WEIGHTED_NORMAL')
    wn.mode = 'FACE_AREA'
    wn.weight = 50
    wn.keep_sharp = False
```

### 3.2. High-to-Mid Poly Baking (Chi tiết chạm khắc tốn 0 Polygon)
- Với các chi tiết phức tạp (mái ngói âm dương, phù điêu trống đồng, vách núi đá tai mèo Đồng Văn, thân Cầu Rồng):
  1. Tạo lưới chi tiết cao (`HIGH_*`) bằng Procedural Modifiers / Sculpt / Displacement.
  2. Tạo lưới đích gọn sạch (`MID_*`) bằng `Voxel/Quad Remesh` hoặc `Decimate (Collapse/Planar)` giữ đúng Silhouette.
  3. Dùng Cycles Bake (`bpy.ops.object.bake`) nướng ra:
     - **`Normal Map` (OpenGL +Y)**: Giả lập toàn bộ độ nổi khối gạch ngói, chạm khắc.
     - **`Ambient Occlusion (AO)` + `Curvature/Cavity`**: Nhân trộn vào `Albedo` và kênh `R` của texture ORM (`Occlusion - Roughness - Metallic`), tạo chiều sâu khe kẽ cực nịnh mắt ngay cả trên điện thoại tắt bóng đổ động.

### 3.3. Hậu kỳ Nén Hình Học & Vân Bề Mặt Cho GPU Di Động
Sau khi Blender xuất `raw/<id>.glb`, bắt buộc chạy qua pipeline hậu kỳ (`scripts/build_assets.mjs`):
1. **Nén Texture sang `.ktx2` (Basis Universal)**:
   - Albedo / ORM: nén chuẩn `ETC1S` (chất lượng `q=255`).
   - Normal Map: nén chuẩn `UASTC` để không bị bệt pháp tuyến ánh sáng.
   - *Lý do bắt buộc:* Ảnh PNG/JPG 1024px khi vào iPad/iPhone sẽ bung ra 4–5 MB VRAM thô mỗi tấm; `.ktx2` giữ nguyên trạng thái nén trên VRAM GPU, giảm **80% bộ nhớ**, chống văng Safari iOS.
2. **Nén Mesh & Tối ưu Bộ đệm Đỉnh bằng `gltfpack` (`meshoptimizer`)**:
   - Lệnh chuẩn: `gltfpack -i raw/<id>.glb -o public/models/<id>.glb -cc -kn -km` (`-kn`: giữ tên node `STAGE_1..3` và `ANCHOR_*`; `-km`: giữ vật liệu riêng cho `LED_RING`; `-cc`: nén `EXT_meshopt_compression`).
   - Sinh thêm bản `LOD1` tự động cho góc nhìn xa: `gltfpack -i raw/<id>.glb -o public/models/<id>_lod1.glb -si 0.35 -cc -kn -km`.

---

## 4. Ngân Sách Kỹ Thuật Cứng (Kiểm toán tự động bằng `scripts/audit_glb.mjs`)

| Chỉ số | Giới hạn tối đa (Gate) | Ghi chú |
|---|---|---|
| Tam giác 1 ô Tỉnh (`LOD0` tổng 3 Stage) | **`<= 3.500 triangles`** | Khi zoom gần hoặc đang Pop-up |
| Tam giác 1 ô Tỉnh (`LOD1` góc nhìn toàn bàn) | **`<= 1.000 triangles`** | Vẫn giữ nguyên Normal Map nên không giảm độ mịn |
| Tam giác Sa bàn nền Địa hình Chữ S | **`<= 18.000 triangles`** | Có thể chia 3 mảnh Bắc – Trung – Nam |
| Kích thước Texture Atlas mỗi Cụm vùng | **`<= 1024 × 1024 px`** (mức Thấp: `512px`) | Gộp chung 4–6 tỉnh cùng vùng vào 1 Atlas để giảm Draw Call |
| Dung lượng file `.glb` sau nén | **`<= 250 KB / tỉnh`** | Tổng 34 tỉnh `< 9 MB` |
| Tổng Draw Calls toàn khung hình | **`<= 80 Draw Calls`** | Cây cối, mây, đèn, thuyền bắt buộc dùng `THREE.InstancedMesh` |
| Bóng đổ động (Realtime Shadow Map) | **Chỉ `1 DirectionalLight`** | Chỉ quân cờ & xúc xắc đổ bóng động; công trình dùng `SHADOW_DECAL` nướng sẵn |

---

## 5. Quy tắc Bất Biến Khi Render Trong Three.js / React Three Fiber

1. **Graceful Degradation (Fallback Bắt Buộc):** Mọi component tải `.glb` phải bọc trong `<ErrorBoundary>` + `<Suspense>`. Nếu file `.glb` chưa dựng xong hoặc mạng chậm, lập tức hiển thị **Mô hình Kiến trúc Khối Cách điệu (Procedural Stylized Diorama Block)** đúng màu vùng miền và đúng chiều cao `Stage 1..3`, tuyệt đối không bao giờ làm trắng màn hình hay đứng ván cờ.
2. **Chống Rò rỉ VRAM:** Không tạo `new THREE.MeshStandardMaterial()` hay `new THREE.BoxGeometry()` bên trong vòng lặp `useFrame` hoặc mỗi lần render lại React; dùng `useMemo` chia sẻ vật liệu và gọi `.dispose()` khi gỡ cảnh.
3. **4 Mức Đồ Hoạ (`Thấp / Vừa / Cao / Tự động`):**
   - *Thấp (Tablet/Điện thoại cũ)*: `DPR = 1.0`, dùng `LOD1`, tắt bóng đổ động, tắt Post-processing.
   - *Vừa (Mặc định Mobile/Tablet)*: `DPR = min(1.5, devicePixelRatio)`, tự chuyển `LOD0/LOD1`, 1 đèn bóng đổ `1024px`.
   - *Cao (Web PC / iPad Pro)*: `DPR = min(2.0, devicePixelRatio)`, `LOD0`, bóng đổ mềm `2048px`, hiệu ứng *Miniature Tilt-Shift* & Bloom nhẹ cho đèn LED ban đêm.

---

## 6. Chuẩn Phân Tách Node `CORE_MAIN` / `ENV_SURROUND` & Chế Độ Hiển Thị Lồng Kính vs. Sa Bàn Trung Tâm

1. **Cấu trúc Single-GLB 2 nhóm trong mỗi model công trình (`landmarks/*.glb`, `specials/cuc_bac.glb`):**
   - `CORE_MAIN`: Toàn bộ khối kiến trúc công trình chính (tòa nhà, tháp, cầu, tượng đài, mái đao).
   - `ENV_SURROUND`: Phần đế cảnh quan phụ trợ (`PLINTH_*`), quảng trường, hồ nước rộng, kênh rạch, vạch sang đường, cây cối rìa.
2. **Hiển thị trên Ô Đất Vòng Ngoài (`houseAnchor` + `glassDome`):**
   - Từ `Stage 1` đến `Stage 3` (`own.s >= 1`), lồng kính luôn bật (`stage >= 3` viền vàng hổ phách nổi bật) và **chỉ hiển thị đúng 1 mô hình đầy đủ (`CORE_MAIN + ENV_SURROUND`) ứng với Stage hiện tại** theo tỷ lệ `[0.84, 0.92, 1.00]`, tuyệt đối không chồng nhiều model trong cùng 1 ô đất.
3. **Hiển thị trên Sa Bàn 3D Tỉnh Nổi Trung Tâm (`PROV_<id>`):**
   - Khi nâng cấp qua từng cấp (`Stage 1 → 2 → 3`), sa bàn giữ và hiển thị **đồng thời toàn bộ công trình `1..own.s`** trên mảnh đất tỉnh.
   - Client tự động gỡ nhóm `ENV_SURROUND` (`mapCoreOnly: true`), đo lại `Box3` chỉ của lõi `CORE_MAIN`, đặt đáy chạm khít mặt đất (`min.y = 0`) tại `d.topY` và co giãn khớp vào `3` hốc tọa độ tăng dần `landmarkSlots` (`L1 < L2 < L3`) tính toán sẵn bên trong phần đất liền từng tỉnh tại `data/province_lifted_layout.json`.
