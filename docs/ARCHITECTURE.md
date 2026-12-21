# Architecture

Status: draft design, before implementation.

## 0. Goals and non-goals

### Goals

- Near-complete coverage of what matplotlib can draw: 2D, polar, 3D, images, fields,
  statistics and annotations.
- Accept every data type matplotlib accepts, without losing any of them along the way.
- Full, typed parameter names everywhere. No pyplot, no global state.
- Immutable specs: a figure is a value you can reuse and branch from.
- Themes scoped to one figure, never global.
- An escape hatch to raw matplotlib at every level.

### Non-goals

- No new rendering engine: matplotlib does all the drawing.
- No interactive web output.
- No statistical modelling beyond what matplotlib already does (histograms, KDE for violins).
  Regression lines and similar may come later as optional "stat" layers.

### Example of the target API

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

fig.save("out.svg")        # or display directly in Jupyter
mpl_fig = fig.render()     # escape hatch: a RenderedFigure wrapping a real matplotlib Figure
```

---

## 1. The four layers of the system

```
┌──────────────────────────────────────────────────────────────┐
│  Spec layer (pure, immutable, no matplotlib import)          │
│  Figure ─ Layout ─ Panel ─ Layer(Mark) ─ Axis/Scale/Legend   │
│  Theme                                                       │
├──────────────────────────────────────────────────────────────┤
│  Data layer: ColumnRef, DataSource adapters, resolution      │
├──────────────────────────────────────────────────────────────┤
│  Render pipeline (the only place that imports matplotlib)    │
│  validate → resolve → train scales → build → draw → decorate │
├──────────────────────────────────────────────────────────────┤
│  Output: RenderedFigure, save, Jupyter repr, show()          │
└──────────────────────────────────────────────────────────────┘
```

Hard rule: **`figwright.spec` and `figwright.marks` never import matplotlib.** A test imports them in a
subprocess and asserts that `"matplotlib" not in sys.modules`.

---

## 2. Package layout

```
src/figwright/
├── __init__.py            # public re-exports only
├── py.typed
├── errors.py              # RenderError, ColumnNotFoundError (no matplotlib)
├── spec/
│   ├── base.py            # Spec base class, replace helpers, Self-returning builders
│   ├── figure.py          # Figure
│   ├── layout.py          # Single, Mosaic, Grid, SubFigure, sharing
│   ├── panel.py           # Panel[P] (generic over projection), Panel3D
│   ├── projection.py      # Cartesian, Polar, ThreeD (+ extensible)
│   ├── axis.py            # Axis, Ticks, TickFormat, Limits
│   ├── scale.py           # Linear, Log, SymLog, Logit, FunctionScale
│   ├── color.py           # ColorScale: Sequential, Diverging, Qualitative; norms
│   ├── legend.py          # Legend, Colorbar, FigureLegend
│   ├── annotation.py      # Title, Text, Annotate, Arrow
│   └── style.py           # Color, LineStyle, MarkerShape, Hatch, ... value types
├── marks/
│   ├── base.py            # Mark base, DrawResult, LegendEntry types (no matplotlib)
│   ├── lines.py           # Line, Step, Stairs, Segments
│   ├── points.py          # Scatter
│   ├── bars.py            # Bar, BarH, BarLabel, Bars.grouped / Bars.stacked
│   ├── areas.py           # Area, AreaX, Polygon
│   ├── stats.py           # Histogram, Histogram2D, HexBin, BoxPlot, Violin, ErrorBar, ECDF
│   ├── fields.py          # Image, Mesh, Contour, ContourFilled, Quiver, Stream, Barbs
│   ├── triangular.py      # TriMesh, TriContour, TriContourFilled
│   ├── reference.py       # HLine, VLine, HSpan, VSpan, AxLine
│   ├── distribution.py    # Pie, EventPlot, Stem
│   ├── signal.py          # Spectrogram, PSD, CSD, Coherence, AutoCorr, CrossCorr
│   ├── three_d.py         # Surface, Wireframe, Scatter3D, Line3D, Bar3D, Voxels, TriSurface, Contour3D
│   └── raw.py             # Raw(fn): escape-hatch layer
├── data/
│   ├── refs.py            # col("name"), ColumnRef
│   ├── sources.py         # DataSource protocol + adapters
│   └── resolve.py         # resolution rules
├── theme/
│   ├── model.py           # Theme and nested sections
│   ├── compile.py         # Theme → rcParams dict
│   └── builtin.py         # default, paper, presentation, dark, minimal, classic
├── render/
│   ├── pipeline.py        # render(fig_spec) -> RenderedFigure
│   ├── dispatch.py        # mark type → renderer function registry
│   ├── marks/             # one renderer module per marks/ module
│   ├── translate.py       # full names → matplotlib names
│   ├── scales.py          # scale training across layers and panels
│   ├── layout.py          # spec layout → matplotlib Figure / subfigures / axes
│   ├── axes.py            # apply Axis / Scale / Legend specs to Axes
│   ├── legend.py          # legend entry collection + merging
│   └── context.py         # RenderContext, DrawContext
├── output/
│   ├── rendered.py        # RenderedFigure handle
│   ├── save.py
│   ├── notebook.py        # _repr_mimebundle_
│   └── interactive.py     # show(): the ONLY pyplot import, lazy
└── _compat/               # matplotlib version shims
```

---

## 3. The spec layer

### 3.1 Immutability mechanics

- Every spec is `@dataclass(frozen=True, slots=True, kw_only=True)`.
- Fields have a leading underscore; the public API is an explicit `__init__` plus builder methods
  ([ADR 0011](adr/0011-private-fields-and-builder-methods.md)).
- figwright's own code reads fields by their underscore names; there is no public read API yet
  ([ADR 0016](adr/0016-read-spec-fields-internally.md)).
- Builder methods return a copy: `self._evolve(**changes)` from the `Spec` base. A spec is never
  changed in place. `dataclasses.replace` cannot be used: it calls the class with the underscore
  field names, which the public `__init__` rejects.
- Collections are `tuple[...]`. Mappings are read-only (`types.MappingProxyType` or a small frozen
  mapping helper).
- **Arrays in frozen dataclasses:** the generated `__eq__`/`__hash__` break when a field holds a
  NumPy array (`==` returns an array, and arrays can't be hashed). So data-holding specs (marks,
  anything with `data=`) use `eq=False` and compare by identity. Pure config specs (`Theme`, `Axis`,
  `Scale`, `Ticks`) keep value equality, which makes them comparable and cacheable
  ([ADR 0012](adr/0012-hold-data-by-reference-in-specs.md)).
- **Structural sharing:** replacing a field copies only the containers on the path. Data is stored
  by reference and never copied.

### 3.2 Figure

```python
class Figure(Spec):
    # private fields: _size, _dpi, _theme, _layout, _panels, _title, _data, _legend,
    # _background, _customizers

    def __init__(self, *, size: SizeLike = (8, 5), dpi: float = 100,
                 theme: Theme = themes.default, data: DataLike | None = None) -> None: ...

    def layout(self, layout: Layout | str) -> Self: ...        # "AB;CC" → Mosaic
    def panel(self, key: str, panel: Panel[Any]) -> Self: ...  # without a layout: panel(panel)
    def add(self, *layers: Mark[Cartesian]) -> Self: ...       # single-panel shorthand
    def theme(self, theme: Theme) -> Self: ...
    def title(self, text: str | Title) -> Self: ...
    def legend(self, legend: FigureLegend) -> Self: ...
    def shared_color_scale(self, scale: ColorScale, panels: Iterable[str] | None = None) -> Self: ...
    def customize(self, fn: Callable[[MplFigure], None]) -> Self: ...
    def render(self) -> RenderedFigure: ...
    def save(self, path: str | PathLike[str], **options: Unpack[SaveOptions]) -> None: ...
    def _repr_mimebundle_(self, include=None, exclude=None) -> dict[str, str]: ...
