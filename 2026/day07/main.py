<<<<<<< HEAD
EXPECTED_1 = [(10185, 13797)]


def locate(name: str, lines: list[str]) -> tuple[int, int]:
    for line in lines:
        tokens = line.split()

        # Three possible line shapes:
        #   "X is at 123,456"       -> 4 tokens
        #   "Y is -2,+8 from X"     -> 5 tokens
        #   "Z is between X and Y"  -> 6 tokens
        #
        # tokens[0]: item name (the thing being defined)
        # tokens[1]: "is"
        # tokens[2]: "at"       -> absolute rule
        #            "between"  -> midpoint rule
        #            "-2,+8"    -> offset coords ("from" rule)
        # tokens[3]: "at"       -> coords, e.g. "123,456"
        #            "between"  -> first point name
        #            "from"     -> the literal word "from"
        # tokens[4]: "at"       -> (doesn't exist)
        #            "between"  -> the literal word "and"
        #            "from"     -> reference point name
        # tokens[5]: "between"  -> second point name
        #            "others"   -> (doesn't exist)
=======
from typing import Literal

from rich.console import Console
from rich.markup import escape

from shared.helpers import (
    print_answer,
    print_heading,
    read_input_as_list,
    test_example_blocks,
    to_lines,
)

EXPECTED_1 = [(10185, 13797)]

TRACE = True  # print each step of the lookup
STEP = False  # also pause for Enter at each step


console = Console(highlight=False)


def log(depth: int, message: str) -> None:
    if not TRACE:
        return
    indent = "  " * depth
    text = escape(message)
    if message.startswith("!!"):
        style = "bold red"
    elif message.startswith("Looking for"):
        style = "cyan"
    elif message.startswith("Rule:"):
        style = "dim"
    elif message.startswith("("):
        style = "yellow"
    else:
        style = "green"
    console.print(f"{indent}[{style}]{text}[/{style}]")
    if STEP:
        console.input(f"{indent}[dim]{escape('[Enter to continue]')}[/dim]")


RULE_TYPES: tuple[Literal["at", "from", "between"], ...] = ("at", "from", "between")


def locate(
    name: str, lines: list[str], depth: int = 0, visiting: frozenset[str] = frozenset()
) -> tuple[int, int] | None:
    log(depth, f"Looking for {name}")

    if name in visiting:
        log(depth, f"!! {name} is already being resolved (cycle)")
        return None
    visiting = visiting | {name}

    # Forward: every line that defines 'name'
    for line in lines:
        tokens = line.split()
        if tokens[0] != name:
            continue
        log(depth, f"Rule: {line}")
        result = resolve_forward(name, tokens, lines, depth, visiting)
        if result is not None:
            return result

    # Backward: ever line that uses 'name' on the right-hand side
    for line in lines:
        tokens = line.split()
        if tokens[0] == name:
            continue
        if tokens[2] == "between":
            if name not in (tokens[3], tokens[5]):
                continue
        elif tokens[2] == "at" or tokens[4] != name:
            continue
        log(depth, f"Reverse rule: {line}")
        result = resolve_backward(name, tokens, lines, depth, visiting)
        if result is not None:
            return result

    log(depth, f"!! Could not resolve {name}")
    return None


def resolve_forward(
    name: str, tokens: list[str], lines: list[str], depth: int, visiting: frozenset[str]
) -> tuple[int, int] | None:
    # tokens[0]: name
    # tokens[1]: is
    # tokens[2]: rule_type (at, between) or coords (if from)
    # tokens[3]: coords (if "at"); pointA (if "between"); from (if from)
    # tokens[4]: and (if between); refPoint (if from)
    # tokens[5]: pointB (if between)
    match tokens[2]:
        case "at":
            x, y = (int(v) for v in tokens[3].split(","))
            log(depth, f"{name} = ({x}, {y})")
            return (x, y)
        case "between":
            a = locate(tokens[3], lines, depth + 1, visiting)
            b = locate(tokens[5], lines, depth + 1, visiting)
            if a is None or b is None:
                return None
            mid = ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2)
            log(
                depth,
                f"{name} = midpoint of {tokens[3]}({a[0]}, {a[1]}) "
                f"and {tokens[5]}({b[0]}, {b[1]})",
            )
            return mid
        case _:
            ref = locate(tokens[4], lines, depth + 1, visiting)
            if ref is None:
                return None
            d_x, d_y = (int(v) for v in tokens[2].split(","))
            result = (ref[0] + d_x, ref[1] + d_y)
            log(
                depth,
                f"{name} = {tokens[4]}({ref[0]}, {ref[1]}) + ({d_x}, {d_y}) "
                f"= ({result[0]}, {result[1]}",
            )
            return result


def resolve_backward(
    name: str, tokens: list[str], lines: list[str], depth: int, visiting: frozenset[str]
) -> tuple[int, int] | None:
    other = locate(tokens[0], lines, depth + 1, visiting)
    if other is None:
        return None
    if tokens[2] == "between":
        partner_name = tokens[5] if name == tokens[3] else tokens[3]
        partner = locate(partner_name, lines, depth + 1, visiting)
        if partner is None:
            return None
        # Inverse of forward between
        result = (2 * other[0] - partner[0], 2 * other[1] - partner[1])
        log(
            depth,
            f"{name} = 2*{tokens[0]}({other[0]}, {other[1]}) "
            f"- {partner_name}({partner[0]}, {partner[1]}) = ({result[0]}, {result[1]})",
        )
        return result

    # Inverse of forward from
    d_x, d_y = (int(v) for v in tokens[2].split(","))
    result = (other[0] - d_x, other[1] - d_y)
    log(
        depth,
        f"{name} = {tokens[0]}({other[0]}, {other[1]}) - ({d_x}, {d_y}) "
        f"= ({result[0]}, {result[1]})",
    )
    return result


def part1(input: list[str]) -> tuple[int, int]:
    location = locate("SHOVEL", input)
    if location is not None:
        return location
    else:
        raise ValueError("Could not find SHOVEL")


def part2(input: list[str]) -> tuple[int, int]:
    location = locate("X", input)
    if location is not None:
        return location
    else:
        raise ValueError("Could not find SHOVEL")


if __name__ == "__main__":
    print_heading("Day 07")
    test_example_blocks(
        part_num=1, expected_values=EXPECTED_1, part_func=part1, parser=to_lines
    )
    print_answer(part_num=1, answer=part1(read_input_as_list()))
    print_answer(part_num=2, answer=part2(read_input_as_list()))
>>>>>>> 37ebca5b431e958c167f32c153ca53690ae0cb1d
