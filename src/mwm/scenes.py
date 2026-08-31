"""Small contact-only benchmark scenes for the first mobility oracle."""

from __future__ import annotations

from dataclasses import dataclass
from math import cos, pi, sin

import numpy as np
from numpy.typing import ArrayLike, NDArray

from .geometry import Primitive
from .oracle_mobility import Contact


@dataclass(frozen=True)
class ContactScene:
    name: str
    description: str
    contacts: tuple[Contact, ...]
    expected_axes: tuple[str, ...]
    base_geometry: tuple[Primitive, ...]
    moving_geometry: tuple[Primitive, ...]
    bounds: tuple[float, float] = (-1.4, 1.4)

    def rotated(self, rotation: ArrayLike) -> "ContactScene":
        matrix = np.asarray(rotation, dtype=float)
        if matrix.shape != (3, 3):
            raise ValueError("rotation must have shape (3, 3)")
        rotated_contacts = tuple(
            Contact.create(matrix @ contact.point, matrix @ contact.normal)
            for contact in self.contacts
        )
        return ContactScene(
            name=f"{self.name}_rotated",
            description=self.description,
            contacts=rotated_contacts,
            expected_axes=(),
            base_geometry=tuple(
                primitive.rotated(matrix) for primitive in self.base_geometry
            ),
            moving_geometry=tuple(
                primitive.rotated(matrix) for primitive in self.moving_geometry
            ),
            bounds=self.bounds,
        )

    def contact_input(self) -> list[dict[str, list[float]]]:
        return [
            {"point": contact.point.tolist(), "normal": contact.normal.tolist()}
            for contact in self.contacts
        ]

    def to_dict(self) -> dict[str, object]:
        return {
            "scene_id": self.name,
            "description_generator_only": self.description,
            "bounds": list(self.bounds),
            "geometry": [
                primitive.to_dict()
                for primitive in (*self.base_geometry, *self.moving_geometry)
            ],
            "constraint_samples": self.contact_input(),
            "expected_axes_generator_only": list(self.expected_axes),
        }


def axis_angle_rotation(axis: ArrayLike, angle_radians: float) -> NDArray[np.float64]:
    vector = np.asarray(axis, dtype=float)
    if vector.shape != (3,):
        raise ValueError("axis must have shape (3,)")
    length = float(np.linalg.norm(vector))
    if length <= np.finfo(float).eps:
        raise ValueError("axis must be non-zero")
    x, y, z = vector / length
    c = cos(angle_radians)
    s = sin(angle_radians)
    one_minus_c = 1.0 - c
    return np.array(
        [
            [c + x * x * one_minus_c, x * y * one_minus_c - z * s, x * z * one_minus_c + y * s],
            [y * x * one_minus_c + z * s, c + y * y * one_minus_c, y * z * one_minus_c - x * s],
            [z * x * one_minus_c - y * s, z * y * one_minus_c + x * s, c + z * z * one_minus_c],
        ]
    )


def _radial_bore_contacts(radius: float = 0.58, half_length: float = 0.65) -> list[Contact]:
    contacts: list[Contact] = []
    for z in (-half_length, half_length):
        for angle in (0.0, 0.5 * pi, pi, 1.5 * pi):
            radial = np.array([cos(angle), sin(angle), 0.0])
            point = np.array([radius * radial[0], radius * radial[1], z])
            contacts.append(Contact.create(point, -radial))
    return contacts


def shaft_in_bore() -> ContactScene:
    return ContactScene(
        name="shaft_in_bore",
        description="Radial contacts around a shaft, without axial stops.",
        contacts=tuple(_radial_bore_contacts()),
        expected_axes=("Tz", "Rz"),
        base_geometry=(Primitive.tube("base", 0.72, 1.04, 1.64),),
        moving_geometry=(Primitive.cylinder("moving", 0.58, 2.35),),
    )


