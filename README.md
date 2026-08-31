# AI2WORLD: Mechanical World Model MVP

[![CI](https://github.com/makabakalong/AI2WORLD/actions/workflows/ci.yml/badge.svg)](https://github.com/makabakalong/AI2WORLD/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-2f6fba.svg)](LICENSE)

本项目研究一个可证伪的小问题：不向系统提供“铰链、滑轨、转动副”等标签，只提供刚体接触点、接触法向和局部坐标，能否推导物体当前允许的瞬时运动方向？

当前的第一个成果是一个确定性 Mobility Oracle。它把每个理想约束样本写成一阶约束：

```text
n_i dot (v + omega x r_i) = 0
```

然后通过约束矩阵的零空间，得到刚体 6D twist `[Tx, Ty, Tz, Rx, Ry, Rz]` 中剩余的运动子空间。这是后续体素表示、MuJoCo 轨迹和 3D CNN 世界模型的基线，不是最终的物理求解器。

## 运行首个演示

建议使用项目独立环境：

```powershell
.\.venv\Scripts\python.exe scripts\run_oracle.py
.\.venv\Scripts\python.exe scripts\build_m0_artifacts.py
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

演示会分析五个场景，并把结构化结果写入 `reports/first_oracle_result.json`。

## 网页互动演示

```powershell
cd web
npm install
npm run dev
```

网页直接读取 Python 验证链路导出的 `web/public/scenes.json`，支持五个场景、实体/体素切换、约束法向显示和 12 方向互动试探。

M0.5 的人类可读结果见 `reports/m0_summary.md`，每个场景的静态图和 GIF 位于 `reports/m0_visual/`。

## 当前场景

| 场景 | 预期剩余运动 |
|---|---|
| 圆轴穿过圆孔 | 沿轴平移、绕轴旋转 |
| 带双侧挡肩的圆轴 | 仅绕轴旋转 |
| 带键约束的圆轴 | 仅沿轴平移 |
| 方形滑块与导向面 | 仅沿导向方向平移 |
| 六向封闭运动件 | 无瞬时自由度 |

## 诚实边界

- 当前使用理想约束样本和法向，还没有从体素或 SDF 自动提取接触。
- 当前把理想约束样本双边化，计算“保持约束的瞬时运动”；尚不表达脱离接触、单向挡块、摩擦和有限位移。
- 当前包含确定性几何 Oracle 与一组 MuJoCo 对照，不是学习模型，也不证明系统具有人类式空间感觉。
- 坐标使用归一化局部单位；工业精度、CAD B-rep 和制造公差属于后续阶段。

项目方向与第一阶段定义见 [docs/project_brief.md](docs/project_brief.md)。

贡献流程见 [CONTRIBUTING.md](CONTRIBUTING.md)，Git 与 GitHub 的完整中文使用指南见 [docs/GIT_GITHUB_GUIDE_ZH.md](docs/GIT_GITHUB_GUIDE_ZH.md)。

## 许可证

本项目使用 [MIT License](LICENSE)。研究结论、数据适用范围和第三方依赖仍需分别遵守其说明与许可。
