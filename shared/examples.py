"""Check puzzle solutions against example data and show the results.

Three checkers cover the common ways examples are given:

* ``check_example_file``: the whole example file is a single example.
  Use this when the example itself has blank lines (for example, rules
  followed by updates).
* ``check_example_blocks``: the example file holds several examples
  separated by blank lines, one expected answer per block.
* ``check_cases``: examples written inline as ``(text, expected)``
  pairs.

Each checker accepts an optional ``parser`` that converts the raw text
before it is passed to the solution, and raises ``AssertionError`` if
any example fails, so it works in scripts and in pytest.

Example:
    ::

        check_example_file(1, part1, 143, parser=str.splitlines)
        check_example_blocks(1, part1, [5, 4, 1, 1])
        check_cases(2, part2, [("abc\n", 3), ("abcdef\n", 6)])
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Final, overload

from rich import box
from rich.markup import escape
from rich.table import Table

from .data import EXAMPLE_FILE, read_example, read_example_blocks
from .output import console

PREVIEW_WIDTH: Final[int] = 40


def _preview(example: str, width: int = PREVIEW_WIDTH) -> str:
    """Build a one-line, markup-safe preview of an example.

    Args:
        example: The raw example text.
        width: Maximum number of characters to show from the first line.

    Returns:
        The escaped first line, truncated if needed, with a count of any
        remaining lines.
    """
    first_line, *rest = example.splitlines() or [""]
    if len(first_line) > width:
        first_line = first_line[: width - 1] + "…"
    text = escape(first_line)
    if rest:
        text += f" [dim](+{len(rest)} more lines)[/dim]"
    return text


def _run_cases[R](
    part_num: int,
    solve: Callable[..., R],
    cases: Sequence[tuple[str, R]],
    parser: Callable[[str], object] | None,
) -> None:
    """Run a solution on each example and show the results in a table.

    This is the shared, non-overloaded implementation behind the public
    ``check_*`` functions.

    Args:
        part_num: Puzzle part number, used in the table title.
        solve: The solution function to check.
        cases: ``(example_text, expected_answer)`` pairs.
        parser: Optional function that converts each example's text
            before it is passed to ``solve``. Without it, ``solve`` gets
            the text.

    Raises:
        ValueError: If ``cases`` is empty.
        AssertionError: If any result does not match its expected
            answer.
    """
    if not cases:
        msg = f"No examples were provided for part {part_num}."
        raise ValueError(msg)

    table = Table(title=f"Part {part_num} examples", box=box.ROUNDED)
    table.add_column("#", justify="right", style="dim")
    table.add_column("Example")
    table.add_column("Expected", justify="right")
    table.add_column("Actual", justify="right")
    table.add_column("Result", justify="center")

    failures = 0
    for index, (example, expected) in enumerate(cases, start=1):
        argument = example if parser is None else parser(example)
        actual = solve(argument)
        passed = actual == expected
        failures += not passed
        table.add_row(
            str(index),
            _preview(example),
            escape(repr(expected)),
            escape(repr(actual)),
            "[green]✔ pass" if passed else "[bold red]✘ fail",
        )

    console.print(table)
    if failures:
        msg = f"{failures} of {len(cases)} part {part_num} examples failed."
        raise AssertionError(msg)
    noun = "example" if len(cases) == 1 else "examples"
    console.print(f"[bold green]All {len(cases)} {noun} passed.")


@overload
def check_cases[R](
    part_num: int,
    solve: Callable[[str], R],
    cases: Sequence[tuple[str, R]],
) -> None: ...


@overload
def check_cases[T, R](
    part_num: int,
    solve: Callable[[T], R],
    cases: Sequence[tuple[str, R]],
    *,
    parser: Callable[[str], T],
) -> None: ...


def check_cases[R](
    part_num: int,
    solve: Callable[..., R],
    cases: Sequence[tuple[str, R]],
    *,
    parser: Callable[[str], object] | None = None,
) -> None:
    """Run a solution on each example and show the results in a table.

    Args:
        part_num: Puzzle part number, used in the table title.
        solve: The solution function to check.
        cases: ``(example_text, expected_answer)`` pairs.
        parser: Optional function that converts each example's text
            before it is passed to ``solve``. Without it, ``solve`` gets
            the text.

    Raises:
        ValueError: If ``cases`` is empty.
        AssertionError: If any result does not match its expected
            answer.
    """
    _run_cases(part_num, solve, cases, parser)


@overload
def check_example_blocks[R](
    part_num: int,
    solve: Callable[[str], R],
    expected: Sequence[R],
    *,
    path: Path = ...,
) -> None: ...


@overload
def check_example_blocks[T, R](
    part_num: int,
    solve: Callable[[T], R],
    expected: Sequence[R],
    *,
    parser: Callable[[str], T],
    path: Path = ...,
) -> None: ...


def check_example_blocks[R](
    part_num: int,
    solve: Callable[..., R],
    expected: Sequence[R],
    *,
    parser: Callable[[str], object] | None = None,
    path: Path = EXAMPLE_FILE,
) -> None:
    """Check a solution against each blank-line-separated example block.

    Args:
        part_num: Puzzle part number. Also selects
            ``examples_part<N>.txt`` when that file exists.
        solve: The solution function to check.
        expected: One expected answer per block, in file order.
        parser: Optional function that converts each block before it is
            passed to ``solve``.
        path: Path to the shared example file.

    Raises:
        ValueError: If the number of blocks and expected answers differ.
        AssertionError: If any result does not match its expected
            answer.
    """
    blocks = read_example_blocks(part_num, path=path)
    if len(blocks) != len(expected):
        msg = (
            f"Found {len(blocks)} example blocks for part {part_num} but "
            f"{len(expected)} expected answers."
        )
        raise ValueError(msg)
    cases = list(zip(blocks, expected, strict=True))
    _run_cases(part_num, solve, cases, parser)


@overload
def check_example_file[R](
    part_num: int,
    solve: Callable[[str], R],
    expected: R,
    *,
    path: Path = ...,
) -> None: ...


@overload
def check_example_file[T, R](
    part_num: int,
    solve: Callable[[T], R],
    expected: R,
    *,
    parser: Callable[[str], T],
    path: Path = ...,
) -> None: ...


def check_example_file[R](
    part_num: int,
    solve: Callable[..., R],
    expected: R,
    *,
    parser: Callable[[str], object] | None = None,
    path: Path = EXAMPLE_FILE,
) -> None:
    """Check a solution against the whole example file as one example.

    Args:
        part_num: Puzzle part number. Also selects
            ``examples_part<N>.txt`` when that file exists.
        solve: The solution function to check.
        expected: The expected answer for the example.
        parser: Optional function that converts the text before it is
            passed to ``solve``.
        path: Path to the shared example file.

    Raises:
        AssertionError: If the result does not match the expected
            answer.
    """
    example = read_example(part_num, path=path)
    _run_cases(part_num, solve, [(example, expected)], parser)