```

- `Size` accepts inches, centimetres or pixels: `Size(12, 8, unit="cm")`. A plain tuple means inches.
- `Figure.add()` on a single-panel figure sends the layers to its implicit panel:
  `Figure().add(Line(x, y)).save("a.png")`.
- Without a layout, `Figure.panel(panel)` replaces that one panel, whose key is `"main"`
  ([ADR 0017](adr/0017-single-panel-figures.md)).

### 3.3 Layout

```python
Layout = Single | Mosaic | Grid

Mosaic("AB;CC", width_ratios=(2, 1), share_x="col", spacing=Spacing(width=0.1, height=0.1))
Mosaic([["A", "B"], ["C", Mosaic("xy;zz")]])        # nesting → subfigures / nested gridspecs
Grid(rows=3, cols=4, share_x=True, share_y="row")   # keys "r0c0"…, or .panel((0, 1), ...)
```

- Sharing: `bool | Literal["row", "col", "all"] | Iterable[set[str]]` (explicit groups).
- Constrained layout is always on. `tight_layout` is not offered.
- `SubFigure`: a nested `Figure` spec placed in a layout cell → `matplotlib.figure.SubFigure`.
- Insets: `Panel.inset(bounds=(0.6, 0.6, 0.35, 0.35), panel=Panel(...))` → `ax.inset_axes`.
- Twin axes: `Panel.twin_y(Panel(...))`, modelled as a child panel that shares x.

### 3.4 Panel, generic over projection

```python
P = TypeVar("P", bound=Projection, default=Cartesian)   # typing_extensions, for the default on 3.12

