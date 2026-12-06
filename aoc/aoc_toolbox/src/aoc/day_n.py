from typing import Sequence

import aoc

Data = Sequence[str]


def parse_input(lines: Sequence[str]) -> Data:
    return lines


def part_1(data: Data): ...


def part_2(data: Data): ...


TEST_INPUT = """
""".strip("\n").split("\n")


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == -1


def test_part_2():
    data = parse_input(TEST_INPUT)
    assert part_2(data) == -1


SOLUTION = aoc.Solution(
    day=1,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=-1,
    part_2_answer=-1,
    source_file=__file__,
)
