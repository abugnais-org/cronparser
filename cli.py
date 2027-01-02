#!/usr/bin/python3

import json
import sys

from cronparser import Parser


def print_numlist(numlist):
    return " ".join([str(num) for num in numlist])


def pretty_print(entry):
    print("minute       {}".format(print_numlist(entry['minute'])))
    print("hour         {}".format(print_numlist(entry['hour'])))
    print("day of month {}".format(print_numlist(entry['day of month'])))
    print("month        {}".format(print_numlist(entry['month'])))
    print("day of week  {}".format(print_numlist(entry['day of week'])))
    print("command      {}".format(entry['command']))


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    args = list(argv)
    quiet = False
    as_json = False
    while args and args[0] in ('--quiet', '--json'):
        if args[0] == '--quiet':
            quiet = True
        else:
            as_json = True
        args.pop(0)
    if args and args[0] == '--':
        args.pop(0)
    if quiet and as_json:
        print("--quiet and --json cannot be used together", file=sys.stderr)
        return 1
    if len(args) < 1:
        print("you need to pass a crontab expression as a first parameter", file=sys.stderr)
        return 1

    expression = " ".join(args)

    try:
        entry = Parser().parse(expression)
        if as_json:
            print(json.dumps(entry))
        elif not quiet:
            pretty_print(entry)
        return 0
    except RuntimeError as e:
        print(f"unable to parse the expression {expression} an error was thrown by the parser\n{e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
