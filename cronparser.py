import re

from rules import (DefaultRule, ListRule, LiteralRule, RangeRule, StepRule,
                   WildCardRule)


class Parser(object):
    rules = [LiteralRule(), WildCardRule(), StepRule(), RangeRule(), ListRule(), DefaultRule()]

    tokens_properties = [
        {'label': 'minute', 'min': 0, 'max': 59},
        {'label': 'hour', 'min': 0, 'max': 23},
        {'label': 'day of month', 'min': 1, 'max': 31},
        {'label': 'month', 'min': 1, 'max': 12},
        {'label': 'day of week', 'min': 0, 'max': 7, 'aliases': {7: 0}}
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
                rule = next(filter(lambda rule: rule.match(token), self.rules))
                values = rule.parse(token, minimum, maximum)
                if 'aliases' in prop:
                    aliases = prop['aliases']
                    values = sorted({aliases.get(v, v) for v in values})
                entry[label] = values
            except RuntimeError as e:
                raise RuntimeError('error while parsing `{}` with value `{}` and position `{}`, {}'.format(label, token, index, e))
        return entry
