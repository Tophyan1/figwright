# 0012. Hold data by reference; data-holding specs compare by identity

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

Specs are frozen dataclasses, and marks hold user data: NumPy arrays, pandas and polars Series,
lists, masked arrays. The generated `__eq__` and `__hash__` break on arrays: `==` raises "the truth
value of an array is ambiguous" and arrays cannot be hashed. Data must never be copied
([ADR 0005](0005-resolve-data-never-convert.md)).

A spike (`spike/specs/`) checked a frozen, slotted mark holding each of those types through a chain
of builder calls.

## Decision

- Data-holding specs (marks, anything with `data=`) use `eq=False`: they compare and hash by
  identity.
- Pure configuration specs (`Theme`, `Axis`, `Scale`, `Ticks`) keep value equality and are
  hashable.
- Specs store the user's objects by reference. Builders copy only the spec itself; unchanged
  fields, data included, are shared with the original.
- Option dictionaries such as `mpl_kwargs` are not data: they are copied once into a read-only
  `MappingProxyType`, so later changes to the caller's dict have no effect.

## Consequences

After any number of builder calls a mark holds the same data object (`is`, and `np.shares_memory`
for NumPy). Two marks built from the same arguments compare unequal; tests compare their fields
instead. Configuration specs can be used as cache keys.

## Alternatives considered

- Value equality that compares arrays elementwise: expensive on large data, and ambiguous for
  types with their own `==` semantics.
- Wrapping data in an identity-comparing holder: the same result with an extra type.
