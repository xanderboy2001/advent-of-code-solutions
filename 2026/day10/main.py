from __future__ import annotations

import heapq
from collections import deque
from math import prod

from shared import (
    ORTHOGONAL,
    Grid,
    Point,
    check_example_blocks,
    find_all,
    neighbors,
    print_answer,
    print_heading,
    read_input_blocks,
    to_grid,
    trace,
)

EXPECTED_1 = [28, 36, 48]
EXPECTED_2 = [21, 16, 34]


def _shortest_distances_from(start: Point, grid: Grid) -> dict[Point, int]:
    """Shortest step count from ``start`` to each reachable non-'#' cell."""
    dist: dict[Point, int] = {start: 0}
    queue: deque[Point] = deque([start])

    while queue:
        curr = queue.popleft()
        next_dist = dist[curr] + 1
        for nxt in neighbors(grid, curr):
            if nxt not in dist and grid[nxt[0]][nxt[1]] != "#":
                dist[nxt] = next_dist
                queue.append(nxt)

    return dist


def _min_assignment_cost(
    robot_idx: int,
    used_shelters: set[Point],
    cost_matrix: list[list[tuple[int, Point]]],
    current_cost: int,
    best_cost: int | None,
) -> int | None:
    """Pruned search assigning each robot to a distinct shelter."""
    if best_cost is not None and current_cost >= best_cost:
        return best_cost

    if robot_idx == len(cost_matrix):
        return current_cost

    for steps, shelter in cost_matrix[robot_idx]:
        if shelter in used_shelters:
            continue
        used_shelters.add(shelter)
        best_cost = _min_assignment_cost(
            robot_idx + 1,
            used_shelters,
            cost_matrix,
            current_cost + steps,
            best_cost,
        )
        used_shelters.remove(shelter)

    return best_cost


def _build_region_tables(
    grid: Grid,
) -> tuple[dict[Point, int], list[list[int]], list[int], set[int]]:
    """Index non-'#' cells and precompute per-direction step targets and shelter distances."""
    rows = len(grid)
    cols = len(grid[0]) if rows else 0

    point_to_idx: dict[Point, int] = {}
    idx_to_point: list[Point] = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#":
                point_to_idx[(r, c)] = len(idx_to_point)
                idx_to_point.append((r, c))

    n_cells = len(idx_to_point)
    # move_table[d_idx][cell_idx] -> destination cell_idx (or cell_idx if blocked)
    move_table: list[list[int]] = []
    for dr, dc in ORTHOGONAL:
        row_moves = [0] * n_cells
        for idx, (r, c) in enumerate(idx_to_point):
            nr, nc = r + dr, c + dc
            nxt_idx = point_to_idx.get((nr, nc))
            row_moves[idx] = nxt_idx if nxt_idx is not None else idx
        move_table.append(row_moves)

    shelter_indices = {
        point_to_idx[pt] for pt in find_all(grid, "S") if pt in point_to_idx
    }

    # Multi-source BFS backward from all shelters to get exact min steps to any shelter
    min_to_shelter = [-1] * n_cells
    q: deque[int] = deque()
    for s_idx in shelter_indices:
        min_to_shelter[s_idx] = 0
        q.append(s_idx)

    # Reverse adjacency for shortest path to nearest shelter
    rev_adj: list[list[int]] = [[] for _ in range(n_cells)]
    for d_idx in range(len(ORTHOGONAL)):
        for src in range(n_cells):
            dst = move_table[d_idx][src]
            if dst != src:
                rev_adj[dst].append(src)

    while q:
        curr = q.popleft()
        nd = min_to_shelter[curr] + 1
        for prev in rev_adj[curr]:
            if min_to_shelter[prev] == -1:
                min_to_shelter[prev] = nd
                q.append(prev)

    return point_to_idx, move_table, min_to_shelter, shelter_indices


