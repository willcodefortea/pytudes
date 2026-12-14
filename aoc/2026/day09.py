from typing import Sequence

import aoc

Data = list[list[str]]

N = 1 << 0
E = 1 << 1
S = 1 << 2
W = 1 << 3

TILES = {
    W | E: "-",
    N | S: "|",
    E | S: "F",
    N | E: "L",
    N | W: "J",
    W | S: "7",
}
TILE_MASK = dict((v, k) for k, v in TILES.items())


def parse_input(lines: Sequence[str]) -> Data:
    return [[c for c in line] for line in lines]


def part_1(data: Data):
    data = place_until_stuck(data)
    return printing_cost(data)


def place_until_stuck(data: Data) -> Data:
    old_sig = sig(data)
    while True:
        data = place_tiles(data)
        new_sig = sig(data)
        if new_sig == old_sig:
            return data
        old_sig = new_sig


def part_2(data: Data):
    # so first of all, place tiles until we cannot anymore
    data = place_until_stuck(data)

    def step(grid: Data):
        grid = [line[:] for line in grid]
        x, y = first_empty(grid)
        candidates = possible_tiles(grid, x, y)

        for candidate in candidates:
            grid[y][x] = candidate
            filled_grid = place_until_stuck(grid)

            solved = sum(len([c for c in l if c == "."]) for l in filled_grid) == 0

            if solved:
                yield filled_grid
            else:
                is_loop = contains_a_loop(filled_grid)
                if is_loop:
                    continue
                else:
                    yield from step(filled_grid)

    for sol in step(data):
        if sol is not None and is_a_loop(sol):
            return printing_cost(sol)


def sig(data: Data):
    return "".join("".join(line) for line in data)


def contains_a_loop(data: Data):
    seen = set()
    for y in range(len(data)):
        for x in range(len(data[0])):
            if (x, y) in seen:
                continue

            if data[y][x] not in "#.":
                loop, path = walk_loop(data, x, y)

                if loop:
                    return True

                seen |= set(path)


def first_empty(data: Data):
    # find the first non-empty tile, doesn't matter which
    for y in range(len(data)):
        for x in range(len(data[0])):
            if data[y][x] == ".":
                return x, y


def first_non_empty(data: Data):
    # find the first non-empty tile, doesn't matter which
    for y in range(len(data)):
        for x in range(len(data[0])):
            if data[y][x] != "#" and data[y][x] != ".":
                return x, y


def is_a_loop(data: Data):
    # count how many steps it _should_ take
    num_jumps = sum(len([c for c in l if c not in "#"]) for l in data)

    # it doesn't matter which direction we begin in
    x, y = first_non_empty(data)
    is_loop, loop = walk_loop(data, x, y)

    return is_loop and len(loop) == num_jumps


def walk_loop(grid: Data, x: int, y: int):
    start_mask = TILE_MASK[grid[y][x]]
    # it doesn't matter which direction we begin in
    dir = start_mask & E or start_mask & S or start_mask & N or start_mask & W

    visited = set()
    pos = x, y
    while pos not in visited:
        visited.add(pos)

        try:
            pos = move(x, y, dir)
        except KeyError:
            return False, visited
        x, y = pos
        # our new direction is not the previous one
        # say we came in by travelling WEST, from this tile's perspective it was
        # from the EAST
        char = grid[y][x]
        if char == ".":
            return False, visited
        dir = TILE_MASK[char] ^ opposite(dir)

    return True, visited


def place_tiles(grid: Data) -> Data:
    grid = [line[:] for line in grid]
    for y in range(len(grid)):
        for x in range(len(grid[0])):
            candidates = possible_tiles(grid, x, y)
            if candidates and len(candidates) == 1:
                grid[y][x] = candidates[0]

    return grid


def print_grid(grid: Data):
    for line in grid:
        print("".join(line))


def possible_tiles(grid: Data, x: int, y: int):
    """
    What are the possible tiles in any given location?

    Tiles MUST follow what they need to lead to.
    Tiles MUST NOT point to another tile they cannot connect to.
    """
    max_y = len(grid)
    max_x = len(grid[0])
    char = grid[y][x]

    if char != ".":
        # skip, already has something here
        return None

    must = 0
    ruled_out = 0
    for dir, neighbour in neighbours4(x, y, max_x, max_y):
        if neighbour is None:
            ruled_out |= dir
            continue

        nx, ny = neighbour
        neighbour_char = grid[ny][nx]

        if neighbour_char == "#":
            ruled_out |= dir
        elif neighbour_char != ".":
            connects_to_me = TILE_MASK[neighbour_char] & opposite(dir)
            if connects_to_me:
                must |= dir
            else:
                # there's something there that doesn't point back to
                # us, skip!
                ruled_out |= dir

    candidates = [
        char
        for mask, char in TILES.items()
        if (mask & must) == must and (mask & ruled_out) == 0
    ]
    return candidates


def opposite(d: int):
    """
    Directions are represented as ints:

        N: 0001
        E: 0010
        S: 0100
        W: 1000

    so to go in a different direction we just loop around.
    """
    return ((d << 2) | (d >> 2)) & 0b1111


def neighbours4(x: int, y: int, max_x: int, max_y: int):
    """
    Generates neighbouring coordinates in NESW order, yielding None when out
    of bounds.
    """
    directions = N, E, S, W
    deltas = ((0, -1), (1, 0), (0, 1), (-1, 0))

    for dir, (dx, dy) in zip(directions, deltas):
        nx, ny = x + dx, y + dy
        if 0 <= nx < max_x and 0 <= ny < max_y:
            yield dir, (nx, ny)
        else:
            yield dir, None


def move(x: int, y: int, dir: int):
    deltas = {
        N: (0, -1),
        E: (1, 0),
        S: (0, 1),
        W: (-1, 0),
    }
    dx, dy = deltas[dir]
    return x + dx, y + dy


def printing_cost(grid: Data) -> int:
    costs = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }
    res = 0
    for y, line in enumerate(grid, 1):
        for x, char in enumerate(line):
            cost = costs.get(char)

            if cost is None:
                continue

            factor = y + 1000 * x

            res += cost * factor

    return res


TEST_INPUT = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""".strip("\n").split("\n")


def test_printing_time():
    input = """
F-7
|#|
L-J
""".strip("\n").split("\n")
    data = parse_input(input)
    assert printing_cost(data) == 50104


def test_opposite():
    assert opposite(N) == S
    assert opposite(S) == N
    assert opposite(E) == W
    assert opposite(W) == E


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == 1853455


def test_part_2():
    data = parse_input(TEST_INPUT)
    assert part_2(data) == 2663193


def test_is_a_loop():
    data = parse_input(
        """
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
""".strip("\n").split("\n")
    )
    assert is_a_loop(data)


def test_two_loops():
    data = parse_input(
        """
F7F7
LJLJ
""".strip("\n").split("\n")
    )
    assert not is_a_loop(data)


SOLUTION = aoc.Solution(
    day=9,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=8039704492,
    part_2_answer=8713616219,
    source_file=__file__,
)
