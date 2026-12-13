# 0004. Scope themes to a figure

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

Consistent styling in matplotlib needs extra libraries or mutates global `rcParams`.

## Decision

A `Theme` is a typed dataclass compiled to an rcParams dict and applied through `rc_context` during
render, save and notebook display only, starting from `rcParamsDefault`.

## Consequences

User `matplotlibrc` files and `plt.style.use` calls can't leak into output.

## Alternatives considered

Not recorded.
