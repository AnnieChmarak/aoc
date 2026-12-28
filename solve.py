import os
import importlib
import time

from aocd import submit
from aocd.models import Puzzle

def load_solution(year: int, day: int):
    solution_module = importlib.import_module(f"{year}.{day}")
    return solution_module

def check_result(part: str, calculated, calc_start, expected: str) -> bool:
    calc_end = time.time()
    print(f'- {part} calculation took {round((calc_end - calc_start) * 1000)}ms')
    print(f'- {part}: expected result  : {expected}')
    print(f'- {part}: calculated result: {calculated}')
    correct = str(calculated) == expected
    print(f'- {part}: ' + ('🆗' if correct else '❌'))
    return correct

def main():
    day = 1
    year = 2026
    print(f'===== Day {day}, Year {year} =====')
    
    puzzle = Puzzle(year=year, day=day)
    assert puzzle is not None

    try:
        solution = load_solution(year, day)
    except ImportError:
        print(f"Solution for day {day} not found.")

    assert puzzle.examples
    for ex in puzzle.examples:
        print('Example:')
        input_data = """"""
        input_data = None

        # answer_a = '28'
        answer_a = None
        calc_start = time.time()
        ex_calculated_a = solution.solve_A(input_data or ex.input_data, True)
        if not check_result('A', ex_calculated_a, calc_start, answer_a or ex.answer_a):
            return

        answer_b = '11424'
        # answer_b = None
        calc_start = time.time()
        if ex.answer_b or answer_b:
            ex_calculated_b = solution.solve_B(input_data or ex.input_data, True)
            if not check_result('B', ex_calculated_b, calc_start, answer_b or ex.answer_b):
                return
    print('Real data:')
    calc_start = time.time()
    real_calculated_a = solution.solve_A(puzzle.input_data)
    try:
        check_result('A', real_calculated_a, calc_start, puzzle.answer_a)
    except AttributeError:
        print(f"- A: submitting the result '{real_calculated_a}'")
        submit(real_calculated_a, part='a', day=day, year=year)
        return

    calc_start = time.time()
    real_calculated_b = solution.solve_B(puzzle.input_data)
    try:
        check_result('B', real_calculated_b, calc_start, puzzle.answer_b)
    except AttributeError:
        print(f"- B: submitting the result '{real_calculated_b}'")
        submit(real_calculated_b, part='b', day=day, year=year)
        return
    

if __name__ == "__main__":
    main()