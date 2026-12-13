"""Spike specs: a data-holding mark (eq=False) and config specs (value equality)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Literal, Protocol, Self, TypedDict, Unpack

from spec_base import Spec, check_keywords


class ArrayLike(Protocol):
    """Anything with a length and indexing; stands in for the real Channel type."""

    def __len__(self) -> int: ...
    def __getitem__(self, key: Any, /) -> Any: ...


type Channel = ArrayLike | Sequence[float] | str
type LineStyle = Literal["solid", "dashed", "dotted", "dashdot", "none"]


class StrokeOptions(TypedDict, total=False):
    """Flat prefixed stroke keywords."""

    line_color: str
    line_width: float
    line_style: LineStyle


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Line(Spec):
    """A line through x and y. Holds data, so equality is identity."""

    _x: Channel
    _y: Channel
    _label: str | None
    _line_color: str | None
    _line_width: float | None
    _line_style: LineStyle | None
    _mpl_kwargs: Mapping[str, Any]

    def __init__(
        self,
        x: Channel,
        y: Channel,
        *,
        label: str | None = None,
        mpl_kwargs: Mapping[str, Any] | None = None,
        **stroke: Unpack[StrokeOptions],
    ) -> None:
        """Create a line."""
        check_keywords("Line()", stroke, StrokeOptions.__optional_keys__)
        self._init(
            _x=x,
            _y=y,
            _label=label,
            _line_color=stroke.get("line_color"),
            _line_width=stroke.get("line_width"),
            _line_style=stroke.get("line_style"),
            _mpl_kwargs=MappingProxyType(dict(mpl_kwargs or {})),
        )

    def label(self, text: str | None) -> Self:
        """Return a copy with a new legend label."""
        return self._evolve(_label=text)

    def line_color(self, color: str) -> Self:
        """Return a copy with a new line colour."""
        return self._evolve(_line_color=color)


@dataclass(frozen=True, slots=True, kw_only=True)
class Axis(Spec):
    """Pure config: value equality and hashable."""

    _label: str | None
    _limits: tuple[float | None, float | None]

    def __init__(self, *, label: str | None = None, limits: tuple[float | None, float | None] = (None, None)) -> None:
        """Create an axis."""
        self._init(_label=label, _limits=limits)

    def label(self, text: str | None) -> Self:
        """Return a copy with a new label."""
        return self._evolve(_label=text)

    def limits(self, low: float | None = None, high: float | None = None) -> Self:
        """Return a copy with new limits."""
        return self._evolve(_limits=(low, high))


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Panel(Spec):
    """Field and builder share a public name ('title', 'layers'), the collision ADR 0011 is about."""

    _title: str | None
    _layers: tuple[Line, ...]
    _x: Axis

    def __init__(self, *, title: str | None = None) -> None:
        """Create an empty panel."""
        self._init(_title=title, _layers=(), _x=Axis())

    def title(self, text: str | None) -> Self:
        """Return a copy with a new title."""
        return self._evolve(_title=text)

    def add(self, *layers: Line) -> Self:
        """Return a copy with layers appended."""
        return self._evolve(_layers=self._layers + layers)

    def x_label(self, text: str) -> Self:
        """Return a copy whose x axis has a new label."""
        return self._evolve(_x=self._x.label(text))
