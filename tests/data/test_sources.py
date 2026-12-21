"""Data adapters: each table type is recognised and returns its own column objects."""

import datetime as dt
import subprocess
import sys
from collections.abc import Sequence

import numpy as np
import pandas as pd
import polars as pl
import pytest
import xarray as xr

from figwright import DataSource
from figwright.data.sources import as_source

TIME = [1.0, 2.0, 3.0]
VALUE = [4.0, 5.0, 6.0]


class Table:
    """A user's own `DataSource`."""

    def column(self, name: str) -> object:
        return TIME

    def has(self, name: str) -> bool:
        return name == "time"

    def names(self) -> Sequence[str]:
        return ["time"]

    def __len__(self) -> int:
        return 3


class Lookup:
    """Indexed by name only, like the objects matplotlib's own ``data=`` accepts."""

    def __getitem__(self, name: str) -> list[float]:
        if name != "time":
            raise KeyError(name)
        return TIME


def adapter_name(data: object) -> str:
    return type(as_source("Line", data)).__name__


# --- recognition ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("data", "adapter"),
    [
        (pd.DataFrame({"time": TIME}), "_PandasSource"),
        (pl.DataFrame({"time": TIME}), "_PolarsSource"),
        ({"time": TIME}, "_MappingSource"),
        (np.array([(1.0,)], dtype=[("time", "f8")]), "_StructuredArraySource"),
        (np.rec.array([(1.0,)], dtype=[("time", "f8")]), "_StructuredArraySource"),
        (xr.Dataset({"time": ("row", TIME)}), "_XarraySource"),
        (Lookup(), "_IndexedSource"),
    ],
)
def test_each_table_type_gets_its_adapter(data: object, adapter: str) -> None:
    assert adapter_name(data) == adapter


def test_a_user_data_source_is_used_as_it_is() -> None:
    table = Table()
    assert as_source("Line", table) is table


@pytest.mark.parametrize(
    "data",
    [
        pd.DataFrame({"time": TIME}),
        pl.DataFrame({"time": TIME}),
        {"time": TIME},
        np.array([(1.0,), (2.0,), (3.0,)], dtype=[("time", "f8")]),
        xr.Dataset({"time": ("row", TIME)}),
        Lookup(),
    ],
)
def test_every_adapter_is_a_data_source(data: object) -> None:
    source = as_source("Line", data)
    assert isinstance(source, DataSource)
    assert source.has("time")
    assert not source.has("missing")


# --- columns are the table's own objects ---------------------------------------------------------


def test_pandas_columns_are_series_with_index_and_categories() -> None:
    frame = pd.DataFrame(
        {"kind": pd.Categorical(["b", "a"], categories=["b", "a"], ordered=True)},
        index=[10, 20],
    )
    column = as_source("Line", frame).column("kind")
    assert isinstance(column, pd.Series)
    assert list(column.index) == [10, 20]
    assert list(column.cat.categories) == ["b", "a"]


@pytest.mark.parametrize(
    "series",
    [
        pl.Series([dt.datetime(2026, 1, d) for d in (1, 2, 3)]),
        pl.Series([dt.date(2026, 1, d) for d in (1, 2, 3)]),
        pl.Series(["b", "a", "c"], dtype=pl.Categorical),
        pl.Series(["b", "a", "c"], dtype=pl.Enum(["c", "b", "a"])),
        pl.Series([1.0, None, 3.0]),
    ],
    ids=["datetime", "date", "categorical", "enum", "nulls"],
)
def test_polars_columns_are_returned_unconverted(series: pl.Series) -> None:
    """ADR 0022: the polars adapter keeps the Series, dtype included."""
    column = as_source("Line", pl.DataFrame({"x": series})).column("x")
    assert isinstance(column, pl.Series)
    assert column.dtype == series.dtype
    assert column.equals(series)


def test_mapping_columns_are_the_same_objects() -> None:
    assert as_source("Line", {"time": TIME}).column("time") is TIME


