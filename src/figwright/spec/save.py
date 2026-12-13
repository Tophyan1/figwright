"""Options for saving and exporting a figure. This module never imports matplotlib."""

import math
from collections.abc import Mapping
from typing import Literal, TypedDict, get_args

from figwright.spec.base import check_choice, check_keywords

__all__ = [
    "IMAGE_FORMATS",
    "ExportOptions",
    "ImageFormat",
    "SaveOptions",
    "check_dpi",
    "check_export",
]

type ImageFormat = Literal["png", "svg", "svgz", "pdf", "eps", "ps", "pgf", "jpeg", "tiff", "webp"]
"""File formats every supported matplotlib version can write."""

IMAGE_FORMATS: tuple[ImageFormat, ...] = get_args(ImageFormat.__value__)


class ExportOptions(TypedDict, total=False):
    """Options for exporting a rendered figure.

    Attributes:
        dpi: The resolution in dots per inch; the figure's own dpi if left out.
        transparent: Make the figure and panel backgrounds transparent.
        metadata: Format-specific metadata, such as ``{"Title": "..."}`` for PNG, SVG and PDF.
    """

    dpi: float
    transparent: bool
    metadata: Mapping[str, object]


class SaveOptions(ExportOptions, total=False):
    """Options for saving a figure to a file.

    Attributes:
        format: The file format; inferred from the file name's suffix if left out.
    """

    format: ImageFormat


def check_dpi(owner: str, dpi: float) -> None:
    """Reject a resolution that is not a positive, finite number.

    Args:
        owner: How the caller appears in the message, for example ``"Figure"``.
        dpi: The resolution received.

    Raises:
        ValueError: If ``dpi`` is zero, negative, infinite or NaN.
    """
    if not (math.isfinite(dpi) and dpi > 0):
        msg = f"{owner}(dpi={dpi!r}): dpi must be a positive number, such as 100."
        raise ValueError(msg)


def check_export(owner: str, options: Mapping[str, object], allowed: frozenset[str]) -> None:
    """Check export or save options received as ``**options``.

    Args:
        owner: How the caller appears in the message, for example ``"Figure.save"``.
        options: The keyword arguments received.
        allowed: The valid keyword names.

    Raises:
        TypeError: On an unknown keyword, with the closest valid name.
        ValueError: On an unknown format or an invalid dpi.
    """
    check_keywords(f"{owner}()", options, allowed)
    if "format" in options:
        check_choice(owner, "format", options["format"], IMAGE_FORMATS)
    dpi = options.get("dpi")
    if isinstance(dpi, int | float):
        check_dpi(owner, dpi)
