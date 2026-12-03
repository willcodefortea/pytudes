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
    # each tree is potentially one corner, and are stored in order. advance to
    # a second corner and then check membership for the others
    num_squares = 0
    for start_idx, tree in enumerate(data["trees"]):
        c1x, c1y = tree
        for c2x, c2y in data["trees"][start_idx + 1 :]:
            if c2y != c1y:
                # on a new row, no more candidates
                break

            # on the same row. let's check mirrors
            square_width = c2x - c1x

            # bottom left
            c3x = c1x
            c3y = c1y + square_width

            # bottom right
            c4x = c2x
            c4y = c3y

            if (c3x, c3y) in data["trees"] and (c4x, c4y) in data["trees"]:
                # we have a square!
                num_squares += 1

    return num_squares


def part_2(data: Data):
    # each tree is potentially one corner, and are stored in order. advance to
    # a second corner and then check membership for the others
    num_squares = 0
    for start_idx, tree in enumerate(data["trees"]):
        c1x, c1y = tree
        for c2x, c2y in data["trees"][start_idx + 1 :]:
            dy = 0
            if c2y != c1y:
                # on a new row, so we apply a rotation
                dy = c2y - c1y

            if c2x < c1x:
                # we've looped backed around
                continue

            # on the same row. let's check mirrors
            dx = c2x - c1x

            # bottom left
            c3x = c1x - dy
            c3y = c1y + dx

            # bottom right
            c4x = c2x - dy
            c4y = c2y + dx

            if c3x < 0 or c4x < 0:
                # out of bounds, skip
                continue

            if dy > 0 and dx == 0:
                # not a rotation, but trying to be, skip
                continue

            # print(dx, dy)
            # print((c1x, c1y), (c2x, c2y), (c3x, c3y), (c4x, c4y))
            if (c3x, c3y) in data["trees"] and (c4x, c4y) in data["trees"]:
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
