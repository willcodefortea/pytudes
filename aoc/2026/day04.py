from typing import Sequence
import re

import aoc

Data = Sequence[str]


def parse_input(lines: Sequence[str]) -> Data:
    return lines


def part_1(data: Data):
    min_instructions = [_min_instruction_smart(barcode) for barcode in data]
    return sum(min_instructions)


def part_2(data: Data):
    barcode = "".join(data)
    return _min_instruction_smart(barcode)


def _min_instructions(barcode: str):
    """
    Dumb initial implementation looking at and testing possible patterns.
    Worked for the first part but it scales awfully so no go on the second.
    """

    regex = barcode.replace("?", ".")
    reg = re.compile(regex)

    potential_chars = set([c for c in barcode if c != "?"])
    if len(potential_chars) == 0:
        # can be anything, so pick anything.
        potential_chars = ["r"]

    def pattern_builder():
        roots = [""]

        for char in barcode:
            if char == "?":
                candidates = list(potential_chars)
            else:
                candidates = [char]

            new_roots = []
            for root in roots:
                # how can we eliminate candidates?
                for candidate in candidates:
                    yield root + candidate
                    new_roots.append(root + candidate)
            roots = new_roots

    for pattern in pattern_builder():
        repeats = len(barcode) // len(pattern) + 1
        reconstructed = pattern * repeats

        if reg.match(reconstructed):
            # first solution wins!
            return pattern


def _min_instruction_smart(barcode: str):
    """
    Smarter minimum pattern discovery, without knowing what the pattern is.

    For each possible pattern length we can validate if it is possible by
    checking which characters it would need to generate.

    e.g.

    k = 1
    rb?rby
    00000
     ^ doesn't work as we hit a different character

    k = 2
    rb?rby
    010101
       ^ doesn't works as each 1 is either b or r

    k = 3
    rb?rby
    012012

    works as each 0 is r, 1 is b, and 2 is ? or y.
    """
    for k in range(1, len(barcode) + 1):
        for c in range(k):
            chars = set(barcode[c::k]) - {"?"}
            if len(chars) > 1:
                # can't use!
                break
        else:
            # clean exit, so is the shortest solution
            return k
    raise ValueError("well this shouldn't happen")


TEST_INPUT = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???""".split("\n")


def test_min_instructions_1():
    assert _min_instructions("rgbrgbrgbr") == "rgb"


def test_min_instructions_2():
    assert _min_instructions("?rv") == "vr"


def test_min_instructions_3():
    assert len(_min_instructions("o??v???y")) == 5


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == 16


def test_part_2():
    TEST_INPUT_2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r""".split("\n")
    data = parse_input(TEST_INPUT_2)
    barcode = "".join(data)
    pattern = _min_instruction_smart(barcode)
    assert pattern == 16


SOLUTION = aoc.Solution(
    day=4,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer=8073,
    part_2_answer=1861,
    source_file=__file__,
)
