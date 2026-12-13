# 0018. Style marks with flat prefixed keywords; `color` is always the main colour

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

Marks have many style options: the width and dash pattern of a line, the edge of a marker or bar,
the hatch of a fill. They must have full, typed names ([ADR 0003](0003-use-full-typed-parameter-names.md))
and complete in an editor. Some properties are aesthetics that can be one constant or mapped from
data: `color`, `size`, `opacity` and `marker`
([ADR 0013](0013-bare-strings-are-constants-for-aesthetics.md)). A spike (`spike/specs/`) typed a
mark's style options as `**stroke: Unpack[StrokeOptions]` under ty, pyrefly and mypy; ty 1.4.0
does not report unknown keys there, so marks also check them at runtime
([ADR 0011](0011-private-fields-and-builder-methods.md)).

## Decision

- Style options are flat keyword arguments whose prefix names the part they style: `line_*` (a
  stroke drawn as a line), `edge_*` (the outline of a marker, bar or area), `fill_*` (the inside
  of an area) and `marker_*` (the markers on a line). Examples: `line_width`, `line_style`,
  `edge_color`, `edge_width`, `fill_hatch`, `marker_size`.
- Shared groups of keywords are `TypedDict`s taken with `Unpack`, and every mark checks the
  keywords it receives at runtime.
- Unprefixed names are the aesthetics: `color`, `size`, `opacity`, `marker`. They take a constant,
  and where the mark supports it, a mapping from data. `color` is always the mark's main colour:
  the line of a `Line`, the markers of a `Scatter`, the fill of a `Bar` or `Area`.
- A mark has one name per property: no prefixed keyword duplicates an aesthetic, so there is no
  `line_color` beside `color`.
- Grouped objects (`edge=Stroke(color="k", width=1)`) may be added after 1.0 as an alternative
  input, not instead of the flat keywords.

## Consequences

`Line(t, y, color="steelblue", line_style="dashed")` and
`Scatter("a", "b", color=col("species"), edge_color="black")` use the same word for the colour
that matters most, and a `Line` can later map `color` from data without a second name. Signatures
are long, but every keyword completes and type-checks. A prefix tells the reader which part of the
mark changes; the unprefixed names are the ones that can be mapped.

## Alternatives considered

- Grouped objects only (`edge=Stroke(...)`, `marker=Marker(...)`): structured, but more types to
  learn and import for everyday plots.
- Prefixed main colours (`Line(line_color=...)` beside `Scatter(color=...)`): matches matplotlib's
  per-artist names, but the main colour would be named differently per mark, and mapping a line's
  colour later would add a second name for the same property.
