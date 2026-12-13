"""Runtime checks for ADR 0011 (private fields, builders) and ADR 0012 (arrays in frozen specs)."""

import dataclasses
import sys

import numpy as np
import pandas as pd
import polars as pl
import pytest
from specs import Axis, Line, Panel


def data_cases() -> list[tuple[str, object, object]]:
    x = np.linspace(0, 1, 1_000)
    return [
        ("numpy", x, x * 2),
        ("pandas", pd.Series(x), pd.Series(x * 2)),
        ("polars", pl.Series(x), pl.Series(x * 2)),
        ("list", [1.0, 2.0], [3.0, 4.0]),
        ("masked", np.ma.masked_invalid([1.0, np.nan]), np.ma.masked_invalid([2.0, 3.0])),
    ]


@pytest.mark.parametrize(("kind", "x", "y"), data_cases(), ids=lambda c: c if isinstance(c, str) else "")
def test_data_is_held_by_reference_through_builders(kind: str, x: object, y: object) -> None:
    line = Line(x, y, line_color="red")
    changed = line.label("a").line_color("blue")
    assert changed is not line
    assert changed._x is x and changed._y is y  # same object, not a copy
    assert line._label is None and line._line_color == "red"  # original unchanged
    if isinstance(x, np.ndarray):
        assert np.shares_memory(changed._x, x)


@pytest.mark.parametrize(("kind", "x", "y"), data_cases(), ids=lambda c: c if isinstance(c, str) else "")
def test_data_marks_compare_by_identity_and_hash(kind: str, x: object, y: object) -> None:
    a, b = Line(x, y), Line(x, y)
    assert a == a and a != b  # no elementwise comparison, no "truth value is ambiguous" error
    assert len({a, b}) == 2  # hashable by identity even though arrays are not hashable


def test_generated_eq_breaks_with_arrays() -> None:
    """Why eq=False: a value-equality dataclass holding arrays cannot compare or hash."""

    @dataclasses.dataclass(frozen=True)
    class Naive:
        x: np.ndarray

    a, b = Naive(np.arange(3)), Naive(np.arange(3))
    with pytest.raises(ValueError, match="ambiguous"):
        _ = a == b
    with pytest.raises(TypeError, match="unhashable"):
        hash(a)


def test_config_specs_have_value_equality() -> None:
    a = Axis(label="t").limits(0, None)
    b = Axis(label="t").limits(0, None)
    assert a == b and hash(a) == hash(b) and a is not b
    assert a != a.label("u")


def test_builders_return_new_instances_and_share_unchanged_fields() -> None:
    line = Line([1.0], [2.0])
    panel = Panel().add(line).x_label("Time")
    titled = panel.title("A")
    assert panel._title is None and titled._title == "A"
    assert titled._layers is panel._layers  # structural sharing
    assert titled._x is panel._x
    assert panel._x._label == "Time"


def test_specs_are_frozen_and_slotted() -> None:
    line = Line([1.0], [2.0])
    with pytest.raises(dataclasses.FrozenInstanceError):
        line._label = "x"  # type: ignore[misc]
    assert not hasattr(line, "__dict__")


def test_mpl_kwargs_are_read_only_and_detached() -> None:
    source = {"zorder": 3}
    line = Line([1.0], [2.0], mpl_kwargs=source)
    source["zorder"] = 4
    assert line._mpl_kwargs["zorder"] == 3
    with pytest.raises(TypeError):
        line._mpl_kwargs["zorder"] = 5  # type: ignore[index]


def test_dataclasses_replace_does_not_work_with_explicit_init() -> None:
    """Why _evolve: dataclasses.replace calls cls(_label=...), which the public __init__ rejects."""
    with pytest.raises(TypeError):
        dataclasses.replace(Line([1.0], [2.0]), _label="a")


def test_evolve_rejects_unknown_fields() -> None:
    with pytest.raises(TypeError, match="unknown fields"):
        Line([1.0], [2.0])._evolve(_lable="a")


def test_repr_and_fields_still_work() -> None:
    line = Line(np.arange(3), np.arange(3), label="a")
    assert "Line(_x=array([0, 1, 2])" in repr(line)
    assert [f.name for f in dataclasses.fields(line)][:2] == ["_x", "_y"]


def test_matplotlib_not_imported() -> None:
    assert "matplotlib" not in sys.modules


def test_unknown_style_keyword_is_rejected_with_a_suggestion() -> None:
    with pytest.raises(TypeError, match=r"Line\(\) got an unknown keyword 'line_colour'. Did you mean 'line_color'\?"):
        Line([1.0], [2.0], line_colour="red")  # type: ignore[call-arg]
