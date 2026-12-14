"""Helpers for 2D grid puzzles.

Points are ``(row, col)`` tuples. Row 0 is the top line of the input and
column 0 is the leftmost character. Any sequence of sequences works as a
grid, including ``list[list[str]]`` and plain ``list[str]``.

Example:
    >>> grid = ["#.", ".S"]
    >>> find(grid, "S")
    (1, 1)
    >>> sorted(neighbors(grid, (0, 0)))
    [(0, 1), (1, 0)]
"""
from __future__ import annotations

from collections.abc import Iterator, Sequence
from typing import Final

type Point = tuple[int, int]
"""A ``(row, col)`` position in a grid."""

type Grid[T] = Sequence[Sequence[T]]
"""A read-only, rectangular 2D grid."""

type PointDict = dict[Point, str]

type Edge = tuple[Point, Point]

ORTHOGONAL: Final[tuple[Point, ...]] = ((-1, 0), (0, 1), (1, 0), (0, -1))
"""Offsets for up, right, down, and left."""

DIAGONAL: Final[tuple[Point, ...]] = ((-1, 1), (1, 1), (1, -1), (-1, -1))
"""Offsets for up-right, down-right, down-left, and up-left."""

ALL_DIRECTIONS: Final[tuple[Point, ...]] = ORTHOGONAL + DIAGONAL
"""All eight neighbor offsets."""


def add(point: Point, offset: Point) -> Point:
    """Add an offset to a point.

    Args:
        point: Starting ``(row, col)`` position.
        offset: ``(row, col)`` change to apply.

    Returns:
        The new position.
    """
    return point[0] + offset[0], point[1] + offset[1]


def in_bounds[T](grid: Grid[T], point: Point) -> bool:
    """Return whether a point lies inside the grid.

    Args:
        grid: The grid to check against.
        point: The ``(row, col)`` position to check.

    Returns:
        ``True`` if the point is a valid index into the grid.
    """
    row, col = point
    return 0 <= row < len(grid) and 0 <= col < len(grid[row])


def neighbors[T](
    grid: Grid[T], point: Point, *, diagonal: bool = False
) -> Iterator[Point]:
    """Yield the in-bounds neighbors of a point.

    Args:
        grid: The grid that limits which neighbors are valid.
        point: The ``(row, col)`` position whose neighbors are wanted.
        diagonal: If ``True``, include the four diagonal neighbors.

    Yields:
        Each neighboring ``(row, col)`` position inside the grid.
    """
    offsets = ALL_DIRECTIONS if diagonal else ORTHOGONAL
    for offset in offsets:
        candidate = add(point, offset)
        if in_bounds(grid, candidate):
            yield candidate


def iter_cells[T](grid: Grid[T]) -> Iterator[tuple[Point, T]]:
    """Yield every cell in the grid with its position, row by row.

    Args:
        grid: The grid to walk.

    Yields:
        ``((row, col), value)`` pairs.
    """
    for row, line in enumerate(grid):
        for col, value in enumerate(line):
            yield (row, col), value


def find_all[T](grid: Grid[T], value: T) -> list[Point]:
    """Find every position holding a value.

    Args:
        grid: The grid to search.
        value: The value to look for.

    Returns:
        Matching positions in row-by-row order. Empty if there are none.
    """
    return [point for point, cell in iter_cells(grid) if cell == value]


def find[T](grid: Grid[T], value: T) -> Point:
    """Find the first position holding a value.

    Args:
        grid: The grid to search.
        value: The value to look for, such as a start marker ``"S"``.

    Returns:
        The first matching position in row-by-row order.

    Raises:
        ValueError: If the value is not in the grid.
    """
    for point, cell in iter_cells(grid):
        if cell == value:
            return point
    msg = f"{value!r} not found in grid."
    raise ValueError(msg)


def _build_solved_grid(grid: Grid, deduced: PointDict) -> Grid:
    return [
        [deduced.get((r, c), cell) for c, cell in enumerate(row)]
        for r, row in enumerate(grid)
    ]
