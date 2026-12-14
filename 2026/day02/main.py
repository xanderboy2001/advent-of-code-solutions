from __future__ import annotations

from collections import Counter

from shared.helpers import (
    print_heading,
    read_input,
    test_example_blocks,
)

WAYPOINT_PATTERN = ("r", "o", "y", "g", "b", "v")

EXPECTED_PART1: list[int] = [16, 11, 30, 35]
EXPECTED_PART2: list[int] = [32, 33, 55, 103]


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


def part2(text: str) -> int:
    current_color = WAYPOINT_PATTERN[0]
    total_distance = 0
    text_counts = Counter(text)
    for _ in text:
        available_colors = []
        for color, count in text_counts.items():
            if count > 0:
                available_colors.append(color)
        best_color = max(
            available_colors, key=lambda c: _step_distance(current_color, c)
        )
        total_distance += _step_distance(current_color, best_color)
        current_color = best_color
        text_counts.subtract(best_color)
    return total_distance


if __name__ == "__main__":
    print_heading("Testing Part 1")
    test_example_blocks(part_num=1, expected_values=EXPECTED_PART1, part_func=part1)
    print_heading("Part 1 Solution")
    print(part1(read_input().strip()))

    print_heading("Part 2 Testing")
    test_example_blocks(part_num=2, expected_values=EXPECTED_PART2, part_func=part2)
    print_heading("Part 2 Solution")
    print(part2(read_input().strip()))
