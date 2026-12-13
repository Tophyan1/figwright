"""Renderers for line marks."""

from matplotlib.axes import Axes

from figwright.data.resolve import resolve_position
from figwright.marks.lines import Line
from figwright.render.context import DrawContext, DrawResult
from figwright.render.dispatch import draw
from figwright.render.translate import line_options, with_mpl_kwargs

__all__ = ["draw_line"]


@draw.register
def draw_line(mark: Line, axes: Axes, context: DrawContext) -> DrawResult:
    """Draw a `Line` with ``Axes.plot``; ``x`` and ``y`` are passed unchanged.

    Args:
        mark: The line.
        axes: The matplotlib axes.
        context: Where the line is drawn.

    Returns:
        The `Line2D` that was drawn.
    """
    x = resolve_position("Line", "x", mark._x, context.data)
    y = resolve_position("Line", "y", mark._y, context.data)
    options = with_mpl_kwargs(line_options(mark), mark._mpl_kwargs)
    artists = axes.plot(x, y, **options)
    return DrawResult(artists=tuple(artists))
