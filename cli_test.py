import io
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


if __name__ == '__main__':
    unittest.main()
