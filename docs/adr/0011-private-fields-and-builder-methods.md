# 0011. Specs have private fields and public builder methods

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

Specs are frozen, slotted, keyword-only dataclasses with a fluent API. Field names collide with
builder method names: a panel has a title and a `.title()` method. The public constructor should
take public names (`Line(x, y, label=...)`) and stay fully typed under all three type checkers
([ADR 0006](0006-tooling.md)).

A spike (`spike/specs/`) showed that `dataclasses.replace` cannot work with this design: it calls
the class with the field names (`cls(_label=...)`), which the public `__init__` rejects.

## Decision

- Spec fields have a leading underscore. The public API is the explicit `__init__` and the builder
  methods, which return `Self`.
- A `Spec` base class provides two helpers: `_init(**values)` sets every field once from the public
  `__init__` and rejects missing or unknown fields; `_evolve(**changes)` returns a shallow copy with
  some fields replaced. Builders use `_evolve`, never `dataclasses.replace`.
- `Spec` declares `__dataclass_fields__` as a `ClassVar`, so `dataclasses.fields(self)` type-checks
  in the base class.
- Marks that take style keywords through `Unpack[TypedDict]` also check those keywords at runtime
  and suggest the closest valid name.

## Consequences

Public signatures are fully typed. Inside builder methods, field names and types passed to
`_evolve` are checked at runtime and by the immutability tests, not by the type checkers.
`repr()` and `dataclasses.fields()` still work and show the underscore names. The runtime keyword
check is needed because ty 1.4.0 does not report unknown keys passed to `**kwargs:
Unpack[TypedDict]` (mypy and pyrefly do), and without it a misspelt keyword such as `line_colour`
would be silently ignored.

## Alternatives considered

- Public field names with differently named builders (`with_title()`): every builder gets a prefix
  and the API reads worse.
- `dataclasses.replace` with the generated `__init__`: the public constructor would take
  underscore names.
- Plain slotted classes without dataclasses: loses `fields()`, `repr` and the generated
  immutability for little gain.
