# 贡献指南

感谢你参与 AI2WORLD。这个项目优先接受可复现、可证伪、边界清楚的改动。

## 开始之前

1. 对明显 Bug 可以直接提交 Pull Request。
2. 对新研究方向、数据格式或较大架构变化，请先创建 Issue。
3. 不要把“演示看起来合理”当作验证；请同时说明输入、基线、指标和失败条件。

## 本地开发

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,demo]"
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python.exe scripts\build_m0_artifacts.py

cd web
npm ci
npm run build
npm run test:e2e
```

## 分支与提交

从最新的 `main` 创建短生命周期分支：

```powershell
git switch main
git pull --ff-only
git switch -c feat/automatic-contact-extraction
```

提交信息使用简洁的 Conventional Commits 风格：

```text
feat: add automatic SDF contact candidates
fix: prevent voxel overlap at low resolution
test: cover rotated keyed-shaft scenes
docs: explain geometry-probe limitations
chore: update CI runtime
```

一次提交只表达一个可以独立理解的意图。不要提交 `.venv`、`node_modules`、密钥、个人数据或大规模原始数据集。

## Pull Request 要求

- 描述行为变化和原因。
- 列出执行过的测试。
- 研究改动必须说明假设、指标、基线与失败案例。
- UI 改动附桌面和移动端截图。
- 数据格式变化说明兼容性和迁移方式。

完整 Git/GitHub 日常操作说明见 [docs/GIT_GITHUB_GUIDE_ZH.md](docs/GIT_GITHUB_GUIDE_ZH.md)。
