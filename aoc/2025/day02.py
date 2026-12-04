from typing import Sequence

import aoc

Data = Sequence[tuple[int, int]]


def parse_input(lines: Sequence[str]) -> Data:
    line = lines[0]

    chunks = line.split(",")
    pairs = []
    for chunk in chunks:
        p1, p2 = chunk.split("-")
        pairs.append((int(p1), int(p2)))

    return pairs


def part_1(data: Data):
    return sum(sum(_invalid_id(start, end)) for start, end in data)


def part_2(data: Data):
    return sum(sum(_invalid_id(start, end, any_repeats=True)) for start, end in data)


def _invalid_id(start: int, end: int, any_repeats: bool = False):
    invalids = set()

    # the various digit ranges we span
    digit_lengths = list(range(len(str(start)), len(str(end)) + 1))
    for num_length in digit_lengths:
        if any_repeats:
            # any block that divides the number at least twice
            block_lengths = [
                b for b in range(1, num_length // 2 + 1) if num_length % b == 0
            ]
        elif num_length % 2 == 0:
            block_lengths = [num_length // 2]
        else:
            block_lengths = []

        for block_length in block_lengths:
            multiplier = (10**num_length - 1) // (10**block_length - 1)

            # the seed must be exactly block_length digits and land within the range
            lowest_seed = max(10 ** (block_length - 1), -(-start // multiplier))
            highest_seed = min(10**block_length - 1, end // multiplier)

            for seed in range(lowest_seed, highest_seed + 1):
                invalids.add(seed * multiplier)

    return invalids


def test_invalid_id():
    assert _invalid_id(11, 22) == {11, 22}
    assert _invalid_id(95, 115) == {99}


def test_invalid_id_any_repeats():
    assert _invalid_id(95, 115, any_repeats=True) == {99, 111}
    assert _invalid_id(998, 1012, any_repeats=True) == {999, 1010}
    assert _invalid_id(222220, 222224, any_repeats=True) == {222222}
    assert _invalid_id(1698522, 1698528, any_repeats=True) == set()


def test_example_part_2():
    example = [
        "11-22,95-115,998-1012,1188511880-1188511890,222220-222224,"
        "1698522-1698528,446443-446449,38593856-38593862,565653-565659,"
        "824824821-824824827,2121212118-2121212124"
    ]
    assert part_2(parse_input(example)) == 4174379265


SOLUTION = aoc.Solution(
    source_file=__file__,
    day=2,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=43952536386,
    part_2_answer=54486209192,
)
