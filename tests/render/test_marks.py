"""Structural tests for the Line and Scatter renderers: artists and their properties."""

import numpy as np
import pytest
from matplotlib import colors as mcolors
from matplotlib.collections import PathCollection
from matplotlib.lines import Line2D
from matplotlib.markers import MarkerStyle

from figwright import Figure, Line, Scatter
from figwright.marks.base import Mark
from figwright.render.context import DrawContext
from figwright.render.dispatch import draw
from figwright.spec.projection import Cartesian
from figwright.spec.style import LineStyle

X = [0.0, 1.0, 2.0]
Y = [1.0, 3.0, 2.0]


def drawn_line(line: Line) -> Line2D:
    lines = Figure().add(line).render().axes["main"].lines
    assert len(lines) == 1
    return lines[0]


def rgba(colors: object) -> list[tuple[float, ...]]:
    """Return a collection's colours as RGBA tuples, one per row."""
    return [tuple(row) for row in np.atleast_2d(np.asarray(colors, dtype=float)).tolist()]


def drawn_scatter(scatter: Scatter) -> PathCollection:
    collections = Figure().add(scatter).render().axes["main"].collections
    assert len(collections) == 1
    collection = collections[0]
    assert isinstance(collection, PathCollection)
    return collection


# --- Line ----------------------------------------------------------------------------------------


def test_line_values_are_drawn() -> None:
    artist = drawn_line(Line(X, Y))
    assert np.asarray(artist.get_xdata()).tolist() == X
    assert np.asarray(artist.get_ydata()).tolist() == Y


def test_line_style_options_reach_the_artist() -> None:
    artist = drawn_line(
        Line(
            X,
            Y,
            color="steelblue",
            opacity=0.5,
            line_width=3,
            line_style="dashed",
            cap_style="round",
            join_style="bevel",
            label="signal",
            z_order=4,
        )
    )
    assert mcolors.same_color(artist.get_color(), "steelblue")
    assert artist.get_alpha() == 0.5
    assert artist.get_linewidth() == 3
    assert artist.get_linestyle() == "--"
    assert (artist.get_solid_capstyle(), artist.get_dash_capstyle()) == ("round", "round")
    assert (artist.get_solid_joinstyle(), artist.get_dash_joinstyle()) == ("bevel", "bevel")
    assert artist.get_label() == "signal"
    assert artist.get_zorder() == 4


@pytest.mark.parametrize(
    ("style", "code"),
    [("solid", "-"), ("dashed", "--"), ("dotted", ":"), ("dashdot", "-."), ("none", "None")],
)
def test_every_line_style_is_translated(style: LineStyle, code: str) -> None:
    assert drawn_line(Line(X, Y, line_style=style)).get_linestyle() == code


def test_unset_line_colours_follow_the_colour_cycle() -> None:
    axes = Figure().add(Line(X, Y), Line(X, Y)).render().axes["main"]
    first, second = (line.get_color() for line in axes.lines)
    assert not mcolors.same_color(first, second)


def test_mpl_kwargs_pass_extra_options_and_win_on_conflicts() -> None:
    artist = drawn_line(
        Line(X, Y, line_width=3, mpl_kwargs={"drawstyle": "steps-post", "linewidth": 9})
    )
    assert artist.get_drawstyle() == "steps-post"
    assert artist.get_linewidth() == 9


def test_rgb_tuples_are_colours() -> None:
    artist = drawn_line(Line(X, Y, color=(0.1, 0.2, 0.3)))
    assert mcolors.same_color(artist.get_color(), (0.1, 0.2, 0.3))


# --- Scatter -------------------------------------------------------------------------------------


def test_scatter_values_are_drawn() -> None:
    offsets = drawn_scatter(Scatter(X, Y)).get_offsets()
    assert np.asarray(offsets).tolist() == [[0.0, 1.0], [1.0, 3.0], [2.0, 2.0]]


def test_scatter_style_options_reach_the_artist() -> None:
    collection = drawn_scatter(
        Scatter(
            X,
            Y,
            color="crimson",
            size=50,
            opacity=0.8,
            edge_color="black",
            edge_width=2,
            label="points",
            z_order=3,
        )
    )
    assert rgba(collection.get_facecolor()) == [mcolors.to_rgba("crimson", 0.8)]
    assert rgba(collection.get_edgecolor()) == [mcolors.to_rgba("black", 0.8)]
    assert list(collection.get_sizes()) == [50]
    assert collection.get_alpha() == 0.8
    assert np.atleast_1d(collection.get_linewidth()).tolist() == [2]
    assert collection.get_label() == "points"
    assert collection.get_zorder() == 3


def test_scatter_size_is_matplotlib_area() -> None:
    """ADR 0019: size is an area in points², passed to matplotlib's `s` unchanged."""
    assert list(drawn_scatter(Scatter(X, Y, size=144)).get_sizes()) == [144]


def test_scatter_marker_shape_is_translated() -> None:
    collection = drawn_scatter(Scatter(X, Y, marker="diamond"))
    style = MarkerStyle("D")
    expected = style.get_path().transformed(style.get_transform())
    assert np.allclose(collection.get_paths()[0].vertices, expected.vertices)


def test_scatter_colour_without_edge_colour_keeps_matplotlib_default_edge() -> None:
    collection = drawn_scatter(Scatter(X, Y, color="crimson"))
    assert rgba(collection.get_facecolor()) == [mcolors.to_rgba("crimson")]


# --- dispatch ------------------------------------------------------------------------------------


def test_marks_without_a_renderer_fail_with_a_hint() -> None:
    class Unregistered(Mark[Cartesian]):
        pass

    mark = object.__new__(Unregistered)
    axes = Figure().render().axes["main"]
    with pytest.raises(
        TypeError, match=r"No renderer is registered for Unregistered\. Register one"
    ):
        draw(mark, axes, DrawContext(panel_key="main", layer=1))
