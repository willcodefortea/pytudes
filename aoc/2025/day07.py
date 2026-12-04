from typing import Sequence
from collections import Counter

import aoc

Data = Sequence[str]


def parse_input(lines: Sequence[str]) -> Data:
    return lines


def part_1(data: Data):
    return run_manifold(data)[0]


def part_2(data: Data):
    return run_manifold(data)[1].total()


def run_manifold(data: Data) -> tuple[int, Counter]:
    start = data[0].find("S")
    sources = Counter([start])
    splits = 0
    for row in data[1:]:
        new_sources = Counter()
        for x, count in sources.items():
            if row[x] == ".":
                new_sources[x] += count
            else:
                new_sources[x - 1] += count
                new_sources[x + 1] += count
                splits += 1

        sources = new_sources
    return splits, sources


TEST_INPUT = """.......S.......
...............
.......^.......
...............
......^.^......
...............
.....^.^.^.....
...............
....^.^...^....
...............
...^.^...^.^...
...............
..^...^.....^..
...............
.^.^.^.^.^...^.
...............""".split("\n")


def test_part_1():
    data = parse_input(TEST_INPUT)
    res = part_1(data)
    assert res == 21


def test_part_2():
    data = parse_input(TEST_INPUT)
    res = part_2(data)
    assert res == 40


SOLUTION = aoc.Solution(
    day=7,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=1600,
    part_2_answer=8632253783011,
    source_file=__file__,
)
