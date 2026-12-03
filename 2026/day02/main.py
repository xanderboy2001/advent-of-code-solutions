from collections import Counter

from shared.helpers import read_example_blocks, read_input, test_example_blocks

WAYPOINT_PATTERN = ("r", "o", "y", "g", "b", "v")

EXPECTED_PART1: list[int] = [16, 11, 30, 35]


def _step_distance(current_color: str, candidate: str) -> int:
    current_idx: int = WAYPOINT_PATTERN.index(current_color)
    next_idx: int = WAYPOINT_PATTERN.index(candidate)
    distance: int = (next_idx - current_idx) % len(WAYPOINT_PATTERN)
    return distance if distance != 0 else 6


def part1(text: str) -> int:
    total_distance: int = 0
    prev_char = WAYPOINT_PATTERN[0]
    for char in text:
        total_distance += _step_distance(prev_char, char)
        prev_char = char

    return total_distance


def test_part1() -> None:
    for index, (example, expected) in enumerate(
        zip(read_example_blocks(part=1), EXPECTED_PART1, strict=True), start=1
    ):
        actual = part1(example)
        assert actual == expected, (
            f"Example {index} ({example!r}): expected {expected}, got {actual}"
        )


if __name__ == "__main__":
    print_heading("Testing Part 1")
    test_example_blocks(part_num=1, expected_values=EXPECTED_PART1, part_func=part1)
    print_heading("Part 1 Solution")
    print(part1(read_input().strip()))
