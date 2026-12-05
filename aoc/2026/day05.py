from typing import Sequence
import itertools
import re

import aoc

Data = Sequence[str]


def parse_input(lines: Sequence[str]) -> Data:
    operations = re.findall(r"\[(.*?)\]", lines[0])
    return list(operations)


def part_1(data: Data):
    screen_codes = set()
    for n in range(1, 4):
        # hmmm python stdlib <3
        combos = itertools.product(data, repeat=n)
        for combo in combos:
            screen = perform_combo(combo)
            screen_codes.add(screen)
    return sum(screen_codes)


def part_2(data: Data):
    # now we explore all the unique numbers we could get. we don't care _how_
    # we got there, so we can do a DFS of reachable screen values

    # what numbers have we already landed on?
    seen = {0}
    # which ones do we need to check?
    to_explore = [0]

    while to_explore:
        code = to_explore.pop()
        for btn in data:
            new_code = perform_op(code, btn)

            if new_code in seen:
                # been there, don't care
                continue

            # new number! track it and add it to our list to explore
            seen.add(new_code)
            to_explore.append(new_code)
    return sum(seen)


def perform_op(screen: int, btn: str) -> int:
    new_screen = screen
    if btn[0] == "*":
        new_screen *= int(btn[1:])
    elif btn[0] == "/":
        new_screen //= int(btn[1:])
    elif "->" in btn:
        a, b = btn.split("->")
        new_screen = int(str(new_screen).replace(a, b))
    elif btn == "oct":
        # oct 123 -> 0o173, so strip the first two chars
        new_screen = int(oct(new_screen)[2:])
    elif btn == "bksp":
        new_screen = new_screen // 10
    else:
        new_screen = new_screen * 10 + int(btn)

    if new_screen >= 10000:
        return screen
    return new_screen


def perform_combo(combo: Sequence[str]):
    screen = 0
    for btn in combo:
        screen = perform_op(screen, btn)
    return screen


TEST_INPUT = """[9] [*9] [/2] [1->9] [oct] [bksp]""".split("\n")


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == 4268


def test_part_2():
    data = parse_input(TEST_INPUT)
    assert part_2(data) == 35332647


SOLUTION = aoc.Solution(
    day=5,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=19034,
    part_2_answer=41401153,
    source_file=__file__,
)
