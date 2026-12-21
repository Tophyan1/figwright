"""Panels: one set of axes and the layers drawn on them."""

from dataclasses import dataclass
from typing import Generic, Self

from typing_extensions import TypeVar

from figwright.data.sources import DataLike, DataSource, as_source
from figwright.marks.base import Mark
from figwright.spec.axis import Axis
from figwright.spec.base import Spec
from figwright.spec.projection import Cartesian, Projection

__all__ = ["Panel"]

# typing_extensions.TypeVar for the default, which PEP 696 syntax supports only from Python 3.13
# (ADR 0010).
P = TypeVar("P", bound=Projection, default=Cartesian)


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Panel(Spec, Generic[P]):
    """One set of axes and the layers drawn on them.

    ``Panel()`` is a ``Panel[Cartesian]``. Only marks that support the panel's projection can be
    added: adding a 3D mark to a Cartesian panel is a type error (ADR 0010). Panels hold marks,
    and so data, so they compare by identity (ADR 0012).

    Example:
        ```python
        Panel().title("Raw").x_label("Time (s)").y_limits(0, None).add(Line(t, y))
        Panel(data=df).add(Line("time", "value"), Scatter("time", "peak"))
        ```
    """

    _title: str | None
    _layers: tuple[Mark[P], ...]
    _x: Axis
    _y: Axis
    _data: DataSource | None

    def __init__(self, *, data: DataLike | None = None) -> None:
        """Create an empty panel with default axes.

        Args:
            data: The table that the layers' columns are read from, such as a DataFrame, unless a
                layer has its own ``data``; ``None`` uses the figure's data.

        Raises:
            TypeError: If ``data`` is not a table.
        """
        self._init(
            _title=None,
            _layers=(),
            _x=Axis(),
            _y=Axis(),
            _data=None if data is None else as_source("Panel", data),
        )

    def add(self, *layers: Mark[P]) -> Self:
        """Return a copy with layers drawn on top of the existing ones.

        Args:
            *layers: Marks, drawn in the order given.

        Returns:
            A new panel.

        Raises:
            TypeError: If an argument is not a mark.
        """
        for position, layer in enumerate(layers, 1):
            if not isinstance(layer, Mark):
                msg = (
                    f"Panel.add() takes marks such as Line or Scatter; argument {position} is "
                    f"{type(layer).__name__}. Configure axes with x_axis() and y_axis() instead."
                )
                raise TypeError(msg)
        return self._evolve(_layers=self._layers + layers)

    def title(self, text: str | None) -> Self:
        """Return a copy with a new title.

        Args:
            text: The panel title, or ``None`` to remove it.

        Returns:
            A new panel.
        """
        return self._evolve(_title=text)

    def x_axis(self, axis: Axis) -> Self:
        """Return a copy with a new x axis, replacing all its settings.

        Args:
            axis: The x axis configuration.

        Returns:
            A new panel.
        """
        return self._evolve(_x=axis)

    def y_axis(self, axis: Axis) -> Self:
        """Return a copy with a new y axis, replacing all its settings.

        Args:
            axis: The y axis configuration.

        Returns:
            A new panel.
        """
        return self._evolve(_y=axis)

    def x_label(self, text: str | None) -> Self:
        """Return a copy with a new x axis label.

        Args:
            text: The label, or ``None`` to remove it.

        Returns:
            A new panel.
        """
        return self._evolve(_x=self._x.label(text))

    def y_label(self, text: str | None) -> Self:
        """Return a copy with a new y axis label.

        Args:
            text: The label, or ``None`` to remove it.

        Returns:
            A new panel.
        """
        return self._evolve(_y=self._y.label(text))

    def x_limits(self, low: float | None = None, high: float | None = None) -> Self:
        """Return a copy with a new visible x range.

        Args:
            low: The lower end, or ``None`` for automatic.
            high: The upper end, or ``None`` for automatic.

        Returns:
            A new panel.
        """
        return self._evolve(_x=self._x.limits(low, high))

    def y_limits(self, low: float | None = None, high: float | None = None) -> Self:
        """Return a copy with a new visible y range.

        Args:
            low: The lower end, or ``None`` for automatic.
            high: The upper end, or ``None`` for automatic.

        Returns:
            A new panel.
        """
        return self._evolve(_y=self._y.limits(low, high))
