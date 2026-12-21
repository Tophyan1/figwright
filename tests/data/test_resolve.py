"""Resolving position channels against a `DataSource`. These tests never import matplotlib."""

from collections.abc import Mapping, Sequence

import pytest

from figwright import ColumnNotFoundError, ColumnRef, DataSource, col
from figwright.data.resolve import resolve_position


class Table:
    """A minimal `DataSource`, as a user would write one."""

    def __init__(self, columns: Mapping[str, object]) -> None:
        self._columns = dict(columns)

    def column(self, name: str) -> object:
        return self._columns[name]

    def has(self, name: str) -> bool:
        return name in self._columns

    def names(self) -> Sequence[str]:
        return list(self._columns)

    def __len__(self) -> int:
        return 3


TIME = [1, 2, 3]
TABLE = Table({"time": TIME, "value": [4, 5, 6]})


def test_a_user_table_is_a_data_source() -> None:
    source: DataSource = TABLE
    assert isinstance(source, DataSource)


def test_a_mapping_is_not_a_data_source_by_itself() -> None:
    assert not isinstance({"time": TIME}, DataSource)


@pytest.mark.parametrize("value", [col("time"), "time"])
def test_a_column_reference_returns_the_column_object_itself(value: ColumnRef | str) -> None:
    resolved = resolve_position("Line", "x", value, TABLE)
    assert resolved is TIME


def test_values_are_returned_unchanged_with_or_without_data() -> None:
    values = [0.5, 1.5]
    assert resolve_position("Line", "x", values, TABLE) is values
    assert resolve_position("Line", "x", values, None) is values


def test_a_reference_without_data_explains_that_columns_need_data() -> None:
    with pytest.raises(TypeError) as caught:
        resolve_position("Line", "x", col("time"), None)
    assert str(caught.value) == (
        "Line(x=col('time')) names a column, but there is no data to read it from. Pass data= to "
        "the Line, its Panel or the Figure, or pass the values instead."
    )


def test_a_bare_name_without_data_also_suggests_a_list() -> None:
    with pytest.raises(TypeError, match=r"pass a list: y=\['a'\]\.$"):
        resolve_position("Scatter", "y", "a", None)


def test_a_missing_column_suggests_the_closest_name_and_lists_the_others() -> None:
    with pytest.raises(ColumnNotFoundError) as caught:
        resolve_position("Line", "x", col("tme"), TABLE)
    assert str(caught.value) == (
        "Line(x=col('tme')): there is no column 'tme'. Did you mean 'time'? "
        "Available columns: 'time', 'value'."
    )


def test_a_missing_column_is_a_key_error() -> None:
    with pytest.raises(KeyError):
        resolve_position("Scatter", "y", "missing", TABLE)


def test_a_missing_column_without_a_close_match_lists_the_columns() -> None:
    with pytest.raises(ColumnNotFoundError) as caught:
        resolve_position("Scatter", "y", "weight", TABLE)
    assert str(caught.value) == (
        "Scatter(y='weight'): there is no column 'weight'. Available columns: 'time', 'value'."
    )


def test_long_column_lists_are_shortened() -> None:
    wide = Table({f"c{index}": TIME for index in range(25)})
    with pytest.raises(ColumnNotFoundError, match=r"'c19' and 5 more\.$"):
        resolve_position("Line", "x", "zzz", wide)


def test_a_table_without_columns_says_so() -> None:
    with pytest.raises(ColumnNotFoundError, match=r"The data has no columns\.$"):
        resolve_position("Line", "x", "time", Table({}))
