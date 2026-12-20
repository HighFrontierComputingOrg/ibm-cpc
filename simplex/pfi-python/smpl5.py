"""SMPL5: use BTRAN prices to select the entering column."""

from __future__ import annotations

import numpy as np

from pfi_core import (
    INITIAL_BASIS,
    VARIABLE_TYPES,
    EtaTape,
    choose_entering_column,
    format_basis,
    format_vector,
    initial_tableau,
    make_eta_factor,
    pricing_form,
)


def run() -> tuple[np.ndarray, list[int], np.ndarray, EtaTape, list[int]]:
    tableau = initial_tableau()
    beta = tableau[:, -1].copy()
    basis = list(INITIAL_BASIS)
    status = np.array([1, 1, 1, 1, 1, 0, 0, 0, 0, 0], dtype=np.int64)
    tape = EtaTape(dimension=tableau.shape[0])
    entering_columns: list[int] = []

    for one_based_row in (5, 3, 2, 2):
        pivot_row = one_based_row - 1
        form = pricing_form(beta, basis)
        prices = tape.btran(form) @ tableau[:, : len(VARIABLE_TYPES)]
        column = choose_entering_column(prices, status)
        entering_columns.append(column + 1)

        status[column] = 1
        status[pivot_row] = 0
        basis[pivot_row] = column
        if column == 4:
            status[9] = 2
            beta[1] -= 1

        direction = tape.ftran(tableau[:, column])
        factor = make_eta_factor(direction, pivot_row)
        tape.append(factor)
        beta = factor.apply_to_column(beta)

    return beta, basis, status, tape, entering_columns


def main() -> None:
    beta, basis, status, tape, entering_columns = run()
    print("SMPL5: BTRAN pricing chooses the entering column")
    print(f"entering_columns={entering_columns}")
    print(f"eta_factors={len(tape.factors)}")
    print(f"basis={format_basis(basis)}")
    print(f"beta={format_vector(beta)}")
    print(f"status={status.tolist()}")


if __name__ == "__main__":
    main()
