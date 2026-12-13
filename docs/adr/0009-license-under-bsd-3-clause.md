# 0009. License under BSD-3-Clause

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

The licence has to be chosen before the first commit: once others contribute, changing it needs
every contributor's consent. figwright is a library built on matplotlib and meant to be used
alongside NumPy, pandas, polars and xarray. Most of the scientific Python stack is under permissive
BSD-style licences (NumPy, pandas, SciPy: BSD-3-Clause; matplotlib: a PSF-based licence compatible
with BSD).

## Decision

figwright is licensed under the BSD 3-Clause License. The text is in `LICENSE` at the repository
root, and `pyproject.toml` declares it as the SPDX expression `BSD-3-Clause` with
`license-files = ["LICENSE"]`.

## Consequences

Anyone can use, modify and redistribute figwright, including in closed-source and commercial
software, as long as they keep the copyright notice and disclaimer. The no-endorsement clause
prevents the project or contributor names from being used to promote derived products.
Contributions are accepted under the same licence. Code copied from matplotlib or other
BSD-compatible projects can be included with its notice kept. Copyleft code (GPL, LGPL) cannot be
vendored.

## Alternatives considered

- MIT: almost equivalent in practice, but has no no-endorsement clause and is less common in the
  scientific Python stack.
- Apache-2.0: adds an explicit patent grant, but also a NOTICE-file requirement and more process
  for contributors, which a small library does not need.
- No licence (all rights reserved): would stop others from legally reusing the code.
