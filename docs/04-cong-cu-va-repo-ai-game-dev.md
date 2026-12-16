# Kho Công Cụ, MCP & Repo Hướng Dẫn AI Agent Làm Game 3D Tối Ưu Nhất (2025–2026)

> Tài liệu này tổng hợp **bộ công cụ & repo chuẩn công nghiệp** giúp **Antigravity** và **Claude Code** lập trình Three.js/R3F chuẩn xác, điều khiển Blender tự động và nén tài nguyên 3D đạt 60 FPS trên Web & Mobile/Tablet.
> Có sẵn script tải tự động tại: `tools/fetch_agent_skills.ps1`.

---

## 1. Bảng Xếp Hạng Các Repo GitHub Tối Ưu Nhất Cần Tải Về Cho Agent

| # | Tên Repo / Công cụ | Link GitHub | Vai trò cốt lõi cho dự án Monopoly Việt 3D | Khuyến nghị tích hợp |
|---|---|---|---|---|
| **1** | **`emalorenzo/three-agent-skills`** | `https://github.com/emalorenzo/three-agent-skills` | Bộ quy tắc chuyên sâu cho AI Agent khi viết **Three.js + React Three Fiber (R3F) + Drei + Zustand**. Ngăn chặn triệt để lỗi rò rỉ VRAM (quên `.dispose()`), lỗi re-render trong `useFrame`, và hướng dẫn chuẩn `InstancedMesh`. | **BẮT BUỘC TẢI** vào `.agents/external-skills/three-agent-skills` |
| **2** | **`CloudAI-X/threejs-skills`** | `https://github.com/CloudAI-X/threejs-skills` | Cập nhật API **Three.js đời mới (r170–r185+)**, hệ màu `SRGBColorSpace`, PBR Lighting, Post-processing, KTX2Loader & MeshoptDecoder. Giúp AI không bị "ảo giác" viết cú pháp Three.js cũ đã bỏ. | **BẮT BUỘC TẢI** vào `.agents/external-skills/threejs-skills` |
| **3** | **`ahujasid/blender-mcp`** | `https://github.com/ahujasid/blender-mcp` | **Blender Model Context Protocol (MCP)**: Kết nối trực tiếp Claude Code / Antigravity vào phiên Blender đang mở qua Socket. Agent có thể dựng khối, chạy thuật toán `Weighted Normals`, Bake Normal Map và **tự chụp ảnh Viewport 3D để nhìn kiểm tra mô hình** trước khi xuất `.glb`! | **RẤT KHUYẾN NGHỊ** khi dựng 34 danh thắng ở GĐ-3 & GĐ-5 |
| **4** | **`Donchitos/Claude-Code-Game-Studios`** *(Đã có sẵn trên máy thầy!)* | Nằm sẵn tại: `..\Monopoly\Claude-Code-Game-Studios-main` | Hệ thống tổ chức Studio làm game 49 Agents / 73 Skills. **Lưu ý quan trọng:** Không nạp cả 49 agent (vì có nhiều phần Godot/Unreal gây tốn token); chỉ trích lọc **6 module tinh hoa**: `game-designer`, `economy-designer`, `technical-artist`, `/art-bible`, `/balance-check`, `/perf-profile`. | **TRÍCH LỌC TỪ BẢN CÓ SẴN** qua script `fetch_agent_skills.ps1` |
| **5** | **`heagandev/threejs-agent-starter`** & **`instructa/viber3d`** | `https://github.com/heagandev/threejs-agent-starter` · `https://github.com/instructa/viber3d` | Hai repo mẫu (Reference Architecture) thiết kế riêng cho AI Agent làm game 3D trên trình duyệt: cách tổ chức thư mục tách bạch Pure State / Network / 3D Scene / HUD để Agent đọc hiểu toàn cục nhanh nhất. | Tải làm **Repo Tham Chiếu** trong `.agents/external-skills/` |
| **6** | **`zhuyansen/awesome-3d-skills`** | `https://github.com/zhuyansen/awesome-3d-skills` | Danh bạ tổng hợp đã được chấm điểm an toàn bảo mật của toàn bộ các MCP Server & Agent Skills ngành 3D / Blender / WebGL. | Tra cứu mở rộng khi cần thêm skill VFX / Shader |

---

