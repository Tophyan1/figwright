# 0005. Resolve data, never convert it

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

matplotlib's units registry (dates, categories, pint and so on) only works on the user's original
objects.

## Decision

We pass users' original data objects to matplotlib. The only conversion is in the polars adapter.

## Consequences

No `np.asarray` on user data outside the polars adapter.

## Alternatives considered

Not recorded.
