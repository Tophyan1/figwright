"""Style value types and the shared groups of style keywords (ADR 0018).

Names are figwright's full names; `render/translate.py` maps them to matplotlib's.
"""

from typing import Literal, TypedDict, get_args

__all__ = [
    "CAP_STYLES",
    "JOIN_STYLES",
    "LINE_STYLES",
    "MARKER_SHAPES",
    "RGB",
    "RGBA",
    "CapStyle",
    "Color",
    "EdgeOptions",
    "JoinStyle",
    "LineStyle",
    "MarkerShape",
    "StrokeOptions",
]

type RGB = tuple[float, float, float]
"""Red, green and blue, each from 0 to 1."""

type RGBA = tuple[float, float, float, float]
"""Red, green, blue and alpha, each from 0 to 1."""

type Color = str | RGB | RGBA
"""One colour: a name (``"steelblue"``), a hex string (``"#4682b4"``) or an RGB(A) tuple."""

type LineStyle = Literal["solid", "dashed", "dotted", "dashdot", "none"]
"""The dash pattern of a line."""

type CapStyle = Literal["butt", "round", "projecting"]
"""How the ends of a line are drawn."""

type JoinStyle = Literal["miter", "round", "bevel"]
"""How the corners of a line are drawn."""

type MarkerShape = Literal[
    "circle",
    "square",
    "triangle_up",
    "triangle_down",
    "triangle_left",
    "triangle_right",
    "diamond",
    "thin_diamond",
    "plus",
    "cross",
    "star",
    "hexagon",
    "pentagon",
    "octagon",
    "point",
    "pixel",
    "none",
]
"""The shape of a marker."""

LINE_STYLES: tuple[LineStyle, ...] = get_args(LineStyle.__value__)
CAP_STYLES: tuple[CapStyle, ...] = get_args(CapStyle.__value__)
JOIN_STYLES: tuple[JoinStyle, ...] = get_args(JoinStyle.__value__)
MARKER_SHAPES: tuple[MarkerShape, ...] = get_args(MarkerShape.__value__)


class StrokeOptions(TypedDict, total=False):
    """Style keywords for a stroke drawn as a line.

    Attributes:
        line_width: The width in points, zero or more.
        line_style: The dash pattern.
        cap_style: How the ends are drawn.
        join_style: How the corners are drawn.
    """

    line_width: float
    line_style: LineStyle
    cap_style: CapStyle
    join_style: JoinStyle


class EdgeOptions(TypedDict, total=False):
    """Style keywords for the outline of a marker, bar or area.

    Attributes:
        edge_color: The outline colour.
        edge_width: The outline width in points, zero or more.
    """

    edge_color: Color
    edge_width: float
