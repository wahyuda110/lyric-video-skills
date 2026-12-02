# Install 3D Lyric Video Skills (Windows PowerShell)
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "[1/3] Installing Python dependencies..." -ForegroundColor Cyan
pip install -r "$RepoRoot\requirements.txt"
python -m playwright install chromium

Write-Host "[2/3] Installing plugins for Google Antigravity (~/.gemini/config/plugins)..." -ForegroundColor Cyan
$AgyPlugins = Join-Path $HOME ".gemini\config\plugins"
New-Item -ItemType Directory -Force -Path $AgyPlugins | Out-Null
Copy-Item "$RepoRoot\plugins\code-lyric-video" "$AgyPlugins\code-lyric-video" -Recurse -Force
Copy-Item "$RepoRoot\plugins\polaroid-lyric-video" "$AgyPlugins\polaroid-lyric-video" -Recurse -Force

Write-Host "[3/3] Installing cross-agent skills (~/.agents/skills & ~/.claude/skills)..." -ForegroundColor Cyan
foreach ($Target in @((Join-Path $HOME ".agents\skills"), (Join-Path $HOME ".claude\skills"))) {
  New-Item -ItemType Directory -Force -Path $Target | Out-Null
  Copy-Item "$RepoRoot\skills\code-lyric-video" "$Target\code-lyric-video" -Recurse -Force
  Copy-Item "$RepoRoot\skills\polaroid-lyric-video" "$Target\polaroid-lyric-video" -Recurse -Force
}

Write-Host "`nDone! Try running in your AI agent:" -ForegroundColor Green
Write-Host "  /code-lyric-video https://youtu.be/<video-id>"
Write-Host "  /polaroid-lyric-video https://youtu.be/<video-id>"
