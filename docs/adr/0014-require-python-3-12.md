# 0014. Require Python 3.12 or newer

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

[ADR 0006](0006-tooling.md) assumed Python 3.12+ without settling it. The candidates were 3.11,
3.12 and 3.13. NumPy 2.5 already requires Python 3.12, so supporting 3.11 would need a test leg on
an older NumPy. Python 3.13 adds PEP 696 syntax for type parameter defaults, but
[ADR 0010](0010-type-projections-with-generic-panels.md) already gets `Panel`'s `Cartesian` default
from `typing_extensions.TypeVar`, and its contravariant `Mark` needs an explicit `TypeVar` on any
version. The package is not yet published, so raising the minimum later costs little.

## Decision

`requires-python = ">=3.12"`. PEP 695 generic syntax is allowed where it does not conflict with
ADR 0010. The minimum is reviewed before each release, against the Python versions that NumPy and
matplotlib still support.

## Consequences

Type parameter defaults keep using `typing_extensions`. CI tests 3.12 as the oldest version.
Users on 3.11 or older cannot install figwright.

## Alternatives considered

- 3.11: wider audience, but needs an older NumPy in CI and old-style `TypeVar`s throughout.
- 3.13: PEP 696 syntax for `Panel`'s default, which `typing_extensions` already covers; would drop
  3.12 users for little gain.
