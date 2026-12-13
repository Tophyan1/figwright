"""Translation from figwright's full names to matplotlib's names and values.

This is the only place where matplotlib's abbreviations (``ls``-style codes, marker letters) appear
(hard rule: full names in the public API).
"""

import difflib
from collections.abc import Mapping
from types import MappingProxyType
from typing import Any

from matplotlib import colors as mcolors

from figwright.marks.lines import Line
from figwright.marks.points import Scatter
from figwright.spec.style import Color, LineStyle, MarkerShape

__all__ = [
    "LINE_STYLES",
    "MARKERS",
    "checked_color",
    "line_options",
    "scatter_options",
    "with_mpl_kwargs",
]

LINE_STYLES: Mapping[LineStyle, str] = MappingProxyType(
    {"solid": "-", "dashed": "--", "dotted": ":", "dashdot": "-.", "none": "None"}
)

MARKERS: Mapping[MarkerShape, str] = MappingProxyType(
    {
        "circle": "o",
        "square": "s",
        "triangle_up": "^",
        "triangle_down": "v",
        "triangle_left": "<",
        "triangle_right": ">",
        "diamond": "D",
        "thin_diamond": "d",
        "plus": "+",
        "cross": "x",
        "star": "*",
        "hexagon": "h",
        "pentagon": "p",
        "octagon": "8",
        "point": ".",
        "pixel": ",",
        "none": "None",
    }
)

_COLOR_NAMES = sorted({*mcolors.CSS4_COLORS, *mcolors.BASE_COLORS, *mcolors.TABLEAU_COLORS})


def checked_color(owner: str, name: str, value: Color) -> Color:
    """Return ``value`` if matplotlib accepts it as a colour (ADR 0013).

    Args:
        owner: The mark, as it appears in messages, for example ``"Line"``.
        name: The parameter name, for example ``"color"``.
        value: The colour, as stored in the mark.

    Returns:
        The colour, unchanged.

    Raises:
        ValueError: If matplotlib does not accept it, with the closest colour name if there is one.
    """
    if mcolors.is_color_like(value):
        return value
    hint = ""
    if isinstance(value, str):
        close = difflib.get_close_matches(value.lower(), _COLOR_NAMES, n=1)
        if close:
            hint = f" Did you mean {close[0]!r}?"
    msg = f"{owner}({name}={value!r}) is not a colour.{hint}"
    raise ValueError(msg)


def line_options(line: Line) -> dict[str, object]:
    """Return the keyword arguments for ``Axes.plot`` that a `Line` sets.

    Options the line leaves unset are left out, so matplotlib's defaults apply.

    Args:
        line: The line.

    Returns:
        matplotlib keyword arguments, without ``mpl_kwargs``.
    """
    options: dict[str, object] = {}
    if line._color is not None:
        options["color"] = checked_color("Line", "color", line._color)
    if line._opacity is not None:
        options["alpha"] = line._opacity
    if line._line_width is not None:
        options["linewidth"] = line._line_width
    if line._line_style is not None:
        options["linestyle"] = LINE_STYLES[line._line_style]
    if line._cap_style is not None:
        options["solid_capstyle"] = options["dash_capstyle"] = line._cap_style
    if line._join_style is not None:
        options["solid_joinstyle"] = options["dash_joinstyle"] = line._join_style
    _add_common(options, line)
    return options


def scatter_options(scatter: Scatter) -> dict[str, object]:
    """Return the keyword arguments for ``Axes.scatter`` that a `Scatter` sets.

    ``size`` is already an area in points², as matplotlib's ``s`` (ADR 0019). The marker colour
    goes to ``facecolors``; with no ``edge_color`` the outline follows matplotlib's default.

    Args:
        scatter: The scatter mark.

    Returns:
        matplotlib keyword arguments, without ``mpl_kwargs``.
    """
    options: dict[str, object] = {}
    if scatter._color is not None:
        options["facecolors"] = checked_color("Scatter", "color", scatter._color)
    if scatter._size is not None:
        options["s"] = scatter._size
    if scatter._opacity is not None:
        options["alpha"] = scatter._opacity
    if scatter._marker is not None:
        options["marker"] = MARKERS[scatter._marker]
    if scatter._edge_color is not None:
        options["edgecolors"] = checked_color("Scatter", "edge_color", scatter._edge_color)
    if scatter._edge_width is not None:
        options["linewidths"] = scatter._edge_width
    _add_common(options, scatter)
    return options


def with_mpl_kwargs(
    options: Mapping[str, object], mpl_kwargs: Mapping[str, object]
) -> dict[str, Any]:
    """Return ``options`` updated with a mark's ``mpl_kwargs``, which win on conflicts.

    Args:
        options: The keyword arguments figwright derived from the mark.
        mpl_kwargs: The mark's last-resort matplotlib keyword arguments.

    Returns:
        A new dict, typed ``Any`` because it is unpacked into a matplotlib call whose keyword
        types figwright does not track one by one.
    """
    return {**options, **mpl_kwargs}


def _add_common(options: dict[str, object], mark: Line | Scatter) -> None:
    if mark._label is not None:
        options["label"] = mark._label
    if mark._z_order is not None:
        options["zorder"] = mark._z_order
