from __future__ import annotations

import itertools

from shared.helpers import (
    print_heading,
    read_input,
    test_example_blocks,
    to_grid,
)

EXPECTED_PART1: list[int] = [1, 1, 1, 1, 2, 2, 2, 2, 5, 30]
EXPECTED_PART2: list[int] = [1, 1, 1, 1, 6, 6, 5, 196]


def has_tree(grid: list[list[str]], x: int, y: int) -> bool:
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    return 0 <= x < width and 0 <= y < height and grid[y][x] == "#"


def collect_trees(grid: list[list[str]]) -> set[tuple[int, int]]:
    return {
        (x, y)
        for y, row in enumerate(grid)
        for x, char in enumerate(row)
        if char == "#"
    }


def part1(grid: list[list[str]]) -> int:
    squares = 0

    for y, row in enumerate(grid):
        row_trees = [(x, y) for x, char in enumerate(row) if char == "#"]

        for (x1, _), (x2, _) in itertools.combinations(row_trees, 2):
            side_length = x2 - x1
            bottom_y = y + side_length

            if has_tree(grid, x1, bottom_y) and has_tree(grid, x2, bottom_y):
                squares += 1

    return squares


def part2(grid: list[list[str]]) -> int:
    trees = collect_trees(grid)
    ordered_trees = sorted(trees)
    count = len(ordered_trees)
    squares = 0

    for i in range(count - 1):
        pointA = ordered_trees[i]
        x1, y1 = pointA

        for j in range(i + 1, count):
            x2, y2 = ordered_trees[j]
            dx = x2 - x1
            dy = y2 - y1

            pointC = (x2 - dy, y2 + dx)
            if pointC <= pointA or pointC not in trees:
                continue

            pointD = (x1 - dy, y1 + dx)
            if pointA < pointD and pointD in trees:
                squares += 1

    return squares


if __name__ == "__main__":
    print_heading("Testing Part 1")
    test_example_blocks(
        part_num=1, expected_values=EXPECTED_PART1, part_func=part1, parser=to_grid
    )
    print_heading("Part 1 Solution")
    print(part1(to_grid(read_input().strip())))

    print_heading("Testing Part 2")
    test_example_blocks(
        part_num=2, expected_values=EXPECTED_PART2, part_func=part2, parser=to_grid
    )
    print_heading("Part 2 Solution")
    print(part2(to_grid(read_input().strip())))
