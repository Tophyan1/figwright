"""Public signatures of Line and Scatter (ADR 0018, ADR 0019).

Misspelt style keywords (``line_widht=``) are not listed: ty does not report unknown keys of
``Unpack[TypedDict]`` (ADR 0011). The runtime check covers them, and its tests are in tests/marks.
"""

import datetime as dt

import numpy as np
import pandas as pd
import polars as pl
import xarray as xr

from figwright import ColumnRef, DataSource, Figure, Line, Panel, Scatter, col
from figwright.spec.projection import Polar, ThreeD

x = np.arange(3.0)
days = [dt.date(2026, 1, d) for d in (1, 2, 3)]

# Accepted.
line: Line = Line(x, x, color="steelblue", opacity=0.5, line_width=2, line_style="dashed")
styled: Line = Line(x, [1, 2, 3], cap_style="round", join_style="bevel", z_order=2)
dated: Line = Line(days, pd.Series([1.0, 2.0, 3.0]), label="sales").label(None).z_order(1)
scatter: Scatter = Scatter(x, x, color=(0.1, 0.2, 0.3), size=40, marker="diamond")
edged: Scatter = Scatter(x, x, edge_color="black", edge_width=0.5, mpl_kwargs={"zorder": 3})
on_polar: Panel[Polar] = Panel[Polar]().add(line, scatter)
figure: Figure = Figure().add(line, scatter)
by_reference: Line = Line(col("time"), col("value"))
by_name: Scatter = Scatter("time", "value", size=10)
reference: ColumnRef = col("time")
frame = pd.DataFrame({"time": [1.0], "value": [2.0]})
from_pandas: Line = Line("time", "value", data=frame)
from_polars: Scatter = Scatter("time", "value", data=pl.DataFrame({"time": [1.0]}))
from_mapping: Panel = Panel(data={"time": [1.0], "value": x})
from_xarray: Figure = Figure(data=xr.Dataset({"time": ("time", [1.0])}))
from_structured: Figure = Figure(data=np.zeros(3, dtype=[("time", "f8")]))


class Table:
    def column(self, name: str) -> object:
        return [1.0]

    def has(self, name: str) -> bool:
        return name == "time"

    def names(self) -> list[str]:
        return ["time"]

    def __len__(self) -> int:
        return 1


class NoNames:
    def column(self, name: str) -> object:
        return [1.0]

    def has(self, name: str) -> bool:
        return True

    def __len__(self) -> int:
        return 1


source: DataSource = Table()
from_source: Panel = Panel(data=Table())

# Rejected.
col(3)  # expect-error
col()  # expect-error
Line(col("time"), 3)  # expect-error
missing_names: DataSource = NoNames()  # expect-error
Line(x)  # expect-error
Line("a", "b", data=[1.0, 2.0])  # expect-error
Panel(data=3)  # expect-error
Panel(frame)  # expect-error
Figure(data="table")  # expect-error
Line(x, x, "red")  # expect-error
Line(x, x, color=3)  # expect-error
Line(x, x, opacity="half")  # expect-error
Line(x, x, line_style="--")  # expect-error
Line(x, x, line_width="thick")  # expect-error
Line(x, x, cap_style="square")  # expect-error
Line(x, x, mpl_kwargs={1: 2})  # expect-error
Line(x, x).label(3)  # expect-error
Scatter(x, x, size="big")  # expect-error
Scatter(x, x, marker="o")  # expect-error
Scatter(x, x, edge_color=0.5)  # expect-error
Line(3, x)  # expect-error
Panel[ThreeD]().add(Scatter(x, x))  # expect-error
