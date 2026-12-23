# northmanor engineering standards / 共享工程规范

The single source of the git workflow, CI, templates and repository settings for every
[northmanor](https://github.com/northmanor) repository. Change a rule here once; every project picks it up.

所有 northmanor 仓库的 git 流程、CI、模板和仓库设置都只在这里维护。在这里改一次，所有项目都会用上。

## What lives here and how projects get it / 内容与生效方式

| What / 内容 | Where / 位置 | How projects get updates / 如何生效 |
|---|---|---|
| Contribution rules for people / 给人看的规范 | `CONTRIBUTING.md`, `CONTRIBUTING.en.md`, `SECURITY.md`, PR and Issue templates in `.github/` | GitHub shows them in every repository that has none of its own (this is the special `.github` repository) / 项目没有自己的同名文件时自动沿用 |
| CI / 自动检查 | `.github/workflows/ci.yml` (reusable): runs the project's `scripts/ci.sh`, checks the PR title | Projects call `…/ci.yml@v1`; moving the `v1` tag updates all of them / 各项目引用 `@v1`，移动 `v1` 标签即全部更新 |
| Release / 发版 | `.github/workflows/release.yml` (reusable): on a `v*` tag, runs `scripts/release.sh` and publishes the files | Same `@v1` reference / 同上 |
| Repository settings and protection / 仓库设置与保护 | `standards/settings.json`, `standards/repos.json`, applied by `scripts/sync-repos.py` | Run the sync after a change / 改完运行同步脚本 |
| Workflow for AI agents / 给 AI 助手的流程 | `skills/git-workflow/SKILL.md` | `scripts/install-skill.sh` links it into Kiro, Claude, Codex, OpenCode; `git pull` updates it / 软链接到各助手，`git pull` 即更新 |
| Starting files for a project / 新项目起步文件 | `templates/`, copied by `scripts/adopt.sh` | Copied once; the project owns them afterwards / 复制一次，之后归项目所有 |

## The workflow / 流程

See [CONTRIBUTING.md](CONTRIBUTING.md) (中文) or [CONTRIBUTING.en.md](CONTRIBUTING.en.md) (English).

## Repository policy / 仓库策略

`scripts/sync-repos.py` sets, on every repository in `standards/repos.json`:

- squash merge only, the PR title becomes the commit, branches deleted after merge, auto-merge allowed
- default branch ruleset: pull request required, `ci / Checks` and `ci / PR title` must pass on an up-to-date
  branch, no force-push or deletion, linear history, review threads resolved, stale approvals dismissed;
  **approvals: 0 while you are the only developer, 1 automatically once someone else gets write access**
  (code owner review then applies too)
- tag ruleset: release tags `v*.*` (for example `v0.02`, `v1.2.3`) can be created but never moved or deleted
- removes old-style branch protection, so the ruleset is the only set of rules

```bash
python3 scripts/sync-repos.py                   # dry run: what would change
python3 scripts/sync-repos.py --apply           # apply to every listed repository
python3 scripts/sync-repos.py --apply --repo EchoWise
```

Run the sync again whenever you change `standards/settings.json`, add a repository, or add or remove a developer
(the approval count follows the number of developers).

> Private repositories on GitHub Free cannot use rulesets or branch protection (GitHub returns 403). The sync still
> applies their merge settings and reports that protection is unavailable. Make the repository public or upgrade to
> GitHub Pro to protect it.
>
> GitHub Free 的私有仓库不能设置分支保护和规则集。同步脚本仍会应用合并设置，并提示无法保护。公开仓库或升级 GitHub Pro 后即可保护。

## Adding a project / 接入一个项目

```bash
# in the project, on a new branch
git switch main && git pull --ff-only && git switch -c ci/adopt-standards
# from this repository
bash scripts/adopt.sh /path/to/project
```

1. Make the project's `scripts/ci.sh` run its real checks; set `runs-on` in its `.github/workflows/ci.yml`.
2. Open a pull request in the project titled `ci: adopt shared standards`; merge it once green.
3. Here: add the project to `standards/repos.json` (pull request), then `python3 scripts/sync-repos.py --apply --repo <name>`.

For releases from CI, add `scripts/release.sh <version>` that writes the release files (and optionally `notes.md`)
into `dist/release/`, plus a small `.github/workflows/release.yml` that calls the shared one (see the header of
`.github/workflows/release.yml`).

## Changing the standards / 修改规范

Like any change: branch, pull request, green checks, squash merge. Then:

- **Workflows**: compatible change → move `v1` to the new commit on `main`:
  `git tag -f v1 origin/main && git push -f origin v1`. Breaking change → tag `v2` and update projects one by one.
- **Repository policy**: `python3 scripts/sync-repos.py`, check the dry run, then `--apply`.
- **Skill and docs**: nothing else to do; `git pull` in your clone updates every agent on that machine.

## For AI agents on this Mac / 本机 AI 助手

```bash
git clone https://github.com/northmanor/.github.git ~/Developer/northmanor.github   # any folder
bash ~/Developer/northmanor.github/scripts/install-skill.sh
```
