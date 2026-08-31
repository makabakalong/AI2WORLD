"""Independent finite-motion collision probe for analytic scene geometry."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .oracle_mobility import AXIS_LABELS
from .scenes import ContactScene, axis_angle_rotation
from .voxelizer import grid_coordinates
from .geometry import union_contains


@dataclass(frozen=True)
class GeometryProbeResult:
    axis_response: dict[str, float]
    sample_count: int
    translation_probe: float
    rotation_probe: float
    path_steps: int

    def allowed_axes(self, threshold: float = 0.99) -> list[str]:
        return [
            label
            for label in AXIS_LABELS
            if min(
                self.axis_response[f"{label}+"],
                self.axis_response[f"{label}-"],
            )
            >= threshold
        ]

    def to_dict(self) -> dict[str, object]:
        return {
            "sample_count": self.sample_count,
            "translation_probe": self.translation_probe,
            "rotation_probe_radians": self.rotation_probe,
            "path_steps": self.path_steps,
            "allowed_axes": self.allowed_axes(),
            "axis_response": {
                key: round(value, 6) for key, value in self.axis_response.items()
            },
        }


def _moving_sample_points(
    scene: ContactScene,
    resolution: int,
) -> NDArray[np.float64]:
    coordinates, _ = grid_coordinates(resolution, scene.bounds)
    mask = union_contains(scene.moving_geometry, coordinates)
    points = coordinates[mask]
    if points.size == 0:
        raise ValueError(f"scene {scene.name} has no moving geometry samples")
    return points


def probe_geometry_mobility(
    scene: ContactScene,
    sample_resolution: int = 44,
    translation_probe: float = 0.34,
    rotation_probe: float = 0.30,
    path_steps: int = 10,
) -> GeometryProbeResult:
    """Probe 12 finite motions and report the collision-free path fraction."""

    if path_steps < 1:
        raise ValueError("path_steps must be positive")
    points = _moving_sample_points(scene, sample_resolution)
    if np.any(union_contains(scene.base_geometry, points, interior_tolerance=1e-6)):
        raise ValueError(f"scene {scene.name} starts with geometric penetration")

    responses: dict[str, float] = {}
    for axis_index, label in enumerate(AXIS_LABELS):
        for sign, suffix in ((1.0, "+"), (-1.0, "-")):
            last_clear_fraction = 0.0
            for step in range(1, path_steps + 1):
                fraction = step / path_steps
                transformed = points
                if axis_index < 3:
                    offset = np.zeros(3)
                    offset[axis_index] = sign * translation_probe * fraction
                    transformed = points + offset
                else:
                    axis = np.zeros(3)
                    axis[axis_index - 3] = 1.0
                    rotation = axis_angle_rotation(
                        axis, sign * rotation_probe * fraction
                    )
                    transformed = points @ rotation.T

                penetrates = np.any(
                    union_contains(
                        scene.base_geometry,
                        transformed,
                        interior_tolerance=1e-6,
                    )
                )
                if penetrates:
                    break
                last_clear_fraction = fraction
            responses[f"{label}{suffix}"] = last_clear_fraction

    return GeometryProbeResult(
        axis_response=responses,
        sample_count=len(points),
        translation_probe=translation_probe,
        rotation_probe=rotation_probe,
        path_steps=path_steps,
    )
