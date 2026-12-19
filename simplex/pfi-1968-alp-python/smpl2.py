"""SMPL2: retain the original tableau and update an explicit inverse."""

from __future__ import annotations

import numpy as np

from pfi_core import (
    FIXED_PIVOTS_ONE_BASED,
    INITIAL_BASIS,
    eta_matrix,
    format_basis,
    format_vector,
    initial_tableau,
    make_eta_factor,
)


def run() -> tuple[np.ndarray, np.ndarray, list[int]]:
    tableau = initial_tableau()
    inverse = np.eye(tableau.shape[0], dtype=np.float64)
    beta = tableau[:, -1].copy()
    basis = list(INITIAL_BASIS)

    for column, pivot_row in FIXED_PIVOTS_ONE_BASED[:3]:
        column -= 1
        pivot_row -= 1
        basis[pivot_row] = column
        direction = inverse @ tableau[:, column]
        factor = make_eta_factor(direction, pivot_row)
        elementary = eta_matrix(factor)
        inverse = elementary @ inverse
        beta = elementary @ beta

    beta[1] -= 1
    column, pivot_row = FIXED_PIVOTS_ONE_BASED[3]
    column -= 1
    pivot_row -= 1
    basis[pivot_row] = column
    direction = inverse @ tableau[:, column]
    elementary = eta_matrix(make_eta_factor(direction, pivot_row))
    inverse = elementary @ inverse
    beta = elementary @ beta
    return inverse, beta, basis


def main() -> None:
    inverse, beta, basis = run()
    print("SMPL2: explicit basis inverse")
    print(f"basis={format_basis(basis)}")
    print(f"beta={format_vector(beta)}")
    print("inverse:")
    print(np.array2string(inverse, precision=4, suppress_small=True))


if __name__ == "__main__":
    main()
