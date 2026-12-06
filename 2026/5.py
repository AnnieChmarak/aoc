from dataclasses import dataclass
from enum import StrEnum, auto
from math import floor


class NoSolution(Exception):
    pass


class ButtonAction(StrEnum):
    Append = auto()
    Multiply = auto()
    Divide = auto()
    Replace = auto()
    ToOct = auto()
    Backspace = auto()


@dataclass
class ButtonDesc:
    action: ButtonAction
    args: list[int]


@dataclass
class MicrowaveState:
    number: int
    buttons_pressed: int


def parse_button(button: str) -> ButtonDesc:
    if button == '[bksp]':
        return ButtonDesc(ButtonAction.Backspace, [])
    if button == '[oct]':
        return ButtonDesc(ButtonAction.ToOct, [])
    if '*' in button:
        return ButtonDesc(ButtonAction.Multiply, [int(button[2])])
    if '/' in button:
        return ButtonDesc(ButtonAction.Divide, [int(button[2])])
    if '->' in button:
        return ButtonDesc(ButtonAction.Replace, [int(button[1]), int(button[4])])
    return ButtonDesc(ButtonAction.Append, [int(button[1])])


def parse(input: str, verbose: bool) -> list[ButtonDesc]:
    tokens = input.split(' ')
    buttons = [parse_button(t) for t in tokens]
    if verbose:
        print('PARSED:')
        print(buttons)
    return buttons


def apply_button(number: int, button: ButtonDesc) -> int:
    match button.action:
        case ButtonAction.Append:
            return number * 10 + button.args[0]
        case ButtonAction.Multiply:
            return number * button.args[0]
        case ButtonAction.Divide:
            return floor(number / button.args[0])
        case ButtonAction.Replace:
            old = str(button.args[0])
            new = str(button.args[1])
            return int(str(number).replace(old, new))
        case ButtonAction.ToOct:
            return int(oct(number)[2:])
        case ButtonAction.Backspace:
            if number < 10:
                return 0
            return int(str(number)[:-1])


def solve_A(input: str, verbose: bool = False) -> int:
    buttons = parse(input, verbose)

    def all_buttons(state_number: int, state_presses: int) -> set[tuple[int, int, int]]:
        all_buttons_state = [(state_number, b, state_presses) for b in range(len(buttons))]
        return set(all_buttons_state)

    checked_numbers: dict[int, int] = {0: 0}  # number, presses
    checked_combinations: set[tuple[int, int]] = set()  # number, button_id
    next_states: set[tuple[int, int, int]] = all_buttons(0, 0)

    for _ in range(3):
        states = next_states.copy()
        next_states = set()
        for number, button_id, presses in states:
            if (number, button_id) in checked_combinations:
                continue
            checked_combinations.add((number, button_id))

            new_number = apply_button(number, buttons[button_id])
            if verbose:
                print(f'{number} x {buttons[button_id]} = {new_number}')

            number = new_number
            presses += 1
            prev_number_presses = checked_numbers[number] if number in checked_numbers else presses
            checked_numbers[number] = min(prev_number_presses, presses)

            next_states = next_states.union(all_buttons(number, presses))

    return sum(checked_numbers.keys())


def solve_B(input: str, verbose: bool = False) -> int:
    buttons = parse(input, verbose)

    def all_buttons(state_number: int, state_presses: int) -> set[tuple[int, int, int]]:
        all_buttons_state = [(state_number, b, state_presses) for b in range(len(buttons))]
        return set(all_buttons_state)

    checked_numbers: dict[int, int] = {0: 0}  # number, presses
    checked_combinations: set[tuple[int, int]] = set()  # number, button_id
    next_states: set[tuple[int, int, int]] = all_buttons(0, 0)

    while len(next_states):
        states = next_states.copy()
        next_states = set()
        for number, button_id, presses in states:
            if (number, button_id) in checked_combinations:
                continue
            checked_combinations.add((number, button_id))

            number = apply_button(number, buttons[button_id])
            if len(str(number)) > 4:
                continue

            presses += 1
            prev_number_presses = checked_numbers[number] if number in checked_numbers else presses
            checked_numbers[number] = min(prev_number_presses, presses)

            next_states = next_states.union(all_buttons(number, presses))

    return sum(checked_numbers.keys())