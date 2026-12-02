#!/usr/bin/env bash
# Install 3D Lyric Video Skills (macOS & Linux)
# Supports: Claude Code, Gemini CLI, and Google Antigravity
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STYLES=("code-lyric-video" "polaroid-lyric-video" "ink-lyric-video")

echo "[1/4] Installing Python dependencies & Chromium WebGL2..."
pip install -r "$REPO_ROOT/requirements.txt"
python3 -m playwright install chromium

echo "[2/4] Installing for Google Antigravity (~/.gemini/config/plugins)..."
mkdir -p "$HOME/.gemini/config/plugins"
for S in "${STYLES[@]}"; do
  cp -R "$REPO_ROOT/plugins/$S" "$HOME/.gemini/config/plugins/"
done

echo "[3/4] Installing for Claude Code (~/.claude/skills)..."
mkdir -p "$HOME/.claude/skills"
for S in "${STYLES[@]}"; do
  cp -R "$REPO_ROOT/skills/$S" "$HOME/.claude/skills/"
done

echo "[4/4] Installing for Gemini CLI (~/.gemini/skills & ~/.agents/skills)..."
mkdir -p "$HOME/.gemini/skills" "$HOME/.agents/skills"
for S in "${STYLES[@]}"; do
  cp -R "$REPO_ROOT/skills/$S" "$HOME/.gemini/skills/"
  cp -R "$REPO_ROOT/skills/$S" "$HOME/.agents/skills/"
done

echo ""
echo "Installed Coding, Polaroid, and Ink styles for Claude Code, Gemini CLI, and Google Antigravity!"
echo "  /code-lyric-video https://youtu.be/<video-id>"
echo "  /polaroid-lyric-video https://youtu.be/<video-id>"
echo "  /ink-lyric-video https://youtu.be/<video-id>"
