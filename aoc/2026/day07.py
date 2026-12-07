from fractions import Fraction
from functools import cache
from typing import Sequence, TypedDict, Literal

import aoc


class Abs(TypedDict):
    type: Literal["absolute"]
    key: str
    point: tuple[int, int]


class Rel(TypedDict):
    type: Literal["relative"]
    key: str
    point: tuple[int, int]
    other: str


class Between(TypedDict):
    type: Literal["between"]
    key: str
    first: str
    second: str


Instruction = Abs | Rel | Between


Data = list[Instruction]


def parse_input(lines: Sequence[str]) -> Data:
    instructions: list[Instruction] = []
    for line in lines:
        chunks = line.split(" ")
        key = chunks[0]

        if "at" in line:
            loc = chunks[-1]
            x, y = loc.split(",")

            instructions.append(
                {
                    "type": "absolute",
                    "key": key,
                    "point": (int(x), int(y)),
                }
            )
        elif "from" in line:
            loc = chunks[2]
            other = chunks[-1]
            x, y = loc.split(",")

            instructions.append(
                {
                    "type": "relative",
                    "key": key,
                    "point": (int(x), int(y)),
                    "other": other,
                }
            )
        elif "between" in line:
            first = chunks[-3]
            second = chunks[-1]

            instructions.append(
                {
                    "type": "between",
                    "key": key,
                    "first": first,
                    "second": second,
                }
            )

        else:
            raise ValueError(f"Unknown instruction: {line}")

    return instructions


def part_1(data: Data):
    x, y = resolver(data)("SHOVEL")
    return f"{x},{y}"


def part_2(data: Data):
    # under a "big X". i graphed this thing. sneaky.
    x, y = resolver_linear(data)("X")
    return f"{x},{y}"


