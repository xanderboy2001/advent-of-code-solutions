from __future__ import annotations

from shared import (
    check_example_file,
    print_answer,
    print_heading,
    read_input_lines,
    trace,
)

EXPECTED_1: int | None = None
EXPECTED_2: int | None = None


def part1(lines: list[str]) -> int:
    trace("Running part 1")
    return 0


def part2(lines: list[str]) -> int:
    trace("Running part 2")
    return 0


if __name__ == "__main__":
    print_heading("DAY __DAY_PAD__")
    if EXPECTED_1 is not None:
        check_example_file(
            part_num=1, solve=part1, expected=EXPECTED_1, parser=str.splitlines
        )
    input_lines = read_input_lines()
    print_answer(part_num=1, answer=part1(input_lines))

    if EXPECTED_2 is not None:
        check_example_file(
            part_num=2, solve=part2, expected=EXPECTED_2, parser=str.splitlines
        )
    print_answer(part_num=2, answer=part2(input_lines))
