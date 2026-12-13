"""Where column references are looked up. This module never imports matplotlib."""

from collections.abc import Sequence
from typing import Protocol, runtime_checkable

__all__ = ["DataSource"]


@runtime_checkable
class DataSource(Protocol):
    """A table of named columns, such as a data frame.

    figwright wraps pandas and polars data frames, mappings and other tables in adapters with this
    interface (ADR 0021). Implement it to plot from a table type figwright does not know.

    ``column`` returns the column as the table's own object, unconverted, so matplotlib's unit
    handling (dates, categories, units) applies to it.

    Example:
        ```python
        class Table:
            def __init__(self, columns: dict[str, list[float]]) -> None:
                self._columns = columns

            def column(self, name: str) -> object:
                return self._columns[name]

            def has(self, name: str) -> bool:
                return name in self._columns

            def names(self) -> Sequence[str]:
                return list(self._columns)

            def __len__(self) -> int:
                return len(next(iter(self._columns.values()), []))
        ```
    """

    def column(self, name: str) -> object:
        """Return the column ``name`` as the table's own object, unconverted.

        Only called for names where :meth:`has` is true.
        """
        ...

    def has(self, name: str) -> bool:
        """Return whether the table has a column ``name``."""
        ...

    def names(self) -> Sequence[str]:
        """Return the column names, in the table's order; used in error messages."""
        ...

    def __len__(self) -> int:
        """Return the number of rows."""
        ...
