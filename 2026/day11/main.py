# --- EXAMPLE ---
# acc = acc + 48 if acc < 460
# acc = 1538 - acc
# acc = 2109 - acc if acc > 1055
# acc = acc + 513
# acc = acc + -8 if acc > 1554
# acc = 3937 - acc
# acc = 4773 - acc if acc > 2385
# acc = acc + 1 if acc > 2380
# acc = 4765 - acc if acc < 2382
# acc = acc + -1 if acc < 2384
# acc = 4769 - acc if acc < 2385
# acc = acc + -359

# --- Instruction Tokens ---
# 0: "acc"
# 1: "="
# 2: value1 ("acc" or int)
# 3: operator ('+', or '-')
# 4: value2 ("acc" or int)
# 5: [optional] "if"
# 6: [optional] value1 ("acc" or int)
# 7: [optional] conditional operator ('<' or '>')
# 8: [optional] value2 ("acc" or int)

from __future__ import annotations

from dataclasses import dataclass
from typing import override

from shared import (
    check_example_file,
    print_answer,
    print_heading,
    read_input_lines,
    trace,
)

EXPECTED = 3545

ADDITION = "+"
SUBTRACTION = "-"
LESS_THAN = "<"
GREATER_THAN = ">"


@dataclass(frozen=True)
class Conditional:
    operator: str
    value1: int | str
    value2: int | str

    @override
    def __str__(self):
        return f"{self.value1} {self.operator} {self.value2}"


@dataclass(frozen=True)
class Instruction:
    operator: str
    value1: int | str
    value2: int | str
    conditional: Conditional | None

    @override
    def __str__(self):
        equation_str = f"acc = {self.value1} {self.operator} {self.value2}"
        if self.conditional is None:
            return equation_str
        conditional = self.conditional
        cond_str = f"{conditional.value1} {conditional.operator} {conditional.value2}:"
        return f"{cond_str}\n\t{equation_str}"


def _parse_operand(token: str) -> int | str:
    try:
        return int(token)
    except ValueError:
        return token


def _parse_instruction_string(instruction_str: str) -> Instruction:
    tokens = instruction_str.split()
    if len(tokens) < 5 or tokens[0] != "acc" or tokens[1] != "=":
        raise ValueError(f"Malformed instruction: {instruction_str!r}")

    value1 = _parse_operand(tokens[2])
    operator = tokens[3]
    value2 = _parse_operand(tokens[4])

    conditional: Conditional | None = None
    if len(tokens) > 5:
        if len(tokens) != 9 or tokens[5] != "if":
            raise ValueError(f"Malformed instruction: {instruction_str!r}")
        conditional = Conditional(
            operator=tokens[7],
            value1=_parse_operand(tokens[6]),
            value2=_parse_operand(tokens[8]),
        )

    return Instruction(
        operator=operator, value1=value1, value2=value2, conditional=conditional
    )


def _handle_conditional(conditional: Conditional, acc: int) -> bool:
    value1: int = conditional.value1 if type(conditional.value1) == int else acc
    value2: int = conditional.value2 if type(conditional.value2) == int else acc

    if conditional.operator == LESS_THAN:
        trace(f"{value1 < value2}: {value1} < {value2}")
        return value1 < value2
    if conditional.operator == GREATER_THAN:
        trace(f"{value1 > value2}: {value1} > {value2}")
        return value1 > value2
    raise ValueError(f"Invalid operator: {conditional.operator}")


def _print_instruction(instruction: str, acc: int = 0) -> None:
    trace(f"Raw: {instruction}", depth=0)
    inst = _parse_instruction_string(instruction)
    trace(
        f"Parsed: op={inst.operator!r}, val1={inst.value1!r}, val2={inst.value2!r}",
        depth=1,
    )
    if inst.conditional is not None:
        cond = inst.conditional
        trace("Conditional:", depth=1)
        trace(f"{cond.value1} {cond.operator} {cond.value2}", depth=2)
        result = _handle_conditional(cond, acc)
        trace(f"Evaluated (acc={acc}): {result}", depth=2)
    trace("", pause=True)


def part1(lines: list[str]) -> int:
    acc = 2026  # item we are looking for

    instructions = [
        _parse_instruction_string(instruction_str) for instruction_str in lines
    ]

    for instruction in instructions:
        if instruction.conditional and not _handle_conditional(
            instruction.conditional, acc
        ):
            continue

        value1: int = instruction.value1 if isinstance(instruction.value1, int) else acc
        value2: int = instruction.value2 if isinstance(instruction.value2, int) else acc

        if instruction.operator == ADDITION:
            acc = value1 + value2
            trace(f"{acc} = {value1} + {value2}")
        elif instruction.operator == SUBTRACTION:
            acc = value1 - value2
            trace(f"{acc} = {value1} - {value2}")
        else:
            raise ValueError(f"Invalid operator {instruction.operator}")

    return acc


