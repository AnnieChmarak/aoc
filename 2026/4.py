from dataclasses import dataclass

from math import ceil


class NoSolution(Exception):
    pass


def parse(input: str, verbose: bool) -> list[str]:
    lines = input.split('\n')
    if verbose:
        print('PARSED:')
        print(lines)
    return lines


@dataclass
class BarcodeData:
    count: int
    instruction_length: int


def distinctive_chars(barcode: str) -> int:
    set_chars = set(barcode)
    set_chars.discard('?')
    return len(set_chars)


def validate_pattern(barcode: str, pattern: str) -> str:
    n = len(pattern)
    for start in range(n, len(barcode), n):
        candidate = barcode[start:min(start+n, len(barcode))]
        for i in range(len(candidate)):
            if candidate[i] == '?':
                continue
            if pattern[i] == '?':
                pattern = pattern[:i] + candidate[i] + pattern[i+1:]
                print(f'    {candidate} vs {pattern}')
            elif candidate[i] != pattern[i]:
                return ''
    return pattern


def solve_A(input: str, verbose: bool = False) -> int:
    lines = parse(input, verbose)
    barcodes: dict[str, BarcodeData] = {}
    for code in lines:
        code = code.strip('?')
        if not code in barcodes:
            barcodes[code] = BarcodeData(0, -1)
        barcodes[code].count += 1

    for code, data in barcodes.items():
        min_length = distinctive_chars(code)
        if min_length == len(code) or min_length <= 1:
            data.instruction_length = max(1, min_length)
            continue

        for length in range(min_length, len(code) + 1):
            instruction = code[:length]
            instruction = validate_pattern(code, instruction)
            if instruction:
                data.instruction_length = len(instruction)
                break
        assert data.instruction_length != -1

    if verbose:
        print(barcodes)

    return sum([(data.instruction_length * data.count) for data in barcodes.values()])


def solve_B(input: str, verbose: bool = False) -> int:
    lines = parse(input, verbose)
    barcode = ''
    for code in lines:
        barcode += code

    instruction_length = -1
    min_length = distinctive_chars(barcode)
    for length in range(min_length, len(barcode) + 1):
        instruction = barcode[:length]
        instruction = validate_pattern(barcode, instruction)
        if instruction:
            instruction_length = len(instruction)
            break
    assert instruction_length != -1
    return instruction_length