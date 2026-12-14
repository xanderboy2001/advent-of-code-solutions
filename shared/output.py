"""Console output helpers for Advent of Code solutions.

Everything prints through one shared rich ``Console`` so styling stays
consistent across solutions. Tracing is opt-in through environment
variables, so ``trace`` calls can stay in a solution without cluttering
normal runs.

Environment variables:
    TRACE: When truthy, ``trace`` prints its messages.

A variable is truthy when it is set to anything other than an empty
string, ``0``, ``false``, ``no``, or ``off`` (case-insensitive).

Example:
    Run a solution with step-by-step tracing::

        TRACE=1 uv run python day07.py
"""
from __future__ import annotations

import os
from typing import Final

import questionary
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.traceback import install as install_rich_traceback

from .grid import Grid

console: Final[Console] = Console()

TRACE_INDENT: Final[str] = "  "
DEFAULT_TRACE_STYLE: Final[str] = "green"

_FALSY_VALUES: Final[frozenset[str]] = frozenset({"", "0", "false", "no", "off"})


def env_flag(name: str) -> bool:
    """Return whether an environment variable is set to a truthy value.

    Args:
        name: Name of the environment variable.

    Returns:
        ``True`` if the variable is set and not a recognized falsy
        value.
    """
    return os.environ.get(name, "").strip().lower() not in _FALSY_VALUES


def setup_tracebacks(*, show_locals: bool | None = None) -> None:
    """Install Rich's syntax-highlighted traceback handler on ``console``."""
    if show_locals is None:
        show_locals = env_flag("TRACEBACK_LOCALS")
    install_rich_traceback(
        console=console, show_locals=show_locals, suppress=(questionary,)
    )


def trace(
    message: str,
    depth: int = 0,
    *,
    style: str = DEFAULT_TRACE_STYLE,
    pause: bool = False,
) -> None:
    """Print a debug message when the ``TRACE`` environment variable is
    set.

    The message is printed literally, so square brackets in it are never
    treated as rich markup. When ``pause`` is also set, execution pauses
    after the message until a key is pressed.

    Args:
        message: Text to print.
        depth: Indentation level, useful for showing recursion depth.
        style: A rich style string, such as ``"bold red"`` or ``"dim"``.
        pause: If true, pause after displaying message.

    Raises:
        ValueError: If ``depth`` is negative.
        KeyboardInterrupt: If Ctrl+C is pressed while paused.
    """
    if not env_flag("TRACE"):
        return
    if depth < 0:
        msg = f"Trace depth must not be negative, got {depth!r}."
        raise ValueError(msg)

    indent = TRACE_INDENT * depth
    console.print(Text(f"{indent}{message}", style=style), highlight=False)

    if pause:
        questionary.press_any_key_to_continue(
            f"{indent}Press any key to continue..."
        ).unsafe_ask()


def print_heading(title: str) -> None:
    """Print a full-width horizontal rule with a centered title.

    Args:
        title: Heading text, printed literally.
    """
    console.rule(f"[bold cyan]{escape(title)}")


def print_answer(part_num: int, answer: object) -> None:
    """Print a puzzle answer in a small highlighted panel.

    Args:
        part_num: Puzzle part number shown in the panel title.
        answer: The answer to display. It is converted with ``str``.
    """
    console.print(
        Panel(
            f"[bold green]{escape(str(answer))}",
            title=f"Part {part_num}",
            expand=False,
            border_style="green",
        )
    )


def print_grid[T](grid: Grid[T]) -> None:
    if not grid or not grid[0]:
        return

    rich_grid = Table.grid(padding=0)
    num_cols = max(len(row) for row in grid)

    for _ in range(num_cols):
        rich_grid.add_column(no_wrap=True)

    for row in grid:
        rich_grid.add_row(*(str(cell) for cell in row))

    console.print(rich_grid)
