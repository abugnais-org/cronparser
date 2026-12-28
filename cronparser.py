import re

from rules import (DefaultRule, ListRule, LiteralRule, RangeRule, StepRule,
                   WildCardRule)


MONTH_NAMES = {
    'JAN': 1, 'FEB': 2, 'MAR': 3, 'APR': 4, 'MAY': 5, 'JUN': 6,
    'JUL': 7, 'AUG': 8, 'SEP': 9, 'OCT': 10, 'NOV': 11, 'DEC': 12,
}

DAY_OF_WEEK_NAMES = {
    'SUN': 0, 'MON': 1, 'TUE': 2, 'WED': 3, 'THU': 4, 'FRI': 5, 'SAT': 6,
}


class Parser(object):
    rules = [LiteralRule(), WildCardRule(), StepRule(), RangeRule(), ListRule(), DefaultRule()]

    tokens_properties = [
        {'label': 'minute', 'min': 0, 'max': 59},
        {'label': 'hour', 'min': 0, 'max': 23},
        {'label': 'day of month', 'min': 1, 'max': 31},
        {'label': 'month', 'min': 1, 'max': 12, 'names': MONTH_NAMES},
        {'label': 'day of week', 'min': 0, 'max': 7, 'aliases': {7: 0}, 'names': DAY_OF_WEEK_NAMES}
    ]

    def parse(self, expression: str) -> dict:
        if expression is None:
            raise RuntimeError("expression cannot be None!")
        if not isinstance(expression, str):
            raise RuntimeError("expression must be a string!")

        tokens = re.split(r"\s+", expression.strip(), maxsplit=5)

        if len(tokens) < 6:
            raise RuntimeError("invalid expression '{}' it needs to have at least 6 space separated values".format(expression))

        entry = {'command': tokens[5]}
        tokens = tokens[:5]

        for index, token in enumerate(tokens):
            prop = self.tokens_properties[index]
            label = prop['label']
            minimum = prop['min']
            maximum = prop['max']

            try:
                normalized = token
                if 'names' in prop:
                    names = prop['names']
                    normalized = re.sub(
                        r'[A-Za-z]+',
                        lambda m: str(names.get(m.group(0).upper(), m.group(0))),
                        token,
                    )
                rule = next(filter(lambda rule: rule.match(normalized), self.rules))
                values = rule.parse(normalized, minimum, maximum)
                if 'aliases' in prop:
                    aliases = prop['aliases']
                    values = sorted({aliases.get(v, v) for v in values})
                entry[label] = values
            except RuntimeError as e:
                raise RuntimeError('error while parsing `{}` with value `{}` and position `{}`, {}'.format(label, token, index, e))
        return entry
