"""Spike for ADR 0013: classify aesthetic values as constant or mapped, without matplotlib or conversion.

Rule under test: a bare string for an aesthetic is always a constant; mapping needs col() or an
array. A bare string in a positional channel is a column name and needs data in scope.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal, Protocol

type RGB = tuple[float, float, float]
type RGBA = tuple[float, float, float, float]
type Color = str | RGB | RGBA


@dataclass(frozen=True, slots=True)
class ColumnRef:
    """An explicit reference to a column of the data in scope."""

    name: str


def col(name: str) -> ColumnRef:
    """Refer to a column of the data in scope."""
    return ColumnRef(name)


class ArrayLike(Protocol):
    """Anything with a length and indexing."""

    def __len__(self) -> int: ...
    def __getitem__(self, key: Any, /) -> Any: ...


type ColorInput = Color | ColumnRef | ArrayLike


@dataclass(frozen=True, slots=True)
class Constant:
    """One value for the whole mark."""

    value: Color


@dataclass(frozen=True, slots=True)
class Mapped:
    """Values mapped through a scale. `values` is the user's object, untouched."""

    values: object
    kind: Literal["categorical", "numeric"]
    source: str  # "col('species')" or "array"; used in error messages and legend titles


def columns_of(data: object) -> list[str]:
    """Column names of a pandas or polars DataFrame or a mapping."""
    names = getattr(data, "columns", None)
    if names is not None:
        return [str(n) for n in names]
    if isinstance(data, Mapping):
        return [str(k) for k in data]
    msg = f"unsupported data source {type(data).__name__}"
    raise TypeError(msg)


def lookup(data: Any, name: str) -> object:
    """Return a column object as stored by the source (no conversion)."""
    return data[name]


def kind_of(values: object) -> Literal["categorical", "numeric"]:
    """Decide the scale kind from metadata, never by converting the values."""
    dtype = getattr(values, "dtype", None)
    if dtype is not None:
        if getattr(dtype, "kind", None) in ("O", "U", "S", "b"):  # numpy; pandas category is "O"
            return "categorical"
        text = str(dtype).lower()
        if any(k in text for k in ("category", "categorical", "enum", "object", "str", "bool")):
            return "categorical"
        return "numeric"
    if isinstance(values, Sequence) and values and all(isinstance(v, str) for v in values):
        return "categorical"
    return "numeric"


class AestheticError(TypeError):
    """An aesthetic or channel value that cannot be used."""


def resolve_color(mark: str, value: ColorInput, data: object | None) -> Constant | Mapped:
    """Classify `color=`; the spec layer does this without matplotlib."""
    if isinstance(value, str):
        return Constant(value)
    if isinstance(value, tuple) and len(value) in (3, 4) and all(isinstance(v, int | float) for v in value):
        return Constant(value)  # an RGB(A) tuple is a colour, not three data values
    if isinstance(value, ColumnRef):
        if data is None:
            msg = (
                f"{mark}(color=col({value.name!r})): no data in scope. Pass data= to the mark, "
                "its panel or the figure, or pass the values as an array."
            )
            raise AestheticError(msg)
        names = columns_of(data)
        if value.name not in names:
            msg = f"{mark}(color=col({value.name!r})): no column {value.name!r}. Available columns: {', '.join(names)}."
            raise AestheticError(msg)
        column = lookup(data, value.name)
        return Mapped(column, kind_of(column), f"col({value.name!r})")
    return Mapped(value, kind_of(value), "array")


def validate_constant_color(mark: str, constant: Constant, data: object | None) -> None:
    """Render-time check (matplotlib allowed here): a constant string must be a colour."""
    from matplotlib.colors import is_color_like

    if is_color_like(constant.value):
        return
    hint = ""
    if isinstance(constant.value, str) and data is not None and constant.value in columns_of(data):
        hint = f" There is a column {constant.value!r}: to colour by it, use color=col({constant.value!r})."
    msg = f"{mark}(color={constant.value!r}) is not a colour.{hint}"
    raise AestheticError(msg)


def resolve_position(mark: str, channel: str, value: str | ColumnRef | ArrayLike, data: object | None) -> object:
    """Positional channels: a bare string is a column name."""
    if isinstance(value, ColumnRef):
        value = value.name
    if not isinstance(value, str):
        return value
    if data is None:
        msg = (
            f"{mark}({channel}={value!r}): a string in a position channel is a column name, but no data "
            f"is in scope. Pass data= to the mark, its panel or the figure; for a single category "
            f"value, pass a list: {channel}=[{value!r}]."
        )
        raise AestheticError(msg)
    names = columns_of(data)
    if value not in names:
        msg = f"{mark}({channel}={value!r}): no column {value!r}. Available columns: {', '.join(names)}."
        raise AestheticError(msg)
    return lookup(data, value)
