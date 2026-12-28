import unittest

import cronparser


class ParserTest(unittest.TestCase):

    parser = cronparser.Parser()

    def test_parse_daily(self):
        expression = "0 0 * * * /test/command"
        result = self.parser.parse(expression)

        self.assertEqual(result['day of week'], [day for day in range(7)])
        self.assertEqual(result['day of month'], [day for day in range(1, 32)])
        self.assertEqual(result['hour'], [0])
        self.assertEqual(result['minute'], [0])
        self.assertEqual(result['month'], [month for month in range(1, 13)])
        self.assertEqual(result['command'], '/test/command')

    def test_parse_minutely(self):
        expression = '* * * * * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['day of week'], [day for day in range(7)], "should run on any day of the week")
        self.assertEqual(result['day of month'], [day for day in range(1, 32)])
        self.assertEqual(result['hour'], [hour for hour in range(24)], "should run on every hour")
        self.assertEqual(result['minute'], [minute for minute in range(60)], "should fun on every minute")
        self.assertEqual(result['month'], [month for month in range(1, 13)])
        self.assertEqual(result['command'], '/test/command')

    def test_parse_hourly(self):
        expression = '0 * * * * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['day of week'], [day for day in range(7)], "should run on any day of the week")
        self.assertEqual(result['day of month'], [day for day in range(1, 32)])
        self.assertEqual(result['hour'], [hour for hour in range(24)], "should run on every hour")
        self.assertEqual(result['minute'], [0], "should run on minute 0")
        self.assertEqual(result['month'], [month for month in range(1, 13)])
        self.assertEqual(result['command'], '/test/command')

    def test_parse_monthly(self):
        expression = '0 0 1 * * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['day of week'], [day for day in range(7)], "should run on any day of the week")
        self.assertEqual(result['day of month'], [1], "should run on the first")
        self.assertEqual(result['hour'], [0], "should run on midnight")
        self.assertEqual(result['minute'], [0], "should run on midnight")
        self.assertEqual(result['month'], [month for month in range(1, 13)])
        self.assertEqual(result['command'], '/test/command')

    def test_parse_yearly(self):
        expression = '0 0 1 1 * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['day of week'], [day for day in range(7)], "should run on any day of the week")
        self.assertEqual(result['day of month'], [1], "should only run on 1st of january")
        self.assertEqual(result['hour'], [0], "should run on midnight")
        self.assertEqual(result['minute'], [0], "should run on midnight")
        self.assertEqual(result['month'], [1], "should run in january")
        self.assertEqual(result['command'], '/test/command')

    def test_parse_monday_tuesday(self):
        expression = '0 0 * * 1,2 /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['day of week'], [1, 2], "should run on day 1 and 2 of the week")
        self.assertEqual(result['command'], '/test/command')

    def test_parse_every_five_minutes(self):
        expression = '*/5 * * * * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['minute'], [minute for minute in range(0, 60, 5)], "should run every five minutes")
        self.assertEqual(result['command'], '/test/command')

    def test_parse_every_2_minutes_from10(self):
        expression = '10/2 * * * * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['minute'], [minute for minute in range(10, 60, 2)], "should run every 2 minutes starting from 10")
        self.assertEqual(result['command'], '/test/command')

    def test_parse_every_five_days(self):
        expression = '0 0 */5 * * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['day of month'], [1, 6, 11, 16, 21, 26, 31], "should run every five days starting from day 1")
        self.assertEqual(result['command'], '/test/command')

    def test_parse_large_step_inclusive(self):
        expression = '*/59 * * * * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['minute'], [0, 59], "should include maximum when step divides range exactly")
        self.assertEqual(result['command'], '/test/command')

    def test_january_to_march(self):
        expression = '*/5 * * 1-3 * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['month'], [1, 2, 3], "should run in months 1, 2, 3")
        self.assertEqual(result['command'], '/test/command')

    def test_range_with_step(self):
        expression = '10-30/5 * * * * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['minute'], [10, 15, 20, 25, 30])
        self.assertEqual(result['command'], '/test/command')

    def test_list_is_sorted(self):
        expression = '30,5,10 * * * * /test/command'
        result = self.parser.parse(expression)

        self.assertEqual(result['minute'], [5, 10, 30])

    def test_command_with_spaces(self):
        expression = '0 0 * * * /usr/bin/find /tmp -name "*.log"'
        result = self.parser.parse(expression)

        self.assertEqual(result['command'], '/usr/bin/find /tmp -name "*.log"')

    def test_error_includes_field_label(self):
        expression = '99 0 * * * /test/command'
        with self.assertRaises(RuntimeError) as ctx:
            self.parser.parse(expression)
        self.assertIn('minute', str(ctx.exception))

    def test_missing_command(self):
        expression = '0 0 * * 1,2'
        self.assertRaises(RuntimeError, self.parser.parse, expression)

    def test_none_expression(self):
        expression = None
        self.assertRaises(RuntimeError, self.parser.parse, expression)

    def test_invalid_day_range(self):
        expression = '0 0 * * 1-15 /test/command'
        self.assertRaises(RuntimeError, self.parser.parse, expression)

    def test_invalid_literal_value(self):
        expression = '0 0 * * 9 /test/command'
        self.assertRaises(RuntimeError, self.parser.parse, expression)

    def test_invalid_minute_range(self):
        expression = '15-10 0 * * 1 /test/command'
        self.assertRaises(RuntimeError, self.parser.parse, expression)

    def test_zero_step(self):
        expression = '15/0 0 * * 1 /test/command'
        self.assertRaises(RuntimeError, self.parser.parse, expression)

    def test_invalid_list_element(self):
        expression = '15 0 * 0,1 * /test/command'
        self.assertRaises(RuntimeError, self.parser.parse, expression)

    def test_month_range_large_step(self):
        expression = '1-10 0 * 1-5/13 1 /test/command'
        result = self.parser.parse(expression)
        self.assertEqual(result['month'], [1])

    def test_month_large_step(self):
        expression = '1-10 0 * 1/25 1 /test/command'
        result = self.parser.parse(expression)
        self.assertEqual(result['month'], [1])

    def test_day_of_week_large_steps(self):
        self.assertEqual(self.parser.parse('* * * * */20 /test/command')['day of week'], [0])
        self.assertEqual(self.parser.parse('* * * * 1-5/20 /test/command')['day of week'], [1])

    def test_month_range_zero_step(self):
        expression = '* * * 1-5/0 1 /test/command'
        self.assertRaises(RuntimeError, self.parser.parse, expression)

    def test_norule_matched(self):
        expression = '0 0 * * foo-bar /test/command'
        self.assertRaises(RuntimeError, self.parser.parse, expression)

    def test_invalid_list(self):
        expression = '0 0 * * 1,4,8 /test/command'
        self.assertRaises(RuntimeError, self.parser.parse, expression)

    def test_malformed_step_expressions_raise_runtime_error(self):
        for expr in ['/5 * * * * /cmd', '*/ * * * * /cmd', '5/ * * * * /cmd', '/ * * * * /cmd']:
            with self.subTest(expr=expr):
                self.assertRaises(RuntimeError, self.parser.parse, expr)

    def test_malformed_range_expressions_raise_runtime_error(self):
        for expr in ['- * * * * /cmd', '1- * * * * /cmd', '-5 * * * * /cmd', '1-5/ * * * * /cmd']:
            with self.subTest(expr=expr):
                self.assertRaises(RuntimeError, self.parser.parse, expr)

    def test_step_base_out_of_bounds(self):
        for expr in ['99/5 * * * * /cmd', '0 0 0/2 * * /cmd', '0 0 * 0/2 * /cmd']:
            with self.subTest(expr=expr):
                self.assertRaises(RuntimeError, self.parser.parse, expr)

    def test_literal_rule_rejects_empty_and_trailing_newline(self):
        from rules import ListRule, LiteralRule, RangeRule, StepRule
        self.assertFalse(LiteralRule().match(''))
        self.assertFalse(LiteralRule().match('5\n'))
        self.assertFalse(StepRule().match('*/5\n'))
        self.assertFalse(RangeRule().match('1-5\n'))
        self.assertFalse(ListRule().match('1,2\n'))
        self.assertFalse(LiteralRule().match('٥'))

    def test_list_deduplicates_values(self):
        result = self.parser.parse('5,5,10 * * * * /test/command')
        self.assertEqual(result['minute'], [5, 10])

    def test_command_preserves_internal_whitespace(self):
        result = self.parser.parse('0 0 * * * echo   a\tb')
        self.assertEqual(result['command'], 'echo   a\tb')

    def test_non_string_expression(self):
        self.assertRaises(RuntimeError, self.parser.parse, 123)

    def test_list_with_ranges_and_steps(self):
        self.assertEqual(self.parser.parse('1-3,5 * * * * /cmd')['minute'], [1, 2, 3, 5])
        self.assertEqual(self.parser.parse('1-5/2,10 * * * * /cmd')['minute'], [1, 3, 5, 10])
        self.assertEqual(self.parser.parse('1,*/20 * * * * /cmd')['minute'], [0, 1, 20, 40])
        self.assertEqual(self.parser.parse('0 0 * * 1,3-5 /cmd')['day of week'], [1, 3, 4, 5])

    def test_list_rejects_empty_or_invalid_elements(self):
        for expr in ['1,,2 * * * * /cmd', ',1 * * * * /cmd', '1, * * * * /cmd', '1,foo * * * * /cmd']:
            with self.subTest(expr=expr):
                self.assertRaises(RuntimeError, self.parser.parse, expr)

    def test_day_of_week_seven_is_sunday(self):
        self.assertEqual(self.parser.parse('0 0 * * 7 /cmd')['day of week'], [0])
        self.assertEqual(self.parser.parse('0 0 * * 5-7 /cmd')['day of week'], [0, 5, 6])
        self.assertEqual(self.parser.parse('0 0 * * 0,7 /cmd')['day of week'], [0])
        self.assertEqual(self.parser.parse('0 0 * * * /cmd')['day of week'], [0, 1, 2, 3, 4, 5, 6])
        self.assertRaises(RuntimeError, self.parser.parse, '0 0 * * 8 /cmd')

    def test_named_months_and_weekdays(self):
        self.assertEqual(self.parser.parse('0 0 * JAN * /cmd')['month'], [1])
        self.assertEqual(self.parser.parse('0 0 * jan-mar * /cmd')['month'], [1, 2, 3])
        self.assertEqual(self.parser.parse('0 0 * JAN-DEC/3 * /cmd')['month'], [1, 4, 7, 10])
        self.assertEqual(self.parser.parse('0 0 * * sun-mon /cmd')['day of week'], [0, 1])
        self.assertEqual(self.parser.parse('0 0 * * MON,wed,FRI /cmd')['day of week'], [1, 3, 5])
        self.assertEqual(self.parser.parse('0 0 * * TUE-THU,SAT /cmd')['day of week'], [2, 3, 4, 6])
        for expr in [
            'JAN 0 * * * /cmd',
            '0 0 * MON * /cmd',
            '0 0 * * JAN /cmd',
            '0 0 * * MONDAY /cmd',
            '0 0 * JANUARY * /cmd',
        ]:
            with self.subTest(expr=expr):
                self.assertRaises(RuntimeError, self.parser.parse, expr)

    def test_predefined_macros(self):
        expected = {
            '@yearly': ([0], [0], [1], [1], list(range(7))),
            '@annually': ([0], [0], [1], [1], list(range(7))),
            '@monthly': ([0], [0], [1], list(range(1, 13)), list(range(7))),
            '@weekly': ([0], [0], list(range(1, 32)), list(range(1, 13)), [0]),
            '@daily': ([0], [0], list(range(1, 32)), list(range(1, 13)), list(range(7))),
            '@midnight': ([0], [0], list(range(1, 32)), list(range(1, 13)), list(range(7))),
            '@hourly': ([0], list(range(24)), list(range(1, 32)), list(range(1, 13)), list(range(7))),
        }
        for macro, (minute, hour, dom, month, dow) in expected.items():
            with self.subTest(macro=macro):
                result = self.parser.parse('{} echo   hi'.format(macro))
                self.assertEqual(result['minute'], minute)
                self.assertEqual(result['hour'], hour)
                self.assertEqual(result['day of month'], dom)
                self.assertEqual(result['month'], month)
                self.assertEqual(result['day of week'], dow)
                self.assertEqual(result['command'], 'echo   hi')
        self.assertEqual(self.parser.parse('@DAILY /cmd')['hour'], [0])
        self.assertRaises(RuntimeError, self.parser.parse, '@daily')
        self.assertRaises(RuntimeError, self.parser.parse, '@unknown /cmd')

    def test_boundary_edge_cases(self):
        from rules import WildCardRule
        self.assertEqual(self.parser.parse('5-5 * * * * /cmd')['minute'], [5])
        self.assertEqual(self.parser.parse('59/5 * * * * /cmd')['minute'], [59])
        self.assertEqual(self.parser.parse('0/15 * * * * /cmd')['minute'], [0, 15, 30, 45])
        self.assertTrue(WildCardRule().match('*'))
        self.assertFalse(WildCardRule().match('*/5'))
        self.assertEqual(WildCardRule().parse('*', 1, 3), [1, 2, 3])


if __name__ == '__main__':
    unittest.main()
