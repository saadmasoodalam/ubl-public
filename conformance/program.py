"""Run a small editable lesson for the published UBL contract."""
import argparse
import json
import re
import sys
from itertools import zip_longest
from pathlib import Path

from conformance.demo import u7
from conformance.reference import CONTROLS, ContractReference


def parse_program(source):
    """Read one unconditional action followed by an optional threshold action."""
    statements = []
    for number, line in enumerate(source.splitlines(), 1):
        words = line.partition('#')[0].split()
        if not words:
            continue
        if len(statements) == 2:
            raise ValueError(f'line {number}: the lesson allows at most two statements')
        if words[:2] not in (['transient', 'reading'], ['append', 'reading']):
            raise ValueError(f"line {number}: use 'transient reading' or 'append reading'")
        threshold = 0
        if not statements:
            if len(words) != 2:
                raise ValueError(f'line {number}: the first action must be unconditional')
        else:
            if len(words) != 6 or words[2:5] != ['when', 'reading', '>=']:
                raise ValueError(f"line {number}: write the condition as 'when reading >= 70'")
            if not re.fullmatch(r'0|[1-9][0-9]{0,2}', words[5]) or int(words[5]) > 127:
                raise ValueError(f'line {number}: use a decimal threshold from 0 to 127 without leading zeros')
            threshold = int(words[5])
        statements.append((words[0], threshold))
    if not statements:
        raise ValueError("line 1: supply an action such as 'transient reading'")
    return statements


def run_program(source, readings):
    statements = parse_program(source)
    model = ContractReference(bytes(32))
    steps = []
    stream = bytearray()
    for reading in readings:
        if type(reading) is not int or not 0 <= reading <= 127:
            raise ValueError('readings must be integers from 0 to 127')
        for action, threshold in statements:
            if reading < threshold:
                continue
            literal = (reading << 1) | int(action == 'append')
            for atom in ((0x06, literal) if reading in CONTROLS else (literal,)):
                stream.append(atom)
                effect = model.feed(atom)
                steps.append(dict(reading=reading, atom=atom, action=effect,
                                  current=model.volatile, count=len(model.ledger),
                                  head=model.eventid.hex()))
    return dict(atoms_hex=stream.hex(' ').upper(), steps=steps, final=model.snapshot())


def first_difference(expected, actual):
    def display(atom):
        return 'end of stream' if atom is None else f'{atom:02X}'

    for index, (want, got) in enumerate(zip_longest(expected, actual), 1):
        if want != got:
            return f'occurrence {index}: expected {display(want)}, got {display(got)}'
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--readings', type=u7, nargs='+', default=[69, 70, 71])
    parser.add_argument('--expect', help='Check the emitted bytes against this hexadecimal stream.')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        expected = None if args.expect is None else bytes.fromhex(args.expect)
        result = run_program(args.source.read_text(encoding='utf-8'), args.readings)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if expected is not None:
        difference = first_difference(expected, bytes.fromhex(result['atoms_hex']))
        if difference:
            print(difference, file=sys.stderr)
            return 1
    if args.json:
        print(json.dumps(result))
    else:
        print('Reading   Byte   Effect')
        for step in result['steps']:
            print(f"{step['reading']:7}   {step['atom']:02X}     {step['action']}")
        print('Bytes:', result['atoms_hex'])
        print('Current:', result['final']['volatile'])
        print('Ledger:', result['final']['ledger'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