class Panel(Spec, Generic[P]):
    # _projection, _layers: tuple[Mark[P], ...], _x: Axis, _y: Axis, _color_scale,
    # _legend, _title, _aspect, _data, _style_overrides, _customizers, _insets, _twins

    def __init__(self, *, data: DataLike | None = None) -> None: ...
    def add(self, *layers: Mark[P]) -> Self: ...
    def x_axis(self, axis: Axis) -> Self: ...
    def x_label(self, text: str) -> Self: ...
    def x_scale(self, scale: Scale | ScaleName) -> Self: ...
    def x_limits(self, low: float | None = None, high: float | None = None) -> Self: ...
    # ... y_* equivalents
    def title(self, text: str | Title) -> Self: ...
    def legend(self, legend: Legend | None) -> Self: ...
    def color_scale(self, scale: ColorScale) -> Self: ...
    def colorbar(self, colorbar: Colorbar) -> Self: ...
    def aspect(self, aspect: Aspect) -> Self: ...
    def grid(self, visible: bool = True, *, which: Literal["major", "minor", "both"] = "major") -> Self: ...
    def style(self, **overrides: Unpack[PanelStyleOverrides]) -> Self: ...
    def inset(self, bounds: Bounds, panel: Panel[Any]) -> Self: ...
    def twin_y(self, panel: Panel[P]) -> Self: ...
    def customize(self, fn: Callable[[Axes], None]) -> Self: ...

    @staticmethod
    def polar() -> Panel[Polar]: ...
    @staticmethod
    def three_d(view: View | None = None) -> Panel3D: ...
```

- `Panel()` is `Panel[Cartesian]`. `Panel3D` subclasses it and adds a z axis.
- `Line` is `Mark[Cartesian | Polar]`, `Surface` is `Mark[ThreeD]`, `Image` is `Mark[Cartesian]`.
  Adding a 3D mark to a 2D panel is a **type error**.
- `Mark` is **contravariant** in its projection, so a `Mark[Cartesian | Polar]` is accepted where a
  `Mark[Cartesian]` is required. The variance is declared with an explicit `TypeVar`, not inferred
  from PEP 695 syntax ([ADR 0010](adr/0010-type-projections-with-generic-panels.md)).
- The check is static only; the render step validates projections again at runtime.

### 3.5 Axis, Scale, Ticks

```python
Axis(
    label="Time",
    scale=Log(base=10),         # Linear | Log | SymLog(linear_threshold=1) | Logit | FunctionScale(forward, inverse)
    limits=Limits(0, None),     # None = automatic on that side
    ticks=Ticks(major=MultipleOf(5), minor=AutoMinor(4)),
    format=TickFormat.percent(decimals=0),  # Percent, Scientific, Engineering(unit="Hz"), DateFormat, ConciseDate, Fn(callable)
    inverted=False,
    visible=True,
    position="bottom",
)
```

Date, category and unit axes are never configured by type: the pipeline infers them from the data
through matplotlib's units registry (see §4). `Ticks` and `TickFormat` compile to matplotlib
`Locator` and `Formatter` objects. Common ones are wrapped; `RawLocator(obj)` and `RawFormatter(obj)`
cover the rest.

### 3.6 Style value types and naming

One module defines the shared vocabulary:

```python
Color = str | tuple[float, float, float] | tuple[float, float, float, float] | RGBA
LineStyle = Literal["solid", "dashed", "dotted", "dashdot", "none"] | Dashes   # Dashes(on_off=(4, 2), offset=0)
MarkerShape = Literal["circle", "square", "triangle_up", "triangle_down", "triangle_left",
                      "triangle_right", "diamond", "thin_diamond", "plus", "cross", "star",
                      "hexagon", "pentagon", "octagon", "point", "pixel", "none"] | PathMarker
