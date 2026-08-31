from __future__ import annotations

import numpy as np
import pytest

from mwm.oracle_mobility import Contact, analyze_contacts
from mwm.scenes import (
    axis_angle_rotation,
    benchmark_scenes,
    shaft_in_bore,
)


@pytest.mark.parametrize("scene", benchmark_scenes(), ids=lambda scene: scene.name)
def test_benchmark_scene_has_expected_mobility(scene) -> None:
    result = analyze_contacts(scene.contacts)

    assert tuple(result.allowed_axes()) == scene.expected_axes
    assert result.degrees_of_freedom == len(scene.expected_axes)


def test_unconstrained_body_has_six_degrees_of_freedom() -> None:
    result = analyze_contacts([])

    assert result.degrees_of_freedom == 6
    assert result.allowed_axes() == ["Tx", "Ty", "Tz", "Rx", "Ry", "Rz"]


def test_contact_normal_is_normalized() -> None:
    contact = Contact.create([0.0, 0.0, 0.0], [0.0, 0.0, 4.0])

    np.testing.assert_allclose(contact.normal, [0.0, 0.0, 1.0])


def test_zero_contact_normal_is_rejected() -> None:
    with pytest.raises(ValueError, match="non-zero"):
        Contact.create([0.0, 0.0, 0.0], [0.0, 0.0, 0.0])


def test_mobility_subspace_rotates_with_the_scene() -> None:
    scene = shaft_in_bore()
    rotation = axis_angle_rotation([1.0, 2.0, -0.5], 0.73)
    original = analyze_contacts(scene.contacts)
    rotated = analyze_contacts(scene.rotated(rotation).contacts)
    twist_rotation = np.zeros((6, 6))
    twist_rotation[:3, :3] = rotation
    twist_rotation[3:, 3:] = rotation

    expected_projector = twist_rotation @ original.projector @ twist_rotation.T
    np.testing.assert_allclose(rotated.projector, expected_projector, atol=1e-10)


def test_projected_twist_satisfies_contact_constraints() -> None:
    result = analyze_contacts(shaft_in_bore().contacts)
    candidate = np.array([1.0, -2.0, 0.4, 0.7, 1.2, -0.3])
    projected = result.project_twist(candidate)

    np.testing.assert_allclose(result.constraint_matrix @ projected, 0.0, atol=1e-10)
