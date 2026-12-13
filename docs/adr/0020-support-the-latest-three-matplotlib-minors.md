# 0020. Support the latest three minor releases of matplotlib

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

figwright renders through matplotlib and needs a minimum version. Its renderers rely on
matplotlib's inline type hints (`py.typed`), shipped since 3.8. matplotlib's minor releases have
slowed: 3.9 (May 2024), 3.10 (December 2024), 3.11 (June 2026). A time-based window such as
SPEC 0's two years would leave only 3.11 today.

A probe drew the same data with matplotlib 3.9.4, 3.10.9 and 3.11.2 on Python 3.12, NumPy 2.5 and
pandas 3.1, through `matplotlib.figure.Figure` without pyplot. All three ship type hints and handle
dates and pandas categoricals. None handles timedeltas: a list of `datetime.timedelta` raises
`TypeError`, and NumPy or pandas timedeltas are drawn as plain numbers without time units.

## Decision

- figwright supports the latest three minor releases of matplotlib: `matplotlib>=3.9` today.
- When matplotlib releases a new minor version, the oldest one is dropped at figwright's next
  release, and the lower bound in `pyproject.toml` rises with it.
- CI runs the test suite against every supported minor release, not only the newest.
- Differences between supported versions are handled in `figwright/_compat/`, never inline.

## Consequences

Users on matplotlib versions up to about two and a half years old can use figwright. Every
renderer must work on the oldest supported minor release, which CI checks. Timedeltas need
figwright's own handling on every supported version; the choice of window does not change that.

## Alternatives considered

- The latest two minor releases (`>=3.10`): less to test, but drops users still on 3.9.
- Minors released in the last two years (SPEC 0 style): with the current release pace, a single
  version.
