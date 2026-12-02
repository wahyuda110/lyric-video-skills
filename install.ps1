# Install 3D Lyric Video Skills (Windows PowerShell)
# Supports: Claude Code, Gemini CLI, and Google Antigravity
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Styles = @("code-lyric-video", "polaroid-lyric-video", "ink-lyric-video")

Write-Host "[1/4] Installing Python dependencies & Chromium WebGL2..." -ForegroundColor Cyan
pip install -r "$RepoRoot\requirements.txt"
python -m playwright install chromium

Write-Host "[2/4] Installing for Google Antigravity (~/.gemini/config/plugins)..." -ForegroundColor Cyan
$AgyPlugins = Join-Path $HOME ".gemini\config\plugins"
New-Item -ItemType Directory -Force -Path $AgyPlugins | Out-Null
foreach ($S in $Styles) {
  Copy-Item "$RepoRoot\plugins\$S" "$AgyPlugins\$S" -Recurse -Force
}

Write-Host "[3/4] Installing for Claude Code (~/.claude/skills)..." -ForegroundColor Cyan
$ClaudeSkills = Join-Path $HOME ".claude\skills"
New-Item -ItemType Directory -Force -Path $ClaudeSkills | Out-Null
foreach ($S in $Styles) {
  Copy-Item "$RepoRoot\skills\$S" "$ClaudeSkills\$S" -Recurse -Force
}

Write-Host "[4/4] Installing for Gemini CLI (~/.gemini/skills & ~/.agents/skills)..." -ForegroundColor Cyan
foreach ($Target in @((Join-Path $HOME ".gemini\skills"), (Join-Path $HOME ".agents\skills"))) {
  New-Item -ItemType Directory -Force -Path $Target | Out-Null
  foreach ($S in $Styles) {
    Copy-Item "$RepoRoot\skills\$S" "$Target\$S" -Recurse -Force
  }
}

Write-Host "`nInstalled Coding, Polaroid, and Ink styles for Claude Code, Gemini CLI, and Google Antigravity!" -ForegroundColor Green
Write-Host "  /code-lyric-video https://youtu.be/<video-id>"
Write-Host "  /polaroid-lyric-video https://youtu.be/<video-id>"
Write-Host "  /ink-lyric-video https://youtu.be/<video-id>"
