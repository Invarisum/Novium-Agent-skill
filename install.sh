#!/usr/bin/env bash
# Novium Agent Skill - one-line installer (Linux/macOS)
# Usage: bash install.sh
set -euo pipefail
REPO="https://github.com/Invarisum/Novium-Agent-skill.git"
DEST="${NOVIUM_SKILL_HOME:-$HOME/.novium/agent-skill}"

command -v git >/dev/null 2>&1 || { echo "git required" >&2; exit 1; }
command -v node >/dev/null 2>&1 || { echo "node >=18 required" >&2; exit 1; }

if [ ! -d "$DEST/.git" ]; then
  git clone --depth 1 "$REPO" "$DEST"
fi
cd "$DEST"
git pull --ff-only >/dev/null 2>&1 || true

node bin/install.mjs --all
echo "Novium Agent Skill installed at $DEST"