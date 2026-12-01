from collections import Counter
from typing import Sequence

import aoc

Data = Sequence[int]


def parse_input(lines: Sequence[str]) -> Data:
    return [int(l) for l in lines if l]


def part_1(data: Data):
    counts = Counter(data)

    res = 1
    for common, _ in counts.most_common(3):
        res *= common
    return res


def part_2(data: Data):
    counts = Counter(data)

    res = 1
    for common, _ in counts.most_common()[-3:]:
        res *= common
    return res


test_data = [
    "57",
    "57",
    "55",
    "57",
    "76",
    "78",
    "57",
    "45",
    "43",
    "78",
    "43",
    "76",
    "43",
    "78",
    "57",
    "45",
    "57",
    "76",
    "43",
    "43",
    "76",
]


def test_part_1():
    res = part_1(parse_input(test_data))
    assert res == 186276


def test_part_2():
    res = part_2(parse_input(test_data))
    assert res == 193050


SOLUTION = aoc.Solution(
    source_file=__file__,
    day=1,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=108962172,
    part_2_answer=7919340,
)
