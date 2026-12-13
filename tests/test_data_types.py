"""Data-type matrix (ARCHITECTURE §4.4) for every mark with positional channels.

Spec level: marks hold every type by reference. Render level: every type is passed to matplotlib
unchanged and draws.
"""

import datetime as dt
import io
from decimal import Decimal

import numpy as np
import pandas as pd
import polars as pl
import pytest

from figwright import Figure, Line, Panel, Scatter
from figwright.data.refs import ArrayLike

N = 5


def data_types() -> dict[str, ArrayLike]:
    start = dt.datetime(2026, 1, 1)
    return {
        "list": [0.0, 1.0, 4.0, 9.0, 16.0],
        "tuple": (0, 1, 2, 3, 4),
        "numpy": np.arange(N, dtype=float),
        "masked": np.ma.masked_invalid([0.0, np.nan, 2.0, 3.0, 4.0]),
        "nan_gaps": [0.0, None, 2.0, float("nan"), 4.0],
        "datetime": [start + dt.timedelta(days=i) for i in range(N)],
        "date": [dt.date(2026, 1, i + 1) for i in range(N)],
        "datetime64": np.arange("2026-01-01", "2026-01-06", dtype="datetime64[D]"),
        "timedelta": [dt.timedelta(hours=i) for i in range(N)],
        "strings": ["a", "b", "c", "d", "e"],
        "decimal": [Decimal(i) for i in range(N)],
        "pandas": pd.Series(np.arange(N, dtype=float)),
        "pandas_index": pd.Index(np.arange(N)),
        "pandas_timestamps": pd.Series(pd.date_range("2026-01-01", periods=N)),
        "pandas_categorical": pd.Series(pd.Categorical(list("bacab"), categories=["b", "a", "c"])),
        "polars": pl.Series(np.arange(N, dtype=float)),
    }


CASES = data_types()


@pytest.mark.parametrize("x", CASES.values(), ids=CASES.keys())
@pytest.mark.parametrize("mark_type", [Line, Scatter])
def test_marks_hold_data_by_reference(mark_type: type[Line | Scatter], x: ArrayLike) -> None:
    y = np.arange(N)
    mark = mark_type(x, y)
    assert mark._x is x
    assert mark._y is y


@pytest.mark.parametrize("x", CASES.values(), ids=CASES.keys())
def test_data_survives_builders_panels_and_figures(x: ArrayLike) -> None:
    y = np.arange(N)
    figure = Figure().panel(Panel().add(Line(x, y).label("a"))).add(Scatter(y, x).z_order(2))
    line, scatter = figure._panel._layers
    assert isinstance(line, Line)
    assert isinstance(scatter, Scatter)
    assert line._x is x
    assert scatter._y is x
    if isinstance(x, np.ndarray):
        assert np.shares_memory(line._x, x)


# matplotlib 3.9 to 3.11 has no timedelta converter (ARCHITECTURE §4.4, ADR 0020).
NOT_DRAWABLE = {"timedelta": "matplotlib cannot convert datetime.timedelta"}


@pytest.mark.parametrize(
    "x",
    [
        pytest.param(
            value, id=name, marks=pytest.mark.xfail(reason=NOT_DRAWABLE[name], strict=True)
        )
        if name in NOT_DRAWABLE
        else pytest.param(value, id=name)
        for name, value in CASES.items()
    ],
)
@pytest.mark.parametrize("mark_type", [Line, Scatter])
def test_every_type_draws(mark_type: type[Line | Scatter], x: ArrayLike) -> None:
    rendered = Figure().add(mark_type(x, np.arange(N))).render()
    rendered.mpl_figure.savefig(io.BytesIO(), format="png")  # draws: converters run here
    axes = rendered.axes["main"]
    assert len(axes.lines) + len(axes.collections) == 1
