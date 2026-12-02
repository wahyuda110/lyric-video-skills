#!/usr/bin/env bash
# Install 3D Lyric Video Skills (macOS & Linux)
# Supports: Claude Code, Gemini CLI, and Google Antigravity
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[1/4] Installing Python dependencies & Chromium WebGL2..."
pip install -r "$REPO_ROOT/requirements.txt"
python3 -m playwright install chromium

echo "[2/4] Installing for Google Antigravity (~/.gemini/config/plugins)..."
mkdir -p "$HOME/.gemini/config/plugins"
cp -R "$REPO_ROOT/plugins/code-lyric-video" "$HOME/.gemini/config/plugins/"
cp -R "$REPO_ROOT/plugins/polaroid-lyric-video" "$HOME/.gemini/config/plugins/"

echo "[3/4] Installing for Claude Code (~/.claude/skills)..."
mkdir -p "$HOME/.claude/skills"
cp -R "$REPO_ROOT/skills/code-lyric-video" "$HOME/.claude/skills/"
cp -R "$REPO_ROOT/skills/polaroid-lyric-video" "$HOME/.claude/skills/"

echo "[4/4] Installing for Gemini CLI (~/.gemini/skills & ~/.agents/skills)..."
mkdir -p "$HOME/.gemini/skills" "$HOME/.agents/skills"
cp -R "$REPO_ROOT/skills/code-lyric-video" "$HOME/.gemini/skills/"
cp -R "$REPO_ROOT/skills/polaroid-lyric-video" "$HOME/.gemini/skills/"
cp -R "$REPO_ROOT/skills/code-lyric-video" "$HOME/.agents/skills/"
cp -R "$REPO_ROOT/skills/polaroid-lyric-video" "$HOME/.agents/skills/"

echo ""
echo "Installed for Claude Code, Gemini CLI, and Google Antigravity!"
echo "  /code-lyric-video https://youtu.be/<video-id>"
echo "  /polaroid-lyric-video https://youtu.be/<video-id>"
