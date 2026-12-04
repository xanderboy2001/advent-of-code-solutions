from shared.helpers import print_answer, print_heading, read_input, test_example_blocks

EXPECTED_PART1: list[int] = [5, 4, 1, 1]
EXPECTED_PART2: list[int] = [16]


def is_valid(barcode: str, k: int) -> bool:
    """Return True if a repeating sequence of length k can reproduce barcode."""
    seen_colors = {}
    for index, color in enumerate(barcode):
        if color == "?":
            continue
        group = index % k
        if group not in seen_colors:
            seen_colors[group] = color
        elif seen_colors[group] != color:
            return False
    return True


def min_instructions(barcode: str) -> int:
    """Return the smallest k for which is_valid is True."""
    count = 0
    for k in range(1, len(barcode) + 1):
        count += 1
        if is_valid(barcode, k):
            break
    return count


def part1(string: str):
    barcodes = string.split()

    return sum(min_instructions(b) for b in barcodes)


def part2(string: str):
    barcode = string.replace("\n", "")
    return min_instructions(barcode)


if __name__ == "__main__":
    print_heading("Day 4")

    print_heading("Tests for Part 1")
    test_example_blocks(part_num=1, expected_values=EXPECTED_PART1, part_func=part1)
    print_heading("Part 1 Solution")
    print_answer(1, part1(read_input().strip()))

    print_heading("Tests for Part 2")
    test_example_blocks(part_num=2, expected_values=EXPECTED_PART2, part_func=part2)
    print_heading("Part 2 Solution")
    print_answer(2, part2(read_input().strip()))