def _broadcast_step(
    state: tuple[int, ...],
    dir_idx: int,
    move_table: list[list[int]],
) -> tuple[int, ...]:
    """Advance all robots (as cell indices) in ``dir_idx`` without collisions."""
    moves = move_table[dir_idx]
    dr, dc = ORTHOGONAL[dir_idx]

    # Process robots farthest along the movement direction first so leaders move before followers
    if dr == 1:
        ordered = sorted(state, reverse=True)
    elif dr == -1:
        ordered = sorted(state)
    elif dc == 1:
        ordered = sorted(state, reverse=True)
    else:
        ordered = sorted(state)

    occupied = set(state)
    result: list[int] = []
    for pos in ordered:
        nxt = moves[pos]
        if nxt != pos and nxt not in occupied:
            occupied.remove(pos)
            occupied.add(nxt)
            result.append(nxt)
        else:
            result.append(pos)

    return tuple(sorted(result))


def solve_region_part1(grid: Grid) -> int:
    """Minimum instructions to place all robots in a region into distinct shelters."""
    robots = find_all(grid, "@")
    shelters = find_all(grid, "S")

    if not robots:
        return 0
    if len(shelters) < len(robots):
        msg = f"Not enough shelters ({len(shelters)}) for robots ({len(robots)})."
        raise ValueError(msg)

    cost_matrix: list[list[tuple[int, Point]]] = []
    for robot in robots:
        dist_map = _shortest_distances_from(robot, grid)
        reachable = [(dist_map[s], s) for s in shelters if s in dist_map]
        reachable.sort(key=lambda item: item[0])
        if not reachable:
            msg = f"Robot at {robot} cannot reach any shelter."
            raise ValueError(msg)
        cost_matrix.append(reachable)

    # Order robots with fewer reachable shelters first to prune dead ends early
    cost_matrix.sort(key=len)

    best = _min_assignment_cost(
        robot_idx=0,
        used_shelters=set(),
        cost_matrix=cost_matrix,
        current_cost=0,
        best_cost=None,
    )
    if best is None:
        msg = "No valid shelter assignment found without overlapping shelters."
        raise ValueError(msg)

    trace(f"Region min instructions: {best}")
    return best


def solve_region_part2(grid: Grid) -> int:
    """Minimum broadcast instructions so all robots occupy shelters simultaneously."""
    robot_pts = find_all(grid, "@")
    if not robot_pts:
        return 0

    point_to_idx, move_table, min_to_shelter, shelter_indices = _build_region_tables(
        grid
    )
    start = tuple(sorted(point_to_idx[pt] for pt in robot_pts))

    if all(idx in shelter_indices for idx in start):
        return 0

    for idx in start:
        if min_to_shelter[idx] == -1:
            msg = "A robot cannot reach any shelter in broadcast mode."
            raise ValueError(msg)

    def heuristic(st: tuple[int, ...]) -> int:
        return max(min_to_shelter[idx] for idx in st)

    best_g: dict[tuple[int, ...], int] = {start: 0}
    heap: list[tuple[int, int, tuple[int, ...]]] = [(heuristic(start), 0, start)]

    while heap:
        _, g, state = heapq.heappop(heap)
        if g > best_g.get(state, g):
            continue

        next_g = g + 1
        for dir_idx in range(len(ORTHOGONAL)):
            next_state = _broadcast_step(state, dir_idx, move_table)
            if next_state in best_g and best_g[next_state] <= next_g:
                continue
            if all(idx in shelter_indices for idx in next_state):
                trace(f"Region part 2 solved in {next_g} broadcast steps")
                return next_g
            best_g[next_state] = next_g
            heapq.heappush(heap, (next_g + heuristic(next_state), next_g, next_state))

    msg = "No broadcast sequence found placing all robots in shelters simultaneously."
    raise ValueError(msg)


def part1(blocks: list[str]) -> int:
    region_totals = [solve_region_part1(to_grid(block)) for block in blocks]
    result = prod(region_totals)
    trace(f"Region totals: {region_totals} -> product: {result}")
    return result


def part2(blocks: list[str]) -> int:
    region_totals = [solve_region_part2(to_grid(block)) for block in blocks]
    result = prod(region_totals)
    trace(f"Region totals: {region_totals} -> product: {result}")
    return result


if __name__ == "__main__":
    print_heading("Day 10")
    check_example_blocks(
        part_num=1,
        solve=solve_region_part1,
        expected=EXPECTED_1,
        parser=to_grid,
    )
    print_answer(part_num=1, answer=part1(read_input_blocks()))
    check_example_blocks(
        part_num=2, solve=solve_region_part2, expected=EXPECTED_2, parser=to_grid
    )
    print_answer(part_num=2, answer=part2(read_input_blocks()))
