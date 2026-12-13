"""The handle on a rendered figure."""

import os
from collections.abc import Container, Mapping
from typing import Unpack

from matplotlib.axes import Axes
from matplotlib.figure import Figure as MplFigure

from figwright.output.notebook import mimebundle
from figwright.output.save import figure_bytes, save_figure
from figwright.spec.save import ExportOptions, ImageFormat, SaveOptions, check_export

__all__ = ["RenderedFigure"]


class RenderedFigure:
    """A figure rendered to matplotlib: the escape hatch to everything matplotlib can do.

    Not registered with pyplot. Changes made through ``mpl_figure`` or ``axes`` affect only this
    rendered figure, never the spec it came from.

    Attributes:
        mpl_figure: The matplotlib figure.
        axes: The matplotlib axes of each panel, by panel key (``"main"`` for a figure without a
            layout).
        rc: The rcParams the figure was rendered with, on top of matplotlib's defaults. Saving and
            notebook display apply them again, because some settings are read when drawing.
    """

    __slots__ = ("axes", "mpl_figure", "rc")

    def __init__(
        self, mpl_figure: MplFigure, axes: Mapping[str, Axes], rc: Mapping[str, object]
    ) -> None:
        """Wrap a rendered matplotlib figure.

        Args:
            mpl_figure: The matplotlib figure.
            axes: The axes of each panel, by panel key.
            rc: The rcParams used to render it.
        """
        self.mpl_figure = mpl_figure
        self.axes = axes
        self.rc = rc

    def __repr__(self) -> str:
        """Return a short description with the panel keys."""
        return f"RenderedFigure(panels={list(self.axes)})"

    def save(self, path: str | os.PathLike[str], **options: Unpack[SaveOptions]) -> None:
        """Save the figure to a file.

        Args:
            path: The file to write, for example ``"figure.png"``. Without ``format``, the format
                is inferred from the suffix.
            **options: ``format``, ``dpi``, ``transparent`` and ``metadata``.

        Raises:
            TypeError: On an unknown keyword.
            ValueError: On an unknown format or an invalid dpi.
        """
        check_export("RenderedFigure.save", options, SaveOptions.__optional_keys__)
        save_figure(self.mpl_figure, self.rc, path, options)

    def to_bytes(self, format: ImageFormat = "png", **options: Unpack[ExportOptions]) -> bytes:
        """Return the figure encoded as an image file.

        Args:
            format: The file format.
            **options: ``dpi``, ``transparent`` and ``metadata``.

        Returns:
            The file's content.

        Raises:
            TypeError: On an unknown keyword.
            ValueError: On an unknown format or an invalid dpi.
        """
        check_export("RenderedFigure.to_bytes", {"format": format, **options}, _BYTES_KEYS)
        return figure_bytes(self.mpl_figure, self.rc, format, options)

    def _repr_mimebundle_(
        self, include: Container[str] | None = None, exclude: Container[str] | None = None
    ) -> dict[str, str]:
        """Return SVG and PNG for Jupyter and other IPython frontends."""
        return mimebundle(self.mpl_figure, self.rc, repr(self), include, exclude)


_BYTES_KEYS = frozenset({"format", *ExportOptions.__optional_keys__})
