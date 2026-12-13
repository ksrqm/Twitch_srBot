# Builds dist\Wabbitio (PyInstaller, with VLC) and dist\Wabbitio-Setup-<version>.exe (Inno Setup).
# Local: powershell -File packaging\build.ps1      CI: .github/workflows/release.yml
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

$version = (Select-String -Path bot_files\version.py -Pattern '__version__\s*=\s*"([^"]+)"').Matches[0].Groups[1].Value
Write-Host "Building version $version"

python packaging\fetch_vlc.py
if ($LASTEXITCODE -ne 0) { throw "fetch_vlc failed" }

pyinstaller --noconfirm --clean --windowed --name Wabbitio `
    --icon "resources\Icons\ICO\Wabbitio ICON.ico" `
    --add-data "resources\Icons;resources\Icons" `
    --add-data "bot_files\SongRequest\widget\index.html;bot_files\SongRequest\widget" `
    gui_main.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }

Copy-Item -Recurse -Force packaging\vlc dist\Wabbitio\vlc

$iscc = (Get-Command ISCC.exe -ErrorAction SilentlyContinue).Source
if (-not $iscc) {
    $candidates = @(
        "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
        "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
    )
    $iscc = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $iscc) { throw "Inno Setup not found. Install it: winget install JRSoftware.InnoSetup" }

& $iscc "/DAppVersion=$version" packaging\installer.iss
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed" }

$setup = "dist\Wabbitio-Setup-$version.exe"
$hash = (Get-FileHash $setup -Algorithm SHA256).Hash.ToLower()
"$hash  Wabbitio-Setup-$version.exe" | Set-Content -Encoding ascii "$setup.sha256"
Write-Host "Done: $setup"
