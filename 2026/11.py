from dataclasses import dataclass
from selectors import SelectSelector


class NoSolution(Exception):
    pass


@dataclass
class Command:
    sign: int
    add: int
    condition_gt: int | None
    condition_lt: int | None


@dataclass
class Interval:
    start: int
    end: int


def parse(input: str, verbose: bool) -> list[Command]:
    commands = []
    for line in input.splitlines():
        command = Command(0, 0, None, None)
        parts = line.split(' if ')
        equation = parts[0]
        condition = ''
        if len(parts) == 2:
            condition = parts[1]

        match equation.split():
            case ['acc', '=', 'acc', '+', num]:
                command.sign = 1
                command.add = int(num)
            case ['acc', '=', num, '-', 'acc']:
                command.sign = -1
                command.add = int(num)
        match condition.split():
            case ['acc', '>', num]:
                command.condition_gt = int(num)
            case ['acc', '<', num]:
                command.condition_lt = int(num)
        commands.append(command)

    if verbose:
        print('PARSED:')
        print(commands)
    return commands


def apply_command(acc: int, command: Command) -> int:
    if command.condition_gt is not None and acc <= command.condition_gt:
        return acc
    if command.condition_lt is not None and acc >= command.condition_lt:
        return acc
    return acc * command.sign + command.add


def split(interval: Interval, s: int) -> tuple[Interval | None, Interval | None]:
    if s >= interval.end:
        return interval, None
    if s < interval.start:
        return None, interval
    return Interval(interval.start, s), Interval(s+1, interval.end)


def join(interval1: Interval, interval2: Interval) -> Interval | None:
    if interval1 == interval2:
        return interval1

    if interval2.start - interval1.end > 1:
        return None

    start = min(interval1.start, interval2.start)
    end = max(interval1.end, interval2.end)
    return Interval(start, end)


def apply_command_reversed(interval: Interval, command: Command) -> list[Interval]:
    prev_intervals = []

    shifted_values = Interval(interval.start, interval.end)
    if command.sign == -1:
        shifted_values = Interval(interval.end, interval.start)
    shifted_values.start = (shifted_values.start - command.add) * command.sign
    shifted_values.end = (shifted_values.end - command.add) * command.sign

    if command.condition_gt is not None:
        same_values = split(interval, command.condition_gt)[0]
        shifted_values = split(shifted_values, command.condition_gt)[1]
        if same_values is not None:
            prev_intervals.append(same_values)
    elif command.condition_lt is not None:
        shifted_values = split(shifted_values, command.condition_lt - 1)[0]
        same_values = split(interval, command.condition_lt - 1)[1]
        if same_values is not None:
            prev_intervals.append(same_values)

    if shifted_values is not None:
        prev_intervals.append(shifted_values)
    return prev_intervals


def solve_A(input: str, verbose: bool = False) -> int:
    commands = parse(input, verbose)

    acc = 2026
    for c in commands:
        acc = apply_command(acc, c)
    return acc


def solve_B(input: str, verbose: bool = False) -> int:
    commands = parse(input, verbose)

    intervals = [Interval(2026,2026)]
    for c in reversed(commands):
        prev_intervals: list[Interval] = []
        for interval in intervals:
            prev_intervals += apply_command_reversed(interval, c)

        intervals = prev_intervals
        intervals = sorted(intervals, key=lambda interval: interval.start)
        keep_joining = True
        while keep_joining:
            keep_joining = False
            i = 0
            while i+1 < len(intervals):
                joined = join(intervals[i], intervals[i+1])
                if joined is not None:
                    intervals[i] = joined
                    intervals.pop(i+1)
                    keep_joining = True
                    continue
                i += 1

    return sum([interval.end - interval.start + 1 for interval in intervals])