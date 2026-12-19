import numpy as np
import pytest

from corner_flow_reconstruction import (
    adi_step,
    build_corner_flow_problem,
    solve_corner_flow,
)


def _direct_steady_solution(values, active, fixed):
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
            elif fixed[neighbor]:
                rhs[index] += values[neighbor]
            else:
                matrix[index, index] -= 1

    return np.linalg.solve(matrix, rhs)


def test_corner_reconstruction_converges_to_the_discrete_laplace_solution():
    initial, active, fixed = build_corner_flow_problem()
    solution, iterations = solve_corner_flow()

    assert iterations > 0
    assert solution.shape == (9, 9)
    assert active.sum() == 45
    assert [active[row].sum() for row in range(1, 8)] == [5, 5, 7, 7, 7, 7, 7]
    assert fixed.sum() == 10
    np.testing.assert_array_equal(initial[0, 1:6], np.ones(5))
    np.testing.assert_array_equal(initial[3:8, 8], np.zeros(5))
    np.testing.assert_array_equal(solution[~active], initial[~active])
    np.testing.assert_allclose(
        solution[active],
        _direct_steady_solution(solution, active, fixed),
        atol=1e-9,
    )


def test_adi_step_rejects_mismatched_mask():
    values, active, fixed = build_corner_flow_problem()

    with pytest.raises(ValueError, match="match in 2D"):
        adi_step(values, active[:-1], fixed)
