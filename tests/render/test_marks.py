"""Structural tests for the Line and Scatter renderers: artists and their properties."""

import datetime as dt
from decimal import Decimal

import numpy as np
import pandas as pd
import polars as pl
import pytest
import xarray as xr
from matplotlib import colors as mcolors
from matplotlib.collections import PathCollection
from matplotlib.lines import Line2D
from matplotlib.markers import MarkerStyle

from figwright import ColumnNotFoundError, Figure, Line, RenderError, Scatter, col
from figwright.data.sources import as_source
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


# --- column references ---------------------------------------------------------------------------


class Columns:
    """A minimal `DataSource` over a dict, until the real adapters exist."""

    def __init__(self, columns: dict[str, list[float]]) -> None:
        self._columns = columns

    def column(self, name: str) -> object:
        return self._columns[name]

    def has(self, name: str) -> bool:
        return name in self._columns

    def names(self) -> list[str]:
        return list(self._columns)

    def __len__(self) -> int:
        return len(X)


@pytest.mark.parametrize("mark", [Line(col("time"), "value"), Scatter("time", col("value"))])
def test_renderers_read_column_references_from_the_data_in_scope(mark: Line | Scatter) -> None:
    axes = Figure().render().axes["main"]
    context = DrawContext(panel_key="main", layer=1, data=Columns({"time": X, "value": Y}))
    (artist,) = draw(mark, axes, context).artists
    if isinstance(artist, Line2D):
        points = np.column_stack([artist.get_xdata(), artist.get_ydata()])
    else:
        assert isinstance(artist, PathCollection)
        points = np.asarray(artist.get_offsets())
    assert points.tolist() == np.column_stack([X, Y]).tolist()


def test_render_errors_name_the_missing_column_and_the_layer() -> None:
    axes = Figure().render().axes["main"]
    context = DrawContext(panel_key="main", layer=1, data=Columns({"time": X}))
    with pytest.raises(ColumnNotFoundError, match=r"Line\(y='valu'\): there is no column"):
        draw(Line("time", "valu"), axes, context)


def test_a_column_reference_without_data_fails_the_render_with_a_hint() -> None:
    with pytest.raises(RenderError, match=r"Line\(x=col\('time'\)\) names a column"):
        Figure().add(Line(col("time"), Y)).render()


# --- columns through the adapters ----------------------------------------------------------------


def draw_from(data: object, mark: Line | Scatter) -> np.ndarray:
    """Draw ``mark`` with ``data`` in scope and return the drawn points."""
    rendered = Figure().render()
    context = DrawContext(panel_key="main", layer=1, data=as_source("Line", data))
    (artist,) = draw(mark, rendered.axes["main"], context).artists
    rendered.to_bytes()  # some types fail only when drawn
    if isinstance(artist, Line2D):
        return np.asarray(artist.get_xydata())
    assert isinstance(artist, PathCollection)
    return np.asarray(artist.get_offsets())


TABLES = {
    "pandas": pd.DataFrame({"time": X, "value": Y}),
    "polars": pl.DataFrame({"time": X, "value": Y}),
    "mapping": {"time": X, "value": Y},
    "structured": np.array(list(zip(X, Y, strict=True)), dtype=[("time", "f8"), ("value", "f8")]),
    "xarray": xr.Dataset({"value": ("time", Y)}, coords={"time": X}),
}


@pytest.mark.parametrize("data", TABLES.values(), ids=TABLES.keys())
@pytest.mark.parametrize("mark", [Line("time", "value"), Scatter(col("time"), col("value"))])
def test_every_table_type_draws(data: object, mark: Line | Scatter) -> None:
    assert draw_from(data, mark).tolist() == np.column_stack([X, Y]).tolist()


POLARS_COLUMNS = {
    "datetime": pl.Series([dt.datetime(2026, 1, d) for d in (1, 2, 3)]),
    "datetime_tz": pl.Series([dt.datetime(2026, 1, d) for d in (1, 2, 3)]).dt.replace_time_zone(
        "Europe/Budapest"
    ),
    "date": pl.Series([dt.date(2026, 1, d) for d in (1, 2, 3)]),
    "string": pl.Series(["b", "a", "c"]),
    "categorical": pl.Series(["b", "a", "c"], dtype=pl.Categorical),
    "enum": pl.Series(["b", "a", "c"], dtype=pl.Enum(["c", "b", "a"])),
    "decimal": pl.Series([Decimal("1.5"), Decimal("2.5"), Decimal("3.5")]),
    "nulls": pl.Series([1.0, None, 3.0]),
    "boolean": pl.Series([True, False, True]),
}


@pytest.mark.parametrize("column", POLARS_COLUMNS.values(), ids=POLARS_COLUMNS.keys())
@pytest.mark.parametrize("mark", [Line("x", "y"), Scatter("x", "y")])
def test_unconverted_polars_columns_draw(column: pl.Series, mark: Line | Scatter) -> None:
    """ADR 0022: matplotlib draws polars columns as they are, so the adapter converts nothing."""
    figure_data = pl.DataFrame({"x": column, "y": Y})
    assert len(draw_from(figure_data, mark)) == 3