## 2. Bộ Công Cụ CLI Hậu Kỳ 3D & Tự Kiểm Thử (Agent Toolchain)

Để Agent tự xuất mô hình từ Blender, nén chuẩn Mobile và tự kiểm tra chất lượng không cần thầy làm thủ công:

1. **`gltfpack` (thuộc `meshoptimizer` của Arseny Kapoulkine)**:
   - Nén hình học chuẩn `EXT_meshopt_compression` (giải mã trên điện thoại nhanh gấp 3–5 lần Draco), tối ưu bộ đệm đỉnh GPU và sinh tự động `LOD1`.
2. **`@gltf-transform/cli` & `@gltf-transform/core` (của Don McCurdy)**:
   - Bộ thư viện Node.js giúp viết script `scripts/build_assets.mjs` và `scripts/audit_glb.mjs` (đếm chính xác số tam giác, kiểm tra cấu trúc node `STAGE_1..3`, gộp texture, chuyển đổi KTX2/WebP).
3. **`KTX-Software` (`ktx` / `toktx` của Khronos Group)**:
   - Công cụ biên dịch texture sang định dạng nén GPU gốc `.ktx2` (`https://github.com/KhronosGroup/KTX-Software/releases`).
4. **`vitest` + `@playwright/test`**:
   - `vitest`: Chạy 100% unit tests cho `GameEngine` đồ thị đa nhánh và mô phỏng cân bằng Monte Carlo 10.000 ván trong `< 2 giây`.
   - `@playwright/test`: Cho phép Agent tự mở bàn cờ 3D headless, chụp ảnh màn hình từng góc camera và đọc thông số `renderer.info.render.calls` (Draw Calls) + FPS để đính kèm vào báo cáo Obsidian.

---

## 3. Hướng Dẫn Triển Khai Tải Về Trên Máy Thầy (Đã xử lý bẫy `&` & OneDrive)

### Bước 1: Chạy script tự động tải bộ Agent Skills 3D về dự án
Mở PowerShell tại thư mục gốc `Monopoly Việt` và chạy:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\fetch_agent_skills.ps1
```
*(Script này tự động tạo thư mục `.agents/external-skills/` đã được `.gitignore`, kéo `three-agent-skills`, `threejs-skills`, `threejs-agent-starter` về máy và trích xuất các template GDD/Balance/Art-Bible chọn lọc từ `..\Monopoly\Claude-Code-Game-Studios-main`).*

### Bước 2: Tạo Junction `node_modules` ra ngoài OneDrive & Cài đặt CLI 3D
> **Lưu ý đặc thù máy thầy:** Đường dẫn có ký tự `&` (`05_Du_An_Code_&_EdTech`) và cấu hình biến môi trường `omit=dev`, nên **luôn dùng `npm install --include=dev`** và đặt `node_modules` ở `D:\Dev_Cache` để OneDrive không phải đồng bộ hàng chục nghìn file nhỏ:

```powershell
# 1. Tạo thư mục cache ngoài OneDrive và nối junction (nếu chưa nối)
New-Item -ItemType Directory -Force -Path "D:\Dev_Cache\monopoly-viet\node_modules" | Out-Null
if (-not (Test-Path ".\node_modules")) {
    cmd /c mklink /J ".\node_modules" "D:\Dev_Cache\monopoly-viet\node_modules"
}

# 2. Cài đặt bộ công cụ nén 3D & kiểm thử cho Agent
npm install --include=dev --save-dev gltfpack @gltf-transform/cli @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions vitest @playwright/test
```

### Bước 3: (Tuỳ chọn mở rộng) Kích hoạt `blender-mcp` cho Blender
1. Tải file addon `addon.py` từ repo `https://github.com/ahujasid/blender-mcp`.
2. Mở Blender (`D:\Blender\blender.exe` trên `HOANGLINH-PC`) → `Edit > Preferences > Add-ons > Install from Disk` → chọn `addon.py` và bật **Blender MCP**.
3. Khai báo MCP server trong cấu hình MCP (`uvx blender-mcp`) khi tới GĐ-3 dựng danh thắng chi tiết. *(Song song đó, mọi mô hình chính thức của dự án vẫn phải lưu dưới dạng script tham số `scripts/blender/*.py` để tái tạo được 100% ở chế độ headless trên cả 2 máy).*
