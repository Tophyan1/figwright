"""Exceptions raised by figwright. This module never imports matplotlib."""

from typing import override

__all__ = ["ColumnNotFoundError", "RenderError"]


class RenderError(Exception):
    """A figure could not be rendered.

    The message names where the problem is, for example
    ``Panel 'main', layer 2 (Scatter): Scatter(color='stealblue') is not a colour.`` The original
    exception, if any, is chained as ``__cause__``.
    """


class ColumnNotFoundError(KeyError):
    """A column reference names a column the data does not have.

    The message names the mark, the channel and the missing column, suggests the closest name and
    lists the available ones, for example ``Line(x='tme'): there is no column 'tme'. Did you mean
    'time'? Available columns: 'time', 'y'.`` It is a ``KeyError``, so code that catches missing
    keys catches it too.
    """

    @override
    def __str__(self) -> str:
        """Return the message without the quotes ``KeyError`` adds."""
        return str(self.args[0]) if self.args else ""
