"""Column references: `col()` and `ColumnRef`. These tests never import matplotlib."""

import dataclasses
from collections.abc import Callable

import pytest

from figwright import ColumnRef, Line, Scatter, col

# Calls that pass wrong values on purpose, to test the runtime checks.
untyped_col: Callable[..., ColumnRef] = col


def test_col_creates_a_reference() -> None:
    reference = col("price")
    assert isinstance(reference, ColumnRef)
    assert reference._name == "price"


def test_references_to_the_same_name_are_equal_and_hashable() -> None:
    assert col("price") == ColumnRef("price")
    assert col("price") != col("cost")
    assert len({col("price"), col("price"), col("cost")}) == 2


def test_a_reference_is_not_equal_to_its_name() -> None:
    reference: object = col("price")
    assert reference != "price"


def test_repr_is_how_the_reference_is_written() -> None:
    assert repr(col("price")) == "col('price')"


def test_references_are_immutable() -> None:
    field = "_name"
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(col("price"), field, "cost")


def test_a_column_name_must_be_a_string() -> None:
    with pytest.raises(TypeError, match=r"col\(3\): a column name must be a string\."):
        untyped_col(3)


def test_a_column_name_cannot_be_empty() -> None:
    with pytest.raises(ValueError, match=r"col\(''\): a column name cannot be empty\."):
        col("")


@pytest.mark.parametrize("mark", [Line, Scatter])
def test_marks_store_references_and_names_in_position_channels(
    mark: Callable[..., Line | Scatter],
) -> None:
    reference = col("time")
    spec = mark(reference, "value")
    assert spec._x is reference
    assert spec._y == "value"
