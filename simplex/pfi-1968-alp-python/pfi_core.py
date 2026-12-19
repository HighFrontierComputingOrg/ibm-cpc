"""Shared data and operations for the staged 1968 ALP examples."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

Vector = NDArray[np.float64]
Matrix = NDArray[np.float64]

VARIABLE_TYPES = (3, 2, 2, 2, 1, 2, 2, 2, 1, 1)
INITIAL_BASIS = (0, 1, 2, 3, 4)
FIXED_PIVOTS_ONE_BASED = ((6, 5), (8, 3), (10, 2), (5, 2))
MANUAL_LEAVING_ROWS_ONE_BASED = (5, 3, 2, 2)


def initial_tableau() -> Matrix:
    return np.array(
        [
            [1, 0, 0, 0, 0, -5.4, -7.3, -12.96, 120, 90, -800],
            [0, 1, 0, 0, 0, 0.5, 0, 0.6, -20, 0, 80],
            [0, 0, 1, 0, 0, 0.25, 0.5, 0.6, 0, -10, 40],
            [0, 0, 0, 1, 0, -1, 1, 0, 0, 0, 0],
            [0, 0, 0, 0, 1, 0.02, 0, 0, 0, 0, 3],
        ],
        dtype=np.float64,
    )


@dataclass(frozen=True)
class EtaFactor:
    pivot_row: int
    eta: tuple[float, ...]

    def apply_to_column(self, column: Vector) -> Vector:
        result = np.asarray(column, dtype=np.float64).copy()
        if result.shape != (len(self.eta),):
            raise ValueError("Column length does not match eta factor")
        pivot_value = result[self.pivot_row]
        result += np.asarray(self.eta, dtype=np.float64) * pivot_value
        result[self.pivot_row] -= pivot_value
        return result

    def apply_to_row(self, row: Vector) -> Vector:
        result = np.asarray(row, dtype=np.float64).copy()
        if result.shape != (len(self.eta),):
            raise ValueError("Row length does not match eta factor")
        result[self.pivot_row] = result @ np.asarray(self.eta, dtype=np.float64)
        return result


def make_eta_factor(direction: Vector, pivot_row: int) -> EtaFactor:
    direction = np.asarray(direction, dtype=np.float64)
    if direction.ndim != 1:
        raise ValueError("Pivot direction must be one-dimensional")
    if not 0 <= pivot_row < direction.size:
        raise ValueError(f"Pivot row out of range: {pivot_row}")
    pivot_value = direction[pivot_row]
    if pivot_value == 0 or not np.isfinite(pivot_value):
        raise ValueError("Pivot element must be finite and nonzero")

    eta = -direction / pivot_value
    eta[pivot_row] = 1 / pivot_value
    return EtaFactor(pivot_row, tuple(float(value) for value in eta))


def eta_matrix(factor: EtaFactor) -> Matrix:
    matrix = np.eye(len(factor.eta), dtype=np.float64)
    matrix[:, factor.pivot_row] = factor.eta
    return matrix


@dataclass
class EtaTape:
    dimension: int
    factors: list[EtaFactor] = field(default_factory=list)

    def append(self, factor: EtaFactor) -> None:
        if len(factor.eta) != self.dimension:
            raise ValueError("Eta factor dimension does not match tape")
        self.factors.append(factor)

    def ftran(self, column: Vector) -> Vector:
        result = np.asarray(column, dtype=np.float64).copy()
        if result.shape != (self.dimension,):
            raise ValueError("FTRAN column length does not match tape")
        for factor in self.factors:
            result = factor.apply_to_column(result)
        return result

    def btran(self, row: Vector) -> Vector:
        result = np.asarray(row, dtype=np.float64).copy()
        if result.shape != (self.dimension,):
            raise ValueError("BTRAN row length does not match tape")
        for factor in reversed(self.factors):
            result = factor.apply_to_row(result)
        return result


def pricing_form(beta: Vector, basis: list[int]) -> Vector:
    form = np.zeros(len(beta), dtype=np.float64)
    for row, value in enumerate(beta):
        variable_type = VARIABLE_TYPES[basis[row]]
        if variable_type == 3:
            continue
        if value < 0:
            form[row] = 1
        elif (variable_type == 1 and value > 1) or (
            variable_type == 0 and value > 0
        ):
            form[row] = -1
    if not np.any(form):
        form[0] = 1
    return form


def choose_entering_column(prices: Vector, status: Vector) -> int:
    candidates = [
        column
        for column, state in enumerate(status)
        if state == 0 and prices[column] < 0
    ]
    if not candidates:
        raise RuntimeError("No improving nonbasic column")
    return min(candidates, key=lambda column: prices[column])


def choose_leaving_row(beta: Vector, direction: Vector, basis: list[int]) -> int:
    best_row: int | None = None
    best_ratio = float("inf")

    for row in range(1, len(beta)):
        if direction[row] == 0:
            continue
        variable_type = VARIABLE_TYPES[basis[row]]
        ratio = beta[row] / direction[row]
        if variable_type == 1:
            ratio = (beta[row] - 1) / direction[row]
        if ratio <= 0 and variable_type < 3:
            continue
        if ratio < best_ratio:
            best_row = row
            best_ratio = ratio

    if best_row is None:
        raise RuntimeError("No leaving row: entering direction is unbounded")
    return best_row


def format_vector(values: Vector) -> str:
    return "[" + ", ".join(f"{float(value):.6g}" for value in values) + "]"


def format_basis(basis: list[int] | tuple[int, ...]) -> str:
    return "[" + ", ".join(str(column + 1) for column in basis) + "]"
