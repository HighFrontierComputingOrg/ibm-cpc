import numpy as np

import smpl1
import smpl2
import smpl3
import smpl4
import smpl5
import smpl6
from pfi_core import EtaTape, eta_matrix, make_eta_factor

EXPECTED_BASIS = [0, 4, 7, 3, 5]
EXPECTED_BETA = np.array([190, 0.6, 100 / 3, 120, 120], dtype=np.float64)


def assert_solution(beta: np.ndarray, basis: list[int]) -> None:
    assert basis == EXPECTED_BASIS
    np.testing.assert_allclose(beta, EXPECTED_BETA, atol=1e-6)


def test_eta_tape_applies_factors_in_opposite_orders_for_ftran_and_btran() -> None:
    tape = EtaTape(dimension=3)
    factors = [
        make_eta_factor(np.array([2.0, 4.0, 1.0]), 0),
        make_eta_factor(np.array([1.0, -3.0, 2.0]), 2),
    ]
    for factor in factors:
        tape.append(factor)

    product = eta_matrix(factors[1]) @ eta_matrix(factors[0])
    column = np.array([3.0, 2.0, -1.0])
    row = np.array([-2.0, 5.0, 1.0])

    np.testing.assert_allclose(tape.ftran(column), product @ column)
    np.testing.assert_allclose(tape.btran(row), row @ product)


def test_all_stages_reproduce_the_reference_solution() -> None:
    tableau, basis = smpl1.run()
    assert_solution(tableau[:, -1], basis)

    _, beta, basis = smpl2.run()
    assert_solution(beta, basis)

    beta, basis, _ = smpl3.run()
    assert_solution(beta, basis)

    beta, basis, _, _ = smpl4.run()
    assert_solution(beta, basis)

    beta, basis, _, _, _ = smpl5.run()
    assert_solution(beta, basis)

    beta, basis, _, _, _ = smpl6.run()
    assert_solution(beta, basis)


def test_smpl5_selects_reference_entering_columns() -> None:
    _, _, _, _, entering_columns = smpl5.run()

    assert entering_columns == [6, 8, 10, 5]


def test_smpl6_selects_reference_pivots() -> None:
    _, _, _, _, pivots = smpl6.run()

    assert pivots == [(6, 5), (8, 3), (10, 2), (5, 2)]