# --- EXAMPLE REVERSED ---
#
# END OF LAST STEP: acc = 2026
#
# Line 12: acc = acc + -359
#   - Must become 2026 -> before this line, acc was: 2026 - (-359) = 2385
#
# Line 11: acc = 4789 - acc if acc < 2385
#   - acc must be 2385 after line 11
#   - if condition was TRUE (acc < 2385): 4769 - before = 2385 -> before = 4769 - 2385 = 2384. (acc was 2384 before line 11, so cond was TRUE)
#   - if condition was FALSE (acc >= 2385): then condition didn't run and acc was 2385 before line 11.
#   - therefore, acc must have been either 2384 or 2385 before line 11
#
# Line 10: acc = acc + -1 if acc < 2384
#   - Must be either 2384 or 2385 after line 10
#   - If cond was TRUE (acc < 2384 before line 10): then acc was 2384 + 1 or 2385 + 1 before line 10 -> {2385, 2386}
#       - double check, do those values satisfy cond? 2385 and 2386 are not < 2384, so they coulnd't have been the values before line 10 that produced a true statement.
#   - If cond was FALSE (acc >= 2384 before line 10): then the input values did not change on line 10
#     they were {2384, 2385}. Both would satisfy the false condition, so both are still valid
#
# Line 9: acc = 4765 - acc if acc < 2382
#   - Must be either 2384 or 2385 after line 9 runs.
#   - If cond was TRUE (acc < 2382 before line 9): then 2384 = 4765 - before AND 2385 = 4765 - before => before = 4765 - 2384 AND before = 4765 - 2385
#     before = 2381 AND before = 2380 => {2380, 2381}
#   - If cond was FALSE (acc >= 2382 before line 9): then values didn't change and they were either 2384 or 2385.
#     since both satisfy false cond (both are >= 2382), they are both still valid
#   - possible vals: {2380, 2381, 2384, 2385}
#
# Line 8:


# List of inclusive intervals
# [(5, 10), (20, 30)] => {5, 6, 7, 8, 9, 10, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30}
# Easier way to store massive ranges instead of iterating over each num
type Ranges = list[tuple[int, int]]

# Integer representations of infinity 10^30 and -10^30
NEG_INF = -(10**30)
POS_INF = 10**30


def _merge(ranges: Ranges) -> Ranges:
    """Sorts intervals and combines any that overlap or touch.

    Example: [(1, 5), (6, 9), (20, 25)] -> [(1, 9), (20, 25)]. Keeping ranges
    merged and sorted lets the other helpers assume the intervals are
    non-overlapping and in order.

    Args:
        ranges: Inclusive (low, high) intervals in any order. Intervals with
            low > high are treated as empty and dropped.

    Returns:
        A sorted list of non-overlapping, non-adjacent intervals.
    """
    merged: Ranges = []
    for low, high in sorted(ranges):
        # Low can't be higher than high. That's just empty
        # This gets made wen two intervals who don't overlap intersect.
        if low > high:
            continue
        # If this interval starts inside of another interval or directly borders one, so extend
        # e.g. (1, 10) and (5, 15) and (1, 10) and (11, 15)
        if merged and low <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], high))
        else:
            merged.append((low, high))
    return merged


def _intersect(a: Ranges, b: Ranges) -> Ranges:
    """Returns only the values that are in both `a` and b`.

    The overlap of two intervals is (max of the lows, min of the highs).
    Every interval in `a` is compared with every interval in `b`; pairs that

    Args:
        a: First set of intervals.
        b: Second set of intervals.

    Returns:
        Merged intervals covering the values present in both inputs.
    """
    return _merge(
        [
            (max(a_low, b_low), min(a_high, b_high))
            for a_low, a_high in a
            for b_low, b_high in b
        ]
    )


def _complement(ranges: Ranges) -> Ranges:
    """Returns every value NOT in `ranges` (within NEG_INF..INF).

    Example: [(5, 10)] -> [(NEG_INF, 4), (11, INF)]. The sorted intervals
    are walked and the gap in from of each one is emitted.

    Args:
        ranges: Sorted, non-overlapping intervals (as returned by _merge).

    Returns:
        Intervals covering everything outside `ranges`.
    """
    out: Ranges = []
    prev = NEG_INF  # first value not yet accounted for
    for low, high in ranges:
        if low > prev:
            out.append((prev, low - 1))  # gap between the last interval and this one
        prev = high + 1  # next uncovered value starts right after this interval
    if prev <= POS_INF:
        out.append((prev, POS_INF))  # trailing gap after final interval
    return out


