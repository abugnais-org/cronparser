import re
from abc import ABC, abstractmethod


class BaseRule(ABC):
    @abstractmethod
    def match(self, expression: str) -> bool:
        pass

    @abstractmethod
    def parse(self, expression: str, minimum: int, maximum: int) -> list[int]:
        pass


class StepRule(BaseRule):
    regex = r'^([0-9]+|\*)/[0-9]+\Z'

    def match(self, expression: str) -> bool:
        return re.match(self.regex, expression) is not None

    def parse(self, expression: str, minimum: int, maximum: int) -> list[int]:
        params = expression.split('/')
        base_expr = params[0]
        step = int(params[1])

        if base_expr == '*':
            base = minimum
        else:
            base = int(base_expr)
            if base > maximum:
                raise RuntimeError(f'invalid value `{base}` cannot be greater than the maximum allowed value `{maximum}`')
            if base < minimum:
                raise RuntimeError(f'invalid value `{base}` cannot be less than the minimum allowed value `{minimum}`')

        if step == 0:
            raise RuntimeError('invalid expression, the step cannot be zero')
        return [val for val in range(base, maximum + 1, step)]


class ListRule(BaseRule):
    def __init__(self, sub_rules=None):
        self.sub_rules = sub_rules

    def match(self, expression: str) -> bool:
        return ',' in expression and not any(ch.isspace() for ch in expression)

    def parse(self, expression: str, minimum: int, maximum: int) -> list[int]:
        sub_rules = self.sub_rules or [LiteralRule(), WildCardRule(), StepRule(), RangeRule(), DefaultRule()]
        values = []
        for part in expression.split(','):
            if not part:
                raise RuntimeError(f'invalid list expression `{expression}` contains an empty element')
            rule = next(filter(lambda r: r.match(part), sub_rules))
            values.extend(rule.parse(part, minimum, maximum))
        return sorted(set(values))


class WildCardRule(BaseRule):
    def match(self, expression: str) -> bool:
        return expression == '*'

    def parse(self, expression: str, minimum: int, maximum: int) -> list[int]:
        return [value for value in range(minimum, maximum + 1)]


class LiteralRule(BaseRule):
    regex = r'^[0-9]+\Z'

    def match(self, expression: str) -> bool:
        return re.match(self.regex, expression) is not None

    def parse(self, expression: str, minimum: int, maximum: int) -> list[int]:
        value = int(expression)
        if value > maximum:
            raise RuntimeError(f"invalid value `{value}` cannot be greater than the maximum allowed value `{maximum}`")

        if value < minimum:
            raise RuntimeError(f"invalid value `{value}` cannot be less than the minimum allowed value `{minimum}`")
        return [value]


class RangeRule(BaseRule):
    regex = r'^[0-9]+-[0-9]+(/[0-9]+)?\Z'

    def match(self, expression: str) -> bool:
        return re.match(self.regex, expression) is not None

    def parse(self, expression: str, minimum: int, maximum: int) -> list[int]:
        params = re.compile(r'[\-\/]').split(expression)
        start = int(params[0])
        end = int(params[1])
        step = int(params[2]) if len(params) == 3 else 1

        if step == 0:
            raise RuntimeError('invalid expression, the step cannot be zero')
        if start > end:
            raise RuntimeError(f'invalid expression beginning of the range {start} is greater than the end of the range {end}')
        if start < minimum:
            raise RuntimeError(f'invalid expression beginning of the range {start} is less than the minimum allowed value {minimum}')
        if end > maximum:
            raise RuntimeError(f'invalid expression end of the range {end} is greater than the maximum allowed value {maximum}')
        return [v for v in range(start, end + 1, step)]


class DefaultRule(BaseRule):
    def match(self, expression):
        return True

    def parse(self, expression: str, minimum: int, maximum: int) -> list[int]:
        raise RuntimeError(f'none of the rules were matched for expression {expression}')
