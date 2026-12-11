param(
    [string]$Python = ""
)

$ErrorActionPreference = "Stop"
$proj = $PSScriptRoot
if (-not $Python) {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if (-not $cmd) { throw "找不到 Python，请用 -Python 指定 python.exe 路径。" }
    $Python = $cmd.Source
}

& $Python -m PyInstaller --version | Out-Null
if ($LASTEXITCODE -ne 0) { throw "当前 Python 没有安装 PyInstaller 6.x。" }

$base = (& $Python -c "import sys; print(sys.base_prefix)").Trim()
$tcl = Join-Path $base "tcl\tcl8.6"
$tk = Join-Path $base "tcl\tk8.6"
$icon = Join-Path $proj "app_icon.ico"
$manifest = Join-Path $proj "app.manifest"
$entry = Join-Path $proj "source\gk_timer.py"
if (-not (Test-Path $icon)) { throw "缺少 app_icon.ico" }
if (-not (Test-Path $manifest)) { throw "缺少 app.manifest（用于 Windows DPI 感知）" }
if (-not (Test-Path $tcl)) { throw "找不到 Tcl 运行时：$tcl" }
if (-not (Test-Path $tk)) { throw "找不到 Tk 运行时：$tk" }

$common = @(
    "--noconfirm", "--clean", "--windowed",
    "--name", "5ive的考公计时器",
    "--icon", $icon,
    "--manifest", $manifest,
    "--add-data", "$icon;.",
    "--add-data", "$tcl;tcl/tcl8.6",
    "--add-data", "$tk;tcl/tk8.6"
)

Write-Host "构建单文件版 ..."
& $Python -m PyInstaller @common --onefile `
    --distpath (Join-Path $proj "dist_v19") `
    --workpath (Join-Path $proj "build_v19") `
    --specpath (Join-Path $proj "build_v19") $entry
if ($LASTEXITCODE -ne 0) { throw "单文件版构建失败。" }

Write-Host "构建快速版（onedir）..."
& $Python -m PyInstaller @common --onedir `
    --distpath (Join-Path $proj "dist_fast_v19") `
    --workpath (Join-Path $proj "build_fast_v19") `
    --specpath (Join-Path $proj "build_fast_v19") $entry
if ($LASTEXITCODE -ne 0) { throw "快速版构建失败。" }

Write-Host "完成："
Write-Host "  单文件版：dist_v19\5ive的考公计时器.exe"
Write-Host "  快速版：  dist_fast_v19\5ive的考公计时器\5ive的考公计时器.exe"



