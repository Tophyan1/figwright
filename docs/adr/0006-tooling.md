# 0006. Tooling

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

A typed library on Python 3.12+. ty and pyrefly are young; mypy is the reference checker most users
and downstream projects run, so the public API must type-check cleanly under it too.

## Decision

uv, Ruff, ty, pyrefly **and** mypy (all three type checkers required in CI, all pinned), pytest.
Python 3.12+ assumed.

## Consequences

The typing tests (positive and negative) run under all three checkers. A disagreement between any of
them is a signal to simplify the types rather than add `# type: ignore`. Typing patterns that rely on
advanced generics must be confirmed under all three.

## Alternatives considered

Not recorded.
