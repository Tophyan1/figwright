# 0008. Name the package figwright

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

The project needs a name that is free on PyPI and that will not need changing as the library grows.
The obvious descriptive names (`plotkit`, `plotspec`, `figkit`, `plotsmith`) are taken on PyPI, as
are most single English words.

## Decision

The distribution and import package are both named `figwright`. A "wright" is a maker (playwright,
shipwright): the name suggests figures built deliberately and precisely, without naming a single
feature.

## Consequences

The import is `import figwright`. The name has to be claimed on PyPI before it is taken: PyPI can
still refuse a free name that is too similar to an existing project, and GitHub and conda-forge are
checked separately.

## Alternatives considered

- `figspec`: the most descriptive, but "spec" also reads as test specs or a schema library.
- `mplspec`, `mplwright`: tie the name to matplotlib.
- `figsmith`, `figcraft`: similar meaning, less distinctive.
- `typlot`, `typedplot`: name one feature only.
