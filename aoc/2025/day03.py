from typing import Sequence

import aoc

Data = Sequence[str]


def parse_input(lines: Sequence[str]) -> Data:
    return [l for l in lines if l]


def part_1(data: Data):
    return sum(_find_joltage(b) for b in data)


def part_2(data: Data):
    return sum(_find_joltage(b, 12) for b in data)


def _find_joltage(bank: str, num_batteries: int = 2):
    batteries = [int(b) for b in bank]

    highs: list[int] = []

    def search(start_idx: int, size: int):
        end = size - 1
        search_space = batteries[start_idx:-end]
        if size == 1:
            search_space = batteries[start_idx:]

        winning = 0
        winning_idx = start_idx
        for n, b in enumerate(search_space, start_idx):
            if b > winning:
                winning = b
                winning_idx = n

        return winning_idx

    start_idx = 0
    for n in range(num_batteries):
        high_idx = search(start_idx, num_batteries - n)
        start_idx = high_idx + 1
        high = batteries[high_idx]
        highs.append(high)

    res = 0
    for n, bat in enumerate(highs[::-1]):
        res += bat * 10**n

    return res


def test_joltage():
    assert _find_joltage("987654321111111") == 98
    assert _find_joltage("811111111111119") == 89
    assert _find_joltage("234234234234278") == 78
    assert _find_joltage("818181911112111") == 92


def test_large_joltage():
    assert _find_joltage("987654321111111", 12) == 987654321111


SOLUTION = aoc.Solution(
    source_file=__file__,
    day=3,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=17330,
    part_2_answer=171518260283767,
)