Hatch = Literal["diagonal", "back_diagonal", "cross", "grid", "dots", "small_dots",
                "horizontal", "vertical", "stars"]
CapStyle = Literal["butt", "round", "projecting"]
JoinStyle = Literal["miter", "round", "bevel"]
DrawStyle = Literal["default", "steps_pre", "steps_mid", "steps_post"]
```

- Translation to matplotlib names lives in one place: `render/translate.py`.
- Keyword style: **flat keywords with consistent prefixes** (`line_*`, `edge_*`, `fill_*`,
  `marker_*`) via `Unpack[TypedDict]`, checked at runtime too. Unprefixed names are the
  aesthetics (`color`, `size`, `opacity`, `marker`), and `color` is always the mark's main colour;
  no prefixed keyword duplicates one ([ADR 0018](adr/0018-flat-prefixed-style-keywords.md)).
  Grouped objects (`edge=Stroke(...)`) may be added after 1.0 as an alternative input.
- Marker sizes (`Scatter(size=...)`, `marker_size`) are areas in points², as matplotlib's
  `scatter(s=...)` ([ADR 0019](adr/0019-marker-size-is-area.md)).

```python
class StrokeOptions(TypedDict, total=False):
    line_width: float
    line_style: LineStyle
    cap_style: CapStyle
    join_style: JoinStyle

class Line(Mark[Cartesian | Polar]):
    def __init__(self, x: Channel, y: Channel, *, color: Color | None = None,
                 label: str | None = None, opacity: float | None = None, z_order: float | None = None,
                 data: DataLike | None = None, mpl_kwargs: Mapping[str, object] | None = None,
                 **stroke: Unpack[StrokeOptions]) -> None: ...
```

---

## 4. Data layer

**Principle: resolve references, never convert values.** Matplotlib supports datetimes, categories,
units (pint, astropy) and masked arrays through its units registry (`matplotlib.units.registry`). If
we call `np.asarray()` ourselves, datetimes become objects or floats, quantities lose their units and
categoricals lose their order. So we pass the original objects straight through to the matplotlib call.

### 4.1 Channels

```python
Channel = ArrayLike | ColumnRef | str
```

- `ArrayLike`: lists, tuples, NumPy arrays, masked arrays, pandas Series/Index, polars Series,
  xarray DataArrays, pint Quantities, sequences of `datetime`, `np.datetime64`, `Decimal`, anything
  with `__array__` or `__len__` plus `__getitem__`.
- `col("price")`: an explicit column reference.
- A bare `str` in a **positional** channel (`x`, `y`, `z`, `u`, `v`, …) is a column name and
  requires data in scope; without data the library raises a clear error. Literal categorical values
  must be given as a list (`["a"]`).

### 4.2 Data sources and resolution

```python
class DataSource(Protocol):
    def column(self, name: str) -> object: ...   # returns the native column object, unconverted
    def has(self, name: str) -> bool: ...
    def names(self) -> Sequence[str]: ...         # for error messages
    def __len__(self) -> int: ...
