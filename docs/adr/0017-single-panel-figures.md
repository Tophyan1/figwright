# 0017. A figure without a layout has one panel, keyed "main"

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

`Figure.add()` sends layers to the implicit panel of a figure without a layout, and
`Figure.panel(key, panel)` places panels into the cells of a layout. Without a layout there is no
way to configure that implicit panel (axis labels, limits, title). The panel also needs a key:
`RenderedFigure.axes` is keyed by panel, and error messages name the panel key.

## Decision

- `Figure.panel(panel)`, without a key, replaces the one panel of a figure without a layout,
  including layers added earlier with `Figure.add()`. The keyed form `Figure.panel(key, panel)`
  arrives with layouts.
- That panel's key is `"main"`: `fig.render().axes["main"]`, and messages such as
  `Panel 'main', layer 1 (Line): ...`.

## Consequences

Single-panel figures read naturally:
`Figure().panel(Panel().x_label("Time (s)")).add(Line(t, y))`. With layouts, `panel()` takes
either one argument (no layout) or two (a layout cell); passing a key-less panel to a figure with
a layout, or a keyed one to a figure without, is an error. A mosaic may still use `"main"` as one
of its own keys.

## Alternatives considered

- `Figure(panel=...)`: a constructor argument with no builder, unlike every other setting.
- Always keyed, even without a layout (`.panel("A", ...)`): the key would be arbitrary and
  meaningless for single-panel figures.
- Key `"A"`: matches the first mosaic letter, but reads worse in error messages.
