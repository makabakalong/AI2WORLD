"""Deterministic voxelization for analytic benchmark scenes."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .geometry import union_contains
from .scenes import ContactScene


@dataclass(frozen=True)
class VoxelScene:
    occupancy: NDArray[np.bool_]
    coordinates: NDArray[np.float64]
    bounds: tuple[float, float]
    pitch: float

    @property
    def base(self) -> NDArray[np.bool_]:
        return self.occupancy[0]

    @property
    def moving(self) -> NDArray[np.bool_]:
        return self.occupancy[1]

    @property
    def overlap_count(self) -> int:
        return int(np.count_nonzero(self.base & self.moving))


def grid_coordinates(
    resolution: int,
    bounds: tuple[float, float],
) -> tuple[NDArray[np.float64], float]:
    if resolution < 4:
        raise ValueError("resolution must be at least 4")
    lower, upper = bounds
    if upper <= lower:
        raise ValueError("bounds must be strictly increasing")
    pitch = (upper - lower) / resolution
    axis = lower + pitch * (np.arange(resolution, dtype=float) + 0.5)
    grid = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), axis=-1)
    return grid, pitch


def voxelize_scene(scene: ContactScene, resolution: int = 32) -> VoxelScene:
    coordinates, pitch = grid_coordinates(resolution, scene.bounds)
    base = union_contains(scene.base_geometry, coordinates)
    moving = union_contains(scene.moving_geometry, coordinates)
    return VoxelScene(
        occupancy=np.stack((base, moving), axis=0),
        coordinates=coordinates,
        bounds=scene.bounds,
        pitch=pitch,
    )
