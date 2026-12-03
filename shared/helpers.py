"""Shared helpers for loading and parsing Advent of Code puzzle data."""

from pathlib import Path
from textwrap import dedent
from typing import Final

INPUT_FILE: Final[Path] = Path("./input.txt")
EXAMPLE_FILE: Final[Path] = Path("./examples.txt")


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


def read_example(path: Path = EXAMPLE_FILE) -> str:
    """Read the example data.

    Args:
        path: Path to the example file. Defaults to ``./examples.txt``.

    Returns:
        The raw example text.
    """
    return _read(path)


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


def read_example_as_list(path: Path = EXAMPLE_FILE) -> list[str]:
    """Read the example data as a list of lines.

    Args:
        path: Path to the example file. Defaults to ``./examples.txt``.

    Returns:
        The example data split into lines.
    """
    return to_lines(read_example(path))


def read_example_blocks(path: Path = EXAMPLE_FILE) -> list[str]:
    """Read the example data as a list of blank-line-separated blocks.

    Args:
        path: Path to the example file. Defaults to ``./examples.txt``.

    Returns:
        One string per example block.
    """
    return to_blocks(read_example(path))