```

Adapters, picked by duck typing in this order (`as_source` in `data/sources.py`):

1. Objects that implement `DataSource` themselves, used as they are.
2. pandas DataFrame: `df[name]` (keeps the Series: index and categorical order survive).
3. polars DataFrame: `df.get_column(name)`, the polars Series unconverted (ADR 0022). ADR 0005
   still allows a conversion here, the only place one may happen, if a polars type ever needs it.
4. xarray Dataset: data variables and coordinates. Checked before mappings, because a Dataset is
   also a mapping of its data variables alone.
5. `Mapping[str, ArrayLike]`.
6. NumPy structured or record arrays (columns are views).
7. Fallback: anything with `__getitem__(str)` (matplotlib's own `data=` contract).

Anything else, such as a single Series, a list or a polars LazyFrame, is rejected with a hint.

Optional libraries are detected through `sys.modules` and never imported unless the user already did.

The adapters are hand-written; figwright does not use narwhals (ADR 0021).

**Resolution order:** mark `data=` overrides panel `data=`, which overrides figure `data=`. The
innermost table is the only one searched: a column missing from a mark's own `data=` is an error,
even if the panel's or the figure's table has it. `data=` is wrapped by `as_source` when the spec is
built, so a non-table fails there; columns are looked up at render time.

### 4.3 Mapped vs. constant aesthetics

`color`, `size`, `opacity` and `marker` can be either a constant or mapped from data.

```python
Scatter("x", "y", color="steelblue")      # constant
Scatter("x", "y", color=col("species"))   # mapped, categorical → palette
Scatter("x", "y", color=col("temp"))      # mapped, numeric → colormap + norm
Scatter(x, y, color=temps_array)          # mapped
```

**Rule:** a bare string for an *aesthetic* is always a constant. Mapping requires `col()` or an
array. This differs from positional channels on purpose; document it and make the errors explicit
([ADR 0013](adr/0013-bare-strings-are-constants-for-aesthetics.md)).

- A tuple of 3 or 4 numbers is one RGB(A) colour. Lists and arrays are always data.
- A list of colour names is data: `color=["red", "blue"]` maps two categories through the palette.
  Literal per-point colours need an identity colour scale.
- Categorical or numeric is read from metadata (dtype, element types), never by converting values.
- The spec layer only classifies; colour names are validated at render time.

### 4.4 Data-type coverage matrix

| Type | Handling |
|---|---|
| numeric arrays, lists | pass-through |
| `np.ma.MaskedArray` | pass-through; matplotlib honours masks |
| NaN / None gaps | pass-through; lines break at NaN |
| `datetime`, `date`, `np.datetime64`, pandas Timestamp | pass-through; matplotlib's date converter, plus our `DateFormat` / `ConciseDate` |
| `timedelta` | **not handled by matplotlib** (3.9 to 3.11): `datetime.timedelta` lists raise, NumPy and pandas timedeltas draw as plain numbers; needs figwright's own converter or tick format |
| strings / categoricals | pass-through; `StrCategoryConverter`; pandas `Categorical` order preserved |
| pint / astropy quantities | pass-through; their registered converters |
| `Decimal` | pass-through |
| 2D arrays (images, meshes) | pass-through; `Image` accepts (M,N), (M,N,3), (M,N,4); PIL images via `np.asarray` in the image renderer only |
| xarray DataArray | coordinates used for extent and axis labels in `Image` / `Mesh` / `Contour` |
| polars Series | pass-through (ADR 0022); matplotlib reads it through `np.asarray`. Time-of-day values and strings with nulls fail, for pandas too |

Every mark with positional channels is tested against this matrix.

---

## 5. Marks

### 5.1 Mark base and rendering protocol

```python
P_contra = TypeVar("P_contra", bound=Projection, contravariant=True)

class Mark(Spec, Generic[P_contra]):
    _data: DataSource | None
    _label: str | None
    _z_order: float | None
    _mpl_kwargs: Mapping[str, Any]         # last-resort passthrough, applied after translation

    def channels(self) -> Mapping[str, Channel]: ...          # for resolution and scale training
    def scale_requests(self) -> Sequence[ScaleRequest]: ...   # "I map color from data"
```

Rendering is **not** a method on the mark. `render/dispatch.py` holds a registry so mark classes stay
free of matplotlib and third parties can register renderers for their own marks:

```python
@renderer.register
def _(mark: Scatter, ax: Axes, ctx: DrawContext) -> DrawResult: ...

@dataclass
class DrawResult:
    artists: Sequence[Artist]
    legend_entries: Sequence[LegendEntry]   # handle + label (+ group)
    mappable: ScalarMappable | None         # for colorbars
