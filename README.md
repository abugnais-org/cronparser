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

## Large step values
When a step value exceeds the field's maximum (matching standard cron / crontab.guru semantics), evaluation starts at the range start (or field minimum for `*`) and produces only the values that fall within the range:
- `* * * * */20 /usr/bin/find` produces day of week `[0]`
- `* * * * 1-5/20 /usr/bin/find` produces day of week `[1]`
- `1-10 0 * 1-5/13 1 /usr/bin/find` produces month `[1]`
- `1-10 0 * 1/25 1 /usr/bin/find` produces month `[1]`

Step value `0` is still rejected with a `RuntimeError`.
