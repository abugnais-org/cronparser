[![CI](https://github.com/abugnais/cronparser/actions/workflows/ci.yml/badge.svg)](https://github.com/abugnais/cronparser/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/abugnais/cronparser/branch/master/graph/badge.svg)](https://codecov.io/gh/abugnais/cronparser)


Cron Expression Parser Written In Python
========================================

## Installation
```bash
git clone https://github.com/abugnais/cronparser.git
cd cronparser
```
No third-party dependencies — only the Python standard library.

**Note**: This was tested against Python 3.10, 3.11, 3.12, 3.13 (older versions may work but are not covered by CI).

## Run tests
```bash
python3 cronparser_test.py
python3 cli_test.py
```
Test expressions were generated using https://crontab.guru

## Usage

### CLI
Pass the cron expression as a parameter to the cli.py script, and make sure to surround the expression parameter with quotes:
```bash
python3 cli.py "*/15 0 1,15 * 1-5 /usr/bin/find"
```

Example output:
```
minute       0 15 30 45
hour         0
day of month 1 15
month        1 2 3 4 5 6 7 8 9 10 11 12
day of week  1 2 3 4 5
command      /usr/bin/find
```

### Python

```python
from cronparser import Parser
expression = "*/15 0 1,15 * 1-5 /usr/bin/find"
result = Parser().parse(expression)
# result is a dict with keys: minute, hour, day of month, month, day of week, command
```

## Known issue/Corner case
In the case where the step expression is combined with either a literal or a range of values like this example:
```
* * * * 1-5/20 /usr/bin/find
```
Or this example:
```
* * * * */20 /usr/bin/find
```
Note that 20 is larger than the maximum value for the day of the week which is 6. Although this expression is valid in most crontab implementations, it is quite tricky to represent as a list of values, therefore the parser currently raises a `RuntimeError` in such cases until a solid and predictable solution is implemented.

For now the current behaviour for such cases is represented in test cases
[test_month_range_large_step](https://github.com/abugnais/cronparser/blob/master/cronparser_test.py#L160)
and
[test_month_large_step](https://github.com/abugnais/cronparser/blob/master/cronparser_test.py#L164).
