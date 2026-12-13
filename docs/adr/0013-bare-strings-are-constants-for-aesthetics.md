# 0013. Bare strings are constants for aesthetics and column names for positions

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

`color`, `size`, `opacity` and `marker` can be one constant or mapped from data. A string can be
a colour (`"steelblue"`) or a column name (`"species"`), and `color="steelblue"` must never be
read as a column. Positional channels (`x`, `y`, ...) normally name columns. A spike
(`spike/aesthetics/`) tested the rule with pandas and polars data and checked the error messages.

## Decision

- **Aesthetics:** a bare string is always a constant. Mapping needs `col("name")` or an array.
- **Positional channels:** a bare string is a column name and needs data in scope. A single
  category value is passed as a list (`x=["a"]`).
- **RGB(A) tuples:** a tuple of 3 or 4 numbers is one colour. Lists and arrays are always data.
- **Lists of colour names** are data like any other list: `color=["red", "blue"]` maps two
  categories through the palette. Literal per-point colours need an explicit identity colour
  scale.
- Whether a mapping is categorical or numeric is read from metadata (dtype, pandas category,
  polars Categorical/Enum/String, element types of a list), never by converting the values.
- The spec layer only classifies. Colour names are validated at render time, where matplotlib is
  available.

## Consequences

Aesthetics and positions treat strings differently on purpose, so the errors must explain it,
for example: `Scatter(color='species') is not a colour. There is a column 'species': to colour by
it, use color=col('species').` Data for exactly 3 or 4 points passed as a tuple is read as a
colour: it renders in that colour if the numbers form a valid colour, and fails with an error
otherwise. The type checker cannot tell the two readings of a tuple apart. Users coming from
matplotlib's `c=` must use the identity scale for literal colours.

## Alternatives considered

- Treat a bare string as a column when the data has one with that name: the meaning of
  `color="red"` would depend on the data.
- RGB colours through a wrapper (`RGB(0.1, 0.2, 0.3)`), with tuples always data: exact, but more
  verbose and unlike matplotlib.
- A list whose values are all valid colour names is drawn literally: the same code would behave
  differently depending on the values.
- A separate `colors=` parameter for literal colours: two parameters for one aesthetic, and a
  conflict when both are given.
