"""The handle on a rendered figure."""

from collections.abc import Mapping

from matplotlib.axes import Axes
from matplotlib.figure import Figure as MplFigure

__all__ = ["RenderedFigure"]


class RenderedFigure:
    """A figure rendered to matplotlib: the escape hatch to everything matplotlib can do.

    Not registered with pyplot. Changes made through ``mpl_figure`` or ``axes`` affect only this
    rendered figure, never the spec it came from.

    Attributes:
        mpl_figure: The matplotlib figure.
        axes: The matplotlib axes of each panel, by panel key (``"main"`` for a figure without a
            layout).
        rc: The rcParams the figure was rendered with, on top of matplotlib's defaults. Saving and
            notebook display apply them again, because some settings are read when drawing.
    """

    __slots__ = ("axes", "mpl_figure", "rc")

    def __init__(
        self, mpl_figure: MplFigure, axes: Mapping[str, Axes], rc: Mapping[str, object]
    ) -> None:
        """Wrap a rendered matplotlib figure.

        Args:
            mpl_figure: The matplotlib figure.
            axes: The axes of each panel, by panel key.
            rc: The rcParams used to render it.
        """
        self.mpl_figure = mpl_figure
        self.axes = axes
        self.rc = rc

    def __repr__(self) -> str:
        """Return a short description with the panel keys."""
        return f"RenderedFigure(panels={list(self.axes)})"
