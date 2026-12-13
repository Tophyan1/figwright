"""Types for the data a mark's channels take, and references to columns."""

from dataclasses import dataclass
from typing import Any, Protocol

from figwright.spec.base import Spec

__all__ = ["ArrayLike", "Channel", "ColumnRef", "col"]


class ArrayLike(Protocol):
    """Anything with a length and indexing.

    Lists, tuples, NumPy and masked arrays, pandas and polars Series, xarray DataArrays, pint
    quantities and sequences of dates all qualify. figwright stores the object as given and passes
    it to matplotlib unchanged, so matplotlib's unit handling (dates, categories, units) applies.
    """

    def __len__(self) -> int:
        """Return the number of values."""
        ...

    def __getitem__(self, key: Any, /) -> Any:
        """Return one value or a slice."""
        ...


@dataclass(frozen=True, slots=True, kw_only=True)
class ColumnRef(Spec):
    """A reference to a column of the data in scope, created with :func:`col`.

    Two references to the same name are equal. The column is looked up when the figure is
    rendered; the reference itself holds no data.
    """

    _name: str

    def __init__(self, name: str) -> None:
        """Create a reference to the column ``name``; :func:`col` is the usual spelling.

        Args:
            name: The column name.

        Raises:
            TypeError: If ``name`` is not a string.
            ValueError: If ``name`` is empty.
        """
        if not isinstance(name, str):
            msg = f"col({name!r}): a column name must be a string."
            raise TypeError(msg)
        if not name:
            msg = "col(''): a column name cannot be empty."
            raise ValueError(msg)
        self._init(_name=name)

    def __repr__(self) -> str:
        """Return the reference as it is written, for example ``col('price')``."""
        return f"col({self._name!r})"


def col(name: str) -> ColumnRef:
    """Refer to a column of the data in scope.

    In a position channel such as ``x``, ``col("price")`` and the bare string ``"price"`` mean the
    same. In an aesthetic such as ``color``, a bare string is a constant (``"steelblue"``), so
    mapping a column needs ``col()`` (ADR 0013).

    Example:
        ```python
        Scatter("weight", "height", color=col("species"))
        ```

    Args:
        name: The column name.

    Returns:
        The reference.

    Raises:
        TypeError: If ``name`` is not a string.
        ValueError: If ``name`` is empty.
    """
    return ColumnRef(name)


type Channel = ArrayLike | ColumnRef | str
"""The values of a positional channel such as ``x`` or ``y``: values, ``col("name")`` or a
column name."""