def _conditional_ranges(cond: Conditional) -> Ranges:
    """Returns the range of acc values for which the conditional is True.

    Conditionals are always a comparison between `acc` and a number, e.g.
    `acc < 5` or `5 > acc`, so the true set is always one open-ended interval.

    Args:
        cond: The conditional to evaluate symbolically.

    Returns:
        A single-interval list of acc values that make `cond` True.

    Raises:
        ValueError: If the operator is not '<' or '>', or if the conditional
            is not a comparison between `acc` and an integer.
    """
    if cond.operator not in (LESS_THAN, GREATER_THAN):
        raise ValueError(f"Invalid operator: {cond.operator}")

    # Form: acc <op> n
    if cond.value1 == "acc" and isinstance(cond.value2, int):
        n = cond.value2
        # acc < n   -> everything up to n - 1
        # acc > n   -> everything from n + 1 on
        return [(NEG_INF, n - 1)] if cond.operator == LESS_THAN else [(n + 1, POS_INF)]

    # Form: n <op> acc (the comparison is flipped relative to acc)
    if cond.value2 == "acc" and isinstance(cond.value1, int):
        n = cond.value1
        # n < acc   -> acc > n -> everything from n + 1 on
        # n > acc   -> acc < n -> everything up to n - 1
        return [(n + 1, POS_INF)] if cond.operator == LESS_THAN else [(NEG_INF, n - 1)]

    raise ValueError(f"Unsupported conditional: {cond}")


def _shift(ranges: Ranges, shift_amount: int) -> Ranges:
    """Adds `shift_amount` to every value in every interval.

    Shifting both ends of an interval by `shift_amount` shifts every value inside of it by

    Args:
        ranges: Intervals to shift.
        shift_amount: Amount to add to each endpoint (may be negative).

    Returns:
        The shifted intervals.
    """
    return [(low + shift_amount, high + shift_amount) for low, high in ranges]


def _reflect(ranges: Ranges, constant: int) -> Ranges:
    """Maps every value v to (constant - v).

    Subtracting from a constant flips the intervals's direction: the old low
    end becomes the new high end, so (low, high) -> (constant - high, constant - low).

    Args:
        ranges: Intervals to reflect.
        constant: The constant to subtract each value from.

    Returns:
        Merged, sorted intervals containing every (c - v).
    """
    return _merge([(constant - high, constant - low) for low, high in ranges])


def _get_candidates(instruction: Instruction, ranges: Ranges) -> Ranges:
    """Undoes the math of one instruction.

    `ranges` holds the values acc could have been AFTER the instruction. This
    returns the values acc would have had to be BEFORE it, assuming the
    instruction actually ran (conditionals handled in part2).

    Args:
        instruction: The instruction whose arithmetic is being inverted.
        possible_vals: Possible acc values after the instruction.

    Returns:
        Possible acc values before the instruction. Returned unchanged if the
        instruction doesn't involve `acc` in a way that can be inverted.
    """
    v1, v2 = instruction.value1, instruction.value2
    if instruction.operator == ADDITION:
        # acc = acc + n     -> before = after - n
        if v1 == "acc" and isinstance(v2, int):
            return _shift(ranges, -v2)
        # acc = n + acc     -> before = after - n
        if v2 == "acc" and isinstance(v1, int):
            return _shift(ranges, -v1)
    elif instruction.operator == SUBTRACTION:
        # acc = acc - n     -> before = after + n
        if v1 == "acc" and isinstance(v2, int):
            return _shift(ranges, v2)
        # acc = n - acc     -> before = n - after (reflection, not shift)
        if v2 == "acc" and isinstance(v1, int):
            return _reflect(ranges, v1)
    return ranges


def part2(lines: list[str]) -> int:
    # Work backwards: strt from last instruction and go to first
    instructions = reversed([_parse_instruction_string(line) for line in lines])

    # After the final instruction, acc must be exactly 2026.
    ranges: Ranges = [(2026, 2026)]

    for idx, instruction in enumerate(instructions):
        trace(f"[{idx}]: {instruction}")
        trace(f"Possible ranges: {ranges}")

        # Step 1: assume the instruction ran, and invert its math
        candidates = _get_candidates(instruction, ranges)
        trace(f"Inverted candidates (before math): {candidates}")

        if instruction.conditional is not None:
            # All acc values (before the instruction) that make the condition True.
            satisfied = _conditional_ranges(instruction.conditional)

            # Case A: the instruction RAN. The inverted candidates are only valid
            # if the condition was actually True for that starting value, so
            # keep just the candidates that fall inside the "satisfied" range.
            from_executed = _intersect(candidates, satisfied)

            # Case B: the instruction was SKIPPED. acc didn't change, so the
            # value before equals the value after. That's only possible if the
            # condition was False, so keep the current ranges that fall
            # OUTSIDE the "satisfied" range.
            from_skipped = _intersect(ranges, _complement(satisfied))

            # A starting value is valid if it could have come from either case.
            candidates = _merge(from_executed + from_skipped)

        trace(f"Next possible ranges (before): {candidates}", pause=True)
        ranges = candidates

    # Count num of integers
    return sum(high - low + 1 for low, high in ranges)


if __name__ == "__main__":
    print_heading("Day 11")
    check_example_file(
        part_num=1, solve=part1, expected=EXPECTED, parser=str.splitlines
    )
    print_answer(part_num=1, answer=part1(read_input_lines()))
    check_example_file(part_num=2, solve=part2, expected=40, parser=str.splitlines)
    print_answer(part_num=2, answer=part2(read_input_lines()))
