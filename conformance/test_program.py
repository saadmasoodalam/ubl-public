import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from conformance.program import first_difference, parse_program, run_program

EXAMPLE = Path(__file__).resolve().parents[1] / 'examples/temperature.ubl'


class ProgramTests(unittest.TestCase):
    def test_edit_source(self):
        source = EXAMPLE.read_text()
        for program, wire, ledger in (
                (source, '8A 8C 8D 8E 8F', [70, 71]),
                (source.replace('70', '71'), '8A 8C 8E 8F', [71])):
            result = run_program(program, [69, 70, 71])
            self.assertEqual(result['atoms_hex'], wire)
            self.assertEqual(result['final']['ledger'], ledger)

    def test_repeated_reserved_readings(self):
        result = run_program(EXAMPLE.read_text(), [125, 125])
        self.assertEqual(result['atoms_hex'], '06 FA 06 FB 06 FA 06 FB')
        self.assertEqual(result['final']['ledger'], [125, 125])
        self.assertEqual(len({s['head'] for s in result['steps']}), 8)

    def test_actions_and_limits(self):
        source = '# two actions\nappend reading\ntransient reading when reading >= 127'
        result = run_program(source, [4, 127])
        self.assertEqual(result['atoms_hex'], '09 06 FF 06 FE')
        self.assertEqual(result['final']['ledger'], [4, 127])
        self.assertEqual(result['final']['volatile'], 127)
        self.assertEqual(run_program('append reading', [4])['atoms_hex'], '09')
        self.assertEqual(run_program(EXAMPLE.read_text().replace('70', '0'), [0])['atoms_hex'], '06 00 06 01')

    def test_diagnostic_location(self):
        for text, line in [('', 1), ('delete reading', 1), ('transient reading when reading >= 1', 1),
                           ('transient reading\nappend reading', 2),
                           (EXAMPLE.read_text().replace('70', '128'), 2),
                           (EXAMPLE.read_text() + 'append reading', 3)]:
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, f'line {line}'):
                parse_program(text)

    def test_first_difference(self):
        self.assertIsNone(first_difference(b'ab', b'ab'))
        for expected, actual, message in [
                (b'ab', b'ac', 'occurrence 2: expected 62, got 63'),
                (b'a', b'ab', 'occurrence 2: expected end of stream, got 62'),
                (b'ab', b'a', 'occurrence 2: expected 62, got end of stream')]:
            self.assertEqual(first_difference(expected, actual), message)

    def test_cli_diagnostics(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / 'bad.ubl'
            bad.write_text(EXAMPLE.read_text().replace('>=', '>'))
            for args, code, message in [([str(bad)], 2, 'line 2'),
                    ([str(EXAMPLE), '--expect', '8A 8C 8E'], 1, 'occurrence 3: expected 8E, got 8D')]:
                result = subprocess.run([sys.executable, '-m', 'conformance.program', *args],
                                        capture_output=True, text=True)
                self.assertEqual((result.returncode, result.stdout), (code, ''))
                self.assertIn(message, result.stderr)
