"""Renderers for figwright's own marks, one module per module of `figwright.marks`.

Importing this package registers every renderer with `figwright.render.dispatch.draw`.
"""

from figwright.render.marks import lines, points

__all__ = ["lines", "points"]
