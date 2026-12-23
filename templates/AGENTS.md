# {{PROJECT}}: notes for AI coding agents

## Git workflow

Follow the shared northmanor git workflow: the `git-workflow` skill, or
https://github.com/northmanor/.github/blob/main/skills/git-workflow/SKILL.md when the skill is not installed.
In short: branch from the latest `main`, run `bash scripts/ci.sh` before pushing, open a pull request with a
Conventional Commits title, squash-merge only after the required checks pass. Never push to `main` or move a
release tag.

## This project

- Checks: `bash scripts/ci.sh`
<!-- Add what an agent needs to know here: how to build and run, where things live, project-specific rules. -->
