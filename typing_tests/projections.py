"""Projection safety (ADR 0010): marks are accepted only on panels they can be drawn on."""

from dataclasses import dataclass

from figwright import Figure, Panel
from figwright.marks.base import Mark
from figwright.spec.projection import Cartesian, Polar, ThreeD


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class TwoD(Mark[Cartesian | Polar]):
    def __init__(self) -> None:
        self._init(**Mark._common_fields(type(self).__name__, None, None, None, None))


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class FlatOnly(Mark[Cartesian]):
    def __init__(self) -> None:
        self._init(**Mark._common_fields(type(self).__name__, None, None, None, None))


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Solid(Mark[ThreeD]):
    def __init__(self) -> None:
        self._init(**Mark._common_fields(type(self).__name__, None, None, None, None))


# Accepted.
cartesian: Panel[Cartesian] = Panel().add(TwoD(), FlatOnly())
default_is_cartesian: Panel = Panel().add(FlatOnly())
polar: Panel[Polar] = Panel[Polar]().add(TwoD())
three_d: Panel[ThreeD] = Panel[ThreeD]().add(Solid())
chained: Panel[Cartesian] = Panel().add(TwoD()).title("t").add(FlatOnly())
figure: Figure = Figure().add(TwoD(), FlatOnly()).panel(Panel().add(TwoD()))

# Rejected.
Panel().add(Solid())  # expect-error
Panel().add(TwoD(), Solid())  # expect-error
Panel[Polar]().add(FlatOnly())  # expect-error
Panel[Polar]().add(Solid())  # expect-error
Panel[ThreeD]().add(TwoD())  # expect-error
Figure().add(Solid())  # expect-error
Figure().panel(Panel[Polar]())  # expect-error
wrong: Panel[Polar] = Panel().add(FlatOnly())  # expect-error
