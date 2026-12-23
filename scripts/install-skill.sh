#!/usr/bin/env bash
# Make the git-workflow skill available to every AI coding agent on this Mac, always following this clone.
#   bash scripts/install-skill.sh            -> symlinks skills/* into each agent's skills folder
#   bash scripts/install-skill.sh --remove   -> removes those symlinks
# After that, `git pull` in this repository is all it takes to give every agent the latest rules.
set -euo pipefail
cd "$(dirname "$0")/.."
SRC="$(pwd)/skills"
TARGETS=("$HOME/.agents/skills" "$HOME/.kiro/skills" "$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.config/opencode/skills")

for skill in "$SRC"/*/; do
  name="$(basename "$skill")"
  for dir in "${TARGETS[@]}"; do
    link="$dir/$name"
    if [ "${1:-}" = "--remove" ]; then
      [ -L "$link" ] && rm "$link" && echo "removed $link"
      continue
    fi
    mkdir -p "$dir"
    if [ -e "$link" ] && [ ! -L "$link" ]; then
      echo "skip    $link (a real folder is there; move it away to use the shared skill)"
      continue
    fi
    ln -sfn "${skill%/}" "$link"
    echo "linked  $link -> ${skill%/}"
  done
done
