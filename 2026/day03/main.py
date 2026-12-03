import itertools

from shared.helpers import (
    print_heading,
    read_example_blocks,
    read_input,
    test_example_blocks,
    to_grid,
)

EXPECTED_PART1: list[int] = [1, 1, 1, 1, 2, 2, 2, 2, 5, 30]


def test_read_data():
    blocks = read_example_blocks(part=1)
    for block in blocks:
        grid = to_grid(block)

        print(block)

        for y, row in enumerate(grid):
            for x, char in enumerate(row):
                print(f"({x},{y}): {char}")
        print()


def has_tree(grid: list[list[str]], x: int, y: int) -> bool:
    height = len(grid)
    width = len(grid[0]) if height > 0 else 0
    return 0 <= x < width and 0 <= y < height and grid[y][x] == "#"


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


if __name__ == "__main__":
    print_heading("Testing Part 1")
    test_example_blocks(
        part_num=1, expected_values=EXPECTED_PART1, part_func=part1, parser=to_grid
    )
    print_heading("Part 1 Solution")
    print(part1(to_grid(read_input().strip())))
