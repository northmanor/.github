# Contributing

**English** | [中文](CONTRIBUTING.md)

These rules apply to every repository under [northmanor](https://github.com/northmanor). Project details (check
commands, release files) in a project's README or `AGENTS.md` take precedence for that project.

## In one line

Branch from the latest `main` → run `bash scripts/ci.sh` locally → push and open a pull request with a conventional
title → checks pass (and a review, when there are several developers) → squash merge → branch deleted.

## Never

- Commit, push, force-push, or rewrite `main`. Every change goes through a pull request (enforced on GitHub).
- Move, delete, or re-create a published release tag (such as `v1.2.3`), or replace a published release's files.
  A bad release is fixed by releasing the next version.
- Commit secrets, real customer or meeting data, or build output (`dist/`, `.build/`, …).

## Steps

1. **Branch**
   ```bash
   git switch main && git pull --ff-only
   git switch -c feat/short-topic      # types below, e.g. fix/empty-transcript
   ```
   One branch, one topic; keep it small enough to review in one sitting.
2. **Commit**: imperative subject under ~72 characters; the body explains why. Branch commits can be informal: what
   lands on `main` is the pull request title.
3. **Check locally**: `bash scripts/ci.sh` before every push. It is exactly what CI runs.
4. **Open the pull request**
   ```bash
   git push -u origin HEAD
   gh pr create --base main --title "feat(notes): export to PDF"
   ```
   Fill in the template: what changed, why, how you verified it, screenshots for UI changes.
5. **Wait for the checks**: `ci / Checks` and `ci / PR title` must pass. If one fails, fix it on the same branch and
   push again. If the branch is out of date, click **Update branch** or run `gh pr update-branch <number>`.
6. **Review**: with two or more developers, at least one approval is required, from the code owner for paths in
   `CODEOWNERS`. Answer and resolve every review thread. A new push dismisses earlier approvals; ask again.
7. **Merge**: squash merge only. Once approved and green, the author merges; `gh pr merge <number> --squash --auto`
   merges it by itself when everything passes.
8. **Clean up**: the remote branch is deleted automatically; locally run
   `git switch main && git pull --ff-only && git branch -D <branch>`.

## Pull request titles (they become the commit on `main`)

Format: `type(scope): summary`. The scope is optional; add `!` before the colon for a breaking change.

| Type | For |
|---|---|
| `feat` | a new feature |
| `fix` | a bug fix |
| `docs` | documentation only |
| `refactor` | code change without behavior change |
| `perf` | performance |
| `test` | tests |
| `build` / `ci` | build, dependencies, CI |
| `chore` | anything else, including releases: `chore(release): v1.2.0` |
| `style` / `revert` | formatting / reverting |

Examples: `feat(notes): export to PDF`, `fix: crash on empty transcript`, `feat!: drop the old settings format`.

## Conflicts

When the pull request shows a conflict: `git pull --rebase origin main`, resolve file by file keeping both sides'
changes (unless one is clearly meant to go), run `bash scripts/ci.sh`, then `git push --force-with-lease`. Only on your
own feature branch, never on `main`.

## Releases

1. Open a pull request `chore(release): vX.Y.Z` that updates `VERSION` and moves the unreleased CHANGELOG entries
   under a new `## X.Y.Z (date)` heading.
2. After it merges, tag the merge commit on `main` and push only the tag:
   ```bash
   git switch main && git pull --ff-only
   git tag -a vX.Y.Z -m "Project vX.Y.Z" && git push origin vX.Y.Z
   ```
3. The release workflow builds and publishes the GitHub release.

Versions: bump the major for breaking changes, the minor for features, the patch for fixes.

## AI coding agents

These rules are also the `git-workflow` skill for Kiro, Claude, Codex, OpenCode and similar agents. Run
`bash scripts/install-skill.sh` in this repository once; after that, `git pull` brings the latest rules.
