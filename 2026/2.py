class NoSolution(Exception):
    pass


def parse(input: str, verbose: bool) -> list[int]:
    lines = input.split('\n')
    if verbose:
        print('PARSED:')
        print(lines)
    return lines


def walk_field(program: str, verbose: bool = False) -> int:
    field = 'roygbv'
    field_ext = field + field
    pos: int = 0
    distance = 0
    for color in program:
        next_pos = field_ext.find(color, pos+1)
        distance += next_pos - pos
        old_pos = pos
        pos = next_pos % len(field)
        if verbose:
            print(f'{color}: {old_pos}->{pos}, dist={distance}')
    return distance


def solve_A(input: str, verbose: bool = False) -> int:
    return walk_field(input, verbose)


def solve_B(input: str, verbose: bool = False) -> int:
    long_steps = 'rvbgyo'
    longest_program = ''
    for s in long_steps:
        longest_program += s * input.count(s)
    if verbose:
        print(longest_program)
    return walk_field(longest_program, verbose)