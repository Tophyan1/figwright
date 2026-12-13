"""Rich display in Jupyter, through IPython's own display formatter."""

import base64
from collections.abc import Callable

from IPython.core.formatters import DisplayFormatter

from figwright import Figure, Line

PNG = "image/png"
SVG = "image/svg+xml"

# IPython's formatter is untyped; this is the shape it returns: (data, metadata) by MIME type.
display: Callable[[object], tuple[dict[str, str], dict[str, object]]] = DisplayFormatter().format


def figure() -> Figure:
    return Figure(size=(4, 3), dpi=50).add(Line([0, 1, 2], [1, 3, 2]))


def test_ipython_displays_a_figure_as_svg_and_png() -> None:
    data, _ = display(figure())
    assert data[SVG].startswith("<?xml")
    assert base64.b64decode(data[PNG]).startswith(b"\x89PNG")
    assert data["text/plain"] == "RenderedFigure(panels=['main'])"


def test_ipython_displays_a_rendered_figure() -> None:
    data, _ = display(figure().render())
    assert {SVG, PNG} <= data.keys()


def test_only_requested_formats_are_produced() -> None:
    assert set(figure()._repr_mimebundle_(include={PNG})) == {PNG}
    assert set(figure()._repr_mimebundle_(exclude={PNG, "text/plain"})) == {SVG}


def test_display_matches_to_bytes() -> None:
    rendered = figure().render()
    bundle = rendered._repr_mimebundle_(include={PNG})
    assert base64.b64decode(bundle[PNG]) == rendered.to_bytes("png")
