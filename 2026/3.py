from math import floor


class NoSolution(Exception):
    pass

Matrix = list[list[str]]


def parse(input: str, verbose: bool) -> Matrix:
    lines = input.split('\n')
    matrix = [[c for c in line] for line in lines]
    if verbose:
        print('PARSED:')
        for l in matrix:
            print(l)
    return matrix


def is_tree(forest: Matrix, i: int, j: int) -> bool:
    return forest[i][j] == '#'


def count_squares(forest: Matrix, verbose: bool) -> int:
    height = len(forest)
    tree_squares = 0
    for top in range(height):
        row_trees = []
        for right in range(len(forest[0])):
            if forest[top][right] == '#':
                for left in reversed(row_trees):
                    bottom = top + (right - left)
                    if bottom >= height:
                        break
                    if forest[bottom][left] == '#' and forest[bottom][right] == '#':
                        tree_squares += 1
                        if verbose:
                            print(f'square#{tree_squares}: <{top},{left}> - <{bottom},{right}>')
                row_trees.append(right)
    return tree_squares


def count_diamonds(forest: Matrix, verbose: bool) -> int:
    N = len(forest)
    tree_rows: dict[int, list[int]] = {}
    tree_cols: dict[int, list[int]] = {}
    for i in range(N):
        for j in range(N):
            if forest[i][j] == '#':
                if not i in tree_rows:
                    tree_rows[i] = []
                if not j in tree_cols:
                    tree_cols[j] = []
                tree_rows[i].append(j)
                tree_cols[j].append(i)

    tree_diamonds = 0
    for top_i in tree_rows:
        for top_j in tree_rows[top_i]:
            top = (top_i, top_j)
            for left_i in tree_rows:
                x = left_i - top_i
                if not (0 < x < (N - max(top_i, top_j))):
                    continue
                for left_j in tree_rows[left_i]:
                    y = top_j - left_j
                    if not (0 < y < (N - x - top_i)):
                        if verbose:
                            print(f'rejecting <{left_i},{left_j}>: x={x}, y={y}')
                        continue
                    left = (top_i + x, top_j - y)
                    right = (top_i + y, top_j + x)
                    bottom = (top_i + x + y, top_j + x - y)
                    assert left == (left_i, left_j)

                    if forest[right[0]][right[1]] == forest[bottom[0]][bottom[1]] == '#':
                        tree_diamonds += 1
                        if verbose:
                            print(f'diamond#{tree_diamonds}: <{top}> - <{left}> - <{bottom}> - <{right}>')
    return tree_diamonds


def solve_A(input: str, verbose: bool = False) -> int:
    forest = parse(input, verbose)
    tree_squares = count_squares(forest, verbose)
    return tree_squares


def solve_B(input: str, verbose: bool = False) -> int:
    forest = parse(input, verbose)
    tree_squares = count_squares(forest, verbose)
    tree_diamonds = count_diamonds(forest, verbose)
    return tree_squares + tree_diamonds