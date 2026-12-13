"""Public signatures of Line and Scatter (ADR 0018, ADR 0019).

Misspelt style keywords (``line_widht=``) are not listed: ty does not report unknown keys of
``Unpack[TypedDict]`` (ADR 0011). The runtime check covers them, and its tests are in tests/marks.
"""

import datetime as dt

import numpy as np
import pandas as pd

from figwright import Figure, Line, Panel, Scatter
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

# Rejected.
Line(x)  # expect-error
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
