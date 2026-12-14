#!/usr/bin/env python3
"""Profile <year>/day<DD>/main.py for a given Advent of ode year and day."""
from __future__ import annotations

import argparse
import cProfile
import os
import pstats
import runpy
import sys
from contextlib import ExitStack
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run cProfile on <year>/day<DD>/main.py"
    )
    parser.add_argument("year", type=int, help="Puzzle year (e.g., 2026)")
    parser.add_argument("day", type=int, help="Puzzle day (1..25)")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (defaults to parent of scripts/)",
    )
    parser.add_argument(
        "--sort",
        default="tottime",
        choices=["tottime", "cumtime", "calls", "ncalls"],
        help="Sort key for pstats output (default: totime)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=15,
        help="Number of functions to display (default: 15)",
    )
    parser.add_argument(
        "--no-print",
        action="store_true",
        help="Suppress stdout produced by the target script while profiling",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not 1 <= args.day <= 25:
        raise ValueError(f"Error: day must be between 1 and 25, got {args.day}")

    root_dir: Path = args.root.resolve()
    day_dir: Path = root_dir / str(args.year) / f"day{args.day:02d}"
    script_path: Path = day_dir / "main.py"

    if not script_path.is_file():
        raise FileNotFoundError(f"Error: script not found at {script_path}")

    # Ensure both the repo root (for `shared.helpers`) and the day folder
    # (for `input.txt` / `examples_part*.txt` relative paths) work as expected.
    prev_cwd: Path = Path.cwd()
    prev_sys_path: list[str] = list(sys.path)
    if str(root_dir) not in sys.path:
        sys.path.insert(0, str(root_dir))

    profiler = cProfile.Profile()
    saved_stdout = sys.stdout
    saved_stderr = sys.stderr

    try:
        os.chdir(day_dir)
        with ExitStack() as stack:
            if args.no_print:
                devnull = stack.enter_context(Path(os.devnull).open("w", encoding="utf-8"))
                sys.stdout = devnull
                sys.stderr = devnull
            try:
                profiler.enable()
                runpy.run_path(str(script_path), run_name="__main__")
            finally:
                profiler.disable()
                sys.stdout = saved_stdout
                sys.stderr = saved_stderr
    finally:
        os.chdir(prev_cwd)
        sys.path[:] = prev_sys_path

    print(f"\nProfile for {script_path.relative_to(root_dir)} (sorted by {args.sort}):")
    stats = pstats.Stats(profiler).sort_stats(args.sort)
    stats.print_stats(args.top)


if __name__ == "__main__":
    main()
