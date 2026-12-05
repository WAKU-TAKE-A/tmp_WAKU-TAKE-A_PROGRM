# publish_site.ps1 - Copy a finished build into the GitHub Pages repo (Windows)
#
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\publish_site.ps1 -PagesRepo C:\path\to\WAKU-TAKE-A.github.io
#
# What it does:
#   1. Copies hp_out\* (files and img\) over the Pages repo root
#   2. Deletes the legacy pages listed in legacy_delete.txt
#   3. Shows git status so a human can review before committing
#
# It NEVER commits or pushes. That stays a human action.

param(
    [Parameter(Mandatory = $true)]
    [string]$PagesRepo,
    [string]$BuildOut = ""
)

$ErrorActionPreference = "Stop"
$EtcDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoDir = Split-Path -Parent $EtcDir
if (-not $BuildOut) { $BuildOut = Join-Path $RepoDir "hp_out" }
if (-not (Test-Path (Join-Path $BuildOut "index.html"))) {
    throw "Build output not found: $BuildOut (run build_site.ps1 first)"
}
if (-not (Test-Path (Join-Path $PagesRepo ".git"))) {
    throw "Not a git repository: $PagesRepo"
}

# 1. Copy build output (root files + directories such as img\)
# Use robocopy to handle paths longer than Windows MAX_PATH (260 chars) without touching unrelated folders.
robocopy $BuildOut $PagesRepo /E /R:1 /W:1 /NFL /NDL /NJH /NJS
if ($LASTEXITCODE -ge 8) { throw "robocopy failed with exit code $LASTEXITCODE" }
Write-Host "Copied build output to $PagesRepo"

# 2. Delete legacy pages
$deleted = 0
foreach ($line in Get-Content (Join-Path $EtcDir "legacy_delete.txt")) {
    $name = $line.Trim()
    if (-not $name -or $name.StartsWith("#")) { continue }
    $target = Join-Path $PagesRepo $name
    if (Test-Path $target) {
        Remove-Item $target -Force
        $deleted++
        Write-Host "deleted: $name"
    }
}
Write-Host "Legacy pages deleted: $deleted"

# 3. Review
Push-Location $PagesRepo
git status --short
Pop-Location
Write-Host ""
Write-Host "Review the changes above, then commit and push yourself if they look right."