def resolver_linear(data: Data):
    """
    Build a resolver using linear algebra. Yikes.

    Okay so we're told that some instructions are trash, but the rest are not,
    they just point to other things we may not be interested in. The crux though
    is that not all keys required are reachable without substituting what they
    mean.

    In my data, X is -62,-298 from DFKC, but DFKC is only defined as part of
    another instruction. So we have:

        X is -62,-298 from DFKC,
        RBRW is -62,-298 from DFKC

    Which means if we know RBRW, we can figure out DFKC.

    You could do this substitution by hand, but who has the time.

    Instead, we can represent each type of instruction as an equation. Assuming
    that there's no contradiction, we end up with a large list of simultaneous
    equations, that we can then solve.

    A reminder for those in the back:

        Given three equations:

            (1)  P − Q = 4
            (2)  R − Q = 6
            (3)  R = 10

        From 1, pick a random pivot, say P

          Pivot table:
            P: P - Q = 4

        From 2, P isn't here, so pick a new random pivot, say R

          Pivot table:
            P: P - Q = 4
            R: R - Q = 6

        Then 3, we have no choice, and R is already a pivot, so take that pivot
        and subtract it from the equation.

          Pivot table:
            P: P - Q = 4
            R: R - Q = 6

            R - (R - Q) = 10 - 6
                      Q = 4

        Q is now the only thing left, so it becomes the pivot. Go back through
        the pivots and replace Q.

          Pivot table:
            P: P - Q = 4 -> P = 8
            R: R - Q = 6 -> R = 10
            Q:              Q = 4

        If Q wasn't the only remaining name, we'd pick a new pivot and keep
        going, assuming that later pivots would remove earlier names.

        Voila! Solved! But here we do it N times.
    """
    # group elements such that the rhs contains values, and lhs (row) contains
    # the named vars and their coefficients.
    # use Fraction to protect against any floating point issues.
    Row = dict[str, Fraction]
    Rhs = tuple[Fraction, Fraction]
    equations: list[tuple[Row, Rhs]] = []

    for instruction in data:
        key = instruction["key"]
        row: Row
        rhs: Rhs
        if instruction["type"] == "absolute":
            # k is x, y
            # k = (x, y)
            x, y = instruction["point"]
            row = {key: Fraction(1)}
            rhs = (Fraction(x), Fraction(y))
            equations.append((row, rhs))

        if instruction["type"] == "relative":
            # k is x, y away from  o
            # k = o + (x, y)
            # k - o = (x, y)
            x, y = instruction["point"]
            other = instruction["other"]
            row = {key: Fraction(1), other: Fraction(-1)}
            rhs = (Fraction(x), Fraction(y))
            equations.append((row, rhs))

        if instruction["type"] == "between":
            # k is between f and s
            # k = f + (s - f) / 2
            # k = (s + f) / 2
            # 2k - f - s = 0
            first = instruction["first"]
            second = instruction["second"]
            row = {key: Fraction(2), first: Fraction(-1), second: Fraction(-1)}
            rhs = (Fraction(0), Fraction(0))
            equations.append((row, rhs))

    # we have a large set of linear equations, now apply a Gauss-Jordan
    # elimination. (this is basically a standard linear equation solution but
    # at a larger scale...)

    def subtract(row, rhs, c, other_row, other_rhs):
        """Return (row - c*other_row, rhs - c*other_rhs), dropping zero coefficients."""
        new_row = row.copy()

        for piv_name, piv_val in other_row.items():
            new_coefficient = row.get(piv_name, 0) - c * piv_val
            if new_coefficient == 0:
                del new_row[piv_name]
                continue

            new_row[piv_name] = new_coefficient

        new_rhs = rhs[0] - c * other_rhs[0], rhs[1] - c * other_rhs[1]

        return new_row, new_rhs

    # keep track of what we're substituting
    pivots = {}

    for row, rhs in equations:
        row = row.copy()

        # 1. replace each name with a pivot (that has one)
        for name in list(row):
            if name in pivots:
                row, rhs = subtract(row, rhs, row[name], *pivots[name])

        # 2. nothing left? basically had a duplicate equation, so skip it
        if len(row) == 0:
            if rhs != (0, 0):
                raise ValueError("There's a contradiction here")
            continue

        # 3. pick a new pivot, it doesn't matter which, and scale it to 1
        name = list(row.keys())[0]
        c = row[name]
        for pname in row:
            row[pname] /= c
        rhs = (rhs[0] / c, rhs[1] / c)

        # 4. now go back and remove this new pivot from the older rows
        for piv_name, (piv_row, piv_rhs) in pivots.items():
            if name in piv_row:
                c = piv_row[name]
                piv_row, piv_rhs = subtract(piv_row, piv_rhs, c, row, rhs)
                pivots[piv_name] = piv_row, piv_rhs

        # and finally, store this new pivot
        pivots[name] = (row, rhs)

    # done! if there's no contradictions we _should_ have a pivot table that
    # contains to var equations, e.g. foo = point, so the resolve func is dead
    # simple

    def resolve(key: str):
        row, (x, y) = pivots[key]

        if len(row) != 1:
            raise ValueError("No solution found")

        if not x.is_integer() or not y.is_integer():
            raise ValueError(f"No integer solution found: {rhs}")

        return x.numerator, y.numerator

    return resolve


def resolver(data: Data):
    """
    A simple recursive resolver.

    This works fine for part 1, and cannot solve part 2 as we need to make
    substitutions.
    """
    key_to_instruction = dict((ins["key"], ins) for ins in data)

    @cache
    def resolve(key: str):
        instruction = key_to_instruction[key]

        if instruction["type"] == "absolute":
            res = instruction["point"]
            return res

        if instruction["type"] == "relative":
            other = instruction["other"]
            x_delta, y_delta = instruction["point"]
            x, y = resolve(other)
            return x + x_delta, y + y_delta

        if instruction["type"] == "between":
            x1, y1 = resolve(instruction["first"])
            x2, y2 = resolve(instruction["second"])
            loc = x1 + (x2 - x1) // 2, y1 + (y2 - y1) // 2
            return loc

        raise ValueError(f"Unknown instruction type: {instruction['type']}")

    return resolve


TEST_INPUT = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
""".strip("\n").split("\n")


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == "10185,13797"


def test_linear_solver():
    data = parse_input(TEST_INPUT)
    resolver = resolver_linear(data)
    assert resolver("SHOVEL") == (10185, 13797)


SOLUTION = aoc.Solution(
    day=7,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer="19621,15815",
    part_2_answer="18190,16368",
    source_file=__file__,
)
