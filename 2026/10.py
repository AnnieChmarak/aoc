from collections import deque
from dataclasses import dataclass
from heapq import heappush, heappop


class NoSolution(Exception):
    pass


Matrix = list[list[str]]
Point = tuple[int, int]


@dataclass
class Area:
    lab_size: int
    field: Matrix
    robots: int


@dataclass
class PointValue:
    p: Point
    v: str


def parse(input: str, verbose: bool) -> list[Area]:
    lines = input.splitlines()
    areas = [Area(0, Matrix(), 0)]

    for line in lines:
        if line == '':
            areas.append(Area(0, Matrix(), 0))
            continue
        if '@' in line:
            j1 = line.find('@')
            j2 = line.find('@', j1 + 1)
            areas[-1].lab_size = j2 - j1 - 1
            areas[-1].robots = line.count('@')
        areas[-1].field.append([s for s in line.replace('@', '.').replace('S', '.')])

    if verbose:
        print('PARSED:')
        for area in areas:
            print(area.robots)
            print(area.lab_size)
            for line in area.field:
                print(line)
            print()
    return areas


def get_neighbors(field: Matrix, p: Point) -> tuple[PointValue, PointValue, PointValue, PointValue]:
    i, j = p
    return (
        PointValue((i-1, j), field[i-1][j]),
        PointValue((i, j-1), field[i][j-1]),
        PointValue((i+1, j), field[i+1][j]),
        PointValue((i, j+1), field[i][j+1]),
    )


def get_next_points(field: Matrix, p: Point, drc: str) -> list[tuple[Point, str]]:
    neighbors = get_neighbors(field, p)
    drc_to_neighbor = ['v', '>', '^', '<']
    neighbor_to_drc = ['^', '<', 'v', '>']

    next_points = []
    for n in range(len(neighbors)):
        if n == drc_to_neighbor.index(drc):
            continue
        if neighbors[n].v == '#':
            continue
        n_drc = neighbor_to_drc[n]
        next_points.append((neighbors[n].p, n_drc))
    return next_points


def solve_maze_dfs(field: Matrix, start: Point, end: Point) -> str:
    stack = deque([(str('>'), start)])
    visited = set()
    while stack:
        path, p = stack.pop()
        if p == end:
            return path[1:]
        if p in visited:
            continue
        visited.add(p)
        for next_p, drc in get_next_points(field, p, path[-1]):
            stack.append((path + drc, next_p))
    raise NoSolution


def peek_drc_res(field: Matrix, p: Point, drc: str) -> PointValue:
    drcs_instr_list = ['^', '<', 'v', '>']
    neighbors = get_neighbors(field, p)
    return neighbors[drcs_instr_list.index(drc)]


def solve_mazes_astar(field: Matrix, start: list[Point], end: list[Point], robot_paths: list[str]) -> str:
    pr_queue = []

    def heuristic(paths: list[str]) -> int:
        # return sum([len(p) for p in paths])
        return max([len(p) for p in paths])

    def reverse_drc(drc) -> str:
        drcs_instr_list = ['^', '<', 'v', '>']
        return drcs_instr_list[((drcs_instr_list.index(drc)) + 2) % 4]

    def apply_drc(paths: list[str], points: list[Point], drc: str) -> tuple[list[str], list[Point]]:
        next_paths = []
        next_points = []
        for r in range(len(paths)):
            next_p = peek_drc_res(field, points[r], drc)
            if next_p.v == '#':
                new_path = paths[r]
                new_point = points[r]
            else:
                new_point = next_p.p
                if paths[r] and paths[r][0] == drc:
                    new_path = paths[r][1:]
                else:
                    new_path = reverse_drc(drc) + paths[r]
            next_paths.append(new_path)
            next_points.append(new_point)
        return next_paths, next_points


    heappush(pr_queue, (heuristic(robot_paths), 0, '', robot_paths, start))
    visited = set()
    while pr_queue:
        _, cost, common_path, paths, points = heappop(pr_queue)
        if tuple(points) in visited:
            continue

        if points == end:
            return common_path

        visited.add(tuple(points))
        for drc in ['^', '<', 'v', '>']:
            next_paths, next_points = apply_drc(paths, points, drc)
            if tuple(next_points) in visited:
                continue

            heappush(pr_queue, (
                cost + heuristic(next_paths),
                cost + 1,
                common_path + drc,
                next_paths, next_points
            ))

    raise NoSolution


def find_instructions(area: Area) -> list[str]:
    start_end_points = []
    for r in range(area.robots):
        s = 1 + r * (area.lab_size + 1)
        e = (r + 1) * (area.lab_size + 1) - 1
        start_end_points.append((s, e))

    return [solve_maze_dfs(area.field, (1, s), (len(area.field) - 2, e)) for s, e in start_end_points]


def find_broadcast_instruction(area: Area, robot_paths: list[str]) -> str:
    start_points = []
    end_points = []
    for r in range(area.robots):
        s = 1 + r * (area.lab_size + 1)
        e = (r + 1) * (area.lab_size + 1) - 1
        start_points.append((1, s))
        end_points.append((len(area.field) - 2, e))

    return solve_mazes_astar(area.field, start_points, end_points, robot_paths)


def build_path(area: Area, r: int, instructions: str) -> list[Point]:
    instr_to_neighbor = ['^', '<', 'v', '>']
    s = 1 + r * (area.lab_size + 1)
    curr_path = [(1, s)]
    for drc in instructions:
        neighbors = get_neighbors(area.field, curr_path[-1])
        curr_path.append(neighbors[instr_to_neighbor.index(drc)].p)
    return curr_path


def solve_A(input: str, verbose: bool = False) -> int:
    areas = parse(input, verbose)

    total = 1
    for area in areas:
        instructions = find_instructions(area)
        total *= sum([len(instr) for instr in instructions])
    return total


def solve_B(input: str, verbose: bool = False) -> int:
    areas = parse(input, verbose)

    total = 1
    for area in areas:
        instructions = find_instructions(area)
        broadcast_instruction = find_broadcast_instruction(area, instructions)
        print(f'{len(broadcast_instruction)}: {broadcast_instruction}')
        total *= len(broadcast_instruction)

    return total