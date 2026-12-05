# build_site.ps1 - One-shot build for WAKU-TAKE-A PROGRAM (Windows)
#
# Usage (from anywhere):
#   powershell -ExecutionPolicy Bypass -File .\build_site.ps1
#   powershell -ExecutionPolicy Bypass -File .\build_site.ps1 -Out D:\hp_out -Reference D:\path\to\current-site
#
# What it does:
#   1. Checks Node.js and Python are available
#   2. Installs TiddlyWiki (npm) into this folder on first run
#   3. Runs build_site.py: source wiki -> static build -> post-processing
#      (GA4 on all pages, AdSense, title conversion) -> output folder
#
# The output folder is a complete site. Publishing (copying to the
# GitHub Pages repository, deleting legacy pages) is a separate step.

param(
    [string]$Out = "",
    [string]$Reference = ""
)

$ErrorActionPreference = "Stop"
$EtcDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoDir = Split-Path -Parent $EtcDir
$Source = Join-Path $RepoDir "index_base.html"

if (-not $Out) { $Out = Join-Path $RepoDir "hp_out" }

# 1. Tool checks
foreach ($cmd in @("node", "python")) {
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
        throw "$cmd not found. Install it and add to PATH first."
    }
}
Write-Host "node: $(node --version)"
Write-Host "python: $(python --version)"

# 2. TiddlyWiki install (first run only)
$TwJs = Join-Path $EtcDir "node_modules\tiddlywiki\tiddlywiki.js"
if (-not (Test-Path $TwJs)) {
    Write-Host "Installing tiddlywiki (first run only)..."
    Push-Location $EtcDir
    npm install
    Pop-Location
}
if (-not (Test-Path $TwJs)) { throw "tiddlywiki.js not found after npm install." }

# 3. Build
$argsList = @(
    (Join-Path $EtcDir "build_site.py"),
    "--source", $Source,
    "--out", $Out,
    "--tw", $TwJs,
    "--work", (Join-Path $EtcDir ".build_work"),
    "--assets-from", $RepoDir
)
if ($Reference) { $argsList += @("--reference", $Reference) }

python @argsList
if ($LASTEXITCODE -ne 0) { throw "build_site.py failed." }

Write-Host ""
Write-Host "Done. Output: $Out"
