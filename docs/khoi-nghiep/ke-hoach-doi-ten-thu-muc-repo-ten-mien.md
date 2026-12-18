# Kế Hoạch Đổi Tên Thư Mục, Repo GitHub, Tên Miền Sang "Việt Nam Du Ký AR" — Không Làm Gãy Neon, GitHub, Vercel, Obsidian

> **Ngày:** 2026-12-17 · **Soạn:** Claude (Cowork) · **Mục sổ cái:** `RV-033`
> **Cập nhật:** Thầy duyệt đổi tên thư mục + repo + tên miền (mục 2).
> **Đã làm hôm nay:** bản đăng ký chuyển sang thư mục hồ sơ riêng `05_Du_An_Code_&_EdTech\Dự án HS Startup Viet_Nam_Du_Ky_AR\Ho_so_dang_ky\Mau_dang_ky_Viet_Nam_Du_Ky_AR.docx` (ngoài repo, có `README.md` chỉ đường). Không thư mục mã nguồn nào bị đổi tên.

---

## 1. Bản Đồ Phụ Thuộc Hiện Tại (Đã Kiểm Tra Trên Máy Thầy)

| Thành phần | Đang trỏ tới | Ai/cái gì dùng | Đổi tên thì sao |
|---|---|---|---|
| Thư mục mã nguồn OneDrive | `05_Du_An_Code_&_EdTech\Monopoly Việt` (không phải git repo) | Neon/Antigravity mở workspace ở đây; Claude được cấp quyền đúng đường dẫn này; Thầy chạy `node src/server/index.mjs` | Gãy: workspace Antigravity, quyền thư mục của Claude, đường dẫn tuyệt đối trong `AGENTS.md` dòng "Repo chính thức", `.agents/rules/system-rules.md` |
| `node_modules` | junction sang `D:\Dev_Cache\monopoly-viet\node_modules` (theo `CLAUDE.md`) | `npm test`, script | Junction trỏ đường dẫn tuyệt đối nên **không gãy** khi đổi tên thư mục cha |
| Bản sạch đẩy GitHub | `D:\Dev\monopoly-viet-3d` (git, remote `github.com/ArisuTsuberuku/monopoly-viet-3d`, nhánh `main`), `D:\Dev\monopoly-viet-3d-pages` (`gh-pages`) | Neon sao chép từ OneDrive sang rồi commit, push | Không phụ thuộc tên thư mục OneDrive; chỉ gãy nếu đổi tên chính thư mục `D:\Dev\…` mà Neon không biết |
| Repo GitHub **công khai** | `ArisuTsuberuku/monopoly-viet-3d` | Ai có link đều thấy; giám khảo có thể mở | Đổi tên trên GitHub: liên kết web và `git remote` cũ **được GitHub tự chuyển hướng**; nhưng **GitHub Pages đổi địa chỉ** (`…github.io/monopoly-viet-3d/` → địa chỉ mới, địa chỉ cũ không tự chuyển) |
| Vercel | dự án `motvongvietnam`, `https://motvongvietnam.vercel.app/` | Bản online chính | Tên miền gắn với dự án Vercel, không gắn tên repo; thêm tên miền mới được, giữ tên cũ chuyển hướng |
| Obsidian | `Obsidian Vault\30-projects\20-Monopoly-Viet-3D\`, ghi chú `Monopoly-Viet-…` | `tools/sync_vault.py` (đọc đường dẫn tương đối trong repo) | Đổi tên thư mục repo **không ảnh hưởng**. Đổi tên ghi chú Obsidian sẽ làm gãy wikilink → **không đổi** |
| Tên gói | `package.json` `name: "3d-vietnamese-monopoly"` | npm, lockfile | Đổi trong `RV-029`, chạy lại `npm install` |

## 2. Quyết Định Của Thầy (17/12/2026, sau khi xem bản đồ phụ thuộc)

**Đổi cả tên công khai lẫn thư mục dự án.** Thư mục mới: `05_Du_An_Code_&_EdTech\Viet_Nam_Du_Ky_AR` (không dấu). Thư mục `D:\Dev\monopoly-viet-3d` → `D:\Dev\viet-nam-du-ky-ar`. Repo GitHub → `viet-nam-du-ky-ar`. **Giữ nguyên** thư mục và tên ghi chú Obsidian (chỉ đổi `project_label`). Neon làm theo [`PROMPT-NEON-phien-tiep-theo.md`](PROMPT-NEON-phien-tiep-theo.md) bản 2: Neon sửa sẵn đường dẫn và viết script `tools/doi_ten_thu_muc_du_an.ps1`; **Thầy chạy script sau khi đóng Antigravity** (không đổi tên thư mục đang mở).

## 2b. Khuyến Nghị Ban Đầu (giữ để tham khảo)

1. **Đổi những gì người ngoài nhìn thấy:** repo GitHub công khai, GitHub Pages, tên miền Vercel, README, `package.json`. Tên "monopoly" trong repo công khai là điểm giám khảo thấy ngay.
2. **Giữ nguyên tên nội bộ:** thư mục OneDrive `Monopoly Việt`, thư mục `D:\Dev\…`, thư mục và tên ghi chú Obsidian. Không ai bên ngoài thấy các tên này, việc đổi gây rủi ro gãy công cụ mà không thêm giá trị cho hồ sơ. Tiêu đề hiển thị trong Obsidian đã đổi sang "Việt Nam Du Ký AR" ở các ghi chú khởi nghiệp.
3. Cân nhắc **chuyển repo sang riêng tư** (repo đang chứa ảnh Canva). Lưu ý: GitHub Pages trên repo riêng tư cần gói trả phí; nếu chuyển riêng tư thì dùng Vercel làm bản online duy nhất.

## 3. Trình Tự Thực Hiện An Toàn (Sau Phiên Sửa Một Lượt Của Neon)

**Điều kiện:** Neon đã xong phiên theo `PROMPT-NEON-phien-tiep-theo.md` và không có phiên nào đang chạy.

1. **Vercel:** thêm tên miền `vietnamduky.vercel.app` (nếu còn trống) vào dự án hiện có; đặt `motvongvietnam.vercel.app` chuyển hướng sang tên mới. Có thể đổi tên dự án Vercel; tên miền cũ vẫn giữ được.
2. **GitHub:** Settings → đổi tên repo `monopoly-viet-3d` → `viet-nam-du-ky-ar`. Sau đó:
   - Trong `D:\Dev\monopoly-viet-3d` và `D:\Dev\monopoly-viet-3d-pages`: `git remote set-url origin https://github.com/ArisuTsuberuku/viet-nam-du-ky-ar.git` (không bắt buộc vì có chuyển hướng, nhưng nên làm cho rõ).
   - Cập nhật `README.md` (link GitHub Pages mới), `render.yaml` (`name`), liên kết trong `TIEN_TRINH.md` phần đang dùng.
   - Kiểm tra Vercel vẫn nhận commit mới (Vercel theo dõi repo theo ID nên thường tự theo tên mới).
   - Mở link Pages mới, 0 lỗi console.