def shouldered_shaft() -> ContactScene:
    contacts = _radial_bore_contacts()
    for z, normal_z in ((-0.88, 1.0), (0.88, -1.0)):
        for angle in (0.0, 0.5 * pi, pi, 1.5 * pi):
            point = [0.76 * cos(angle), 0.76 * sin(angle), z]
            contacts.append(Contact.create(point, [0.0, 0.0, normal_z]))
    return ContactScene(
        name="shouldered_shaft",
        description="Radial contacts plus axial stops on both sides.",
        contacts=tuple(contacts),
        expected_axes=("Rz",),
        base_geometry=(Primitive.tube("base", 0.72, 1.04, 1.64),),
        moving_geometry=(
            Primitive.cylinder("moving", 0.58, 2.20),
            Primitive.cylinder("moving", 0.88, 0.24, center=(0.0, 0.0, -1.0)),
            Primitive.cylinder("moving", 0.88, 0.24, center=(0.0, 0.0, 1.0)),
        ),
    )


def keyed_shaft() -> ContactScene:
    contacts = _radial_bore_contacts()
    contacts.extend(
        [
            Contact.create([0.67, 0.0, -0.4], [0.0, 1.0, 0.0]),
            Contact.create([0.67, 0.0, 0.4], [0.0, -1.0, 0.0]),
        ]
    )
    return ContactScene(
        name="keyed_shaft",
        description="Radial contacts plus tangential faces that block axial rotation.",
        contacts=tuple(contacts),
        expected_axes=("Tz",),
        base_geometry=(
            Primitive.tube("base", 0.76, 1.04, 1.70),
            Primitive.box("base", (0.18, 0.12, 1.60), center=(0.67, -0.18, 0.0)),
            Primitive.box("base", (0.18, 0.12, 1.60), center=(0.67, 0.18, 0.0)),
        ),
        moving_geometry=(
            Primitive.cylinder("moving", 0.50, 2.25),
            Primitive.box("moving", (0.22, 0.16, 1.20), center=(0.59, 0.0, 0.0)),
        ),
    )


def linear_slider() -> ContactScene:
    contacts: list[Contact] = []
    for x in (-0.50, 0.50):
        for y in (-0.25, 0.25):
            for z in (-0.25, 0.25):
                contacts.append(Contact.create([x, y, z], [0.0, -np.sign(y), 0.0]))
                contacts.append(Contact.create([x, y, z], [0.0, 0.0, -np.sign(z)]))
    return ContactScene(
        name="linear_slider",
        description="Four lateral guide faces leave the local X direction open.",
        contacts=tuple(contacts),
        expected_axes=("Tx",),
        base_geometry=(
            Primitive.box("base", (2.20, 0.20, 0.80), center=(0.0, -0.351, 0.0)),
            Primitive.box("base", (2.20, 0.20, 0.80), center=(0.0, 0.351, 0.0)),
            Primitive.box("base", (2.20, 0.80, 0.20), center=(0.0, 0.0, -0.351)),
            Primitive.box("base", (2.20, 0.80, 0.20), center=(0.0, 0.0, 0.351)),
        ),
        moving_geometry=(Primitive.box("moving", (1.10, 0.50, 0.50)),),
    )


def enclosed_body() -> ContactScene:
    contacts = list(linear_slider().contacts)
    for x in (-0.55, 0.55):
        for y in (-0.25, 0.25):
            for z in (-0.25, 0.25):
                contacts.append(Contact.create([x, y, z], [-np.sign(x), 0.0, 0.0]))
    return ContactScene(
        name="enclosed_body",
        description="Contact faces constrain all local translations and rotations.",
        contacts=tuple(contacts),
        expected_axes=(),
        base_geometry=(
            *linear_slider().base_geometry,
            Primitive.box("base", (0.18, 0.80, 0.80), center=(-0.69, 0.0, 0.0)),
            Primitive.box("base", (0.18, 0.80, 0.80), center=(0.69, 0.0, 0.0)),
        ),
        moving_geometry=linear_slider().moving_geometry,
    )


def benchmark_scenes() -> tuple[ContactScene, ...]:
    return (
        shaft_in_bore(),
        shouldered_shaft(),
        keyed_shaft(),
        linear_slider(),
        enclosed_body(),
    )
