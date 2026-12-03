from typing import Sequence, TypedDict

import aoc


class Data(TypedDict):
    trees: list[tuple[int, int]]


def parse_input(lines: Sequence[str]) -> Data:
    data: Data = {"trees": []}

    for y, line in enumerate(lines):
        for x, char in enumerate(line):
            if char == "#":
                data["trees"].append((x, y))
    return data


def part_1(data: Data):
    return _count_squares(data, allow_rotations=False)


def part_2(data: Data):
    return _count_squares(data, allow_rotations=True)


def _count_squares(data: Data, allow_rotations: bool):
    """
    Give each corner a designation, and start looking for squares from c1.

    ..1.2..
    .......
    ..3.4..

    When they are rotated, we simply need to change how we look for the other
    corners

    ..1....
    .....2.
    .3.....
    ....4..

    Rather than looking for mirrors just using the change in x, also shift by
    the change in y.
    """
    num_squares = 0
    # use a set for faster membership tests
    trees = set(data["trees"])

    # .. but use the list to preserve the order
    for start_idx, tree in enumerate(data["trees"]):
        c1x, c1y = tree
        for c2x, c2y in data["trees"][start_idx + 1 :]:
            dy = c2y - c1y

            if dy and not allow_rotations:
                # no point exploring further
                break

            if c2x < c1x:
                # we've looped backed around, these will be considered as a
                # reflected corner, if they are one at all, so we can skip it
                # here
                continue

            # dx is the square's width, if no rotations are present
            dx = c2x - c1x

            # bottom left, c3
            c3x = c1x - dy
            c3y = c1y + dx

            # bottom right, c4
            c4x = c2x - dy
            c4y = c2y + dx

            if c3x < 0 or c4x < 0:
                # out of bounds, skip
                continue

            if dy > 0 and dx == 0:
                # not a rotation, but trying to be, skip
                continue

            if (c3x, c3y) in trees and (c4x, c4y) in trees:
                # we have a square!
                num_squares += 1

    return num_squares


TEST_DATA_1 = """#..#
.##.
.##.
#..#""".split("\n")

TEST_DATA_2 = """#...#
.....
..#.#
.....
#.#.#""".split("\n")

TEST_DATA_3 = """#.#.#
.....
#.#.#
.....
#.#.#""".split("\n")


TEST_DATA_4 = """.#...
....#
.....
#....
...#.""".split("\n")

TEST_DATA_5 = """#..#..#
.......
.......
#..#..#
.......
.......
#..#..#""".split("\n")

TEST_DATA_6 = """#######
#######
#######
#######
#######
#######
#######""".split("\n")


def test_part_1a():
    data = parse_input(TEST_DATA_1)
    assert part_1(data) == 2


def test_part_1b():
    data = parse_input(TEST_DATA_2)
    assert part_1(data) == 2


def test_part_1c():
    data = parse_input(TEST_DATA_3)
    assert part_1(data) == 5


def test_part_2a():
    data = parse_input(TEST_DATA_4)
    assert part_2(data) == 1


def test_part_2b():
    data = parse_input(TEST_DATA_5)
    assert part_2(data) == 6


def test_part_2c():
    data = parse_input(TEST_DATA_6)
    assert part_2(data) == 196


SOLUTION = aoc.Solution(
    day=3,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=405,
    part_2_answer=2433,
    source_file=__file__,
)
