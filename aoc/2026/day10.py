import heapq
import itertools
from collections.abc import Generator
from functools import cache
from typing import Sequence

import aoc

Grid = dict[complex, str]
Data = list[tuple[Grid, list[complex], list[complex]]]


def parse_input(lines: Sequence[str]) -> Data:
    data: Data = []

    def build_grid(start: int):
        grid = {}
        robots = []
        shelters = []

        for y, line in enumerate(lines[start:]):
            if not line.strip():
                break

            for x, char in enumerate(line):
                pos = x + y * 1j
                grid[pos] = char

                match char:
                    case "@":
                        robots.append(pos)
                    case "S":
                        shelters.append(pos)

        data.append((grid, robots, shelters))

    empty = True
    for y, line in enumerate(lines):
        if empty and line:
            build_grid(y)
            empty = False

        if not line.strip():
            empty = True

    return data


def part_1(data: Data):

    res = 1
    # for now assume each robot goes to the shelter
    for grid, robots, shelters in data:
        move_total = 0
        for robot, shelter in zip(robots, shelters):
            path = shortest_path(robot, shelter, grid)
            # path includes start, which isn't a move, so minus one
            move_total += len(path) - 1

        res *= move_total

    return res


def part_2(data: Data):
    res = 1
    for grid, robots, shelters in data:
        pairs = list(zip(robots, shelters))
        path = shortest_path_broadcast(pairs, grid)
        res *= len(path) - 1
    return res


def valid_moves(grid: Grid, pos: complex):
    deltas = 1j, -1j, 1, -1

    for delta in deltas:
        new_pos = pos + delta

        if grid[new_pos] != "#":
            yield new_pos


def shortest_path(start: complex, end: complex, grid: Grid):
    if start == end:
        return [start]

    paths: dict[complex, complex] = {}

    to_explore = [start]

    def build_path(pos: complex) -> list[complex]:
        parent = paths[pos]
        if parent == start:
            # don't go back any further
            return [start, pos]
        return [*build_path(parent), pos]

    while to_explore:
        pos = to_explore.pop(0)

        if pos == end:
            # we're done!
            return build_path(end)

        for move in valid_moves(grid, pos):
            if move not in paths:
                paths[move] = pos
                to_explore.append(move)

    raise ValueError("No solution found")


def shortest_path_broadcast(pairs: list[tuple[complex, complex]], grid: Grid):
    # our state is the location of each robot
    initial_state = tuple([p[0] for p in pairs])
    target_state = tuple([p[1] for p in pairs])
    # use a counter to break ties
    counter = itertools.count()

    path = {}

    costs = {initial_state: 0}

    def moves(state: tuple[complex, ...]) -> Generator[tuple[tuple[complex, ...], int]]:
        for delta in (-1, 1, -1j, 1j):
            new_state = []
            for pos in state:
                new_pos = pos + delta
                if grid[new_pos] == "#":
                    # can't move, so use old position
                    new_state.append(pos)
                else:
                    new_state.append(new_pos)
            yield tuple(new_state), 1

    @cache
    def shortest_distance(pos: complex, end: complex):
        return shortest_path(pos, end, grid)

    def distance(positions: tuple[complex, ...]):
        # robots move in parallel, so it's the max any
        # one robot is away that we care about
        distances = []
        for idx, pos in enumerate(positions):
            path_to_end = shortest_distance(pos, target_state[idx])
            distances.append(len(path_to_end))
        return max(distances)

    def get_path(positions: tuple[complex, ...]):
        if positions == initial_state:
            return [initial_state]
        return [*get_path(path[positions]), positions]

    def to_key(c: complex):
        return (c.real, c.imag)

    # Seed our explore by guess the distance to the end
    to_explore = [(distance(initial_state), next(counter), initial_state)]

    while to_explore:
        _, _, state = heapq.heappop(to_explore)

        if state == target_state:
            return get_path(state)

        for new_state, cost in moves(state):
            heuristic = costs[state] + cost + distance(new_state)

            if new_state not in costs:
                # not been here before
                costs[new_state] = costs[state] + cost
                path[new_state] = state
                heapq.heappush(
                    to_explore,
                    (heuristic, next(counter), new_state),
                )

            elif costs[state] + 1 < costs[new_state]:
                # as costs are 1, this can never be hit. nice to have as a
                # reminder though.

                # cheaper way to get here, update the paths
                costs[new_state] = costs[state] + 1
                path[new_state] = state

    raise ValueError("No solution found")


TEST_INPUT = """
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
""".strip("\n").split("\n")


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == 48384


def test_part_2():
    data = parse_input(TEST_INPUT)
    assert part_2(data) == 11424


SOLUTION = aoc.Solution(
    day=10,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=45408190464,
    part_2_answer=1076446800,
    source_file=__file__,
)
