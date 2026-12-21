"""Where column references are looked up: the `DataSource` protocol and its adapters.

Adapters return each column as the table's own object, unconverted (ADR 0005, ADR 0022). Optional
libraries (pandas, polars, NumPy, xarray) are recognised through ``sys.modules`` and never imported
here: if the user has a pandas DataFrame, pandas is already imported. This module never imports
matplotlib.
"""

import sys
from collections.abc import Mapping, Sequence, Sized
from typing import TYPE_CHECKING, Protocol, runtime_checkable

from typing_extensions import TypeIs

if TYPE_CHECKING:
    import numpy as np
    import pandas as pd
    import polars as pl
    import xarray as xr

__all__ = ["DataLike", "DataSource", "as_source"]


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


class _Indexable(Protocol):
    def __getitem__(self, key: str, /) -> object: ...


type DataLike = DataSource | _Indexable
"""A table for ``data=``: a pandas or polars DataFrame, a mapping of column names to values, a NumPy
structured array, an xarray Dataset, a `DataSource`, or anything else indexed by column name."""


def as_source(owner: str, data: object) -> DataSource:
    """Wrap a table in the adapter for its type.

    Tables are recognised in this order (``docs/ARCHITECTURE.md`` §4.2):

    1. Objects that implement `DataSource` themselves, used as they are.
    2. pandas DataFrames.
    3. polars DataFrames.
    4. xarray Datasets: data variables and coordinates. They come before mappings because a
       Dataset is also a mapping of its data variables alone.
    5. Mappings from column names to values, such as a ``dict``.
    6. NumPy structured and record arrays.
    7. Anything else indexed by column name, such as ``data["price"]`` (matplotlib's own ``data=``
       contract).

    Args:
        owner: How the caller appears in messages, for example ``"Line"``.
        data: The table.

    Returns:
        A data source over ``data``. The table is held by reference, never copied.

    Raises:
        TypeError: If ``data`` is not a table, with a hint for common mistakes.
    """
    source: DataSource
    if isinstance(data, DataSource):
        source = data
    elif _is_pandas_frame(data):
        source = _PandasSource(data)
    elif _is_polars_frame(data):
        source = _PolarsSource(data)
    elif _is_xarray_dataset(data):
        # Before mappings: a Dataset is a Mapping of its data variables, without its coordinates.
        source = _XarraySource(data)
    elif isinstance(data, Mapping):
        source = _MappingSource(data)
    elif _is_structured_array(data):
        source = _StructuredArraySource(data)
    else:
        hint = _non_table_hint(data)
        if hint is not None or not _is_indexable(data):
            raise TypeError(_not_a_table(owner, data, hint or ""))
        source = _IndexedSource(data)
    return source


def _optional_type(module: str, name: str) -> type | None:
    """Return ``module.name`` if the user has already imported ``module``, else ``None``."""
    loaded = sys.modules.get(module)
    found = getattr(loaded, name, None)
    return found if isinstance(found, type) else None


def _is_optional(data: object, module: str, name: str) -> bool:
    found = _optional_type(module, name)
    return found is not None and isinstance(data, found)


def _is_pandas_frame(data: object) -> "TypeIs[pd.DataFrame]":
    return _is_optional(data, "pandas", "DataFrame")


def _is_polars_frame(data: object) -> "TypeIs[pl.DataFrame]":
    return _is_optional(data, "polars", "DataFrame")


def _is_structured_array(data: object) -> "TypeIs[np.ndarray]":
    dtype = getattr(data, "dtype", None)
    return _is_optional(data, "numpy", "ndarray") and getattr(dtype, "names", None) is not None


def _is_xarray_dataset(data: object) -> "TypeIs[xr.Dataset]":
    return _is_optional(data, "xarray", "Dataset")


def _is_indexable(data: object) -> TypeIs[_Indexable]:
    return hasattr(data, "__getitem__")


_COLUMN_TYPES = (
    ("pandas", "Series"),
    ("pandas", "Index"),
    ("polars", "Series"),
    ("xarray", "DataArray"),
)


def _non_table_hint(data: object) -> str | None:
    """Return a hint if ``data`` is a known kind of non-table, else ``None``."""
    kind = type(data)
    if kind.__name__ == "LazyFrame" and kind.__module__.startswith("polars"):
        return " A polars LazyFrame must be collected first: pass data=frame.collect()."
    if any(_is_optional(data, module, name) for module, name in _COLUMN_TYPES):
        return " It is a single column: pass it as a channel instead, for example x=values."
    if isinstance(data, (str, bytes, list, tuple, range)) or _is_optional(data, "numpy", "ndarray"):
        return " Values go in the channels, for example x=values; data= takes a table."
    return None


