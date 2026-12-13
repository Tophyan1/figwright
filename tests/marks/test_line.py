"""Tests for Line."""

import math
from collections.abc import Callable, MutableMapping
from typing import cast

import numpy as np
import pytest

from figwright import Line
from figwright.spec.style import CAP_STYLES, JOIN_STYLES, LINE_STYLES

# Calls that pass wrong values on purpose, to test the runtime checks.
untyped_line: Callable[..., Line] = Line

X = [0.0, 1.0, 2.0]
Y = [1.0, 0.0, 2.0]


def test_defaults_leave_everything_to_the_theme() -> None:
    line = Line(X, Y)
    assert (line._color, line._opacity, line._label, line._z_order) == (None, None, None, None)
    assert (line._line_width, line._line_style, line._cap_style, line._join_style) == (
        None,
        None,
        None,
        None,
    )
    assert dict(line._mpl_kwargs) == {}


def test_all_options_are_stored() -> None:
    line = Line(
        X,
        Y,
        color="steelblue",
        opacity=0.5,
        label="signal",
        z_order=3,
        line_width=2,
        line_style="dashed",
        cap_style="round",
        join_style="bevel",
    )
    assert (line._color, line._opacity, line._label, line._z_order) == (
        "steelblue",
        0.5,
        "signal",
        3,
    )
    assert (line._line_width, line._line_style, line._cap_style, line._join_style) == (
        2,
        "dashed",
        "round",
        "bevel",
    )


@pytest.mark.parametrize("color", ["red", "#4682b4", (0.1, 0.2, 0.3), (0.1, 0.2, 0.3, 0.5)])
def test_constant_colours_are_accepted(color: str | tuple[float, ...]) -> None:
    assert untyped_line(X, Y, color=color)._color == color


@pytest.mark.parametrize("style", LINE_STYLES)
def test_every_line_style_is_accepted(style: str) -> None:
    assert untyped_line(X, Y, line_style=style)._line_style == style


def test_choices_cover_cap_and_join_styles() -> None:
    assert CAP_STYLES == ("butt", "round", "projecting")
    assert JOIN_STYLES == ("miter", "round", "bevel")


def test_unknown_style_keyword_suggests_the_closest_name() -> None:
    expected = r"Line\(\) got an unknown keyword 'line_widht'\. Did you mean 'line_width'\?"
    with pytest.raises(TypeError, match=expected):
        untyped_line(X, Y, line_widht=2)


def test_line_color_points_to_color() -> None:
    """ADR 0018: the main colour is `color`; `line_color` does not exist."""
    with pytest.raises(TypeError, match=r"unknown keyword 'line_color'"):
        untyped_line(X, Y, line_color="red")


def test_invalid_line_style_suggests_the_closest_value() -> None:
    expected = r"Line\(line_style='dashdotted'\) is not valid\. Did you mean 'dashdot'\?"
    with pytest.raises(ValueError, match=expected):
        untyped_line(X, Y, line_style="dashdotted")


def test_matplotlib_abbreviations_are_rejected() -> None:
    with pytest.raises(ValueError, match=r"Valid values: solid, dashed, dotted, dashdot, none\."):
        untyped_line(X, Y, line_style="--")


@pytest.mark.parametrize(
    ("options", "expected"),
    [
        ({"opacity": 1.5}, r"Line\(opacity=1\.5\): opacity must be a number from 0 to 1\."),
        ({"opacity": -0.1}, r"opacity must be a number from 0 to 1"),
        ({"line_width": -1}, r"Line\(line_width=-1\): line_width must be a number of 0 or more\."),
        ({"line_width": math.inf}, r"line_width must be a number of 0 or more"),
        ({"z_order": math.nan}, r"Line\(z_order=nan\): z_order must be a finite number\."),
    ],
)
def test_out_of_range_numbers_are_rejected(options: dict[str, float], expected: str) -> None:
    with pytest.raises(ValueError, match=expected):
        untyped_line(X, Y, **options)


def test_non_numbers_are_rejected() -> None:
    with pytest.raises(TypeError, match=r"Line\(opacity='half'\): opacity must be a number\."):
        untyped_line(X, Y, opacity="half")


@pytest.mark.parametrize("color", [3, ["red", "blue"], (1, 2), ("r", "g", "b")])
def test_values_that_are_not_one_colour_are_rejected(color: object) -> None:
    with pytest.raises(TypeError, match=r"Line\(color=.*\): color must be one colour"):
        untyped_line(X, Y, color=color)


def test_mpl_kwargs_are_read_only_and_detached() -> None:
    source: dict[str, object] = {"drawstyle": "steps"}
    line = Line(X, Y, mpl_kwargs=source)
    source["drawstyle"] = "default"
    assert line._mpl_kwargs["drawstyle"] == "steps"
    with pytest.raises(TypeError):
        cast("MutableMapping[str, object]", line._mpl_kwargs)["drawstyle"] = "x"


def test_mpl_kwargs_keys_must_be_strings() -> None:
    with pytest.raises(TypeError, match=r"keys must be matplotlib parameter names; got 1\."):
        untyped_line(X, Y, mpl_kwargs={1: 2})


def test_label_and_z_order_builders_return_copies() -> None:
    x = np.arange(3)
    line = Line(x, x, label="a")
    changed = line.label("b").z_order(5)
    assert (line._label, line._z_order) == ("a", None)
    assert (changed._label, changed._z_order) == ("b", 5)
    assert changed._x is x
    with pytest.raises(ValueError, match=r"Line\.z_order\(value=inf\): value must be a finite"):
        line.z_order(math.inf)
