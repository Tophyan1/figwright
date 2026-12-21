# Architecture decision records

One decision per file, `NNNN-<title>.md`. After acceptance a record is never edited: write a new
ADR that supersedes it.

New decisions take the next free number.

| ADR | Decision | Status |
|---|---|---|
| [0001](0001-build-on-matplotlib-without-pyplot-state.md) | Build on matplotlib; never use pyplot's state machine | Accepted |
| [0002](0002-add-layers-with-add.md) | Layers are added with `.add()` | Accepted |
| [0003](0003-use-full-typed-parameter-names.md) | Full, typed parameter names | Accepted |
| [0004](0004-scope-themes-to-a-figure.md) | Themes are scoped to a figure | Accepted |
| [0005](0005-resolve-data-never-convert.md) | Resolve data, never convert it | Accepted |
| [0006](0006-tooling.md) | Tooling | Accepted |
| [0007](0007-coverage-target.md) | Coverage target | Accepted |
| [0008](0008-name-the-package-figwright.md) | Name the package figwright | Accepted |
| [0009](0009-license-under-bsd-3-clause.md) | License under BSD-3-Clause | Accepted |
| [0010](0010-type-projections-with-generic-panels.md) | Type projections with generic panels and contravariant marks | Accepted |
| [0011](0011-private-fields-and-builder-methods.md) | Specs have private fields and public builder methods | Accepted |
| [0012](0012-hold-data-by-reference-in-specs.md) | Hold data by reference; data-holding specs compare by identity | Accepted |
| [0013](0013-bare-strings-are-constants-for-aesthetics.md) | Bare strings are constants for aesthetics and column names for positions | Accepted |
| [0014](0014-require-python-3-12.md) | Require Python 3.12 or newer | Accepted |
| [0015](0015-compare-gallery-images-with-matplotlib-testing.md) | Compare gallery images with `matplotlib.testing.compare` | Accepted |
| [0016](0016-read-spec-fields-internally.md) | Read spec fields internally; no public read API yet | Accepted |
| [0017](0017-single-panel-figures.md) | A figure without a layout has one panel, keyed "main" | Accepted |
| [0018](0018-flat-prefixed-style-keywords.md) | Style marks with flat prefixed keywords; `color` is always the main colour | Accepted |
| [0019](0019-marker-size-is-area.md) | Marker sizes are areas in points² | Accepted |
| [0020](0020-support-the-latest-three-matplotlib-minors.md) | Support the latest three minor releases of matplotlib | Accepted |
| [0021](0021-hand-written-data-adapters.md) | Hand-written data adapters, without narwhals | Accepted |
| [0022](0022-polars-columns-are-not-converted.md) | polars columns are passed to matplotlib unconverted | Accepted |
