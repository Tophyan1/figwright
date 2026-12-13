"""ADR 0013 cases: constant string, col(), array, categorical; and the error messages."""

import numpy as np
import pandas as pd
import polars as pl
import pytest
from aesthetics import AestheticError, Constant, Mapped, col, resolve_color, resolve_position, validate_constant_color

PDF = pd.DataFrame({
    "a": [1.0, 2.0, 3.0],
    "temp": [10.5, 12.0, 9.0],
    "species": pd.Categorical(["b", "a", "b"], categories=["b", "a"]),
    "name": ["x", "y", "z"],
})
PLDF = pl.DataFrame({"a": [1.0, 2.0, 3.0], "species": pl.Series(["b", "a", "b"], dtype=pl.Categorical), "name": ["x", "y", "z"]})


def test_bare_string_is_always_a_constant_even_if_a_column_has_that_name() -> None:
    assert resolve_color("Scatter", "steelblue", PDF) == Constant("steelblue")
    assert resolve_color("Scatter", "species", PDF) == Constant("species")


def test_rgb_tuple_is_a_constant() -> None:
    assert resolve_color("Scatter", (0.1, 0.2, 0.3), None) == Constant((0.1, 0.2, 0.3))


@pytest.mark.parametrize("data", [PDF, PLDF], ids=["pandas", "polars"])
def test_col_maps_and_keeps_the_original_column(data: object) -> None:
    result = resolve_color("Scatter", col("species"), data)
    assert isinstance(result, Mapped) and result.kind == "categorical"
    assert result.values is not None and type(result.values).__name__ == "Series"


def test_col_numeric_and_string_kinds() -> None:
    temp = resolve_color("Scatter", col("temp"), PDF)
    name = resolve_color("Scatter", col("name"), PDF)
    assert isinstance(temp, Mapped) and temp.kind == "numeric"
    assert isinstance(name, Mapped) and name.kind == "categorical"


def test_pandas_categorical_order_is_preserved_because_nothing_is_converted() -> None:
    result = resolve_color("Scatter", col("species"), PDF)
    assert isinstance(result, Mapped)
    assert list(result.values.cat.categories) == ["b", "a"]  # type: ignore[attr-defined]


@pytest.mark.parametrize(
    ("values", "kind"),
    [
        (np.array([1.0, 2.0]), "numeric"),
        ([1.0, 2.0], "numeric"),
        (["a", "b"], "categorical"),
        (pd.Series(["a", "b"], dtype="category"), "categorical"),
        (np.array(["a", "b"]), "categorical"),
    ],
    ids=["numpy-float", "list-float", "list-str", "pandas-category", "numpy-str"],
)
def test_arrays_are_mapped(values: object, kind: str) -> None:
    result = resolve_color("Scatter", values, None)  # type: ignore[arg-type]
    assert isinstance(result, Mapped) and result.kind == kind and result.values is values


def test_list_of_colour_names_is_mapped_as_categories_not_used_literally() -> None:
    """Open point: matplotlib would draw these as literal per-point colours."""
    result = resolve_color("Scatter", ["red", "blue"], None)
    assert isinstance(result, Mapped) and result.kind == "categorical"


MESSAGES: list[str] = []


def message(fn, *args) -> str:  # type: ignore[no-untyped-def]
    with pytest.raises(AestheticError) as info:
        fn(*args)
    MESSAGES.append(str(info.value))
    return str(info.value)


def test_error_messages() -> None:
    assert "no data in scope" in message(resolve_color, "Scatter", col("species"), None)
    assert "Available columns: a, temp, species, name" in message(resolve_color, "Scatter", col("specis"), PDF)
    assert "use color=col('species')" in message(validate_constant_color, "Scatter", Constant("species"), PDF)
    assert "is not a colour" in message(validate_constant_color, "Scatter", Constant("stealblue"), None)
    assert "pass a list" in message(resolve_position, "Scatter", "x", "a", None)
    assert "no column 'b'" in message(resolve_position, "Scatter", "x", "b", PDF)
    print("\n" + "\n".join(MESSAGES))


def test_valid_constants_pass_render_validation() -> None:
    for value in ["steelblue", "#336699", "C0", "0.5", (0.1, 0.2, 0.3)]:
        validate_constant_color("Scatter", Constant(value), None)
