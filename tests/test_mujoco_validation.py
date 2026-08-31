from __future__ import annotations

import pytest

mujoco = pytest.importorskip("mujoco")

from mwm.mujoco_validation import validate_linear_slider_with_mujoco


@pytest.fixture(scope="module")
def result():
    return validate_linear_slider_with_mujoco(horizon_steps=300)


def test_mujoco_linear_slider_discovers_only_tx(result) -> None:
    assert result.allowed_axes() == ["Tx"]


def test_mujoco_rollouts_are_finite_and_stable(result) -> None:
    assert result.is_finite_and_stable()


def test_blocked_directions_reach_contact(result) -> None:
    records = {record.label: record for record in result.directions}
    for label in ("Ty+", "Ty-", "Tz+", "Tz-", "Rx+", "Ry+", "Rz+"):
        assert records[label].maximum_contacts > 0
