---
name: git-workflow
description: >-
  The northmanor git and GitHub workflow for every repository under github.com/northmanor (EchoWise and the
  others): branch from the latest main, Conventional Commits PR titles, scripts/ci.sh before pushing, pull request
  with squash merge after the required checks pass, conflict handling, cleanup, versioned releases from tags, and
  onboarding a new repository to the shared standards. Use whenever you commit, branch, push, open or merge a pull
  request, resolve a merge conflict, cut a release, or set up CI or branch protection in a northmanor repository,
  or when the user asks about the git workflow / git 规范 / 提交流程 / 发版流程.
---

# northmanor git workflow

Source of truth: https://github.com/northmanor/.github (this skill is `skills/git-workflow/SKILL.md` there).
The human-readable version is `CONTRIBUTING.md` in that repository; when the two disagree, fix them together in one
pull request there. A project's own `AGENTS.md` adds project details (its checks, its release files) and wins on
those details.

## Rules that never bend

- Never commit to, push to, force-push, or rewrite `main` (or any default branch). Every change goes through a pull
  request. The branch ruleset enforces this on GitHub; do not look for a way around it.
- Never move, delete, or re-create a published release tag (`v1.2.3`, `v0.02`) or replace a published release's
  files. A mistake in a release is fixed by releasing the next version.
- Never create a branch without history (orphan) or rewrite shared history.
- Never commit secrets, real customer or meeting data, or build output (`dist/`, `.build/`).
- Never ask the user to resolve a merge conflict by hand: explain it, recommend, then resolve it yourself.

## Every change

1. **Sync and branch** from the latest default branch:
   ```bash
   git switch main && git pull --ff-only
   git switch -c <type>/<short-topic>        # e.g. feat/meeting-language, fix/empty-transcript
   ```
   Branch types match the commit types below. One branch = one topic; keep it small enough to review in one sitting.
2. **Commit** in focused steps. Subject in the imperative, under ~72 characters; the body says why.
   Branch commits can be informal; the pull request title is what lands on `main`.
3. **Check locally** before every push: `bash scripts/ci.sh` (the exact command CI runs). Fix what it reports,
   including missing translations or failing tests. Do not push a branch you know is red.
4. **Push and open the pull request**:
   ```bash
   git push -u origin HEAD
   gh pr create --base main --title "<type>(<scope>): <summary>" --body-file <file>
   ```
   Title format (checked by CI, becomes the squash commit on `main`):
   `feat | fix | docs | style | refactor | perf | test | build | ci | chore | revert`, optional `(scope)`, optional
   `!` for a breaking change, then `: summary`. Body: what changed, why, how it was verified, screenshots for UI.
5. **Wait for the required checks** (`ci / Checks`, `ci / PR title`). Watch with `gh pr checks <n> --watch` or
   wait and re-check; never merge red or pending.
   - Red: read the log (`gh run view <run-id> --log-failed`), fix on the same branch, push again.
   - "Branch is out of date": `gh pr update-branch <n>` (or `git pull --rebase origin main` and push), then re-check.
6. **Review**: when the repository has more than one developer, at least one approval is required, from the code
   owner for owned paths. Answer every review thread; all threads must be resolved before merge. A new push
   dismisses earlier approvals, so ask again after addressing feedback.
7. **Merge** with squash only, after checks pass (and approval, when required):
   ```bash
   gh pr merge <n> --squash --delete-branch      # or --auto to merge by itself once everything is green
   ```
   Who merges: the author, once it is approved and green. A solo maintainer (no second developer) merges their own.
8. **Clean up**: `git switch main && git pull --ff-only && git branch -D <branch> && git fetch --prune`.
   Squash merges change commit hashes, so `-D` is expected. The remote branch is deleted automatically.

## Merge conflicts

When `gh pr view <n> --json mergeable` says `CONFLICTING`, or `git pull --rebase origin main` stops:
1. Stop and tell the user which files conflict and what each side changed, in one or two lines per file.
2. Recommend one of: rebase onto `main` keeping both changes (usual), keep `main`'s version, keep the branch's
   version, or combine per hunk. Say which you recommend and why.
3. After the user picks, resolve it yourself, run `bash scripts/ci.sh`, push (`git push --force-with-lease` is fine
   on your own feature branch, never on `main`), wait for green, merge.

## Releases

Versions: `X.Y.Z` (or the project's existing scheme, e.g. `0.02`), stored in the `VERSION` file; tags are `v` +
version. Bump the major for breaking changes, the minor for features, the patch for fixes.
1. **Release pull request** `chore(release): vX.Y.Z` that bumps `VERSION` and moves the unreleased entries in
   `CHANGELOG.md` (and `CHANGELOG.en.md` when the project is bilingual) under a new `## X.Y.Z (date)` heading.
   CI on this pull request also dry-runs the release build when the project has one.
2. After it is merged, **tag the merge commit** and push only the tag:
   ```bash
   git switch main && git pull --ff-only
   git tag -a vX.Y.Z -m "<Project> vX.Y.Z" && git push origin vX.Y.Z
   ```
3. The release workflow builds the files with `scripts/release.sh`, and publishes the GitHub release with them.
   Watch it (`gh run list --workflow release.yml`), then check `gh release view vX.Y.Z`.
   Never publish release files built from an uncommitted or unmerged tree.

## A new or existing repository joining the standards

From a clone of https://github.com/northmanor/.github:
```bash
bash scripts/adopt.sh /path/to/project          # adds ci.yml caller, scripts/ci.sh stub, AGENTS.md, CLAUDE.md, CODEOWNERS
```
Then in the project: make `scripts/ci.sh` run its real checks, open a pull request `ci: adopt shared standards`.
After that, in the standards repository: add it to `standards/repos.json` (pull request), and once merged run
`python3 scripts/sync-repos.py --apply --repo <name>` to apply merge settings, the branch ruleset and the tag ruleset.
Private repositories on the free plan cannot be protected (GitHub returns 403); the sync says so.

## Changing the standards themselves

Edit them in https://github.com/northmanor/.github through a pull request, like any other change. After merge:
- workflows: projects use `@v1`; move the `v1` tag to the new commit for compatible changes
  (`git tag -f v1 <sha> && git push -f origin v1`, allowed because only `v*.*` tags are protected), and publish a
  `v2` for breaking ones;
- repository policy (`standards/settings.json`): run `python3 scripts/sync-repos.py` (dry run), then `--apply`;
- this skill: every machine that ran `scripts/install-skill.sh` follows the clone, so `git pull` updates it.
