"""Turn raw puzzle text into Python data structures.

None of these functions touch the file system. Combine them with the
readers in ``shared.data``, or use them on inline test strings.

Example:
    >>> to_blocks("a\nb\n\nc\n")
    ['a\nb', 'c']
    >>> extract_ints("move 3 from -1 to 12")
    [3, -1, 12]
"""

import re
from typing import Final

_BLANK_LINE_PATTERN: Final[re.Pattern[str]] = re.compile(r"\n[ \t]*\n")
_SIGNED_INT_PATTERN: Final[re.Pattern[str]] = re.compile(r"-?\d+")
_UNSIGNED_INT_PATTERN: Final[re.Pattern[str]] = re.compile(r"\d+")


def to_blocks(text: str) -> list[str]:
    normalized = text.replace("\r\n", "\n").strip()
    return [
        block.strip()
        for block in _BLANK_LINE_PATTERN.split(normalized)
        if block.strip()
    ]


def to_line_blocks(text: str) -> list[list[str]]:
    return [block.splitlines() for block in to_blocks(text)]


def to_ints(text: str) -> list[int]:
    return [int(line) for line in text.splitlines() if line.strip()]


def extract_ints(text: str, *, signed: bool = True) -> list[int]:
    pattern = _SIGNED_INT_PATTERN if signed else _UNSIGNED_INT_PATTERN
    return [int(match) for match in pattern.findall(text)]


def to_int_rows(text: str, *, signed: bool = True) -> list[list[int]]:
    return [
        extract_ints(line, signed=signed) for line in text.splitlines() if line.strip()
    ]


def to_grid(text: str) -> list[list[str]]:
    return [list(line) for line in text.splitlines() if line]


def to_digit_grid(text: str) -> list[list[int]]:
    return [[int(char) for char in row] for row in to_grid(text)]
