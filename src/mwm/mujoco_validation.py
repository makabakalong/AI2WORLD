"""Independent MuJoCo contact validation for the analytic linear guide."""

from __future__ import annotations

from dataclasses import dataclass
from math import acos, sqrt

import numpy as np

from .oracle_mobility import AXIS_LABELS
from .scenes import ContactScene, linear_slider


@dataclass(frozen=True)
class DynamicDirectionResult:
    label: str
    translation: list[float]
    rotation_vector: list[float]
    selected_response: float
    maximum_contacts: int
    maximum_penetration: float
    maximum_speed: float

    def to_dict(self) -> dict[str, object]:
        return {
            "label": self.label,
            "translation": self.translation,
            "rotation_vector": self.rotation_vector,
            "selected_response": self.selected_response,
            "maximum_contacts": self.maximum_contacts,
            "maximum_penetration": self.maximum_penetration,
            "maximum_speed": self.maximum_speed,
        }


@dataclass(frozen=True)
class MujocoValidationResult:
    mujoco_version: str
    time_step: float
    horizon_steps: int
    translation_threshold: float
    rotation_threshold: float
    directions: tuple[DynamicDirectionResult, ...]

    def allowed_axes(self) -> list[str]:
        records = {record.label: record for record in self.directions}
        allowed: list[str] = []
        for axis_index, axis in enumerate(AXIS_LABELS):
            threshold = (
                self.translation_threshold
                if axis_index < 3
                else self.rotation_threshold
            )
            if min(
                records[f"{axis}+"].selected_response,
                records[f"{axis}-"].selected_response,
            ) >= threshold:
                allowed.append(axis)
        return allowed

    def is_finite_and_stable(self) -> bool:
        values = [
            value
            for record in self.directions
            for value in (
                *record.translation,
                *record.rotation_vector,
                record.maximum_penetration,
                record.maximum_speed,
            )
        ]
        return bool(np.all(np.isfinite(values))) and max(
            record.maximum_speed for record in self.directions
        ) < 10.0

    def to_dict(self) -> dict[str, object]:
        return {
            "engine": "mujoco",
            "mujoco_version": self.mujoco_version,
            "time_step": self.time_step,
            "horizon_steps": self.horizon_steps,
            "translation_threshold": self.translation_threshold,
            "rotation_threshold": self.rotation_threshold,
            "allowed_axes": self.allowed_axes(),
            "finite_and_stable": self.is_finite_and_stable(),
            "directions": [record.to_dict() for record in self.directions],
        }


def _box_geom_xml(name: str, center: np.ndarray, size: np.ndarray) -> str:
    position = " ".join(f"{value:.9g}" for value in center)
    half_size = " ".join(f"{value * 0.5:.9g}" for value in size)
    return (
        f'<geom name="{name}" type="box" pos="{position}" size="{half_size}" '
        'friction="0.25 0.01 0.0001" solref="0.004 1" solimp="0.95 0.99 0.001"/>'
    )


def _scene_xml(scene: ContactScene, time_step: float) -> str:
    if any(primitive.kind != "box" for primitive in (*scene.base_geometry, *scene.moving_geometry)):
        raise ValueError("MuJoCo M0.5 validator currently supports box primitives only")
    if len(scene.moving_geometry) != 1:
        raise ValueError("MuJoCo M0.5 validator expects one moving primitive")

    base_xml = "\n".join(
        _box_geom_xml(f"base_{index}", primitive.center, primitive.size)
        for index, primitive in enumerate(scene.base_geometry)
    )
    moving = scene.moving_geometry[0]
    moving_half_size = " ".join(f"{value * 0.5:.9g}" for value in moving.size)
    return f"""
<mujoco model="ai2world_linear_guide">
  <compiler angle="radian"/>
  <option timestep="{time_step}" gravity="0 0 0" iterations="100" integrator="implicitfast"/>
  <default>
    <joint damping="0.8" armature="0.01"/>
  </default>
  <worldbody>
    {base_xml}
    <body name="moving" pos="0 0 0">
      <freejoint name="moving_free"/>
      <geom name="moving_geom" type="box" size="{moving_half_size}" mass="1"
            friction="0.25 0.01 0.0001" solref="0.004 1" solimp="0.95 0.99 0.001"/>
    </body>
  </worldbody>
</mujoco>
"""


def _quaternion_to_rotation_vector(quaternion: np.ndarray) -> np.ndarray:
    normalized = quaternion / np.linalg.norm(quaternion)
    if normalized[0] < 0:
        normalized = -normalized
    half_angle = acos(float(np.clip(normalized[0], -1.0, 1.0)))
    sine = sqrt(max(0.0, 1.0 - normalized[0] ** 2))
    if sine < 1e-12:
        return np.zeros(3)
    return normalized[1:] / sine * (2.0 * half_angle)


def validate_linear_slider_with_mujoco(
    scene: ContactScene | None = None,
    time_step: float = 0.001,
    horizon_steps: int = 400,
    force_magnitude: float = 1.0,
    torque_magnitude: float = 0.20,
) -> MujocoValidationResult:
    """Apply 12 wrenches to a free body constrained only by contact geometry."""

    import mujoco

    active_scene = scene or linear_slider()
    model = mujoco.MjModel.from_xml_string(_scene_xml(active_scene, time_step))
    moving_body_id = mujoco.mj_name2id(
        model, mujoco.mjtObj.mjOBJ_BODY, "moving"
    )
    records: list[DynamicDirectionResult] = []

    for axis_index, axis in enumerate(AXIS_LABELS):
        for sign, suffix in ((1.0, "+"), (-1.0, "-")):
            data = mujoco.MjData(model)
            mujoco.mj_forward(model, data)
            wrench = np.zeros(6)
            wrench[axis_index] = sign * (
                force_magnitude if axis_index < 3 else torque_magnitude
            )
            maximum_contacts = 0
            maximum_penetration = 0.0
            maximum_speed = 0.0
            for _ in range(horizon_steps):
                data.xfrc_applied[moving_body_id] = wrench
                mujoco.mj_step(model, data)
                maximum_contacts = max(maximum_contacts, int(data.ncon))
                if data.ncon:
                    maximum_penetration = max(
                        maximum_penetration,
                        max(-float(data.contact[index].dist) for index in range(data.ncon)),
                    )
                maximum_speed = max(maximum_speed, float(np.linalg.norm(data.qvel)))

            translation = np.asarray(data.qpos[:3], dtype=float)
            rotation_vector = _quaternion_to_rotation_vector(
                np.asarray(data.qpos[3:7], dtype=float)
            )
            selected = abs(
                float(
                    translation[axis_index]
                    if axis_index < 3
                    else rotation_vector[axis_index - 3]
                )
            )
            records.append(
                DynamicDirectionResult(
                    label=f"{axis}{suffix}",
                    translation=translation.tolist(),
                    rotation_vector=rotation_vector.tolist(),
                    selected_response=selected,
                    maximum_contacts=maximum_contacts,
                    maximum_penetration=maximum_penetration,
                    maximum_speed=maximum_speed,
                )
            )

    return MujocoValidationResult(
        mujoco_version=mujoco.__version__,
        time_step=time_step,
        horizon_steps=horizon_steps,
        translation_threshold=0.02,
        rotation_threshold=0.05,
        directions=tuple(records),
    )