def _not_a_table(owner: str, data: object, hint: str) -> str:
    return (
        f"{owner}(data=<{type(data).__name__}>) is not a table figwright can read.{hint} Pass a "
        f"pandas or polars DataFrame, a mapping of column names to values, a NumPy structured "
        f"array, an xarray Dataset, or an object that implements figwright.DataSource."
    )


class _PandasSource:
    """A pandas DataFrame. Columns are Series, so the index and categorical dtypes survive."""

    __slots__ = ("_frame",)

    def __init__(self, frame: "pd.DataFrame") -> None:
        self._frame = frame

    def column(self, name: str) -> object:
        selected = self._frame[name]
        if selected.ndim != 1:
            msg = (
                f"The data's {name!r} selects {selected.shape[1]} columns, not one. Give each "
                f"column a unique, single-level name."
            )
            raise ValueError(msg)
        return selected

    def has(self, name: str) -> bool:
        return name in self._frame.columns

    def names(self) -> Sequence[str]:
        # pandas allows any hashable as a column name; messages need strings.
        return list(map(str, self._frame.columns))

    def __len__(self) -> int:
        return len(self._frame)


class _PolarsSource:
    """A polars DataFrame. Columns are returned as polars Series, unconverted (ADR 0022)."""

    __slots__ = ("_frame",)

    def __init__(self, frame: "pl.DataFrame") -> None:
        self._frame = frame

    def column(self, name: str) -> object:
        return self._frame.get_column(name)

    def has(self, name: str) -> bool:
        return name in self._frame.columns

    def names(self) -> Sequence[str]:
        return self._frame.columns

    def __len__(self) -> int:
        return self._frame.height


class _MappingSource:
    """A mapping from column names to values, such as a ``dict`` of lists or arrays."""

    __slots__ = ("_mapping",)

    def __init__(self, mapping: Mapping[object, object]) -> None:
        self._mapping = mapping

    def column(self, name: str) -> object:
        return self._mapping[name]

    def has(self, name: str) -> bool:
        return name in self._mapping

    def names(self) -> Sequence[str]:
        return [str(name) for name in self._mapping]

    def __len__(self) -> int:
        """Return the length of the first column, or 0 without columns."""
        for values in self._mapping.values():
            return len(values) if isinstance(values, Sized) else 1
        return 0


class _StructuredArraySource:
    """A NumPy structured or record array. Columns are views of the array, not copies."""

    __slots__ = ("_array",)

    def __init__(self, array: "np.ndarray") -> None:
        self._array = array

    def column(self, name: str) -> object:
        return self._array[name]

    def has(self, name: str) -> bool:
        return name in self.names()

    def names(self) -> Sequence[str]:
        return self._array.dtype.names or ()

    def __len__(self) -> int:
        return len(self._array)


class _XarraySource:
    """An xarray Dataset. Columns are its data variables and coordinates, as DataArrays."""

    __slots__ = ("_dataset",)

    def __init__(self, dataset: "xr.Dataset") -> None:
        self._dataset = dataset

    def column(self, name: str) -> object:
        return self._dataset[name]

    def has(self, name: str) -> bool:
        return name in self._dataset.variables

    def names(self) -> Sequence[str]:
        return [str(name) for name in self._dataset.variables]

    def __len__(self) -> int:
        """Return the size of the dataset's only dimension.

        Raises:
            TypeError: If the dataset has more than one dimension, so it has no single row count.
        """
        sizes = list(self._dataset.sizes.values())
        if len(sizes) != 1:
            msg = f"An xarray Dataset with {len(sizes)} dimensions has no single row count."
            raise TypeError(msg)
        return sizes[0]


class _IndexedSource:
    """Anything indexed by column name, as matplotlib's ``data=`` takes it."""

    __slots__ = ("_data",)

    def __init__(self, data: _Indexable) -> None:
        self._data = data

    def column(self, name: str) -> object:
        return self._data[name]

    def has(self, name: str) -> bool:
        try:
            self.column(name)
        except (KeyError, IndexError, TypeError, ValueError):
            return False
        return True

    def names(self) -> Sequence[str]:
        keys = getattr(self._data, "keys", None)
        return [str(name) for name in keys()] if callable(keys) else []

    def __len__(self) -> int:
        """Return the table's length.

        Raises:
            TypeError: If the table has no length.
        """
        if not isinstance(self._data, Sized):
            msg = f"The data ({type(self._data).__name__}) has no length."
            raise TypeError(msg)
        return len(self._data)
