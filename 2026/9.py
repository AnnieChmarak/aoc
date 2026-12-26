from copy import deepcopy

from sys import setrecursionlimit
setrecursionlimit(5000)

class NoSolution(Exception):
    pass

Point = tuple[int, int]
Matrix = list[list[str]]


def parse(input: str, verbose: bool) -> Matrix:
    input = input.replace('F', '╭')
    input = input.replace('7', '╮')
    input = input.replace('L', '╰')
    input = input.replace('J', '╯')
    board = [list(line) for line in input.split('\n')]
    return board


def get_neighbors(board: Matrix, p: Point) -> tuple[str, str, str, str]:
    i, j = p
    return board[i-1][j], board[i][j-1], board[i+1][j], board[i][j+1]


def build_candidates(board: Matrix, neighbors_to_check: set[Point]) -> dict[Point, set[str]]:
    N = len(board) - 1
    candidates: dict[Point, set[str]] = {}

    for i, j in neighbors_to_check:
        for p in {(i-1, j), (i, j-1), (i+1, j), (i, j+1)}:
            if not p[0] in range(1, N) or not p[1] in range(1, N):
                continue
            if board[p[0]][p[1]] != '.':
                continue
            candidates[p] = {'-', '|', '╭', '╮', '╰', '╯'}

    for p in candidates:
        top, left, bottom, right = get_neighbors(board, p)

        if top in {'#', '╰', '╯', '-'}:
            candidates[p].difference_update({'|', '╰', '╯'})
        elif top in {'╭', '╮', '|'}:
            candidates[p].difference_update({'-', '╭', '╮'})

        if left in {'#', '╮', '╯', '|'}:
            candidates[p].difference_update({'-', '╮', '╯'})
        elif left in {'╰', '╭', '-'}:
            candidates[p].difference_update({'|', '╰', '╭'})

        if bottom in {'#', '╭', '╮', '-'}:
            candidates[p].difference_update({'|', '╭', '╮'})
        elif bottom in {'╰', '╯', '|'}:
            candidates[p].difference_update({'-', '╰', '╯'})

        if right in {'#', '╭', '╰', '|'}:
            candidates[p].difference_update({'-', '╭', '╰'})
        elif right in {'╮', '╯', '-'}:
            candidates[p].difference_update({'|', '╮', '╯'})

    return candidates


def add_border(board: Matrix) -> None:
    N = len(board)
    for i in range(N):
        board[i] = ['#'] + board[i] + ['#']
    board.insert(0, ['#'] * (N+2))
    board.append(['#'] * (N+2))


def get_known_traces(board: Matrix) -> set[Point]:
    damaged_traces = set()
    for i in range(len(board) - 1):
        for j in range(len(board) - 1):
            if board[i][j] != '.':
                damaged_traces.add((i, j))
    return damaged_traces


def repair_traces(board: Matrix, new_traces: set[Point] | None = None) -> None:
    new_traces = new_traces or get_known_traces(board)
    while len(new_traces):
        candidates = build_candidates(board, new_traces)
        new_traces = set()
        for p, v in candidates.items():
            if len(v) == 1:
                i, j = p
                board[i][j] = next(iter(v))
                new_traces.add(p)


def get_loop_length(board: Matrix, start: Point) -> int:
    path = set()
    curr = start
    while True:
        path.add(curr)
        i, j = curr
        if board[i][j] == '-':
            neighbors = ((i, j-1), (i, j+1))
        elif board[i][j] == '|':
            neighbors = ((i-1, j), (i+1, j))
        elif board[i][j] == '╭':
            neighbors = ((i, j+1), (i+1, j))
        elif board[i][j] == '╮':
            neighbors = ((i, j-1), (i+1, j))
        elif board[i][j] == '╰':
            neighbors = ((i-1, j), (i, j+1))
        elif board[i][j] == '╯':
            neighbors = ((i-1, j), (i, j-1))
        else:
            return 0
        next = neighbors[0]
        if next in path:
            next = neighbors[1]
        if next in path:
            break
        curr = next
    return len(path)


def guess_candidates(board: Matrix, expected_loop_length: int, new_trace: Point | None = None) -> Matrix | None:
    repair_traces(board, {new_trace} if new_trace else None)
    if new_trace:
        new_loop = get_loop_length(board, new_trace)
        if new_loop > 0 and new_loop != expected_loop_length:
            return None

    candidates = build_candidates(board, get_known_traces(board))
    if not candidates:
        if get_loop_length(board, (1, 1)) == expected_loop_length:
            return board
        return None
    if any(len(candidates[p]) == 0 for p in candidates):
        return None

    point = (0,0)
    values = [''] * 7
    for p in candidates:
        if len(candidates[p]) < len(values):
            point = p
            values = candidates[p]
            if len(values) == 2:
                break

    for v in values:
        board[point[0]][point[1]] = v
        complete_board = guess_candidates(deepcopy(board), expected_loop_length, point)
        if complete_board:
            return complete_board
    return None


def count_microseconds(board: Matrix) -> int:
    N = len(board) - 1
    print_time = {
        '|': 2, '-': 3,
        '╭': 5, '╮': 7,
        '╰': 11, '╯': 13,
        '.': 0, '#': 0,
    }

    us = 0
    for i in range(1, N):
        for j in range(1, N):
            pos_factor = (1 + (i-1) + 1000*(j-1))
            us += print_time[board[i][j]] * pos_factor
    return us


def solve_A(input: str, verbose: bool = False) -> int:
    board = parse(input, verbose)
    assert len(board) == len(board[0])
    add_border(board)
    if verbose:
        for line in board:
            print(line)

    repair_traces(board)
    if verbose:
        for line in board:
            print(line)

    us = count_microseconds(board)
    return us


def solve_B(input: str, verbose: bool = False) -> int:
    board = parse(input, verbose)
    add_border(board)

    repair_traces(board)

    expected_loop_length = len(board) * len(board) - sum([line.count('#') for line in board])
    complete_board = guess_candidates(board, expected_loop_length)

    assert complete_board is not None

    us = count_microseconds(complete_board)
    return us