# 0022. polars columns are passed to matplotlib unconverted

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

ADR 0005 makes the polars adapter the only place where figwright may convert values. The
architecture planned to use it: polars temporal and categorical columns would become NumPy or
pandas equivalents there, on the assumption that matplotlib cannot draw them.

A probe with polars 2.2 drew each polars column type with `Axes.plot` and `Axes.scatter`, on
matplotlib 3.9.4 and 3.11.2, both as the raw Series and after `Series.to_numpy()`:

- Both forms draw, with the same axis converter and ticks: Int, Float and Int with nulls, Boolean,
  Datetime (with and without a time zone), Date, Duration, String, Categorical, Enum and Decimal.
  matplotlib calls `np.asarray` on the Series itself, which gives the same arrays as `to_numpy()`.
- Both forms fail the same way for Time, and for String with nulls. pandas strings with nulls fail
  too, so this is not specific to polars.
- Neither keeps the category order of an Enum. matplotlib orders categories by first appearance.

## Decision

- The polars adapter returns `DataFrame.get_column(name)`, the polars Series, unconverted, like
  every other adapter.
- figwright converts no data values anywhere for now. ADR 0005 still allows a conversion in the
  polars adapter, should a polars type need one in the future.

## Consequences

Every adapter behaves the same way, and the polars dtype (such as an Enum's categories) stays
available to the scales that 0.5 adds. Category order, time-of-day values, strings with nulls and
durations are not fixed by converting polars columns; they need figwright's own handling for every
data source alike.

## Alternatives considered

- Convert temporal and categorical columns with `to_numpy()`, as first planned: the same drawing
  result today, but the adapter would lose the polars dtype.
