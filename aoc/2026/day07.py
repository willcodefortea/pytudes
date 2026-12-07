from dataclasses import dataclass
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
    equations = [to_equation(ins) for ins in data]

    # we have a large set of linear equations, now apply a Gauss-Jordan
    # elimination. (this is basically a standard linear equation solution but
    # at a larger scale...)

    # keep track of what we're substituting
    pivots: dict[str, Equation] = {}

    for eq in equations:
        # 1. Replace each name with a pivot (that has one)
        for name in list(eq.row):
            if name in pivots:
                eq = eq.minus(eq.row[name], pivots[name])

        # 2. Nothing left? Basically had a duplicate equation, so skip it
        if len(eq.row) == 0:
            if eq.rhs != (0, 0):
                raise ValueError("There's a contradiction here")
            continue

        # 3. Pick a new pivot, it doesn't matter which, and scale it to 1
        name = next(iter(eq.row))
        c = eq.row[name]
        eq = eq.divide_by(c)

        # 4. now go back and remove this new pivot from the older rows
        for other, p in pivots.items():
            if name in p.row:
                c = p.row[name]
                pivots[other] = p.minus(c, eq)

        # and finally, store this new pivot
        pivots[name] = eq

    # done! if there's no contradictions we _should_ have a pivot table that
    # contains to var equations, e.g. foo = point, so the resolve func is dead
    # simple

    def resolve(key: str):
        eq = pivots[key]

        if len(eq.row) != 1:
            raise ValueError("No solution found")

        x, y = eq.rhs

        if not x.is_integer() or not y.is_integer():
            raise ValueError(f"No integer solution found: {eq.rhs}")

        return x.numerator, y.numerator

    return resolve


@dataclass(frozen=True)
class Equation:
    row: dict[str, Fraction]
    rhs: tuple[Fraction, Fraction]

    def minus(self, c: Fraction, other: "Equation") -> "Equation":
        new_row = self.row.copy()

        for piv_name, piv_val in other.row.items():
            new_coefficient = self.row.get(piv_name, 0) - c * piv_val
            if new_coefficient == 0:
                del new_row[piv_name]
                continue

            new_row[piv_name] = new_coefficient

        new_rhs = self.rhs[0] - c * other.rhs[0], self.rhs[1] - c * other.rhs[1]

        return Equation(new_row, new_rhs)

    def divide_by(self, c: Fraction) -> "Equation":
        new_row = self.row.copy()
        for pname in self.row:
            new_row[pname] /= c
        rhs = (self.rhs[0] / c, self.rhs[1] / c)
        return Equation(new_row, rhs)


def to_equation(instruction: Instruction) -> Equation:
    key = instruction["key"]

    match instruction["type"]:
        case "absolute":
            # k is x, y
            # k = (x, y)
            x, y = instruction["point"]
            row = {key: Fraction(1)}
            rhs = (Fraction(x), Fraction(y))

        case "relative":
            # k is x, y away from  o
            # k = o + (x, y)
            # k - o = (x, y)
            x, y = instruction["point"]
            other = instruction["other"]
            row = {key: Fraction(1), other: Fraction(-1)}
            rhs = (Fraction(x), Fraction(y))

        case "between":
            # k is between f and s
            # k = f + (s - f) / 2
            # k = (s + f) / 2
            # 2k - f - s = 0
            first = instruction["first"]
            second = instruction["second"]
            row = {key: Fraction(2), first: Fraction(-1), second: Fraction(-1)}
            rhs = (Fraction(0), Fraction(0))

        case _:
            raise ValueError(f"Unknown instruction {instruction}")

    return Equation(row, rhs)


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
