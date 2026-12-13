# 0001. Build on matplotlib; never use pyplot's state machine

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

matplotlib's pyplot keeps an implicit global current figure that any call can change.

## Decision

We render with `matplotlib.figure.Figure` directly. pyplot is imported only, and lazily, in
`output/interactive.py` for `show()`, which leaves no figure registered afterwards.

## Consequences

No global figure state; interactive windows need one isolated exception.

## Alternatives considered

Not recorded.
