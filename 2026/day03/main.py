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
    trees = set()
    for y, row in enumerate(grid):
        for x, _ in enumerate(row):
            if has_tree(grid, x, y):
                trees.add((x, y))
    return trees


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
    squares = 0
    trees = collect_trees(grid)
    for (x1, y1), (x2, y2) in itertools.permutations(trees, r=2):
        dx = x2 - x1
        dy = y2 - y1

        pointA = (x1, y1)
        pointB = (x2, y2)

        if pointA >= pointB:
            continue

        pointC = ((x2 - dy), (y2 + dx))
        pointD = ((x1 - dy), (y1 + dx))

        if pointA < pointC and pointA < pointD and pointC in trees and pointD in trees:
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
