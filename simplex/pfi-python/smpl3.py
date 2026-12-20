"""SMPL3: store eta factors and use forward FTRAN."""

from __future__ import annotations

import numpy as np

from pfi_core import (
    FIXED_PIVOTS_ONE_BASED,
    INITIAL_BASIS,
    EtaTape,
    format_basis,
    format_vector,
    initial_tableau,
    make_eta_factor,
)


def run() -> tuple[np.ndarray, list[int], EtaTape]:
    tableau = initial_tableau()
    beta = tableau[:, -1].copy()
    basis = list(INITIAL_BASIS)
    tape = EtaTape(dimension=tableau.shape[0])

    for column, pivot_row in FIXED_PIVOTS_ONE_BASED[:3]:
        column -= 1
        pivot_row -= 1
        direction = tape.ftran(tableau[:, column])
        factor = make_eta_factor(direction, pivot_row)
        tape.append(factor)
        beta = factor.apply_to_column(beta)
        basis[pivot_row] = column

    beta[1] -= 1
    column, pivot_row = FIXED_PIVOTS_ONE_BASED[3]
    column -= 1
    pivot_row -= 1
    direction = tape.ftran(tableau[:, column])
    factor = make_eta_factor(direction, pivot_row)
    tape.append(factor)
    beta = factor.apply_to_column(beta)
    basis[pivot_row] = column
    return beta, basis, tape


def main() -> None:
    beta, basis, tape = run()
    print("SMPL3: eta tape and forward FTRAN")
    print(f"eta_factors={len(tape.factors)}")
    print(f"basis={format_basis(basis)}")
    print(f"beta={format_vector(beta)}")


if __name__ == "__main__":
    main()
