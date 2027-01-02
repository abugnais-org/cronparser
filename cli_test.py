import io
import json
import unittest
from unittest.mock import patch

import cli


class CliTest(unittest.TestCase):

    def test_no_arguments_returns_error(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout, patch('sys.stderr', new=io.StringIO()) as stderr:
            exit_code = cli.main([])
        self.assertEqual(exit_code, 1)
        self.assertEqual(stdout.getvalue(), '')
        self.assertIn('you need to pass a crontab expression', stderr.getvalue())

    def test_valid_expression_prints_expanded_fields(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout:
            exit_code = cli.main(['*/15', '0', '1,15', '*', '1-5', '/usr/bin/find'])
        output = stdout.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn('minute       0 15 30 45', output)
        self.assertIn('command      /usr/bin/find', output)

    def test_invalid_expression_returns_error(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout, patch('sys.stderr', new=io.StringIO()) as stderr:
            exit_code = cli.main(['99', '0', '*', '*', '*', '/test'])
        self.assertEqual(exit_code, 1)
        self.assertEqual(stdout.getvalue(), '')
        self.assertIn('unable to parse', stderr.getvalue())

    def test_json_flag_prints_entry_as_json(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout:
            exit_code = cli.main(['--json', '*/15', '0', '1,15', '*', '1-5', '/usr/bin/find'])
        self.assertEqual(exit_code, 0)
        entry = json.loads(stdout.getvalue())
        self.assertEqual(entry['minute'], [0, 15, 30, 45])
        self.assertEqual(entry['command'], '/usr/bin/find')

    def test_command_containing_quiet_token_is_preserved(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout:
            exit_code = cli.main(['*/15', '0', '1,15', '*', '1-5', '/usr/bin/curl', '--quiet', 'https://example.com'])
        output = stdout.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn('command      /usr/bin/curl --quiet https://example.com', output)

    def test_command_containing_json_token_is_preserved(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout:
            exit_code = cli.main(['*/15', '0', '1,15', '*', '1-5', '/usr/bin/curl', '--json', 'https://example.com'])
        output = stdout.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn('command      /usr/bin/curl --json https://example.com', output)
        with self.assertRaises(json.JSONDecodeError):
            json.loads(output)

    def test_json_flag_after_double_dash_is_not_treated_as_option(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout, patch('sys.stderr', new=io.StringIO()):
            exit_code = cli.main(['--', '--json', '0', '*', '*', '*', '/usr/bin/find'])
        self.assertEqual(exit_code, 1)
        self.assertEqual(stdout.getvalue(), '')

    def test_quiet_and_json_together_is_rejected(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout, patch('sys.stderr', new=io.StringIO()) as stderr:
            exit_code = cli.main(['--quiet', '--json', '*/15', '0', '1,15', '*', '1-5', '/usr/bin/find'])
        self.assertEqual(exit_code, 1)
        self.assertEqual(stdout.getvalue(), '')
        self.assertIn('--quiet', stderr.getvalue())
        self.assertIn('--json', stderr.getvalue())

    def test_double_dash_ends_leading_options(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout:
            exit_code = cli.main(['--quiet', '--', '*/15', '0', '1,15', '*', '1-5', '/usr/bin/find'])
        self.assertEqual(exit_code, 0)
        self.assertEqual(stdout.getvalue(), '')

    def test_invalid_expression_with_quiet_flag_prints_error(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout, patch('sys.stderr', new=io.StringIO()) as stderr:
            exit_code = cli.main(['--quiet', '99', '0', '*', '*', '*', '/test'])
        self.assertEqual(exit_code, 1)
        self.assertEqual(stdout.getvalue(), '')
        self.assertIn('unable to parse', stderr.getvalue())

    def test_quiet_flag_suppresses_output(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout:
            exit_code = cli.main(['--quiet', '*/15', '0', '1,15', '*', '1-5', '/usr/bin/find'])
        self.assertEqual(exit_code, 0)
        self.assertEqual(stdout.getvalue(), '')

    def test_single_quoted_expression_argument(self):
        with patch('sys.stdout', new=io.StringIO()) as stdout:
            exit_code = cli.main(['*/15 0 1,15 * 1-5 /usr/bin/find'])
        output = stdout.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn('minute       0 15 30 45', output)
        self.assertIn('hour         0', output)
        self.assertIn('day of month 1 15', output)
        self.assertIn('month        1 2 3 4 5 6 7 8 9 10 11 12', output)
        self.assertIn('day of week  1 2 3 4 5', output)
        self.assertIn('command      /usr/bin/find', output)


if __name__ == '__main__':
    unittest.main()
