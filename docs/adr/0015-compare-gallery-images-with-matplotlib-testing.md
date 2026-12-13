# 0015. Compare gallery images with matplotlib.testing.compare

- **Status:** Accepted
- **Date:** 2026-12-13
- **Deciders:** project maintainer

## Context

Every gallery example is also a visual test, run with the `visual` marker in a pinned CI image.
The image must be the one a user gets: rendered and saved through figwright's own `save()`, inside
the figure's theme context ([ADR 0004](0004-scope-themes-to-a-figure.md)).

pytest-mpl 0.17.0 wraps each test in `plt.style.context("classic", after_reset=True)`, switches the
backend through pyplot and calls `savefig` on the returned figure itself. Drawing then happens
under its style rather than figwright's theme context, unless the test returns a wrapper object
whose `savefig` calls figwright's `save()`.

## Decision

Visual tests call `matplotlib.testing.compare.compare_images` directly. A small harness in the test
suite runs every gallery example, saves it with figwright's `save()`, compares it with a committed
baseline PNG under a tolerance, and provides a pytest option that regenerates the baselines.

## Consequences

The tested image goes through the same save path and theme context as user code. No test plugin
or extra dependency, and no pyplot backend switching. The harness is ours to maintain, including
baseline regeneration; there is no HTML summary report or hash mode.

## Alternatives considered

- pytest-mpl: ready-made baseline generation, HTML reports and hash mode, but bypasses figwright's
  save path unless every test returns a wrapper with its own `savefig`.