```

Renderers receive resolved data through `ctx.resolved(mark)` and never resolve anything themselves.

### 5.2 Catalogue mapped to matplotlib

| Module | Marks | matplotlib |
|---|---|---|
| lines | `Line`, `Step`, `Stairs`, `Segments` | `plot`, `step`, `stairs`, `LineCollection` |
| points | `Scatter` | `scatter` |
| bars | `Bar`, `BarH`, `BarLabel` | `bar`, `barh`, `bar_label` |
| areas | `Area`, `AreaX`, `Polygon` | `fill_between`, `fill_betweenx`, `fill` |
| stats | `Histogram`, `Histogram2D`, `HexBin`, `BoxPlot`, `Violin`, `ErrorBar`, `ECDF` | `hist`, `hist2d`, `hexbin`, `boxplot`, `violinplot`, `errorbar`, `ecdf` |
| fields | `Image`, `Mesh`, `Contour`, `ContourFilled`, `Quiver`, `Stream`, `Barbs` | `imshow`, `pcolormesh`, `contour`, `contourf`, `quiver`, `streamplot`, `barbs` |
| triangular | `TriMesh`, `TriContour`, `TriContourFilled` | `tripcolor`, `tricontour`, `tricontourf` |
| reference | `HLine`, `VLine`, `HSpan`, `VSpan`, `AxLine` | `axhline`, `axvline`, `axhspan`, `axvspan`, `axline` |
| distribution | `Pie`, `EventPlot`, `Stem` | `pie`, `eventplot`, `stem` |
| signal | `Spectrogram`, `PSD`, `CSD`, `Coherence`, `AutoCorr`, `CrossCorr` | `specgram`, `psd`, `csd`, `cohere`, `acorr`, `xcorr` |
| three_d | `Surface`, `Wireframe`, `Scatter3D`, `Line3D`, `Bar3D`, `Voxels`, `TriSurface`, `Contour3D` | mplot3d |
| annotation | `Text`, `Annotate`, `Arrow`, `Table` | `text`, `annotate`, `FancyArrowPatch`, `table` |
| raw | `Raw(fn)` | anything |

### 5.3 Position adjustments (grouped and stacked)

Grouped and stacked bars are composition, not special cases in the renderer:

```python
Panel().add(Bars.grouped(Bar(cats, a, label="2025"), Bar(cats, b, label="2026"), gap=0.1))
Panel().add(Bars.stacked(Bar(cats, a), Bar(cats, b)))
Panel().add(Area.stacked(Area(x, a), Area(x, b)))
```

A group or stack is itself a `Mark` that computes offsets and draws its children.

---

## 6. Scales and colour mapping

Mapped aesthetics need **scale training**: the domain is computed across every layer that shares
the scale, before anything is drawn.

```python
ColorScale = Sequential | Diverging | Qualitative
Sequential(colormap="viridis", limits=None, norm=LinearNorm() | LogNorm() | PowerNorm(0.5) | BinnedNorm(edges) | TwoSlopeNorm(center=0))
Diverging(colormap="RdBu_r", center=0)
Qualitative(palette=None, order=None)    # None = theme palette
```

Training scope:

- **Panel** (default for continuous scales): all layers in a panel that map `color` share one norm,
  and the colorbar is correct automatically.
- **Figure**: `Figure.shared_color_scale(Sequential(...), panels={"A", "B"})` gives one norm and one
  colorbar for small multiples.
- **Categorical consistency**: qualitative mappings are trained figure-wide by default, so a
  category gets the same colour in every panel.

`Colorbar(location="right", label=..., panels=...)` attaches to the trained scale's `ScalarMappable`.
Users never fetch a mappable themselves.

Size and marker mappings follow the same mechanism (`SizeScale`, `MarkerScale`).

---

## 7. Themes

### 7.1 Model

```python
@dataclass(frozen=True, slots=True, kw_only=True)
class Theme:
    name: str
    typography: Typography   # family, base_size, title_size, label_size, tick_size, weight, math_font
    palette: Palette         # qualitative colours, sequential colormap, diverging colormap
    figure: FigureStyle      # background, edge
    axes: AxesStyle          # background, spines (left/right/top/bottom), title_location
    grid: GridStyle          # visible, which, axis, color, width, style, opacity
    ticks: TickStyle         # direction, length, width, minor_visible
    lines: LineDefaults      # width, marker_size
    legend: LegendStyle      # frame, location, columns, font_size
    output: OutputStyle      # default dpi, transparent, bbox
    base: Literal["matplotlib_defaults", "none"] = "matplotlib_defaults"

    def with_(self, **changes: Any) -> Theme: ...
