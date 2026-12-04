import itertools
import math
import heapq
from typing import Sequence

import aoc

Point = tuple[int, int, int]
Data = Sequence[Point]


def parse_input(lines: Sequence[str]) -> Data:
    points = []
    for line in lines:
        x, y, z = line.split(",")
        points.append((int(x), int(y), int(z)))
    return points


def part_1(data: Data, num_iterations: int = 1_000):
    nodes = [Node(d) for d in data]
    heap = build_heap(nodes)

    # we never readd to a heap so it's a bit overkill but i like it
    closest = heapq.nsmallest(num_iterations, heap)
    for _, a, b in closest:
        a.union(b)

    # roots won't be unique amongst the nodes as we've just union'd 'em,
    # so make them unique here
    roots = {n.root for n in nodes}

    biggest_first = sorted(
        roots,
        key=lambda n: n.size,
        reverse=True,
    )

    return math.prod(n.size for n in biggest_first[:3])


def part_2(data: Data):
    nodes = [Node(d) for d in data]
    heap = build_heap(nodes)
    # each graph starts by itself, so we have that many roots
    num_roots = len(nodes)

    while num_roots > 1:
        _, a, b = heapq.heappop(heap)
        # if we created a successful union, then they now share a root
        if a.union(b):
            num_roots -= 1

    return a.value[0] * b.value[0]


def build_heap(nodes: list["Node"]):
    pairs = itertools.combinations(nodes, 2)
    heap: list[tuple[float, Node, Node]] = []

    for a, b in pairs:
        distance = math.dist(a.value, b.value)
        heap.append((distance, a, b))

    heapq.heapify(heap)

    return heap


class Node[T]:
    def __init__(self, value: T):
        self.value = value
        self.parent = None
        self.size = 1

    @property
    def root(self) -> "Node[T]":
        node = self
        while node.parent is not None:
            node = node.parent

        return node

    def union(self, other: "Node[T]"):
        if other.root == self.root:
            return False

        other_size = other.root.size
        other.root.parent = self.root
        self.root.size += other_size

        return True


TEST_DATA = """162,817,812
57,618,57
906,360,560
592,479,940
352,342,300
466,668,158
542,29,236
431,825,988
739,650,466
52,470,668
216,146,977
819,987,18
117,168,530
805,96,715
346,949,466
970,615,88
941,993,340
862,61,35
984,92,344
425,690,689""".split("\n")


def test_part_1():
    data = parse_input(TEST_DATA)
    assert part_1(data, 10) == 40


def test_part_2():
    data = parse_input(TEST_DATA)
    assert part_2(data) == 25272


SOLUTION = aoc.Solution(
    day=8,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=117000,
    part_2_answer=8368033065,
    source_file=__file__,
)
