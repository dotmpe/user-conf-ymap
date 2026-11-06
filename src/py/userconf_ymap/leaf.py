"""Common types"""

class ConfigError(ValueError):
    """An error in configuration loading or processing occured."""

class RunTimeError(Exception):
    """An error during processing occured."""

class ContextError(RunTimeError, OSError):
    """An external error during processing occured."""


class RgbHexColorSwatch(list):
    def __init__(self, palette, index, *value):
        super().__init__(value)
        self.list = palette
        self.index = index

    def __getattr__(self, name):
        if name == 'rgb': return self[0]
        elif name == 'tag': return self[1]
        elif name == 'name': return self[1][0] if self[1] else None

    def __repr__(self):
        if self.tag:
            return f"<RgbHexColorSwatch{self.index}:{self.rgb}:{self.tag[0]}>"
        else:
            return f"<RgbHexColorSwatch{self.index}:{self.rgb}>"

# vim:fenc=utf-8
