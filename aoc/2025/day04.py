from typing import Sequence

import aoc

Data = dict[tuple[int, int], str]


def parse_input(lines: Sequence[str]) -> Data:
    # return [l for l in lines if l]
    grid = {}
    for y, line in enumerate(lines):
        for x, char in enumerate(line):
            grid[(x, y)] = char
    return grid


def part_1(data: Data):
    xs, ys = zip(*data.keys())
    y_max = max(ys)
    x_max = max(xs)

    allowed = 0
    for x, y in data:
        paper = [
            char for _, _, char in _neighbours8(x, y, x_max, y_max, data) if char == "@"
        ]
        if len(paper) < 4 and data[(x, y)] == "@":
            allowed += 1

    return allowed


def part_2(data: Data):
    xs, ys = zip(*data.keys())
    y_max = max(ys)
    x_max = max(xs)

    result = 0
    prev_state = data.copy()

    while True:
        state = prev_state.copy()

        changed = False
        for x, y in state:
            paper = [
                char
                for _, _, char in _neighbours8(x, y, x_max, y_max, prev_state)
                if char == "@"
            ]

            if len(paper) < 4 and prev_state[x, y] == "@":
                result += 1
                state[x, y] = "."
                changed = True

        if not changed:
            break

        prev_state = state

    return result


def _neighbours8(x: int, y: int, x_max: int, y_max: int, grid: Data):
    deltas = ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1))

    for dx, dy in deltas:
        nx = x + dx
        ny = y + dy

        if 0 <= nx <= x_max and 0 <= ny <= y_max:
            yield nx, ny, grid[(nx, ny)]


TEST_INPUT = """..@@.@@@@.
@@@.@.@.@@
@@@@@.@.@@
@.@@@@..@.
@@.@@@@.@@
.@@@@@@@.@
.@.@.@.@@@
@.@@@.@@@@
.@@@@@@@@.
@.@.@@@.@.""".split("\n")


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == 13


def test_part_2():
    data = parse_input(TEST_INPUT)
    assert part_2(data) == 43


SOLUTION = aoc.Solution(
    day=4,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=1508,
    part_2_answer=8538,
    source_file=__file__,
)
