"""Point marks."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Unpack

from figwright.data.refs import Channel
from figwright.data.sources import DataLike
from figwright.marks.base import Mark, check_color
from figwright.spec.base import check_choice, check_keywords, check_number
from figwright.spec.projection import Cartesian, Polar
from figwright.spec.style import MARKER_SHAPES, Color, EdgeOptions, MarkerShape

__all__ = ["Scatter"]


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Scatter(Mark[Cartesian | Polar]):
    """A marker at each point ``(x[i], y[i])``.

    ``x`` and ``y`` are stored as given and passed to matplotlib unchanged, so dates, categories
    and unit-aware values work as they do in matplotlib.

    Example:
        ```python
        Scatter(x, y, color="crimson", size=50, marker="diamond", edge_color="black")
        ```
    """

    _x: Channel
    _y: Channel
    _color: Color | None
    _size: float | None
    _opacity: float | None
    _marker: MarkerShape | None
    _edge_color: Color | None
    _edge_width: float | None

    def __init__(
        self,
        x: Channel,
        y: Channel,
        *,
        color: Color | None = None,
        size: float | None = None,
        opacity: float | None = None,
        marker: MarkerShape | None = None,
        label: str | None = None,
        z_order: float | None = None,
        data: DataLike | None = None,
        mpl_kwargs: Mapping[str, object] | None = None,
        **edge: Unpack[EdgeOptions],
    ) -> None:
        """Create a scatter plot.

        Args:
            x: The x values, or a column: ``"name"`` or ``col("name")``.
            y: The y values, as many as ``x``, or a column.
            color: The marker colour; ``None`` takes the next colour of the theme's cycle.
            size: The marker area in points², as matplotlib's ``scatter(s=...)`` (ADR 0019).
            opacity: From 0 (transparent) to 1 (opaque).
            marker: The marker shape; ``None`` uses the theme's default.
            label: The legend label, or ``None`` to leave the markers out of the legend.
            z_order: Marks with a higher value are drawn on top.
            data: The table that columns are read from, such as a DataFrame; ``None`` uses the
                panel's data, or else the figure's.
            mpl_kwargs: Extra keyword arguments for matplotlib's ``Axes.scatter``, applied last.
            **edge: ``edge_color`` and ``edge_width`` for the marker outlines.

        Raises:
            TypeError: On an unknown keyword or a value of the wrong kind, or if ``data`` is not a
                table.
            ValueError: On a value out of range or not among the valid names.
        """
        check_keywords("Scatter()", edge, EdgeOptions.__optional_keys__)
        check_color("Scatter", "color", color)
        if size is not None:
            check_number("Scatter", "size", size, minimum=0)
        if opacity is not None:
            check_number("Scatter", "opacity", opacity, minimum=0, maximum=1)
        if marker is not None:
            check_choice("Scatter", "marker", marker, MARKER_SHAPES)
        edge_color = edge.get("edge_color")
        check_color("Scatter", "edge_color", edge_color)
        edge_width = edge.get("edge_width")
        if edge_width is not None:
            check_number("Scatter", "edge_width", edge_width, minimum=0)
        self._init(
            **Mark._common_fields("Scatter", label, z_order, data, mpl_kwargs),
            _x=x,
            _y=y,
            _color=color,
            _size=size,
            _opacity=opacity,
            _marker=marker,
            _edge_color=edge_color,
            _edge_width=edge_width,
        )
