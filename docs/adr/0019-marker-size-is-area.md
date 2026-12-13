# 0019. Marker sizes are areas in points²

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

`Scatter` takes `size`, and other marks will take `marker_size`
([ADR 0018](0018-flat-prefixed-style-keywords.md)). matplotlib measures marker sizes two ways:
`Axes.scatter(s=...)` is the marker's area in points² (default 36), while `Axes.plot(markersize=...)`
and `Line2D` use the diameter in points (default 6). `size` is also an aesthetic that can be mapped
from data ([ADR 0013](0013-bare-strings-are-constants-for-aesthetics.md)), and a mapped size should
make the marker's area, not its diameter, proportional to the value.

## Decision

Every marker size in figwright is an area in points²: `Scatter(size=...)` now, and `marker_size`
on any mark later. Renderers convert to a diameter (the square root) where matplotlib expects
one.

## Consequences

One meaning for marker size across all marks. Values from matplotlib's `scatter(s=...)` carry
over unchanged; values from `plot(markersize=...)` must be squared. A size scale maps data to area,
so markers are perceived in proportion to the data.

## Alternatives considered

- Diameter in points: matches `markersize` and how people often think of size, but scatter values
  from matplotlib would need a square root, and a linear size scale would exaggerate large values.
- matplotlib's own convention per mark (area for `Scatter`, diameter for `Line`): the same name
  would mean different things on different marks.
