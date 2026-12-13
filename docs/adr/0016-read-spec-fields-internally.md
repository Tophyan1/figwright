# 0016. Read spec fields internally; no public read API yet

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

Spec fields are private and builder methods take the public names
([ADR 0011](0011-private-fields-and-builder-methods.md)): `Figure.theme(...)` is a builder, so
`fig.theme` cannot also be the current theme. The render pipeline, theme compilation and output
still need to read every field. It is not yet known what, if anything, users need to read back
from a spec; inspecting the rendered result is already possible through `fig.render()`.

## Decision

- figwright's own code (`render`, `theme`, `output` and the specs themselves) reads spec fields
  directly by their underscore names, for example `panel._layers`.
- Specs have no public read API for now. The public API review before 1.0 revisits this.
- User code that needs to inspect a figure renders it and uses the matplotlib objects of
  `RenderedFigure`.

## Consequences

Fields are typed attributes, so all three type checkers check the names and types of every read,
unlike the field names passed to `Spec._evolve`. Renaming a field touches every reader, all inside
the package. Adding a public read API later is not a breaking change. Third-party code that reads
underscore fields does so without any compatibility promise.

## Alternatives considered

- A typed read-only view per spec (`line.props.label`): a second class per spec to keep in step
  with its fields.
- Builders that also act as getters (`title()` returns the value, `title("A")` a copy): overloads
  on every builder, and `label()` reads almost the same as `label(None)`, which clears the label.
