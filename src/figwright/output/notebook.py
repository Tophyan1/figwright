"""Rich display in Jupyter and other IPython frontends."""

import base64
from collections.abc import Container, Mapping

from matplotlib.figure import Figure as MplFigure

from figwright.output.save import figure_bytes

__all__ = ["mimebundle"]

_PNG = "image/png"
_SVG = "image/svg+xml"


def mimebundle(
    mpl_figure: MplFigure,
    rc: Mapping[str, object],
    text: str,
    include: Container[str] | None = None,
    exclude: Container[str] | None = None,
) -> dict[str, str]:
    """Return the figure as SVG and PNG, plus a plain-text fallback, for IPython's display.

    Only the formats the frontend asks for are encoded. PNG is base64-encoded, as the Jupyter
    message format requires.

    Args:
        mpl_figure: The matplotlib figure.
        rc: The rcParams the figure was rendered with.
        text: The plain-text representation.
        include: MIME types to produce; all if ``None``.
        exclude: MIME types to leave out.

    Returns:
        A dict from MIME type to data.
    """

    def wanted(mime_type: str) -> bool:
        return (include is None or mime_type in include) and not (
            exclude is not None and mime_type in exclude
        )

    bundle: dict[str, str] = {}
    if wanted(_SVG):
        bundle[_SVG] = figure_bytes(mpl_figure, rc, "svg", {}).decode("utf-8")
    if wanted(_PNG):
        png = figure_bytes(mpl_figure, rc, "png", {})
        bundle[_PNG] = base64.b64encode(png).decode("ascii")
    if wanted("text/plain"):
        bundle["text/plain"] = text
    return bundle
