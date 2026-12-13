"""Public signatures of Figure.save, RenderedFigure.save and RenderedFigure.to_bytes.

Unknown keywords (``to_bytes(path=...)``) are not listed: ty does not report unknown keys of
``Unpack[TypedDict]`` (ADR 0011). The runtime check covers them; see tests/output/test_save.py.
"""

from pathlib import Path

from figwright import Figure, Line
from figwright.output.rendered import RenderedFigure

figure = Figure().add(Line([0, 1], [1, 0]))
rendered: RenderedFigure = figure.render()

# Accepted.
figure.save("figure.png")
figure.save(Path("figure.svg"), dpi=200, transparent=True, metadata={"Title": "t"})
figure.save("figure.out", format="pdf")
rendered.save("figure.png", format="png")
png: bytes = rendered.to_bytes()
jpeg: bytes = rendered.to_bytes("jpeg", dpi=50)

# Rejected.
figure.save()  # expect-error
figure.save(3)  # expect-error
figure.save("figure.png", "png")  # expect-error
figure.save("figure.png", format="gif")  # expect-error
figure.save("figure.png", dpi="high")  # expect-error
figure.save("figure.png", transparent="yes")  # expect-error
rendered.to_bytes("jpg")  # expect-error
text: str = rendered.to_bytes()  # expect-error
