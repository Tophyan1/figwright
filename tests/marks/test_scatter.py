"""Tests for Scatter."""

from collections.abc import Callable

import pytest

from figwright import Scatter
from figwright.spec.style import MARKER_SHAPES

# Calls that pass wrong values on purpose, to test the runtime checks.
untyped_scatter: Callable[..., Scatter] = Scatter

X = [0.0, 1.0, 2.0]
Y = [1.0, 0.0, 2.0]


def test_defaults_leave_everything_to_the_theme() -> None:
    scatter = Scatter(X, Y)
    assert (scatter._color, scatter._size, scatter._opacity, scatter._marker) == (
        None,
        None,
        None,
        None,
    )
    assert (scatter._edge_color, scatter._edge_width) == (None, None)
    assert (scatter._label, scatter._z_order, dict(scatter._mpl_kwargs)) == (None, None, {})


def test_all_options_are_stored() -> None:
    scatter = Scatter(
        X,
        Y,
        color=(0.1, 0.2, 0.3),
        size=50,
        opacity=0.8,
        marker="diamond",
        label="points",
        z_order=1,
        mpl_kwargs={"plotnonfinite": True},
        edge_color="black",
        edge_width=0.5,
    )
    assert (scatter._color, scatter._size, scatter._opacity, scatter._marker) == (
        (0.1, 0.2, 0.3),
        50,
        0.8,
        "diamond",
    )
    assert (scatter._edge_color, scatter._edge_width) == ("black", 0.5)
    assert (scatter._label, scatter._z_order) == ("points", 1)
    assert dict(scatter._mpl_kwargs) == {"plotnonfinite": True}


@pytest.mark.parametrize("marker", MARKER_SHAPES)
def test_every_marker_shape_is_accepted(marker: str) -> None:
    assert untyped_scatter(X, Y, marker=marker)._marker == marker


def test_matplotlib_marker_codes_are_rejected_with_a_suggestion() -> None:
    with pytest.raises(
        ValueError, match=r"Scatter\(marker='o'\) is not valid\. Valid values: circle"
    ):
        untyped_scatter(X, Y, marker="o")
    with pytest.raises(ValueError, match=r"Did you mean 'diamond'\?"):
        untyped_scatter(X, Y, marker="diamon")


def test_size_is_an_area_of_zero_or_more() -> None:
    assert Scatter(X, Y, size=0)._size == 0
    with pytest.raises(ValueError, match=r"Scatter\(size=-4\): size must be a number of 0 or more"):
        Scatter(X, Y, size=-4)


def test_unknown_edge_keyword_suggests_the_closest_name() -> None:
    expected = r"Scatter\(\) got an unknown keyword 'edge_colour'\. Did you mean 'edge_color'\?"
    with pytest.raises(TypeError, match=expected):
        untyped_scatter(X, Y, edge_colour="black")


@pytest.mark.parametrize(
    ("options", "expected"),
    [
        ({"edge_color": 1}, r"Scatter\(edge_color=1\): edge_color must be one colour"),
        ({"color": [1, 2, 3]}, r"Scatter\(color=\[1, 2, 3\]\): color must be one colour"),
    ],
)
def test_non_colours_are_rejected(options: dict[str, object], expected: str) -> None:
    with pytest.raises(TypeError, match=expected):
        untyped_scatter(X, Y, **options)


def test_negative_edge_width_is_rejected() -> None:
    with pytest.raises(ValueError, match=r"Scatter\(edge_width=-1\): edge_width must be"):
        Scatter(X, Y, edge_width=-1)
