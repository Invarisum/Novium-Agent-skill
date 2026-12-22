# Novium Agent Skill - one-line installer (Windows)
# Usage: powershell -ExecutionPolicy Bypass -File install.ps1
$ErrorActionPreference = "Stop"
$Repo = "https://github.com/Invarisum/Novium-Agent-skill.git"
$Dest = if ($env:NOVIUM_SKILL_HOME) { $env:NOVIUM_SKILL_HOME } else { Join-Path $HOME ".novium\agent-skill" }

if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "git required" }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { throw "node >=18 required" }

if (-not (Test-Path (Join-Path $Dest ".git"))) {
  git clone --depth 1 $Repo $Dest
}
Set-Location $Dest
git pull --ff-only 2>$null | Out-Null

node bin/install.mjs --all
Write-Host "Novium Agent Skill installed at $Dest"