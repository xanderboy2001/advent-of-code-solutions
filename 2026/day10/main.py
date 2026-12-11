from operator import ne
from math import prod

from shared import (
    ORTHOGONAL,
    Grid,
    Point,
    add,
    check_example_blocks,
    find_all,
    in_bounds,
    print_heading,
    to_grid,
)

EXPECTED = [28, 36, 48]

PRIORITIZED_ORTHOGONAL: tuple[Point, Point, Point, Point] = (
    ORTHOGONAL[2],
    ORTHOGONAL[1],
    ORTHOGONAL[3],
    ORTHOGONAL[0],
)
# down, right, left, up (shelters are normally down and to the right)

INSTRUCTION_MAP: dict[Point, str] = {
    PRIORITIZED_ORTHOGONAL[0]: "D",
    PRIORITIZED_ORTHOGONAL[1]: "R",
    PRIORITIZED_ORTHOGONAL[2]: "L",
    PRIORITIZED_ORTHOGONAL[3]: "U",
}


def move_robot_to_shelter(robot_pos: Point, grid: Grid) -> list[str]:
    instructions = []
    seen: set[Point] = {robot_pos}
    while grid[robot_pos[0]][robot_pos[1]] != "S":
        moved = False
        for direction in PRIORITIZED_ORTHOGONAL:
            neighbor = add(robot_pos, direction)
            if not in_bounds(grid, neighbor) or neighbor in seen:
                continue
            if grid[neighbor[0]][neighbor[1]] in (".", "S"):
                robot_pos = neighbor
                seen.add(robot_pos)
                instructions.append(INSTRUCTION_MAP[direction])
                moved = True
                break
        if not moved:
            raise RuntimeError(f"Robot stuck at {robot_pos}")
    return instructions


def part1(grid: Grid) -> int:
    counts: list[int] = []
    for robot_pos in find_all(grid, "@"):
        counts.append(len(move_robot_to_shelter(robot_pos, grid)))

    return prod(counts)


if __name__ == "__main__":
    print_heading("Day 10")
    check_example_blocks(part_num=1, solve=part1, expected=EXPECTED, parser=to_grid)
