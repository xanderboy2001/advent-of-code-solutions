from __future__ import annotations

import itertools
from collections import deque

from shared.helpers import (
    print_answer,
    print_heading,
    read_input,
    test_example_blocks,
)

EXPECTED_PART1 = [4268]
EXPECTED_PART2 = [35332647]

MAX_BUTTON_PRESSES: int = 3


def press_button(val: int, button: str) -> int:
    token = button.strip("[]")

    if token == "oct":
        candidate = int(oct(val)[2:])
    elif token == "bksp":
        candidate = val // 10
    elif "->" in token:
        src, dst = token.split("->", maxsplit=1)
        candidate = int(str(val).replace(src, dst))
    elif token.startswith("*"):
        candidate = val * int(token[1:])
    elif token.startswith("/"):
        candidate = val // int(token[1:])
    else:
        candidate = int(token) if val == 0 else int(f"{val}{token}")

    if len(str(candidate)) > 4:
        return val
    return candidate


def eval_sequence(seq: tuple[str, ...], start: int = 0) -> int:
    val = start
    for button in seq:
        val = press_button(val, button)
    return val


def part1(input: str) -> int:
    buttons = input.split()
    non_zero_results: list[tuple[tuple[str, ...], int]] = []
    for k in range(MAX_BUTTON_PRESSES + 1):
        for seq in itertools.product(buttons, repeat=k):
            result = eval_sequence(seq, start=0)
            if result != 0:
                non_zero_results.append((seq, result))

    unique_values: set[int] = {result for _, result in non_zero_results}
    return sum(unique_values)


def part2(input: str) -> int:
    buttons = input.split()
    visited: set[int] = {0}
    queue: deque[int] = deque([0])

    while queue:
        val = queue.popleft()
        for button in buttons:
            next_val = press_button(val, button)
            if next_val not in visited:
                visited.add(next_val)
                queue.append(next_val)

    return sum(visited)


if __name__ == "__main__":
    print_heading("Day 5")
    test_example_blocks(part_num=1, expected_values=EXPECTED_PART1, part_func=part1)
    print_answer(part_num=1, answer=part1(read_input().strip()))
    test_example_blocks(part_num=2, expected_values=EXPECTED_PART2, part_func=part2)
    print_answer(part_num=2, answer=part2(read_input().strip()))
