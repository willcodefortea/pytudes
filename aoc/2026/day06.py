from collections import defaultdict, deque
from typing import Sequence

import aoc

Data = dict[str, list[str]]


def parse_input(lines: Sequence[str]) -> Data:
    graph = defaultdict(list)
    for line in lines:
        node, edges = line.split("-")
        for edge in edges.split(","):
            graph[node].append(edge)
            graph[edge].append(node)

    return graph


def part_1(data: Data):
    corners, distances = corner_distances(data)
    # the width is then the smallest distance between the corners
    width = min(distances[c1][c2] for c1, c2 in zip(corners, corners[1:]))
    # and the middle is the point that has this distance to each corner
    candidates = None
    for corner in corners:
        corner_candiates = set(
            edge for edge, dist in distances[corner].items() if dist == width
        )

        if candidates is None:
            candidates = corner_candiates
        else:
            candidates &= corner_candiates
    # should only be one remaining
    if candidates is None or len(candidates) > 1:
        raise ValueError("More than one middle found?")
    return list(candidates)[0]


def corner_distances(graph: dict[str, list[str]]):
    """
    Use a BFS and find the corners, plus the distance from each corner to every
    other node.
    """
    corners = [node for node, edges in graph.items() if len(edges) == 2]
    distances: dict[str, dict[str, int]] = {}
    for corner in corners:
        seen = set([corner, *graph[corner]])
        distances[corner] = dict((node, 1) for node in graph[corner])
        distances[corner][corner] = 0
        to_explore = deque(node for node in graph[corner])

        while to_explore:
            node = to_explore.popleft()

            for adjacent in graph[node]:
                if adjacent in seen:
                    continue
                distances[corner][adjacent] = distances[corner][node] + 1
                to_explore.append(adjacent)
                seen.add(adjacent)
    return corners, distances


KNOWN_COORDS = {
    "1": (47, 30),
    "2": (29, 59),
    "3": (56, 35),
}


def part_2(
    data: Data,
    known_coords: dict[str, tuple[int, int]] = KNOWN_COORDS,
    target: str = "2026",
):
    """
    We don't know the orientation, and for now it doesn't matter. Pick a corner
    at random, and fix that in the bottom left, and the nearest ones as left
    and right.

    c2 . c3
    .  .  .
    c1 . c4

    From there build a set of local coordinates. Comparing these to the location
    of known coordinates means we know if we're in the right orientation, so
    cycle through possible moves and check if they're all the same distance
    away. If they are, that's the correct operation.
    """
    corners, distances = corner_distances(data)
    width = min(distances[c1][c2] for c1, c2 in zip(corners, corners[1:]))

    # imaging a corner being on 0,0, and either one that is on the same axis
    # so c2, or c4. (I'm labelling it as c4 as it's easier on my brain, but it
    # doesn't matter.)
    c1 = corners[0]
    c4 = next(c for c in corners[1:] if distances[c1][c] == width)

    # so we have c1 and c4 on the x axis, at either end. if we loop through each
    # node and see how far from c1 and c4 we are, there are two choices:
    # 1. d[c1] + d[c4] == width, there is no y component
    #
    # y0 y1 y2 y3 y4
    # c1 x1 x2 x3 c4
    #    ^ 1 from c1, 3 from c4, width 4, so x = d1
    #
    # 2. d[c1] + d[c4] == width + 2y, there is a y component
    #
    #           v 4 from c1, 2 from c4, 6 - 4 = 2, so y = 1, and x = 3
    # y0 y1 y2 y3 y4
    # c1 x1 x2 x3 c4
    #
    node_to_local_coords = {}
    for node in data:
        d1 = distances[c1][node]
        d2 = distances[c4][node]

        y = ((d1 + d2) - width) // 2
        x = d1 - y
        node_to_local_coords[node] = (x, y)

    # what's that a cheeky dihedral group D4?
    # i learned a bunch of things here:
    #  1. reflection + rotation == reflection
    #  2. reflection + reflection == rotation
    #  3. rotation + rotation == rotation
    #
    operations = [
        # identity
        lambda p: (p[0], p[1]),
        # reflect across x
        lambda p: (p[0], -p[1]),
        # reflect across y
        lambda p: (-p[0], p[1]),
        # rotate -90
        lambda p: (-p[1], p[0]),
        # rotate 90
        lambda p: (p[1], -p[0]),
        # rotate 180
        lambda p: (-p[0], -p[1]),
        # reflect  diagonal - reflect x + rotate -90
        lambda p: (p[1], p[0]),
        # reflect across anti-diagonal - reflect x + rotate 90
        lambda p: (-p[1], -p[0]),
    ]
    for operation in operations:
        deltas = set()
        for node, coord in known_coords.items():
            kx, ky = coord
            x, y = operation(node_to_local_coords[node])
            dx = kx - x
            dy = ky - y
            deltas.add((dx, dy))

        if len(deltas) == 1:
            # YAY all do the same thing, this is the correct operation
            break
    else:
        raise ValueError("No correct mapping found")

    local_x, local_y = node_to_local_coords[target]
    x, y = operation((local_x, local_y))
    x += dx
    y += dy
    return ",".join([str(x), str(y)])


TEST_INPUT = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
""".strip("\n").split("\n")


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == "6"


def test_part_2():
    test_coords = {
        "1": (11, 20),
        "2": (10, 22),
        "3": (12, 20),
    }

    data = parse_input(TEST_INPUT)
    assert part_2(data, test_coords, "7") == "12,22"


SOLUTION = aoc.Solution(
    day=6,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer="1352",
    part_2_answer="34,55",
    source_file=__file__,
)
