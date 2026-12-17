# update.ps1 - rebuild the profile graphics and (with -Apply) upload them to GitHub.
#
# Run from anywhere, one line at a time in PowerShell:
#   cd C:\GitHub\r-praveen0612
#   powershell -ExecutionPolicy Bypass -File tools\update.ps1
#       -> PREVIEW: downloads the latest copy from GitHub, rebuilds assets\*.svg
#          from tools\profile_config.json and lists what changed. Nothing is uploaded.
#   powershell -ExecutionPolicy Bypass -File tools\update.ps1 -Apply -Message "Timeline: add 2027 entry"
#       -> same, then saves a commit and pushes it to GitHub.
#
# Needs: Git for Windows and Python 3 (either the "py" launcher or "python").

param(
    [switch]$Apply,
    [string]$Message = ""
)

$ErrorActionPreference = "Continue"
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
Write-Host "Repository folder: $repo"

# 1. Find Python 3 (the Microsoft Store "python" shortcut is skipped if it is not real Python)
$pyExe = $null; $pyArgs = @()
if (Get-Command py -ErrorAction SilentlyContinue) {
    $v = (& py -3 --version) 2>&1
    if ("$v" -like "Python 3*") { $pyExe = "py"; $pyArgs = @("-3") }
}
if (-not $pyExe -and (Get-Command python -ErrorAction SilentlyContinue)) {
    $v = (& python --version) 2>&1
    if ("$v" -like "Python 3*") { $pyExe = "python" }
}
if (-not $pyExe) {
    Write-Host "STOP: Python 3 not found. Install it from python.org (tick 'Add python.exe to PATH'), then run again." -ForegroundColor Red
    exit 1
}
Write-Host "Python found: $v"

# 2. Get the latest copy from GitHub (in case something was edited on github.com)
git pull --ff-only
if ($LASTEXITCODE -ne 0) {
    Write-Host "STOP: git pull failed. Usually this means a file was changed both here and on github.com." -ForegroundColor Red
    Write-Host "Run 'git status' and see HOW_TO_UPDATE.md, section 'If something goes wrong'."
    exit 1
}

# 3. Rebuild the graphics
& $pyExe @pyArgs tools\build_profile.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "STOP: the settings file has an error (see the ERROR lines above). Nothing was uploaded." -ForegroundColor Red
    exit 1
}

# 4. Show what changed
Write-Host ""
Write-Host "Changed files (M = modified, ?? = new, D = deleted):"
$changes = git status --short
if (-not $changes) {
    Write-Host "  none - GitHub already has this version. Nothing to do."
    exit 0
}
$changes | ForEach-Object { Write-Host "  $_" }

if (-not $Apply) {
    Write-Host ""
    Write-Host "PREVIEW ONLY - nothing uploaded." -ForegroundColor Yellow
    Write-Host "Look at the result: open the files in assets\ in your browser (drag one into a Chrome tab),"
    Write-Host "or open README.md in VS Code and press Ctrl+Shift+V."
    Write-Host "To upload, run:"
    Write-Host '  powershell -ExecutionPolicy Bypass -File tools\update.ps1 -Apply -Message "short description"'
    exit 0
}

# 5. Commit and push
if (-not $Message) { $Message = Read-Host "Short description of this change" }
if (-not $Message) { $Message = "Update profile" }
git add -A
git commit -m $Message
if ($LASTEXITCODE -ne 0) { Write-Host "STOP: commit failed." -ForegroundColor Red; exit 1 }
git push
if ($LASTEXITCODE -ne 0) { Write-Host "STOP: push failed. Check the internet connection and run 'git push' again." -ForegroundColor Red; exit 1 }
Write-Host ""
Write-Host "DONE. Check https://github.com/r-praveen0612 (refresh; images can take 1-5 minutes to update)." -ForegroundColor Green
