"""Structural tests for the render pipeline: figure, panel, axes."""

from collections.abc import Iterator

import matplotlib as mpl
import pytest
from matplotlib.axes import Axes
from matplotlib.figure import Figure as MplFigure
from matplotlib.layout_engine import ConstrainedLayoutEngine

from figwright import Figure, Line, Panel, RenderError, Scatter, Size
from figwright.output.rendered import RenderedFigure
from figwright.render.pipeline import render

X = [0.0, 1.0, 2.0]
Y = [1.0, 3.0, 2.0]


def test_render_returns_a_figure_without_pyplot() -> None:
    rendered = Figure().add(Line(X, Y)).render()
    assert isinstance(rendered, RenderedFigure)
    assert isinstance(rendered.mpl_figure, MplFigure)
    assert list(rendered.axes) == ["main"]
    assert isinstance(rendered.axes["main"], Axes)
    assert rendered.mpl_figure.axes == [rendered.axes["main"]]
    assert repr(rendered) == "RenderedFigure(panels=['main'])"


def test_figure_render_is_the_pipeline() -> None:
    figure = Figure().add(Line(X, Y))
    assert len(render(figure).axes["main"].lines) == len(figure.render().axes["main"].lines) == 1


def test_empty_figure_renders_one_empty_panel() -> None:
    axes = Figure().render().axes["main"]
    assert (len(axes.lines), len(axes.collections)) == (0, 0)


@pytest.mark.parametrize(
    ("size", "inches"),
    [((8, 5), (8, 5)), (Size(25.4, 12.7, unit="cm"), (10, 5)), (Size(800, 400, unit="px"), (4, 2))],
)
def test_size_is_converted_to_inches(
    size: Size | tuple[float, float], inches: tuple[float, float]
) -> None:
    mpl_figure = Figure(size=size, dpi=200).render().mpl_figure
    assert tuple(mpl_figure.get_size_inches()) == pytest.approx(inches)
    assert mpl_figure.dpi == 200


def test_constrained_layout_is_always_on() -> None:
    engine = Figure().render().mpl_figure.get_layout_engine()
    assert isinstance(engine, ConstrainedLayoutEngine)


def test_figure_title_is_a_suptitle() -> None:
    mpl_figure = Figure().title("Signal").render().mpl_figure
    assert mpl_figure.get_suptitle() == "Signal"
    assert Figure().render().mpl_figure.get_suptitle() == ""


def test_panel_title_labels_and_limits() -> None:
    panel = (
        Panel().title("Raw").x_label("Time (s)").y_label("Volts").x_limits(0, 10).y_limits(-1, 1)
    )
    axes = Figure().panel(panel.add(Line(X, Y))).render().axes["main"]
    assert axes.get_title() == "Raw"
    assert (axes.get_xlabel(), axes.get_ylabel()) == ("Time (s)", "Volts")
    assert axes.get_xlim() == (0, 10)
    assert axes.get_ylim() == (-1, 1)


def test_one_sided_limit_keeps_the_other_side_automatic() -> None:
    automatic = Figure().add(Line(X, Y)).render().axes["main"].get_ylim()
    axes = Figure().panel(Panel().y_limits(low=0).add(Line(X, Y))).render().axes["main"]
    low, high = axes.get_ylim()
    assert low == 0
    assert high == automatic[1]


def test_limits_win_over_what_layers_set() -> None:
    line = Line(X, Y, mpl_kwargs={"scalex": True})
    axes = Figure().panel(Panel().x_limits(5, 6).add(line)).render().axes["main"]
    assert axes.get_xlim() == (5, 6)


def test_layers_are_drawn_in_order() -> None:
    first, second = Line(X, Y, label="first"), Line(X, Y, label="second")
    axes = Figure().add(first, Scatter(X, Y), second).render().axes["main"]
    assert [line.get_label() for line in axes.lines] == ["first", "second"]
    assert len(axes.collections) == 1


def test_rendering_twice_gives_independent_figures() -> None:
    figure = Figure().add(Line(X, Y))
    first, second = figure.render(), figure.render()
    assert first.mpl_figure is not second.mpl_figure
    first.axes["main"].set_title("changed")
    assert second.axes["main"].get_title() == ""


@pytest.fixture
def user_rc() -> Iterator[None]:
    with mpl.rc_context({"lines.linewidth": 7.0, "axes.titlesize": 30}):
        yield


@pytest.mark.usefixtures("user_rc")
def test_global_rcparams_do_not_leak_into_the_figure() -> None:
    axes = Figure().panel(Panel().title("t").add(Line(X, Y))).render().axes["main"]
    assert axes.lines[0].get_linewidth() == mpl.rcParamsDefault["lines.linewidth"]
    assert axes.title.get_fontsize() != 30


def test_layer_errors_name_the_panel_layer_and_mark() -> None:
    figure = Figure().add(Line(X, Y), Scatter(X, Y, color="stealblue"))
    expected = (
        r"Panel 'main', layer 2 \(Scatter\): Scatter\(color='stealblue'\) is not a colour\. "
        r"Did you mean 'steelblue'\?"
    )
    with pytest.raises(RenderError, match=expected) as caught:
        figure.render()
    assert isinstance(caught.value.__cause__, ValueError)


def test_matplotlib_errors_are_wrapped_with_context() -> None:
    with pytest.raises(
        RenderError, match=r"Panel 'main', layer 1 \(Line\): .*same first dimension"
    ):
        Figure().add(Line([0, 1, 2], [0, 1])).render()


def test_string_positions_explain_that_columns_need_data() -> None:
    expected = (
        r"Panel 'main', layer 1 \(Line\): Line\(x='time'\) names a column, and figwright cannot "
        r"read columns from data yet\. .* pass a list: x=\['time'\]\."
    )
    with pytest.raises(RenderError, match=expected):
        Figure().add(Line("time", Y)).render()
