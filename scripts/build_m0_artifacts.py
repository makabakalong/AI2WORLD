"""Build review images, GIFs, reports, and the shared web scene export."""

from __future__ import annotations

import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
import numpy as np

from mwm.oracle_geometry import probe_geometry_mobility
from mwm.oracle_mobility import analyze_contacts
from mwm.mujoco_validation import validate_linear_slider_with_mujoco
from mwm.scenes import benchmark_scenes
from mwm.visualization import render_motion_gif, render_scene_report
from mwm.voxelizer import voxelize_scene


PROJECT_ROOT = Path(__file__).resolve().parents[1]
VISUAL_DIR = PROJECT_ROOT / "reports" / "m0_visual"
WEB_EXPORT = PROJECT_ROOT / "web" / "public" / "scenes.json"
VALIDATION_REPORT = PROJECT_ROOT / "reports" / "m0_validation.json"
SUMMARY_REPORT = PROJECT_ROOT / "reports" / "m0_summary.md"


def sparse_indices(mask: np.ndarray) -> list[list[int]]:
    return np.argwhere(mask).astype(int).tolist()


def main() -> int:
    scene_records: list[dict[str, object]] = []
    all_passed = True
    robustness_resolutions = (32, 40, 48, 56)
    for scene in benchmark_scenes():
        linear = analyze_contacts(scene.contacts)
        geometry = probe_geometry_mobility(scene)
        voxels = voxelize_scene(scene, resolution=32)
        expected = list(scene.expected_axes)
        linear_axes = linear.allowed_axes()
        geometry_axes = geometry.allowed_axes()
        robustness = [
            {
                "sample_resolution": resolution,
                "allowed_axes": probe_geometry_mobility(
                    scene, sample_resolution=resolution
                ).allowed_axes(),
            }
            for resolution in robustness_resolutions
        ]
        robustness_passed = all(
            item["allowed_axes"] == expected for item in robustness
        )
        passed = (
            linear_axes == expected
            and geometry_axes == expected
            and voxels.overlap_count == 0
            and robustness_passed
        )
        all_passed &= passed

        render_scene_report(
            scene,
            voxels,
            linear,
            geometry,
            VISUAL_DIR / f"{scene.name}.png",
        )
        render_motion_gif(
            scene,
            voxels,
            geometry_axes,
            VISUAL_DIR / f"{scene.name}.gif",
        )

        record = scene.to_dict()
        record.update(
            {
                "linear_oracle": linear.to_dict(),
                "geometry_probe": geometry.to_dict(),
                "resolution_robustness": {
                    "resolutions": list(robustness_resolutions),
                    "runs": robustness,
                    "passed": robustness_passed,
                },
                "voxelization": {
                    "resolution": 32,
                    "pitch": voxels.pitch,
                    "overlap_count": voxels.overlap_count,
                    "base_indices": sparse_indices(voxels.base),
                    "moving_indices": sparse_indices(voxels.moving),
                },
                "validation_passed": passed,
            }
        )
        scene_records.append(record)
        print(
            f"{scene.name:19} linear={linear_axes!s:14} "
            f"geometry={geometry_axes!s:14} overlap={voxels.overlap_count} "
            f"{'PASS' if passed else 'FAIL'}"
        )

    physics_result = validate_linear_slider_with_mujoco()
    physics_passed = (
        physics_result.allowed_axes() == ["Tx"]
        and physics_result.is_finite_and_stable()
    )
    all_passed &= physics_passed
    for record in scene_records:
        if record["scene_id"] == "linear_slider":
            record["mujoco_validation"] = physics_result.to_dict()
            record["validation_passed"] = bool(record["validation_passed"]) and physics_passed

    payload = {
        "schema_version": "0.2.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "all_passed": all_passed,
        "environment": {
            "platform": platform.platform(),
            "python": platform.python_version(),
            "numpy": np.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "validation_layers": [
            "bilateralized linear contact nullspace",
            "analytic finite-motion collision probe",
            "32^3 voxel overlap check",
            "finite-motion classification across 32/40/48/56 sample grids",
            "MuJoCo free-body contact rollout for linear_slider",
        ],
        "physics_validation_passed": physics_passed,
        "scenes": scene_records,
    }
    encoded = json.dumps(payload, indent=2, ensure_ascii=False)
    VALIDATION_REPORT.parent.mkdir(parents=True, exist_ok=True)
    VALIDATION_REPORT.write_text(encoded, encoding="utf-8")
    WEB_EXPORT.parent.mkdir(parents=True, exist_ok=True)
    WEB_EXPORT.write_text(encoded, encoding="utf-8")
    summary_lines = [
        "# M0.5 可视化与验证验收摘要",
        "",
        f"生成时间：`{payload['generated_at']}`",
        "",
        "## 结论",
        "",
        f"总体状态：**{'通过' if all_passed else '未通过'}**。",
        "",
        "| 场景 | 线性 Oracle | 有限几何探测 | 32³ 初始重叠 | 多分辨率 | 状态 |",
        "|---|---|---|---:|---|---|",
    ]
    for record in scene_records:
        linear_text = ", ".join(record["linear_oracle"]["allowed_axes"]) or "0 DOF"
        geometry_text = ", ".join(record["geometry_probe"]["allowed_axes"]) or "0 DOF"
        summary_lines.append(
            f"| `{record['scene_id']}` | {linear_text} | {geometry_text} | "
            f"{record['voxelization']['overlap_count']} | "
            f"{'4/4' if record['resolution_robustness']['passed'] else '失败'} | "
            f"{'通过' if record['validation_passed'] else '失败'} |"
        )
    tx_response = next(
        record.selected_response
        for record in physics_result.directions
        if record.label == "Tx+"
    )
    blocked_peak = max(
        record.selected_response
        for record in physics_result.directions
        if not record.label.startswith("Tx")
    )
    max_penetration = max(
        record.maximum_penetration for record in physics_result.directions
    )
    summary_lines.extend(
        [
            "",
            "## MuJoCo 独立对照",
            "",
            "方形导向场景中的运动件使用自由关节，模型中没有写入滑轨或移动副标签。",
            "",
            f"- `Tx+` 位移响应：`{tx_response:.6f}`",
            f"- 非目标方向最大响应：`{blocked_peak:.6f}`",
            f"- 最大接触穿透：`{max_penetration:.8f}`",
            f"- 稳定性检查：`{'PASS' if physics_result.is_finite_and_stable() else 'FAIL'}`",
            "",
            "## 当前边界",
            "",
            "- 线性 Oracle 使用理想约束样本，不等同于完整接触动力学。",
            "- 有限几何探测使用离散体采样，结果受分辨率和试探尺度影响。",
            "- MuJoCo 对照目前只覆盖方形直线导向场景。",
            "- 体素是研究输入表示，不代表工业 CAD 精度。",
        ]
    )
    SUMMARY_REPORT.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    print(f"validation: {VALIDATION_REPORT}")
    print(f"summary: {SUMMARY_REPORT}")
    print(f"web export: {WEB_EXPORT}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