```

Built-in themes: `default`, `paper`, `presentation`, `dark`, `minimal`, `classic`.
A registry allows `themes.register(theme)` / `themes.get("company")`.

### 7.2 Compilation and scoping

- `compile(theme) -> dict[str, Any]` returns an rcParams dict. It's a pure function, tested without rendering.
- Rendering, saving and notebook display all run inside `matplotlib.rc_context(compiled)`. Some
  rcParams are read at draw or save time, so `RenderedFigure` keeps the compiled theme and re-enters
  the context for every draw and save.
- **Determinism:** `base="matplotlib_defaults"` starts from `matplotlib.rcParamsDefault`, not the
  live `rcParams`, so a user's `matplotlibrc` or an earlier `plt.style.use` can't leak in.

### 7.3 Precedence (lowest to highest)

matplotlib defaults → theme → panel style overrides → mark keyword arguments → `mpl_kwargs` →
`customize()` callbacks.

---

## 8. Render pipeline

```python
def render(fig: Figure) -> RenderedFigure:
    rc = compile_theme(fig._theme)     # spec fields are read internally (ADR 0016)
    with mpl.rc_context(rc):
        plan = validate(fig)                 # layout keys ↔ panels, projection compatibility, ...
        resolved = resolve_data(plan)        # ColumnRefs → native column objects (no conversion)
        scales = train_scales(resolved)      # color/size/marker domains, per panel or figure
        mpl_fig = build_figure(plan)         # matplotlib.figure.Figure(figsize, dpi, layout="constrained")
        axes = build_layout(mpl_fig, plan)   # mosaic / gridspec / subfigures / insets / twins
        for key, panel in plan.panels:
            ctx = DrawContext(resolved, scales, plan.theme, key)
            results = [draw(layer, axes[key], ctx) for layer in panel._layers]
            apply_axes_config(axes[key], panel, results)   # after drawing: marks may set limits/ticks
            apply_legend(axes[key], panel, results)
            run_customizers(axes[key], panel._customizers)
        apply_figure_decorations(mpl_fig, plan, scales)    # suptitle, figure legend, shared colorbars
        run_customizers(mpl_fig, fig._customizers)
    return RenderedFigure(mpl_fig, axes, rc, spec=fig)
```

- No pyplot: `matplotlib.figure.Figure(...)`, with `FigureCanvasAgg` (or the canvas for the output
  format) attached when saving.
- Axis configuration is applied **after** drawing, because some marks (`imshow`, `boxplot`) set
  limits, ticks or aspect themselves. Explicit user settings must win.
- Legend entries from all `DrawResult`s are deduplicated by label, and mapped-aesthetic legends are
  merged (colour and marker mapped from the same column give one legend).
- Failures are wrapped in `RenderError` with context, for example:
  `Panel 'B', layer 2 (Scatter): column 'tmp' not found; available: temp, time`.
- Later: memoise compiled themes and locators (config specs are hashable).

---

## 9. Output

```python
class RenderedFigure:
    mpl_figure: matplotlib.figure.Figure
    axes: Mapping[str, Axes]                  # escape hatch by key
    rc: Mapping[str, object]                  # re-applied when saving and displaying
    def save(self, path: str | PathLike[str], **options: Unpack[SaveOptions]) -> None: ...
    def to_bytes(self, format: ImageFormat = "png", **options: Unpack[ExportOptions]) -> bytes: ...
    def _repr_mimebundle_(self, include=None, exclude=None) -> dict[str, str]: ...   # svg + png