3. **Giữ nguyên** thư mục `D:\Dev\monopoly-viet-3d`. Nếu muốn đổi, ghi đường dẫn mới vào `AGENTS.md` và `TIEN_TRINH.md` trong cùng lần để Neon biết.
4. **Chỉ khi Thầy vẫn muốn đổi thư mục OneDrive** `Monopoly Việt`:
   - Đóng Antigravity, VS Code, server Node đang chạy, Obsidian; tạm dừng đồng bộ OneDrive.
   - Đổi tên thư mục (ví dụ `Viet_Nam_Du_Ky_AR_Code`), bật lại OneDrive, chờ đồng bộ xong.
   - Kiểm tra `node_modules` vẫn là junction tới `D:\Dev_Cache\monopoly-viet\node_modules`.
   - Sửa đường dẫn tuyệt đối trong `AGENTS.md`, `.agents/rules/system-rules.md`, `CLAUDE.md` (nếu có).
   - Mở lại workspace Antigravity ở đường dẫn mới; trong dự án Claude, cấp lại quyền thư mục mới (thư mục cũ hết tác dụng).
   - Chạy `npm test`, `python tools/sync_vault.py --check`, mở `http://localhost:3001` để xác nhận.

## 4. Tiêu Chí Xong
- Link công khai (GitHub, Pages, Vercel) không còn chữ "monopoly"; link cũ của Vercel vẫn mở được.
- Neon chạy phiên kế tiếp bình thường; `npm test` PASS; `sync_vault.py --check` 100 % khớp.
- Bản đăng ký và hồ sơ cá nhân chỉ nằm trong `Dự án HS Startup Viet_Nam_Du_Ky_AR\Ho_so_dang_ky\`.
