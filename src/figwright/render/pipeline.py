"""The render pipeline: a `Figure` spec in, a `RenderedFigure` out."""

from types import MappingProxyType

from matplotlib.axes import Axes
from matplotlib.figure import Figure as MplFigure

import figwright.render.marks  # noqa: F401  # registers the renderers of figwright's own marks
from figwright.data.sources import DataSource
from figwright.errors import RenderError
from figwright.output.rendered import RenderedFigure
from figwright.render.context import DrawContext, isolated_rc
from figwright.render.dispatch import draw
from figwright.spec.axis import Axis
from figwright.spec.figure import SINGLE_PANEL_KEY, Figure, Size
from figwright.spec.panel import Panel
from figwright.spec.projection import Cartesian

__all__ = ["render"]

_CM_PER_INCH = 2.54


def render(figure: Figure) -> RenderedFigure:
    """Render a figure spec to a new matplotlib figure, without pyplot.

    Args:
        figure: The figure spec.

    Returns:
        The rendered figure.

    Raises:
        RenderError: If a panel or a layer cannot be drawn. The message names the panel and the
            layer; the original exception is chained.
    """
    rc: dict[str, object] = {}  # Themes compile to rcParams here (roadmap 0.4).
    with isolated_rc(rc):
        mpl_figure = MplFigure(
            figsize=_size_in_inches(figure._size, figure._dpi),
            dpi=figure._dpi,
            layout="constrained",
        )
        if figure._title is not None:
            mpl_figure.suptitle(figure._title)
        axes = mpl_figure.add_subplot()
        _draw_panel(SINGLE_PANEL_KEY, figure._panel, axes, figure._data)
    return RenderedFigure(
        mpl_figure, MappingProxyType({SINGLE_PANEL_KEY: axes}), MappingProxyType(rc)
    )


def _size_in_inches(size: Size, dpi: float) -> tuple[float, float]:
    match size.unit:
        case "in":
            return size.width, size.height
        case "cm":
            return size.width / _CM_PER_INCH, size.height / _CM_PER_INCH
        case "px":
            return size.width / dpi, size.height / dpi


def _first_data(*sources: DataSource | None) -> DataSource | None:
    """Return the first source that is set, given from the innermost scope outwards.

    Compares with ``None``: a table without rows has length 0, so it is falsy, and some tables
    have no length at all.
    """
    return next((source for source in sources if source is not None), None)


def _draw_panel(
    key: str, panel: Panel[Cartesian], axes: Axes, figure_data: DataSource | None
) -> None:
    for position, layer in enumerate(panel._layers, 1):
        data = _first_data(layer._data, panel._data, figure_data)
        try:
            draw(layer, axes, DrawContext(panel_key=key, layer=position, data=data))
        except Exception as error:
            msg = f"Panel {key!r}, layer {position} ({type(layer).__name__}): {error}"
            raise RenderError(msg) from error
    # After drawing: some marks set limits themselves, and explicit settings must win.
    if panel._title is not None:
        axes.set_title(panel._title)
    _apply_axis(panel._x, axes, "x")
    _apply_axis(panel._y, axes, "y")


def _apply_axis(axis: Axis, axes: Axes, which: str) -> None:
    if axis._label is not None:
        (axes.set_xlabel if which == "x" else axes.set_ylabel)(axis._label)
    low, high = axis._limits
    if low is None and high is None:
        return
    if which == "x":
        axes.set_xlim(left=low, right=high)
    else:
        axes.set_ylim(bottom=low, top=high)
