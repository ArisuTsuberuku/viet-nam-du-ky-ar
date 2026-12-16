# Monopoly Việt 3D — Bàn Cờ Tabletop 56 Ô & Sa Bàn 34 Tỉnh

> Trò chơi cờ tỷ phú 3D bản sắc Việt Nam (34 tỉnh thành sau sáp nhập 2025, 4 Điểm Cực Tổ Quốc, 4 Sân bay, Trống Đồng 14 ô và 102 địa danh 3 cấp kiểu *ROKR Fortune Quest* + *Monopoly 2024*).

## Chơi Online Ngay (GitHub Pages)

- **Link chơi trực tiếp (1 Người + 3 Bot AI chạy ngay trên trình duyệt):**
  👉 **https://arisutsuberuku.github.io/monopoly-viet-3d/**
- Có hỗ trợ chuyển **Giao diện Sáng / Tối**, **4 chế độ Camera** (`Bám sát`, `POV Nhân vật`, `Từ trên xuống`, `Toàn cảnh`) và chọn **1 trong 5 lá bài úp** (`CARD_PICK`).

---

## Chơi Đa Người Chơi Qua Mạng / LAN (WebSocket Server)

### 1. Chạy trên máy tính cá nhân / mạng LAN trường học
```bash
npm install
npm run start:v2
```
Mở trình duyệt tại `http://localhost:3001` (hoặc địa chỉ IP LAN hiển thị trong terminal cho điện thoại / iPad) rồi tạo phòng **Mã 4 ký tự** để mọi người cùng vào.

### 2. Deploy Server Đa Người Chơi Miễn Phí (Render.com)
Repo đã kèm sẵn tệp cấu hình `render.yaml`:
1. Tạo **New Blueprint** hoặc **Web Service** trên [Render](https://render.com) trỏ tới repo `ArisuTsuberuku/monopoly-viet-3d`.
2. Sau khi deploy xong có URL `https://<ten-app>.onrender.com`, mở link chơi đa người bằng cách nối thêm tham số `?ws=`:
   ```text
   https://arisutsuberuku.github.io/monopoly-viet-3d/?ws=wss://<ten-app>.onrender.com/ws
   ```

---

## Kiểm thử & Đóng gói
```bash
npm test                     # Chạy 85 unit & integration tests (Node test runner)
node scripts/audit_glb.mjs   # Kiểm toán giới hạn poly & vật liệu 12 tệp .glb
node scripts/simulate_economy.mjs # Mô phỏng 10.000 ván cân bằng kinh tế
node tools/build_gh_pages.mjs --out dist-pages # Đóng gói bản web tĩnh cho GitHub Pages
```
