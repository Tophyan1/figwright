# 0002. Add layers with `.add()`

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

The choice was between `.add(Line(...))` and per-mark methods like `.line(...)`.

## Decision

We use `.add(*layers)` with mark classes.

## Consequences

New marks never grow the `Panel` class, and third-party marks work the same way as built-in ones.
Discoverability comes from the `figwright.marks` namespace rather than method completion.

## Alternatives considered

- Per-mark methods on `Panel` (`.line(...)`): every new mark grows `Panel`, and third-party marks
  can't take part on equal terms.
