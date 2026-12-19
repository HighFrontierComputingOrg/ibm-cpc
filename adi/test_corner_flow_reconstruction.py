import numpy as np
import pytest

from corner_flow_reconstruction import (
    adi_step,
    build_corner_flow_problem,
    solve_corner_flow,
)


def _direct_steady_solution(values, active):
    positions = list(zip(*np.nonzero(active), strict=True))
    indices = {position: index for index, position in enumerate(positions)}
    matrix = np.zeros((len(positions), len(positions)), dtype=float)
    rhs = np.zeros(len(positions), dtype=float)

    for index, (row, column) in enumerate(positions):
        matrix[index, index] = 4
        for neighbor in (
            (row - 1, column),
            (row + 1, column),
            (row, column - 1),
            (row, column + 1),
        ):
            if neighbor in indices:
                matrix[index, indices[neighbor]] = -1
            else:
                rhs[index] += values[neighbor]

    return np.linalg.solve(matrix, rhs)


def test_corner_reconstruction_converges_to_the_discrete_laplace_solution():
    initial, active = build_corner_flow_problem()
    solution, iterations = solve_corner_flow()

    assert iterations > 0
    assert active.sum() == 12
    np.testing.assert_array_equal(solution[~active], initial[~active])
    np.testing.assert_allclose(
        solution[active],
        _direct_steady_solution(solution, active),
        atol=1e-9,
    )


def test_adi_step_rejects_mismatched_mask():
    values, active = build_corner_flow_problem()

    with pytest.raises(ValueError, match="matching 2D arrays"):
        adi_step(values, active[:-1])
