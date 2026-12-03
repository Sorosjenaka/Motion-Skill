#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GEMINI_SKILLS="$HOME/.gemini/config/skills"
CLAUDE_SKILLS="$HOME/.claude/skills"
GEMINI_RULES="$HOME/.gemini/config/rules"
GEMINI_MD="$HOME/.gemini/GEMINI.md"

mkdir -p "$GEMINI_SKILLS" "$CLAUDE_SKILLS" "$GEMINI_RULES"

echo "=== 1. Syncing Motion & VFX Skills ==="
COUNT=0
for dir in "$REPO_ROOT"/skills/*/; do
  name="$(basename "$dir")"
  rm -rf "$GEMINI_SKILLS/$name" "$CLAUDE_SKILLS/$name"
  cp -R "$dir" "$GEMINI_SKILLS/$name"
  cp -R "$dir" "$CLAUDE_SKILLS/$name"
  COUNT=$((COUNT + 1))
done
echo "Synced $COUNT skills to $GEMINI_SKILLS and $CLAUDE_SKILLS"

echo "=== 2. Syncing Global Rules ==="
for f in "$REPO_ROOT"/rules/*.md; do
  base="$(basename "$f")"
  if [[ "$base" != "GEMINI_MOTION_RULES.md" ]]; then
    cp "$f" "$GEMINI_RULES/$base"
    echo "  Installed rule: $base"
  fi
done

if [[ ! -f "$GEMINI_MD" ]]; then
  cp "$REPO_ROOT/rules/GEMINI_MOTION_RULES.md" "$GEMINI_MD"
elif ! grep -q "Mandatory \`rea-video\` Analysis-to-Skill Workflow" "$GEMINI_MD"; then
  printf "\n\n" >> "$GEMINI_MD"
  cat "$REPO_ROOT/rules/GEMINI_MOTION_RULES.md" >> "$GEMINI_MD"
fi

echo "=== 3. Checking Tooling ==="
for cmd in git ffmpeg node python3; do
  if command -v "$cmd" >/dev/null 2>&1; then
    echo "  [OK] $cmd"
  else
    echo "  [MISSING] $cmd"
  fi
done

echo "DONE! All $COUNT Motion & VFX skills are installed."
