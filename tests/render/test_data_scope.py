"""`data=` on marks, panels and figures: the innermost table is the one columns are read from."""

from collections.abc import Callable
from functools import partial

import numpy as np
import pandas as pd
import pytest
from matplotlib.lines import Line2D

from figwright import ColumnNotFoundError, Figure, Line, Panel, RenderError, Scatter, col
from figwright.data.sources import DataLike


def table(value: float) -> dict[str, list[float]]:
    """Return a table whose y column holds ``value``, to tell which table was read."""
    return {"x": [0.0, 1.0], "y": [value, value]}


MARK, PANEL, FIGURE = table(1), table(2), table(3)


def drawn_y(figure: Figure) -> list[float]:
    """Render and return the first y value of each line."""
    lines = figure.render().axes["main"].lines
    assert all(isinstance(line, Line2D) for line in lines)
    return [float(np.asarray(line.get_ydata())[0]) for line in lines]


@pytest.mark.parametrize(
    ("mark", "panel", "figure", "expected"),
    [
        (MARK, PANEL, FIGURE, 1),
        (MARK, None, FIGURE, 1),
        (MARK, PANEL, None, 1),
        (MARK, None, None, 1),
        (None, PANEL, FIGURE, 2),
        (None, PANEL, None, 2),
        (None, None, FIGURE, 3),
    ],
)
def test_the_innermost_data_wins(
    mark: DataLike | None, panel: DataLike | None, figure: DataLike | None, expected: float
) -> None:
    line = Line("x", col("y"), data=mark)
    assert drawn_y(Figure(data=figure).panel(Panel(data=panel).add(line))) == [expected]


def test_a_marks_data_does_not_affect_other_layers() -> None:
    figure = Figure(data=FIGURE).add(Line("x", "y", data=MARK), Line("x", "y"))
    assert drawn_y(figure) == [1, 3]


def test_values_can_be_mixed_with_columns() -> None:
    assert drawn_y(Figure(data=FIGURE).add(Line([5.0, 6.0], "y"))) == [3]


def test_scatter_reads_its_own_data() -> None:
    axes = Figure().add(Scatter("x", "y", data=MARK)).render().axes["main"]
    assert np.asarray(axes.collections[0].get_offsets()).tolist() == [[0, 1], [1, 1]]


def test_a_column_missing_from_the_innermost_data_is_not_looked_up_further_out() -> None:
    figure = Figure(data=FIGURE).add(Line("x", "y", data={"x": [0.0, 1.0]}))
    expected = (
        r"^Panel 'main', layer 1 \(Line\): Line\(y='y'\): there is no column 'y'\. "
        r"Available columns: 'x'\.$"
    )
    with pytest.raises(RenderError, match=expected) as caught:
        figure.render()
    assert isinstance(caught.value.__cause__, ColumnNotFoundError)


def test_an_empty_table_still_overrides_the_outer_data() -> None:
    """An empty table is falsy, but it is still the data in scope."""
    empty = pd.DataFrame({"x": [], "y": []})
    (line,) = Figure(data=FIGURE).add(Line("x", "y", data=empty)).render().axes["main"].lines
    assert len(np.asarray(line.get_ydata())) == 0


def test_a_table_without_a_length_can_be_used() -> None:
    class NoLength:
        def __getitem__(self, key: str) -> list[float]:
            return MARK[key]

    assert drawn_y(Figure(data=NoLength()).add(Line("x", "y"))) == [1]


def test_builders_keep_the_data() -> None:
    panel = Panel(data=PANEL).title("a").x_label("x").add(Line("x", "y").label("b"))
    figure = Figure(data=FIGURE).title("c")
    assert drawn_y(figure.panel(panel)) == [2]
    assert drawn_y(figure.add(Line("x", "y", data=MARK).label("d").z_order(2))) == [1]


UNTYPED: dict[str, Callable[..., object]] = {
    "Line": partial(Line, "x", "y"),
    "Scatter": partial(Scatter, "x", "y"),
    "Panel": Panel,
    "Figure": Figure,
}


@pytest.mark.parametrize("owner", UNTYPED)
def test_non_tables_are_rejected_when_the_spec_is_built(owner: str) -> None:
    with pytest.raises(TypeError, match=rf"^{owner}\(data=<list>\) is not a table"):
        UNTYPED[owner](data=[1.0, 2.0])


@pytest.mark.parametrize("owner", UNTYPED)
def test_columns_are_read_from_the_callers_own_table(owner: str) -> None:
    """The table is held by reference: the column is the same array, not a copy."""
    values = np.arange(3.0)
    source = getattr(UNTYPED[owner](data={"x": values}), "_data")  # noqa: B009
    assert source.column("x") is values
