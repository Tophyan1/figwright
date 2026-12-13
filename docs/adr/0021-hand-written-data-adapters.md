# 0021. Hand-written data adapters, without narwhals

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

Column references (`col("price")`, or a bare string in a position channel) are resolved through
data adapters (`docs/ARCHITECTURE.md` §4.2). An adapter returns the column as the user's own object,
unconverted, so matplotlib's units registry keeps working. The polars adapter is the single place
where values are converted, because matplotlib does not understand polars' temporal and
categorical types.

narwhals is a compatibility layer over many dataframe libraries: pandas, polars, PyArrow, Modin,
cuDF, DuckDB, Ibis and others. A probe with narwhals 2.31, pandas 3.1 and polars 2.2 showed:

- narwhals has no dependencies of its own.
- For pandas, it returns an equivalent Series: the index and the categorical order survive.
- For polars, it returns the polars Series; its `to_numpy()` gives the same result as polars' own.
  figwright would still write the polars conversion itself.

Its gain is reach, not simpler code for pandas and polars. The extra libraries it reaches are not
matplotlib-native either, so each would need its own conversion.

## Decision

- figwright's data adapters are hand-written, as listed in `docs/ARCHITECTURE.md` §4.2: pandas,
  polars, `Mapping[str, ArrayLike]`, NumPy structured arrays, xarray Dataset, and a fallback for
  anything with `__getitem__(str)`.
- figwright does not use narwhals, as a dependency or as an optional fallback.
- The polars adapter stays the only place where values are converted.

## Consequences

figwright adds no dependency, and each adapter returns exactly the user's object. Dataframe
libraries other than pandas and polars work only through the `__getitem__` fallback, if their
columns are something matplotlib can draw; otherwise users convert them first, for example to
pandas. A user who needs another library can implement the `DataSource` protocol.

This should be reconsidered if users ask for a third dataframe library, or if the adapter code grows
enough that a shared layer would remove more than it adds.

## Alternatives considered

- narwhals as an optional fallback for dataframe types without a hand-written adapter: wider reach,
  but each such type adds a conversion point, and behaviour depends on whether narwhals happens to
  be installed.
- narwhals as a required dependency for all dataframes, pandas and polars included: one code path,
  but a new dependency and an extra layer for the two common cases, with no saving on the polars
  conversion.
