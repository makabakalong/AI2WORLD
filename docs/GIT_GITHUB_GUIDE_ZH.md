# Git 与 GitHub 使用指南

本指南以 AI2WORLD 仓库为例，覆盖日常开发、分支、提交、同步、Pull Request、回退和发布。

## 1. 先理解四个位置

```text
工作区 -> 暂存区 -> 本地仓库 -> GitHub 远端仓库
 edit     git add    git commit    git push
```

- **工作区**：你正在编辑的文件。
- **暂存区**：下一次提交准备包含的内容。
- **本地仓库**：电脑上的提交历史。
- **远端仓库**：GitHub 上供协作和备份的历史。

`git add` 不会上传代码，`git commit` 也不会上传代码；只有 `git push` 会把本地提交发送到 GitHub。

## 2. 第一次使用

检查身份和远端：

```powershell
git config --get user.name
git config --get user.email
git remote -v
git branch --show-current
```

本项目使用 GitHub noreply 邮箱，避免在公开提交中暴露私人邮箱。

克隆到新电脑：

```powershell
git clone https://github.com/makabakalong/AI2WORLD.git
cd AI2WORLD
```

GitHub CLI 登录和检查：

```powershell
gh auth login --web
gh auth status
```

如果新终端找不到 `gh`，重新打开 PowerShell，让安装后的 `PATH` 生效。

## 3. 每天最常用的安全流程

开始工作：

```powershell
git switch main
git pull --ff-only
git switch -c feat/short-description
```

开发过程中：

```powershell
git status
git diff
```

运行验证：

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python.exe scripts\build_m0_artifacts.py
cd web
npm run build
npm run test:e2e
cd ..
```

准备提交：

```powershell
git add src tests
git diff --staged
git commit -m "feat: add automatic contact extraction"
```

推送分支：

```powershell
git push -u origin feat/short-description
```

第一次使用 `-u` 后，后续只需 `git push`。

## 4. 为什么不要总在 main 上直接改

功能分支让每项工作拥有独立审查和回退边界。推荐命名：

```text
feat/automatic-contact-extraction
fix/keyed-shaft-overlap
test/rotation-ood
docs/research-boundaries
chore/ci-update
```

分支应短而专注。合并后删除，避免积累长期偏离 `main` 的分支。

## 5. 如何写好提交

好的提交满足三个条件：

1. 只表达一个意图。
2. 提交后测试可以运行。
3. 信息说明“改变了什么”，而不是“改代码”。

推荐格式：

```text
<type>: <imperative summary>
```

常用类型：

| 类型 | 用途 |
|---|---|
| `feat` | 新能力或新实验 |
| `fix` | 修复错误 |
| `test` | 测试与验证 |
| `docs` | 文档 |
| `refactor` | 不改变行为的结构调整 |
| `chore` | 构建、依赖、CI 等维护 |

不要使用 `update`、`changes`、`fix stuff` 这类无法理解的描述。

## 6. 精确选择提交内容

不要习惯性执行 `git add .` 后立刻提交。先看状态，再选择文件：

```powershell
git status --short
git add src/mwm/oracle_geometry.py tests/test_geometry_validation.py
git diff --staged
```

误加文件但还没提交：

```powershell
git restore --staged path/to/file
```

这只会移出暂存区，不会删除你的修改。

## 7. 与 GitHub 同步

只允许快进的安全拉取：

```powershell
git pull --ff-only
```

如果你在功能分支上，希望基于最新 `main`：

```powershell
git fetch origin
git rebase origin/main
```

发生冲突时：

1. 打开冲突文件，处理 `<<<<<<<`、`=======`、`>>>>>>>`。
2. 运行测试。
3. `git add` 已解决文件。
4. 执行 `git rebase --continue`。

不想继续当前 rebase：

```powershell
git rebase --abort
```

## 8. Pull Request 工作流

推送功能分支后创建 PR：

```powershell
gh pr create --fill
gh pr view --web
gh pr checks --watch
```

PR 合并前检查：

- CI 全部通过。
- 描述中说明目标与验证证据。
- 没有密钥、私人数据或无关文件。
- 研究结论没有超出实验边界。

合并后清理：

```powershell
git switch main
git pull --ff-only
git branch -d feat/short-description
git push origin --delete feat/short-description
```

## 9. Issue、Actions 与 Release

常用命令：

```powershell
gh issue list
gh issue create
gh run list
gh run watch
gh release list
```

- **Issue**：记录 Bug、研究假设、任务和讨论。
- **Actions**：自动运行测试与构建。
- **Release**：发布稳定版本、说明变化并关联标签。

创建版本标签：

```powershell
git switch main
git pull --ff-only
git tag -a v0.2.0 -m "AI2WORLD v0.2.0"
git push origin v0.2.0
gh release create v0.2.0 --generate-notes
```

版本号通常遵循 `主版本.次版本.修订号`：

- `0.1.0 -> 0.2.0`：增加研究能力或明显功能。
- `0.1.0 -> 0.1.1`：兼容性修复。
- `1.0.0`：接口和研究范围达到稳定承诺。

## 10. 安全撤销与恢复

查看历史：

```powershell
git log --oneline --decorate --graph -20
git show <commit>
```

撤销尚未暂存的单个文件修改：

```powershell
git restore path/to/file
```

这会丢弃该文件未提交的修改，执行前务必确认。

撤销一个已经推送的提交，推荐生成反向提交：

```powershell
git revert <commit>
git push
```

不建议在共享分支使用：

```text
git reset --hard
git push --force
```

它们会重写或丢弃历史。确有需要时，先确认目标提交并与协作者沟通；必须强推时优先 `--force-with-lease`。

## 11. 临时保存未完成工作

需要切换分支但暂时不想提交：

```powershell
git stash push -u -m "wip: geometry probe"
git stash list
git stash pop
```

长期重要工作不要只放在 stash 中；stash 不替代提交和远端备份。

## 12. AI2WORLD 项目约定

- 默认分支：`main`。
- 开源许可证：MIT。
- Python 测试：`python -m pytest -q -p no:cacheprovider`。
- 结果重建：`python scripts/build_m0_artifacts.py`。
- 网页构建：在 `web/` 执行 `npm run build`。
- 网页测试：在 `web/` 执行 `npm run test:e2e`。
- 生成数据必须记录配置、随机种子、代码版本和适用边界。
- 不把 `.venv`、`node_modules`、本机配置、API 密钥和原始大数据提交到 Git。

## 13. 一页速查

```powershell
# 查看状态和差异
git status
git diff
git diff --staged

# 新工作
git switch main
git pull --ff-only
git switch -c feat/my-change

# 提交和推送
git add <files>
git commit -m "feat: describe the change"
git push -u origin feat/my-change

# 创建和查看 PR
gh pr create --fill
gh pr checks --watch

# 更新 main
git switch main
git pull --ff-only

# 查看历史
git log --oneline --graph --decorate -20
```
