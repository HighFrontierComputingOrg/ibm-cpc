"""SMPL4: add backward BTRAN for row pricing."""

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


def run() -> tuple[np.ndarray, list[int], EtaTape, list[float]]:
    tableau = initial_tableau()
    beta = tableau[:, -1].copy()
    basis = list(INITIAL_BASIS)
    tape = EtaTape(dimension=tableau.shape[0])
    pricing_checks: list[float] = []
    pricing_form = np.array([1, 0, 0, 0, 0], dtype=np.float64)

    for column, pivot_row in FIXED_PIVOTS_ONE_BASED[:3]:
        pricing_row = tape.btran(pricing_form)
        pricing_checks.append(float(pricing_row @ tableau[:, 6]))

        column -= 1
        pivot_row -= 1
        direction = tape.ftran(tableau[:, column])
        factor = make_eta_factor(direction, pivot_row)
        tape.append(factor)
        beta = factor.apply_to_column(beta)
        basis[pivot_row] = column

    pricing_row = tape.btran(pricing_form)
    pricing_checks.append(float(pricing_row @ tableau[:, 6]))

    beta[1] -= 1
    column, pivot_row = FIXED_PIVOTS_ONE_BASED[3]
    column -= 1
    pivot_row -= 1
    direction = tape.ftran(tableau[:, column])
    factor = make_eta_factor(direction, pivot_row)
    tape.append(factor)
    beta = factor.apply_to_column(beta)
    basis[pivot_row] = column
    return beta, basis, tape, pricing_checks


def main() -> None:
    beta, basis, tape, pricing_checks = run()
    print("SMPL4: eta tape, FTRAN, and reverse-order BTRAN")
    print("BTRAN price for column 7 before each pivot:")
    print(format_vector(np.asarray(pricing_checks, dtype=np.float64)))
    print(f"eta_factors={len(tape.factors)}")
    print(f"basis={format_basis(basis)}")
    print(f"beta={format_vector(beta)}")


if __name__ == "__main__":
    main()
