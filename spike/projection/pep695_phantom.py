"""PEP 695 Mark, phantom method fixes variance."""


from dataclasses import dataclass, replace
from typing import Generic, Self

from typing_extensions import TypeVar


class Projection:
    """Base of the projection marker types."""


class Cartesian(Projection):
    """Rectilinear 2D axes."""


class Polar(Projection):
    """Polar 2D axes."""


class ThreeD(Projection):
    """3D axes."""


P = TypeVar("P", bound=Projection, default=Cartesian)


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Mark[P_contra: Projection]:
    """A layer usable on panels of projection P_contra."""

    label: str | None = None

    def _accepts(self, projection: P_contra, /) -> None:
        """Make the variance of P_contra inferred as contravariant."""


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Line(Mark[Cartesian | Polar]):
    """2D line."""


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Image(Mark[Cartesian]):
    """Raster image."""


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Surface(Mark[ThreeD]):
    """3D surface."""


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Panel(Generic[P]):
    """A panel of projection P."""

    _layers: tuple[Mark[P], ...] = ()

    def add(self, *layers: Mark[P]) -> Self:
        """Return a copy with layers appended."""
        return replace(self, _layers=self._layers + layers)

    @staticmethod
    def polar() -> "Panel[Polar]":
        """Create a polar panel."""
        return Panel[Polar]()


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Panel3D(Panel[ThreeD]):
    """A 3D panel."""


# Positive cases.
cartesian: Panel[Cartesian] = Panel().add(Line(), Image())
polar: Panel[Polar] = Panel.polar().add(Line())
three_d: Panel3D = Panel3D().add(Surface())
chained = Panel().add(Line()).add(Image())
explicit = Panel[Cartesian]().add(Line())

# Negative cases.
Panel().add(Surface())  # expect-error
Panel.polar().add(Image())  # expect-error
Panel.polar().add(Surface())  # expect-error
Panel3D().add(Line())  # expect-error
Panel3D().add(Image())  # expect-error
Panel().add(Line(), Surface())  # expect-error
