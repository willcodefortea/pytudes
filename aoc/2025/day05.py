from typing import Sequence, Dict, TypedDict

import aoc


class Data(TypedDict):
    ingredients: list[int]
    ranges: list[tuple[int, int]]


def parse_input(lines: Sequence[str]) -> Data:
    data: Data = {"ingredients": [], "ranges": []}

    # create a consumable iterator...
    line_iter = iter(lines)

    # ...and exhaust the first batch as the ranges until we hit an empty line
    for line in line_iter:
        if not line:
            break
        lower, upper = line.split("-")
        data["ranges"].append((int(lower), int(upper)))

    # ...and consume the rest as ingredients
    for line in line_iter:
        data["ingredients"].append(int(line))

    return data


def part_1(data: Data):
    ranges = sorted(data["ranges"])

    fresh = 0
    for ingredient in data["ingredients"]:
        for lower, upper in ranges:
            if lower <= ingredient <= upper:
                fresh += 1
                break
    return fresh


def part_2(data: Data):
    # collapse the ranges
    original_ranges = sorted(data["ranges"])
    collapsed_ranges = [original_ranges[0]]

    for lower, upper in original_ranges[1:]:
        prev = collapsed_ranges.pop()
        prev_lower, prev_upper = prev

        if lower <= prev_upper:
            if upper <= prev_upper:
                # totally included, ignore
                collapsed_ranges.append(prev)
            else:
                # use the previous lower bound, and replace the new upper
                collapsed_ranges.append((prev_lower, upper))
        else:
            # non overlapping set
            collapsed_ranges.append(prev)
            collapsed_ranges.append((lower, upper))

    # then sum the differences, adding 1 to account for the inclusive bounds
    return sum(upper - lower + 1 for lower, upper in collapsed_ranges)


TEST_DATA = """3-5
10-14
16-20
12-18

1
5
8
11
17
32""".split("\n")


def test_part_1():
    data = parse_input(TEST_DATA)
    assert part_1(data) == 3


def test_part_2():
    data = parse_input(TEST_DATA)
    assert part_2(data) == 14


SOLUTION = aoc.Solution(
    day=5,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=505,
    part_2_answer=344423158480189,
    source_file=__file__,
)
