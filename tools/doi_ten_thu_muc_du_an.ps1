<#
.SYNOPSIS
  Đổi tên thư mục dự án trên OneDrive từ "Monopoly Việt" sang "Viet_Nam_Du_Ky_AR"
  SAU khi đã đóng Antigravity / VS Code / tiến trình Node đang mở trong thư mục.

.DESCRIPTION
  - Dùng -LiteralPath ở mọi lệnh (vì đường dẫn có ký tự '&' và dấu tiếng Việt).
  - Không dùng -Force khi đổi tên thư mục.
  - Hỗ trợ -DryRun để kiểm tra an toàn trước mà KHÔNG đổi tên thật.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File "tools\doi_ten_thu_muc_du_an.ps1" -DryRun
  powershell -ExecutionPolicy Bypass -File "tools\doi_ten_thu_muc_du_an.ps1"
#>
[CmdletBinding()]
param(
  [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

$ParentDir  = "D:\OneDrive\Công việc\04_Kho_Tai_Nguyen_Chung\05_Du_An_Code_&_EdTech"
$OldName    = "Monopoly Việt"
$NewName    = "Viet_Nam_Du_Ky_AR"
$OldPath    = Join-Path $ParentDir $OldName
$NewPath    = Join-Path $ParentDir $NewName

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " CHUYỂN THƯ MỤC DỰ ÁN: $OldName -> $NewName" -ForegroundColor Cyan
if ($DryRun) {
  Write-Host " CHẾ ĐỘ: -DryRun (CHỈ KIỂM TRA, KHÔNG ĐỔI TÊN THẬT)" -ForegroundColor Yellow
}
Write-Host "============================================================" -ForegroundColor Cyan

# 1. Kiểm tra thư mục nguồn / đích
if (-not (Test-Path -LiteralPath $ParentDir)) {
  Write-Error "FAIL: Không tìm thấy thư mục cha: $ParentDir"
  exit 1
}

$alreadyRenamed = $false
if (Test-Path -LiteralPath $NewPath) {
  Write-Error "FAIL: Thư mục đích đã tồn tại: $NewPath"
  exit 1
}
if (-not (Test-Path -LiteralPath $OldPath)) {
  Write-Error "FAIL: Không tìm thấy thư mục nguồn: $OldPath"
  exit 1
}
Write-Host "[OK] Nguồn tồn tại & Đích chưa tồn tại." -ForegroundColor Green

# 2. Kiểm tra tiến trình có thể đang giữ khóa thư mục
$lockPatterns = @('Monopoly Việt', 'Viet_Nam_Du_Ky_AR')
$blockingProcs = @()
try {
  $procs = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue
  foreach ($p in $procs) {
    if ($p.ProcessId -eq $PID) { continue }
    $cmd = [string]$p.CommandLine
    $pname = [string]$p.Name
    $hitsPath = $false
    foreach ($pat in $lockPatterns) {
      if ($cmd -like "*$pat*") { $hitsPath = $true; break }
    }
    $isIdeOrNode = $pname -match '^(Antigravity|Code|node|python|python3)(\.exe)?$'
    if ($hitsPath -and $isIdeOrNode) {
      $blockingProcs += [PSCustomObject]@{
        PID = $p.ProcessId
        Name = $pname
        CommandLine = if ($cmd.Length -gt 110) { $cmd.Substring(0, 110) + '...' } else { $cmd }
      }
    }
  }
} catch {
  Write-Warning "Không quét được toàn bộ CommandLine tiến trình: $($_.Exception.Message)"
}

# Kiểm tra thêm tiến trình Antigravity / node nói chung đang chạy
$antigravityRunning = @(Get-Process -Name 'Antigravity' -ErrorAction SilentlyContinue)
if ($antigravityRunning.Count -gt 0) {
  Write-Host "[CẢNH BÁO] Phát hiện $($antigravityRunning.Count) tiến trình Antigravity.exe đang chạy." -ForegroundColor Yellow
}

if ($blockingProcs.Count -gt 0 -or ($antigravityRunning.Count -gt 0 -and -not $DryRun)) {
  Write-Host "[CHÚ Ý] Có tiến trình có thể đang giữ tệp trong thư mục:" -ForegroundColor Yellow
  $blockingProcs | Format-Table -AutoSize | Out-String | Write-Host
  if (-not $DryRun) {
    Write-Error "FAIL: Vui lòng đóng hoàn toàn Antigravity, VS Code và các tiến trình node.exe rồi chạy lại script."
    exit 2
  } else {
    Write-Host "[DryRun] Bỏ qua chặn tiến trình để tiếp tục mô phỏng các bước kiểm tra." -ForegroundColor DarkYellow
  }
} else {
  Write-Host "[OK] Không phát hiện tiến trình node.exe / Antigravity giữ đường dẫn thư mục." -ForegroundColor Green
}

# 3. Nhắc tạm dừng đồng bộ OneDrive
if ($DryRun) {
  Write-Host "[DryRun] Bước nhắc tạm dừng OneDrive trước khi đổi tên (bỏ qua Read-Host trong -DryRun)." -ForegroundColor DarkYellow
} else {
  Write-Host ""
  Write-Host "HƯỚNG DẪN AN TOÀN ONEDRIVE:" -ForegroundColor Yellow
  Write-Host "  1) Bấm biểu tượng OneDrive ở khay hệ thống -> Cài đặt -> Tạm dừng đồng bộ (2 giờ)."
  Write-Host "  2) Đảm bảo mọi cửa sổ Explorer mở trong '$OldName' đã đóng."
  $ans = Read-Host "Gõ 'YES' để xác nhận đã tạm dừng OneDrive và thực hiện đổi tên"
  if ($ans -ne 'YES') {
    Write-Host "Đã hủy thao tác theo lựa chọn của Thầy." -ForegroundColor Yellow
    exit 3
  }
}

# 4. Đổi tên thư mục (KHÔNG dùng -Force)
if ($DryRun) {
  Write-Host "[DryRun] Mô phỏng: Rename-Item -LiteralPath `"$OldPath`" -NewName `"$NewName`"" -ForegroundColor DarkYellow
  $ActiveRoot = $OldPath
} else {
  Write-Host "Đang đổi tên: '$OldPath' -> '$NewName' ..." -ForegroundColor Cyan
  Rename-Item -LiteralPath $OldPath -NewName $NewName
  if (-not (Test-Path -LiteralPath $NewPath)) {
    Write-Error "FAIL: Không thấy thư mục mới sau khi Rename-Item: $NewPath"
    exit 4
  }
  $ActiveRoot = $NewPath
  Write-Host "[OK] Đổi tên thành công sang: $NewPath" -ForegroundColor Green
}

# 5. Kiểm tra node_modules (reparse point / junction hoặc thư mục thường)
$nmPath = Join-Path $ActiveRoot "node_modules"
if (Test-Path -LiteralPath $nmPath) {
  $nmItem = Get-Item -LiteralPath $nmPath -Force
  $isReparse = ($nmItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0
  if ($isReparse) {
    $target = $nmItem.Target
    Write-Host "[INFO] node_modules là reparse point/junction -> Target: $target" -ForegroundColor Cyan
    if ($target -and -not (Test-Path -LiteralPath $target)) {
      Write-Warning "Target junction của node_modules không tồn tại: $target"
      if (-not $DryRun) {
        Write-Host "Đang gỡ junction hỏng bằng cmd /c rmdir (không đụng nội dung ngoài)..." -ForegroundColor Yellow
        cmd /c rmdir "$nmPath"
      }
    }
  } else {
    Write-Host "[OK] node_modules là thư mục cục bộ bình thường." -ForegroundColor Green
  }
} else {
  Write-Host "[CẢNH BÁO] Chưa có node_modules trong '$ActiveRoot'." -ForegroundColor Yellow
}

# 6. Chạy npm test & python tools/sync_vault.py --check
Push-Location -LiteralPath $ActiveRoot
$npmStatus = "FAIL"
$vaultStatus = "FAIL"
try {
  Write-Host ""
  Write-Host ">>> Chạy kiểm thử: npm test" -ForegroundColor Cyan
  & npm test
  if ($LASTEXITCODE -ne 0) {
    if (-not $DryRun) {
      Write-Warning "npm test thất bại lần 1 — thử khôi phục bằng 'npm install --include=dev'..."
      & npm install --include=dev
      if ($LASTEXITCODE -eq 0) {
        & npm test
      }
    }
  }
  if ($LASTEXITCODE -eq 0) {
    $npmStatus = "PASS"
  }

  Write-Host ""
  Write-Host ">>> Kiểm tra đồng bộ Obsidian Vault: python tools/sync_vault.py --check" -ForegroundColor Cyan
  & python tools/sync_vault.py --check
  if ($LASTEXITCODE -eq 0) {
    $vaultStatus = "PASS"
  } elseif (-not $DryRun) {
    Write-Host "Thử đồng bộ lại bằng 'python tools/sync_vault.py'..." -ForegroundColor Yellow
    & python tools/sync_vault.py
    & python tools/sync_vault.py --check
    if ($LASTEXITCODE -eq 0) {
      $vaultStatus = "PASS"
    }
  }
} finally {
  Pop-Location
}

Write-Host ""
Write-Host "================ KẾT QUẢ KIỂM TRA ================" -ForegroundColor Cyan
Write-Host ("  npm test                  : {0}" -f $npmStatus) -ForegroundColor $(if ($npmStatus -eq 'PASS') { 'Green' } else { 'Red' })
Write-Host ("  sync_vault.py --check     : {0}" -f $vaultStatus) -ForegroundColor $(if ($vaultStatus -eq 'PASS') { 'Green' } else { 'Red' })
if ($DryRun) {
  Write-Host "  Trạng thái thư mục        : CHƯA ĐỔI (DryRun)" -ForegroundColor Yellow
} else {
  Write-Host "  Thư mục hiện tại          : $NewPath" -ForegroundColor Green
}
Write-Host "==================================================" -ForegroundColor Cyan

Write-Host ""
Write-Host "VIỆC TIẾP THEO CHO THẦY:" -ForegroundColor Cyan
Write-Host "  1) Bật lại đồng bộ OneDrive (nếu đã tạm dừng)."
Write-Host "  2) Mở lại Antigravity tại thư mục mới:"
Write-Host "     $NewPath"
Write-Host "  3) Trong dự án Claude (Cowork / Claude Code), cấp lại quyền đọc/ghi cho thư mục mới '$NewPath'."

if ($npmStatus -ne 'PASS' -or $vaultStatus -ne 'PASS') {
  exit 5
}
exit 0
