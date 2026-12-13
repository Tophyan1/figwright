"""A typed, immutable, declarative plotting API on top of matplotlib.

This module only re-exports the public API.
"""

from figwright.errors import RenderError
from figwright.marks.lines import Line
from figwright.marks.points import Scatter
from figwright.spec.axis import Axis, Limits
from figwright.spec.figure import Figure, Size
from figwright.spec.panel import Panel

__all__ = ["Axis", "Figure", "Limits", "Line", "Panel", "RenderError", "Scatter", "Size"]
