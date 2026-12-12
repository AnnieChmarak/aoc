from math import sqrt, floor, ceil

from setuptools import extern


class NoSolution(Exception):
    pass


def parse(input: str, verbose: bool) -> list[tuple[int, list[int]]]:
    connections = []
    for line in input.split('\n'):
        from_id, to_id = line.split('-')
        connections.append((int(from_id), [int(t) for t in to_id.split(',')]))

    if verbose:
        print('PARSED:')
        print(connections)
    return connections


neighbor_map: dict[int, list[int]] = {}
neighbor_factor: list[list[int]] = [[] for _ in range(5)]

def reset() -> None:
    global neighbor_map
    global neighbor_factor
    neighbor_map.clear()
    neighbor_factor = [[] for _ in range(5)]

def update_neighbor_map(l: int, nn: list[int]) -> None:
    if l not in neighbor_map:
        neighbor_map[l] = []
    neighbor_map[l] = list(set(neighbor_map[l]).union(nn))

def calculate_neighbor_factor() -> None:
    for l in neighbor_map:
        neighbor_factor[len(neighbor_map[l])].append(l)
    assert len(neighbor_factor[0]) == 0
    assert len(neighbor_factor[1]) == 0
    assert len(neighbor_factor[2]) == 4


def build_side(side: list[int], length: int) -> list[int]:
    while len(side) < length:
        for n in neighbor_map[side[-1]]:
            if n not in neighbor_factor[4]:
                if len(side) > 1 and n == side[-2]:
                    continue
                side.append(n)
                break
    return side

def common_neighbors(x: int, y: int) -> set[int]:
    assert x != -1
    assert y != -1
    x_nn = set(neighbor_map[x])
    y_nn = set(neighbor_map[y])
    return x_nn.intersection(y_nn)


def solve_A(input: str, verbose: bool = False) -> int:
    reset()
    connections = parse(input, verbose)

    for light, neighbors in connections:
        update_neighbor_map(light, neighbors)
        for n in neighbors:
            update_neighbor_map(n, [light])
    calculate_neighbor_factor()

    center = ceil(sqrt(len(neighbor_map)) / 2)
    corner_A = neighbor_factor[2][0]
    side_AB = build_side([corner_A, neighbor_map[corner_A][0]], center)
    side_AD = build_side([corner_A, neighbor_map[corner_A][1]], center)

    untangled: list[list[int]] = [[-1 for _ in range(center)] for _ in range(center)]
    untangled[0][0] = corner_A
    for s in range(1, center):
        untangled[0][s] = side_AB[s]
        untangled[s][0] = side_AD[s]

    for j in range(1, center):
        for i in range(1, center):
            nn = common_neighbors(untangled[i-1][j], untangled[i][j-1])
            nn.remove(untangled[i-1][j-1])
            assert len(nn) == 1
            untangled[i][j] = nn.pop()

    assert len(set([untangled[i][j] for i in range(center) for j in range(center)])) == center*center
    return untangled[-1][-1]


def solve_B(input: str, verbose: bool = False) -> str:
    reset()
    connections = parse(input, verbose)

    for light, neighbors in connections:
        update_neighbor_map(light, neighbors)
        for n in neighbors:
            update_neighbor_map(n, [light])
    calculate_neighbor_factor()

    if verbose:
        print(neighbor_factor)

    N = floor(sqrt(len(neighbor_map)))
    corner_A = neighbor_factor[2][0]
    side_AB = build_side([corner_A, neighbor_map[corner_A][0]], N)
    side_AD = build_side([corner_A, neighbor_map[corner_A][1]], N)

    untangled: list[list[int]] = [[-1 for _ in range(N)] for _ in range(N)]
    untangled[0][0] = corner_A
    for s in range(1, N):
        untangled[0][s] = side_AB[s]
        untangled[s][0] = side_AD[s]

    p1 = p2 = p3 = p2026 = None
    done = False
    for j in range(1, N):
        if done:
            break
        for i in range(1, N):
            if done:
                break
            nn = common_neighbors(untangled[i-1][j], untangled[i][j-1])
            nn.remove(untangled[i-1][j-1])
            assert len(nn) == 1
            l = nn.pop()
            untangled[i][j] = l
            if l == 1: p1 = (i, j)
            elif l == 2: p2 = (i, j)
            elif l == 3: p3 = (i, j)
            elif l == 2026: p2026 = (i, j)
            done = [p1, p2, p3].count(None) < 2 and p2026 is not None

    print([p1, p2, p3, p2026])

    coord1 = (47, 30)
    coord2 = (29, 59)
    coord3 = (56, 35)

    (x, y) = p2026
    if p1 and p2:
        if p1[0] < p2[0]: x = -x
        if p1[1] > p2[1]: y = -y
        x += abs(coord1[0] - p1[0])
        y += abs(coord2[0] - p2[0])
    elif p2 and p3:
        if p2[0] > p3[0]: x = -x
        if p2[1] < p3[1]: y = -y
        x += abs(coord2[0] - p2[0])
        y += abs(coord3[0] - p3[0])
    elif p1 and p3:
        if p1[0] > p3[0]: x = -x
        if p1[1] > p3[1]: y = -y
        x += abs(coord1[0] - p1[0])
        y += abs(coord3[0] - p3[0])

    return f'{x},{y}'