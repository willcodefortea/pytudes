import math
from typing import Sequence
import re

import aoc

Data = list[list[str]]


def parse_input(lines: Sequence[str]) -> Data:
    as_chunks = [re.findall("\S+", line) for line in lines]
    rotated = list(zip(*as_chunks))
    return rotated  # type: ignore


def part_1(data: Data):
    ops = {"+": sum, "*": math.prod}
    total = 0
    for problem in data:
        op = problem[-1]
        nums = aoc.tools.map(int, problem[:-1])
        total += ops[op](nums)
    return total


def part_2(data: Data):
    ops = {"+": sum, "*": math.prod}
    total = 0
    for problem in data:
        op = problem[-1]
        nums = aoc.tools.map(int, problem[:-1])
        total += ops[op](nums)


TEST_INPUT = """123 328  51 64 
 45 64  387 23 
  6 98  215 314
*   +   *   +  """.split("\n")


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == 4277556


def test_part_2():
    data = parse_input(TEST_INPUT)
    assert part_2(data) == 3263827


SOLUTION = aoc.Solution(
    day=6,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=6605396225322,
    part_2_answer=-1,
    source_file=__file__,
)
