# 0003. Use full, typed parameter names

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

matplotlib abbreviates parameter names (`c`, `s`, `ls`, `lw`), which is one of the four problems
this project exists to fix.

## Decision

The public API never uses matplotlib abbreviations. Enum-like values are `Literal` unions.
Translation to matplotlib names lives only in `render/translate.py`.

## Consequences

Abbreviations exist only inside the translation tables in `render/`.

## Alternatives considered

Not recorded.
