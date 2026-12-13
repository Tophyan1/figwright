"""The registry that maps each mark type to its renderer.

Rendering is not a method on the marks, so marks stay free of matplotlib, and third parties can
register renderers for their own marks:

```python
@draw.register
def _(mark: MyMark, axes: Axes, context: DrawContext) -> DrawResult: ...
```
"""

from functools import singledispatch
from typing import Any

from matplotlib.axes import Axes

from figwright.marks.base import Mark
from figwright.render.context import DrawContext, DrawResult

__all__ = ["draw"]


@singledispatch
def draw(mark: Mark[Any], axes: Axes, context: DrawContext) -> DrawResult:
    """Draw ``mark`` on ``axes`` with the renderer registered for its type.

    Args:
        mark: The mark.
        axes: The matplotlib axes of the mark's panel.
        context: Where the mark is drawn.

    Returns:
        The artists the renderer created.

    Raises:
        TypeError: If no renderer is registered for the mark's type.
    """
    msg = (
        f"No renderer is registered for {type(mark).__name__}. Register one with "
        f"@figwright.render.dispatch.draw.register."
    )
    raise TypeError(msg)
