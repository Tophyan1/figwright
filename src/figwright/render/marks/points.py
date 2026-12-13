"""Renderers for point marks."""

from matplotlib.axes import Axes

from figwright.data.resolve import resolve_position
from figwright.marks.points import Scatter
from figwright.render.context import DrawContext, DrawResult
from figwright.render.dispatch import draw
from figwright.render.translate import scatter_options, with_mpl_kwargs

__all__ = ["draw_scatter"]


@draw.register
def draw_scatter(mark: Scatter, axes: Axes, context: DrawContext) -> DrawResult:
    """Draw a `Scatter` with ``Axes.scatter``; ``x`` and ``y`` are passed unchanged.

    Args:
        mark: The scatter mark.
        axes: The matplotlib axes.
        context: Where the markers are drawn.

    Returns:
        The `PathCollection` that was drawn.
    """
    x = resolve_position("Scatter", "x", mark._x, context.data)
    y = resolve_position("Scatter", "y", mark._y, context.data)
    options = with_mpl_kwargs(scatter_options(mark), mark._mpl_kwargs)
    collection = axes.scatter(x, y, **options)
    return DrawResult(artists=(collection,))
