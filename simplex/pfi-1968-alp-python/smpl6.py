"""SMPL6: add the ratio test to choose the leaving row."""

from __future__ import annotations

import numpy as np

from pfi_core import (
    INITIAL_BASIS,
    VARIABLE_TYPES,
    EtaTape,
    choose_entering_column,
    choose_leaving_row,
    format_basis,
    format_vector,
    initial_tableau,
    make_eta_factor,
    pricing_form,
)


def run() -> tuple[
    np.ndarray, list[int], np.ndarray, EtaTape, list[tuple[int, int]]
]:
    tableau = initial_tableau()
    beta = tableau[:, -1].copy()
    basis = list(INITIAL_BASIS)
    status = np.array([1, 1, 1, 1, 1, 0, 0, 0, 0, 0], dtype=np.int64)
    tape = EtaTape(dimension=tableau.shape[0])
    pivots: list[tuple[int, int]] = []

    for _ in range(4):
        form = pricing_form(beta, basis)
        prices = tape.btran(form) @ tableau[:, : len(VARIABLE_TYPES)]
        column = choose_entering_column(prices, status)
        status[column] = 1

        direction = tape.ftran(tableau[:, column])
        pivot_row = choose_leaving_row(beta, direction, basis)
        pivots.append((column + 1, pivot_row + 1))

        outgoing_column = basis[pivot_row]
        status[outgoing_column] = 0
        if outgoing_column == 9:
            status[outgoing_column] = 2
            beta[pivot_row] -= 1
        basis[pivot_row] = column

        factor = make_eta_factor(direction, pivot_row)
        tape.append(factor)
        beta = factor.apply_to_column(beta)

    return beta, basis, status, tape, pivots


def main() -> None:
    beta, basis, status, tape, pivots = run()
    print("SMPL6: BTRAN pricing and ratio-test pivots")
    print(f"pivots={pivots}  # (entering column, leaving row)")
    print(f"eta_factors={len(tape.factors)}")
    print(f"basis={format_basis(basis)}")
    print(f"beta={format_vector(beta)}")
    print(f"status={status.tolist()}")


if __name__ == "__main__":
    main()
