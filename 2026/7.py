from dataclasses import dataclass
from enum import StrEnum, auto
from math import floor


class NoSolution(Exception):
    pass


class LocationType(StrEnum):
    At = auto()
    From = auto()
    Between = auto()


@dataclass
class LocationDesc:
    type: LocationType
    args: list[int]
    depends: list[str]


def parse_instruction(instruction: str) -> tuple[str, LocationDesc]:
    match instruction.split():
        case [p, 'is', 'at', coords]:
            return p, LocationDesc(
                type=LocationType.At,
                args=[int(coord) for coord in coords.split(',')],
                depends=[],
            )
        case [p, 'is', coords, 'from', d]:
            return p, LocationDesc(
                type=LocationType.From,
                args=[int(coord) for coord in coords.split(',')],
                depends=[d],
            )
        case [p, 'is', 'between', d1, 'and', d2]:
            return p, LocationDesc(
                type=LocationType.Between,
                args=[],
                depends=[d1, d2],
            )
    raise NoSolution


def parse(input: str, verbose: bool) -> dict[str, LocationDesc]:
    instructions: dict[str, LocationDesc] = {}
    for line in input.split('\n'):
        p, location = parse_instruction(line)
        instructions[p] = location
    if verbose:
        print('PARSED:')
        print(instructions)
    return instructions


def solve_A(input: str, verbose: bool = False) -> str:
    instructions = parse(input, verbose)

    calc_order = next_layer = ['SHOVEL']
    while next_layer:
        curr_layer = next_layer
        next_layer = []
        for p in curr_layer:
            next_layer += instructions[p].depends
        calc_order += next_layer

    for p in reversed(calc_order):
        location = instructions[p]
        match location.type:
            case LocationType.At:
                continue
            case LocationType.From:
                coords = instructions[location.depends[0]].args
                instructions[p] = LocationDesc(
                    type=LocationType.At,
                    args=[coords[i] + location.args[i] for i in range(2)],
                    depends=[],
                )
            case LocationType.Between:
                coords_a = instructions[location.depends[0]].args
                coords_b = instructions[location.depends[1]].args
                instructions[p] = LocationDesc(
                    type=LocationType.At,
                    args=[floor((coords_a[i] + coords_b[i]) / 2) for i in range(2)],
                    depends=[],
                )

    shovel_coords = instructions['SHOVEL'].args
    return f'{shovel_coords[0]},{shovel_coords[1]}'


Equation = dict[str, int]


def parse_equation(instruction: str) -> tuple[Equation, Equation]:
    x_eq = y_eq = {}
    match instruction.split():
        case [p, 'is', 'at', coords]:
            # p - coords = 0
            coords = [int(coord) for coord in coords.split(',')]
            x_eq = {p: 1, '': -coords[0]}
            y_eq = {p: 1, '': -coords[1]}
        case [p, 'is', coords, 'from', d]:
            # p = coords + d
            # p - coords - d = 0
            coords = [int(coord) for coord in coords.split(',')]
            x_eq = {p: 1, d: -1, '': -coords[0]}
            y_eq = {p: 1, d: -1, '': -coords[1]}
        case [p, 'is', 'between', d1, 'and', d2]:
            # p = (d1 + d2) / 2
            # 2p - d1 - d2 = 0
            x_eq = {p: 2, d1: -1, d2: -1, '': 0}
            y_eq = {p: 2, d1: -1, d2: -1, '': 0}
    return x_eq, y_eq


def parse_eq(input: str, verbose: bool) -> tuple[list[Equation], list[Equation]]:
    x_equations = []
    y_equations = []
    for line in input.split('\n'):
        x_eq, y_eq = parse_equation(line)
        assert '' in x_eq
        assert '' in y_eq
        x_equations.append(x_eq)
        y_equations.append(y_eq)

    if verbose:
        print('PARSED:')
        print(x_equations)
        print(y_equations)
    return x_equations, y_equations


def get_vars(eq: Equation) -> list[str]:
    vars = set(eq.keys())
    vars.remove('')
    return list(vars)


def solve_eq(equations: list[Equation]) -> dict[str, int]:
    solved: dict[str, int] = {}
    solved_idx: set[int] = set()

    have_exact = True
    while have_exact:
        have_exact = False
        for i in range(len(equations)):
            if i in solved_idx:
                continue
            eq = equations[i]

            if len(eq) == 2:
                var = get_vars(eq)[0]
                assert var != ''
                solved[var] = floor(eq[''] * -1 / eq[var])
                solved_idx.add(i)
                continue

            eliminated = []
            for v in eq:
                if v in solved:
                    # X*p + Y*v + Z = X*p + (Y*solved[v] + Z)
                    eq[''] += eq[v] * solved[v]
                    eliminated.append(v)
            for v in eliminated:
                assert v != ''
                eq.pop(v)

            if len(eq) == 2:
                have_exact = True

    return solved


def solve_B(input: str, verbose: bool = True) -> str:
    x_equations, y_equations = parse_eq(input, verbose)

    solve_eq(x_equations)
    solve_eq(y_equations)

    for i in range(len(x_equations)):
        pivot = get_vars(x_equations[i])[0]
        x_eq = x_equations[i]
        y_eq = y_equations[i]
        for j in range(len(x_equations)):
            if i == j or pivot not in x_equations[j]:
                continue
            x_eq_2 = x_equations[j]
            y_eq_2 = y_equations[j]
            for var in x_eq:
                if var == pivot:
                    continue
                if var not in x_eq_2:
                    x_eq_2[var] = 0
                    y_eq_2[var] = 0
                x_eq_2[var] -= x_eq_2[pivot] / x_eq[pivot] * x_eq[var]
                y_eq_2[var] -= y_eq_2[pivot] / y_eq[pivot] * y_eq[var]
                if var != '' and x_eq_2[var] == 0:
                    x_eq_2.pop(var)
                if var != '' and y_eq_2[var] == 0:
                    y_eq_2.pop(var)
            x_eq_2.pop(pivot)
            y_eq_2.pop(pivot)

    solved_x = solve_eq(x_equations)
    solved_y = solve_eq(y_equations)

    return f"{solved_x['X']},{solved_y['X']}"