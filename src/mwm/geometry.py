"""Analytic primitives shared by validation, voxelization, and the web export."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray


PrimitiveKind = Literal["box", "cylinder", "tube"]
BodyRole = Literal["base", "moving"]


def _vector3(value: ArrayLike, name: str) -> NDArray[np.float64]:
    result = np.asarray(value, dtype=float)
    if result.shape != (3,):
        raise ValueError(f"{name} must have shape (3,)")
    return result


@dataclass(frozen=True)
class Primitive:
    """A box, capped cylinder, or finite annular tube."""

    kind: PrimitiveKind
    role: BodyRole
    center: NDArray[np.float64]
    rotation: NDArray[np.float64]
    size: NDArray[np.float64]
    radius: float = 0.0
    inner_radius: float = 0.0
    outer_radius: float = 0.0
    length: float = 0.0

    @classmethod
    def box(
        cls,
        role: BodyRole,
        size: ArrayLike,
        center: ArrayLike = (0.0, 0.0, 0.0),
    ) -> "Primitive":
        size_array = _vector3(size, "size")
        if np.any(size_array <= 0):
            raise ValueError("box size entries must be positive")
        return cls(
            kind="box",
            role=role,
            center=_vector3(center, "center"),
            rotation=np.eye(3),
            size=size_array,
        )

    @classmethod
    def cylinder(
        cls,
        role: BodyRole,
        radius: float,
        length: float,
        center: ArrayLike = (0.0, 0.0, 0.0),
    ) -> "Primitive":
        if radius <= 0 or length <= 0:
            raise ValueError("cylinder radius and length must be positive")
        return cls(
            kind="cylinder",
            role=role,
            center=_vector3(center, "center"),
            rotation=np.eye(3),
            size=np.zeros(3),
            radius=float(radius),
            length=float(length),
        )

    @classmethod
    def tube(
        cls,
        role: BodyRole,
        inner_radius: float,
        outer_radius: float,
        length: float,
        center: ArrayLike = (0.0, 0.0, 0.0),
    ) -> "Primitive":
        if inner_radius <= 0 or outer_radius <= inner_radius or length <= 0:
            raise ValueError("tube radii and length are invalid")
        return cls(
            kind="tube",
            role=role,
            center=_vector3(center, "center"),
            rotation=np.eye(3),
            size=np.zeros(3),
            inner_radius=float(inner_radius),
            outer_radius=float(outer_radius),
            length=float(length),
        )

    def contains(
        self,
        points: ArrayLike,
        interior_tolerance: float = 0.0,
    ) -> NDArray[np.bool_]:
        """Return whether world-frame points lie inside the primitive.

        A positive tolerance shrinks the solid slightly. Collision probes use
        this to avoid counting exact boundary contact as volume penetration.
        """

        world_points = np.asarray(points, dtype=float)
        if world_points.shape[-1] != 3:
            raise ValueError("points must end with a coordinate dimension of 3")
        local = (world_points - self.center) @ self.rotation
        tolerance = float(interior_tolerance)

        if self.kind == "box":
            half_size = self.size * 0.5 - tolerance
            return np.all(np.abs(local) <= half_size, axis=-1)

        radial = np.linalg.norm(local[..., :2], axis=-1)
        axial = np.abs(local[..., 2])
        if self.kind == "cylinder":
            return (radial <= self.radius - tolerance) & (
                axial <= self.length * 0.5 - tolerance
            )
        if self.kind == "tube":
            return (
                (radial >= self.inner_radius + tolerance)
                & (radial <= self.outer_radius - tolerance)
                & (axial <= self.length * 0.5 - tolerance)
            )
        raise AssertionError(f"unsupported primitive kind: {self.kind}")

    def rotated(self, rotation: ArrayLike) -> "Primitive":
        matrix = np.asarray(rotation, dtype=float)
        if matrix.shape != (3, 3):
            raise ValueError("rotation must have shape (3, 3)")
        return Primitive(
            kind=self.kind,
            role=self.role,
            center=matrix @ self.center,
            rotation=matrix @ self.rotation,
            size=self.size.copy(),
            radius=self.radius,
            inner_radius=self.inner_radius,
            outer_radius=self.outer_radius,
            length=self.length,
        )

    def to_dict(self) -> dict[str, object]:
        payload: dict[str, object] = {
            "kind": self.kind,
            "role": self.role,
            "center": self.center.tolist(),
            "rotation": self.rotation.tolist(),
        }
        if self.kind == "box":
            payload["size"] = self.size.tolist()
        elif self.kind == "cylinder":
            payload.update({"radius": self.radius, "length": self.length})
        else:
            payload.update(
                {
                    "inner_radius": self.inner_radius,
                    "outer_radius": self.outer_radius,
                    "length": self.length,
                }
            )
        return payload


def union_contains(
    primitives: tuple[Primitive, ...],
    points: ArrayLike,
    interior_tolerance: float = 0.0,
) -> NDArray[np.bool_]:
    point_array = np.asarray(points, dtype=float)
    result = np.zeros(point_array.shape[:-1], dtype=bool)
    for primitive in primitives:
        result |= primitive.contains(point_array, interior_tolerance)
    return result
