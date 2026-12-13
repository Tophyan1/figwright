"""Fixtures shared by every test."""

import sys
from collections.abc import Iterator

import pytest


def _rc_snapshot() -> dict[str, object] | None:
    """Return the global rcParams as stored, or None if matplotlib is not imported.

    Reads the raw dict so that no value is resolved: reading ``rcParams["backend"]`` through the
    mapping API would pick a backend and import pyplot.
    """
    matplotlib = sys.modules.get("matplotlib")
    if matplotlib is None:
        return None
    return dict(dict.items(matplotlib.rcParams))


@pytest.fixture(autouse=True)
def _no_global_matplotlib_state() -> Iterator[None]:
    """Fail a test that leaves pyplot figures open or changes the global rcParams.

    Does not import matplotlib itself, so tests that never touch it run without it.
    """
    before = _rc_snapshot()
    yield
    pyplot = sys.modules.get("matplotlib.pyplot")
    if pyplot is not None:
        assert pyplot.get_fignums() == [], "a test left pyplot figures open"
    after = _rc_snapshot()
    if before is not None and after is not None:
        changed = sorted(
            key for key in before.keys() | after.keys() if before.get(key) != after.get(key)
        )
        assert changed == [], f"a test changed the global rcParams: {changed}"
