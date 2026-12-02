#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[1/3] Installing Python dependencies..."
pip install -r "$REPO_ROOT/requirements.txt"
python3 -m playwright install chromium

echo "[2/3] Installing plugins for Google Antigravity (~/.gemini/config/plugins)..."
mkdir -p "$HOME/.gemini/config/plugins"
cp -R "$REPO_ROOT/plugins/code-lyric-video" "$HOME/.gemini/config/plugins/"
cp -R "$REPO_ROOT/plugins/polaroid-lyric-video" "$HOME/.gemini/config/plugins/"

echo "[3/3] Installing cross-agent skills (~/.agents/skills & ~/.claude/skills)..."
mkdir -p "$HOME/.agents/skills" "$HOME/.claude/skills"
cp -R "$REPO_ROOT/skills/code-lyric-video" "$HOME/.agents/skills/"
cp -R "$REPO_ROOT/skills/polaroid-lyric-video" "$HOME/.agents/skills/"
cp -R "$REPO_ROOT/skills/code-lyric-video" "$HOME/.claude/skills/"
cp -R "$REPO_ROOT/skills/polaroid-lyric-video" "$HOME/.claude/skills/"

echo ""
echo "Done! Try running in your AI agent:"
echo "  /code-lyric-video https://youtu.be/<video-id>"
echo "  /polaroid-lyric-video https://youtu.be/<video-id>"
