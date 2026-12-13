"""The translation tables cover every name, and matplotlib accepts every translation."""

from collections.abc import Callable

import pytest
from matplotlib.lines import Line2D
from matplotlib.markers import MarkerStyle

from figwright.render.translate import LINE_STYLES, MARKERS, checked_color
from figwright.spec import style


def test_every_line_style_has_a_translation() -> None:
    assert set(LINE_STYLES) == set(style.LINE_STYLES)


def test_every_marker_shape_has_a_translation() -> None:
    assert set(MARKERS) == set(style.MARKER_SHAPES)


# Typed loosely on purpose: the test passes the translated codes as plain strings.
untyped_line2d: Callable[..., Line2D] = Line2D


@pytest.mark.parametrize("code", LINE_STYLES.values())
def test_matplotlib_accepts_every_line_style(code: str) -> None:
    assert untyped_line2d([], [], linestyle=code).get_linestyle() == code


@pytest.mark.parametrize("code", MARKERS.values())
def test_matplotlib_accepts_every_marker(code: str) -> None:
    MarkerStyle(code)


def test_translations_are_distinct() -> None:
    assert len(set(MARKERS.values())) == len(MARKERS)
    assert len(set(LINE_STYLES.values())) == len(LINE_STYLES)


@pytest.mark.parametrize("color", ["red", "#4682b4", "tab:blue", (0.1, 0.2, 0.3), (0, 0, 0, 0.5)])
def test_valid_colours_pass_unchanged(color: style.Color) -> None:
    assert checked_color("Line", "color", color) is color


def test_invalid_colour_names_get_a_suggestion() -> None:
    with pytest.raises(
        ValueError, match=r"Line\(color='Stealblue'\) is not a colour\. Did you mean 'steelblue'\?"
    ):
        checked_color("Line", "color", "Stealblue")


def test_invalid_colours_without_a_close_name() -> None:
    with pytest.raises(ValueError, match=r"Line\(edge_color=\(2, 0, 0\)\) is not a colour\.$"):
        checked_color("Line", "edge_color", (2, 0, 0))
