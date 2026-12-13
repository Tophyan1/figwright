# figwright

A typed, immutable, declarative plotting API on top of matplotlib.

> **Status:** early development. Single-panel figures with `Line` and `Scatter` render, save and
> display in Jupyter; most of the API below is still to come.

## Why

matplotlib can draw almost anything, but its API gets in the way. figwright keeps matplotlib as the
renderer and changes how you describe a figure:

- **Full, typed parameter names** instead of `c`, `s`, `ls` and `lw`.
- **No global state:** no pyplot state machine and no "current figure".
- **Immutable figures:** a figure is a value built with a fluent API and `.add()` layers, so you
  can reuse and branch from partial specs.
- **Scoped themes:** typed themes apply to one figure and never touch global `rcParams`.
- **Your data as-is:** pandas, polars, xarray, NumPy, dates and units pass through to matplotlib
  without being converted or copied.
- **An escape hatch at every level** to raw matplotlib.

## A taste of the target API

```python
from figwright import Figure, Panel, Line, Scatter, col, themes

base = Panel().x_label("Time (s)").grid(True)          # reusable partial spec

fig = (
    Figure(size=(8, 4), theme=themes.paper)
    .layout("AB;CC")
    .panel("A", base.title("Raw").add(Line(t, y, color="steelblue", line_style="dashed")))
    .panel("B", base.title("Smoothed").add(Line(t, y_smooth)))
    .panel("C", Panel(data=df).add(Scatter("a", "b", color=col("species"), size=12)).y_scale("log"))
)

fig.save("out.svg")
```

## Design

- [Architecture](docs/ARCHITECTURE.md): the full design.
- [Decision records](docs/adr/README.md): decisions taken and why.

## Development

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run pre-commit install       # once: run Ruff and file checks on every commit
uv run ruff check .
uv run ty check && uv run pyrefly check && uv run mypy
uv run python typing_tests/check.py   # expected type errors, under all three checkers
uv run pytest
```

## Licence

BSD 3-Clause. See [LICENSE](LICENSE).
