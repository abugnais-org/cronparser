[![CI](https://github.com/abugnais/cronparser/actions/workflows/ci.yml/badge.svg)](https://github.com/abugnais/cronparser/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/abugnais/cronparser/branch/master/graph/badge.svg)](https://codecov.io/gh/abugnais/cronparser)


Cron Expression Parser Written In Python
========================================

## Installation
```bash
git clone https://github.com/abugnais/cronparser.git
cd cronparser
pip install .
```
No third-party dependencies — only the Python standard library. You can also run `python3 cli.py` directly without installing.

**Note**: This requires Python 3.10+ (tested on 3.10, 3.11, 3.12, 3.13 in CI).

## Run tests
```bash
python3 -m unittest cronparser_test cli_test
```
Test expressions were generated using https://crontab.guru

## Usage

### CLI
Pass the cron expression as a quoted parameter:
```bash
cronparser "*/15 0 1,15 * 1-5 /usr/bin/find"
# or without installing:
python3 cli.py "*/15 0 1,15 * 1-5 /usr/bin/find"
```

Pass `--quiet` to suppress the expanded fields (useful for checking whether an expression is valid):
```bash
cronparser --quiet "*/15 0 1,15 * 1-5 /usr/bin/find"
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

Pass `--json` to print the parsed fields as JSON (the output includes the `command` field):
```bash
cronparser --json "*/15 0 1,15 * 1-5 /usr/bin/find"
```
```json
{"minute": [0, 15, 30, 45], "hour": [0], "day of month": [1, 15], "month": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], "day of week": [1, 2, 3, 4, 5], "command": "/usr/bin/find"}
```

`--quiet` and `--json` cannot be combined (using both exits with an error).

Errors are written to `stderr` with exit code `1`.

### Python

```python
from cronparser import Parser
expression = "*/15 0 1,15 * 1-5 /usr/bin/find"
result = Parser().parse(expression)
# result is a dict with keys: minute, hour, day of month, month, day of week, command
```

## Supported syntax
- **Literals**: `5`, `0`
- **Wildcards**: `*`
- **Steps**: `*/15`, `10/2`
- **Ranges**: `1-5`, `10-30/5`
- **Lists** (including ranges and steps): `1,15`, `1-3,5`, `1,*/20`, `1-5/2,10` (deduplicated and sorted)
- **Day of week `7`**: accepted as an alias for Sunday (`0`)
- **Named months and weekdays** (case-insensitive): `JAN`–`DEC`, `SUN`–`SAT` (e.g. `JAN-MAR`, `MON,wed,FRI`)
- **Predefined macros** (case-insensitive): `@yearly`, `@annually`, `@monthly`, `@weekly`, `@daily`, `@midnight`, `@hourly` (e.g. `@daily /usr/bin/backup`)

Internal whitespace inside commands is preserved (e.g. `echo   hi`).

## Large step values
When a step value exceeds the field's maximum (matching standard cron / crontab.guru semantics), evaluation starts at the range start (or field minimum for `*`) and produces only the values that fall within the range:
- `* * * * */20 /usr/bin/find` produces day of week `[0]`
- `* * * * 1-5/20 /usr/bin/find` produces day of week `[1]`
- `1-10 0 * 1-5/13 1 /usr/bin/find` produces month `[1]`
- `1-10 0 * 1/25 1 /usr/bin/find` produces month `[1]`

Step value `0` is still rejected with a `RuntimeError`.
