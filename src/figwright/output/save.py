"""Write a rendered figure to a file or to bytes, without pyplot."""

import io
import os
from collections.abc import Mapping
from typing import Any

from matplotlib.figure import Figure as MplFigure

from figwright.render.context import isolated_rc
from figwright.spec.save import ExportOptions, ImageFormat, SaveOptions

__all__ = ["figure_bytes", "save_figure"]


def save_figure(
    mpl_figure: MplFigure,
    rc: Mapping[str, object],
    path: str | os.PathLike[str],
    options: SaveOptions,
) -> None:
    """Save a figure inside the rcParams it was rendered with.

    Some settings (fonts, hinting, ``savefig.*``) are read only when the figure is drawn, so the
    figure's rcParams must apply here too, and the user's global ones must not.

    Args:
        mpl_figure: The matplotlib figure.
        rc: The rcParams the figure was rendered with.
        path: The file to write. Without ``format``, the format is inferred from its suffix.
        options: The save options.
    """
    with isolated_rc(rc):
        mpl_figure.savefig(path, **_savefig_options(options))


def figure_bytes(
    mpl_figure: MplFigure,
    rc: Mapping[str, object],
    file_format: ImageFormat,
    options: ExportOptions,
) -> bytes:
    """Return the figure encoded in ``file_format``, drawn inside its rcParams.

    Args:
        mpl_figure: The matplotlib figure.
        rc: The rcParams the figure was rendered with.
        file_format: The format to encode.
        options: The export options.

    Returns:
        The encoded figure.
    """
    buffer = io.BytesIO()
    with isolated_rc(rc):
        mpl_figure.savefig(buffer, format=file_format, **_savefig_options(options))
    return buffer.getvalue()


def _savefig_options(options: ExportOptions | SaveOptions) -> dict[str, Any]:
    # Typed Any: unpacked into savefig, whose keyword types differ per matplotlib version.
    return {key: value for key, value in options.items() if value is not None}
