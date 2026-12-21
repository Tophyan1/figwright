"""Line marks."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Unpack

from figwright.data.refs import Channel
from figwright.data.sources import DataLike
from figwright.marks.base import Mark, check_color
from figwright.spec.base import check_choice, check_keywords, check_number
from figwright.spec.projection import Cartesian, Polar
from figwright.spec.style import (
    CAP_STYLES,
    JOIN_STYLES,
    LINE_STYLES,
    CapStyle,
    Color,
    JoinStyle,
    LineStyle,
    StrokeOptions,
)

__all__ = ["Line"]


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Line(Mark[Cartesian | Polar]):
    """A line through the points ``(x[i], y[i])``, in order.

    ``x`` and ``y`` are stored as given and passed to matplotlib unchanged, so dates, categories
    and unit-aware values work as they do in matplotlib.

    Example:
        ```python
        Line(t, y, color="steelblue", line_width=2, line_style="dashed", label="signal")
        ```
    """

    _x: Channel
    _y: Channel
    _color: Color | None
    _opacity: float | None
    _line_width: float | None
    _line_style: LineStyle | None
    _cap_style: CapStyle | None
    _join_style: JoinStyle | None

    def __init__(
        self,
        x: Channel,
        y: Channel,
        *,
        color: Color | None = None,
        opacity: float | None = None,
        label: str | None = None,
        z_order: float | None = None,
        data: DataLike | None = None,
        mpl_kwargs: Mapping[str, object] | None = None,
        **stroke: Unpack[StrokeOptions],
    ) -> None:
        """Create a line.

        Args:
            x: The x values, or a column: ``"name"`` or ``col("name")``.
            y: The y values, as many as ``x``, or a column.
            color: The line colour; ``None`` takes the next colour of the theme's cycle.
            opacity: From 0 (transparent) to 1 (opaque).
            label: The legend label, or ``None`` to leave the line out of the legend.
            z_order: Marks with a higher value are drawn on top.
            data: The table that columns are read from, such as a DataFrame; ``None`` uses the
                panel's data, or else the figure's.
            mpl_kwargs: Extra keyword arguments for matplotlib's ``Axes.plot``, applied last.
            **stroke: ``line_width``, ``line_style``, ``cap_style`` and ``join_style``.

        Raises:
            TypeError: On an unknown keyword or a value of the wrong kind, or if ``data`` is not a
                table.
            ValueError: On a value out of range or not among the valid names.
        """
        check_keywords("Line()", stroke, StrokeOptions.__optional_keys__)
        check_color("Line", "color", color)
        if opacity is not None:
            check_number("Line", "opacity", opacity, minimum=0, maximum=1)
        line_width = stroke.get("line_width")
        if line_width is not None:
            check_number("Line", "line_width", line_width, minimum=0)
        line_style = stroke.get("line_style")
        if line_style is not None:
            check_choice("Line", "line_style", line_style, LINE_STYLES)
        cap_style = stroke.get("cap_style")
        if cap_style is not None:
            check_choice("Line", "cap_style", cap_style, CAP_STYLES)
        join_style = stroke.get("join_style")
        if join_style is not None:
            check_choice("Line", "join_style", join_style, JOIN_STYLES)
        self._init(
            **Mark._common_fields("Line", label, z_order, data, mpl_kwargs),
            _x=x,
            _y=y,
            _color=color,
            _opacity=opacity,
            _line_width=line_width,
            _line_style=line_style,
            _cap_style=cap_style,
            _join_style=join_style,
        )
