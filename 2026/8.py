from math import ceil, sqrt, floor


class NoSolution(Exception):
    pass


def parse(input: str, verbose: bool) -> tuple[str, int, int]:
    seed = ''
    start = length = -1
    for line in input.split('\n'):
        match line.split(': '):
            case ['Seed', s]:
                seed = s
            case ['Password start', s]:
                start = int(s)
            case ['Password length', l]:
                length = int(l)
    if verbose:
        print(seed, start, length)
    return seed, start, length


def find_step(pos: int, base: int) -> int:
    # pos = base + (step * (step + 1)) / 2, step = s
    # -> s^2 + s + 2 * (base - pos) = 0
    # D = 8 * (pos - base) + 1
    # step = floor((sqrt(D) - 1) / 2)
    d = 8 * (pos - base) + 1
    return floor((sqrt(d) - 1) / 2)


def find_pos(step: int, base: int) -> int:
    return base + floor((step * (step + 1)) / 2)


def pos_value(pos: int, seed: str) -> str:
    base = len(seed)
    while pos >= base:
        step = find_step(pos, base)
        window = find_pos(step, base)
        new_pos = 2 * step + (window - pos)
        assert new_pos < pos
        pos = new_pos
    return seed[pos]


def solve_A(input: str, verbose: bool = False) -> str:
    seed, start, length = parse(input, verbose)
    password = ''
    for pos in range(start - 1, start + length - 1):
        password += pos_value(pos, seed)
    return password


def solve_B(input: str, verbose: bool = False) -> str:
    seed, start, length = parse(input, verbose)
    shift = 100000000000000
    password = ''
    for pos in range(start + shift - 1, start + shift + length - 1):
        print(pos)
        password += pos_value(pos, seed)
    return password