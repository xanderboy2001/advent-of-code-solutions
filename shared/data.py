"""Load Advent of Code puzzle data from files or inline strings.

Paths are relative to the current working directory, so run each
solution from its own day directory.

File layout:
    input.txt: Your personal puzzle input.
    examples.txt: Example data shared by both parts.
    examples_part<N>.txt: Optional example data for part ``N``. When
        this file exists, it is used for that part instead of
        ``examples.txt``.
"""
from __future__ import annotations

from pathlib import Path
from textwrap import dedent
from typing import Final

from .parsing import to_blocks, to_grid

INPUT_FILE: Final[Path] = Path("input.txt")
EXAMPLE_FILE: Final[Path] = Path("examples.txt")


def read_text(path: Path) -> str:
    """Read a UTF-8 text file.

    Args:
        path: Path to the file to read.

    Returns:
        The full contents of the file.

    Raises:
        FileNotFoundError: If the file does not exist.
    """
    if not path.is_file():
        msg = f"Puzzle data file not found: {path.resolve()}"
        raise FileNotFoundError(msg)
    return path.read_text(encoding="utf-8")


def from_string(data: str) -> str:
    """Normalize an inline test string, such as a triple-quoted literal.

    Removes common leading indentation and any leading or trailing blank
    lines, so the result matches what reading a file would produce.

    Args:
        data: Raw multi-line string, typically written inline in a test.

    Returns:
        The dedented text with a single trailing newline.
    """
    return dedent(data).strip("\n") + "\n"


def example_path(part: int | None = None, *, path: Path = EXAMPLE_FILE) -> Path:
    """Choose the example file for a puzzle part.

    A part-specific file such as ``examples_part2.txt`` is used when it
    exists. Otherwise, the shared example file is used.

    Args:
        part: Puzzle part number, or ``None`` for the shared example
            file.
        path: The shared example file. The part-specific name is derived
            from it by adding ``_part<N>`` before the extension.

    Returns:
        The path of the example file to read.

    Raises:
        ValueError: If ``part`` is less than 1.
    """
    if part is None:
        return path
    if part < 1:
        msg = f"Part number must be a positive integer, got {part!r}."
        raise ValueError(msg)
    part_path = path.with_name(f"{path.stem}_part{part}{path.suffix}")
    return part_path if part_path.is_file() else path


# --- Puzzle input
# ----------------------------------------------------------


def read_input(path: Path = INPUT_FILE) -> str:
    """Read the puzzle input.

    Args:
        path: Path to the input file.

    Returns:
        The raw input text.
    """
    return read_text(path)


def read_input_lines(path: Path = INPUT_FILE) -> list[str]:
    """Read the puzzle input as a list of lines.

    Args:
        path: Path to the input file.

    Returns:
        The input split into lines.
    """
    return read_input(path).splitlines()


def read_input_blocks(path: Path = INPUT_FILE) -> list[str]:
    """Read the puzzle input as blank-line-separated blocks.

    Args:
        path: Path to the input file.

    Returns:
        One string per block.
    """
    return to_blocks(read_input(path))


def read_input_grid(path: Path = INPUT_FILE) -> list[list[str]]:
    """Read the puzzle input as a 2D grid of characters.

    Args:
        path: Path to the input file.

    Returns:
        A list of rows, each a list of single-character strings.
    """
    return to_grid(read_input(path))


# --- Example data
# ----------------------------------------------------------


def read_example(part: int | None = None, *, path: Path = EXAMPLE_FILE) -> str:
    """Read the example data.

    Args:
        part: Optional puzzle part number. See ``example_path``.
        path: Path to the shared example file.

    Returns:
        The raw example text.
    """
    return read_text(example_path(part, path=path))


def read_example_lines(
    part: int | None = None, *, path: Path = EXAMPLE_FILE
) -> list[str]:
    """Read the example data as a list of lines.

    Args:
        part: Optional puzzle part number. See ``example_path``.
        path: Path to the shared example file.

    Returns:
        The example data split into lines.
    """
    return read_example(part, path=path).splitlines()


def read_example_blocks(
    part: int | None = None, *, path: Path = EXAMPLE_FILE
) -> list[str]:
    """Read the example data as blank-line-separated blocks.

    Args:
        part: Optional puzzle part number. See ``example_path``.
        path: Path to the shared example file.

    Returns:
        One string per block.
    """
    return to_blocks(read_example(part, path=path))


def read_example_grid(
    part: int | None = None, *, path: Path = EXAMPLE_FILE
) -> list[list[str]]:
    """Read the example data as a 2D grid of characters.

    Args:
        part: Optional puzzle part number. See ``example_path``.
        path: Path to the shared example file.

    Returns:
        A list of rows, each a list of single-character strings.
    """
    return to_grid(read_example(part, path=path))
