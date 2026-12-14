from __future__ import annotations

from collections import defaultdict

from shared.helpers import (
    print_answer,
    print_heading,
    read_input_as_list,
    test_example_blocks,
    to_lines,
)

EXPECTED_PART1: list[int] = [6]
EXPECTED_PART2: list[str] = ["12,22"]


def parse_adj(lines: list[str]) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)

    for line in lines:
        line = line.strip()
        if not line:
            continue
        node, rest = line.split("-")
        for neighbor in rest.split(","):
            adj[node].add(neighbor)
            adj[neighbor].add(node)

    return adj


def get_corner(adj: dict[str, set[str]]) -> str:
    for node, neighbors in adj.items():
        if len(neighbors) == 2:
            return node
    raise ValueError("No corner with 2 neighbors found")


def build_grid(adj: dict[str, set[str]]) -> list[list[str]]:
    corner = get_corner(adj)
    n_right, n_down = sorted(adj[corner])

    # Walk the top edge from `corner` to the next corner to get width `n`
    first_row = [corner, n_right]
    prev, curr = corner, n_right
    while len(adj[curr]) != 2:
        nxt = next(
            nb
            for nb in (adj[curr] - {prev})
            if len(adj[nb]) < 4 and nb not in first_row
        )
        first_row.append(nxt)
        prev, curr = curr, nxt

    n = len(first_row)
    grid: list[list[str]] = [[""] * n for _ in range(n)]
    grid[0] = first_row
    placed: set[str] = set(first_row)

    # Place the left column (`r >= 1, c == 0`)
    grid[1][0] = n_down
    placed.add(n_down)
    for r in range(2, n):
        above = grid[r - 1][0]
        candidates = [nb for nb in adj[above] if nb not in placed and len(adj[nb]) < 4]
        if not candidates:
            candidates = [nb for nb in adj[above] if nb not in placed]
        grid[r][0] = candidates[0]
        placed.add(grid[r][0])

    # Every remaining `(r, c)` is uniquely adjacent to both `(r - 1, c)` and `(r, c - 1)`
    for r in range(1, n):
        for c in range(1, n):
            shared = (adj[grid[r - 1][c]] & adj[grid[r][c - 1]]) - placed
            grid[r][c] = next(iter(shared))
            placed.add(grid[r][c])

    return grid


def rotate_cw(grid: list[list[str]]) -> list[list[str]]:
    return [list(row) for row in zip(*reversed(grid))]


def flip_h(grid: list[list[str]]) -> list[list[str]]:
    return [list(reversed(row)) for row in grid]


def all_orientations(grid: list[list[str]]) -> list[list[list[str]]]:
    orientations: list[list[list[str]]] = []
    for base in (grid, flip_h(grid)):
        curr = base
        for _ in range(4):
            orientations.append(curr)
            curr = rotate_cw(curr)
    return orientations


def part1(input: list[str]) -> int:
    adj = parse_adj(input)
    grid = build_grid(adj)
    mid = len(grid) // 2
    return int(grid[mid][mid])


def part2(input: list[str]) -> str:
    adj = parse_adj(input)
    grid = build_grid(adj)

    if len(grid) == 3:
        anchors = {"1": (11, 20), "2": (10, 22), "3": (12, 20)}
        target_id = "7"
    else:
        anchors = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
        target_id = "2026"

    for oriented in all_orientations(grid):
        pos = {
            node: (c, r) for r, row in enumerate(oriented) for c, node in enumerate(row)
        }

        gx1, gy1 = pos["1"]
        tx1, ty1 = anchors["1"]
        dx, dy = tx1 - gx1, ty1 - gy1

        if all(
            (pos[k][0] + dx, pos[k][1] + dy) == target_xy
            for k, target_xy in anchors.items()
        ):
            tx, ty = pos[target_id]
            return f"{tx + dx},{ty + dy}"

    raise ValueError("No valid grid orientations matched the anchor coordinates")


if __name__ == "__main__":
    print_heading("Day 06")
    test_example_blocks(
        part_num=1, expected_values=EXPECTED_PART1, part_func=part1, parser=to_lines
    )
    print_answer(part_num=1, answer=part1(read_input_as_list()))

    test_example_blocks(
        part_num=2, expected_values=EXPECTED_PART2, part_func=part2, parser=to_lines
    )
    print_answer(part_num=2, answer=part2(read_input_as_list()))
