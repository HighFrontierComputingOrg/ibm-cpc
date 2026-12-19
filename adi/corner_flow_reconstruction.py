"""Small ADI reconstruction inspired by a 1955 Douglas-Peaceman example."""

import numpy as np


def build_corner_flow_problem():
    values = np.zeros((6, 6), dtype=float)
    values[0, :] = 1.0

    active = np.zeros(values.shape, dtype=bool)
    active[1:5, 1:5] = np.array(
        [
            [True, True, True, True],
            [True, True, True, True],
            [True, True, False, False],
            [True, True, False, False],
        ]
    )
    return values, active


def _segments(line_mask):
    positions = np.flatnonzero(line_mask)
    if positions.size == 0:
        return []
    breaks = np.flatnonzero(np.diff(positions) > 1) + 1
    return np.split(positions, breaks)


def _tridiagonal_matrix(size, step):
    matrix = np.eye(size) * (1 + 2 * step)
    for index in range(size - 1):
        matrix[index, index + 1] = -step
        matrix[index + 1, index] = -step
    return matrix


def _sweep(values, active, step, implicit_axis):
    result = values.copy()
    line_count = values.shape[0] if implicit_axis == 1 else values.shape[1]

    for line_index in range(1, line_count - 1):
        if implicit_axis == 1:
            line_mask = active[line_index, 1:-1]
        else:
            line_mask = active[1:-1, line_index]

        for segment in _segments(line_mask):
            positions = segment + 1
            if implicit_axis == 1:
                coordinates = (np.full(positions.size, line_index), positions)
                explicit_before = values[line_index - 1, positions]
                explicit_after = values[line_index + 1, positions]
                implicit_before = values[line_index, positions[0] - 1]
                implicit_after = values[line_index, positions[-1] + 1]
            else:
                coordinates = (positions, np.full(positions.size, line_index))
                explicit_before = values[positions, line_index - 1]
                explicit_after = values[positions, line_index + 1]
                implicit_before = values[positions[0] - 1, line_index]
                implicit_after = values[positions[-1] + 1, line_index]

            old_values = values[coordinates]
            rhs = old_values + step * (
                explicit_before - 2 * old_values + explicit_after
            )
            rhs[0] += step * implicit_before
            rhs[-1] += step * implicit_after

            matrix = _tridiagonal_matrix(positions.size, step)
            result[coordinates] = np.linalg.solve(matrix, rhs)

    return result


def adi_step(values, active, step=0.5):
    values = np.asarray(values, dtype=float)
    active = np.asarray(active, dtype=bool)
    if values.ndim != 2 or active.shape != values.shape:
        raise ValueError("Values and active mask must be matching 2D arrays.")
    if min(values.shape) < 3 or not active.any():
        raise ValueError("Problem must contain interior active nodes.")
    if active[0, :].any() or active[-1, :].any():
        raise ValueError("Active nodes must be inside the fixed boundary.")
    if active[:, 0].any() or active[:, -1].any():
        raise ValueError("Active nodes must be inside the fixed boundary.")
    if not np.isfinite(values).all():
        raise ValueError("Grid values must be finite.")
    if not np.isfinite(step) or step <= 0:
        raise ValueError("Step must be finite and positive.")

    after_x = _sweep(values, active, step, implicit_axis=1)
    return _sweep(after_x, active, step, implicit_axis=0)


def solve_corner_flow(step=0.5, tolerance=1e-10, max_iterations=100_000):
    values, active = build_corner_flow_problem()
    if not np.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("Tolerance must be finite and positive.")
    if max_iterations < 1:
        raise ValueError("Maximum iterations must be positive.")

    for iteration in range(1, max_iterations + 1):
        updated = adi_step(values, active, step)
        change = np.max(np.abs(updated[active] - values[active]))
        if change <= tolerance:
            return updated, iteration
        values = updated

    raise RuntimeError("ADI did not converge within the iteration limit.")


def main():
    values, iterations = solve_corner_flow()
    _, active = build_corner_flow_problem()
    print("Reconstructed ADI corner-flow example (not the paper's data)")
    print(f"Converged after {iterations} ADI iterations on 12 active nodes.")
    for row_index, row in enumerate(values):
        cells = []
        for column_index, value in enumerate(row):
            is_interior = (
                0 < row_index < values.shape[0] - 1
                and 0 < column_index < values.shape[1] - 1
            )
            if is_interior and not active[row_index, column_index]:
                cells.append("   X  ")
            else:
                cells.append(f"{value:6.3f}")
        print("".join(cells))


if __name__ == "__main__":
    main()