```

- `Figure.save()` and `Figure._repr_mimebundle_()` render and then forward.
- Saving and display draw inside the figure's rcParams again (`isolated_rc`), because some
  settings are read only when drawing; the user's global rcParams never apply.
- `ImageFormat` lists the formats every supported matplotlib version writes: `png`, `svg`,
  `svgz`, `pdf`, `eps`, `ps`, `pgf`, `jpeg`, `tiff`, `webp`. Without `format`, the file suffix decides.
- `show()` is the one exception to "no pyplot": interactive windows need pyplot's figure manager.
  It lives in `output/interactive.py`, imports pyplot lazily, creates a manager for this one figure
  and leaves no figure registered afterwards.
- Later: `animate(frames: Iterable[Figure] | Callable[[float], Figure])` wrapping `FuncAnimation`.

---

## 10. Escape hatches

From smallest to largest:

1. `mpl_kwargs={...}` on any mark: one missing parameter.
2. `Panel.customize(fn)` and `Figure.customize(fn)`.
3. `Raw(lambda ax, ctx: ...)`: a layer that takes part in legend and z-order.
4. `fig.render().axes["A"]`: full matplotlib after rendering.

---

## 11. Typing strategy

- `kw_only=True` everywhere except obvious positional channels (`Line(x, y)`).
- `Literal` unions for every enum-like value.
- `Self` on all builders.
- `Unpack[TypedDict]` for shared keyword groups.
- `Panel[P]` generics with a contravariant `Mark` for projection safety ([ADR 0010](adr/0010-type-projections-with-generic-panels.md)).
- `@overload` where the return type depends on input (`Panel.three_d()` → `Panel3D`).
- Use matplotlib's inline type hints in `render/`.
- CI runs **ty, pyrefly and mypy**, pinned ([ADR 0006](adr/0006-tooling.md)). A disagreement between them is a signal
  to simplify the types rather than add `# type: ignore`.
- `typing_tests/` holds files that must fail type checking (for example `Panel().add(Surface(...))`),
  asserted in CI: lines marked `# expect-error` must be flagged by all three checkers, and every
  other line must be clean (`uv run python typing_tests/check.py`).

---

## 12. Testing strategy

| Layer | Tests | Speed |
|---|---|---|
| spec | immutability (original unchanged after every builder call), defaults, validation errors; Hypothesis for random builder chains | very fast, no matplotlib |
| data | adapter tests per source type, resolution precedence, the §4.4 matrix × every positional-channel mark | fast |
| theme | `compile()` output snapshots; isolation (changing global `rcParams` doesn't change a render) | fast |
| render (structural) | assert on artists, not pixels: scale names, number of `Line2D`s, legend labels, colorbar norm limits | fast; the main suite |
| render (visual) | image comparison for gallery examples only (`matplotlib.testing.compare`, saved through `save()`; ADR 0015), with a tolerance | slow; marker `visual` |
| typing | positive and negative files under ty, pyrefly and mypy | fast |
| global-state guard | autouse fixture: `plt.get_fignums() == []` and `rcParams` unchanged after every test | free |

Image tests need pinned fonts and FreeType: run them in a fixed container image in CI, with a test
theme that sets `text.hinting` deterministically.

---

## 13. Repository and tooling

- `uv`, src layout, `requires-python >= 3.12` (ADR 0014).
- Matplotlib support window: the latest three minor releases, each tested in CI; shims live in
  `_compat/` ([ADR 0020](adr/0020-support-the-latest-three-matplotlib-minors.md)).
- Ruff: lint + format, rule sets `E, F, I, B, UP, SIM, RUF, PL, D` (Google docstrings).
- Type checking: ty, pyrefly and mypy, all pinned, all required in CI.
- Docs: mkdocs-material + mkdocstrings + a generated gallery. **Every gallery example is also a
  visual test.**
- Optional extras (`[pandas]`, `[polars]`, `[xarray]`, `[units]`) only pull in test and dev
  conveniences. Runtime detection works without them.

---

## 14. Risks

1. **Generic projection typing** may hit checker limitations. Prototype first; fallback is marker protocols.
2. **Field vs. builder-method name collisions.** Proposed solution: private fields,
   public builder methods; to be confirmed by a prototype.
3. **String ambiguity** (column name vs. literal value). The rules in §4.1 and §4.3 work, but need
   excellent error messages.
4. **Matplotlib's surface area is huge**, so `mpl_kwargs` must work on every mark from day one.
5. **Performance:** specs hold references, never copies. Test with ~10⁷ points to make sure
   resolution and scale training make no hidden copies (for example pandas `.to_numpy()` on a large categorical).
6. **Scope creep:** lock the mark list for 1.0; add the rest in 1.x releases.
