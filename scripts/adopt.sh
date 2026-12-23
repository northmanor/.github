#!/usr/bin/env bash
# Add the shared standards to a project (run from this repository, on a feature branch of the project):
#   bash scripts/adopt.sh /path/to/project
# Copies, without overwriting anything that already exists:
#   .github/workflows/ci.yml   calls the shared CI (edit runs-on for a macOS project)
#   scripts/ci.sh              the project's checks; replace the stub with the real commands
#   AGENTS.md, CLAUDE.md       point AI agents at the shared git-workflow skill
#   .github/CODEOWNERS         the owner reviews everything by default
# Then open a pull request in the project, and add it to standards/repos.json here.
set -euo pipefail
cd "$(dirname "$0")/.."
DEST="${1:?usage: adopt.sh /path/to/project}"
[ -d "$DEST/.git" ] || { echo "$DEST is not a git repository" >&2; exit 1; }
NAME="$(basename "$(cd "$DEST" && git rev-parse --show-toplevel)")"

copy() {  # copy <template> <dest-relative>
  local src="templates/$1" dst="$DEST/$2"
  if [ -e "$dst" ]; then echo "keep    $2 (already there)"; return; fi
  mkdir -p "$(dirname "$dst")"
  sed "s/{{PROJECT}}/$NAME/g" "$src" > "$dst"
  [ -x "$src" ] && chmod +x "$dst"
  echo "added   $2"
}
copy .github/workflows/ci.yml .github/workflows/ci.yml
copy scripts/ci.sh scripts/ci.sh
copy AGENTS.md AGENTS.md
copy CLAUDE.md CLAUDE.md
copy .github/CODEOWNERS .github/CODEOWNERS
echo
echo "Next: make scripts/ci.sh run the real checks, then open a pull request titled 'ci: adopt shared standards'."
echo "After it merges, add {\"name\": \"$NAME\"} to standards/repos.json and run: python3 scripts/sync-repos.py --apply --repo $NAME"
