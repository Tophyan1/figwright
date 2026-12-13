"""Axis configuration."""

from dataclasses import dataclass
from typing import NamedTuple, Self

from figwright.spec.base import Spec

__all__ = ["Axis", "Limits"]


class Limits(NamedTuple):
    """The visible range of an axis.

    ``None`` on a side leaves that side automatic. A ``low`` greater than ``high`` inverts the
    axis, as in matplotlib.

    Attributes:
        low: The lower end of the range, or ``None`` for automatic.
        high: The upper end of the range, or ``None`` for automatic.
    """

    low: float | None = None
    high: float | None = None


@dataclass(frozen=True, slots=True, kw_only=True)
class Axis(Spec):
    """The configuration of one axis of a panel.

    Axes are pure configuration: two axes with the same settings are equal and hash alike.

    Example:
        ```python
        Axis(label="Time (s)", limits=(0, None))
        Axis().label("Time (s)").limits(0, None)
        ```
    """

    _label: str | None
    _limits: Limits

    def __init__(
        self,
        *,
        label: str | None = None,
        limits: tuple[float | None, float | None] = (None, None),
    ) -> None:
        """Create an axis.

        Args:
            label: The axis label, or ``None`` for no label.
            limits: The visible range as ``(low, high)``; ``None`` on a side leaves it automatic.
                A ``Limits`` value works too.
        """
        self._init(_label=label, _limits=Limits(*limits))

    def label(self, text: str | None) -> Self:
        """Return a copy with a new label.

        Args:
            text: The axis label, or ``None`` to remove it.

        Returns:
            A new axis.
        """
        return self._evolve(_label=text)

    def limits(self, low: float | None = None, high: float | None = None) -> Self:
        """Return a copy with a new visible range.

        Args:
            low: The lower end, or ``None`` for automatic.
            high: The upper end, or ``None`` for automatic.

        Returns:
            A new axis.
        """
        return self._evolve(_limits=Limits(low, high))
