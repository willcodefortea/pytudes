import math
from typing import Sequence, NamedTuple

import aoc


class Data(NamedTuple):
    seed: str
    start: int
    len: int


def parse_input(lines: Sequence[str]) -> Data:
    seed = lines[0].split(" ")[-1]
    pass_start = int(lines[1].split(" ")[-1])
    pass_len = int(lines[2].split(" ")[-1])
    return Data(seed, pass_start, pass_len)


def part_1(data: Data):
    # do the dumb thing, and just expand the password
    password = expand(data.seed, data.start + data.len)
    return password[data.start - 1 : data.start + data.len - 1]


def expand(seed: str, N: int):
    password = seed
    n = 0
    while True:
        if len(password) > N:
            break

        chunk = password[n : n + n + 1]
        password += chunk[::-1]
        n += 1

    return password


def part_2(data: Data):
    """
    ok we're adding 100000000000000 to the password start, is just too big to
    brute force.

    To get the character at position n, what do we need to know?

    Lets say we have a seed, and a few iterations

    0: abc              len = 3
    1: abca             len = 4
    2: abcacb           len = 6
    3: abcacbcac        len = 9
    4: abcacbcaccbca    len = 13

    and we want to find the 10th char. Each additional chunk increases in size
    by n, where n is the chunk number. So after n steps, there'll be n(n+1)/2
    chars after the seed.

    So we can determine that f(10) will need 4 iterations, as

        len(seed) + 4(4+1)/2 >= 10

    4: abcacbcaccbca
                ^ looking for the 10th char

    What's that built from? The 4th iteration is built from the 4 characters
    after the 4th character (inclusive), but in reverse.

    So now we need to know which character that actually is. It's in the fourth
    chunk and it's the fourth character in it. As it's inclusive, that means
    it's three away from the fourth character.

        f(10) == f(4 + 3)
              == f(7)

    4: abcacbcaccbca    len = 13
             ^ which is the same as the 7th char

    The 7th char requires 3 iterations, and it is the first char in that block
    so

        f(10) == f(7)
              == f(3 + 0)
              == f(3)

    3 is within our seed, so f(3) == c! huzzah!
    """
    password_start = 100000000000000 + data.start

    pwd = ""
    for offset in range(data.len):
        idx = password_start + offset
        pwd += find_nth_char(data.seed, idx)

    return pwd


def find_nth_char(seed: str, n: int):
    if n <= len(seed):
        return seed[n - 1]

    N = find_smallest_sum(n - len(seed))

    trailer_start = int(((N - 1) * N) / 2)
    offset = n - (trailer_start + len(seed))
    # deal with the reversal
    next_n = N + N - offset
    return find_nth_char(seed, next_n)


def find_smallest_sum(m: int):
    """
    Series sum is given as:

        N(N+1)/2 = m

    We're looking for N such that

        N^2 + N - 2m >= 0

    So (only caring about the positive solution):

        N = (-1 + sqrt(1 - 4 * (-2m)) / 2
    """
    N = (-1 + math.isqrt(1 + 8 * m)) // 2

    # there's rounding down above, so check if this is too small
    if (N * (N + 1)) // 2 < m:
        return N + 1
    return N


TEST_INPUT = """
Seed: abcde
Password start: 60
Password length: 8
""".strip("\n").split("\n")


def test_part_1():
    data = parse_input(TEST_INPUT)
    assert part_1(data) == "dceacbed"


def test_part_2():
    data = parse_input(TEST_INPUT)
    assert part_2(data) == "edebcaac"


def test_nth_char_matches_brute_force():
    seed = "abcde"
    expanded = expand(seed, 5_000)
    for n in range(1, 5_000):
        assert find_nth_char(seed, n) == expanded[n - 1]


def test_nth_char():
    assert find_nth_char("abc", 10) == "c"
    assert find_nth_char("abc", 11) == "b"
    assert find_nth_char("abc", 12) == "c"


SOLUTION = aoc.Solution(
    day=8,
    part_1=part_1,
    part_2=part_2,
    parse_data=parse_input,
    part_1_answer="vtrkcgftvskcvtrk",
    part_2_answer="trcksvgfttvcksvg",
    source_file=__file__,
)
