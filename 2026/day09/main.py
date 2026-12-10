from shared import (
    ORTHOGONAL,
    Point,
    add,
    check_example_blocks,
    in_bounds,
    iter_cells,
    print_answer,
    print_heading,
    read_input_lines,
    setup_tracebacks,
    trace,
)

PRINT_COSTS: dict[str, int] = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

# Directions each tile shapre opens toward:
# up=(-1, 0), right=(0, 1), down=(1, 0), left=(0, -1)
TILE_CONNECTIONS: dict[str, frozenset[Point]] = {
    "|": frozenset({(-1, 0), (1, 0)}),
    "-": frozenset({(0, -1), (0, 1)}),
    "F": frozenset({(1, 0), (0, 1)}),
    "7": frozenset({(1, 0), (0, -1)}),
    "L": frozenset({(-1, 0), (0, 1)}),
    "J": frozenset({(-1, 0), (0, -1)}),
}

OPPOSITE_DIR: dict[Point, Point] = {
    (-1, 0): (1, 0),
    (1, 0): (-1, 0),
    (0, -1): (0, 1),
    (0, 1): (0, -1),
}

type Board = list[list[str]]
type CellPoint = tuple[str, Point]

EXPECTED: list[int] = [290521, 50104, 1853455]


def _current_tile(grid: Board, deduced: dict[Point, str], pt: Point) -> str:
    return deduced.get(pt, grid[pt[0]][pt[1]])


def _deduce_tile(grid: Board, deduced: dict[Point, str], pt: Point) -> str | None:
    required: set[Point] = set()
    forbidden: set[Point] = set()

    for direction in ORTHOGONAL:
        neighbor = add(pt, direction)
        if not in_bounds(grid, neighbor):
            forbidden.add(direction)
            continue

        n_tile = _current_tile(grid, deduced, neighbor)
        if n_tile == ".":
            continue
        if n_tile == "#":
            forbidden.add(direction)
            continue

        n_dirs = TILE_CONNECTIONS[n_tile]
        if OPPOSITE_DIR[direction] in n_dirs:
            required.add(direction)
        else:
            forbidden.add(direction)

    allowed = set(ORTHOGONAL) - forbidden
    if len(required) > 2 or len(allowed) < 2:
        return None

    candidates = [
        shape
        for shape, dirs in TILE_CONNECTIONS.items()
        if required.issubset(dirs) and dirs.issubset(allowed)
    ]
    return candidates[0] if len(candidates) == 1 else None


def part1(lines: list[str]) -> int:
    grid: Board = [list(line) for line in lines]
    if not grid or not grid[0]:
        return 0

    deduced: dict[Point, str] = {}
    trace(f"Grid size: {len(grid)}x{len(grid[0])}")

    while True:
        changed = False
        for point, _ in iter_cells(grid):
            if _current_tile(grid, deduced, point) != ".":
                continue
            shape = _deduce_tile(grid, deduced, point)
            if shape is not None:
                deduced[point] = shape
                changed = True
                trace(f"Deduced {shape} at {point}")
        if not changed:
            break

    total = 0
    for (row, col), _ in iter_cells(grid):
        tile = _current_tile(grid, deduced, (row, col))
        if tile in PRINT_COSTS:
            position_factor = 1 + row + (1000 * col)
            total += PRINT_COSTS[tile] * position_factor

    return total


if __name__ == "__main__":
    setup_tracebacks(show_locals=True)
    print_heading("Day 09")
    check_example_blocks(
        part_num=1, solve=part1, expected=EXPECTED, parser=str.splitlines
    )
    print_answer(part_num=1, answer=part1(read_input_lines()))
