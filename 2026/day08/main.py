from __future__ import annotations

from math import isqrt

from shared import (
    check_example_file,
    print_answer,
    print_heading,
    read_input_lines,
)

EXPECTED_1 = "dceacbed"


def _parse_input(lines: list[str]) -> dict[str, str]:
    values = {
        key.strip().lower(): value.strip()
        for key, value in (line.split(":", 1) for line in lines if line.strip())
    }
    return values


def extend_seed(seed: str, step_num: int = 1) -> tuple[str, int]:
    start_point: int = step_num - 1
    end_point: int = start_point + step_num
    substring = seed[start_point:end_point]
    step_num += 1
    return (f"{seed}{substring[::-1]}", step_num)


def get_seed_char(seed: str, position: int) -> str:
    seed_length = len(seed)
    if position < seed_length:
        return seed[position]

    extension_offset = position - seed_length
    step_num = (isqrt(8 * extension_offset + 1) - 1) // 2 + 1
    offset_in_block = extension_offset - step_num * (step_num - 1) // 2
    source_position = 2 * step_num - 2 - offset_in_block
    return get_seed_char(seed, source_position)


def part1(lines: list[str]) -> str:
    values = _parse_input(lines)
    seed = values["seed"]
    password_length = int(values["password length"])
    password_start = int(values["password start"])
    return "".join(
        get_seed_char(seed, password_start - 1 + i) for i in range(password_length)
    )


def part2(lines: list[str]) -> str:
    values = _parse_input(lines)
    seed = values["seed"]
    password_start = int(values["password start"])
    password_start += 100000000000000
    password_length = int(values["password length"])
    return "".join(
        get_seed_char(seed, password_start - 1 + i) for i in range(password_length)
    )


if __name__ == "__main__":
    print_heading("Day 08")
    check_example_file(
        part_num=1, solve=part1, expected=EXPECTED_1, parser=str.splitlines
    )
    print_answer(part_num=1, answer=part1(read_input_lines()))
    print_answer(part_num=2, answer=part2(read_input_lines()))
