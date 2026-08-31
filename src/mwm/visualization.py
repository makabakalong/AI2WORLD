"""Review-oriented static and animated visualizations for M0.5."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from PIL import Image

from .oracle_geometry import GeometryProbeResult
from .oracle_mobility import AXIS_LABELS, MobilityResult
from .scenes import ContactScene, axis_angle_rotation
from .voxelizer import VoxelScene


BASE_COLOR = "#3f4852"
MOVING_COLOR = "#18a999"
CONTACT_COLOR = "#f25f5c"
NORMAL_COLOR = "#f6ae2d"
ALLOWED_COLOR = "#2fb344"
BLOCKED_COLOR = "#c8cdd2"


def _sample_points(points: np.ndarray, limit: int = 2800) -> np.ndarray:
    if len(points) <= limit:
        return points
    indices = np.linspace(0, len(points) - 1, limit, dtype=int)
    return points[indices]


def _style_3d_axis(axis) -> None:
    axis.set_xlim(-1.4, 1.4)
    axis.set_ylim(-1.4, 1.4)
    axis.set_zlim(-1.4, 1.4)
    axis.set_box_aspect((1, 1, 1))
    axis.set_xlabel("X")
    axis.set_ylabel("Y")
    axis.set_zlabel("Z")
    axis.view_init(elev=23, azim=-48)
    axis.grid(True, alpha=0.18)


def _combined_slice(voxels: VoxelScene, axis: int) -> np.ndarray:
    middle = voxels.base.shape[axis] // 2
    base = np.take(voxels.base, middle, axis=axis)
    moving = np.take(voxels.moving, middle, axis=axis)
    return base.astype(np.uint8) + moving.astype(np.uint8) * 2


def render_scene_report(
    scene: ContactScene,
    voxels: VoxelScene,
    linear_result: MobilityResult,
    geometry_result: GeometryProbeResult,
    output_path: Path,
) -> None:
    """Render geometry, contacts, responses, and three orthogonal slices."""

    figure = plt.figure(figsize=(15, 9), facecolor="#f6f7f8")
    grid = figure.add_gridspec(
        3,
        3,
        width_ratios=(1.45, 1.05, 0.85),
        height_ratios=(1, 1, 1),
        hspace=0.34,
        wspace=0.30,
    )
    axis_3d = figure.add_subplot(grid[:, 0], projection="3d")
    axis_response = figure.add_subplot(grid[0:2, 1])
    axis_summary = figure.add_subplot(grid[2, 1])
    slice_axes = [figure.add_subplot(grid[index, 2]) for index in range(3)]

    base_points = _sample_points(voxels.coordinates[voxels.base])
    moving_points = _sample_points(voxels.coordinates[voxels.moving])
    axis_3d.scatter(
        base_points[:, 0],
        base_points[:, 1],
        base_points[:, 2],
        s=4,
        c=BASE_COLOR,
        alpha=0.20,
        depthshade=False,
        label="base",
    )
    axis_3d.scatter(
        moving_points[:, 0],
        moving_points[:, 1],
        moving_points[:, 2],
        s=7,
        c=MOVING_COLOR,
        alpha=0.72,
        depthshade=False,
        label="moving body",
    )
    contact_points = np.vstack([contact.point for contact in scene.contacts])
    contact_normals = np.vstack([contact.normal for contact in scene.contacts])
    axis_3d.scatter(
        contact_points[:, 0],
        contact_points[:, 1],
        contact_points[:, 2],
        s=26,
        c=CONTACT_COLOR,
        edgecolors="white",
        linewidths=0.45,
        label="constraint samples",
    )
    axis_3d.quiver(
        contact_points[:, 0],
        contact_points[:, 1],
        contact_points[:, 2],
        contact_normals[:, 0],
        contact_normals[:, 1],
        contact_normals[:, 2],
        length=0.18,
        color=NORMAL_COLOR,
        linewidth=0.8,
        normalize=True,
    )
    _style_3d_axis(axis_3d)
    axis_3d.set_title("Geometry + constraint samples", pad=16, fontsize=12)
    axis_3d.legend(loc="lower center", fontsize=8, frameon=False)

    labels = [f"{axis}{sign}" for axis in AXIS_LABELS for sign in ("+", "-")]
    y_positions = np.arange(len(labels))
    linear_values = [linear_result.axis_response[label] for label in labels]
    geometry_values = [geometry_result.axis_response[label] for label in labels]
    axis_response.barh(
        y_positions - 0.18,
        linear_values,
        height=0.34,
        color="#3178c6",
        label="linear nullspace",
    )
    axis_response.barh(
        y_positions + 0.18,
        geometry_values,
        height=0.34,
        color=[
            ALLOWED_COLOR if value >= 0.99 else BLOCKED_COLOR
            for value in geometry_values
        ],
        label="finite geometry probe",
    )
    axis_response.set_yticks(y_positions, labels)
    axis_response.set_xlim(0, 1.03)
    axis_response.invert_yaxis()
    axis_response.set_xlabel("collision-free path fraction")
    axis_response.set_title("12-direction response", fontsize=12)
    axis_response.grid(axis="x", alpha=0.20)
    axis_response.legend(loc="lower right", fontsize=8, frameon=False)
    axis_response.spines[["top", "right", "left"]].set_visible(False)

    linear_axes = ", ".join(linear_result.allowed_axes()) or "none"
    geometry_axes = ", ".join(geometry_result.allowed_axes()) or "none"
    status = "PASS" if linear_axes == geometry_axes else "MISMATCH"
    axis_summary.axis("off")
    axis_summary.text(
        0.0,
        0.88,
        status,
        color=ALLOWED_COLOR if status == "PASS" else CONTACT_COLOR,
        fontsize=22,
        fontweight="bold",
    )
    axis_summary.text(0.0, 0.58, f"Linear oracle: {linear_axes}", fontsize=10)
    axis_summary.text(0.0, 0.40, f"Geometry probe: {geometry_axes}", fontsize=10)
    axis_summary.text(0.0, 0.22, f"Initial overlap voxels: {voxels.overlap_count}", fontsize=10)
    axis_summary.text(0.0, 0.04, f"Voxel pitch: {voxels.pitch:.4f}", fontsize=10)

    color_map = ListedColormap(["#ffffff", BASE_COLOR, MOVING_COLOR, CONTACT_COLOR])
    for slice_axis, axis_index, title in zip(
        slice_axes,
        (2, 1, 0),
        ("XY mid-slice", "XZ mid-slice", "YZ mid-slice"),
        strict=True,
    ):
        slice_axis.imshow(
            _combined_slice(voxels, axis_index).T,
            origin="lower",
            cmap=color_map,
            vmin=0,
            vmax=3,
            interpolation="nearest",
        )
        slice_axis.set_title(title, fontsize=10)
        slice_axis.set_xticks([])
        slice_axis.set_yticks([])
        for spine in slice_axis.spines.values():
            spine.set_color("#d8dde2")

    figure.suptitle(
        f"M0.5 validation | {scene.name}",
        x=0.055,
        y=0.985,
        ha="left",
        fontsize=17,
        fontweight="bold",
        color="#20252b",
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=figure.get_facecolor())
    plt.close(figure)


def _transform_for_axis(
    points: np.ndarray,
    axis_label: str,
    amount: float,
) -> np.ndarray:
    axis_index = AXIS_LABELS.index(axis_label)
    if axis_index < 3:
        offset = np.zeros(3)
        offset[axis_index] = amount * 0.20
        return points + offset
    axis = np.zeros(3)
    axis[axis_index - 3] = 1.0
    rotation = axis_angle_rotation(axis, amount * 0.28)
    return points @ rotation.T


def render_motion_gif(
    scene: ContactScene,
    voxels: VoxelScene,
    allowed_axes: list[str],
    output_path: Path,
) -> None:
    """Animate every allowed basis motion using the same voxelized geometry."""

    base_points = _sample_points(voxels.coordinates[voxels.base], limit=1800)
    moving_points = _sample_points(voxels.coordinates[voxels.moving], limit=1800)
    axes_to_show = allowed_axes or ["LOCKED"]
    frames: list[Image.Image] = []

    for axis_label in axes_to_show:
        for frame_index in range(14):
            phase = 2.0 * np.pi * frame_index / 13.0
            amount = float(np.sin(phase))
            transformed = (
                moving_points
                if axis_label == "LOCKED"
                else _transform_for_axis(moving_points, axis_label, amount)
            )
            figure = plt.figure(figsize=(6.4, 5.2), facecolor="#f6f7f8")
            axis = figure.add_subplot(111, projection="3d")
            axis.scatter(
                base_points[:, 0],
                base_points[:, 1],
                base_points[:, 2],
                s=4,
                c=BASE_COLOR,
                alpha=0.18,
                depthshade=False,
            )
            axis.scatter(
                transformed[:, 0],
                transformed[:, 1],
                transformed[:, 2],
                s=7,
                c=MOVING_COLOR,
                alpha=0.78,
                depthshade=False,
            )
            _style_3d_axis(axis)
            axis.set_title(
                f"{scene.name} | {'0 DOF' if axis_label == 'LOCKED' else axis_label}",
                fontsize=13,
                fontweight="bold",
            )
            figure.tight_layout()
            buffer = BytesIO()
            figure.savefig(buffer, format="png", dpi=90, facecolor=figure.get_facecolor())
            plt.close(figure)
            buffer.seek(0)
            frames.append(Image.open(buffer).convert("RGB"))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        output_path,
        save_all=True,
        append_images=frames[1:],
        duration=85,
        loop=0,
        optimize=True,
    )
