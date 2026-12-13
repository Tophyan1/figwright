"""A typed, immutable, declarative plotting API on top of matplotlib.

This module only re-exports the public API.
"""

from figwright.data.refs import ColumnRef, col
from figwright.data.sources import DataSource
from figwright.errors import ColumnNotFoundError, RenderError
from figwright.marks.lines import Line
from figwright.marks.points import Scatter
from figwright.spec.axis import Axis, Limits
from figwright.spec.figure import Figure, Size
from figwright.spec.panel import Panel

__all__ = [
    "Axis",
    "ColumnNotFoundError",
    "ColumnRef",
    "DataSource",
    "Figure",
    "Limits",
    "Line",
    "Panel",
    "RenderError",
    "Scatter",
    "Size",
    "col",
]
