"""Figures: the top-level spec."""

import math
import os
from collections.abc import Container
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Final, Literal, Self, Unpack

from figwright.data.sources import DataLike, DataSource, as_source
from figwright.marks.base import Mark
from figwright.spec.base import Spec
from figwright.spec.panel import Panel
from figwright.spec.projection import Cartesian
from figwright.spec.save import SaveOptions, check_dpi, check_export

if TYPE_CHECKING:
    from figwright.output.rendered import RenderedFigure

__all__ = ["SINGLE_PANEL_KEY", "Figure", "Size", "SizeLike", "SizeUnit"]

SINGLE_PANEL_KEY: Final = "main"
"""The key of the one panel of a figure without a layout (ADR 0017)."""

type SizeUnit = Literal["in", "cm", "px"]
"""Units for `Size`: inches, centimetres or pixels (converted with the figure's dpi)."""


@dataclass(frozen=True, slots=True)
class Size:
    """A figure size with an explicit unit.

    Attributes:
        width: The width, a positive number.
        height: The height, a positive number.
        unit: ``"in"`` (inches), ``"cm"`` (centimetres) or ``"px"`` (pixels at the figure's dpi).

    Example:
        ```python
        Figure(size=Size(12, 8, unit="cm"))
        ```
    """

    width: float
    height: float
    unit: SizeUnit = field(default="in", kw_only=True)

    def __post_init__(self) -> None:
        """Check that width and height are positive and finite.

        Raises:
            ValueError: If either is zero, negative, infinite or NaN.
        """
        if not all(math.isfinite(value) and value > 0 for value in (self.width, self.height)):
            msg = (
                f"Size(width={self.width!r}, height={self.height!r}): width and height must be "
                f"positive, such as Size(8, 5)."
            )
            raise ValueError(msg)


type SizeLike = Size | tuple[float, float]
"""A `Size`, or a ``(width, height)`` tuple in inches."""


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Figure(Spec):
    """The top-level spec: size, resolution, title and panels.

    A figure without a layout has one Cartesian panel, under the key ``"main"``. Layers go to it
    with `add`; `panel` replaces it with a configured panel.

    Example:
        ```python
        Figure(size=(8, 4)).title("Signal").panel(Panel().x_label("Time (s)")).add(Line(t, y))
        Figure(data=df).add(Line("time", "value"))
        ```
    """

    _size: Size
    _dpi: float
    _title: str | None
    _panel: Panel[Cartesian]
    _data: DataSource | None

    def __init__(
        self, *, size: SizeLike = (8, 5), dpi: float = 100, data: DataLike | None = None
    ) -> None:
        """Create a figure with one empty panel.

        Args:
            size: The figure size: a `Size`, or ``(width, height)`` in inches.
            dpi: The resolution in dots per inch, a positive number.
            data: The table that columns are read from, such as a DataFrame, for panels and layers
                without their own ``data``.

        Raises:
            TypeError: If ``data`` is not a table.
            ValueError: If the size or dpi is not positive.
        """
        check_dpi("Figure", dpi)
        self._init(
            _size=size if isinstance(size, Size) else Size(*size),
            _dpi=dpi,
            _title=None,
            _panel=Panel(),
            _data=None if data is None else as_source("Figure", data),
        )

    def add(self, *layers: Mark[Cartesian]) -> Self:
        """Return a copy with layers added to the figure's panel.

        Args:
            *layers: Marks, drawn in the order given, on top of the existing ones.

        Returns:
            A new figure.
        """
        return self._evolve(_panel=self._panel.add(*layers))

    def panel(self, panel: Panel[Cartesian]) -> Self:
        """Return a copy whose one panel is replaced.

        The new panel replaces the old one entirely, including layers added earlier with `add`.

        Args:
            panel: The panel, with its axes, title and layers.

        Returns:
            A new figure.

        Raises:
            TypeError: If ``panel`` is not a `Panel`.
        """
        if not isinstance(panel, Panel):
            msg = (
                f"Figure.panel() takes a Panel; got {type(panel).__name__}. "
                f"Add marks with Figure.add() instead."
            )
            raise TypeError(msg)
        return self._evolve(_panel=panel)

    def render(self) -> "RenderedFigure":
        """Render the figure to a new matplotlib figure, without pyplot.

        Returns:
            The rendered figure, with the matplotlib figure and the axes of each panel.

        Raises:
            RenderError: If a panel or a layer cannot be drawn.
        """
        from figwright.render.pipeline import render  # noqa: PLC0415  # matplotlib only on use

        return render(self)

    def save(self, path: str | os.PathLike[str], **options: Unpack[SaveOptions]) -> None:
        """Render the figure and save it to a file.

        Example:
            ```python
            Figure().add(Line(x, y)).save("figure.png", dpi=200)
            ```

        Args:
            path: The file to write, for example ``"figure.png"``. Without ``format``, the format
                is inferred from the suffix.
            **options: ``format``, ``dpi``, ``transparent`` and ``metadata``.

        Raises:
            TypeError: On an unknown keyword.
            ValueError: On an unknown format or an invalid dpi.
            RenderError: If a panel or a layer cannot be drawn.
        """
        check_export("Figure.save", options, SaveOptions.__optional_keys__)
        self.render().save(path, **options)

    def _repr_mimebundle_(
        self, include: Container[str] | None = None, exclude: Container[str] | None = None
    ) -> dict[str, str]:
        """Render the figure for Jupyter and other IPython frontends, as SVG and PNG."""
        return self.render()._repr_mimebundle_(include, exclude)

    def title(self, text: str | None) -> Self:
        """Return a copy with a new figure title, shown above all panels.

        Args:
            text: The title, or ``None`` to remove it.

        Returns:
            A new figure.
        """
        return self._evolve(_title=text)
