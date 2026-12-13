"""Exceptions raised by figwright. This module never imports matplotlib."""

__all__ = ["RenderError"]


class RenderError(Exception):
    """A figure could not be rendered.

    The message names where the problem is, for example
    ``Panel 'main', layer 2 (Scatter): Scatter(color='stealblue') is not a colour.`` The original
    exception, if any, is chained as ``__cause__``.
    """
