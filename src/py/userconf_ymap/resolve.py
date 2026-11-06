"""Object resolvers. A resolver turns a source path and a selector into one JSON value."""

from __future__ import annotations

import json
import logging
import os
import re
import subprocess
from collections.abc import Iterable

from .leaf import ContextError, RgbHexColorSwatch

log = logging.getLogger("user-conf-ymap.resolve")

DEFAULT_YQ_COMMAND = 'yq -r "${1}" "${2}"'

ws = re.compile('[ \t\n]+')


class YqResolver:
    """Run a shell filter, default `yq`, and parse its stdout as JSON.

    ``UC_YMAP_OBJ_FILTER`` replaces the command when `command` is omitted.
    The selector and the source path are the two arguments after ``--``.
    """

    def __init__(self, command: str | None = None):
        if command is None:
            command = os.getenv("UC_YMAP_OBJ_FILTER", DEFAULT_YQ_COMMAND)
        self.command = command

    def resolve(self, source: str, selector: str) -> object:
        log.debug("Resolving selector %r with yq, source %r", selector, source)
        try:
            result = subprocess.run(
                ["sh", "-c", self.command, "--", selector, source],
                check=True,
                capture_output=True,
                text=True,
            )
        except OSError as exc:
            log.error("Object resolver failed: %s", exc)
            raise ContextError(exc) from exc
        return json.loads(result.stdout)


class YqRgbHexThemeResolver(YqResolver):
    def resolve(self, source: str, selector: str) -> object:
        yrgb_set = super().resolve(source, selector)
        log.debug("Processing yq-rgbhex-theme %r from source %r", selector, source)
        # Marshal definitions
        yrgb_palette = {}
        if isinstance(yrgb_set, list):
            for i, li in enumerate(yrgb_set):
                if isinstance(li, str):
                    li = ws.split(li)
                    if li[0].startswith(str(i)):
                        i = int(li[0].strip('.').strip())
                        li = li[1:]
                    value, tag = li[0], li[1:]
                elif isinstance(li, Iterable):
                    if isinstance(li[1], str):
                        value, tag = li[0], ws.split(li[1])
                    else:
                        value, tag = li[0], li[1]
                else:
                    raise ContextError(f"expected iterable or string definition value, not {type(li)}")
                yrgb_palette[i] = RgbHexColorSwatch(yrgb_palette, i, value, tag)
        elif isinstance(yrgb_set, dict):
            for i, li in yrgb_set.items():
                i = int(i)
                if isinstance(li, str):
                    li = ws.split(li)
                    value, tag = li[0], li[1:]
                elif isinstance(li, Iterable):
                    if isinstance(li[1], str):
                        value, tag = li[0], ws.split(li[1])
                    else:
                        value, tag = li[0], li[1]
                else:
                    raise ContextError(f"expected iterable or string definition value, not {type(li)}")
                yrgb_palette[i] = RgbHexColorSwatch(yrgb_palette, i, value, tag)
        else:
            raise ContextError(f"expected list or object color set, not {type(yrgb_set)}")
        log.info("Loaded yq-rgbhex-theme palette with %i swatches from %s:%s",
                 len(yrgb_palette),
                 source,
                 selector
                 )
        return yrgb_palette


# vim:fenc=utf-8
