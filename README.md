# Việt Nam Du Ký AR — Bàn Cờ 3D & Thực Tế Tăng Cường 34 Tỉnh Thành

> **Việt Nam Du Ký AR – Bàn cờ thực tế tăng cường giúp học sinh học Lịch sử, Địa lí qua hành trình 34 tỉnh thành Việt Nam.**
> *"Mỗi ô một trang sử, mỗi tỉnh một trang địa."*
>
> **Ý tưởng dự án:** cô Vũ Thị Hương Giang
>
> Trò chơi giáo dục sa bàn 3D bản sắc Việt Nam (lấy cảm hứng từ thể loại cờ kinh doanh và mô hình cơ khí lắp ráp), tích hợp 34 tỉnh thành sau sắp xếp đơn vị hành chính 2025, 4 Điểm Cực Tổ Quốc, 4 Sân bay Quốc tế, Vòng Quay Di Sản Trống Đồng 14 ô và 102 địa danh 3 cấp.

---

## Chơi Online Ngay

- **Bản Web chính (Vercel — Chơi đơn 1 Người + 1 đến 3 Bot AI hoặc Phòng Online nhiều người):**
  👉 **https://vietnamduky.vercel.app/** *(tên cũ `motvongvietnam.vercel.app` tự động chuyển hướng `308` sang tên mới)*
- **Bản Web tĩnh (GitHub Pages — Chơi đơn 1 Người + 1 đến 3 Bot AI ngay trên trình duyệt):**
  👉 **https://arisutsuberuku.github.io/viet-nam-du-ky-ar/**
- Hỗ trợ **Giao diện Sáng / Tối**, **4 chế độ Camera** (`Chéo`, `Theo dõi`, `Đỉnh`, `POV Nhân vật`), hiển thị đầy đủ quần đảo **Hoàng Sa – Trường Sa**, tab **📚 Học** theo Chương trình GDPT 2018 (Thông tư 17/2025/TT-BGDĐT) và modal **📜 Ghi công & Giấy phép**.

---

## Chạy Trên Máy Cá Nhân / Mạng LAN Lớp Học

### 1. Khởi chạy Node.js Web & WebSocket Server
```bash
npm install --include=dev
npm run start:v2
```
Mở trình duyệt tại `http://localhost:3001` (hoặc địa chỉ IP LAN hiển thị trong terminal cho điện thoại / máy tính bảng) để tạo phòng **Mã 4 ký tự** hoặc chơi ngay với Bot AI.

### 2. Deploy Server Đa Người Chơi (Render.com)
Repo đã kèm sẵn tệp cấu hình `render.yaml`:
1. Tạo **New Blueprint** hoặc **Web Service** trên [Render](https://render.com) trỏ tới repo GitHub của dự án.
2. Sau khi deploy xong có URL `https://<ten-app>.onrender.com`, mở link chơi đa người bằng cách nối tham số `?ws=`:
   ```text
   https://<pages-url>/?ws=wss://<ten-app>.onrender.com/ws
   ```

---

## Kiểm Thử, Kiểm Toán & Đóng Gói

```bash
npm test                                    # Chạy toàn bộ unit, integration & KN-AR gate tests
node scripts/audit_glb.mjs                  # Kiểm toán số đa giác, node (gồm Hoàng Sa/Trường Sa) & vật liệu .glb
node scripts/audit_licenses.mjs --allow-pending  # Kiểm tra 100% độ phủ hồ sơ giấy phép tài nguyên
node scripts/simulate_economy.mjs           # Mô phỏng 10.000 ván kiểm định cân bằng Gate-1
node tools/build_gh_pages.mjs --out dist-pages   # Đóng gói bản web tĩnh (sinh manifest.json từ data/brand.json)
```

---

## Minh Bạch Bản Quyền & Khai Báo AI

- Hồ sơ nguồn gốc & giấy phép thư viện, font chữ, tài nguyên: [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md) và [`data/asset_licenses.json`](data/asset_licenses.json).
- Bảng khai báo sử dụng công cụ AI cho hồ sơ dự thi *SV_STARTUP-IX*: [`docs/khoi-nghiep/khai-bao-ai.md`](docs/khoi-nghiep/khai-bao-ai.md).
