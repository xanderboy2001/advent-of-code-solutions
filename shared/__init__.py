"""Shared helpers for Advent of Code solutions.

Everything public is re-exported here, so solutions can import
everything from ``shared.helpers`` without knowing which submodule a
helper lives in.

Submodules:
    data: Locate and read ``input.txt`` and example files.
    parsing: Turn raw text into lines, blocks, integers, and grids.
    grid: Points, directions, and neighbor lookups for 2D grids.
    output: The shared rich console, tracing, headings, and answers.
    examples: Check solutions against example data.

Example:
    A typical solution file::

        from shared.helpers import (
            check_example_file,
            print_answer,
            read_input_lines,
        )

        def part1(lines: list[str]) -> int:
            ...

        if __name__ == "__main__":
            check_example_file(1, part1, 143, parser=str.splitlines)
            print_answer(1, part1(read_input_lines()))
"""
from __future__ import annotations

from .data import (
    EXAMPLE_FILE,
    INPUT_FILE,
    example_path,
    from_string,
    read_example,
    read_example_blocks,
    read_example_grid,
    read_example_lines,
    read_input,
    read_input_blocks,
    read_input_grid,
    read_input_lines,
    read_text,
)
from .examples import check_cases, check_example_blocks, check_example_file
from .grid import (
    ALL_DIRECTIONS,
    DIAGONAL,
    ORTHOGONAL,
    Grid,
    Point,
    add,
    find,
    find_all,
    in_bounds,
    iter_cells,
    neighbors,
)
from .output import (
    console,
    env_flag,
    print_answer,
    print_grid,
    print_heading,
    setup_tracebacks,
    trace,
)

setup_tracebacks()

from .parsing import (
    extract_ints,
    to_blocks,
    to_digit_grid,
    to_grid,
    to_int_rows,
    to_ints,
    to_line_blocks,
)

# Deprecated aliases kept so older solutions still run. Prefer the new
# names.
read_input_as_list = read_input_lines
read_example_as_list = read_example_lines
test_example_blocks = check_example_blocks
log = trace

__all__ = [
    "ALL_DIRECTIONS",
    "DIAGONAL",
    "EXAMPLE_FILE",
    "INPUT_FILE",
    "ORTHOGONAL",
    "Grid",
    "Point",
    "add",
    "check_cases",
    "check_example_blocks",
    "check_example_file",
    "console",
    "env_flag",
    "example_path",
    "extract_ints",
    "find",
    "find_all",
    "from_string",
    "in_bounds",
    "iter_cells",
    "log",
    "neighbors",
    "print_answer",
    "print_grid",
    "print_heading",
    "read_example",
    "read_example_as_list",
    "read_example_blocks",
    "read_example_grid",
    "read_example_lines",
    "read_input",
    "read_input_as_list",
    "read_input_blocks",
    "read_input_grid",
    "read_input_lines",
    "read_text",
    "setup_tracebacks",
    "test_example_blocks",
    "to_blocks",
    "to_digit_grid",
    "to_grid",
    "to_int_rows",
    "to_ints",
    "to_line_blocks",
    "trace",
]
