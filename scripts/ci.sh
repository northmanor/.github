#!/usr/bin/env bash
# This repository's own checks (the shared CI runs scripts/ci.sh in every project).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "JSON files parse"
for f in standards/*.json; do python3 -m json.tool "$f" >/dev/null || { echo "✗ $f"; exit 1; }; done

echo "Python compiles"
for f in scripts/*.py; do python3 -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" "$f"; done

echo "Shell scripts parse"
for f in scripts/*.sh templates/scripts/*.sh; do bash -n "$f" || { echo "✗ $f"; exit 1; }; done

echo "Workflows are valid YAML"
python3 - <<'PY'
import glob, sys
try:
    import yaml
except ImportError:
    print("  (PyYAML not installed; skipped)"); sys.exit(0)
for f in glob.glob(".github/workflows/*.yml") + glob.glob("templates/.github/workflows/*.yml"):
    yaml.safe_load(open(f, encoding="utf-8"))
PY

echo "Skill has its front matter"
head -1 skills/git-workflow/SKILL.md | grep -qx -- "---"
grep -q "^name: git-workflow$" skills/git-workflow/SKILL.md

echo "✓ all checks passed"
