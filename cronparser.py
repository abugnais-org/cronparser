import re
from dataclasses import dataclass, field
from typing import Any, ClassVar

from rules import (
    BaseRule,
    DefaultRule,
    ListRule,
    LiteralRule,
    RangeRule,
    StepRule,
    WildCardRule,
)


MONTH_NAMES = {
    'JAN': 1, 'FEB': 2, 'MAR': 3, 'APR': 4, 'MAY': 5, 'JUN': 6,
    'JUL': 7, 'AUG': 8, 'SEP': 9, 'OCT': 10, 'NOV': 11, 'DEC': 12,
}

DAY_OF_WEEK_NAMES = {
    'SUN': 0, 'MON': 1, 'TUE': 2, 'WED': 3, 'THU': 4, 'FRI': 5, 'SAT': 6,
}


MACROS = {
    '@yearly': '0 0 1 1 *',
    '@annually': '0 0 1 1 *',
    '@monthly': '0 0 1 * *',
    '@weekly': '0 0 * * 0',
    '@daily': '0 0 * * *',
    '@midnight': '0 0 * * *',
    '@hourly': '0 * * * *',
}


@dataclass(frozen=True)
class FieldSpec:
    label: str
    min: int
    max: int
    aliases: dict[int, int] = field(default_factory=dict)
    names: dict[str, int] = field(default_factory=dict)


def _substitute_names(token: str, names: dict[str, int]) -> str:
    return re.sub(
        r'[A-Za-z]+',
        lambda m: str(names.get(m.group(0).upper(), m.group(0))),
        token,
    )


class Parser:
    rules: ClassVar[list[BaseRule]] = [
        LiteralRule(),
        WildCardRule(),
        StepRule(),
        RangeRule(),
        ListRule(),
        DefaultRule(),
    ]

    tokens_properties: ClassVar[list[FieldSpec]] = [
        FieldSpec(label='minute', min=0, max=59),
        FieldSpec(label='hour', min=0, max=23),
        FieldSpec(label='day of month', min=1, max=31),
        FieldSpec(label='month', min=1, max=12, names=MONTH_NAMES),
        FieldSpec(label='day of week', min=0, max=7, aliases={7: 0}, names=DAY_OF_WEEK_NAMES),
    ]

    def parse(self, expression: str) -> dict:
        if expression is None:
            raise RuntimeError("expression cannot be None!")
        if not isinstance(expression, str):
            raise RuntimeError("expression must be a string!")  # noqa: TRY004

        stripped = expression.strip()
        if stripped.startswith('@'):
            parts = re.split(r"\s+", stripped, maxsplit=1)
            if len(parts) < 2:
                raise RuntimeError(f"invalid expression '{expression}' it needs to include a command")
            macro = parts[0].lower()
            if macro not in MACROS:
                raise RuntimeError(f"unknown cron macro '{parts[0]}'")
            return self.parse(f"{MACROS[macro]} {parts[1]}")

        tokens = re.split(r"\s+", stripped, maxsplit=5)

        if len(tokens) < 6:
            raise RuntimeError(f"invalid expression '{expression}' it needs to have at least 6 space separated values")

        entry: dict[str, Any] = {'command': tokens[5]}
        tokens = tokens[:5]

        for index, token in enumerate(tokens):
            prop = self.tokens_properties[index]
            label = prop.label
            minimum = prop.min
            maximum = prop.max

            try:
                normalized = _substitute_names(token, prop.names) if prop.names else token
                rule = next(filter(lambda rule: rule.match(normalized), self.rules))
                values = rule.parse(normalized, minimum, maximum)
                if prop.aliases:
                    aliases = prop.aliases
                    values = sorted({aliases.get(v, v) for v in values})
                entry[label] = values
            except RuntimeError as e:
                raise RuntimeError(f'error while parsing `{label}` with value `{token}` and position `{index}`, {e}')
        return entry
