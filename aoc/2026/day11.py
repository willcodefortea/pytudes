import operator as op_
import re
from typing import Callable, NamedTuple, Sequence

import aoc


class Conditional(NamedTuple):
    op: Callable
    val: int


class Instruction(NamedTuple):
    lhs: str | int
    rhs: str | int
    op: Callable
    conditional: Conditional | None


Data = list[Instruction]


def parse_input(lines: Sequence[str]) -> Data:
    instructions: list[Instruction] = []
    reg = re.compile(r"acc = (\S+) (\S) (\S+)")

    for line in lines:
        conditional: Conditional | None = None
        lhs, line_op, rhs = reg.match(line).groups()

        # for simplicity, arrange so acc is always on the lhs
        if lhs == "acc":
            # already done!
            rhs = int(rhs)
        else:
            lhs = int(lhs)

        op = op_.add if line_op == "+" else op_.sub

        if "if" in line:
            _, line_op, val = line.split(" if ")[1].split(" ")
            conditional = Conditional(
                op_.lt if line_op == "<" else op_.gt,
                int(val),
            )

        instruction = Instruction(lhs, rhs, op, conditional)
        instructions.append(instruction)

    return instructions


def part_1(instructions: Data):
    acc = 2026

    for instruction in instructions:
        lhs, rhs, op, cond = instruction
        if cond and not cond.op(acc, cond.val):
            continue

        if lhs == "acc":
            acc = op(acc, rhs)
        else:
            acc = op(lhs, acc)

    return acc


def part_2(data: Data):
    """
    Ah so we need the instructions to equate to 2026, rather than feeding that
    in.

    Our initial domain is any integer, positive and negative. But as some rules
    are conditional we can lower the boundaries. For each instruction, we want
    to perform the inversion, and see what works.

    What's interesting is that the conditionals trigger branching...

    Let's go through the test data, in reverse order.

        Targets: {2026}
            acc = acc + -359
            Always runs, so new target is 2385

        Targets: {2385}
            acc = 4769 - acc if acc < 2385
            Outputs target IF value is 2384, otherwise fails
            Only runs if incoming value is less than 2385
            But we WANT 2385, so we have two values it can be

        Targets: {2384, 2385}
            acc = acc + -1 if acc < 2384
            Outputs target IF value is 2384, otherwise fails
            Only runs if incoming value is less than 2384
            If it is, we can't reach our targets, so we still have two.

        Targets: {2384, 2385}
            acc = 4765 - acc if acc < 2382
            We have two outcomes we need to hit, both fail the conditional
            so we keep both of those, and add two more 2381 and 2380

        Targets: {2384, 2385, 2381, 2380}
            etc

        The interesting thing here is that every time we meet a conditional,
        for every value that doesn't meet it we keep it, and we generate a new
        input. This means that we potentially double the number of targets each
        time.

        Our input is 172 lines long. So tracking every possible value is not
        going to work.

        Instead track _ranges_, and test against those. Splitting them if the
        conditional requires.
    """
    ranges = [(2026, 2026)]

    for instruction in data[::-1]:
        lhs, rhs, op, conditional = instruction

        # invert the operation
        new_op = op_.sub if op == op_.add else op_.add
        mul = 1 if new_op == op_.add else -1

        new_ranges = []
        for r in ranges:
            if lhs == "acc":
                # acc + c
                new_range = shift(r, rhs * mul)
            else:
                if new_op == op_.sub:
                    # same as above, just the other side c + acc
                    new_range = shift(r, lhs * mul)
                else:
                    # c - acc, need to flip!
                    new_range = flip(r, lhs)

            if conditional:
                if conditional.op == op_.lt:
                    applied = lt_range(new_range, conditional.val)
                    excluded = lt_range(r, conditional.val, invert=True)
                else:
                    applied = gt_range(new_range, conditional.val)
                    excluded = gt_range(r, conditional.val, invert=True)

                if applied:
                    new_ranges.append(applied)
                if excluded:
                    new_ranges.append(excluded)
            else:
                # no conditional, just use the new range
                new_ranges.append(new_range)

        new_ranges = sorted(new_ranges)
        # now collapse
        collapsed = [new_ranges[0]]
        for lo, hi in new_ranges[1:]:
            prev_lo, prev_hi = collapsed[-1]

            if prev_hi < lo - 1:
                # is bigger
                collapsed.append((lo, hi))

            elif prev_hi > hi:
                # is consumed, do nothing
                continue

            elif prev_lo < lo and prev_hi <= hi:
                collapsed.pop()
                collapsed.append((prev_lo, hi))

        ranges = collapsed
    return sum((hi - lo + 1) for lo, hi in collapsed)


def part2_set(data: Data):
    targets = {2026}
    for instruction in data[::-1]:
        lhs, rhs, op, conditional = instruction

        # invert the operation
        new_op = op_.sub if op == op_.add else op_.add

        new_targets = set()

        for target in targets:
            if lhs == "acc":
                new_target = new_op(target, rhs)
            else:
                new_target = op(lhs, target)

            if conditional:
                if conditional.op(new_target, conditional.val):
                    new_targets.add(new_target)
                if not conditional.op(target, conditional.val):
                    new_targets.add(target)
            else:
                new_targets.add(new_target)

        targets = new_targets

    return len(targets)


Range = tuple[int, int]


def shift(r: Range, amount: int):
    """
    range + C

    (5, 8) + 10 == (15, 18)
    """
    return (r[0] + amount, r[1] + amount)


def flip(r: Range, amount: int):
    """
    c - range.

    Given 10 - (5, 8) == 5, 4, 3, 2 == (2, 5)
    Given 7 - (5, 8) == -1, 0, 1, 2 == (-1, 2)
    """
    return (amount - r[1], amount - r[0])


def lt_range(r: Range, val: int, invert: bool = False):
    lo, hi = r
    if val > hi:
        # entire  range included
        return (lo, hi) if not invert else ()

    if val <= lo:
        # entire range excluded
        return () if not invert else (lo, hi)

    # we're somewhere in the middle
    return (lo, val - 1) if not invert else (val, hi)


def gt_range(r: Range, val: int, invert: bool = False):
    lo, hi = r
    if val < lo:
        # entire range included
        return (lo, hi) if not invert else ()
    if val >= hi:
        # entire range excluded
        return () if not invert else (lo, hi)

    # we're somewhere in the middle
    return (val + 1, hi) if not invert else (lo, val)


TEST_INPUT = """
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
""".strip("\n").split("\n")


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == 3545


def test_part_2():
    data = parse_input(TEST_INPUT)
    assert part_2(data) == 40


def test_shift():
    assert shift((5, 8), 10) == (15, 18)


def test_flip():
    assert flip((5, 8), 10) == (2, 5)
    assert flip((5, 8), 7) == (-1, 2)


def test_lt_range():
    assert lt_range((5, 8), 7) == (5, 6)
    assert lt_range((1, 8), 1) == ()
    assert lt_range((1, 8), 8) == (1, 7)
    assert lt_range((1, 8), 9) == (1, 8)


def test_gt_range():
    assert gt_range((5, 8), 6) == (7, 8)
    assert gt_range((1, 8), 8) == ()
    assert gt_range((1, 8), 1) == (2, 8)
    assert gt_range((1, 8), 0) == (1, 8)


SOLUTION = aoc.Solution(
    day=11,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=20000939,
    part_2_answer=181611556387898,
    source_file=__file__,
)
