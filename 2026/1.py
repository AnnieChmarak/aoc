class NoSolution(Exception):
    pass


def parse(input: str, verbose: bool) -> list[int]:
    lines = input.split('\n')
    if verbose:
        print('PARSED:')
        print(lines)
    return [int(line) for line in lines]


def sort_containers(lines: list[int], verbose: bool, ascending: bool = True) -> list[int]:
    containers: dict[int, int] = {}
    for n in lines:
        containers[n] = (containers[n] + 1) if n in containers else 1
    if verbose:
        print(containers)
    containers_sorted = sorted(containers, key=lambda i: containers[i], reverse=(not ascending))
    return containers_sorted


def solve_A(input: str, verbose: bool = False) -> int:
    lines = parse(input, verbose)
    containers_desc = sort_containers(lines, verbose, ascending=False)
    if verbose:
        print(containers_desc)
    return containers_desc[0] * containers_desc[1] * containers_desc[2]


def solve_B(input: str, verbose: bool = False) -> int:
    lines = parse(input, verbose)
    containers_asc = sort_containers(lines, verbose, ascending=True)
    if verbose:
        print(containers_asc)
    return containers_asc[0] * containers_asc[1] * containers_asc[2]