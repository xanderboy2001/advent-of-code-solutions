from shared import (
    ORTHOGONAL,
    Point,
    add,
    check_example_blocks,
    in_bounds,
    iter_cells,
    print_answer,
    print_heading,
    read_input_grid,
    to_grid,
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

# Reverse lookup: a set of two directions -> the tile shape
SHAPE_FOR_DIRS: dict[frozenset[Point], str] = {
    dirs: shape for shape, dirs in TILE_CONNECTIONS.items()
}

OPPOSITE_DIR: dict[Point, Point] = {
    (-1, 0): (1, 0),
    (1, 0): (-1, 0),
    (0, -1): (0, 1),
    (0, 1): (0, -1),
}

type Board = list[list[str]]
type PointDict = dict[Point, str]
type Edge = tuple[Point, Point]

EXPECTED_1: list[int] = [290521, 50104, 1853455]
EXPECTED_2: list[int] = [662985, 50104, 2663193]


# --- Part 1 ---


def _current_tile(grid: Board, deduced: PointDict, pt: Point) -> str:
    return deduced.get(pt, grid[pt[0]][pt[1]])


def _deduce_tile(grid: Board, deduced: PointDict, pt: Point) -> str | None:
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


def _deduce_grid(grid) -> PointDict:
    deduced: PointDict = {}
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
            return deduced


def _calculate_cost(grid: Board, deduced: PointDict) -> int:
    total = 0
    for (row, col), _ in iter_cells(grid):
        tile = _current_tile(grid, deduced, (row, col))
        if tile in PRINT_COSTS:
            position_factor = 1 + row + (1000 * col)
            total += PRINT_COSTS[tile] * position_factor

    return total


# --- Part 2 ---


class Contradiction(Exception):
    """Raised when the current set of choices can't lead to a valid loop."""


def _edge(a: Point, b: Point) -> Edge:
    return (a, b) if a < b else (b, a)


class LoopState:
    def __init__(self, grid: Board) -> None:
        self.grid = grid
        self.cells: list[Point] = [pt for pt, tile in iter_cells(grid) if tile != "#"]
        # edges touching each cell (only to other non-# cells)
        self.cell_edges: dict[Point, list[Edge]] = {pt: [] for pt in self.cells}
        # None = unknown, True = ON, False = OFF
        self.edges: dict[Edge, bool | None] = {}
        for pt in self.cells:
            for direction in ORTHOGONAL:
                nb = add(pt, direction)
                if in_bounds(grid, nb) and grid[nb[0]][nb[1]] != "#":
                    e = _edge(pt, nb)
                    self.cell_edges[pt].append(e)
                    self.edges[e] = None
        # end_of[x] = other end of path whose end is x
        self.end_of: dict[Point, Point] = {}
        self.on_count = 0
        self.queue: list[Point] = []

    def copy(self) -> LoopState:
        new = LoopState.__new__(LoopState)
        new.grid = self.grid
        new.cells = self.cells
        new.cell_edges = self.cell_edges
        new.edges = dict(self.edges)
        new.end_of = dict(self.end_of)
        new.on_count = self.on_count
        new.queue = list(self.queue)
        return new

    def _counts(self, pt: Point) -> tuple[int, int]:
        on = off = 0
        for e in self.cell_edges[pt]:
            v = self.edges[e]
            if v is True:
                on += 1
            elif v is False:
                off += 1
        return on, off

    def set_edge(self, e: Edge, value: bool) -> None:
        current = self.edges[e]
        if current is value:
            return
        if current is not None:
            raise Contradiction
        self.edges[e] = value
        a, b = e
        self.queue.extend((a, b))
        if value:
            self._join(a, b)

    def _join(self, a: Point, b: Point) -> None:
        """Track path ends so we can stop small loops from closing."""
        self.on_count += 1
        end_a = self.end_of.pop(a, a)
        end_b = self.end_of.pop(b, b)
        if end_a == b:
            # This edge closed a loop. Only allowed if it uses every cell.
            if self.on_count != len(self.cells):
                raise Contradiction
            return
        self.end_of[end_a] = end_b
        self.end_of[end_b] = end_a
        # If the two new ends are neighbors, joining them would close a
        # loop too early, so that edge must be OFF.
        closing = _edge(end_a, end_b)
        if (
            closing in self.edges
            and self.on_count + 1 < len(self.cells)
            and self.edges[closing] is None
        ):
            self.set_edge(closing, False)

    def propagate(self) -> None:
        while self.queue:
            pt = self.queue.pop()
            on, off = self._counts(pt)
            total = len(self.cell_edges[pt])
            if on > 2 or total - off < 2:
                raise Contradiction
            if on == 2:
                for e in self.cell_edges[pt]:
                    if self.edges[e] is None:
                        self.set_edge(e, False)
            elif total - off == 2:
                for e in self.cell_edges[pt]:
                    if self.edges[e] is None:
                        self.set_edge(e, True)

    def apply_known_tiles(self) -> None:
        for pt in self.cells:
            tile = self.grid[pt[0]][pt[1]]
            if tile == ".":
                self.queue.append(pt)
                continue
            dirs = TILE_CONNECTIONS[tile]
            for direction in ORTHOGONAL:
                nb = add(pt, direction)
                e = _edge(pt, nb)
                if direction in dirs:
                    if e not in self.edges:
                        raise Contradiction
                    self.set_edge(e, True)
                elif e in self.edges:
                    self.set_edge(e, False)

    def pick_unknown_edge(self) -> Edge | None:
        best: Edge | None = None
        best_score = -1
        for pt in self.cells:
            on, off = self._counts(pt)
            unknown = len(self.cell_edges[pt]) - on - off
            if unknown == 0:
                continue
            score = on * 10 + off  # prefer cells closest to being decided
            if score > best_score:
                best_score = score
                best = next(e for e in self.cell_edges[pt] if self.edges[e] is None)
        return best

    def to_shapes(self) -> PointDict:
        shapes: PointDict = {}
        for pt in self.cells:
            dirs = frozenset(
                (other[0] - pt[0], other[1] - pt[1])
                for e in self.cell_edges[pt]
                if self.edges[e]
                for other in e
                if other != pt
            )
            shapes[pt] = SHAPE_FOR_DIRS[dirs]
        return shapes


def _solve_loop(grid: Board) -> PointDict | None:
    state = LoopState(grid)
    try:
        state.apply_known_tiles()
        state.propagate()
    except Contradiction:
        return None

    # Depth-first search over guesses, using an explicit stack (no recursion)
    stack: list[LoopState] = [state]
    guesses = 0
    while stack:
        state = stack.pop()
        e = state.pick_unknown_edge()
        if e is None:
            if state.on_count == len(state.cells):
                trace(f"Solved after {guesses} guesses")
                return state.to_shapes()
            continue
        guesses += 1
        for value in (False, True):  # True is popped (tried) first
            branch = state.copy()
            try:
                branch.set_edge(e, value)
                branch.propagate()
            except Contradiction:
                continue
            stack.append(branch)
    return None


def _build_solved_grid(grid: Board, deduced: PointDict) -> Board:
    return [
        [deduced.get((r, c), cell) for c, cell in enumerate(row)]
        for r, row in enumerate(grid)
    ]


def part1(grid: Board) -> int:
    if not grid or not grid[0]:
        return 0
    trace(f"Grid size: {len(grid)}x{len(grid[0])}")
    deduced = _deduce_grid(grid)
    return _calculate_cost(grid, deduced)


def part2(grid: Board) -> int:
    if not grid or not grid[0]:
        return 0
    trace(f"Grid size: {len(grid)}x{len(grid[0])}")
    solved = _solve_loop(grid)
    if solved is None:
        return 0
    return _calculate_cost(grid, solved)


if __name__ == "__main__":
    print_heading("Day 09")
    check_example_blocks(part_num=1, solve=part1, expected=EXPECTED_1, parser=to_grid)
    print_answer(part_num=1, answer=part1(read_input_grid()))
    check_example_blocks(part_num=2, solve=part2, expected=EXPECTED_2, parser=to_grid)
    print_answer(part_num=2, answer=part2(read_input_grid()))
