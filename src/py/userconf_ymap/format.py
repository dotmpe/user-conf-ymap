"""Substitute placeholders and expand one map template."""

from __future__ import annotations

import re
import shlex
from collections.abc import Callable, Mapping

PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9.|_]*)\}")
DOTNUM_PLACEHOLDER = re.compile(r"\{([0-9.|]+)\}")

FILTERS: dict[str, Callable[[object], str]] = {
    "str": str,
    "hex": lambda x: (hex(int(x))),
    "bit": lambda x: ('1' if x else '0'),
    "revbit": lambda x: ('1' if not x else '0'),
}


class PlaceholderExpander:
    """Expand ``{key|filter}`` strings in a flat map template."""

    def __init__(self, value_filters: Mapping[str, Callable[[object], str]] | None = None):
        self.filters = dict(FILTERS if value_filters is None else value_filters)

    def expand(self, definitions: dict, template: dict) -> dict:
        return {
            key: render_placeholders(value, definitions, self.filters)
            for key, value in template.items()
        }

class ListItemExpander:
    """Expand ``{index|filter}`` strings in a flat map template."""

    def __init__(self, value_filters: Mapping[str, Callable[[object], str]] |
                 None = None, auto_select_index = None):
        self.filters = dict(FILTERS if value_filters is None else value_filters)
        self.auto_select_index = auto_select_index

    def expand(self, definitions: dict, template: dict) -> dict:
        return {
            key: render_listdot_placeholders(value, definitions, self.filters,
                                             self.auto_select_index)
            for key, value in template.items()
        }


class NestedListItemExpander(ListItemExpander):
    def __init__(self, value_filters: Mapping[str, Callable[[object], str]] |
                 None = None, auto_select_index = 0):
        super().__init__(value_filters, auto_select_index)


def render_listdot_placeholders(
    template: str,
    values: dict[str, object],
    value_filters: Mapping[str, Callable[[object], str]] | None = None,
    auto_select_index=None
) -> str:
    """Replace placeholders like ``{1.2}`` where definitions are numbered lists
    (or psuedo lists; objects with numeric keys) of lists (or internally tuples)
    for values.

    This can build minimal two-level dotpath when only one number is
    given, using the auto_select_index value. Set that to an integer or dotpath
    to select a list (item) at the second or lower levels.
    """

    active = FILTERS if value_filters is None else value_filters

    def repl(match: re.Match[str]) -> str:
        dotpath = match.group(1)
        vfilter = None
        if '|' in dotpath:
            dotpath, vfilter = dotpath.split('|')
        dotpath = dotpath.split('.')
        if int(dotpath[0]) not in values:
            return match.group(0)
        value = values.get(int(dotpath.pop(0)))
        if not dotpath and auto_select_index is not None:
            value = value[auto_select_index]
        else:
            while len(dotpath):
                value = value[int(dotpath.pop(0))]
        return active[vfilter or 'str'](value)

    return DOTNUM_PLACEHOLDER.sub(repl, template)

def render_placeholders(
    template: str,
    values: dict[str, object],
    value_filters: Mapping[str, Callable[[object], str]] | None = None,
) -> str:
    """Replace placeholders like ``{id}``

    Unknown braces are left as written.
    ``value_filters`` defaults to the built-in registry.
    """

    active = FILTERS if value_filters is None else value_filters

    def repl(match: re.Match[str]) -> str:
        key = match.group(1)
        vfilter = None
        if '|' in key:
            key, vfilter = key.split('|')
        if key not in values:
            return match.group(0)
        return active[vfilter or 'str'](values[key])

    return PLACEHOLDER.sub(repl, template)

def render_placeholders_shell(template: str, values: dict[str, object]) -> str:
    """Replace placeholders like ``{id}``

    Unknown braces are left as written.
    Each inserted value is quoted for ``shlex`` / ``shell=True``.
    """

    data = render_placeholders(template, values)
    return {key: shlex.quote(value) for key, value in data.items()}

# vim:fenc=utf-8
