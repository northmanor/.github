# 参与贡献

[English](CONTRIBUTING.en.md) | **中文**

适用于 [northmanor](https://github.com/northmanor) 下所有仓库。各项目 README 或 `AGENTS.md` 里写的项目细节（检查命令、发布文件）以项目为准。

## 一句话流程

从最新 `main` 拉分支 → 本地跑 `bash scripts/ci.sh` → 推送并开 PR（标题按规范）→ 检查通过（多人时还要审查通过）→ 压缩合并 → 删除分支。

## 不能做的事

- 不直接提交、推送、强推或改写 `main`。所有改动都通过 Pull Request（GitHub 上已强制）。
- 不移动、删除或重打已发布的版本标签（如 `v1.2.3`），不替换已发布版本的文件。发错了就发下一个版本。
- 不提交密钥、真实客户或会议数据、构建产物（`dist/`、`.build/` 等）。

## 步骤

1. **拉分支**
   ```bash
   git switch main && git pull --ff-only
   git switch -c feat/简短主题      # 类型见下表，如 fix/empty-transcript
   ```
   一个分支只做一件事，尽量小到一次能审完。
2. **提交**：标题用祈使句、约 72 字符以内，正文写清「为什么」。分支里的提交可以随意些，最终落到 `main` 的是 PR 标题。
3. **本地检查**：每次推送前运行 `bash scripts/ci.sh`，这就是 CI 运行的命令。
4. **开 PR**
   ```bash
   git push -u origin HEAD
   gh pr create --base main --title "feat(notes): 导出 PDF"
   ```
   按 PR 模板填写：改了什么、为什么、怎么验证的，界面改动附截图。
5. **等检查**：`ci / Checks` 和 `ci / PR title` 都通过才能合并。失败就在同一分支修复后再推送。提示「分支落后」时点 **Update branch** 或运行 `gh pr update-branch <编号>`。
6. **审查**：仓库有两名以上开发者时，至少 1 人批准；改动涉及 `CODEOWNERS` 里的路径时需对应负责人批准。所有评论都要回复并标记解决。推送新提交后之前的批准会失效，需要重新请求。
7. **合并**：只用压缩合并（Squash and merge）。批准并全绿后由作者合并，可用 `gh pr merge <编号> --squash --auto` 让它通过后自动合并。
8. **清理**：远程分支会自动删除；本地 `git switch main && git pull --ff-only && git branch -D <分支>`。

## PR 标题（会成为 `main` 上的提交）

格式：`类型(范围): 摘要`，范围可省略，破坏性改动在冒号前加 `!`。

| 类型 | 用于 |
|---|---|
| `feat` | 新功能 |
| `fix` | 修复问题 |
| `docs` | 只改文档 |
| `refactor` | 不改行为的代码调整 |
| `perf` | 性能 |
| `test` | 测试 |
| `build` / `ci` | 构建、依赖、CI |
| `chore` | 其他杂项，包括发版 `chore(release): v1.2.0` |
| `style` / `revert` | 格式调整 / 撤销 |

例：`feat(notes): 导出 PDF`、`fix: 空转录稿时崩溃`、`feat!: 移除旧版设置格式`。

## 冲突

PR 显示冲突时，先 `git pull --rebase origin main`，逐个文件解决，保留双方的改动（除非明确要舍弃一方），再跑 `bash scripts/ci.sh`，然后 `git push --force-with-lease`。只能对自己的功能分支这样做，绝不对 `main`。

## 发布版本

1. 开 PR `chore(release): vX.Y.Z`：修改 `VERSION`，把 CHANGELOG 里未发布的条目移到新的 `## X.Y.Z（日期）` 下。
2. 合并后在 `main` 的合并提交上打标签并只推送标签：
   ```bash
   git switch main && git pull --ff-only
   git tag -a vX.Y.Z -m "项目名 vX.Y.Z" && git push origin vX.Y.Z
   ```
3. Release 工作流自动构建并发布 GitHub Release。

版本号：破坏性改动升大版本，新功能升中版本，修复升小版本。

## 本地 AI 编程助手

这些规则也写成了 `git-workflow` skill，供 Kiro、Claude、Codex、OpenCode 等助手使用。在本仓库运行一次 `bash scripts/install-skill.sh`，以后 `git pull` 就能拿到最新规则。
