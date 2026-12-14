from __future__ import annotations

from fractions import Fraction

from shared import (
    check_example_file,
    print_answer,
    print_heading,
    read_input_lines,
    trace,
)

type Point = tuple[int, int]

# One linear equation: {name: coefficient, ...} = constant
type Equation = tuple[dict[str, Fraction], Fraction]

EXPECTED_1: Point = (10185, 13797)

# Three possible line shapes:
#   "X is at 123,456"       -> ["X", "is", "at", "123,456"]
#   "Y is -2,+8 from X"     -> ["Y", "is", "-2,+8", "from", "X"]
#   "Z is between X and Y"  -> ["Z", "is", "between", "X", "and", "Y"]


def _parse_point(text: str) -> Point:
    x, y = (int(v) for v in text.split(","))
    return (x, y)


def _add_term(coeffs: dict[str, Fraction], name: str, value: int) -> None:
    """Add ``value * name`` to an equation (a name can appear twice)."""
    coeffs[name] = coeffs.get(name, Fraction(0)) + value
    if coeffs[name] == 0:
        del coeffs[name]


def build_equations(lines: list[str], axis: int) -> list[Equation]:
    """Turn every rule into a linear equation for one axis (0 = x, 1 = y).

    "N is at 5,7"          ->  N          = 5
    "N is +2,-3 from R"    ->  N - R      = 2
    "N is between A and B" ->  2N - A - B = 0
    """
    equations: list[Equation] = []
    for line in lines:
        tokens = line.split()
        if not tokens:
            continue
        name = tokens[0]
        coeffs: dict[str, Fraction] = {}

        if tokens[2] == "at":
            _add_term(coeffs, name, 1)
            const = _parse_point(tokens[3])[axis]
        elif tokens[2] == "between":
            _add_term(coeffs, name, 2)
            _add_term(coeffs, tokens[3], -1)
            _add_term(coeffs, tokens[5], -1)
            const = 0
        else:  # "from"
            _add_term(coeffs, name, 1)
            _add_term(coeffs, tokens[4], -1)
            const = _parse_point(tokens[2])[axis]

        equations.append((coeffs, Fraction(const)))
    return equations


def solve_axis(equations: list[Equation], target: str) -> int:
    """Gaussian elimination with exact fractions.

    ``pivots`` maps a variable to the one row that "owns" it. Every row is
    kept fully reduced: a pivot variable appears in its own row (with
    coefficient 1) and in no other row. If the target's row ends up
    containing only the target, its value is fixed by the rules.
    """
    pivots: dict[str, Equation] = {}

    for coeffs, const in equations:
        coeffs = dict(coeffs)

        # 1. Remove every variable that already has a pivot row.
        while owned := [v for v in coeffs if v in pivots]:
            var = owned[0]
            factor = coeffs[var]
            pivot_coeffs, pivot_const = pivots[var]
            for name, value in pivot_coeffs.items():
                coeffs[name] = coeffs.get(name, Fraction(0)) - factor * value
            const -= factor * pivot_const
            coeffs = {n: v for n, v in coeffs.items() if v != 0}

        # 2. Nothing left means the rule was redundant (it must agree).
        if not coeffs:
            if const != 0:
                raise ValueError("Rules contradict each other")
            continue

        # 3. Pick a new pivot variable and scale its coefficient to 1.
        var = next(iter(coeffs))
        scale = coeffs[var]
        coeffs = {n: v / scale for n, v in coeffs.items()}
        const /= scale

        # 4. Remove the new pivot variable from all older rows.
        for other, (other_coeffs, other_const) in pivots.items():
            if var not in other_coeffs:
                continue
            factor = other_coeffs[var]
            new_coeffs = dict(other_coeffs)
            for name, value in coeffs.items():
                new_coeffs[name] = new_coeffs.get(name, Fraction(0)) - factor * value
            new_coeffs = {n: v for n, v in new_coeffs.items() if v != 0}
            pivots[other] = (new_coeffs, other_const - factor * const)

        pivots[var] = (coeffs, const)

    if target not in pivots or len(pivots[target][0]) != 1:
        raise ValueError(f"The rules don't pin down {target}")

    value = pivots[target][1]
    trace(f"{target} = {value}  ({len(pivots)} variables pinned down)")
    if value.denominator != 1:
        raise ValueError(f"{target} is not on a whole-number coordinate: {value}")
    return int(value)


def locate(target: str, lines: list[str]) -> Point:
    x = solve_axis(build_equations(lines, axis=0), target)
    y = solve_axis(build_equations(lines, axis=1), target)
    return (x, y)


def part1(lines: list[str]) -> Point:
    return locate("SHOVEL", lines)


def part2(lines: list[str]) -> Point:
    return locate("X", lines)


if __name__ == "__main__":
    print_heading("Day 07")
    check_example_file(
        part_num=1, solve=part1, expected=EXPECTED_1, parser=str.splitlines
    )
    input_lines: list[str] = read_input_lines()
    print_answer(part_num=1, answer=part1(input_lines))
    print_answer(part_num=2, answer=part2(input_lines))
