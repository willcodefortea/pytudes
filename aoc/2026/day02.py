import itertools
import collections
from typing import Sequence

import aoc

Data = str


def parse_input(lines: Sequence[str]) -> Data:
    return lines[0]


# richard of york...
SEQUENCE = "roygbv"


def part_1(program: Data):
    distances = _distance_map()

    current_loc = "r"
    distance_travelled = 0
    for instruction in program:
        distance_travelled += distances[current_loc, instruction]
        current_loc = instruction

    return distance_travelled


def part_2(data: Data):
    distances = _distance_map()

    # build a priority map - probably a better way to do this, given distances
    # can be inverted etc
    priority: dict[str, list[str]] = {}
    for loc in SEQUENCE:
        priority[loc] = []

        distance = sorted(
            [(distances[loc, end], end) for end in SEQUENCE],
            reverse=True,
        )
        _, furthest_chars = zip(*distance)
        # unzipping loses the type, silly python
        priority[loc] = furthest_chars  # type: ignore

    # now we have a list of priority instructions, we can use 'em
    num_inputs = collections.Counter(data)
    current_loc = "r"
    distance_travelled = 0
    for _ in data:
        for best in priority[current_loc]:
            # we keep checking things that we have no more instructions for,
            # but it's quick so who cares
            if num_inputs[best]:
                distance_travelled += distances[current_loc, best]
                num_inputs[best] -= 1

                current_loc = best
                break

    return distance_travelled


def _distance_map():
    """Build a distance pair for each character in the sequence"""
    distances: dict[tuple[str, str], int] = {}

    for char in SEQUENCE:
        distances[char, char] = len(SEQUENCE)

    for pair in itertools.permutations(SEQUENCE, 2):
        start, end = pair
        start_idx = SEQUENCE.index(start)
        end_idx = SEQUENCE.index(end)

        if start_idx < end_idx:
            distances[start, end] = end_idx - start_idx
        else:
            distances[start, end] = len(SEQUENCE) - start_idx + end_idx

    return distances


def test_part_1():
    assert part_1("obbvb") == 16
    assert part_1("roygbv") == 11
    assert part_1("vbgyor") == 30
    assert part_1("vvvvvv") == 35


def test_part_2():
    assert part_2("rybryb") == 32
    assert part_2("vrvbvg") == 33
    assert part_2("groovyyoyo") == 55
    assert part_2("roygbvroygbvroygbv") == 103


SOLUTION = aoc.Solution(
    day=2,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=3914,
    part_2_answer=6451,
    source_file=__file__,
)
