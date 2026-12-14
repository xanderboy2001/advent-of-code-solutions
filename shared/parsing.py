r"""Turn raw puzzle text into Python data structures.

None of these functions touch the file system. Combine them with the
readers in ``shared.helpers.data``, or use them on inline test strings.

Example:
    >>> to_blocks("a\nb\n\nc\n")
    ['a\nb', 'c']
    >>> extract_ints("move 3 from -1 to 12")
    [3, -1, 12]
"""
from __future__ import annotations

import re
from typing import Final

_BLANK_LINE_PATTERN: Final[re.Pattern[str]] = re.compile(r"\n[ \t]*\n")
_SIGNED_INT_PATTERN: Final[re.Pattern[str]] = re.compile(r"-?\d+")
_UNSIGNED_INT_PATTERN: Final[re.Pattern[str]] = re.compile(r"\d+")


def to_blocks(text: str) -> list[str]:
    """Split text into blocks separated by one or more blank lines.

    Lines that contain only spaces or tabs count as blank, and Windows
    line endings are handled.

    Args:
        text: The text to split.

    Returns:
        A list of non-empty blocks with surrounding whitespace removed.
    """
    normalized = text.replace("\r\n", "\n").strip()
    return [
        block.strip()
        for block in _BLANK_LINE_PATTERN.split(normalized)
        if block.strip()
    ]


def to_line_blocks(text: str) -> list[list[str]]:
    """Split text into blank-line-separated blocks, each split into
    lines.

    Args:
        text: The text to split.

    Returns:
        One list of lines per block.
    """
    return [block.splitlines() for block in to_blocks(text)]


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


def extract_ints(text: str, *, signed: bool = True) -> list[int]:
    """Find every integer in a string, ignoring all other characters.

    Args:
        text: Text to search, such as ``"x=-3, y=7"``.
        signed: If ``True``, a ``-`` directly before digits makes the
            number negative. Set to ``False`` for formats like ``"1-3"``
            where the dash is a separator rather than a sign.

    Returns:
        The integers in the order they appear.
    """
    pattern = _SIGNED_INT_PATTERN if signed else _UNSIGNED_INT_PATTERN
    return [int(match) for match in pattern.findall(text)]


def to_int_rows(text: str, *, signed: bool = True) -> list[list[int]]:
    """Extract the integers from each non-blank line.

    Args:
        text: Text with one or more integers per line.
        signed: Passed through to ``extract_ints``.

    Returns:
        One list of integers per non-blank line.
    """
    return [
        extract_ints(line, signed=signed) for line in text.splitlines() if line.strip()
    ]


def to_grid(text: str) -> list[list[str]]:
    """Parse text into a 2D grid of characters.

    Args:
        text: Text where each non-blank line is one row of the grid.

    Returns:
        A list of rows, each a list of single-character strings.
    """
    return [list(line) for line in text.splitlines() if line]


def to_digit_grid(text: str) -> list[list[int]]:
    """Parse text into a 2D grid of single-digit integers.

    Args:
        text: Text where each non-blank line is a row of digits, such as
            ``"0123"``.

    Returns:
        A list of rows, each a list of integers from 0 to 9.

    Raises:
        ValueError: If a character in the grid is not a digit.
    """
    return [[int(char) for char in row] for row in to_grid(text)]