def test_structured_array_columns_are_views_not_copies() -> None:
    array = np.array([(1.0, 4.0), (2.0, 5.0)], dtype=[("time", "f8"), ("value", "f8")])
    column = as_source("Line", array).column("time")
    assert isinstance(column, np.ndarray)
    assert np.shares_memory(column, array)


def test_xarray_columns_are_data_variables_and_coordinates() -> None:
    dataset = xr.Dataset({"value": ("time", VALUE)}, coords={"time": TIME})
    source = as_source("Line", dataset)
    assert isinstance(source.column("value"), xr.DataArray)
    assert isinstance(source.column("time"), xr.DataArray)
    assert list(source.names()) == ["value", "time"]


def test_indexed_objects_are_read_by_name() -> None:
    assert as_source("Line", Lookup()).column("time") is TIME


# --- names and lengths ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "data",
    [
        pd.DataFrame({"time": TIME, "value": VALUE}),
        pl.DataFrame({"time": TIME, "value": VALUE}),
        {"time": TIME, "value": VALUE},
        np.array(list(zip(TIME, VALUE, strict=True)), dtype=[("time", "f8"), ("value", "f8")]),
        xr.Dataset({"time": ("row", TIME), "value": ("row", VALUE)}),
    ],
)
def test_names_in_table_order_and_row_count(data: object) -> None:
    source = as_source("Line", data)
    assert list(source.names()) == ["time", "value"]
    assert len(source) == 3


def test_non_string_pandas_column_names_are_listed_as_strings() -> None:
    assert list(as_source("Line", pd.DataFrame({0: TIME, 1: VALUE})).names()) == ["0", "1"]


def test_an_empty_mapping_has_no_rows() -> None:
    source = as_source("Line", {})
    assert (len(source), list(source.names())) == (0, [])


def test_an_indexed_object_without_keys_lists_no_names_and_has_no_length() -> None:
    source = as_source("Line", Lookup())
    assert list(source.names()) == []
    with pytest.raises(TypeError, match=r"The data \(Lookup\) has no length\."):
        len(source)


def test_a_multi_dimensional_dataset_has_no_single_row_count() -> None:
    dataset = xr.Dataset({"grid": (("row", "col"), np.zeros((2, 3)))})
    with pytest.raises(TypeError, match=r"with 2 dimensions has no single row count"):
        len(as_source("Line", dataset))


def test_duplicate_pandas_column_names_are_an_error() -> None:
    frame = pd.DataFrame([[1, 2]], columns=["time", "time"])
    with pytest.raises(ValueError, match=r"'time' selects 2 columns, not one"):
        as_source("Line", frame).column("time")


# --- not a table ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("data", "hint"),
    [
        (
            pl.DataFrame({"time": TIME}).lazy(),
            r"must be collected first: pass data=frame\.collect\(\)",
        ),
        (pd.Series(TIME), r"It is a single column"),
        (pl.Series(TIME), r"It is a single column"),
        (xr.DataArray(TIME), r"It is a single column"),
        (TIME, r"Values go in the channels"),
        (np.array(TIME), r"Values go in the channels"),
        ("time", r"Values go in the channels"),
        (3, r"Pass a pandas or polars DataFrame"),
    ],
    ids=["lazyframe", "pandas_series", "polars_series", "dataarray", "list", "array", "str", "int"],
)
def test_non_tables_are_rejected_with_a_hint(data: object, hint: str) -> None:
    with pytest.raises(TypeError, match=rf"^Line\(data=<\w+>\) is not a table .*{hint}"):
        as_source("Line", data)


# --- optional libraries --------------------------------------------------------------------------


def test_recognising_tables_never_imports_optional_libraries() -> None:
    code = """
import sys
from figwright.data.sources import as_source
as_source("Line", {"time": [1, 2]})
as_source("Line", type("Lookup", (), {"__getitem__": lambda self, key: [1]})())
loaded = {"pandas", "polars", "xarray", "numpy"} & set(sys.modules)
sys.exit(f"imported {sorted(loaded)}" if loaded else 0)
"""
    result = subprocess.run(
        [sys.executable, "-c", code], check=False, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
