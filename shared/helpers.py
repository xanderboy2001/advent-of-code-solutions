"""Shared helpers for loading and parsing Advent of Code puzzle data."""

import os
from collections.abc import Callable
from pathlib import Path
from textwrap import dedent
from typing import Final

from rich import box
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

console = Console()

INPUT_FILE: Final[Path] = Path("./input.txt")
EXAMPLE_FILE: Final[Path] = Path("./examples.txt")

EXAMPLE_PART_FILE_TEMPLATE: Final[str] = "examples_part{part}.txt"


def log(message: str, depth: int | None = 0) -> None:
    if "TRACE" not in os.environ:
        return
    indent = "  " * depth if depth else ""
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
    console.print(f"{indent}[{style}]{text}[/{style}]", highlight=False)
    if "STEP" in os.environ:
        console.input(f"{indent}[dim]{escape('[Enter to continue]')}[/dim]")


def print_heading(title: str) -> None:
    """Print a full-width horizontal rule with a centered title."""
    console.rule(f"[bold cyan]{escape(title)}")


def print_answer(part_num: int, answer: object) -> None:
    """Print a puzzle answer in a small highlighted panel."""
    console.print(
        Panel(
            f"[bold green]{escape(str(answer))}",
            title=f"Part {part_num}",
            expand=False,
            border_style="green",
        )
    )


def _resolve_example_path(path: Path, part: int | None) -> Path:
    if part is None:
        return path
    if part < 1:
        raise ValueError(f"Part number must be a positive integer, got {part!r}.")
    return path.with_name(
        EXAMPLE_PART_FILE_TEMPLATE.format(part=part)
        if path == EXAMPLE_FILE
        else f"{path.stem}_part{part}{path.suffix}"
    )


def _read(path: Path) -> str:
    """Read a UTF-8 text file.

    Args:
        path: Path to the file to read.

    Returns:
        The full contents of the file.

    Raises:
        FileNotFoundError: If the file does not exist.
    """
    if not path.is_file():
        raise FileNotFoundError(f"Puzzle data file not found: {path.resolve()}")
    return path.read_text(encoding="utf-8")


def read_input(path: Path = INPUT_FILE) -> str:
    """Read the puzzle input.

    Args:
        path: Path to the input file. Defaults to ``./input.txt``.

    Returns:
        The raw input text.
    """
    return _read(path)


def read_example(path: Path = EXAMPLE_FILE, part: int | None = None) -> str:
    """Read the example data.

    Args:
        path: Path to the example file. Defaults to ``./examples.txt``.
        part: Optional puzzle part number (e.g., ``1`` or ``2``) to read
            ``examples_part<part>.txt``.

    Returns:
        The raw example text.
    """
    return _read(_resolve_example_path(path, part))


def from_string(data: str) -> str:
    """Normalize an inline test string, such as a triple-quoted literal.

    Removes common leading indentation and any leading or trailing blank
    lines so the result matches what a file read would produce.

    Args:
        data: Raw multi-line string, typically written inline in a test.

    Returns:
        The dedented text with a single trailing newline.
    """
    return dedent(data).strip("\n") + "\n"


def to_lines(text: str) -> list[str]:
    """Split text into lines.

    Args:
        text: The text to split.

    Returns:
        A list of lines without line terminators.
    """
    return text.splitlines()


def to_blocks(text: str) -> list[str]:
    """Split text into blocks separated by one or more blank lines.

    Args:
        text: The text to split.

    Returns:
        A list of blocks with surrounding whitespace removed.
    """
    return [block.strip() for block in text.strip().split("\n\n") if block.strip()]


def to_ints(text: str) -> list[int]:
    """Parse one integer per line.

    Args:
        text: Text containing one integer per line.

    Returns:
        The parsed integers. Blank lines are skipped.

    Raises:
        ValueError: If a non-blank line is not a valid integer.
    """
    return [int(line) for line in text.splitlines() if line.strip()]


def to_grid(text: str) -> list[list[str]]:
    """Parse text into a 2D grid of characters.

    Args:
        text: Text where each line is one row of the grid.

    Returns:
        A list of rows, each a list of single-character strings.
    """
    return [list(line) for line in text.splitlines()]


def read_input_as_list(path: Path = INPUT_FILE) -> list[str]:
    """Read the puzzle input as a list of lines.

    Args:
        path: Path to the input file. Defaults to ``./input.txt``.

    Returns:
        The input split into lines.
    """
    return to_lines(read_input(path))


def read_example_as_list(
    path: Path = EXAMPLE_FILE, part: int | None = None
) -> list[str]:
    """Read the example data as a list of lines.

    Args:
        path: Path to the example file. Defaults to ``./examples.txt``.
        part: Optional puzzle part number (e.g., ``1`` or ``2``) to read
            ``examples_part<part>.txt``.

    Returns:
        The example data split into lines.
    """
    return to_lines(read_example(path, part))


def read_example_blocks(
    path: Path = EXAMPLE_FILE, part: int | None = None
) -> list[str]:
    """Read the example data as a list of blank-line-separated blocks.

    Args:
        path: Path to the example file. Defaults to ``./examples.txt``.
        part: Optional puzzle part number (e.g., ``1`` or ``2``) to read
            ``examples_part<part>.txt``.

    Returns:
        One string per example block.
    """
    return to_blocks(read_example(path, part))


def _preview(example: str, width: int = 40) -> str:
    """Return a one-line, markup-safe preview of an example block."""
    first_line, *rest = example.splitlines() or [""]
    if len(first_line) > width:
        first_line = first_line[: width - 1] + ""
    text = escape(first_line)
    if rest:
        text += f" [dim](+{len(rest)} more lines)[/dim]"
    return text


def test_example_blocks[T, R](
    part_num: int,
    expected_values: list[R],
    part_func: Callable[[T], R],
    parser: Callable[[str], T] | None = None,
) -> None:
    """Run part_func on every example block and show results in a table.

    Raises:
        AssertionError: If any example's result does not match its expected value.
    """
    table = Table(title=f"Part {part_num} examples", box=box.ROUNDED)
    table.add_column("#", justify="right", style="dim")
    table.add_column("Example")
    table.add_column("Expected", justify="right")
    table.add_column("Actual", justify="right")
    table.add_column("Result", justify="center")

    failures = 0
    for index, (example, expected) in enumerate(
        zip(read_example_blocks(part=part_num), expected_values, strict=True), start=1
    ):
        parsed_example: T = parser(example) if parser is not None else example  # ty: ignore[invalid-assignment]
        actual = part_func(parsed_example)
        passed = actual == expected
        failures += not passed
        table.add_row(
            str(index),
            _preview(example),
            escape(repr(expected)),
            escape(repr(actual)),
            "[green] pass" if passed else "[bold red] fail",
        )

    console.print(table)
    if failures:
        raise AssertionError(
            f"{failures} of {len(expected_values)} part {part_num} examples failed"
        )
    console.print(f"[bold green]All {len(expected_values)} examples passed")
