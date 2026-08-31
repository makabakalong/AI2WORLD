"""Instantaneous mobility analysis from idealized closure constraints."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
from numpy.typing import ArrayLike, NDArray


AXIS_LABELS = ("Tx", "Ty", "Tz", "Rx", "Ry", "Rz")


@dataclass(frozen=True)
class Contact:
    """An idealized constraint sample in the moving body's local frame."""

    point: NDArray[np.float64]
    normal: NDArray[np.float64]

    @classmethod
    def create(cls, point: ArrayLike, normal: ArrayLike) -> "Contact":
        point_array = np.asarray(point, dtype=float)
        normal_array = np.asarray(normal, dtype=float)
        if point_array.shape != (3,) or normal_array.shape != (3,):
            raise ValueError("contact point and normal must both have shape (3,)")

        normal_length = float(np.linalg.norm(normal_array))
        if normal_length <= np.finfo(float).eps:
            raise ValueError("contact normal must be non-zero")

        return cls(point=point_array, normal=normal_array / normal_length)

    def constraint_row(self) -> NDArray[np.float64]:
        """Return coefficients for n dot (v + omega x r) = 0."""

        angular = np.cross(self.point, self.normal)
        return np.concatenate((self.normal, angular))


@dataclass(frozen=True)
class MobilityResult:
    """The local linear motion subspace compatible with constraint samples."""

    constraint_matrix: NDArray[np.float64]
    rank: int
    basis: NDArray[np.float64]
    projector: NDArray[np.float64]
    singular_values: NDArray[np.float64]
    axis_response: dict[str, float]

    @property
    def degrees_of_freedom(self) -> int:
        return int(self.basis.shape[1])

    def allowed_axes(self, threshold: float = 0.9) -> list[str]:
        return [
            label
            for label in AXIS_LABELS
            if self.axis_response[f"{label}+"] >= threshold
        ]

    def project_twist(self, twist: ArrayLike) -> NDArray[np.float64]:
        candidate = np.asarray(twist, dtype=float)
        if candidate.shape != (6,):
            raise ValueError("twist must have shape (6,)")
        return self.projector @ candidate

    def to_dict(self) -> dict[str, object]:
        return {
            "constraint_rank": self.rank,
            "degrees_of_freedom": self.degrees_of_freedom,
            "allowed_axes": self.allowed_axes(),
            "axis_response": {
                key: round(value, 9) for key, value in self.axis_response.items()
            },
            "singular_values": self.singular_values.tolist(),
            "mobility_basis": self.basis.tolist(),
            "mobility_projector": self.projector.tolist(),
        }


def _canonicalize_basis(basis: NDArray[np.float64]) -> NDArray[np.float64]:
    """Make SVD basis ordering and signs stable enough for readable reports."""

    if basis.shape[1] == 0:
        return basis

    columns: list[tuple[int, NDArray[np.float64]]] = []
    for index in range(basis.shape[1]):
        column = basis[:, index].copy()
        dominant = int(np.argmax(np.abs(column)))
        if column[dominant] < 0:
            column *= -1.0
        columns.append((dominant, column))

    columns.sort(key=lambda item: item[0])
    return np.column_stack([column for _, column in columns])


def analyze_contacts(
    contacts: Iterable[Contact],
    tolerance: float | None = None,
) -> MobilityResult:
    """Compute a bilateralized constraint-sample mobility subspace.

    The equality model intentionally describes contact-maintaining,
    instantaneous motion. Separation, friction, and finite travel are later
    milestones and must not be inferred from this result.
    """

    contact_list = list(contacts)
    if contact_list:
        matrix = np.vstack([contact.constraint_row() for contact in contact_list])
    else:
        matrix = np.empty((0, 6), dtype=float)

    _, singular_values, vh = np.linalg.svd(matrix, full_matrices=True)
    if tolerance is None:
        largest = float(singular_values[0]) if singular_values.size else 0.0
        tolerance = max(matrix.shape, default=0) * np.finfo(float).eps * largest
    if tolerance < 0:
        raise ValueError("tolerance must be non-negative")

    rank = int(np.count_nonzero(singular_values > tolerance))
    basis = _canonicalize_basis(vh[rank:].T.copy())
    projector = basis @ basis.T

    responses: dict[str, float] = {}
    for axis_index, label in enumerate(AXIS_LABELS):
        response = float(np.sqrt(np.clip(projector[axis_index, axis_index], 0.0, 1.0)))
        responses[f"{label}+"] = response
        responses[f"{label}-"] = response

    return MobilityResult(
        constraint_matrix=matrix,
        rank=rank,
        basis=basis,
        projector=projector,
        singular_values=singular_values,
        axis_response=responses,
    )
