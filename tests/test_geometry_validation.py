from __future__ import annotations

import json

import numpy as np
import pytest

from mwm.oracle_geometry import probe_geometry_mobility
from mwm.scenes import benchmark_scenes
from mwm.voxelizer import voxelize_scene


@pytest.mark.parametrize("scene", benchmark_scenes(), ids=lambda scene: scene.name)
def test_scene_has_no_initial_voxel_overlap(scene) -> None:
    voxels = voxelize_scene(scene, resolution=32)

    assert voxels.overlap_count == 0
    assert np.count_nonzero(voxels.base) > 0
    assert np.count_nonzero(voxels.moving) > 0


@pytest.mark.parametrize("scene", benchmark_scenes(), ids=lambda scene: scene.name)
def test_finite_geometry_probe_matches_expected_axes(scene) -> None:
    result = probe_geometry_mobility(scene)

    assert tuple(result.allowed_axes()) == scene.expected_axes


@pytest.mark.parametrize("scene", benchmark_scenes(), ids=lambda scene: scene.name)
@pytest.mark.parametrize("resolution", (32, 40, 48, 56))
def test_finite_probe_classification_is_resolution_robust(scene, resolution) -> None:
    result = probe_geometry_mobility(scene, sample_resolution=resolution)

    assert tuple(result.allowed_axes()) == scene.expected_axes


def test_scene_export_is_json_serializable() -> None:
    payload = [scene.to_dict() for scene in benchmark_scenes()]

    encoded = json.dumps(payload)
    assert "shaft_in_bore" in encoded
    assert "constraint_samples" in encoded


def test_voxel_pitch_matches_bounds() -> None:
    scene = benchmark_scenes()[0]
    voxels = voxelize_scene(scene, resolution=32)

    assert voxels.pitch == pytest.approx((scene.bounds[1] - scene.bounds[0]) / 32)
