"""Reconstruction of the CPC corner-flow ADI example shown in Peaceman's 1990 review."""

import numpy as np


def build_corner_flow_problem():
    values = np.zeros((9, 9), dtype=float)
    fixed = np.zeros(values.shape, dtype=bool)
    values[0, 1:6] = 1.0
    fixed[0, 1:6] = True
    fixed[3:8, 8] = True

    active = np.zeros(values.shape, dtype=bool)
    active[1:8, 1:8] = np.array(
        [
            [True, True, True, True, True, False, False],
            [True, True, True, True, True, False, False],
            [True, True, True, True, True, True, True],
            [True, True, True, True, True, True, True],
            [True, True, True, True, True, True, True],
            [True, True, True, True, True, True, True],
            [True, True, True, True, True, True, True],
        ]
    )
    return values, active, fixed


def _segments(line_mask):
    positions = np.flatnonzero(line_mask)
    if positions.size == 0:
        return []
    breaks = np.flatnonzero(np.diff(positions) > 1) + 1
    return np.split(positions, breaks)


def _tridiagonal_matrix(diagonal, step):
    matrix = np.diag(diagonal)
    size = len(diagonal)
    for index in range(size - 1):
        matrix[index, index + 1] = -step
        matrix[index + 1, index] = -step
    return matrix


def _neighbor_values(values, active, fixed, sources, neighbors):
    return np.array(
        [
            values[neighbor]
            if active[neighbor] or fixed[neighbor]
            else values[source]
            for source, neighbor in zip(sources, neighbors, strict=True)
        ]
    )


def _sweep(values, active, fixed, step, implicit_axis):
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
                sources = list(zip(coordinates[0], coordinates[1], strict=True))
                explicit_before = [(line_index - 1, position) for position in positions]
                explicit_after = [(line_index + 1, position) for position in positions]
                implicit_before = (line_index, positions[0] - 1)
                implicit_after = (line_index, positions[-1] + 1)
            else:
                coordinates = (positions, np.full(positions.size, line_index))
                sources = list(zip(coordinates[0], coordinates[1], strict=True))
                explicit_before = [(position, line_index - 1) for position in positions]
                explicit_after = [(position, line_index + 1) for position in positions]
                implicit_before = (positions[0] - 1, line_index)
                implicit_after = (positions[-1] + 1, line_index)

            old_values = values[coordinates]
            explicit_before = _neighbor_values(
                values, active, fixed, sources, explicit_before
            )
            explicit_after = _neighbor_values(
                values, active, fixed, sources, explicit_after
            )
            rhs = old_values + step * (
                explicit_before - 2 * old_values + explicit_after
            )

            diagonal = np.full(positions.size, 1 + 2 * step)
            for offset, neighbor in ((0, implicit_before), (-1, implicit_after)):
                if fixed[neighbor]:
                    rhs[offset] += step * values[neighbor]
                else:
                    diagonal[offset] -= step

            matrix = _tridiagonal_matrix(diagonal, step)
            result[coordinates] = np.linalg.solve(matrix, rhs)

    return result


def adi_step(values, active, fixed, step=0.5):
    values = np.asarray(values, dtype=float)
    active = np.asarray(active, dtype=bool)
    fixed = np.asarray(fixed, dtype=bool)
    if (
        values.ndim != 2
        or active.shape != values.shape
        or fixed.shape != values.shape
    ):
        raise ValueError("Values, active mask, and fixed mask must match in 2D.")
    if min(values.shape) < 3 or not active.any():
        raise ValueError("Problem must contain interior active nodes.")
    if not fixed.any() or np.any(active & fixed):
        raise ValueError("Problem needs separate active and fixed nodes.")
    if active[0, :].any() or active[-1, :].any():
        raise ValueError("Active nodes must be inside the fixed boundary.")
    if active[:, 0].any() or active[:, -1].any():
        raise ValueError("Active nodes must be inside the fixed boundary.")
    if not np.isfinite(values).all():
        raise ValueError("Grid values must be finite.")
    if not np.isfinite(step) or step <= 0:
        raise ValueError("Step must be finite and positive.")

    after_x = _sweep(values, active, fixed, step, implicit_axis=1)
    return _sweep(after_x, active, fixed, step, implicit_axis=0)


def solve_corner_flow(step=0.5, tolerance=1e-10, max_iterations=100_000):
    values, active, fixed = build_corner_flow_problem()
    if not np.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("Tolerance must be finite and positive.")
    if max_iterations < 1:
        raise ValueError("Maximum iterations must be positive.")

    for iteration in range(1, max_iterations + 1):
        updated = adi_step(values, active, fixed, step)
        change = np.max(np.abs(updated[active] - values[active]))
        if change <= tolerance:
            return updated, iteration
        values = updated

    raise RuntimeError("ADI did not converge within the iteration limit.")


def main():
    values, iterations = solve_corner_flow()
    _, active, fixed = build_corner_flow_problem()
    print("Reconstructed CPC ADI corner-flow example")
    print("9x9 grid, including boundaries; 45 active nodes.")
    print(f"Converged after {iterations} ADI iterations.")
    for row_index, row in enumerate(values):
        cells = []
        for column_index, value in enumerate(row):
            if active[row_index, column_index] or fixed[row_index, column_index]:
                cells.append(f"{value:6.3f}")
            elif (
                0 < row_index < values.shape[0] - 1
                and 0 < column_index < values.shape[1] - 1
            ):
                cells.append("   X  ")
            else:
                cells.append("   -  ")
        print("".join(cells))


if __name__ == "__main__":
    main()
