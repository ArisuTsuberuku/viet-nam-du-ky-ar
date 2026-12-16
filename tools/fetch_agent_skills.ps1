<#
.SYNOPSIS
    Tải và cập nhật bộ AI Agent 3D Game Dev Skills tối ưu nhất vào D:\Dev_Cache\monopoly-viet\external-skills
    (nằm ngoài OneDrive để không làm nghẽn đồng bộ đám mây) và nối Junction vào .agents\external-skills.
    Đồng thời trích lọc các agent thiết kế cốt lõi từ Claude-Code-Game-Studios sẵn có trên máy.
#>

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$JunctionPath = Join-Path $RepoRoot ".agents\external-skills"

if (Test-Path "D:\") {
    $CacheDir = "D:\Dev_Cache\monopoly-viet\external-skills"
} else {
    $CacheDir = Join-Path $env:LOCALAPPDATA "Dev_Cache\monopoly-viet\external-skills"
}

if (-not (Test-Path $CacheDir)) {
    New-Item -ItemType Directory -Path $CacheDir | Out-Null
}

# Tạo Junction .agents\external-skills -> $CacheDir (nếu chưa có)
if (-not (Test-Path $JunctionPath)) {
    $AgentsDir = Join-Path $RepoRoot ".agents"
    if (-not (Test-Path $AgentsDir)) {
        New-Item -ItemType Directory -Path $AgentsDir | Out-Null
    }
    cmd /c mklink /J "$JunctionPath" "$CacheDir" | Out-Null
    Write-Host "[Junction] Đã nối $JunctionPath -> $CacheDir (ngoài OneDrive)" -ForegroundColor Magenta
}

$Repos = @(
    @{ Name = "three-agent-skills";    Url = "https://github.com/emalorenzo/three-agent-skills.git" },
    @{ Name = "threejs-skills";        Url = "https://github.com/CloudAI-X/threejs-skills.git" },
    @{ Name = "threejs-agent-starter"; Url = "https://github.com/heagandev/threejs-agent-starter.git" },
    @{ Name = "blender-mcp";           Url = "https://github.com/ahujasid/blender-mcp.git" }
)

foreach ($r in $Repos) {
    $Dest = Join-Path $CacheDir $r.Name
    if (Test-Path (Join-Path $Dest ".git")) {
        Write-Host "[Cập nhật] $($r.Name)..." -ForegroundColor Cyan
        git -C $Dest pull --ff-only
    } else {
        Write-Host "[Tải mới] $($r.Name) từ $($r.Url)..." -ForegroundColor Green
        git clone --depth 1 $r.Url $Dest
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "Không thể git clone $($r.Name) từ môi trường hiện tại (nếu chạy trong AI Sandbox Proxy bị chặn chứng chỉ schannel, thầy hãy chạy lệnh này trực tiếp trong Windows PowerShell ngoài Sandbox)."
        }
    }
}

# Trích lọc bộ skill cốt lõi từ Claude-Code-Game-Studios-main nếu có sẵn ở thư mục Monopoly kế bên
$CcgsSource = Join-Path (Split-Path -Parent $RepoRoot) "Monopoly\Claude-Code-Game-Studios-main"
$CcgsDest   = Join-Path $CacheDir "ccgs-selected"

if (Test-Path $CcgsSource) {
    Write-Host "[Trích lọc] Lấy các agent chọn lọc từ Claude-Code-Game-Studios-main..." -ForegroundColor Yellow
    if (-not (Test-Path $CcgsDest)) {
        New-Item -ItemType Directory -Path $CcgsDest | Out-Null
    }
    $SelectedAgents = @("game-designer.md", "economy-designer.md", "technical-artist.md", "systems-designer.md", "performance-analyst.md", "qa-lead.md")
    foreach ($a in $SelectedAgents) {
        $SrcFile = Join-Path $CcgsSource ".claude\agents\$a"
        $DstFile = Join-Path $CcgsDest $a
        if ((Test-Path $SrcFile) -and (-not (Test-Path $DstFile))) {
            Copy-Item -Path $SrcFile -Destination $DstFile
        }
    }
}

Write-Host "`nHoàn tất! Bộ skill 3D cho Agent đã sẵn sàng tại: $JunctionPath (-> $CacheDir)" -ForegroundColor Green
