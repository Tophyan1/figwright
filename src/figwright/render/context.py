"""What renderers receive and return, and the rcParams scope of a render."""

from collections.abc import Generator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, cast

import matplotlib as mpl
from matplotlib.artist import Artist

from figwright.data.sources import DataSource

__all__ = ["DrawContext", "DrawResult", "isolated_rc"]


@dataclass(frozen=True, slots=True, kw_only=True)
class DrawContext:
    """Where a mark is being drawn, for renderers and their error messages.

    Attributes:
        panel_key: The key of the panel, for example ``"main"``.
        layer: The 1-based position of the mark among the panel's layers.
        data: The data that column references are read from: the mark's own, else the panel's, else
            the figure's, or ``None`` if there is none.
    """

    panel_key: str
    layer: int
    data: DataSource | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class DrawResult:
    """What a renderer drew.

    Attributes:
        artists: The matplotlib artists the mark created.
    """

    artists: Sequence[Artist]


@contextmanager
def isolated_rc(rc: Mapping[str, object]) -> Generator[None, None, None]:
    """Apply ``rc`` on top of matplotlib's defaults, for the duration of the block only.

    Global ``rcParams`` are never changed: the user's own settings do not leak into a figure, and
    the figure's settings do not leak out (hard rule: themes never touch global ``rcParams``).

    Args:
        rc: rcParams to apply on top of the defaults, for example a compiled theme.

    Yields:
        Nothing; the settings apply inside the ``with`` block.
    """
    with mpl.rc_context():
        mpl.rcdefaults()
        # matplotlib >= 3.11 types the keys as a Literal of known names; it validates them anyway.
        mpl.rcParams.update(cast("dict[Any, object]", rc))
        yield
