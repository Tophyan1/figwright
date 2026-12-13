# 0010. Type projections with generic panels and contravariant marks

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

Adding a 3D mark to a 2D panel, or an image to a polar panel, should be a type error at the call
site. A mark can support several projections (`Line` works on Cartesian and polar panels), and
`Panel()` without arguments should be a Cartesian panel. All three type checkers must agree
([ADR 0006](0006-tooling.md)).

A spike (`spike/projection/`) checked 5 valid and 6 invalid cases under mypy 2.4.1 (`--strict`),
pyrefly 1.5.3 (preset `strict`) and ty 1.4.0. With an explicitly contravariant `Mark`, all three
accept every valid case and reject every invalid one. With PEP 695 syntax and the type parameter
unused, all three infer `Mark` as covariant and reject `Line` on a Cartesian panel.

## Decision

- Projections are marker classes: `Cartesian`, `Polar`, `ThreeD`, subclasses of `Projection`.
- `Mark` is generic over the projections it supports and **contravariant**, declared with an
  explicit `TypeVar("P_contra", bound=Projection, contravariant=True)`. `Line` is
  `Mark[Cartesian | Polar]`, so it is accepted wherever a `Mark[Cartesian]` or `Mark[Polar]` is.
- `Panel` is generic and invariant over its projection, with `Cartesian` as the default:
  `typing_extensions.TypeVar("P", bound=Projection, default=Cartesian)`, because PEP 696 syntax
  needs Python 3.13. `Panel.add(*layers: Mark[P])`.
- `Panel3D` subclasses `Panel[ThreeD]`; `Panel.polar()` returns `Panel[Polar]`.

## Consequences

Projection errors show at the call site, e.g. `Argument 1 to "add" of "Panel" has incompatible
type "Surface"; expected "Mark[Cartesian]"`. The checks are static only: the render step validates
projections again at runtime for untyped callers. These type parameters use old-style `TypeVar`s
rather than PEP 695 syntax. `Panel()` assigned to a `Panel[Polar]` annotation is accepted, because
the checker infers the type parameter from the annotation.

## Alternatives considered

- PEP 695 syntax with a method that takes `P` as a parameter, so that contravariance is inferred:
  works under all three checkers, but the variance then depends on a method that exists only for
  that purpose, and removing it breaks typing with no visible cause.
- Marker protocols (`class Line(Mark, CartesianCompatible, PolarCompatible)`) with `add()` typed on
  the protocol: not needed once generics worked, and more boilerplate per mark.
