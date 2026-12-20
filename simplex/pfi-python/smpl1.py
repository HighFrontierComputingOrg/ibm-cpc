"""SMPL1: update the complete tableau at each prescribed pivot."""

from __future__ import annotations

import numpy as np

from pfi_core import (
    FIXED_PIVOTS_ONE_BASED,
    INITIAL_BASIS,
    Matrix,
    format_basis,
    format_vector,
    initial_tableau,
    make_eta_factor,
)


def pivot_tableau(
    tableau: Matrix, basis: list[int], column: int, pivot_row: int
) -> tuple[Matrix, list[int]]:
    factor = make_eta_factor(tableau[:, column], pivot_row)
    elementary = np.eye(tableau.shape[0], dtype=np.float64)
    elementary[:, pivot_row] = factor.eta
    updated_basis = basis.copy()
    updated_basis[pivot_row] = column
    return elementary @ tableau, updated_basis


def run() -> tuple[Matrix, list[int]]:
    tableau = initial_tableau()
    basis = list(INITIAL_BASIS)

    for column, pivot_row in FIXED_PIVOTS_ONE_BASED[:3]:
        tableau, basis = pivot_tableau(
            tableau, basis, column - 1, pivot_row - 1
        )

    # Variable 10 is moved to its upper bound before the last pivot.
    tableau[1, -1] -= 1
    column, pivot_row = FIXED_PIVOTS_ONE_BASED[3]
    return pivot_tableau(tableau, basis, column - 1, pivot_row - 1)


def main() -> None:
    tableau, basis = run()
    print("SMPL1: full-tableau updates")
    print(f"basis={format_basis(basis)}")
    print(f"beta={format_vector(tableau[:, -1])}")
    print("final tableau:")
    print(np.array2string(tableau, precision=4, suppress_small=True))


if __name__ == "__main__":
    main()
