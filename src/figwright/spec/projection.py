"""Projection marker types.

Projections are types, never instantiated. They parametrize panels (``Panel[Polar]``) and marks
(``Mark[Cartesian | Polar]``), so that adding a mark to a panel it cannot be drawn on is a type
error (ADR 0010).
"""

__all__ = ["Cartesian", "Polar", "Projection", "ThreeD"]


class Projection:
    """Base class of the projection marker types."""


class Cartesian(Projection):
    """Rectilinear 2D axes. The default projection of a panel."""


class Polar(Projection):
    """Polar 2D axes."""


class ThreeD(Projection):
    """3D axes."""
